"""The communication card: where you started, where you are, what shows up, what to do next. Words and your own numbers.

Ideas taken from how English-proficiency platforms report (a baseline at the start, a re-check later, a card the student
keeps, a path through the practice in stages), kept inside this platform's rules:

  - **No score, no level, no rank, no class average** (rule 5, FR-17.27). Before and after on the student's own measures.
  - Only real interview and viva answers count toward the baseline and the re-check, never practice drills.
  - A rate per 100 words that fell only because the later answers were longer is not called an improvement.
  - A missing measure is "not measured", never zero.
"""
from __future__ import annotations

from datetime import datetime
from statistics import median
from typing import Any

from sqlmodel import Session, col, select

from .compare import compare
from .drills import BY_ID, CATALOGUE, FLUENCY_DRILLS
from .leverage import MIN_MS
from .models import DISPOSITION, Measure
from .tables import M17Attempt, M17DrillSession, M17Turn

BASELINE_ANSWERS = 3          # the first spoken answers are the baseline (the same count the profile needs)
RECHECK_ANSWERS = 3           # the latest spoken answers are the re-check, once they do not overlap the baseline

#: The measures a card compares, in the order a student reads them.
CARD_MEASURES = ("time_to_first_word_ms", "pace_wpm", "fillers_per_100w", "hedges_per_100w", "pauses_over_1500ms",
                 "run_on_sentences", "reasons_given", "mean_sentence_words", "ramble_flag")
UNITS = {"time_to_first_word_ms": "ms", "pace_wpm": "wpm", "fillers_per_100w": "per 100 words",
         "hedges_per_100w": "per 100 words", "pauses_over_1500ms": "count", "run_on_sentences": "count",
         "reasons_given": "count", "mean_sentence_words": "words", "ramble_flag": "bool", "word_count": "words"}

#: The path through the drills, in stages (plan: a course you move through, not a test you pass). Stage is guidance: any
#: drill can be started at any time.
STAGES = (
    ("foundation", "Foundation", "The basics of saying it clearly: answer first, keep it short, leave silent beats, buy "
     "thinking time.", ("answer_first", "sixty_seconds", "pause_dont_fill", "buy_thinking_time", "hear_yourself",
                         "three_sentences", "signpost")),
    ("intermediate", "Building", "Thinking out loud, weighing options, asking before answering, saying you do not know "
     "and what you would do.", ("clarify_first", "think_aloud", "trade_off", "i_dont_know_but", "re_answer", "star_rebuild",
                              "i_not_we", "explain_simply")),
    ("advanced", "Under pressure", "Telling a project story with numbers, holding your thread when cut in on, and "
     "answering against a clock.", ("tell_the_project", "hold_the_floor", "under_the_clock", "emphasis")),
)
STAGE_OF = {d: key for key, _, _, ds in STAGES for d in ds}

HOW_TO_READ = ("This card compares you with your own earlier answers only. It is not a score or a level, nobody else is "
               "shown, and a measure marked \"not measured\" means there was nothing to count, not a low result.")


def stage_of(drill_id: str) -> str:
    return STAGE_OF.get(drill_id, "intermediate")


def _real_answers(db: Session, candidate_id: str) -> list[M17Turn]:
    """Spoken interview and viva answers, oldest first. Practice drills (source M17) are not the baseline."""
    rows = db.exec(select(M17Turn).where(M17Turn.candidate_id == candidate_id, M17Turn.source_module != "M17",
                                         M17Turn.modality == "spoken").order_by(col(M17Turn.created_at))).all()
    return [r for r in rows if _length_ms(r) is None or _length_ms(r) >= MIN_MS]      # too short to analyse


def _length_ms(row: M17Turn) -> int | None:
    timed = [w for w in row.words or [] if w.get("a") is not None and w.get("b") is not None]
    return timed[-1]["b"] - timed[0]["a"] if len(timed) >= 2 else row.duration_ms


def _window(db: Session, rows: list[M17Turn], measures_of, hidden: frozenset[str] = frozenset()) -> dict[str, Measure]:
    """One typical value per measure over a window of answers: the middle value, so one odd answer cannot swing it."""
    per: dict[str, list[float]] = {}
    for r in rows:
        for name, m in measures_of(db, r.id).items():
            if name in (*CARD_MEASURES, "word_count") and m.value is not None:
                per.setdefault(name, []).append(float(m.value))
    out: dict[str, Measure] = {}
    for name in (*CARD_MEASURES, "word_count"):
        if name in hidden:
            continue
        vals = per.get(name)
        if vals:
            v = median(vals)
            out[name] = Measure(name, round(v, 2) if name != "ramble_flag" else round(v, 2), UNITS[name])
        else:
            out[name] = Measure(name, None, UNITS[name], "Not measured in these answers.")
    return out


