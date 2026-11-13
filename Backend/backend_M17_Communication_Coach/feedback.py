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
