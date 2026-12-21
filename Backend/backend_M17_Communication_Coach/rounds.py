"""A communication round: speaking, listening, reading, grammar and a conversation, in one sitting.

Every part is checked in code against fixed answers or counted from the student's own words (rule 4). Each part
reports its own counts ("2 of 3 questions as the passage said"); nothing is added up across parts, and there is no
round score, level or rank (rule 5). Rounds are counted per student, so the student and their placement staff can see
how many they have done and how each part has gone over time.

The speaking answer is stored as an ordinary M17 answer (source "M17"), so it has a timeline like a drill attempt,
and, like a drill, it never feeds the communication profile: that is built from interview answers only.
"""
from __future__ import annotations

import random
import re
import uuid
from collections import Counter
from collections.abc import Callable
from typing import Any

from ai_core.timeutil import utcnow
from sqlmodel import Session, col, select

from . import partner as partner_mod
from . import speech_shim as sp
from .bank import BY_ID, GRAMMAR, LISTENING, READING
from .round_bank import (
    CONVERSATION_REPLIES,
    GRAMMAR_PER_ROUND,
    PARTNERS,
    SPEAKING,
    SPEAKING_LIMIT_S,
    TOPICS,
    GrammarItem,
    Partner,
    Passage,
    SpeakingPrompt,
    Topic,
)
from .tables import M17Round, M17RoundLine, M17RoundPart
from .upstreams import Reader

PARTS = ("speaking", "listening", "reading", "grammar", "conversation")
DISPOSITION = "coaching"
NO_TOTAL = "Each part is counted on its own. There is no round score."
#: What the speaking part reports, in this order, when it was measured.
SPEAKING_SHOWS = ("word_count", "pace_wpm", "time_to_first_word_ms", "pauses_over_1500ms", "fillers_per_100w",
                  "reasons_given", "question_parts", "parts_missed", "unfinished_ending")
#: Below this, a reading time says more about a click than about reading.
MIN_READING_MS = 5_000
#: Faster than this is skimming at best: no reading speed is shown for it.
MAX_READING_WPM = 900

_ASKS_BACK = re.compile(
    r"\?|\b(?:what about you|how about you|and you|do you|did you|have you|are you|would you|could you|can you|"
    r"what do you|what's yours|what is yours|which one do you|have you ever)\b", re.IGNORECASE)
_SAY_AGAIN = re.compile(
    r"\b(?:sorry,? (?:what|come again)|(?:can|could) you (?:repeat|say (?:that|it) again)|say (?:that|it) again|"
    r"pardon|didn't (?:get|catch) (?:that|you|it)|come again)\b", re.IGNORECASE)


class RoundError(Exception):
    """Something a student can act on: the part is finished, an answer does not fit its questions, ..."""

    def __init__(self, message: str, status: int = 409):
        super().__init__(message)
        self.status = status


# ---------------------------------------------------------------- choosing what a round is made of
def _seen(db: Session, candidate_id: str) -> Counter[str]:
    seen: Counter[str] = Counter()
    for r in db.exec(select(M17Round).where(M17Round.candidate_id == candidate_id)).all():
        for name, value in (r.picks or {}).items():
            if name != "seen_before":
                seen.update(value if isinstance(value, list) else [value])
    return seen


def _first_seen(db: Session, candidate_id: str) -> dict[str, int]:
    """Each item this student has had, and the round it first came in."""
    out: dict[str, int] = {}
    for r in db.exec(select(M17Round).where(M17Round.candidate_id == candidate_id)
                     .order_by(col(M17Round.number))).all():
        for name, value in (r.picks or {}).items():
            if name in ("speaking", "listening", "reading", "grammar", "topic"):
                for item in value if isinstance(value, list) else [value]:
                    out.setdefault(item, r.number)
    return out


def _repeats(picks: dict, first: dict[str, int]) -> dict:
    """What in this round the student has had before: a repeat tests memory as well as skill, so it is said."""
    out: dict = {}
    for part in ("speaking", "listening", "reading", "topic"):
        if picks.get(part) in first:
            out[part] = first[picks[part]]
    grammar = {g: first[g] for g in picks.get("grammar", []) if g in first}
    if grammar:
        out["grammar"] = grammar
    return out


