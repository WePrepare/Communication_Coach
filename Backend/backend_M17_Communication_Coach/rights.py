"""Erase one student. M17 keeps its own copy of every answer it was sent, so "Delete everything" has to reach it."""
from __future__ import annotations

from sqlalchemy import delete
from sqlmodel import Session, select

from .tables import (
    M17Attempt,
    M17Coached,
    M17Dispute,
    M17DrillSession,
    M17Floor,
    M17Mark,
    M17Measure,
    M17OptOut,
    M17Prescription,
    M17ProfileState,
    M17Setting,
    M17StarResult,
    M17Turn,
    M17TurnMeta,
)

#: Rows that hang off one answer, then rows that name the student. Order matters to a database that checks references:
#: an attempt points at its sitting and its answer, a sitting at the answer it came from.
PER_TURN = (M17Measure, M17Mark, M17Floor, M17TurnMeta, M17Dispute, M17StarResult)
PER_STUDENT = (M17Attempt, M17DrillSession, M17Turn, M17ProfileState, M17Setting, M17Prescription, M17OptOut, M17Coached)


def erase(db: Session, candidate_id: str) -> int:
    """All of it or none of it. Returns how many rows went; erasing nothing is not an error."""
    turns = select(M17Turn.id).where(M17Turn.candidate_id == candidate_id)
    gone = sum(db.exec(delete(t).where(t.turn_pk.in_(turns))).rowcount for t in PER_TURN)
    gone += sum(db.exec(delete(t).where(t.candidate_id == candidate_id)).rowcount for t in PER_STUDENT)
    db.commit()
    return gone
