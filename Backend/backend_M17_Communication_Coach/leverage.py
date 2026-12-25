"""What to coach (plan §6.2): at most one primary and two secondary items, ranked by leverage, each quoting the student.

    leverage = severity x interview impact x coachability x (1 - recently coached)

Severity is the distance from the student's own best (and from a platform norm where one is documented). Weights are the
plan's table and are starting values. Communication is never scored: these numbers order a list and are never served."""
from __future__ import annotations

import re
from dataclasses import dataclass
from statistics import mean, median, pstdev

from . import speech_shim as sp
from . import star

MIN_ANSWERS = 3
GAP = 0.25
MIN_MS = 8_000                  # EC-17.5 (plan): a shorter spoken answer is not analysed or counted in a baseline
LONG_ANSWER = 1.5               # times the median length: too long to be anyone's "best" per-100-word rate
RECENT_DECAY = 0.3
PLATEAU_SESSIONS = 3
#: Platform norms, where one is documented (M06 delivery.py: FILLER_RATE and FAST_WPM). Nothing else is invented.
NORMS = {"fillers_per_100w": 6.0}
TYPICAL = {"fillers_per_100w": ("up to about 6 per 100 words is ordinary conversation", None, 6.0),
           "pace_wpm": ("over about 190 words a minute is hard to follow", None, 190.0)}
ASR_CLEAR = 0.8


@dataclass(frozen=True)
class Kind:
    concept: str
    measure: str
    impact: float
    coachability: float
    drill: str
    other_drill: str
    scale: float
    observation: str
    other_observation: str      # the new framing after a plateau (EC-17.13)
    why: str
    action: str


KINDS: dict[str, Kind] = {
    "star_incomplete": Kind("project_storytelling", "story_result", 1.0, 1.0, "star_rebuild", "tell_the_project", 1.0,
                            "Some of your stories stop before saying how they turned out.",
                            "Try starting from the ending: what changed because of you?",
                            "A panel remembers the result; without one the story sounds unfinished.",
                            "Rebuild one story and add the result in your own words."),
    "rambling": Kind("summarising_concisely", "run_on_sentences", 0.95, 0.8, "sixty_seconds", "three_sentences", 2.0,
                     "Several sentences run on past thirty-five words.",
                     "Think in three sentences: the answer, the reason, one example.",
                     "Listeners lose the point inside a long sentence.",
                     "Say it again with a full stop after each idea."),
    "ownership": Kind("project_storytelling", "ownership_share", 0.80, 0.8, "i_not_we", "tell_the_project", 0.5,
                      "Your project stories say \"we\" more than \"I\".",
                      "Pick one decision in the story that was yours, and lead with it.",
                      "A panel is hiring you, and cannot tell which part was yours.",
                      "Retell it saying what you did."),
    "start_lag": Kind("answer_structuring", "time_to_first_word_ms", 0.70, 0.6, "buy_thinking_time", "answer_first", 5000.0,
                      "You wait longer than your own best before you start.",
                      "Say the plan out loud first; the thinking can follow.",
                      "Panels often read a long silence as not knowing.",
                      "Practise one sentence that buys you thinking time."),
    "filler_density": Kind("filler_reduction", "fillers_per_100w", 0.65, 1.0, "pause_dont_fill", "hear_yourself", 5.0,
                           "Filler words come up often.",
                           "Listen for the one filler you use most, and leave only that one out.",
                           "Fillers crowd out the words that carry your answer.",
                           "Leave a silent beat where the filler was."),
    "long_pauses": Kind("pace_and_pausing", "pauses_over_1500ms", 0.50, 0.6, "pause_dont_fill", "buy_thinking_time", 3.0,
                        "You stop for over a second and a half more often than in your best answers.",
                        "Finish the sentence you are in before you think about the next.",
                        "Long stops break the thread a listener is following.",
                        "Say what you are thinking while you think it."),
}
_I = re.compile(r"(?<![a-z'])(?:i|i'm|i've|i'd|i'll|my)(?![a-z'])")
_WE = re.compile(r"(?<![a-z'])(?:we|we're|we've|we'd|we'll|our)(?![a-z'])")