def _least_seen(items, seen: Counter[str], rng: random.Random, key=lambda x: x.id, k: int = 1) -> list:
    order = sorted(items, key=lambda x: (seen[key(x)], rng.random()))
    return order[:k]


def _mixed(items, seen: Counter[str], rng: random.Random, k: int) -> list:
    """k items, the least seen first within each kind, taken from the kinds in turn, so a round has some of each
    (spot the error, correct it, fill the blank, which is correct) rather than whatever the shuffle gave."""
    by_kind: dict[str, list] = {}
    for item in sorted(items, key=lambda x: (seen[x.id], rng.random())):
        by_kind.setdefault(item.kind, []).append(item)
    out: list = []
    while len(out) < k and any(by_kind.values()):
        for kind in sorted(by_kind):
            if by_kind[kind] and len(out) < k:
                out.append(by_kind[kind].pop(0))
    return out


def open_round(db: Session, candidate_id: str) -> M17Round | None:
    return db.exec(select(M17Round).where(M17Round.candidate_id == candidate_id, M17Round.status == "open")
                   .order_by(col(M17Round.number).desc())).first()


def start(db: Session, candidate_id: str) -> M17Round:
    """A new round, or the one already open: a student has one round going at a time."""
    found = open_round(db, candidate_id)
    if found is not None:
        return found
    number = len(db.exec(select(M17Round.id).where(M17Round.candidate_id == candidate_id)).all()) + 1
    seen = _seen(db, candidate_id)
    rng = random.Random(f"{candidate_id}:{number}")
    topic = _least_seen(TOPICS, seen, rng)[0]
    partner = _least_seen(PARTNERS, seen, rng, key=lambda p: p.persona)[0]
    picks = {
        "speaking": _least_seen(SPEAKING, seen, rng)[0].id,
        "listening": _least_seen(LISTENING, seen, rng)[0].id,
        "reading": _least_seen(READING, seen, rng)[0].id,
        "grammar": [g.id for g in _mixed(GRAMMAR, seen, rng, GRAMMAR_PER_ROUND)],
        "topic": topic.id,
        "partner": partner.persona,
    }
    seen_before = _repeats(picks, _first_seen(db, candidate_id))
    if seen_before:
        picks["seen_before"] = seen_before
    rnd = M17Round(candidate_id=candidate_id, number=number, picks=picks)
    db.add(rnd)
    db.flush()
    db.add(M17RoundLine(round_id=rnd.id, seq=1, speaker="partner", text=topic.opener, by="script"))
    db.commit()
    db.refresh(rnd)
    return rnd


def get(db: Session, round_id: str) -> M17Round | None:
    try:
        return db.get(M17Round, uuid.UUID(str(round_id)))
    except ValueError:
        return None


def _partner(rnd: M17Round) -> Partner:
    return next((p for p in PARTNERS if p.persona == rnd.picks.get("partner")), PARTNERS[0])


def _topic(rnd: M17Round) -> Topic:
    found = BY_ID.get(rnd.picks.get("topic", ""))
    return found if isinstance(found, Topic) else TOPICS[0]


def _passage(rnd: M17Round, part: str) -> Passage:
    found = BY_ID.get(rnd.picks.get(part, ""))
    if not isinstance(found, Passage):
        raise RoundError("This round's passage is no longer in the bank.", 410)
    return found


def _prompt(rnd: M17Round) -> SpeakingPrompt:
    found = BY_ID.get(rnd.picks.get("speaking", ""))
    if not isinstance(found, SpeakingPrompt):
        raise RoundError("This round's prompt is no longer in the bank.", 410)
    return found


def _items(rnd: M17Round) -> list[GrammarItem]:
    return [g for g in (BY_ID.get(i) for i in rnd.picks.get("grammar", [])) if isinstance(g, GrammarItem)]


