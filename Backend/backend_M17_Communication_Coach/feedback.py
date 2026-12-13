"""Feedback writer (FR-17.13, rule 4): diagnosis is computed in code; a model only phrases numbered facts.
A line is cut if it cites no fact, states a number the facts lack, or judges accent. Model off => numbers only."""
from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

CITE = re.compile(r"\[(\d+)\]")
NUMBER = re.compile(r"\d+(?:\.\d+)?")
ACCENT = re.compile(r"\b(accent|accented|pronunciation|pronounce|native speaker|foreign|twang|"
                    r"mispronounc\w*|sounds? (?:indian|british|american))\b", re.IGNORECASE)

# A number written as words is still a number (rule 4): "one fewer than before" states 1, which the facts may not hold.
_UNITS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen".split())}
_TENS = {w: 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
_WORDS = {**_UNITS, **_TENS, "hundred": 100}
_WORD = re.compile(r"\b(" + "|".join(sorted(_WORDS, key=len, reverse=True)) + r")\b", re.IGNORECASE)
_GAP = re.compile(r"^[\s\-‐-―]+$")              # a space or a hyphen of any kind ("ninety‑six")
_GAP_AND = re.compile(r"^\s+and\s+$", re.IGNORECASE)      # "a hundred and forty": "and" only follows "hundred"
_NEXT_WORD = re.compile(r"[A-Za-z]+")
# A quantity that is not on the facts however it is spelled: a ratio, a share, a fraction.
_DERIVED = re.compile(r"%|\b(twice|thrice|double[ds]?|doubling|triple[ds]?|tripling|half|halved|halving|"
                      r"percent|percentage|per\s+cent)\b", re.IGNORECASE)
# "one" is also a pronoun and a determiner ("a brief one", "one habit"): it counts only where something is counted.
_ONE_BEFORE = {"by", "to", "from", "than", "just", "only", "exactly", "about", "around", "over", "under", "between",
               "nearly", "almost", "with", "and", "or"}
_ONE_NOT_BEFORE_NEXT = {"of", "thing", "habit", "way", "that", "which", "who", "else", "area", "aspect", "point"}
_ONE_COUNTS_NEXT = {"more", "fewer", "less", "extra", "additional", "time", "times", "sentence", "sentences", "pause",
                    "pauses", "reason", "reasons", "restart", "restarts", "filler", "fillers", "hedge", "hedges",
                    "word", "words", "second", "seconds", "minute", "minutes", "run", "stop", "stops"}


def _joins(prev: str, nxt: str, gap: str) -> bool:
    """Do two number words make ONE number ("ninety six", "two hundred", "hundred and forty")?"""
    plain = bool(_GAP.match(gap))
    if prev in _TENS:
        return nxt in _UNITS and 0 < _UNITS[nxt] < 10 and plain
    if prev in _UNITS and 0 < _UNITS[prev] < 10:
        return nxt == "hundred" and plain
    if prev == "hundred":
        return (nxt in _TENS or (nxt in _UNITS and _UNITS[nxt] > 0)) and (plain or bool(_GAP_AND.match(gap)))
    return False


def _one_is_a_number(text: str, start: int, end: int) -> bool:
    before = _NEXT_WORD.findall(text[:start])[-1:]
    after = _NEXT_WORD.search(text, end)
    before, after = (before[0].lower() if before else ""), (after.group(0).lower() if after else "")
    return after in _ONE_COUNTS_NEXT or (before in _ONE_BEFORE and after not in _ONE_NOT_BEFORE_NEXT)


def _spoken_numbers(text: str) -> list[float]:
    """The numbers written out in words in `text`: "six" -> 6, "ninety-six" -> 96, "a hundred and forty" -> 140."""
    found = [(m.group(0).lower(), m.start(), m.end()) for m in _WORD.finditer(text)]
    groups: list[list[tuple[str, int, int]]] = []
    for tok in found:
        if groups and _joins(groups[-1][-1][0], tok[0], text[groups[-1][-1][2]:tok[1]]):
            groups[-1].append(tok)
        else:
            groups.append([tok])
    out = []
    for g in groups:
        if len(g) == 1 and g[0][0] == "one" and not _one_is_a_number(text, g[0][1], g[0][2]):
            continue
        value = 0
        for word, _, _ in g:
            value = (value or 1) * 100 if word == "hundred" else value + _WORDS[word]
        out.append(float(value))
    return out


def _states_number_in_words(text: str, allowed: set[str]) -> bool:
    """True if `text` writes a derived quantity (twice, half, percent) or a number in words the cited facts do not hold."""
    if _DERIVED.search(text):
        return True
    held = {float(n) for n in allowed}
    return any(v not in held for v in _spoken_numbers(text))


@dataclass(frozen=True)
class Fact:
    id: int
    text: str                     # e.g. "Fillers per 100 words: 7.4 (was 11.1)"
    numbers: frozenset[str]


def make_fact(fid: int, text: str) -> Fact:
    return Fact(fid, text, frozenset(NUMBER.findall(text)))


def check_line(line: str, facts: list[Fact]) -> str | None:
    """None if the line may be shown, else the reason it is cut."""
    by_id = {f.id: f for f in facts}
    cited = [int(c) for c in CITE.findall(line)]
    if not cited or any(c not in by_id for c in cited):
        return "cites no fact"
    if ACCENT.search(line):
        return "judges accent"
    allowed = set().union(*(by_id[c].numbers for c in cited))
    if any(n not in allowed for n in NUMBER.findall(CITE.sub("", line))):
        return "states a number its facts lack"
    if _states_number_in_words(CITE.sub("", line), allowed):
        return "states a number its facts lack"
    if len(re.sub(r"\W+", " ", CITE.sub("", line)).split()) < 4:
        return "praise without content"
    return None


def write_feedback(facts: list[Fact], generate: Callable[[list[Fact]], list[str]] | None = None) -> list[str]:
    """``generate`` is the model (via ai_core.models.resolve("generation") in the real module); None = off."""
    numbers_only = [f"{f.text} [{f.id}]" for f in facts]
    if generate is None:
        return numbers_only
    try:
        lines = [ln for ln in generate(facts) if check_line(ln, facts) is None]
    except Exception:  # noqa: BLE001                     # a model failure narrows scope, never quality
        return numbers_only
    return lines or numbers_only
