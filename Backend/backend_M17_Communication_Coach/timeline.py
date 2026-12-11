"""Fused timeline (FR-17.4, guide Step 4). Every mark carries character offsets into the stored
transcript and its surface text; ``t_ms`` is derived from word alignment at read time (EC-17.9)."""
from __future__ import annotations

import itertools

from . import moments
from . import speech_shim as sp
from .measures import PAUSE_MS, outside
from .models import Mark, Timeline, Turn, Word


def _t_ms(words: tuple[Word, ...], start: int) -> int | None:
    """Time of the word containing (or next after) char offset ``start``."""
    for w in words:
        if w.end > start and w.t_start_ms is not None:
            return w.t_start_ms
    return None


def _t_end(words: tuple[Word, ...], start: int, end: int) -> int | None:
    ends = [w.t_end_ms for w in words if w.end > start and w.start < end and w.t_end_ms is not None]
    return ends[-1] if ends else None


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
        return Mark(lane, kind, s, e, text[s:e], _t_ms(words, s), label, _t_end(words, s, e))

    lanes["words"] = tuple(mark("words", "word", w.start, w.end) for w in sp.words(text))

    d: list[Mark] = []
    if not spoken:
        omitted["delivery"] = "Typed answer: pauses, fillers and restarts are not measured."
        d += [mark("delivery", "hedge", h.start, h.end) for h in _outermost(sp.hedge_spans(text))]  # text only
    else:
        skip = turn.non_english_spans
        d += [mark("delivery", "hedge", h.start, h.end) for h in _outermost(outside(sp.hedge_spans(text), skip))]
        if not turn.filler_coaching_off:           # switched off: no fluency mark, and no note about its absence
            if turn.fillers_reliable:
                found = [mark("delivery", "filler", f.start, f.end) for f in outside(sp.filler_spans(text), skip)]
                if not turn.fillers_disputed:
                    d += found
                    d += [mark("delivery", "filler_cluster", a, b, f"{n} fillers close together") for a, b, n in
                          moments.clusters([(m.start, m.end, m.t_ms) for m in found if m.t_ms is not None])]
            else:
                omitted["delivery"] = ("This recogniser deletes um/uh, so fillers are not shown; "
                                       "pauses and hedges still are.")
            d += [mark("delivery", "restart", r.start, r.end)
                  for r in outside(sp.repeat_spans(text) + sp.restart_spans(text), skip)]
            d += [mark("delivery", "repetition", a, b, "little here is new") for a, b in moments.repetition_spans(text)
                  if not any(x <= a < y for x, y in skip)]
            timed = [w for w in words if w.t_start_ms is not None and w.t_end_ms is not None]
            for a, b in itertools.pairwise(timed):
                if b.t_start_ms - a.t_end_ms > PAUSE_MS:
                    d.append(Mark("delivery", "pause", a.end, b.start, text[a.end:b.start], a.t_end_ms, None, b.t_start_ms))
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
    times = [w for w in words if w.t_start_ms is not None and w.t_end_ms is not None]
    duration = times[-1].t_end_ms if times else None
    lead = None
    if times and turn.question_end_ms is not None and not turn.filler_coaching_off:
        lead = max(0, times[0].t_start_ms - turn.question_end_ms)
    # Positions are measured from the first word, so "around a minute" means a minute of speaking.
    zero = times[0].t_start_ms if times else 0
    best, risk = moments.markers(
        [(m.t_ms - zero, m.t_end_ms - zero) for m in lanes["delivery"]
         if m.kind == "repetition" and m.t_ms is not None and m.t_end_ms is not None],
        [m.t_ms - zero for m in lanes.get("key_points", ()) if m.t_ms is not None])
    return Timeline(turn.turn_id, sp.COUNTER_VERSION, lanes, omitted, duration_ms=duration, lead_time_ms=lead,
                    best_content_moment_ms=None if best is None else best + zero,
                    attention_risk_ms=None if risk is None else risk + zero)


def mark_resolves(m: Mark, text: str) -> bool:
    """AC-17.1: the mark's offsets point at exactly the words it claims."""
    return 0 <= m.start < m.end <= len(text) and text[m.start:m.end] == m.surface