# ---------------------------------------------------------------- parts
def _parts(db: Session, rnd: M17Round) -> dict[str, M17RoundPart]:
    return {p.part: p for p in db.exec(select(M17RoundPart).where(M17RoundPart.round_id == rnd.id)).all()}


def _lines(db: Session, rnd: M17Round) -> list[M17RoundLine]:
    return list(db.exec(select(M17RoundLine).where(M17RoundLine.round_id == rnd.id)
                        .order_by(col(M17RoundLine.seq))).all())


def _open_part(db: Session, rnd: M17Round, part: str) -> None:
    if rnd.status != "open":
        raise RoundError("This round is finished. Start a new one from Communication Coach.")
    if part not in PARTS:
        raise RoundError("No such part.", 404)
    if part in _parts(db, rnd):
        raise RoundError("This part is already done in this round.")


def _save(db: Session, rnd: M17Round, part: str, status: str, result: dict, turn_pk=None) -> M17RoundPart:
    row = M17RoundPart(round_id=rnd.id, candidate_id=rnd.candidate_id, part=part, status=status, result=result,
                       turn_pk=turn_pk)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def _order(rnd: M17Round, key: str, n: int, kind: str = "") -> list[int]:
    """The order a question's options are shown in this round: position -> the bank's index. Shuffled per round, so
    the right answer is not always in the same place. A spot-the-error question keeps its parts in sentence order,
    and a correction keeps "as written" first, as the page says."""
    order = list(range(n))
    if kind == "error":
        return order
    rng = random.Random(f"{rnd.id}:{key}")
    if kind == "correction":
        rest = order[1:]
        rng.shuffle(rest)
        return [0, *rest]
    rng.shuffle(order)
    return order


def _orders(rnd: M17Round, part: str, questions) -> list[list[int]]:
    if part == "grammar":
        return [_order(rnd, g.id, len(g.options), g.kind) for g in questions]
    p = _passage(rnd, part)
    return [_order(rnd, f"{p.id}:{i}", len(q.options)) for i, q in enumerate(questions)]


def _choices(questions, answers: list[int | None], orders: list[list[int]]) -> tuple[list[dict], int, int]:
    """Answers arrive as positions in the order shown; each is checked against the bank's answer."""
    if len(answers) != len(questions):
        raise RoundError(f"Send one answer for each of the {len(questions)} questions (null for none).", 422)
    items, right, answered = [], 0, 0
    for q, chosen, order in zip(questions, answers, orders, strict=True):
        if chosen is not None and not 0 <= chosen < len(q.options):
            raise RoundError("An answer is not one of its options.", 422)
        ok = chosen is not None and order[chosen] == q.answer
        right += ok
        answered += chosen is not None
        items.append({"ask": getattr(q, "ask", None) or getattr(q, "text", ""),
                      "options": [q.options[i] for i in order],
                      "chosen": chosen, "answer": order.index(q.answer), "right": ok,
                      **({"evidence": q.evidence, "why": q.why, "kind": q.kind} if hasattr(q, "evidence") else {}),
                      **({"rule": q.rule, "kind": q.kind} if hasattr(q, "rule") else {})})
    return items, right, answered


def listening(db: Session, rnd: M17Round, answers: list[int | None], replays: int, heard: bool) -> M17RoundPart:
    _open_part(db, rnd, "listening")
    p = _passage(rnd, "listening")
    items, right, answered = _choices(p.questions, answers, _orders(rnd, "listening", p.questions))
    return _save(db, rnd, "listening", "done", {
        "title": p.title, "passage": p.text, "items": items, "right": right, "answered": answered,
        "of": len(items), "replays": max(0, replays), "heard": heard,
        "note": None if heard else "No voice was available, so the passage was read rather than heard."})


