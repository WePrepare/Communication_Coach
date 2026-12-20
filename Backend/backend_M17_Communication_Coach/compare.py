"""Before/after comparison (FR-17.11/12/27) and version-scoped trends (FR-17.17/25). Never a 0-4 score."""
from __future__ import annotations

from dataclasses import dataclass

from .models import Measure

LOWER_IS_BETTER = {"fillers_per_100w", "hedges_per_100w", "pauses_over_1500ms", "time_to_first_word_ms",
                   "restarts", "run_on_sentences", "ramble_flag", "unfinished_ending", "sentence_count",
                   "opens_with_warmup"}
HIGHER_IS_BETTER = {"reasons_given", "recovered_after_cut_in", "signposts", "states_result", "ownership_share"}
#: Length is not quality (guide D9). A rate per 100 words falls when clean sentences are added, so a longer answer
#: cannot be credited with an improvement in one. Past this ratio of the baseline's length, "better" is withheld.
LONGER_BY = 1.25


@dataclass(frozen=True)
class Delta:
    measure: str
    before: float | bool | None
    after: float | bool | None
    verdict: str            # better | worse | same | not_compared | longer_answer | n/a


def compare(baseline: dict[str, Measure], attempt: dict[str, Measure], names=None) -> list[Delta]:
    out = []
    for n in (names if names is not None else sorted(set(baseline) & set(attempt))):
        b, a = baseline.get(n), attempt.get(n)
        bv, av = (b.value if b else None), (a.value if a else None)
        if bv is None or av is None:
            out.append(Delta(n, bv, av, "not_compared"))          # a missing side never reads as 0
        elif n in LOWER_IS_BETTER or n in HIGHER_IS_BETTER:
            lo = n in LOWER_IS_BETTER
            verdict = "same" if av == bv else ("better" if (av < bv) == lo else "worse")
            if verdict == "better" and n.endswith("_per_100w") and _longer(baseline, attempt):
                verdict = "longer_answer"         # a lower rate may just be dilution; say so, claim nothing
            out.append(Delta(n, bv, av, verdict))
        else:
            out.append(Delta(n, bv, av, "n/a"))                   # e.g. pace: no direction claimed
    return out


def _longer(baseline: dict[str, Measure], attempt: dict[str, Measure]) -> bool:
    b, a = baseline.get("word_count"), attempt.get("word_count")
    return bool(b and a and b.value and a.value and a.value > b.value * LONGER_BY)


def trend(points: list[tuple[str, float | None]]) -> list[dict]:
    """points = [(counter_version, value|None)] oldest first. Breaks at every version change (EC-17.7);
    values are the last five once there are three (FR-17.25); missing values are dropped, not zeroed."""
    segments: list[dict] = []
    for version, value in points:
        if not segments or segments[-1]["version"] != version:
            segments.append({"version": version, "values": []})
        if value is not None:
            segments[-1]["values"].append(value)
    for s in segments:
        s["values"] = s["values"][-5:] if len(s["values"]) >= 3 else []
    return segments
