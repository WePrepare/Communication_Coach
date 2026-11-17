"""The service layer: everything the routes do, with no HTTP in it (so it is testable with a plain session).

Ingest -> measures + marks -> profile -> timeline -> drill sessions -> attempts -> prescriptions.
Nothing here is scored: every output carries ``disposition: "coaching"`` (FR-17.22) and communication is only ever
compared (FR-17.27)."""
from __future__ import annotations

import uuid
from dataclasses import asdict
from typing import Any

from ai_core.evidence import sha256_hex
from ai_core.timeutil import utcnow
from sqlmodel import Session, col, select

from . import align
from . import speech_shim as sp
from .card import build_card
from .compare import compare, trend
from .drills import BY_ID
from .feedback import make_fact, write_feedback
from .llm import build_writer
from .m13 import adapt_evidence
from .measures import compute_measures
from .models import DISPOSITION, Measure, Turn
from .profile import AnswerRecord, build_profile
from .tables import (
    M17Attempt,
    M17DrillSession,
    M17Floor,
    M17Mark,
    M17Measure,
    M17Prescription,
    M17ProfileState,
    M17Setting,
    M17Turn,
)
from .timeline import build_timeline
from .upstreams import Reader

LABEL = {
    "fillers_per_100w": "Fillers per 100 words", "pauses_over_1500ms": "Pauses over 1.5 seconds",
    "time_to_first_word_ms": "Time to first word (ms)", "pace_wpm": "Pace (words per minute)",
    "hedges_per_100w": "Hedges per 100 words", "ramble_flag": "Rambling", "run_on_sentences": "Run-on sentences",
    "reasons_given": "Reasons given", "restarts": "Restarts", "mean_sentence_words": "Words per sentence",
    "unfinished_ending": "Left unfinished", "word_count": "Words", "short_answer": "Short answer",
    "recovered_after_cut_in": "Got back to your point after being cut in on",
}
GENERIC_PROMPT = {
    "answer_first": "Think of a question about something you know well. Say the answer in your very first sentence, then explain.",
    "sixty_seconds": "Explain one concept you know well, in 60 seconds. Pick it yourself.",
    "clarify_first": "Someone asks you: \"Build me something to handle notifications.\" Ask what you need to know before you answer.",
    "think_aloud": "Solve an easy problem you know, out loud, saying what you are thinking as you go.",
    "trade_off": "Compare two options you know well. Name both sides, give a reason for each, then say which you would choose.",
    "tell_the_project": "Tell the story of one project from your resume in two minutes: the situation, what you did, and the result, with a number.",
    "i_dont_know_but": "Imagine you are asked something you have not studied. Practise saying so in your first sentence and offering a next step.",
    "buy_thinking_time": "Imagine a hard question. Say out loud what you are going to do before you answer it.",
    "hold_the_floor": "Answer a question you know, and keep your thread even if someone cuts in.",
}


class TranscriptUnavailable(Exception):
    """Nothing was sent and M11 has no stored copy: say so, store nothing (rule 3)."""


class NotAllowed(Exception):
    """A request that makes sense but cannot be done yet; the message is for the student."""


# ---------------------------------------------------------------- settings
def get_settings(db: Session, candidate_id: str) -> dict:
    row = db.get(M17Setting, candidate_id)
    return {"filler_coaching_off": bool(row and row.filler_coaching_off)}      # no reason is ever stored


def set_settings(db: Session, candidate_id: str, filler_coaching_off: bool) -> dict:
    row = db.get(M17Setting, candidate_id) or M17Setting(candidate_id=candidate_id)
    row.filler_coaching_off = filler_coaching_off
    db.add(row)
    db.commit()
    recompute_candidate(db, candidate_id)
    return get_settings(db, candidate_id)


