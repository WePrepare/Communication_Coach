# TEMPORARY VENDORED COPY of _proposed_core/ai_core/speech.py (guide Step 1).
# Do not edit here: edit the proposal and re-copy. Delete when Platform_Core ships ai_core.speech
# and import `from ai_core import speech` instead. tests/test_shim_is_the_proposal.py enforces the match.
"""Shared speaking counters — merged from M06 ``delivery.py`` and M20 ``speaking.py``.

PROPOSED for Platform_Core (``ai_core.speech``); lives in M17's repo until a tag ships it.

Why one module: M20's docstring says its filler count is "counted the way M06's delivery notes count them
... so a student sees one number on the platform, not two". Until now that was two copies of the same
regexes. This is the single copy, and it adds what M17 needs: **every counter returns character offsets**
into the text it was given (rule 1), and counts are derived from those spans, so a count and the words it
points at can never disagree.

What is deliberately NOT here: M06's ``note``/``summarise`` (live feedback wording) and M20's ``measure``/
``summary``/``trend`` (viva report shape). Those are each module's own reporting; they call this.

**Behaviour is preserved, not improved.** Where the two modules differ the difference is a parameter, and
where one has a quirk the quirk is kept and pinned by a test (see ``hedge_spans``). Changing a count changes
every student's trend, so that is a ``COUNTER_VERSION`` bump the platform decides — not a side effect of a merge.
"""

from __future__ import annotations

import itertools
import re
from collections import Counter
from dataclasses import dataclass

COUNTER_VERSION = "speech-1"

# ---- word lists (verbatim from M06 delivery.py / M20 speaking.py) -------------------------------------
_WORD = re.compile(r"[a-z']+")
_VOCAL = frozenset({"um", "umm", "uh", "uhh", "uhm", "er", "erm", "ah", "hmm"})
_LEXICAL = ("basically", "actually", "literally", "honestly")
_PHRASES = ("you know", "i mean", "kind of", "sort of")
#: "like" fills when commas fence it, when it opens a clause, or beside a vocal filler (M06's rule).
_LIKE_FILLER = re.compile(
    r"(?:(?:^|[.!?]\s+|,\s*)like\s*,)|(?:,\s*like\s+(?!this|that|a|an|the)\b)"
    r"|(?:\b(?:um|uh|er)\s*,?\s*like\b)|(?:^\s*like\b)"
    r"|(?:\b(?:and|so|but)\s+like\s*,)|(?:(?<!,\s)(?<!,)\blike\s*,?\s*(?:um|uh|er)\b)",
    re.IGNORECASE,
)
_LIKE_WORD = re.compile(r"\blike\b", re.IGNORECASE)
_RESTART = re.compile(
    r"\b(sorry|let me rephrase|let me start again|what i (?:mean|meant|wanted to say) is"
    r"|no,? wait|wait,? no|scratch that|i'?ll rephrase)\b",
    re.IGNORECASE,
)
#: Words a finished sentence does not end on.
_DANGLING = frozenset(
    ["and", "or", "but", "so", "because", "the", "a", "an", "of", "to", "with", "which", "that", "then", "if", "when", "is", "are", "was", "were", "like", "um", "uh"]
)
#: Saying less surely than one might. NOT "kind of"/"sort of": those are fillers, and a word counts once.
_HEDGES = (
    "i think", "i guess", "i believe", "i feel", "i suppose", "maybe", "perhaps",
    "probably", "possibly", "i'm not sure", "i am not sure", "not sure", "might be",
    "could be", "i don't know if", "if i remember", "if i'm right",
)  # fmt: skip
_REASONS = (
    "because", "since", "so that", "therefore", "hence", "which means", "that means",
    "as a result", "due to", "that's why", "this is why", "in order to", "so it",
)  # fmt: skip
_WARM_UP = frozenset({"um", "umm", "uh", "uhh", "uhm", "er", "erm", "ah", "hmm", "so", "well",
                      "okay", "ok", "like", "basically", "actually", "yeah", "right"})  # fmt: skip
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n+")
#: A sentence longer than this runs on (M20; M17 uses the same).
RUN_ON_WORDS = 35
#: Repeated words that are grammar, not restarts (M06).
_REPEAT_OK = ("that", "had")

#: Pace gates. The two modules differ; each keeps its own until the platform aligns them (open decision).
M06_PACE = {"min_ms": 3000, "strictly_over": True, "ndigits": 1}   # duration_s > 3, one decimal
M20_PACE = {"min_ms": 2000, "strictly_over": False, "ndigits": None}  # duration_ms >= 2000, whole number


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    kind: str

    def of(self, text: str) -> str:
        return text[self.start:self.end]


def fold(text: str) -> str:
    """Lower-case that never changes the length, so offsets into the result are offsets into ``text``.

    (``str.lower`` turns 'İ' into two characters; M06/M20 used it directly, which only matters for such
    letters. Here they are left alone — they are not in ``[a-z']`` either way.)"""
    return "".join(c.lower() if len(c.lower()) == 1 else c for c in text)


def words(text: str) -> list[Span]:
    """Every word, as M06 and M20 see words: runs of ``[a-z']`` in the lower-cased text."""
    return [Span(m.start(), m.end(), m.group()) for m in _WORD.finditer(fold(text))]


