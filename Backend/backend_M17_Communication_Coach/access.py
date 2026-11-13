"""Who is asking — ``ai_core.guard``, declared once on the ROUTER so no route can be written without it.

A route names a student by path (``/candidates/{candidate_id}/...``), or names a record that belongs to one:
``/turns/{turn_id}/timeline`` (a stored answer), ``/sessions/{session_id}/...`` (a drill sitting). Those are resolved
to their owner here and ``may_see`` is asked, so knowing an id is never enough. Service-only routes
(``POST /turns``, ``POST /prescriptions``) use ``ai_core.service.require_service`` on the route itself.
"""
from __future__ import annotations

import uuid

from ai_core.guard import candidate_guard
from ai_core.identity import Principal
from fastapi import Depends, Request
from sqlmodel import Session, select

from .db import get_session
from .tables import M17DrillSession, M17Turn


def turn_owner(db: Session, turn_id: str) -> str | None:
    row = db.exec(select(M17Turn).where(M17Turn.turn_id == turn_id)).first()
    return row.candidate_id if row else None


def session_owner(db: Session, session_id: str) -> str | None:
    try:
        row = db.get(M17DrillSession, uuid.UUID(str(session_id)))
    except ValueError:
        return None
    return row.candidate_id if row else None


def enforce_access(request: Request, db: Session = Depends(get_session)) -> Principal | None:
    return candidate_guard({"turn_id": lambda t: turn_owner(db, t),
                            "session_id": lambda s: session_owner(db, s)})(request)


__all__ = ["enforce_access", "session_owner", "turn_owner"]