# ---------------------------------------------------------------- rows <-> domain
def turn_from_row(row: M17Turn, db: Session) -> Turn:
    floor = db.get(M17Floor, row.id)
    return Turn(row.source_module, row.turn_id, row.candidate_id, row.text, modality=row.modality,
                words=align.from_json(row.words or []), question_end_ms=row.question_end_ms,
                duration_ms=row.duration_ms, silence_ms=row.silence_ms, cut_off=row.cut_off,
                fillers_reliable=row.fillers_reliable,
                non_english_spans=tuple(tuple(x) for x in (row.non_english_spans or [])),
                filler_coaching_off=get_settings(db, row.candidate_id)["filler_coaching_off"],
                cut_ins=tuple((int(a), bool(b)) for a, b in floor.cut_ins) if floor else None)


def _measure_dict(m: Measure) -> dict:
    return {"value": m.value, "unit": m.unit, "note": m.note}


def measures_of(db: Session, turn_pk: uuid.UUID) -> dict[str, Measure]:
    rows = db.exec(select(M17Measure).where(M17Measure.turn_pk == turn_pk)).all()
    return {r.name: Measure(r.name, r.value, r.unit, r.note, tuple(tuple(s) for s in r.spans or [])) for r in rows}


def _persist(db: Session, row: M17Turn) -> None:
    turn = turn_from_row(row, db)
    for old in db.exec(select(M17Measure).where(M17Measure.turn_pk == row.id)).all():
        db.delete(old)
    for old in db.exec(select(M17Mark).where(M17Mark.turn_pk == row.id)).all():
        db.delete(old)
    for m in compute_measures(turn).values():
        db.add(M17Measure(turn_pk=row.id, name=m.name, value=m.value, unit=m.unit, note=m.note,
                          spans=[list(s) for s in m.spans]))
    tl = build_timeline(turn, row.evaluation)
    for lane in ("delivery", "key_points"):
        for mk in tl.lanes.get(lane, ()):
            db.add(M17Mark(turn_pk=row.id, lane=mk.lane, kind=mk.kind, start=mk.start, end=mk.end, label=mk.label))


def recompute_candidate(db: Session, candidate_id: str) -> None:
    for row in db.exec(select(M17Turn).where(M17Turn.candidate_id == candidate_id)).all():
        _persist(db, row)
    db.commit()
    _save_states(db, candidate_id)


def _save_states(db: Session, candidate_id: str) -> None:
    for st in profile_for(db, candidate_id).states:
        row = db.exec(select(M17ProfileState).where(M17ProfileState.candidate_id == candidate_id,
                                                    M17ProfileState.concept == st.concept)).first() \
            or M17ProfileState(candidate_id=candidate_id, concept=st.concept, state=st.state)
        row.state, row.evidence_count, row.updated_at = st.state, st.evidence_count, utcnow()
        db.add(row)
    db.commit()


# ---------------------------------------------------------------- ingest (FR-17.1)
def ingest(db: Session, reader: Reader, payload: dict[str, Any]) -> tuple[M17Turn, bool]:
    """Store one closed answer. Idempotent on (source_module, turn_id): the second call returns the first row (EC-17.10)."""
    source, tid, cid = str(payload["source_module"]), str(payload["turn_id"]), str(payload["candidate_id"])
    found = db.exec(select(M17Turn).where(M17Turn.source_module == source, M17Turn.turn_id == tid)).first()
    if found is not None:
        return found, False
    text, m11_words, recogniser = payload.get("text"), payload.get("words"), payload.get("recogniser")
    if text is None:                                        # not sent: ask M11 (it may have it)
        got = reader.transcript(tid)
        if got is None:
            raise TranscriptUnavailable(
                "The transcript for this answer was not sent and the voice engine has no copy, so it cannot be coached yet.")
        text, m11_words = got["text"], got.get("words")
        recogniser = got.get("recogniser", recogniser)
    modality = payload.get("modality") or ("spoken" if (m11_words or payload.get("duration_ms")) else "typed")
    words = align.align_words(text, m11_words or []) if modality == "spoken" else []
    spans = payload.get("non_english_spans") or []
    row = M17Turn(
        source_module=source, turn_id=tid, candidate_id=cid, modality=modality, text=text,
        transcript_checksum=sha256_hex(text), counter_version=sp.COUNTER_VERSION, question=payload.get("question"),
        words=align.to_json(words), question_end_ms=payload.get("question_end_ms"),
        duration_ms=payload.get("duration_ms"), silence_ms=payload.get("silence_ms"),
        cut_off=bool(payload.get("cut_off")), fillers_reliable=recogniser != "browser",       # EC-17.1
        non_english_spans=[list(s) for s in spans],
        evaluation=adapt_evidence(payload.get("m13_evidence"), text),
    )
    db.add(row)
    db.flush()
    if payload.get("floor") is not None:                    # M14's report of who cut in and whether they recovered
        db.add(M17Floor(turn_pk=row.id, cut_ins=[[int(c["at_ms"]), bool(c["recovered"])]
                                                 for c in payload["floor"].get("cut_ins", [])]))
        db.flush()
    _persist(db, row)
    db.commit()
    db.refresh(row)
    _save_states(db, cid)
    return row, True


