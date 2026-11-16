"""FR-17.18: floor evidence from M14 shows `handling_interruptions`. Never a weakness, never from the words."""
import pytest
from conftest import make_turn
from fastapi.testclient import TestClient
from test_ingest_timeline import m11_words, secret, student

from backend_M17_Communication_Coach import upstreams
from backend_M17_Communication_Coach.app import app
from backend_M17_Communication_Coach.detectors import EVIDENCE_PRESENCE
from backend_M17_Communication_Coach.measures import compute_measures
from backend_M17_Communication_Coach.models import Turn
from backend_M17_Communication_Coach.profile import PROFILED, AnswerRecord, build_profile
from backend_M17_Communication_Coach.upstreams import FixtureUpstreams

TEXT = "A hash map hashes the key to a bucket. Lookup is constant time on average. Collisions use chaining."


def with_cut_ins(cut_ins, **kw):
    t = make_turn(TEXT, **kw)
    return Turn(t.source_module, t.turn_id, t.candidate_id, t.text, words=t.words, question_end_ms=t.question_end_ms,
                modality=kw.get("modality", "spoken"), cut_ins=cut_ins)


def rec(i, cut_ins):
    t = with_cut_ins(cut_ins)
    return AnswerRecord(f"t{i}", TEXT, True, compute_measures(Turn(t.source_module, f"t{i}", "c", t.text, words=t.words,
                                                                    question_end_ms=1000, cut_ins=cut_ins)))


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _fixture_upstreams():
    upstreams.set_reader(FixtureUpstreams())
    yield
    upstreams.set_reader(None)


def test_recovering_after_being_cut_in_on_is_seen():
    m = compute_measures(with_cut_ins(((9000, False), (21000, True))))["recovered_after_cut_in"]
    assert m.value is True and m.unit == "bool"


def test_being_cut_in_on_without_getting_back_is_false_not_missing():
    assert compute_measures(with_cut_ins(((9000, False),)))["recovered_after_cut_in"].value is False


@pytest.mark.parametrize("cut_ins,why", [(None, "No floor evidence"), ((), "No one cut in")])
def test_nothing_to_recover_from_is_not_measured_never_false_or_zero(cut_ins, why):
    m = compute_measures(with_cut_ins(cut_ins))["recovered_after_cut_in"]
    assert m.value is None and why in m.note


def test_a_typed_answer_has_no_floor_measure():
    t = Turn("M06", "x", "c", TEXT, modality="typed", cut_ins=((1, True),))
    assert compute_measures(t)["recovered_after_cut_in"].value is None


def test_the_words_alone_never_show_it():
    """Nothing in the transcript can say 'I got back to my point': only M14 can."""
    said = "As I was saying, to get back to my point, hash maps use buckets. Sorry, where was I? Anyway."
    assert compute_measures(make_turn(said))["recovered_after_cut_in"].value is None


def test_the_concept_is_now_profiled_and_all_fifteen_are_covered():
    assert len(PROFILED) == 15 and "handling_interruptions" in PROFILED
    assert EVIDENCE_PRESENCE == {"handling_interruptions": "recovered_after_cut_in"}


def state(profile):
    return next(s for s in profile.states if s.concept == "handling_interruptions")


def test_seen_once_they_have_recovered_and_otherwise_untested():
    hist = [rec(1, ((5000, True),)), rec(2, None), rec(3, ())]
    assert (state(build_profile(hist)).state, state(build_profile(hist)).evidence_count) == ("seen", 1)
    none = [rec(i, None) for i in range(1, 4)]
    assert state(build_profile(none)).state == "untested"


@pytest.mark.gate
def test_rule_5_never_recovering_is_not_a_weakness_and_never_the_focus():
    """Being cut in on is not the student's doing: even three answers with no recovery are untested, not needs_work."""
    p = build_profile([rec(i, ((5000, False),)) for i in range(1, 5)])
    assert state(p).state == "untested"
    assert p.focus is None or p.focus.concept != "handling_interruptions"


