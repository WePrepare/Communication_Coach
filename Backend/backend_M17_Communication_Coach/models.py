"""Plain data types for M17. Offsets are character offsets into the stored transcript (rule 1)."""
from __future__ import annotations

from dataclasses import dataclass, field

DISPOSITION = "coaching"  # FR-17.22: nothing M17 emits is ever "scored"


@dataclass(frozen=True)
class Word:
    """One transcript word: char span plus (spoken only) M11-style timing in ms."""
    start: int
    end: int
    t_start_ms: int | None = None
    t_end_ms: int | None = None


@dataclass(frozen=True)
class Turn:
    source_module: str
    turn_id: str
    candidate_id: str
    text: str
    modality: str = "spoken"                 # "spoken" | "typed"
    words: tuple[Word, ...] = ()             # word timings; empty for typed / unaligned
    question_end_ms: int | None = None       # wait before answering counts from here (FR-17.24)
    duration_ms: int | None = None           # how long they spoke (M06/M20 send this instead of word timings)
    silence_ms: int | None = None            # question end -> first word, measured by the room (M20's definition)
    cut_off: bool = False                    # interviewer cut the student off (EC-17.6)
    fillers_reliable: bool = True            # False when a recogniser deleted um/uh (EC-17.1)
    non_english_spans: tuple[tuple[int, int], ...] = ()  # code-switched spans (EC-17.5)
    #: The per-student fluency switch (EC-17.8; plan §6.5). On: fillers, restarts, repeats, pauses, pace and the wait
    #: before starting are not measured, shown, coached or explained. No reason is asked or stored.
    filler_coaching_off: bool = False
    fillers_disputed: bool = False           # the student said this count was wrong (plan EC-17.10)
    #: Floor evidence from M14 (FR-17.18): ((at_ms, recovered), ...), one per time the student was cut in on. ``None``
    #: means no one reported it (not the same as "nobody cut in", which is an empty tuple).
    cut_ins: tuple[tuple[int, bool], ...] | None = None
    #: Also from M14, when it sends them: the student's share of the group's speaking time (0..1), and how many times
    #: they started to come in and someone else took the floor. ``None`` = not reported.
    floor_share: float | None = None
    missed_entries: int | None = None
    question: str | None = None              # what was asked: its parts are checked one by one (parts.py)
    #: The student switched on the grammar check for typed answers (EC: off unless they ask; speech never).
    grammar_check_on: bool = False


@dataclass(frozen=True)
class Measure:
    name: str
    value: float | int | bool | None         # None == not measured. Never 0 for "missing" (rule 2)
    unit: str
    note: str | None = None                  # why missing, or "minimum" for filler floors
    spans: tuple[tuple[int, int], ...] = ()  # offsets the value was counted from


@dataclass(frozen=True)
class Mark:
    lane: str                                # words | delivery | key_points | m12
    kind: str                                # word | pause | filler | hedge | restart | key_point
    start: int
    end: int
    surface: str                             # text[start:end] at read time
    t_ms: int | None = None                  # derived from word alignment at read time
    label: str | None = None
    t_end_ms: int | None = None


@dataclass(frozen=True)
class Timeline:
    turn_id: str
    counter_version: str
    lanes: dict[str, tuple[Mark, ...]]
    omitted: dict[str, str] = field(default_factory=dict)   # lane -> reason a student can read
    disposition: str = DISPOSITION
    duration_ms: int | None = None
    lead_time_ms: int | None = None           # silence before the first word
    best_content_moment_ms: int | None = None
    attention_risk_ms: int | None = None