# ---------------------------------------------------------------- reads
def profile_for(db: Session, candidate_id: str):
    rows = db.exec(select(M17Turn).where(M17Turn.candidate_id == candidate_id).order_by(col(M17Turn.created_at))).all()
    return build_profile([AnswerRecord(r.turn_id, r.text, r.modality == "spoken", measures_of(db, r.id)) for r in rows])


def profile_view(db: Session, candidate_id: str) -> dict:
    p = profile_for(db, candidate_id)
    out = asdict(p)
    out.update(candidate_id=candidate_id, disposition=DISPOSITION)
    if p.focus is not None and p.focus.drill_id in BY_ID:
        out["focus_drill"] = asdict(BY_ID[p.focus.drill_id])
    return out


def card_view(db: Session, candidate_id: str) -> dict:
    """The communication card: baseline against re-check on the student's own measures, habits, the path, what is next."""
    return build_card(db, candidate_id, profile_for(db, candidate_id), LABEL, measures_of)


def timeline_view(db: Session, reader: Reader, row: M17Turn) -> dict:
    turn = turn_from_row(row, db)
    evaluation = row.evaluation
    if not evaluation:                                      # not sent at ingest: ask M13 now (it may have scored since)
        evaluation = adapt_evidence(reader.evidence(row.turn_id, row.candidate_id), row.text)
    tl = build_timeline(turn, evaluation)
    return {
        "turn_id": row.turn_id, "source_module": row.source_module, "candidate_id": row.candidate_id,
        "modality": row.modality, "text": row.text, "question": row.question,
        "counter_version": tl.counter_version, "disposition": tl.disposition,
        "lanes": {k: [asdict(m) for m in v] for k, v in tl.lanes.items()}, "omitted": tl.omitted,
        "measures": {k: _measure_dict(v) for k, v in measures_of(db, row.id).items()},
        "missed_key_points": (evaluation or {}).get("missed", []),
        # FR-17.5 / EC-17.3: playback needs a kept recording AND consent; neither is wired yet, and every mark still resolves in text.
        "audio": {"available": False, "reason": "No recording is kept for this answer."},
    }


def trend_view(db: Session, candidate_id: str, measure: str) -> dict:
    rows = db.exec(select(M17Turn).where(M17Turn.candidate_id == candidate_id).order_by(col(M17Turn.created_at))).all()
    pts, not_measured = [], 0
    for r in rows:
        m = measures_of(db, r.id).get(measure)
        v = m.value if m else None
        if isinstance(v, bool):
            v = float(v)
        if v is None:
            not_measured += 1
        pts.append((r.counter_version, v))
    return {"measure": measure, "label": LABEL.get(measure, measure), "segments": trend(pts),
            "answers": len(rows), "not_measured": not_measured, "disposition": DISPOSITION}


# ---------------------------------------------------------------- drills (FR-17.10..12, 17.23, 17.26)
def _own_turns(db: Session, candidate_id: str) -> list[M17Turn]:
    return list(db.exec(select(M17Turn).where(M17Turn.candidate_id == candidate_id,
                                              M17Turn.source_module != "M17")
                        .order_by(col(M17Turn.created_at).desc())).all())