def ownership_share(text: str) -> float | None:
    """Of the times the student said I or we, the share that were I. A share, so a longer answer cannot raise it."""
    low = sp.fold(text)
    i, we = len(_I.findall(low)), len(_WE.findall(low))
    return round(i / (i + we), 2) if i + we else None


def usable(record) -> bool:
    return record.spoken and (record.duration_ms is None or record.duration_ms >= MIN_MS)


def value(record, name: str):
    m = record.measures.get(name)
    v = m.value if m else None
    return float(v) if isinstance(v, bool) else v


@dataclass(frozen=True)
class Signal:
    signal: str
    leverage: float
    severity: float
    answers: tuple              # worst first: the evidence
    forced: bool = False        # EC-17.8: no story ever had a result

    @property
    def kind(self) -> Kind:
        return KINDS[self.signal]


def _comparable_length(record, spoken, measure: str) -> bool:
    if not measure.endswith("_per_100w"):
        return True
    counts = [m.value for r in spoken if (m := r.measures.get("word_count")) and m.value]
    mine = record.measures.get("word_count")
    return not (counts and mine and mine.value) or mine.value <= LONG_ANSWER * median(counts)


def gap(spoken: list, measure: str, scale: float) -> tuple[float, list] | None:
    """(distance from their own best, answers worst first), or None below three measured answers."""
    have = [(r, v) for r in spoken if (v := value(r, measure)) is not None]
    if len(have) < MIN_ANSWERS:
        return None
    vals = [v for _, v in have]
    best = min((v for r, v in have if _comparable_length(r, spoken, measure)), default=min(vals))
    g = (mean(vals) - best) / scale
    if measure in NORMS:
        g = max(g, (mean(vals) - NORMS[measure]) / scale)
    return g, [r for r, v in sorted(have, key=lambda p: -p[1]) if v > best or v > NORMS.get(measure, float("inf"))]


def _story_signals(spoken: list) -> list[tuple[str, float, list, bool]]:
    stories = [r for r in spoken if star.is_story(r.text)]
    if len(stories) < 2:            # one story is not a habit
        return []
    out = []
    unended = [r for r in stories if not any(p == "result" for _, _, p in star.segments(r.text))]
    share = len(unended) / len(stories)
    if share >= 0.5:
        out.append(("star_incomplete", share, unended, share == 1.0))
    shares = [(r, s) for r in stories if (s := ownership_share(r.text)) is not None]
    if shares and (sev := (0.5 - mean(s for _, s in shares)) / 0.5) >= GAP:
        out.append(("ownership", sev, [r for r, s in sorted(shares, key=lambda p: p[1]) if s < 0.5], False))
    return out


def rank(history: list, recent: tuple[str, ...] = ()) -> list[Signal]:
    """Signals worth coaching, best first. ``recent`` = primary signal of each earlier session, newest first."""
    spoken = [r for r in history if usable(r)]
    if len([r for r in history if r.spoken]) < MIN_ANSWERS:
        return []
    found: list[tuple[str, float, list, bool]] = []
    for name, k in KINDS.items():
        if name in ("star_incomplete", "ownership"):
            continue
        got = gap(spoken, k.measure, k.scale)
        if got and got[0] >= GAP and got[1]:
            found.append((name, got[0], got[1], False))
    found += _story_signals(spoken)
    out = []
    for name, sev, answers, forced in found:
        k = KINDS[name]
        decay = RECENT_DECAY if recent[:1] == (name,) else 0.0
        out.append(Signal(name, min(sev, 1.5) * k.impact * k.coachability * (1 - decay), sev, tuple(answers), forced))
    return sorted(out, key=lambda s: (not s.forced, -s.leverage))


def baselines(history: list) -> dict:
    """The student's own usual, once there are three answers; typical ranges, labelled, before that (FR-17.13)."""
    spoken = [r for r in history if usable(r)]
    out = {}
    for name in ("fillers_per_100w", "pace_wpm", "time_to_first_word_ms", "pauses_over_1500ms", "run_on_sentences"):
        vals = [v for r in spoken if (v := value(r, name)) is not None]
        if len(vals) >= MIN_ANSWERS:
            out[name] = {"kind": "yours", "usual": round(mean(vals), 2), "spread": round(pstdev(vals), 2), "answers": len(vals)}
        elif name in TYPICAL and any(name in r.measures for r in history):
            note, low, high = TYPICAL[name]
            out[name] = {"kind": "typical_range", "low": low, "high": high, "note": f"Typical range, not yours yet: {note}."}
    return out


