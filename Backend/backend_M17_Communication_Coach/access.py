"""Who is asking — ``ai_core.guard``, declared once on the ROUTER so no route can be written without it.

A route names a student by path (``/candidates/{candidate_id}/...``), or names a record that belongs to one:
``/turns/{turn_id}/timeline`` (a stored answer), ``/sessions/{session_id}/...`` (a drill sitting),
``/rounds/{round_id}/...`` (a communication round). Those are resolved
to their owner here and ``may_see`` is asked, so knowing an id is never enough. Service-only routes
(``POST /turns``, ``POST /prescriptions``) use ``ai_core.service.require_service`` on the route itself.
"""
from __future__ import annotations

import uuid

from ai_core.guard import candidate_guard
from ai_core.identity import Principal, may_see, principal_from_headers
from fastapi import Depends, Request
from sqlmodel import Session, select

from .db import get_session
from .tables import M17DrillSession, M17Round, M17Turn


def turns_named(db: Session, turn_id: str, source_module: str | None = None) -> list[M17Turn]:
    q = select(M17Turn).where(M17Turn.turn_id == turn_id)
    if source_module:
        q = q.where(M17Turn.source_module == source_module)
    return list(db.exec(q).all())


def visible(rows: list[M17Turn], principal: Principal | None) -> list[M17Turn]:
    return [r for r in rows if may_see(principal, r.candidate_id)]


def turn_owner(db: Session, turn_id: str, source_module: str | None, principal: Principal | None) -> str | None:
    """Two modules may use the same id for two students' answers: the caller's own decides, else the guard refuses."""
    rows = turns_named(db, turn_id, source_module)
    return (visible(rows, principal) or rows)[0].candidate_id if rows else None


def session_owner(db: Session, session_id: str) -> str | None:
    try:
        row = db.get(M17DrillSession, uuid.UUID(str(session_id)))
    except ValueError:
        return None
    return row.candidate_id if row else None


def round_owner(db: Session, round_id: str) -> str | None:
    try:
        row = db.get(M17Round, uuid.UUID(str(round_id)))
    except ValueError:
        return None
    return row.candidate_id if row else None


def enforce_access(request: Request, db: Session = Depends(get_session)) -> Principal | None:
    principal = principal_from_headers(dict(request.headers))
    source = request.query_params.get("source_module")
    return candidate_guard({"turn_id": lambda t: turn_owner(db, t, source, principal),
                            "session_id": lambda s: session_owner(db, s),
                            "round_id": lambda r: round_owner(db, r)})(request)


__all__ = ["enforce_access", "round_owner", "session_owner", "turn_owner", "turns_named", "visible"]