def reading(db: Session, rnd: M17Round, answers: list[int | None], reading_ms: int | None) -> M17RoundPart:
    _open_part(db, rnd, "reading")
    p = _passage(rnd, "reading")
    items, right, answered = _choices(p.questions, answers, _orders(rnd, "reading", p.questions))
    words = len(sp.words(p.text))
    timed = reading_ms is not None and reading_ms >= MIN_READING_MS
    wpm = round(words / (reading_ms / 60_000)) if timed else None
    note = None
    if not timed:
        note = "Reading time not measured."
    elif wpm > MAX_READING_WPM:
        wpm, note = None, "Answered faster than the passage can be read, so no reading speed is shown."
    return _save(db, rnd, "reading", "done", {
        "title": p.title, "items": items, "right": right, "answered": answered, "of": len(items),
        "words": words, "reading_ms": reading_ms if timed else None, "reading_wpm": wpm, "note": note})


def grammar(db: Session, rnd: M17Round, answers: list[int | None]) -> M17RoundPart:
    _open_part(db, rnd, "grammar")
    items, right, answered = _choices(_items(rnd), answers, _orders(rnd, "grammar", _items(rnd)))
    return _save(db, rnd, "grammar", "done", {"items": items, "right": right, "answered": answered,
                                              "of": len(items)})


def speaking(db: Session, reader: Reader, rnd: M17Round, payload: dict[str, Any],
             ingest: Callable, measures_of: Callable) -> M17RoundPart:
    """The answer is an ordinary M17 answer: stored, measured, with a timeline."""
    _open_part(db, rnd, "speaking")
    prompt = _prompt(rnd)
    row, _ = ingest(db, reader, {**payload, "source_module": "M17", "turn_id": f"round-{rnd.id}-speaking",
                                 "candidate_id": rnd.candidate_id, "question": prompt.text,
                                 "session_id": f"round-{rnd.id}"})
    got = measures_of(db, row.id)
    shown = {k: {"value": got[k].value, "unit": got[k].unit, "note": got[k].note} for k in SPEAKING_SHOWS if k in got}
    return _save(db, rnd, "speaking", "done", {"prompt": prompt.text, "modality": row.modality,
                                               "turn_id": row.turn_id, "measures": shown}, turn_pk=row.id)


def skip(db: Session, rnd: M17Round, part: str) -> M17RoundPart:
    """Skipped is recorded as skipped, without judgement, and never read as a weak part."""
    _open_part(db, rnd, part)
    return _save(db, rnd, part, "skipped", {})


# ---------------------------------------------------------------- the conversation
def _replies(lines: list[M17RoundLine]) -> list[M17RoundLine]:
    return [ln for ln in lines if ln.speaker == "student"]


def talk(db: Session, rnd: M17Round, payload: dict[str, Any], next_line: Callable | None = None) -> dict:
    """The student said something; the partner answers. After the last reply the partner closes and the part is done."""
    _open_part(db, rnd, "conversation")
    text = (payload.get("text") or "").strip()
    if not text:
        raise RoundError("Nothing was heard. Say it again, or type it.", 422)
    lines = _lines(db, rnd)
    modality = payload.get("modality") or ("spoken" if payload.get("duration_ms") else "typed")
    db.add(M17RoundLine(
        round_id=rnd.id, seq=len(lines) + 1, speaker="student", text=text, modality=modality,
        duration_ms=payload.get("duration_ms") if modality == "spoken" else None,
        wait_ms=payload.get("wait_ms") if modality == "spoken" else None,
        fillers_reliable=payload.get("recogniser") != "browser", asked_again=max(0, int(payload.get("asked_again") or 0))))
    db.commit()
    lines = _lines(db, rnd)
    replies = len(_replies(lines))
    topic, who = _topic(rnd), _partner(rnd)
    if replies >= CONVERSATION_REPLIES:
        return _close(db, rnd, lines)
    say = next_line or partner_mod.next_line
    line, by = say([(ln.speaker, ln.text) for ln in lines], topic, who, rnd.candidate_id, replies)
    db.add(M17RoundLine(round_id=rnd.id, seq=len(lines) + 1, speaker="partner", text=line, by=by))
    db.commit()
    return {"line": line, "by": by, "done": False, "replies_left": CONVERSATION_REPLIES - replies}


