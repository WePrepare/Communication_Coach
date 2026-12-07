"""Step 2: the skeleton answers, refuses strangers (AC-17.3), and holds rule 3 in its manifest."""
import json
from pathlib import Path

import pytest
from ai_core.testing import assert_refuses_strangers
from fastapi.testclient import TestClient

from backend_M17_Communication_Coach import config
from backend_M17_Communication_Coach.app import app

RIYA, ASHA = "riya-0001", "asha-0002"


def student(cid):
    return {"X-Role": "student", "X-Candidate-Id": cid}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:      # runs the lifespan (db.init)
        yield c


def test_health_and_status(client):
    got = client.get("/health").json()
    assert got["status"] == "ok" and got["module"] == "M17" and got["audio_store"] == "NullAudioStore"
    assert client.get("/status").status_code == 200


def test_deps_lists_every_upstream_and_none_is_required(client):
    got = client.get("/v1/deps").json()
    assert {d["module_id"] for d in got} == {"M11", "M13", "M06", "M20", "M14"}
    assert all(d["required"] is False for d in got)
    # Nothing else is running here, and M17 still answers: a missing module narrows scope (rule 3).
    assert all(d["available"] is False and d["on_missing"] for d in got)


@pytest.mark.gate
def test_ac_17_3_every_candidate_route_refuses_strangers(client):
    checked = assert_refuses_strangers(client, app)
    assert ("GET", "/v1/coach/candidates/{candidate_id}/profile") in checked


def test_a_student_reads_their_own_profile_and_it_says_not_enough_yet(client):
    got = client.get(f"/v1/coach/candidates/{RIYA}/profile", headers=student(RIYA)).json()
    assert got["focus"] is None and got["spoken_answers"] == 0 and "0 of 3" in got["message"]
    assert got["disposition"] == "coaching"
    assert all(s["state"] == "untested" for s in got["states"])      # nothing missing is read as weak


def test_one_student_cannot_read_another_and_nobody_is_not_let_in(client):
    assert client.get(f"/v1/coach/candidates/{ASHA}/profile", headers=student(RIYA)).status_code == 403


def test_drill_catalogue_is_served(client):
    got = client.get("/v1/coach/drills", headers=student(RIYA)).json()
    assert len(got) == 12 and {"pause_dont_fill", "re_answer"} <= {d["id"] for d in got}


def test_every_route_is_under_the_coach_noun_or_is_meta():
    paths = set(app.openapi()["paths"])
    own = {p for p in paths if p.startswith("/v1/")} - {"/v1/deps"}
    assert own and all(p.startswith("/v1/coach/") for p in own)


def test_ports_come_from_the_manifest_formula():
    m = json.loads(Path(config.MODULE_JSON).read_text(encoding="utf-8"))
    assert m["ports"] == {"backend": 8100 + 17, "frontend": 5200 + 17} and config.PORT == 8117
    assert m["core"]["version"] == "v0.43.1"


def test_rule_3_every_upstream_is_optional_and_says_what_a_student_can_do():
    m = json.loads(Path(config.MODULE_JSON).read_text(encoding="utf-8"))
    for d in m["depends_on"]:
        assert d["required"] is False and len(d["on_missing"].split()) >= 8, d["module"]
    assert not {"M04", "M16"} & {d["module"] for d in m["depends_on"]}     # private for now (2026-11-12)
