"""Profile fixture for M16 (D9): a pure articulation-gap student -- right answers, slow starts, rambling."""
from __future__ import annotations

from . import speech_shim as sp
from .measures import compute_measures
from .models import Turn, Word
from .profile import AnswerRecord

RAMBLE = ("so basically the thing is that a hash map has a table and then you hash the key and then it "
          "goes to a bucket and then if there is another key there then you chain them and then lookup "
          "is constant on average because the buckets stay small and then resizing keeps them small.")


def _spoken(text: str, start_ms: int) -> Turn:
    t, words = start_ms, []
    for w in sp.words(text):
        words.append(Word(w.start, w.end, t, t + 400))
        t += 400
    return Turn("M06", f"t{start_ms}", "fixture", text, words=tuple(words), question_end_ms=1000)


def articulation_gap_history(n: int = 5) -> list[AnswerRecord]:
    out = []
    for i in range(n):
        t = _spoken(RAMBLE, 7000 + i * 500)          # ~6-8 s before the first word
        out.append(AnswerRecord(t.turn_id, t.text, True, compute_measures(t)))
    return out
