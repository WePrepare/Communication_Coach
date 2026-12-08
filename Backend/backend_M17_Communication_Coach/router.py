"""M17 routes. Every route sits behind ``enforce_access`` on the ROUTER (access.py). The noun is ``coach``: the shell
routes one origin by the first segment after /v1, and ``coach`` collides with no other module.

    POST /v1/coach/turns                                   ingest a closed answer         (service secret only)
    GET  /v1/coach/turns/{turn_id}/timeline                words, delivery, key points    (the answer's owner)
    GET  /v1/coach/candidates/{id}/profile                 state per concept + the focus
    GET  /v1/coach/candidates/{id}/trend?measure=          one measure over time, version-scoped
    GET/PUT /v1/coach/candidates/{id}/settings             per-student switch (no reason stored)
    GET  /v1/coach/drills                                  the catalogue
    POST /v1/coach/sessions                                start a drill (candidate in the body)
    POST /v1/coach/sessions/{session_id}/attempts          submit an attempt -> timeline + comparison + feedback
    POST /v1/coach/prescriptions                           a drill someone asks a student to do (service secret only)
    GET  /v1/coach/candidates/{id}/prescriptions           open ones + adherence
    POST /v1/coach/candidates/{id}/prescriptions/{rx}/skip skipped, recorded without judgement
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Annotated, Any

from ai_core.guard import require_candidate
from ai_core.identity import Principal
from ai_core.service import require_service
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlmodel import Session

from . import coach, db
from .access import enforce_access, turns_named, visible
from .card import stage_of
from .drills import CATALOGUE
from .tables import M17DrillSession
from .upstreams import Reader, get_reader

router = APIRouter(prefix="/v1/coach", tags=["coach"], dependencies=[Depends(enforce_access)])
SessionDep = Annotated[Session, Depends(db.get_session)]
ReaderDep = Annotated[Reader, Depends(get_reader)]


class AnswerIn(BaseModel):
    """An answer as its producer closed it. For a spoken one, ``words`` is M11's own ``ASRResult.words``."""

    text: str | None = None
    words: list[dict[str, Any]] | None = None
    recogniser: str | None = Field(default=None, description="'browser' = fillers were deleted by the recogniser")
    modality: str | None = None
    question: str | None = None
    question_end_ms: int | None = None
    duration_ms: int | None = Field(default=None, ge=0, le=1_800_000, description="how long they spoke (no word timings needed)")
    silence_ms: int | None = Field(default=None, ge=0, le=1_800_000, description="question end to first word, as the room measured it")
    cut_off: bool = False
    non_english_spans: list[list[int]] | None = None
    m13_evidence: dict[str, Any] | None = None
    floor: FloorIn | None = None


class CutIn(BaseModel):
    at_ms: int = Field(ge=0)
    recovered: bool = Field(description="the student got back to their point afterwards")


class FloorIn(BaseModel):
    """From M14 only. Being cut in on is not the student's doing and is never read as a weakness."""

    cut_ins: list[CutIn] = Field(default_factory=list, max_length=50)


class TurnIn(AnswerIn):
    source_module: str
    turn_id: str
    candidate_id: str


class SessionIn(BaseModel):
    candidate_id: str
    drill_id: str
    source_turn_id: str | None = None


class PrescriptionIn(BaseModel):
    candidate_id: str
    drill_id: str
    prescribed_by: str = "M16"
    reason: str | None = None
    length_s: int | None = Field(default=None, ge=20, le=600)


class SettingsIn(BaseModel):
    filler_coaching_off: bool


@router.post("/turns", dependencies=[Depends(require_service)], status_code=201)
def ingest_turn(body: TurnIn, session: SessionDep, reader: ReaderDep) -> dict[str, Any]:
    try:
        row, created = coach.ingest(session, reader, body.model_dump())
    except coach.TranscriptUnavailable as exc:
        raise HTTPException(status_code=424, detail=str(exc)) from None
    return {"turn_id": row.turn_id, "source_module": row.source_module, "candidate_id": row.candidate_id,
            "created": created, "modality": row.modality, "counter_version": row.counter_version,
            "measures": {k: coach._measure_dict(v) for k, v in coach.measures_of(session, row.id).items()},
            "disposition": "coaching"}


