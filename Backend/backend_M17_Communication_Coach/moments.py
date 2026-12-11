"""The moments on a timeline (plan §6.1): filler clusters, stretches that repeat, where the best point landed and where a
listener may have drifted. Counted in code from the transcript and word times; no model."""
from __future__ import annotations

import re

from . import speech_shim as sp

CLUSTER_MS = 4_000          # two or more fillers this close are one moment
CLIP_MS = 6_000             # a "hear your moments" window
NEW_WORD_RATE = 0.2         # below this a clause says almost nothing new (starting value, untuned)
MIN_CONTENT_WORDS = 5       # too short a clause cannot be judged repetitive
LONG_REPEAT_MS = 20_000
DRIFT_MS = 60_000
#: Soft on purpose (plan §15, decision 1): general guidance, never a measured fact about a particular panel.
ATTENTION_NOTE = ("Most panels start to disengage around a minute or when an answer circles. This is general interview "
                  "guidance, not something measured about your panel.")

_CLAUSE_BREAK = re.compile(r"(?<=[.!?])\s+|\n+|(?:,\s*|\s+)(?=(?:and then|and|but|so)\s)", re.IGNORECASE)
_STOP = frozenset(
    "the a an and or but so then that this these those it its is are was were be been being of to in on for with at by "
    "from as we i you he she they them our my your their there here have has had do does did will would can could "
    "should just very also like um uh basically actually what which who when how why if because".split())


def clauses(text: str) -> list[tuple[int, int]]:
    """Sentences, with long run-ons also cut where they chain on 'and', 'but', 'so'. Offsets into ``text``."""
    cuts, pos = [], 0
    for m in _CLAUSE_BREAK.finditer(text):
        cuts.append((pos, m.start()))
        pos = m.end()
    cuts.append((pos, len(text)))
    out = []
    for a, b in cuts:
        piece = text[a:b]
        a2, b2 = a + len(piece) - len(piece.lstrip()), a + len(piece.rstrip())
        if a2 < b2 and sp.words(text[a2:b2]):
            out.append((a2, b2))
    return out


def repetition_spans(text: str) -> list[tuple[int, int]]:
    """Clauses that add almost no new content word. Long is not rambling; circling is (plan §3.2)."""
    seen: set[str] = set()
    out = []
    for a, b in clauses(text):
        content = [w.kind for w in sp.words(text[a:b]) if len(w.kind) > 2 and w.kind not in _STOP]
        if len(content) >= MIN_CONTENT_WORDS and seen:
            if len(set(content) - seen) / len(content) < NEW_WORD_RATE:
                out.append((a, b))
        seen.update(content)
    return out


def clusters(times: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
    """[(start, end, t_ms)] of single fillers -> [(start, end, count)] where two or more fall within four seconds."""
    out, group = [], []
    for item in sorted(times, key=lambda x: x[2]):
        if group and item[2] - group[0][2] > CLUSTER_MS:
            if len(group) >= 2:
                out.append((group[0][0], group[-1][1], len(group)))
            group = []
        group.append(item)
    if len(group) >= 2:
        out.append((group[0][0], group[-1][1], len(group)))
    return out


def markers(repeats: list[tuple[int, int]], key_points: list[int]) -> tuple[int | None, int | None]:
    """(best_content_moment_ms, attention_risk_ms). ``repeats`` = [(t_start, t_end)], ``key_points`` = their start times.

    The best moment is the LATEST key point (M13 sends no weights). The drift marker fires only when content comes after
    it: rambling at the end is a concision problem, not a missed point."""
    best = max(key_points, default=None)
    run_start, run_end, long_run = None, None, None
    for a, b in sorted(repeats):
        if run_start is None or a - run_end > 2_000:
            run_start = a
        run_end = b
        if long_run is None and run_end - run_start > LONG_REPEAT_MS:
            long_run = run_start
    risk = min(x for x in (long_run, DRIFT_MS) if x is not None)
    return best, (risk if best is not None and best > risk else None)