# ---- through the service ---------------------------------------------------------------------------------------------
def post(client, tid, floor, cid="floor-fay"):
    body = {"source_module": "M14", "turn_id": tid, "candidate_id": cid, "text": TEXT, "words": m11_words(TEXT),
            "question_end_ms": 1000, "floor": floor}
    return client.post("/v1/coach/turns", json=body, headers=secret())


def test_floor_evidence_arrives_with_the_turn_and_is_measured(client):
    r = post(client, "f-1", {"cut_ins": [{"at_ms": 9000, "recovered": True}]})
    assert r.status_code == 201 and r.json()["measures"]["recovered_after_cut_in"]["value"] is True


def test_a_turn_sent_without_floor_has_the_measure_missing(client):
    r = post(client, "f-2", None)
    assert r.json()["measures"]["recovered_after_cut_in"]["value"] is None


def test_the_profile_route_shows_seen_after_three_answers(client):
    cid = "floor-gus"
    for i, floor in enumerate([{"cut_ins": [{"at_ms": 1, "recovered": True}]}, None, {"cut_ins": []}]):
        assert post(client, f"g-{i}", floor, cid).status_code == 201
    got = client.get(f"/v1/coach/candidates/{cid}/profile", headers=student(cid)).json()
    s = next(x for x in got["states"] if x["concept"] == "handling_interruptions")
    assert s["state"] == "seen"


def test_a_bad_floor_report_is_refused(client):
    assert post(client, "f-3", {"cut_ins": [{"at_ms": -5, "recovered": True}]}).status_code == 422
    assert post(client, "f-4", {"cut_ins": [{"recovered": True}]}).status_code == 422


def test_ingesting_the_same_turn_twice_keeps_the_first_floor_report(client):
    post(client, "f-5", {"cut_ins": [{"at_ms": 1, "recovered": True}]})
    again = post(client, "f-5", {"cut_ins": [{"at_ms": 1, "recovered": False}]})
    assert again.json()["created"] is False
    assert again.json()["measures"]["recovered_after_cut_in"]["value"] is True


# ---- the "Hold the floor" drill reads the recovery measure ----------------------------------------------------------------
def attempt(client, cid, sid, floor):
    body = {"text": TEXT, "words": m11_words(TEXT), "question_end_ms": 1000, "floor": floor}
    r = client.post(f"/v1/coach/sessions/{sid}/attempts", json=body, headers=student(cid))
    assert r.status_code == 201, r.text
    return r.json()


def test_the_floor_drill_reads_recovery_and_compares_it_with_the_last_attempt(client):
    from backend_M17_Communication_Coach.drills import BY_ID
    assert "recovered_after_cut_in" in BY_ID["hold_the_floor"].measures_read
    cid = "floor-hal"
    first = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "hold_the_floor"},
                        headers=student(cid)).json()
    one = attempt(client, cid, first["id"], {"cut_ins": [{"at_ms": 9000, "recovered": False}]})
    assert one["baseline"] is None and one["comparison"] == []                  # nothing to compare the first time
    second = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "hold_the_floor"},
                         headers=student(cid)).json()
    two = attempt(client, cid, second["id"], {"cut_ins": [{"at_ms": 9000, "recovered": True}]})
    row = next(c for c in two["comparison"] if c["measure"] == "recovered_after_cut_in")
    assert (row["before"], row["after"], row["verdict"]) == (False, True, "better")
    assert row["label"].startswith("Got back to your point")
    assert two["disposition"] == "coaching" and "score" not in two


def test_an_attempt_with_no_cut_in_says_not_compared_never_worse(client):
    cid = "floor-ida"
    s1 = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "hold_the_floor"}, headers=student(cid)).json()
    attempt(client, cid, s1["id"], {"cut_ins": [{"at_ms": 9000, "recovered": True}]})
    s2 = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "hold_the_floor"}, headers=student(cid)).json()
    two = attempt(client, cid, s2["id"], {"cut_ins": []})                       # nobody cut in this time
    row = next(c for c in two["comparison"] if c["measure"] == "recovered_after_cut_in")
    assert row["verdict"] == "not_compared"                                     # nothing to recover from is not a loss
