"""Per-answer delivery measures, computed in code (rule 4, FR-17.2). No model anywhere here.

Missing is ``None`` with a ``note`` saying why, never 0 (rule 2). Rates are per 100 words (FR-17.24).
All counting is the platform's shared counters (``speech_shim`` -> ``ai_core.speech``), so one number holds
across M06, M20 and M17 (FR-17.3).
"""
from __future__ import annotations

import itertools

from . import grammar, parts
from . import speech_shim as sp
from .detectors import PRESENCE
from .leverage import ownership_share
from .models import Measure, Turn

MIN_WORDS_FOR_RATES = 10      # EC-17.4: a few words are excluded from pace/filler rates
PAUSE_MS = 1500               # pauses > 1.5 s (spec section C)
SPEECH_ONLY = ("pace_wpm", "time_to_first_word_ms", "pauses_over_1500ms",
               "fillers_per_100w", "restarts")
#: What the fluency switch removes altogether. Removed, not nulled: a "switched off" note would explain the gap to
#: whoever is looking.
FLUENCY = SPEECH_ONLY


def outside(spans, skip):
    """Spans not starting inside a code-switched stretch (EC-17.5): Hinglish is never a filler or an error."""
    return [s for s in spans if not any(a <= s.start < b for a, b in skip)]


def _m(name, value, unit, note=None, spans=()):
    return Measure(name, value, unit, note, tuple(spans))


def _missing(name, unit, why):
    return Measure(name, None, unit, why)


def _recovered(turn: Turn) -> Measure:
    """Did the student get back to their point after someone cut in? From M14's floor evidence (FR-17.18). Missing when
    nobody reported it, nobody cut in, or the answer was typed: there was nothing to recover from, so nothing to say."""
    if turn.modality != "spoken" or turn.cut_ins is None:
        return _missing("recovered_after_cut_in", "bool", "No floor evidence for this answer.")
    if not turn.cut_ins:
        return _missing("recovered_after_cut_in", "bool", "No one cut in.")
    return Measure("recovered_after_cut_in", any(ok for _, ok in turn.cut_ins), "bool")


def _floor(turn: Turn) -> dict[str, Measure]:
    """A group discussion's floor, as M14 counted it (FR-17.18). Missing when M14 did not report it. Neither is
    read as good or bad by itself: a quiet share in a loud group is not a fault, so these are shown, never coached."""
    if turn.floor_share is None:
        share = _missing("floor_share", "share", "No group-discussion floor evidence for this answer.")
    else:
        share = _m("floor_share", round(min(1.0, max(0.0, float(turn.floor_share))), 3), "share")
    if turn.missed_entries is None:
        missed = _missing("missed_entries", "count", "No group-discussion floor evidence for this answer.")
    else:
        missed = _m("missed_entries", max(0, int(turn.missed_entries)), "count")
    return {"floor_share": share, "missed_entries": missed}


def _parts(turn: Turn) -> dict[str, Measure]:
    """How many parts the question had, and how many the answer used none of the words of (parts.py)."""
    if not turn.question:
        why = "The question was not sent with this answer."
        return {"question_parts": _missing("question_parts", "count", why),
                "parts_missed": _missing("parts_missed", "count", why)}
    found = parts.check(turn.question, turn.text)
    if len(found) < 2:
        why = "A one-part question."
        return {"question_parts": _m("question_parts", len(found) or 1, "count"),
                "parts_missed": _missing("parts_missed", "count", why)}
    missed = [p for p in found if p.state == "missed"]
    note = ("Checked by words, not meaning. Missed: " + "; ".join(f'"{p.text}"' for p in missed)
            if missed else "Checked by words, not meaning.")
    return {"question_parts": _m("question_parts", len(found), "count"),
            "parts_missed": _m("parts_missed", len(missed), "count", note=note)}


def _grammar(turn: Turn) -> dict[str, Measure]:
    """Only for a typed answer from a student who switched the check on; otherwise not there at all."""
    if not (turn.grammar_check_on and turn.modality == "typed"):
        return {}
    slips = grammar.check(turn.text, turn.non_english_spans)
    return {"grammar_slips": _m("grammar_slips", len(slips), "count",
                                note="Fixed rules for written English; they miss more than they find.",
                                spans=[(s.start, s.end) for s in slips])}


def _mostly_other(turn: Turn) -> bool:
    """An answer mostly in another language: a rate over its English scraps would mean nothing (plan EC-17.6)."""
    covered = sum(max(0, b - a) for a, b in turn.non_english_spans)
    return covered > len(turn.text) / 2


def _off(spans):
    return [(s.start, s.end) for s in spans]