def start_session(db: Session, candidate_id: str, drill_id: str, source_turn_id: str | None = None) -> M17DrillSession:
    drill = BY_ID.get(drill_id)
    if drill is None:
        raise KeyError(drill_id)
    turns, src = _own_turns(db, candidate_id), None
    if source_turn_id is not None:
        src = next((t for t in turns if t.turn_id == source_turn_id), None)
        if src is None:
            raise NotAllowed("That answer is not one of yours, or it has not been stored yet.")
    if drill.id == "re_answer":
        src = src or next((t for t in turns if t.question), None)
        if src is None or not src.question:
            raise NotAllowed("Re-answer uses a question from your own interview. Do an interview first, and it will be here.")
        prompt, source = src.question, "own_turn"
    elif drill.id == "pause_dont_fill":
        src = src or next((t for t in turns if t.modality == "spoken"), None)
        if src is None:
            raise NotAllowed("This drill reads back one of your own spoken answers. Answer something out loud first.")
        prompt, source = "Read your earlier answer back, and leave a silent beat where you said um or uh:\n\n" + src.text, "own_turn"
    elif drill.id == "under_the_clock":
        src = src or next((t for t in turns if t.question), None)
        prompt, source = (src.question if src and src.question else "Answer any question you know well, against the clock."), \
            ("own_turn" if src and src.question else "student_choice")
    else:
        prompt, source = GENERIC_PROMPT.get(drill.id, drill.instruction), "student_choice"
    prior = len(db.exec(select(M17DrillSession).where(M17DrillSession.candidate_id == candidate_id,
                                                      M17DrillSession.drill_id == drill_id)).all())
    limit = drill.time_limit_s
    if drill.id == "under_the_clock":
        limit = max(20, limit - 15 * prior)                                   # rising pressure (FR-17.23)
    rx = db.exec(select(M17Prescription).where(M17Prescription.candidate_id == candidate_id,
                                               M17Prescription.drill_id == drill_id,
                                               M17Prescription.status == "open")
                 .order_by(col(M17Prescription.created_at))).first()
    if rx and rx.length_s:
        limit = rx.length_s                                                   # a shorter drill after advice was ignored (FR-17.26)
    session = M17DrillSession(candidate_id=candidate_id, drill_id=drill_id, source_turn_pk=src.id if src else None,
                              prompt=prompt, prompt_source=source, time_limit_s=limit)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def session_view(s: M17DrillSession) -> dict:
    d = BY_ID[s.drill_id]
    return {"id": str(s.id), "drill": asdict(d), "prompt": s.prompt, "prompt_source": s.prompt_source,
            "time_limit_s": s.time_limit_s, "has_baseline": s.source_turn_pk is not None, "disposition": DISPOSITION}


def _fmt(v: Any) -> str:
    return ("yes" if v else "no") if isinstance(v, bool) else f"{v:g}"


def attempt(db: Session, reader: Reader, session: M17DrillSession, payload: dict[str, Any],
            writer=None) -> dict:
    """An attempt is an ordinary answer (stored, measured, on the timeline) plus a comparison with a baseline."""
    drill = BY_ID[session.drill_id]
    row, _ = ingest(db, reader, {**payload, "source_module": "M17", "turn_id": f"attempt-{uuid.uuid4()}",
                                 "candidate_id": session.candidate_id, "question": session.prompt})
    after = measures_of(db, row.id)
    before, baseline = None, None
    if session.source_turn_pk is not None:
        before, baseline = measures_of(db, session.source_turn_pk), "source_turn"
    else:
        prev = db.exec(select(M17Attempt).where(M17Attempt.session_id != session.id,
                                                M17Attempt.candidate_id == session.candidate_id)
                       .order_by(col(M17Attempt.created_at).desc())).all()
        for a in prev:
            if db.get(M17DrillSession, a.session_id).drill_id == session.drill_id:
                before, baseline = measures_of(db, a.turn_pk), "previous_attempt"
                break
    deltas = compare(before, after, [m for m in drill.measures_read if m in after]) if before else []
    comparison = [{"measure": d.measure, "label": LABEL.get(d.measure, d.measure), "before": d.before,
                   "after": d.after, "verdict": d.verdict} for d in deltas]
    changed = _what_changed(comparison, baseline)
    facts = []
    for c in comparison:
        if c["verdict"] in ("better", "worse", "same"):
            facts.append(make_fact(len(facts) + 1, f"{c['label']}: {_fmt(c['after'])} (was {_fmt(c['before'])})"))
        elif c["verdict"] == "not_compared":
            facts.append(make_fact(len(facts) + 1, f"{c['label']}: not measured this time"))
    writer = writer if writer is not None else build_writer()
    lines = write_feedback(facts, writer) if facts else []
    rec = M17Attempt(session_id=session.id, candidate_id=session.candidate_id, turn_pk=row.id, baseline=baseline,
                     comparison=comparison, feedback=lines)
    db.add(rec)
    _close_prescription(db, session.candidate_id, session.drill_id)
    db.commit()
    return {"attempt_id": str(rec.id), "timeline": timeline_view(db, reader, row), "baseline": baseline,
            "comparison": comparison, "what_changed": changed, "feedback": lines,
            "words_by": "model" if writer is not None else "numbers", "disposition": DISPOSITION}


