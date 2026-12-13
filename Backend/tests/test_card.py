"""The communication card: a baseline, a re-check, habits, a path and what is next. No score, level or rank anywhere."""
import json
import re

import pytest
from fastapi.testclient import TestClient

from backend_M17_Communication_Coach import card, upstreams
from backend_M17_Communication_Coach.app import app
from backend_M17_Communication_Coach.drills import CATALOGUE
from backend_M17_Communication_Coach.upstreams import FixtureUpstreams

CLEAN = "A hash map hashes the key to a bucket. Lookup is constant time on average because buckets stay small."
UMMY = ("Um, a hash map, um, hashes the key, you know, to a bucket, and, um, lookup is, you know, constant time, um, "
        "on average, I think, because, um, buckets stay small, you know.")
LONG_CLEAN = CLEAN + " A tree keeps keys in order and a hash map does not keep any order at all." * 8


def words(text, ms=450, start=2000):   # 450: CLEAN lasts over the 8 s an answer needs to count
    t, out = start, []
    for m in re.finditer(r"[A-Za-z']+", text):
        out.append({"word": m.group(), "start_ms": t, "end_ms": t + ms})
        t += ms
    return out


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _up():
    upstreams.set_reader(FixtureUpstreams())
    yield
    upstreams.set_reader(None)


def secret():
    from ai_core import service
    return service.headers()


def me(cid):
    return {"X-Role": "student", "X-Candidate-Id": cid}


def send(client, cid, n, text, source="M06", typed=False):
    body = {"source_module": source, "turn_id": f"{cid}-{n}", "candidate_id": cid, "text": text, "question_end_ms": 1000}
    if typed:
        body["modality"] = "typed"
    else:
        body["words"] = words(text)
    r = client.post("/v1/coach/turns", json=body, headers=secret())
    assert r.status_code == 201, r.text


def get_card(client, cid):
    r = client.get(f"/v1/coach/candidates/{cid}/card", headers=me(cid))
    assert r.status_code == 200, r.text
    return r.json()


# ---- nothing yet ------------------------------------------------------------------------------------------------------
def test_a_new_student_gets_an_honest_card_with_the_whole_path_and_a_first_drill(client):
    c = get_card(client, "card-new")
    assert c["baseline"] is None and c["latest"] is None and c["changes"] == []
    assert "baseline appears after 3 spoken answers; you have 0" in c["changes_note"]
    assert c["answers"] == {"spoken": 0, "needed_for_baseline": 3, "needed_for_recheck": 6}
    assert [s["stage"] for s in c["path"]] == ["foundation", "intermediate", "advanced"]
    assert c["drills_done"] == 0 and c["drills_total"] == len(CATALOGUE) == 19
    assert c["next_drill"]["id"] == "answer_first" and c["focus"] is None
    assert c["disposition"] == "coaching"


@pytest.mark.gate
def test_the_card_never_carries_a_score_a_level_a_rank_or_a_class_average(client):
    cid = "card-norank"
    for i in range(6):
        send(client, cid, i, UMMY if i < 3 else CLEAN)
    blob = json.dumps(get_card(client, cid)).lower()
    for forbidden in ('"score"', '"level"', '"rank"', "percentile", "cefr", "class average", "cohort"):
        assert forbidden not in blob, forbidden


# ---- baseline and re-check -------------------------------------------------------------------------------------------
def test_three_spoken_answers_make_a_baseline_and_say_when_the_re_check_comes(client):
    cid = "card-three"
    for i in range(3):
        send(client, cid, i, UMMY)
    c = get_card(client, cid)
    assert c["baseline"]["answers"] == 3 and c["latest"] is None and c["changes"] == []
    assert c["baseline"]["measures"]["fillers_per_100w"]["value"] > 10
    assert "re-check appears after 3 more spoken answers" in c["changes_note"]