def compute_measures(turn: Turn) -> dict[str, Measure]:
    text = turn.text
    n = len(sp.words(text))
    typed = turn.modality == "typed"
    short = n < MIN_WORDS_FOR_RATES
    skip = turn.non_english_spans
    out: dict[str, Measure] = {"word_count": _m("word_count", n, "words")}
    out["short_answer"] = _m("short_answer", short, "bool")

    # --- speech-only measures: a typed answer has NO value here (AC-17.2) ---
    if typed:
        for name, unit in (("pace_wpm", "wpm"), ("time_to_first_word_ms", "ms"),
                           ("pauses_over_1500ms", "count"), ("fillers_per_100w", "per 100 words"),
                           ("restarts", "count")):
            out[name] = _missing(name, unit, "Typed answer: not measured.")
    else:
        timed = [w for w in turn.words if w.t_start_ms is not None and w.t_end_ms is not None]
        # pace: spoken answers only, needs timings and enough words. Gate = M20's (open decision, TODO).
        # Word timings when M11's were sent; otherwise the room's own duration, as M06 and M20 do.
        spoken_ms = (timed[-1].t_end_ms - timed[0].t_start_ms) if len(timed) >= 2 else turn.duration_ms
        pace = sp.pace_wpm(n, spoken_ms, **sp.M20_PACE)
        if short:
            out["pace_wpm"] = _missing("pace_wpm", "wpm", "Too few words for a rate.")
        elif pace is None:
            out["pace_wpm"] = _missing("pace_wpm", "wpm", "No usable word timings for this answer.")
        else:
            out["pace_wpm"] = _m("pace_wpm", pace, "wpm")
        # wait before answering counts from the end of the question (FR-17.24)
        if timed and turn.question_end_ms is not None:
            out["time_to_first_word_ms"] = _m("time_to_first_word_ms",
                                              max(0, timed[0].t_start_ms - turn.question_end_ms), "ms")
        elif turn.silence_ms is not None:                  # the room measured question end -> first word itself
            out["time_to_first_word_ms"] = _m("time_to_first_word_ms", max(0, int(turn.silence_ms)), "ms")
        else:
            out["time_to_first_word_ms"] = _missing("time_to_first_word_ms", "ms",
                                                    "No timing for the question end or first word.")
        if len(timed) >= 2:
            gaps = [(a, b) for a, b in itertools.pairwise(timed) if b.t_start_ms - a.t_end_ms > PAUSE_MS]
            out["pauses_over_1500ms"] = _m("pauses_over_1500ms", len(gaps), "count",
                                           spans=[(a.end, b.start) for a, b in gaps])
        else:
            out["pauses_over_1500ms"] = _missing("pauses_over_1500ms", "count",
                                                 "Pauses need word timings, and this answer was sent without them.")
        # fillers and restarts
        if turn.fillers_disputed:
            out["fillers_per_100w"] = _missing("fillers_per_100w", "per 100 words",
                                               "You said this count was wrong, so this answer is left out.")
        elif _mostly_other(turn):
            out["fillers_per_100w"] = _missing("fillers_per_100w", "per 100 words",
                                               "Mostly not in English, so fillers are not counted.")
        elif not turn.fillers_reliable:
            out["fillers_per_100w"] = _missing(
                "fillers_per_100w", "per 100 words",
                "This recogniser deletes um/uh, so fillers cannot be counted.")
        elif short:
            out["fillers_per_100w"] = _missing("fillers_per_100w", "per 100 words",
                                               "Too few words for a rate.")
        else:
            f = outside(sp.filler_spans(text), skip)
            out["fillers_per_100w"] = _m("fillers_per_100w", round(sp.per_100(len(f), n), 2),
                                         "per 100 words",
                                         note="minimum: recognisers drop some um/uh", spans=_off(f))
        r = outside(sp.repeat_spans(text) + sp.restart_spans(text), skip)
        out["restarts"] = _m("restarts", len(r), "count", spans=_off(sorted(r, key=lambda s: s.start)))

    # --- text-level measures: valid for spoken and typed ---
    h = outside(sp.hedge_spans(text), skip)
    out["hedges_per_100w"] = (_missing("hedges_per_100w", "per 100 words", "Too few words for a rate.")
                              if short else _m("hedges_per_100w", round(sp.per_100(len(h), n), 2),
                                               "per 100 words", spans=_off(h)))
    sents = sp.sentence_spans(text)
    lens = [len(sp.words(s.of(text))) for s in sents]
    out["sentence_count"] = _m("sentence_count", len(sents), "sentences")
    out["mean_sentence_words"] = (_m("mean_sentence_words", round(sum(lens) / len(lens), 1), "words")
                                  if lens else _missing("mean_sentence_words", "words", "No sentences."))
    run_ons = sp.run_on_spans(text)
    out["run_on_sentences"] = _m("run_on_sentences", len(run_ons), "count", spans=_off(run_ons))
    out["ramble_flag"] = _m("ramble_flag", bool(run_ons), "bool", spans=_off(run_ons))   # FR-17.21
    out["reasons_given"] = _m("reasons_given", len(sp.reason_spans(text)), "count")
    # Presence flags (detectors.py): "did this habit show up?", never "how much", so a longer answer cannot score higher.
    # Valid for spoken and typed alike, and for short answers (EC-17.4: "I don't know" still counts for saying so).
    for name, detect in PRESENCE.items():
        hits = outside(detect(text), skip)
        out[name] = _m(name, bool(hits), "bool", spans=_off(hits))
    out["recovered_after_cut_in"] = _recovered(turn)
    out.update(_floor(turn))
    out.update(_parts(turn))
    out.update(_grammar(turn))
    share = ownership_share(text)
    out["ownership_share"] = (_m("ownership_share", share, "share") if share is not None
                              else _missing("ownership_share", "share", "Neither I nor we was said."))
    out["unfinished_ending"] = (_missing("unfinished_ending", "bool", "Cut off by the interviewer.")
                                if turn.cut_off else _m("unfinished_ending", sp.unfinished(text), "bool"))
    if turn.filler_coaching_off:
        for name in FLUENCY:
            del out[name]
    return out