def _iso(dt: datetime) -> str:
    return dt.date().isoformat()


def _describe(rows: list[M17Turn], measures: dict[str, Measure]) -> dict[str, Any]:
    return {"from": _iso(rows[0].created_at), "to": _iso(rows[-1].created_at), "answers": len(rows),
            "measures": {k: {"value": m.value, "unit": m.unit, "note": m.note} for k, m in measures.items()}}


def build_card(db: Session, candidate_id: str, profile, labels: dict[str, str], measures_of,
               hidden: frozenset[str] = frozenset()) -> dict[str, Any]:
    answers = _real_answers(db, candidate_id)
    n = len(answers)
    out: dict[str, Any] = {
        "candidate_id": candidate_id, "disposition": DISPOSITION, "how_to_read": HOW_TO_READ,
        "answers": {"spoken": n, "needed_for_baseline": BASELINE_ANSWERS,
                    "needed_for_recheck": BASELINE_ANSWERS + RECHECK_ANSWERS},
        "baseline": None, "latest": None, "changes": [], "changes_note": None,
    }
    if n < BASELINE_ANSWERS:
        out["changes_note"] = (f"Your baseline appears after {BASELINE_ANSWERS} spoken answers; you have {n}. "
                               "Nothing here counts against you.")
    else:
        first = answers[:BASELINE_ANSWERS]
        base = _window(db, first, measures_of, hidden)
        out["baseline"] = _describe(first, base)
        if n < BASELINE_ANSWERS + RECHECK_ANSWERS:
            more = BASELINE_ANSWERS + RECHECK_ANSWERS - n
            out["changes_note"] = (f"Your re-check appears after {more} more spoken answer{'s' if more != 1 else ''}, "
                                   "so it compares different answers from your baseline.")
        else:
            last = answers[-RECHECK_ANSWERS:]
            now = _window(db, last, measures_of, hidden)
            out["latest"] = _describe(last, now)
            deltas = compare(base, now, [m for m in CARD_MEASURES if m not in hidden])
            out["changes"] = [{"measure": d.measure, "label": labels.get(d.measure, d.measure), "before": d.before,
                               "after": d.after, "verdict": d.verdict} for d in deltas]
            if any(c["verdict"] == "longer_answer" for c in out["changes"]):
                out["changes_note"] = ("Some rates are lower only because your later answers are longer, so they are "
                                       "not counted as an improvement. Answer at a similar length to compare fairly.")

    states = {s.concept: s for s in profile.states}
    out["habits"] = {"seen": [c for c, s in states.items() if s.state == "seen"],
                     "steady": [c for c, s in states.items() if s.state == "steady"]}
    out["focus"] = ({"concept": profile.focus.concept, "quote": profile.focus.quote, "turn_id": profile.focus.turn_id}
                    if profile.focus else None)

    tried: dict[str, int] = {}
    for drill_id in db.exec(select(M17DrillSession.drill_id)
                            .join(M17Attempt, M17Attempt.session_id == M17DrillSession.id)
                            .where(M17Attempt.candidate_id == candidate_id)).all():
        tried[drill_id] = tried.get(drill_id, 0) + 1
    off = FLUENCY_DRILLS if hidden else frozenset()
    path = []
    for key, title, blurb, ids in STAGES:
        ids = [d for d in ids if d not in off]
        path.append({"stage": key, "title": title, "blurb": blurb,
                     "drills": [{"id": d, "name": BY_ID[d].name, "attempts": tried.get(d, 0), "done": tried.get(d, 0) > 0}
                                for d in ids]})
    offered = [d for d in CATALOGUE if d.id not in off]
    done = sum(1 for d in offered if tried.get(d.id))
    out["path"] = path
    out["drills_done"], out["drills_total"] = done, len(offered)
    out["next_drill"] = _next_drill(profile, tried, off)
    return out


def _next_drill(profile, tried: dict[str, int], off: frozenset[str]) -> dict[str, Any] | None:
    """The focus drill if there is one, else the first drill on the path not tried yet, else nothing (everything tried)."""
    if profile.focus and profile.focus.drill_id in BY_ID and profile.focus.drill_id not in off:
        d = BY_ID[profile.focus.drill_id]
        return {"id": d.id, "name": d.name, "why": "It targets the one habit that stands out in your answers."}
    for _, _, _, ids in STAGES:
        for d in ids:
            if not tried.get(d) and d not in off:
                return {"id": d, "name": BY_ID[d].name, "why": "The next one on the path you have not tried yet."}
    return None