#: How many of the latest answers the "English is not the issue" note looks at.
RECENT_ANSWERS = 5


def clear_but_loose(history: list, ranked: list[Signal]) -> bool:
    """The two halves of the note M17 knows by itself: structure or concision tops the list, and the words came through."""
    if not ranked or ranked[0].signal not in ("star_incomplete", "rambling"):
        return False
    heard = [r.asr_confidence for r in history if usable(r)][-RECENT_ANSWERS:]
    heard = [c for c in heard if c is not None]
    return len(heard) >= MIN_ANSWERS and mean(heard) >= ASR_CLEAR


def english_is_not_the_issue(history: list, ranked: list[Signal]) -> bool:
    """FR-17.15. Said only when all three hold, from evidence: content adequate (M13), the words came through clearly
    (M11's confidence), and what tops the list is structure or concision. Missing evidence means it is not said."""
    if not clear_but_loose(history, ranked):
        return False
    recent = [r for r in history if usable(r)][-RECENT_ANSWERS:]
    scored = [r.content_adequate for r in recent if r.content_adequate is not None]
    return len(scored) >= 2 and all(scored)


def plateaued(signal: str, logged: tuple[str, ...]) -> bool:
    """EC-17.13: the primary item for three sessions running (``logged`` newest first, current session included)."""
    return len(logged) >= PLATEAU_SESSIONS and all(s == signal for s in logged[:PLATEAU_SESSIONS])


def _caption(record, signal: str) -> tuple[int, int]:
    """The offsets of the words that show it: the counted span's sentence, else the answer's opening."""
    k = KINDS[signal]
    m = record.measures.get(k.measure)
    sents = sp.sentence_spans(record.text)
    if m and m.spans:
        at = m.spans[0][0]
        hit = next((s for s in sents if s.start <= at < s.end), None)
        if hit:
            return hit.start, hit.end
    if signal in ("star_incomplete", "ownership") and sents:
        return sents[-1].start, sents[-1].end
    first = sp.words(record.text)[:14]
    return (first[0].start, first[-1].end) if first else (0, len(record.text))


def evidence(sig: Signal) -> list[dict]:
    out = []
    for r in sig.answers[:3]:
        a, b = _caption(r, sig.signal)
        if not 0 <= a < b <= len(r.text):
            continue
        t = [(w.t_start_ms, w.t_end_ms) for w in r.words if w.end > a and w.start < b and w.t_start_ms is not None]
        out.append({"kind": "transcript_span", "turn_id": r.turn_id, "source_module": r.source_module,
                    "span": [a, b], "t_start_ms": t[0][0] if t else None, "t_end_ms": t[-1][1] if t else None,
                    "clip_uri": None, "caption": r.text[a:b]})
    return out


def items(history: list, ranked: list[Signal], logged: tuple[str, ...], drill_minutes) -> list[dict]:
    """The coaching items: <= 3, exactly one primary, and an item with no evidence is not an item (FR-17.1/2)."""
    out: list[dict] = []
    spoken = [r for r in history if usable(r)]
    for sig in ranked:
        ev = evidence(sig)
        if not ev:
            continue
        k = sig.kind
        stuck = not out and plateaued(sig.signal, logged)
        drill = k.other_drill if stuck else k.drill
        vals = [v for r in spoken if (v := value(r, k.measure)) is not None]
        compare = ({"usual": round(median(vals[:-1]), 2), "latest": round(vals[-1], 2), "measure": k.measure}
                   if len(vals) > MIN_ANSWERS else None)
        out.append({"rank": "secondary" if out else "primary", "signal": sig.signal, "concept": k.concept,
                    "observation": k.other_observation if stuck else k.observation, "why_it_matters": k.why,
                    "action": k.action, "evidence": ev, "drill_id": drill, "estimated_minutes": drill_minutes(drill),
                    "baseline_comparison": compare, "plateau": stuck})
        if len(out) == 3:
            break
    return out