# ---- fillers ------------------------------------------------------------------------------------------
def _filler_spans_ordered(text: str) -> list[Span]:
    """Fillers in M06's counting order (vocal/lexical words, then phrases, then 'like'). The order is
    kept because ``Counter.most_common`` breaks ties by insertion — M06's ``top`` filler depends on it."""
    low = fold(text)
    out: list[Span] = []
    for m in _WORD.finditer(low):
        if m.group() in _VOCAL:
            out.append(Span(m.start(), m.end(), "um/uh"))
        elif m.group() in _LEXICAL:
            out.append(Span(m.start(), m.end(), m.group()))
    for phrase in _PHRASES:
        out += [Span(m.start(), m.end(), phrase) for m in re.finditer(rf"\b{phrase}\b", low)]
    for m in _LIKE_FILLER.finditer(text):
        inner = _LIKE_WORD.search(m.group())
        s = m.start() + inner.start() if inner else m.start()
        e = m.start() + inner.end() if inner else m.end()
        out.append(Span(s, e, "like"))
    return out


def filler_spans(text: str) -> list[Span]:
    return sorted(_filler_spans_ordered(text), key=lambda s: (s.start, s.end))


def fillers_in(text: str) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for s in _filler_spans_ordered(text):
        counts[s.kind] += 1
    return dict(counts)


# ---- repeats and restarts (M06) -----------------------------------------------------------------------
def _blank(low: str, unsure: list[tuple[int, int]]) -> str:
    chars = list(low)
    for a, b in unsure:
        for i in range(max(a, 0), min(b, len(chars))):
            chars[i] = " "
    return "".join(chars)


def repeat_spans(text: str, unsure: list[tuple[int, int]] | None = None) -> list[Span]:
    """A word said twice running ('the the'); the span is the second one. Stretches the recogniser was
    unsure of are blanked first: a doubled word inside a garbled stretch is the recogniser's."""
    toks = [(m.group(), m.start(), m.end()) for m in _WORD.finditer(_blank(fold(text), unsure or []))]
    return [Span(b[1], b[2], "repeat") for a, b in itertools.pairwise(toks)
            if a[0] == b[0] and a[0] not in _REPEAT_OK]


def restart_spans(text: str) -> list[Span]:
    return [Span(m.start(), m.end(), "restart") for m in _RESTART.finditer(text)]


# ---- hedges, reasons, framing (M20) -------------------------------------------------------------------
def _phrase_spans(text: str, phrases: tuple[str, ...], kind: str) -> list[Span]:
    low = fold(text)
    out: list[Span] = []
    for p in phrases:
        out += [Span(m.start(), m.end(), kind)
                for m in re.finditer(rf"(?<![a-z']){re.escape(p)}(?![a-z'])", low)]
    return sorted(out, key=lambda s: (s.start, s.end))


def hedge_spans(text: str) -> list[Span]:
    """KNOWN QUIRK, kept for parity: the list holds both "i'm not sure" and "not sure", so one "I'm not
    sure" is two spans (overlapping) and counts 2 — as M20 has always counted it. Pinned by a test. Fixing it
    lowers every student's hedge count, so it is a ``COUNTER_VERSION`` bump, not part of this merge."""
    return _phrase_spans(text, _HEDGES, "hedge")


def hedges_in(text: str) -> int:
    return len(hedge_spans(text))


def reason_spans(text: str) -> list[Span]:
    return _phrase_spans(text, _REASONS, "reason")


def sentence_spans(text: str) -> list[Span]:
    """Sentences that contain a word, as offsets into ``text`` (M20 split the stripped text)."""
    lead = len(text) - len(text.lstrip())
    body = text.strip()
    out, pos = [], 0
    for m in _SENTENCE_END.finditer(body):
        out.append((pos, m.start()))
        pos = m.end()
    out.append((pos, len(body)))
    return [Span(a + lead, b + lead, "sentence") for a, b in out if _WORD.search(fold(body[a:b]))]


def framing(text: str) -> dict:
    """How an answer is put together (M20's shape), counted from its words."""
    toks = words(text)
    sents = sentence_spans(text)
    lengths = [len(words(s.of(text))) for s in sents]
    return {
        "direct": bool(toks) and toks[0].kind not in _WARM_UP,
        "sentences": len(sents),
        "words_per_sentence": round(sum(lengths) / len(lengths), 1) if lengths else None,
        "run_on": sum(1 for n in lengths if n > RUN_ON_WORDS),
        "reasons": len(reason_spans(text)),
    }


def run_on_spans(text: str) -> list[Span]:
    return [Span(s.start, s.end, "run_on") for s in sentence_spans(text)
            if len(words(s.of(text))) > RUN_ON_WORDS]


def unfinished(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return False
    if stripped.endswith(("...", "…", "-", "—")):
        return True
    toks = _WORD.findall(stripped.lower())
    return bool(toks) and toks[-1] in _DANGLING and not stripped.endswith((".", "?", "!"))


# ---- numbers ------------------------------------------------------------------------------------------
def pace_wpm(word_count: int, duration_ms: float | None, *, min_ms: int, strictly_over: bool,
             ndigits: int | None) -> float | int | None:
    """Words per minute for a SPOKEN answer, or None. Pass ``M06_PACE`` or ``M20_PACE`` (see top)."""
    if not duration_ms or not word_count:
        return None
    if duration_ms <= min_ms if strictly_over else duration_ms < min_ms:
        return None
    return round(word_count / (duration_ms / 60000), ndigits)


def per_100(count: int, word_count: int) -> float | None:
    """A rate per hundred words, unrounded. ``None`` when there are no words — NOT 0.0 (rule 2).
    (M06's ``Delivery.filler_rate`` returns 0.0 there; moving M06 to this fixes it.)"""
    return 100.0 * count / word_count if word_count else None


__all__ = [
    "COUNTER_VERSION", "M06_PACE", "M20_PACE", "RUN_ON_WORDS", "Span", "filler_spans", "fillers_in",
    "fold", "framing", "hedge_spans", "hedges_in", "pace_wpm", "per_100", "reason_spans",
    "repeat_spans", "restart_spans", "run_on_spans", "sentence_spans", "unfinished", "words",
]