@router.get("/turns/{turn_id}/timeline")
def timeline(turn_id: str, session: SessionDep, reader: ReaderDep,
             source_module: str | None = Query(default=None),
             principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rows = visible(turns_named(session, turn_id, source_module), principal)      # never another student's twin id
    if not rows:
        raise HTTPException(status_code=404, detail="No stored answer with that id.")
    if len(rows) > 1:
        raise HTTPException(status_code=409, detail="Several modules sent that id; add ?source_module=.")
    return coach.timeline_view(session, reader, rows[0])


@router.get("/candidates/{candidate_id}/profile")
def profile(candidate_id: str, session: SessionDep) -> dict[str, Any]:
    return coach.profile_view(session, candidate_id)


@router.get("/candidates/{candidate_id}/card")
def card(candidate_id: str, session: SessionDep) -> dict[str, Any]:
    """Where you started, where you are, what shows up, the path and what is next. No score, no level, no rank."""
    return coach.card_view(session, candidate_id)


@router.get("/candidates/{candidate_id}/trend")
def trend(candidate_id: str, session: SessionDep, measure: str = Query(...)) -> dict[str, Any]:
    if measure not in coach.LABEL:
        raise HTTPException(status_code=404, detail=f"No such measure. Try one of: {', '.join(sorted(coach.LABEL))}.")
    return coach.trend_view(session, candidate_id, measure)


@router.get("/candidates/{candidate_id}/settings")
def get_settings(candidate_id: str, session: SessionDep) -> dict[str, Any]:
    return coach.get_settings(session, candidate_id)


@router.put("/candidates/{candidate_id}/settings")
def put_settings(candidate_id: str, body: SettingsIn, session: SessionDep) -> dict[str, Any]:
    return coach.set_settings(session, candidate_id, body.filler_coaching_off)


@router.get("/drills")
def drills() -> list[dict[str, Any]]:
    return [{**asdict(d), "stage": stage_of(d.id)} for d in CATALOGUE]


@router.post("/sessions", status_code=201)
def start_session(body: SessionIn, session: SessionDep,
                  principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    require_candidate(principal, body.candidate_id)                      # the body-scoped half of the guard
    try:
        s = coach.start_session(session, body.candidate_id, body.drill_id, body.source_turn_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="No such drill.") from None
    except coach.NotAllowed as exc:
        raise HTTPException(status_code=424, detail=str(exc)) from None
    return coach.session_view(s)


@router.post("/sessions/{session_id}/attempts", status_code=201)
def submit_attempt(session_id: str, body: AnswerIn, session: SessionDep, reader: ReaderDep) -> dict[str, Any]:
    import uuid
    try:
        sit = session.get(M17DrillSession, uuid.UUID(session_id))
    except ValueError:
        sit = None
    if sit is None:
        raise HTTPException(status_code=404, detail="No such drill sitting.")
    try:
        return coach.attempt(session, reader, sit, body.model_dump())
    except coach.TranscriptUnavailable as exc:
        raise HTTPException(status_code=424, detail=str(exc)) from None


@router.post("/prescriptions", dependencies=[Depends(require_service)], status_code=201)
def prescribe(body: PrescriptionIn, session: SessionDep) -> dict[str, Any]:
    try:
        rx = coach.prescribe(session, body.candidate_id, body.drill_id, body.prescribed_by, body.reason, body.length_s)
    except KeyError:
        raise HTTPException(status_code=404, detail="No such drill.") from None
    return coach._rx(rx)


@router.get("/candidates/{candidate_id}/prescriptions")
def prescriptions(candidate_id: str, session: SessionDep) -> dict[str, Any]:
    return coach.prescriptions_view(session, candidate_id)


@router.post("/candidates/{candidate_id}/prescriptions/{rx_id}/skip")
def skip(candidate_id: str, rx_id: str, session: SessionDep) -> dict[str, Any]:
    rx = coach.skip_prescription(session, candidate_id, rx_id)
    if rx is None:
        raise HTTPException(status_code=404, detail="No such prescription.")
    return coach._rx(rx)
