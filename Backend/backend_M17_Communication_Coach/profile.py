"""Communication profile + exactly one focus (FR-17.7/8/9/21). Compared, never scored (rule 5, FR-17.27):
no number summarises communication and nothing is averaged across students."""
from __future__ import annotations

from dataclasses import dataclass, field
from statistics import mean, median

from .detectors import CONCEPT_PRESENCE, EVIDENCE_PRESENCE
from .drills import FLUENCY_CONCEPTS
from .leverage import GAP, KINDS, evidence, gap, rank, usable
from .models import DISPOSITION, Measure, Word

MIN_SPOKEN_ANSWERS = 3          # FR-17.8; M16 uses 5 (open decision, see TODO)
NEEDS_WORK_GAP = GAP

# concept -> (measure, scale that makes gaps comparable across measures). Lower is better for all.
CONCEPT_MEASURE = {k.concept: (k.measure, k.scale) for k in (KINDS[n] for n in
                   ("filler_density", "long_pauses", "start_lag", "rambling"))}
BOOL_AS_NUM = {True: 1.0, False: 0.0}
#: Every concept M17 reports on: four with a gap-from-own-best measure, the rest with a presence flag.
PROFILED = tuple(CONCEPT_MEASURE) + tuple(CONCEPT_PRESENCE) + tuple(EVIDENCE_PRESENCE)


@dataclass(frozen=True)
class AnswerRecord:
    turn_id: str
    text: str
    spoken: bool
    measures: dict[str, Measure]
    source_module: str = ""
    duration_ms: int | None = None
    words: tuple[Word, ...] = ()
    asr_confidence: float | None = None
    content_adequate: bool | None = None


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


def build_profile(history: list[AnswerRecord], recent: tuple[str, ...] = (), fluency_off: bool = False) -> Profile:
    spoken = [r for r in history if r.spoken]
    profiled = tuple(c for c in PROFILED if not (fluency_off and c in FLUENCY_CONCEPTS))
    if len(spoken) < MIN_SPOKEN_ANSWERS:
        return Profile(
            tuple(ConceptState(c, "untested", 0) for c in profiled), None, len(spoken),
            f"Not enough spoken answers yet: {len(spoken)} of {MIN_SPOKEN_ANSWERS}. "
            "Do a first interview or viva and this fills in. Nothing here counts against you.")
    states = []
    analysed = [r for r in spoken if usable(r)]                   # very short answers are never in a baseline
    for concept, (measure, scale) in CONCEPT_MEASURE.items():
        if concept not in profiled:
            continue                                              # switched off: not listed, and not explained
        have = sum(1 for r in analysed if _val(r, measure) is not None)
        got = gap(analysed, measure, scale)
        if got is None:                                           # missing is never a weakness (rule 5)
            states.append(ConceptState(concept, "untested", have))
        else:
            states.append(ConceptState(concept, "needs_work" if got[0] >= NEEDS_WORK_GAP else "steady", have))
    # Presence concepts: shown when the habit appeared, otherwise simply untested. Never a gap (rule 5):
    # an answer that did not call for a trade-off or a clarifying question did not fail to give one.
    for concept, measure in {**CONCEPT_PRESENCE, **EVIDENCE_PRESENCE}.items():
        shown = sum(1 for r in spoken if _val(r, measure))
        states.append(ConceptState(concept, "seen" if shown else "untested", shown))
    focus, msg = None, "No clear habit stands out; your answers are close to your own best."
    ranked = rank(history, recent)
    # A story habit being coached (no result, "we" over "I") must not also read "not tested" in the list below it.
    coached = {s.kind.concept: len(s.answers) for s in ranked if s.kind.concept not in CONCEPT_MEASURE}
    states = [ConceptState(s.concept, "needs_work", coached[s.concept]) if s.concept in coached else s for s in states]
    for sig in ranked:
        ev = evidence(sig)
        if ev:
            k = sig.kind
            focus = Focus(k.concept, k.measure, ev[0]["caption"], ev[0]["turn_id"], k.drill)
            msg = f"Your one focus: {k.concept.replace('_', ' ')}."
            break
    return Profile(tuple(states), focus, len(spoken), msg, articulation_signals(history))