def test_six_answers_give_a_re_check_that_compares_different_answers_with_the_baseline(client):
    cid = "card-six"
    for i in range(6):
        send(client, cid, i, UMMY if i < 3 else CLEAN)
    c = get_card(client, cid)
    assert c["baseline"]["answers"] == 3 and c["latest"]["answers"] == 3
    by = {x["measure"]: x for x in c["changes"]}
    assert by["fillers_per_100w"]["verdict"] == "better"
    assert by["fillers_per_100w"]["before"] > by["fillers_per_100w"]["after"] == 0
    assert by["fillers_per_100w"]["label"] == "Fillers per 100 words"
    assert c["changes_note"] is None


def test_the_baseline_is_the_first_answers_and_the_re_check_the_latest_whatever_came_between(client):
    cid = "card-between"
    for i in range(9):
        send(client, cid, i, UMMY if i < 3 else (LONG_CLEAN if i < 6 else CLEAN))
    c = get_card(client, cid)
    assert c["baseline"]["from"] <= c["baseline"]["to"] and c["latest"]["answers"] == 3
    assert c["baseline"]["measures"]["fillers_per_100w"]["value"] > c["latest"]["measures"]["fillers_per_100w"]["value"]


@pytest.mark.gate
def test_length_is_not_quality_a_rate_that_fell_only_because_answers_got_longer_is_not_an_improvement(client):
    cid = "card-long"
    for i in range(6):
        send(client, cid, i, UMMY if i < 3 else LONG_CLEAN)
    c = get_card(client, cid)
    by = {x["measure"]: x for x in c["changes"]}
    assert by["fillers_per_100w"]["verdict"] == "longer_answer"
    assert "longer" in c["changes_note"] and "not counted as an improvement" in c["changes_note"]


def test_typed_answers_and_practice_drills_are_never_the_baseline(client):
    cid = "card-notbase"
    for i in range(5):
        send(client, cid, i, UMMY, typed=True)                   # typed: no spoken evidence
    send(client, cid, 90, UMMY, source="M17")                    # a practice attempt, not an interview answer
    c = get_card(client, cid)
    assert c["answers"]["spoken"] == 0 and c["baseline"] is None


def test_a_missing_measure_is_not_measured_never_zero():
    m = card._window(None, [], lambda db, pk: {})
    assert m and all(v.value is None and "Not measured" in v.note for v in m.values())


# ---- habits, path, what is next --------------------------------------------------------------------------------------
def test_habits_seen_are_listed_in_words_and_the_focus_is_quoted_from_their_own_answer(client):
    cid = "card-habits"
    send(client, cid, 0, "Let me think about the edge cases first. " + UMMY)
    send(client, cid, 1, UMMY)
    send(client, cid, 2, UMMY)
    c = get_card(client, cid)
    assert "thinking_aloud" in c["habits"]["seen"]
    assert c["focus"]["concept"] == "filler_reduction" and "um" in c["focus"]["quote"].lower()
    assert c["next_drill"]["id"] == "pause_dont_fill"            # the focus drill comes first


def test_a_drill_attempt_moves_the_path_on(client):
    cid = "card-path"
    s = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "answer_first"}, headers=me(cid)).json()
    r = client.post(f"/v1/coach/sessions/{s['id']}/attempts", headers=me(cid),
                    json={"text": CLEAN, "words": words(CLEAN), "question_end_ms": 1000})
    assert r.status_code == 201
    c = get_card(client, cid)
    first = c["path"][0]["drills"][0]
    assert first["id"] == "answer_first" and first["done"] is True and first["attempts"] == 1
    assert c["drills_done"] == 1 and c["next_drill"]["id"] == "sixty_seconds"


def test_every_drill_sits_in_exactly_one_stage_and_the_listing_says_which(client):
    ids = [d for _, _, _, ds in card.STAGES for d in ds]
    assert sorted(ids) == sorted(d.id for d in CATALOGUE) and len(ids) == len(set(ids))
    listing = client.get("/v1/coach/drills", headers=me("anyone")).json()
    assert {d["id"]: d["stage"] for d in listing} == {d: card.stage_of(d) for d in ids}


@pytest.mark.gate
def test_only_the_student_can_read_their_card(client):
    send(client, "card-private", 0, UMMY)
    assert client.get("/v1/coach/candidates/card-private/card", headers=me("someone-else")).status_code == 403
    assert client.get("/v1/coach/candidates/card-private/card").status_code in (401, 403)
