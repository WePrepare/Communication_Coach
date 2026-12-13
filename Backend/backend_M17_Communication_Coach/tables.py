"""M17's tables, all ``m17_`` (guide D4). No M04 outbox table: M17 is private until the owner connects it."""
from __future__ import annotations

import uuid
from datetime import datetime

from ai_core.timeutil import utcnow
from sqlalchemy import JSON, Column, UniqueConstraint
from sqlmodel import Field, SQLModel


class M17Turn(SQLModel, table=True):
    """One answer, with M17's OWN copy of its transcript and word timings (M11 keeps none after the call)."""

    __tablename__ = "m17_turn"
    __table_args__ = (UniqueConstraint("source_module", "turn_id", name="uq_m17_turn_source"),)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    source_module: str = Field(index=True)
    turn_id: str = Field(index=True)
    candidate_id: str = Field(index=True)
    modality: str                                   # spoken | typed
    text: str
    transcript_checksum: str
    counter_version: str
    question: str | None = None
    #: [{"s": char_start, "e": char_end, "a": t_start_ms, "b": t_end_ms}] — empty for typed / unaligned.
    words: list = Field(default_factory=list, sa_column=Column(JSON))
    question_end_ms: int | None = None
    duration_ms: int | None = None
    silence_ms: int | None = None
    cut_off: bool = False
    fillers_reliable: bool = True
    non_english_spans: list = Field(default_factory=list, sa_column=Column(JSON))
    evaluation: dict | None = Field(default=None, sa_column=Column(JSON))   # M13 key-point snapshot, if sent
    created_at: datetime = Field(default_factory=utcnow, index=True)


class M17Measure(SQLModel, table=True):
    __tablename__ = "m17_measure"

    id: int | None = Field(default=None, primary_key=True)
    turn_pk: uuid.UUID = Field(index=True, foreign_key="m17_turn.id")
    name: str
    value: float | int | bool | None = Field(default=None, sa_column=Column(JSON))   # NULL = not measured (rule 2)
    unit: str
    note: str | None = None
    spans: list = Field(default_factory=list, sa_column=Column(JSON))    # offsets the value was counted from


class M17Mark(SQLModel, table=True):
    """Offsets only: ``t_ms`` is derived from the word alignment at read time, never stored."""

    __tablename__ = "m17_mark"

    id: int | None = Field(default=None, primary_key=True)
    turn_pk: uuid.UUID = Field(index=True, foreign_key="m17_turn.id")
    lane: str
    kind: str
    start: int
    end: int
    label: str | None = None


class M17ProfileState(SQLModel, table=True):
    __tablename__ = "m17_profile_state"
    __table_args__ = (UniqueConstraint("candidate_id", "concept", name="uq_m17_profile"),)

    id: int | None = Field(default=None, primary_key=True)
    candidate_id: str = Field(index=True)
    concept: str
    state: str                                      # untested | steady | needs_work
    evidence_count: int = 0
    updated_at: datetime = Field(default_factory=utcnow)


class M17Setting(SQLModel, table=True):
    """Per-student switch (EC-17.8). Deliberately stores NO reason and infers nothing about why."""

    __tablename__ = "m17_setting"

    candidate_id: str = Field(primary_key=True)
    filler_coaching_off: bool = False


class M17DrillSession(SQLModel, table=True):
    __tablename__ = "m17_drill_session"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    candidate_id: str = Field(index=True)
    drill_id: str
    source_turn_pk: uuid.UUID | None = Field(default=None, foreign_key="m17_turn.id")
    prompt: str
    prompt_source: str                              # own_turn | student_choice
    time_limit_s: int
    created_at: datetime = Field(default_factory=utcnow)


class M17Attempt(SQLModel, table=True):
    __tablename__ = "m17_attempt"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    session_id: uuid.UUID = Field(index=True, foreign_key="m17_drill_session.id")
    candidate_id: str = Field(index=True)
    turn_pk: uuid.UUID = Field(foreign_key="m17_turn.id")
    baseline: str | None = None                     # source_turn | previous_attempt | None
    comparison: list = Field(default_factory=list, sa_column=Column(JSON))
    feedback: list = Field(default_factory=list, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=utcnow)


class M17Prescription(SQLModel, table=True):
    """A drill someone (M16, later) asked a student to do. Skipped is recorded without judgement (FR-17.26)."""

    __tablename__ = "m17_prescription"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    candidate_id: str = Field(index=True)
    drill_id: str
    prescribed_by: str                              # "M16", "student", ...
    reason: str | None = None
    length_s: int | None = None                     # a shorter drill after advice was ignored (FR-17.26)
    status: str = "open"                            # open | done | skipped
    created_at: datetime = Field(default_factory=utcnow)
    closed_at: datetime | None = None


class M17Floor(SQLModel, table=True):
    """Floor evidence M14 sent with a turn: when the student was cut in on and whether they got back to their point."""

    __tablename__ = "m17_floor"

    turn_pk: uuid.UUID = Field(primary_key=True, foreign_key="m17_turn.id")
    cut_ins: list = Field(default_factory=list, sa_column=Column(JSON))      # [[at_ms, recovered], ...]


class M17TurnMeta(SQLModel, table=True):
    """Which sitting an answer belongs to, and how sure the recogniser was. A table of its own so an existing database
    gains it without a migration."""

    __tablename__ = "m17_turn_meta"

    turn_pk: uuid.UUID = Field(primary_key=True, foreign_key="m17_turn.id")
    session_id: str | None = None
    asr_confidence: float | None = None


class M17OptOut(SQLModel, table=True):
    """A row means the student turned communication coaching off (plan EC-17.12). No reason."""

    __tablename__ = "m17_opt_out"

    candidate_id: str = Field(primary_key=True)


class M17Dispute(SQLModel, table=True):
    """The student said this answer's filler count was wrong: it is left out, and the row flags the detector."""

    __tablename__ = "m17_dispute"

    turn_pk: uuid.UUID = Field(primary_key=True, foreign_key="m17_turn.id")
    created_at: datetime = Field(default_factory=utcnow)


class M17Coached(SQLModel, table=True):
    """The primary item of each sitting, so it is not repeated blindly and a plateau can be seen (plan EC-17.13)."""

    __tablename__ = "m17_coached"
    __table_args__ = (UniqueConstraint("candidate_id", "session_key", name="uq_m17_coached"),)

    id: int | None = Field(default=None, primary_key=True)
    candidate_id: str = Field(index=True)
    session_key: str
    signal: str
    created_at: datetime = Field(default_factory=utcnow)


class M17StarResult(SQLModel, table=True):
    """The result a student typed into a blank. Their words, kept beside the answer, never part of it or measured."""

    __tablename__ = "m17_star_result"

    turn_pk: uuid.UUID = Field(primary_key=True, foreign_key="m17_turn.id")
    text: str