def end_talk(db: Session, rnd: M17Round) -> dict:
    """The student ended the conversation. With nothing said, the part is skipped, not failed."""
    _open_part(db, rnd, "conversation")
    lines = _lines(db, rnd)
    if not _replies(lines):
        _save(db, rnd, "conversation", "skipped", {})
        return {"line": None, "by": None, "done": True, "replies_left": 0, "result": None}
    return _close(db, rnd, lines)


def _close(db: Session, rnd: M17Round, lines: list[M17RoundLine]) -> dict:
    closing = partner_mod.CLOSING.format(topic=_topic(rnd).name)
    db.add(M17RoundLine(round_id=rnd.id, seq=len(lines) + 1, speaker="partner", text=closing, by="script"))
    db.commit()
    part = _save(db, rnd, "conversation", "done", conversation_measures(_lines(db, rnd), rnd))
    return {"line": closing, "by": "script", "done": True, "replies_left": 0, "result": part.result}


def conversation_measures(lines: list[M17RoundLine], rnd: M17Round, fluency_off: bool = False) -> dict:
    """Counted from the student's own lines. Missing is None with a note, never 0 (rule 2)."""
    mine = _replies(lines)
    theirs = [ln for ln in lines if ln.speaker == "partner"]
    counts = [len(sp.words(ln.text)) for ln in mine]
    total_mine, total_theirs = sum(counts), sum(len(sp.words(ln.text)) for ln in theirs)
    spoken = [ln for ln in mine if ln.modality == "spoken"]
    waits = [ln.wait_ms for ln in spoken if ln.wait_ms is not None]
    reliable = [ln for ln in spoken if ln.fillers_reliable]
    filler_words = sum(len(sp.words(ln.text)) for ln in reliable)
    fillers = sum(len(sp.filler_spans(ln.text)) for ln in reliable)
    out: dict[str, Any] = {
        "topic": _topic(rnd).name, "partner": _partner(rnd).name,
        "replies": len(mine),
        "talk_share": round(total_mine / (total_mine + total_theirs), 2) if total_mine + total_theirs else None,
        "mean_reply_words": round(total_mine / len(mine), 1) if mine else None,
        "longest_reply_words": max(counts) if counts else None,
        "short_replies": sum(1 for n in counts if n < 5),
        "questions_back": sum(1 for ln in mine if _ASKS_BACK.search(ln.text)),
        "asked_again": sum(ln.asked_again for ln in mine) + sum(1 for ln in mine if _SAY_AGAIN.search(ln.text)),
        "partner_by": sorted({ln.by for ln in theirs if ln.by}),
        "notes": {},
    }
    if not fluency_off:
        out["mean_wait_ms"] = round(sum(waits) / len(waits)) if waits else None
        out["fillers_per_100w"] = round(sp.per_100(fillers, filler_words), 2) if filler_words >= 10 else None
        if not waits:
            out["notes"]["mean_wait_ms"] = "Typed replies, or no timing: not measured."
        if filler_words < 10:
            out["notes"]["fillers_per_100w"] = ("Too few spoken words, or a recogniser that deletes um/uh: "
                                                "not counted.")
    return out


# ---------------------------------------------------------------- views
def _content(rnd: M17Round, part: str) -> dict:
    if part == "speaking":
        return {"prompt": _prompt(rnd).text, "limit_s": SPEAKING_LIMIT_S}
    if part in ("listening", "reading"):
        p = _passage(rnd, part)
        orders = _orders(rnd, part, p.questions)
        return {"title": p.title, "text": p.text,
                "questions": [{"ask": q.ask, "options": [q.options[i] for i in o]}
                              for q, o in zip(p.questions, orders, strict=True)]}
    if part == "grammar":
        items = _items(rnd)
        return {"items": [{"id": g.id, "kind": g.kind, "text": g.text, "options": [g.options[i] for i in o]}
                          for g, o in zip(items, _orders(rnd, "grammar", items), strict=True)]}
    return {"topic": _topic(rnd).name, "replies": CONVERSATION_REPLIES}


