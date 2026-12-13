"""STAR rebuild (plan §6.4, FR-17.5/6): the student's OWN clauses, reordered into Situation, Task, Action, Result.

No model: clauses are moved intact and nothing is added, so a missing part is a blank with a question, never invented.
The overlap check still runs, so any later phrasing step that rewrites is rejected."""
from __future__ import annotations

import re

from . import speech_shim as sp
from .moments import clauses

PARTS = ("situation", "task", "action", "result")
MIN_OVERLAP = 0.80
PROMPTS = {
    "situation": "Where were you, and what was going on?",
    "task": "What was yours to do?",
    "action": "What did you do?",
    "result": "How did it turn out? What was the number, or what changed?",
}
#: Checked in this order: a clause with a result is the result even if it also says what was done.
_RULES = (
    ("result", r"\b(?:as a result|which (?:led to|reduced|improved|meant)|that led to|this led to|ended up|in the end|"
               r"the result was|the outcome was|eventually|finally we|we (?:shipped|launched|finished|delivered|won)|"
               r"i (?:shipped|launched|finished|delivered|won)|so we were able|got (?:a |an )?(?:good )?(?:grade|offer|award)|"
               r"(?:reduced|increased|improved|cut|saved|grew|lowered|dropped)\b.{0,40}?\bby \d)"),
    ("task", r"\b(?:my (?:role|job|task|responsibility|part) was|i was (?:responsible|doing|in charge|assigned)|"
             r"i (?:had to|needed to|was asked to|owned)|we (?:had to|needed to)|the (?:goal|task|aim) was)\b"),
    ("action", r"\b(?:i (?:\w+ly )?(?:built|implemented|designed|decided|led|wrote|created|developed|set up|proposed|"
               r"refactored|optimi[sz]ed|fixed|introduced|added|tested|used|made|cut|moved|split|started|did|helped|"
               r"integrated|measured|changed|talked|asked)|so i |i took )"),
    ("situation", r"\b(?:when i was|there was|at my internship|during my|in my|our team|we were|the problem was|"
                  r"the situation was|the challenge was|at the time|semester|last (?:year|summer|month))\b"),
)
_LEAD = re.compile(r"^(?:(?:and|but|so|then|basically|actually|um+|uh+|er|well|okay|like|you know)\b[\s,]*)+", re.IGNORECASE)


def _label(clause: str) -> str | None:
    low = sp.fold(clause)
    return next((part for part, rule in _RULES if re.search(rule, low)), None)


def segments(text: str) -> list[tuple[int, int, str | None]]:
    """Every clause with its part (or None). Offsets into ``text``."""
    return [(a, b, _label(text[a:b])) for a, b in clauses(text)]


def is_story(text: str) -> bool:
    """A story has something that was the student's (a task or an action) and either a setting or an ending. Only
    stories owe a Result."""
    have = {p for _, _, p in segments(text) if p}
    return bool(have & {"action", "task"}) and bool(have & {"situation", "result"})


def word_overlap(rebuild: str, original: str) -> float:
    said = {w.kind for w in sp.words(original)}
    used = [w.kind for w in sp.words(rebuild)]
    return sum(1 for w in used if w in said) / len(used) if used else 0.0


def rebuild(text: str) -> dict:
    segs = segments(text)
    labelled = [{"start": a, "end": b, "text": text[a:b], "part": p} for a, b, p in segs]
    if not is_story(text):
        return {"story": False, "segments": labelled,
                "message": "This answer does not read as a story about something you did, so there is nothing to rebuild."}
    components: dict[str, str | None] = {}
    for part in PARTS:
        mine = [_LEAD.sub("", text[a:b]).strip(" ,") for a, b, p in segs if p == part]
        components[part] = " ".join(f"{c[0].upper()}{c[1:]}{'' if c[-1] in '.!?' else '.'}" for c in mine if c) or None
    overlap = word_overlap(" ".join(c for c in components.values() if c), text)
    verified = overlap >= MIN_OVERLAP
    missing = [p for p in PARTS if components[p] is None]
    return {"story": True, "segments": labelled, "components": components if verified else None,
            "missing": missing, "prompts": {p: PROMPTS[p] for p in missing},
            "word_overlap_ratio": round(overlap, 2), "verified": verified,
            "other": [s["text"] for s in labelled if s["part"] is None]}
