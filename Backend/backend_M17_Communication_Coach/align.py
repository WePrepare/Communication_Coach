"""Lay M11's word timings onto the transcript's characters (rule 1: offsets are the contract; time is derived).

M11's ``Word`` is ``{word, start_ms, end_ms, confidence}`` with no character offsets, so M17 finds each word in the text,
in order. A word it cannot find is left out (an unaligned word has no time) rather than guessed."""
from __future__ import annotations

import re
from collections.abc import Iterable

from . import speech_shim as sp
from .models import Word


def _norm(w: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", sp.fold(w))


def align_words(text: str, m11_words: Iterable[dict]) -> list[Word]:
    low, cursor, out = sp.fold(text), 0, []
    for w in m11_words:
        norm = _norm(str(w.get("word", "")))
        if not norm:
            continue
        m = re.compile(rf"(?<![a-z0-9']){re.escape(norm)}(?![a-z0-9'])").search(low, cursor)
        if m is None:
            continue
        out.append(Word(m.start(), m.end(), int(w["start_ms"]), int(w["end_ms"])))
        cursor = m.end()
    return out


def to_json(words: Iterable[Word]) -> list[dict]:
    return [{"s": w.start, "e": w.end, "a": w.t_start_ms, "b": w.t_end_ms} for w in words]


def from_json(rows: Iterable[dict]) -> tuple[Word, ...]:
    return tuple(Word(r["s"], r["e"], r.get("a"), r.get("b")) for r in rows)
