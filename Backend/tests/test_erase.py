"""Settings, "Delete everything", reaches this module (25 December 2026). It kept a student's rows and had no route."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, func
from sqlmodel import Session, SQLModel, create_engine, select

from backend_M17_Communication_Coach import rights
from backend_M17_Communication_Coach import tables as t
from backend_M17_Communication_Coach.app import app

RIYA, ASHA = "erase-riya", "erase-asha"


def headers(role, cid):
    return {"X-Role": role, "X-Candidate-Id": cid}


@pytest.fixture()
def db():
    """A database of its own that checks references, as Postgres does, so a wrong order fails here."""
    engine = create_engine("sqlite://")
    event.listen(engine, "connect", lambda c, _: c.execute("PRAGMA foreign_keys=ON"))
    SQLModel.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def counts(db):
    return {name: db.exec(select(func.count()).select_from(table)).one()
            for name, table in SQLModel.metadata.tables.items() if name.startswith("m17_")}


def seed(db, cid):
    """One row in every table for this student."""
    turn = t.M17Turn(source_module="M06", turn_id=f"t-{cid}", candidate_id=cid, modality="typed", text="my answer",
                     transcript_checksum="x", counter_version="1")
    db.add(turn)
    db.commit()
    sitting = t.M17DrillSession(candidate_id=cid, drill_id="d", source_turn_pk=turn.id, prompt="p",
                                prompt_source="own_turn", time_limit_s=60)
    db.add(sitting)
    db.commit()
    db.add_all([
        t.M17Attempt(session_id=sitting.id, candidate_id=cid, turn_pk=turn.id),
        t.M17Measure(turn_pk=turn.id, name="pace", unit="wpm"),
        t.M17Mark(turn_pk=turn.id, lane="words", kind="word", start=0, end=2),
        t.M17Floor(turn_pk=turn.id), t.M17TurnMeta(turn_pk=turn.id), t.M17Dispute(turn_pk=turn.id),
        t.M17StarResult(turn_pk=turn.id, text="it shipped"),
        t.M17ProfileState(candidate_id=cid, concept="pace", state="steady"),
        t.M17Setting(candidate_id=cid), t.M17OptOut(candidate_id=cid),
        t.M17Prescription(candidate_id=cid, drill_id="d", prescribed_by="M16"),
        t.M17Coached(candidate_id=cid, session_key="s", signal="pace"),
    ])
    db.commit()


@pytest.mark.gate
def test_every_table_loses_this_students_rows_and_nobody_elses(db):
    seed(db, RIYA)
    seed(db, ASHA)
    assert set(counts(db).values()) == {2}, "a table was added: seed it here and erase it"

    rights.erase(db, RIYA)

    assert set(counts(db).values()) == {1}
    assert rights.erase(db, RIYA) == 0


@pytest.mark.gate
def test_only_the_student_or_an_administrator_may_ask():
    with TestClient(app) as client:
        ask = lambda role, cid: client.delete(f"/v1/coach/candidate/{RIYA}", headers=headers(role, cid)).status_code  # noqa: E731
        assert ask("student", ASHA) == 403
        assert ask("tpo", ASHA) == 403
        assert ask("student", RIYA) == 200
        assert ask("admin", ASHA) == 200
        assert client.delete(f"/v1/coach/candidate/{RIYA}").status_code in (401, 403)
