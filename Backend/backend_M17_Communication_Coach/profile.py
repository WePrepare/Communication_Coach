"""Communication profile + exactly one focus (FR-17.7/8/9/21). Compared, never scored (rule 5, FR-17.27):
no number summarises communication and nothing is averaged across students."""
from __future__ import annotations

from dataclasses import dataclass, field
from statistics import mean, median

from .detectors import CONCEPT_PRESENCE, EVIDENCE_PRESENCE
from .drills import drill_for_concept
from .models import DISPOSITION, Measure

MIN_SPOKEN_ANSWERS = 3          # FR-17.8; M16 uses 5 (open decision, see TODO)
NEEDS_WORK_GAP = 0.25

# concept -> (measure, scale that makes gaps comparable across measures). Lower is better for all.
CONCEPT_MEASURE = {
    "filler_reduction": ("fillers_per_100w", 5.0),
    "pace_and_pausing": ("pauses_over_1500ms", 3.0),
    "answer_structuring": ("time_to_first_word_ms", 5000.0),
    "summarising_concisely": ("run_on_sentences", 2.0),
}
#: Platform norms, where one is documented. Without them a student who is ALWAYS at 12 fillers per 100 words has no
#: gap from their own best answers and the habit would be invisible. M06 (`FILLER_RATE`): about six per 100 words is
#: normal conversation, so only the excess over it counts. Other measures have no documented norm, so none is invented.
NORMS = {"fillers_per_100w": 6.0}
#: Length is not quality (guide D9): a very long answer dilutes a per-100-word rate, so it cannot be anyone's "best".
LONG_ANSWER = 1.5          # times the student's median answer length
BOOL_AS_NUM = {True: 1.0, False: 0.0}
#: Every concept M17 reports on: four with a gap-from-own-best measure, nine with a presence flag.
PROFILED = tuple(CONCEPT_MEASURE) + tuple(CONCEPT_PRESENCE) + tuple(EVIDENCE_PRESENCE)


@dataclass(frozen=True)
class AnswerRecord:
    turn_id: str
    text: str
    spoken: bool
    measures: dict[str, Measure]


@dataclass(frozen=True)
class ConceptState:
    concept: str
    state: str                  # untested | steady | needs_work | seen   (``seen``: presence concepts only)
    evidence_count: int


@dataclass(frozen=True)
class Focus:
    concept: str
    measure: str
    quote: str                  # from the student's own answer
    turn_id: str
    drill_id: str | None


@dataclass(frozen=True)
class Profile:
    states: tuple[ConceptState, ...]
    focus: Focus | None
    spoken_answers: int
    message: str
    articulation_signals: dict = field(default_factory=dict)
    disposition: str = DISPOSITION


def _val(rec: AnswerRecord, name: str):
    m = rec.measures.get(name)
    v = m.value if m else None
    return BOOL_AS_NUM.get(v, v) if isinstance(v, bool) else v


def _quote(rec: AnswerRecord, name: str) -> str:
    m = rec.measures.get(name)
    if m and m.spans:
        s, e = m.spans[0]
        lo = rec.text.rfind(".", 0, s) + 1
        hi = rec.text.find(".", e)
        return rec.text[lo:(hi + 1 if hi != -1 else len(rec.text))].strip()
    return " ".join(rec.text.split()[:14])        # no span (e.g. slow start): the answer's opening


def _comparable_length(rec: AnswerRecord, spoken: list[AnswerRecord], measure: str) -> bool:
    """Only rates per 100 words are length-sensitive; a long answer is left out of the 'own best' for those."""
    if not measure.endswith("_per_100w"):
        return True
    counts = [m.value for r in spoken if (m := r.measures.get("word_count")) and m.value]
    mine = rec.measures.get("word_count")
    if not counts or not mine or not mine.value:
        return True
    return mine.value <= LONG_ANSWER * median(counts)


def articulation_signals(history: list[AnswerRecord]) -> dict:
    """The raw signals M16's articulation-gap rule reads (FR-17.21). Components, not one score."""
    spoken = [r for r in history if r.spoken]
    if len(spoken) < MIN_SPOKEN_ANSWERS:
        return {}

    def col(n):
        return [v for r in spoken if (v := _val(r, n)) is not None]
    ttfw, sent, rsn, ramble = (col("time_to_first_word_ms"), col("mean_sentence_words"),
                               col("reasons_given"), col("ramble_flag"))
    return {
        "ttft_ms_median": median(ttfw) if ttfw else None,
        "mean_sentence_words": round(mean(sent), 1) if sent else None,
        "reasons_per_answer": round(mean(rsn), 2) if rsn else None,
        "ramble_rate": round(mean(ramble), 2) if ramble else None,
        "answers": len(spoken),
    }


def build_profile(history: list[AnswerRecord]) -> Profile:
    spoken = [r for r in history if r.spoken]
    if len(spoken) < MIN_SPOKEN_ANSWERS:
        return Profile(
            tuple(ConceptState(c, "untested", 0) for c in PROFILED), None, len(spoken),
            f"Not enough spoken answers yet: {len(spoken)} of {MIN_SPOKEN_ANSWERS}. "
            "Do a first interview or viva and this fills in. Nothing here counts against you.")
    states, gaps = [], []
    for concept, (measure, scale) in CONCEPT_MEASURE.items():
        have = [(r, v) for r in spoken if (v := _val(r, measure)) is not None]
        if len(have) < MIN_SPOKEN_ANSWERS:           # missing is never a weakness (rule 5)
            states.append(ConceptState(concept, "untested", len(have)))
            continue
        vals = [v for _, v in have]
        best = min(v for r, v in have if _comparable_length(r, spoken, measure))
        gap = (mean(vals) - best) / scale                           # the guide's rule: distance from their own best
        if measure in NORMS:
            gap = max(gap, (mean(vals) - NORMS[measure]) / scale)   # ...or from the platform's norm, if it has one
        worst = max(have, key=lambda p: p[1])[0]
        gaps.append((gap, concept, measure, worst))
        states.append(ConceptState(concept, "needs_work" if gap >= NEEDS_WORK_GAP else "steady", len(have)))
    # Presence concepts: shown when the habit appeared, otherwise simply untested. Never a gap, never the focus (rule 5):
    # an answer that did not call for a trade-off or a clarifying question did not fail to give one.
    for concept, measure in {**CONCEPT_PRESENCE, **EVIDENCE_PRESENCE}.items():
        have = [r for r in spoken if (v := _val(r, measure)) is not None]
        shown = sum(1 for r in have if _val(r, measure))
        states.append(ConceptState(concept, "seen" if shown else "untested", shown))
    focus, msg = None, "No clear habit stands out; your answers are close to your own best."
    needing = [g for g in gaps if g[0] >= NEEDS_WORK_GAP]
    if needing:
        _, concept, measure, worst = max(needing, key=lambda g: g[0])
        d = drill_for_concept(concept)
        focus = Focus(concept, measure, _quote(worst, measure), worst.turn_id, d.id if d else None)
        msg = f"Your one focus: {concept.replace('_', ' ')}."
    return Profile(tuple(states), focus, len(spoken), msg, articulation_signals(history))
