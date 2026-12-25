"""M17 routes. Every route sits behind ``enforce_access`` on the ROUTER (access.py). The noun is ``coach``: the shell
routes one origin by the first segment after /v1, and ``coach`` collides with no other module.

    POST /v1/coach/turns                                   ingest a closed answer         (service secret only)
    GET  /v1/coach/turns/{turn_id}/timeline                words, delivery, key points    (the answer's owner)
    GET  /v1/coach/candidates/{id}/profile                 state per concept + the focus
    GET  /v1/coach/candidates/{id}/trend?measure=          one measure over time, version-scoped
    GET/PUT /v1/coach/candidates/{id}/settings             per-student switches, the student only (no reason stored)
    GET  /v1/coach/candidates/{id}/coaching?session_id=    1 primary + at most 2 secondary items, with evidence
    GET  /v1/coach/candidates/{id}/moments                 the busiest filler moments ("hear yourself")
    GET  /v1/coach/candidates/{id}/drills                  the catalogue as offered to this student
    GET  /v1/coach/turns/{turn_id}/star-rebuild            their story reordered; POST .../result fills the blank
    POST /v1/coach/turns/{turn_id}/dispute-fillers         "that count is wrong"
    GET  /v1/coach/phrases                                 ways to buy thinking time
    GET  /v1/coach/drills                                  the catalogue
    POST /v1/coach/sessions                                start a drill (candidate in the body)
    POST /v1/coach/sessions/{session_id}/attempts          submit an attempt -> timeline + comparison + feedback
    POST /v1/coach/prescriptions                           a drill someone asks a student to do (service secret only)
    GET  /v1/coach/candidates/{id}/prescriptions           open ones + adherence
    POST /v1/coach/candidates/{id}/prescriptions/{rx}/skip skipped, recorded without judgement
    DELETE /v1/coach/candidate/{id}                        erase everything kept about this student (Settings)
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Annotated, Any

from ai_core.guard import require_candidate
from ai_core.identity import Principal, Role
from ai_core.service import require_service
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlmodel import Session

from . import coach, db, rights
from .access import enforce_access, turns_named, visible
from .card import stage_of
from .drills import CATALOGUE, FLUENCY_DRILLS, RECOVERY_PHRASES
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
    asr_confidence: float | None = Field(default=None, ge=0, le=1, description="how sure the recogniser was, over the answer")
    m13_evidence: dict[str, Any] | None = None
    session_id: str | None = Field(default=None, max_length=200, description="the interview or viva it came from")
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
    filler_coaching_off: bool | None = None
    coaching_off: bool | None = None


class StarResultIn(BaseModel):
    text: str = Field(min_length=1, max_length=600)


def _own(principal: Principal | None, candidate_id: str) -> None:
    """The student alone. Their switches are never visible to staff (plan §6.5), and only they may dispute or add."""
    if principal is None or not principal.is_self(candidate_id):
        raise HTTPException(status_code=403, detail="Only the student themself can do this.")


def _one_turn(session: Session, turn_id: str, source_module: str | None, principal: Principal | None):
    rows = visible(turns_named(session, turn_id, source_module), principal)      # never another student's twin id
    if not rows:
        raise HTTPException(status_code=404, detail="No stored answer with that id.")
    if len(rows) > 1:
        raise HTTPException(status_code=409, detail="Several modules sent that id; add ?source_module=.")
    return rows[0]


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
    return coach.timeline_view(session, reader, _one_turn(session, turn_id, source_module, principal))


@router.get("/turns/{turn_id}/star-rebuild")
def star_rebuild(turn_id: str, session: SessionDep, source_module: str | None = Query(default=None),
                 principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    return coach.star_view(session, _one_turn(session, turn_id, source_module, principal))


@router.post("/turns/{turn_id}/star-rebuild/result")
def star_result(turn_id: str, body: StarResultIn, session: SessionDep, source_module: str | None = Query(default=None),
                principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    row = _one_turn(session, turn_id, source_module, principal)
    _own(principal, row.candidate_id)
    return coach.set_star_result(session, row, body.text.strip())


@router.post("/turns/{turn_id}/dispute-fillers")
def dispute(turn_id: str, session: SessionDep, reader: ReaderDep, source_module: str | None = Query(default=None),
            principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    row = _one_turn(session, turn_id, source_module, principal)
    _own(principal, row.candidate_id)
    return coach.dispute_fillers(session, reader, row)


@router.get("/candidates/{candidate_id}/coaching")
def coaching(candidate_id: str, session: SessionDep, reader: ReaderDep,
             session_id: str | None = Query(default=None)) -> dict[str, Any]:
    return coach.coaching_view(session, candidate_id, session_id, reader)


@router.get("/candidates/{candidate_id}/moments")
def moments(candidate_id: str, session: SessionDep) -> dict[str, Any]:
    return coach.moments_view(session, candidate_id)


@router.get("/candidates/{candidate_id}/drills")
def my_drills(candidate_id: str, session: SessionDep) -> list[dict[str, Any]]:
    """The catalogue as offered to this student."""
    if coach.opted_out(session, candidate_id):
        return []
    quiet = coach.fluency_off(session, candidate_id)
    return [{**coach.drill_view(d.id, quiet), "stage": stage_of(d.id)} for d in CATALOGUE
            if not (quiet and d.id in FLUENCY_DRILLS)]


@router.get("/phrases")
def phrases() -> list[dict[str, str]]:
    return [{"move": a, "say": b} for a, b in RECOVERY_PHRASES]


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
    got = coach.trend_view(session, candidate_id, measure)
    if got is None:
        raise HTTPException(status_code=404, detail="No such measure.")
    return got


@router.get("/candidates/{candidate_id}/settings")
def get_settings(candidate_id: str, session: SessionDep,
                 principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    _own(principal, candidate_id)
    return coach.get_settings(session, candidate_id)


@router.put("/candidates/{candidate_id}/settings")
def put_settings(candidate_id: str, body: SettingsIn, session: SessionDep,
                 principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    _own(principal, candidate_id)
    return coach.set_settings(session, candidate_id, body.filler_coaching_off, body.coaching_off)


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
    return coach.session_view(s, coach.fluency_off(session, body.candidate_id))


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


# ── Erase a student (the platform's erase convention) ────────────────────────


@router.delete("/candidate/{candidate_id}", tags=["rights"])
def erase_candidate(candidate_id: str, session: SessionDep,
                    principal: Annotated[Principal | None, Depends(enforce_access)]) -> dict[str, Any]:
    """Settings, "Delete everything": M17's copies of the student's answers go, with all it worked out from them."""
    if principal is None or not (principal.is_self(candidate_id) or principal.role is Role.admin):
        raise HTTPException(status_code=403, detail="You can only erase your own data.")
    return {"erased": candidate_id, "removed": rights.erase(session, candidate_id)}