def view(db: Session, rnd: M17Round, fluency_off: bool = False) -> dict:
    done = _parts(db, rnd)
    lines = _lines(db, rnd)
    before = rnd.picks.get("seen_before", {})
    parts = []
    for name in PARTS:
        row = done.get(name)
        entry = {"part": name, "status": row.status if row else "todo", **_content(rnd, name)}
        if name == "grammar":
            entry["repeats"] = len(before.get("grammar", {}))
        else:
            entry["seen_in_round"] = before.get("topic" if name == "conversation" else name)
        if row is not None and row.status == "done":
            result = dict(row.result)
            if name == "conversation" and fluency_off:
                result.pop("mean_wait_ms", None)
                result.pop("fillers_per_100w", None)
                result.get("notes", {}).clear()
            entry["result"] = result
        if name == "listening" and row is None:
            entry.pop("text")                           # heard first; the passage is shown with the answers
            entry["say"] = _passage(rnd, name).text     # what the partner reads aloud
        if name == "conversation":
            entry["lines"] = [{"speaker": ln.speaker, "text": ln.text, "by": ln.by} for ln in lines]
        parts.append(entry)
    nxt = next((p["part"] for p in parts if p["status"] == "todo"), None)
    p = _partner(rnd)
    return {"id": str(rnd.id), "candidate_id": rnd.candidate_id, "number": rnd.number, "status": rnd.status,
            "started_at": rnd.started_at.isoformat(), "finished_at": rnd.finished_at.isoformat() if rnd.finished_at else None,
            "partner": {"persona": p.persona, "name": p.name},
            "partner_note": None if partner_mod.model_available(rnd.candidate_id) else partner_mod.NO_MODEL,
            "parts": parts, "next": nxt, "note": NO_TOTAL, "disposition": DISPOSITION}


def finish(db: Session, rnd: M17Round) -> M17Round:
    """Finished as it stands: a part not done stays "not done", and is never read as a weak one."""
    if rnd.status != "finished":
        rnd.status, rnd.finished_at = "finished", utcnow()
        db.add(rnd)
        db.commit()
        db.refresh(rnd)
    return rnd


def repeat_of(rnd: M17Round, part: str) -> bool:
    """Was this part, or any of it, something the student had in an earlier round?"""
    before = rnd.picks.get("seen_before", {})
    return bool(before.get("topic" if part == "conversation" else part))


def summary(part: M17RoundPart | None, repeat: bool = False) -> dict | None:
    if part is None:
        return None
    if part.status != "done":
        return {"status": part.status}
    r = part.result
    if part.part in ("listening", "reading", "grammar"):
        return {"status": "done", "right": r.get("right"), "of": r.get("of"), **({"repeat": True} if repeat else {})}
    if part.part == "speaking":
        m = r.get("measures", {})
        return {"status": "done", "words": m.get("word_count", {}).get("value"),
                "fillers_per_100w": m.get("fillers_per_100w", {}).get("value"),
                "parts_missed": m.get("parts_missed", {}).get("value"),
                "question_parts": m.get("question_parts", {}).get("value")}
    return {"status": "done", "replies": r.get("replies"), "talk_share": r.get("talk_share"),
            "questions_back": r.get("questions_back")}


def history(db: Session, candidate_id: str) -> dict:
    rows = list(db.exec(select(M17Round).where(M17Round.candidate_id == candidate_id)
                        .order_by(col(M17Round.number).desc())).all())
    out = []
    for r in rows:
        done = _parts(db, r)
        out.append({"id": str(r.id), "number": r.number, "status": r.status, "started_at": r.started_at.isoformat(),
                    "finished_at": r.finished_at.isoformat() if r.finished_at else None,
                    "topic": _topic(r).name, "partner": _partner(r).name,
                    "parts": {name: summary(done.get(name), repeat_of(r, name)) for name in PARTS}})
    return {"candidate_id": candidate_id, "started": len(rows),
            "finished": sum(1 for r in rows if r.status == "finished"), "rounds": out, "note": NO_TOTAL,
            "disposition": DISPOSITION}
