"""Did the answer take up every part of the question? Checked in code, part by part, by words (rule 4).

Interviewers often ask two things at once ("What is a deadlock, and why does it happen?"), and answering only the
half you prepared is a listening slip, not a knowledge one. This splits a question into its parts and looks, for
each part, for a word of its own in the answer, or for the kind of sentence the part asks for (a reason for "why",
an example for "give an example", a comparison for "compare").

It reads words, not meaning, so it can only ever undercount: a part is "missed" only when the answer used none of
that part's own words and none of the sentence kind it asks for. A part with nothing of its own to look for is
"unclear" and is never counted against anyone.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from . import speech_shim as sp

_ASK = r"(?:what|why|how|when|where|which|who|whom|whose|is|are|do|does|did|can|could|would|should|will|have|has)"
#: After a bare comma, which/who/when usually start a clause of the same question ("a teacher, who ..."), not a new one.
_ASK_AFTER_COMMA = r"(?:what|why|how|do|does|did|can|could|would|should|will|is|are)"
#: Where one sentence holds two questions: ", and why ...", "; how ...", " and what ...", ", how ...".
#: A task joined on with "and": "Explain hashing and give an example".
_TASK = r"(?:explain|compare|give|name|list|define|walk|mention|contrast|outline|justify|say)"
_JOIN = re.compile(rf"(?:(?:,\s*(?:and|or|but)\s+|;\s*|\s+and\s+)(?=(?:{_ASK}|{_TASK})\b)|,\s+(?={_ASK_AFTER_COMMA}\b))",
                   re.IGNORECASE)
_SENTENCE = re.compile(r"[^.?!]+[.?!]?")
_INSTRUCT = re.compile(r"^\s*(?:describe|explain|tell|talk|give|compare|name|list|walk|share|mention|discuss|"
                       r"define|contrast|outline|justify|pick|think|imagine)\b", re.IGNORECASE)
#: Beside a question, "Talk about X." only sets the question up; "Compare A and B." is a part of its own.
_TASK_SENTENCE = re.compile(rf"^\s*{_TASK}\b", re.IGNORECASE)

_STOP = frozenset("""
a an the and or but if then than so as of to for in on at by with from into about over under after before up down out
i me my we us our you your yours he him his she her it its they them their this that these those there here
is are was were be been being am do does did done doing have has had having can could would should will shall may
might must what why how when where which who whom whose not no yes very really just also too much many more most
some any all each every one ones thing things something anything nothing tell talk describe explain give say said
make made get got go went like kind sort way lot bit well now ever never still yet own other another else
""".split())

_CUES = {
    "reason": re.compile(r"\b(?:because|since|so that|therefore|hence|which means|that means|as a result|due to|"
                         r"that's why|this is why|in order to|the reason|so i|so we|so it)\b", re.IGNORECASE),
    "example": re.compile(r"\b(?:for example|for instance|such as|e\.g\.|like when|once|one time|say you)\b",
                          re.IGNORECASE),
    "contrast": re.compile(r"\b(?:whereas|while|unlike|but|on the other hand|compared|instead|better|worse|rather)\b",
                           re.IGNORECASE),
    "would": re.compile(r"\b(?:would|i'd|we'd|next time|instead|if i|if we|i'll|i will)\b", re.IGNORECASE),
}


@dataclass(frozen=True)
class Part:
    text: str
    start: int                  # offsets into the question
    end: int
    state: str                  # covered | missed | unclear


def _cue(part: str) -> str | None:
    low = part.lower().strip()
    if low.startswith("why") or "what made you" in low or "reason" in low:
        return "reason"
    if "example" in low or "a time when" in low:
        return "example"
    if re.search(r"\b(?:compare|difference|differ|better than|versus|vs)\b", low):
        return "contrast"
    if re.search(r"\b(?:would you|what would|differently|change)\b", low):
        return "would"
    return None


def _content(text: str) -> list[str]:
    return [w.kind for w in sp.words(text) if w.kind not in _STOP and len(w.kind) >= 3]


def _same(a: str, b: str) -> bool:
    """learn / learnt / learning; differently / different. Short words must match whole."""
    n = min(5, len(a), len(b))
    return a == b if n < 4 else a[:n] == b[:n]


def split(question: str) -> list[tuple[int, int]]:
    """The parts of a question, as offsets. Question sentences when there are any, else instructions."""
    sentences = [(m.start(), m.end()) for m in _SENTENCE.finditer(question) if question[m.start():m.end()].strip()]
    asked = [s for s in sentences if question[s[0]:s[1]].rstrip().endswith("?")]
    tasks = [s for s in sentences if _TASK_SENTENCE.match(question[s[0]:s[1]])]
    if asked:
        chosen = sorted(set(asked) | set(tasks))
    else:
        chosen = [s for s in sentences if _INSTRUCT.match(question[s[0]:s[1]])] or sentences
    out: list[tuple[int, int]] = []
    for a, b in chosen:
        cut = a
        for m in _JOIN.finditer(question, a, b):
            out.append((cut, m.start()))
            cut = m.end()
        out.append((cut, b))
    trimmed = []
    for a, b in out:
        piece = question[a:b]
        lead = len(piece) - len(piece.lstrip())
        body = piece.strip().rstrip("?.!, ")
        if body:
            trimmed.append((a + lead, a + lead + len(body)))
    return trimmed


def check(question: str | None, answer: str) -> list[Part]:
    if not question:
        return []
    spans = split(question)
    texts = [question[a:b] for a, b in spans]
    words_of = [_content(t) for t in texts]
    said = _content(answer)
    out = []
    for i, (a, b) in enumerate(spans):
        others = {w for j, ws in enumerate(words_of) if j != i for w in ws}
        own = [w for w in words_of[i] if not any(_same(w, o) for o in others)]
        cue = _cue(texts[i])
        if any(_same(w, s) for w in own for s in said) or (cue and _CUES[cue].search(answer)):
            state = "covered"
        elif own or cue:
            state = "missed"
        else:
            state = "unclear"
        out.append(Part(texts[i], a, b, state))
    return out
