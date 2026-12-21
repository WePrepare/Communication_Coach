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
    POST /v1/coach/rounds                                  start a communication round (or get the open one)
    GET  /v1/coach/rounds/{round_id}                       the round: its five parts and what each found
    POST /v1/coach/rounds/{round_id}/speaking|listening|reading|grammar   one part's answers, checked in code
    POST /v1/coach/rounds/{round_id}/talk                  one reply in the conversation -> the partner's next line
    POST /v1/coach/rounds/{round_id}/talk/end              the student ends the conversation
    POST /v1/coach/rounds/{round_id}/parts/{part}/skip     skipped, recorded without judgement
    POST /v1/coach/rounds/{round_id}/finish                finished as it stands
    GET  /v1/coach/rounds/{round_id}/walkthrough           part by part, led by what did not land
    GET  /v1/coach/candidates/{id}/rounds                  how many rounds, and each part over time
    DELETE /v1/coach/candidate/{id}                        Settings > Your data: everything M17 keeps (rights)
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

from . import coach, db, rights, rounds, walkthrough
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
    m13_evidence: dict[str, Any] | None = None
    session_id: str | None = Field(default=None, max_length=200, description="the interview or viva it came from")
    floor: FloorIn | None = None


class CutIn(BaseModel):
    at_ms: int = Field(ge=0)
    recovered: bool = Field(description="the student got back to their point afterwards")


class FloorIn(BaseModel):
    """From M14 only. Being cut in on is not the student's doing and is never read as a weakness."""

    cut_ins: list[CutIn] = Field(default_factory=list, max_length=50)
    share: float | None = Field(default=None, ge=0, le=1, description="the student's share of the group's speaking time")
    missed_entries: int | None = Field(default=None, ge=0, le=500,
                                       description="times they started to come in and someone else took the floor")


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
    grammar_check_on: bool | None = None


class RoundIn(BaseModel):
    candidate_id: str


class ChoicesIn(BaseModel):
    """One answer per question, an option's index, or null for none."""

    answers: list[int | None] = Field(max_length=40)
    replays: int = Field(default=0, ge=0, le=20, description="listening: times the passage was played again")
    heard: bool = Field(default=True, description="listening: False when no voice could read it out")
    reading_ms: int | None = Field(default=None, ge=0, le=3_600_000, description="reading: time with the passage")


class TalkIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    modality: str | None = Field(default=None, pattern="^(spoken|typed)$")
    duration_ms: int | None = Field(default=None, ge=0, le=600_000)
    wait_ms: int | None = Field(default=None, ge=0, le=600_000, description="partner's line end -> first word")
    recogniser: str | None = None
    asked_again: int = Field(default=0, ge=0, le=20, description="'say that again' presses before this reply")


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
def coaching(candidate_id: str, session: SessionDep, session_id: str | None = Query(default=None)) -> dict[str, Any]:
    return coach.coaching_view(session, candidate_id, session_id)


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
    return coach.set_settings(session, candidate_id, body.filler_coaching_off, body.coaching_off,
                              body.grammar_check_on)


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


# ---------------------------------------------------------------- the communication round
def _round(session: Session, round_id: str, principal: Principal | None, *, act: bool = False):
    rnd = rounds.get(session, round_id)
    if rnd is None:
        raise HTTPException(status_code=404, detail="No such round.")
    if act:
        _own(principal, rnd.candidate_id)                 # staff may read a round; only the student does it
    return rnd


def _round_view(session: Session, rnd) -> dict[str, Any]:
    return rounds.view(session, rnd, coach.fluency_off(session, rnd.candidate_id))


def _round_call(fn, *args):
    try:
        return fn(*args)
    except rounds.RoundError as exc:
        raise HTTPException(status_code=exc.status, detail=str(exc)) from None


@router.post("/rounds", status_code=201)
def start_round(body: RoundIn, session: SessionDep,
                principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    require_candidate(principal, body.candidate_id)
    _own(principal, body.candidate_id)
    return _round_view(session, rounds.start(session, body.candidate_id))


@router.get("/rounds/{round_id}")
def get_round(round_id: str, session: SessionDep,
              principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    return _round_view(session, _round(session, round_id, principal))


@router.post("/rounds/{round_id}/speaking")
def round_speaking(round_id: str, body: AnswerIn, session: SessionDep, reader: ReaderDep,
                   principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rnd = _round(session, round_id, principal, act=True)
    try:
        _round_call(rounds.speaking, session, reader, rnd, body.model_dump(), coach.ingest, coach.measures_of)
    except coach.TranscriptUnavailable as exc:
        raise HTTPException(status_code=424, detail=str(exc)) from None
    return _round_view(session, rnd)


@router.post("/rounds/{round_id}/listening")
def round_listening(round_id: str, body: ChoicesIn, session: SessionDep,
                    principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rnd = _round(session, round_id, principal, act=True)
    _round_call(rounds.listening, session, rnd, body.answers, body.replays, body.heard)
    return _round_view(session, rnd)


@router.post("/rounds/{round_id}/reading")
def round_reading(round_id: str, body: ChoicesIn, session: SessionDep,
                  principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rnd = _round(session, round_id, principal, act=True)
    _round_call(rounds.reading, session, rnd, body.answers, body.reading_ms)
    return _round_view(session, rnd)


@router.post("/rounds/{round_id}/grammar")
def round_grammar(round_id: str, body: ChoicesIn, session: SessionDep,
                  principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rnd = _round(session, round_id, principal, act=True)
    _round_call(rounds.grammar, session, rnd, body.answers)
    return _round_view(session, rnd)


@router.post("/rounds/{round_id}/talk")
def round_talk(round_id: str, body: TalkIn, session: SessionDep,
               principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rnd = _round(session, round_id, principal, act=True)
    return _round_call(rounds.talk, session, rnd, body.model_dump())


@router.post("/rounds/{round_id}/talk/end")
def round_talk_end(round_id: str, session: SessionDep,
                   principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rnd = _round(session, round_id, principal, act=True)
    return _round_call(rounds.end_talk, session, rnd)


@router.post("/rounds/{round_id}/parts/{part}/skip")
def round_skip(round_id: str, part: str, session: SessionDep,
               principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rnd = _round(session, round_id, principal, act=True)
    _round_call(rounds.skip, session, rnd, part)
    return _round_view(session, rnd)


@router.post("/rounds/{round_id}/finish")
def round_finish(round_id: str, session: SessionDep,
                 principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rnd = _round(session, round_id, principal, act=True)
    return _round_view(session, rounds.finish(session, rnd))


@router.get("/rounds/{round_id}/walkthrough")
def round_walkthrough(round_id: str, session: SessionDep,
                      principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    rnd = _round(session, round_id, principal)
    return walkthrough.walkthrough(session, rnd, coach.measures_of, coach.fluency_off(session, rnd.candidate_id))


@router.get("/candidates/{candidate_id}/rounds")
def round_history(candidate_id: str, session: SessionDep) -> dict[str, Any]:
    return rounds.history(session, candidate_id)


@router.delete("/candidate/{candidate_id}", tags=["rights"])
def erase_candidate(candidate_id: str, session: SessionDep,
                    principal: Principal | None = Depends(enforce_access)) -> dict[str, Any]:
    """Settings › Your data › Delete everything. The student themself, or an admin."""
    if principal is None or not (principal.is_self(candidate_id) or principal.role is Role.admin):
        raise HTTPException(status_code=403, detail="You can only erase your own communication coaching.")
    return {"module": "M17", "candidate_id": candidate_id, "deleted": rights.erase(session, candidate_id)}