def _what_changed(comparison: list[dict], baseline: str | None) -> str:
    if baseline is None:
        return "This is your first attempt at this, so there is nothing to compare it with yet."
    for c in comparison:
        if c["verdict"] in ("better", "worse"):
            return f"{c['label']} went from {_fmt(c['before'])} to {_fmt(c['after'])}."
        if c["verdict"] == "same":
            return f"{c['label']} stayed at {_fmt(c['after'])}."
        if c["verdict"] == "longer_answer":
            return (f"{c['label']} is lower, but this answer is longer, so the rate is not a fair comparison. "
                    "Answer at about the same length to see a real change.")
    return "Nothing could be compared this time: the measures were not available for one of the two answers."


# ---------------------------------------------------------------- prescriptions (FR-17.14, 17.26)
def prescribe(db: Session, candidate_id: str, drill_id: str, by: str, reason: str | None, length_s: int | None) -> M17Prescription:
    if drill_id not in BY_ID:
        raise KeyError(drill_id)
    rx = M17Prescription(candidate_id=candidate_id, drill_id=drill_id, prescribed_by=by, reason=reason, length_s=length_s)
    db.add(rx)
    db.commit()
    db.refresh(rx)
    return rx


def _close_prescription(db: Session, candidate_id: str, drill_id: str) -> None:
    rx = db.exec(select(M17Prescription).where(M17Prescription.candidate_id == candidate_id,
                                               M17Prescription.drill_id == drill_id, M17Prescription.status == "open")
                 .order_by(col(M17Prescription.created_at))).first()
    if rx:
        rx.status, rx.closed_at = "done", utcnow()
        db.add(rx)


def skip_prescription(db: Session, candidate_id: str, rx_id: str) -> M17Prescription | None:
    try:
        rx = db.get(M17Prescription, uuid.UUID(rx_id))
    except ValueError:
        return None
    if rx is None or rx.candidate_id != candidate_id:
        return None
    if rx.status == "open":
        rx.status, rx.closed_at = "skipped", utcnow()        # recorded without judgement (FR-17.26)
        db.add(rx)
        db.commit()
    return rx


def prescriptions_view(db: Session, candidate_id: str) -> dict:
    rows = db.exec(select(M17Prescription).where(M17Prescription.candidate_id == candidate_id)
                   .order_by(col(M17Prescription.created_at).desc())).all()
    count = lambda s: sum(1 for r in rows if r.status == s)   # noqa: E731
    return {"open": [_rx(r) for r in rows if r.status == "open"], "all": [_rx(r) for r in rows],
            "adherence": {"open": count("open"), "done": count("done"), "skipped": count("skipped")},
            "disposition": DISPOSITION}


def _rx(r: M17Prescription) -> dict:
    return {"id": str(r.id), "drill": r.drill_id, "name": BY_ID[r.drill_id].name, "prescribed_by": r.prescribed_by,
            "reason": r.reason, "length_s": r.length_s, "status": r.status}

