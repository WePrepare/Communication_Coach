"""Fused timeline (FR-17.4, guide Step 4). Every mark carries character offsets into the stored
transcript and its surface text; ``t_ms`` is derived from word alignment at read time (EC-17.9)."""
from __future__ import annotations

import itertools

from . import speech_shim as sp
from .measures import PAUSE_MS, outside
from .models import Mark, Timeline, Turn, Word


def _t_ms(words: tuple[Word, ...], start: int) -> int | None:
    """Time of the word containing (or next after) char offset ``start``."""
    for w in words:
        if w.end > start and w.t_start_ms is not None:
            return w.t_start_ms
    return None


def _outermost(spans):
    """Overlapping spans (M20 counts "i'm not sure" and "not sure" separately) draw as the longest one."""
    out = []
    for sp_ in sorted(spans, key=lambda x: (x.start, -(x.end - x.start))):
        if not out or sp_.start >= out[-1].end:
            out.append(sp_)
    return out


def build_timeline(turn: Turn, evaluation: dict | None = None, m12: dict | None = None) -> Timeline:
    text, spoken = turn.text, turn.modality == "spoken"
    words = turn.words if spoken else ()
    omitted: dict[str, str] = {}
    lanes: dict[str, tuple[Mark, ...]] = {}

    def mark(lane, kind, s, e, label=None):
        return Mark(lane, kind, s, e, text[s:e], _t_ms(words, s), label)

    lanes["words"] = tuple(mark("words", "word", w.start, w.end) for w in sp.words(text))

    d: list[Mark] = []
    if not spoken:
        omitted["delivery"] = "Typed answer: pauses, fillers and restarts are not measured."
        d += [mark("delivery", "hedge", h.start, h.end) for h in _outermost(sp.hedge_spans(text))]  # text only
    else:
        skip = turn.non_english_spans
        d += [mark("delivery", "hedge", h.start, h.end) for h in _outermost(outside(sp.hedge_spans(text), skip))]
        if turn.filler_coaching_off:
            omitted["delivery"] = "Filler and restart coaching is switched off."
        else:
            if turn.fillers_reliable:
                d += [mark("delivery", "filler", f.start, f.end) for f in outside(sp.filler_spans(text), skip)]
            else:
                omitted["delivery"] = ("This recogniser deletes um/uh, so fillers are not shown; "
                                       "pauses and hedges still are.")
            d += [mark("delivery", "restart", r.start, r.end)
                  for r in outside(sp.repeat_spans(text) + sp.restart_spans(text), skip)]
        timed = [w for w in words if w.t_start_ms is not None and w.t_end_ms is not None]
        for a, b in itertools.pairwise(timed):
            if b.t_start_ms - a.t_end_ms > PAUSE_MS:
                d.append(Mark("delivery", "pause", a.end, b.start, text[a.end:b.start], a.t_end_ms))
    lanes["delivery"] = tuple(sorted(d, key=lambda m: (m.start, m.end)))

    if evaluation and evaluation.get("key_points"):
        lanes["key_points"] = tuple(
            mark("key_points", "key_point", kp["start"], kp["end"], kp.get("label"))
            for kp in evaluation["key_points"] if kp.get("covered", True))
    else:
        omitted["key_points"] = ((evaluation or {}).get("omitted_reason")
                                 or "This answer was not scored on content, so key points are not shown.")

    if m12:
        lanes["m12"] = ()   # lane shape lands with M12 (FR-17.19, P2)
    else:
        omitted["m12"] = "Camera/voice-signal lane is not available."
    return Timeline(turn.turn_id, sp.COUNTER_VERSION, lanes, omitted)


def mark_resolves(m: Mark, text: str) -> bool:
    """AC-17.1: the mark's offsets point at exactly the words it claims."""
    return 0 <= m.start < m.end <= len(text) and text[m.start:m.end] == m.surface
