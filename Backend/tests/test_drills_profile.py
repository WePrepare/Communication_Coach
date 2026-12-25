"""Step 7-11: profile from stored answers, trends, drill sessions, attempts, prescriptions, writer, observations."""
import json

import pytest
from fastapi.testclient import TestClient

from backend_M17_Communication_Coach import coach, upstreams
from backend_M17_Communication_Coach.app import app
from backend_M17_Communication_Coach.feedback import Fact, make_fact
from backend_M17_Communication_Coach.llm import build_writer
from backend_M17_Communication_Coach.observations import build_observations
from backend_M17_Communication_Coach.profile import ConceptState, Profile
from backend_M17_Communication_Coach.upstreams import FixtureUpstreams

CLEAN = "A hash map hashes the key to a bucket. Lookup is constant time on average because buckets stay small."
UMMY = ("A hash map hashes the key. Um, um, then it goes to a bucket, you know, and um, you know, "
        "lookup is constant, um, on average, you know, because buckets stay small.")


def words(text, ms=450, start=2000):   # 450: CLEAN lasts over the 8 s an answer needs to count
    import re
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


def send(client, cid, tid, text, **kw):
    r = client.post("/v1/coach/turns", json={"source_module": "M06", "turn_id": tid, "candidate_id": cid, "text": text,
                                             "words": words(text), "question_end_ms": 1000, **kw}, headers=secret())
    assert r.status_code == 201, r.text
    return r.json()


# ------------------------------------------------------------------ profile (FR-17.7/8/9)
def test_profile_is_low_data_until_three_spoken_answers_then_names_one_focus_with_a_quote(client):
    cid = "p-focus"
    send(client, cid, "a1", CLEAN)
    send(client, cid, "a2", CLEAN)
    low = client.get(f"/v1/coach/candidates/{cid}/profile", headers=me(cid)).json()
    assert low["focus"] is None and low["spoken_answers"] == 2 and "2 of 3" in low["message"]
    send(client, cid, "a3", UMMY)
    send(client, cid, "a4", CLEAN)
    got = client.get(f"/v1/coach/candidates/{cid}/profile", headers=me(cid)).json()
    assert got["focus"]["concept"] == "filler_reduction" and got["focus"]["quote"] in UMMY
    assert got["focus_drill"]["id"] == "pause_dont_fill" and got["disposition"] == "coaching"


def test_typed_answers_never_count_toward_the_gate_through_the_api(client):
    cid = "p-typed"
    for i in range(4):
        send(client, cid, f"ty{i}", CLEAN, modality="typed")
    got = client.get(f"/v1/coach/candidates/{cid}/profile", headers=me(cid)).json()
    assert got["spoken_answers"] == 0 and got["focus"] is None


def test_profile_states_are_persisted(client):
    from sqlmodel import Session, select

    from backend_M17_Communication_Coach import db
    from backend_M17_Communication_Coach.tables import M17ProfileState
    cid = "p-persist"
    send(client, cid, "x1", CLEAN)
    with Session(db.engine) as s:
        rows = s.exec(select(M17ProfileState).where(M17ProfileState.candidate_id == cid)).all()
    assert rows and all(r.state == "untested" for r in rows)


def test_trend_is_version_scoped_and_drops_not_measured(client):
    cid = "p-trend"
    for i, t in enumerate([UMMY, UMMY, CLEAN, CLEAN]):
        send(client, cid, f"tr{i}", t)
    send(client, cid, "tr-typed", CLEAN, modality="typed")
    got = client.get(f"/v1/coach/candidates/{cid}/trend", params={"measure": "fillers_per_100w"}, headers=me(cid)).json()
    assert len(got["segments"]) == 1 and got["segments"][0]["values"][-1] == 0 and got["not_measured"] == 1
    assert client.get(f"/v1/coach/candidates/{cid}/trend", params={"measure": "bogus"}, headers=me(cid)).status_code == 404


def test_everything_is_the_owners_only(client):
    for path in ("/profile", "/prescriptions", "/settings"):
        assert client.get(f"/v1/coach/candidates/p-focus{path}", headers=me("asha")).status_code == 403
    assert client.get("/v1/coach/candidates/p-focus/trend", params={"measure": "word_count"}, headers=me("asha")).status_code == 403


# ------------------------------------------------------------------ drills (FR-17.10..12)
def test_re_answer_needs_the_students_own_question_and_says_so_plainly(client):
    cid = "d-none"
    r = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "re_answer"}, headers=me(cid))
    assert r.status_code == 424 and "Do an interview first" in r.json()["detail"]


def test_body_scoped_candidate_is_checked_too(client):
    r = client.post("/v1/coach/sessions", json={"candidate_id": "riya", "drill_id": "sixty_seconds"}, headers=me("asha"))
    assert r.status_code == 403
    assert client.post("/v1/coach/sessions", json={"candidate_id": "riya", "drill_id": "sixty_seconds"}).status_code in (401, 403)
    assert client.post("/v1/coach/sessions", json={"candidate_id": "riya", "drill_id": "nope"}, headers=me("riya")).status_code == 404


def test_attempt_on_a_drill_with_no_baseline_says_nothing_to_compare_and_never_invents_one(client):
    cid = "d-first"
    s = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "sixty_seconds"}, headers=me(cid)).json()
    assert s["prompt_source"] == "student_choice" and s["has_baseline"] is False and s["time_limit_s"] == 60
    r = client.post(f"/v1/coach/sessions/{s['id']}/attempts", json={"text": CLEAN, "words": words(CLEAN), "question_end_ms": 1000},
                    headers=me(cid)).json()
    assert r["baseline"] is None and r["comparison"] == [] and "first attempt" in r["what_changed"]
    assert r["timeline"]["lanes"]["words"] and r["disposition"] == "coaching" and r["words_by"] == "numbers"


def test_answer_first_drill_says_whether_the_first_sentence_was_the_answer(client):
    """Row 29 of the 20 Dec live run: the drill returned structure numbers but nothing on the one thing it is for."""
    cid = "d-first-sentence"
    sid = lambda: client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "answer_first"}, headers=me(cid)).json()  # noqa: E731
    body = lambda t: {"text": t, "words": words(t), "question_end_ms": 1000}   # noqa: E731
    asked = "What is a hash map? " + CLEAN
    url = lambda s: f"/v1/coach/sessions/{s['id']}/attempts"   # noqa: E731
    first = sid()
    r1 = client.post(url(first), json=body(asked), headers=me(cid)).json()
    assert r1["timeline"]["measures"]["opens_with_warmup"]["value"] is True
    second = sid()
    r2 = client.post(url(second), json=body(CLEAN), headers=me(cid)).json()
    by = {c["measure"]: c for c in r2["comparison"]}
    assert by["opens_with_warmup"]["label"] == "Opened with a warm-up instead of the answer"
    assert (by["opens_with_warmup"]["before"], by["opens_with_warmup"]["after"]) == (True, False)
    assert by["opens_with_warmup"]["verdict"] == "better"


def test_re_answer_compares_with_the_original_and_feedback_cites_only_real_numbers(client):
    cid = "d-re"
    send(client, cid, "orig", UMMY, question="Explain how a hash map works.")
    s = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "re_answer"}, headers=me(cid)).json()
    assert s["prompt"] == "Explain how a hash map works." and s["has_baseline"] is True
    r = client.post(f"/v1/coach/sessions/{s['id']}/attempts", json={"text": CLEAN, "words": words(CLEAN), "question_end_ms": 1000},
                    headers=me(cid)).json()
    by = {c["measure"]: c for c in r["comparison"]}
    assert r["baseline"] == "source_turn" and by["fillers_per_100w"]["verdict"] == "better"
    assert by["fillers_per_100w"]["after"] == 0 and by["fillers_per_100w"]["before"] > 5
    assert r["what_changed"].startswith("Fillers per 100 words went from")
    from backend_M17_Communication_Coach.feedback import CITE, NUMBER
    assert r["feedback"] and all(CITE.search(line) for line in r["feedback"])
    allowed = {n for c in r["comparison"] for n in (str(c["before"]), str(c["after"]))}
    for line in r["feedback"]:
        assert all(n in allowed or n in {"100", "1.5", "1"} for n in NUMBER.findall(CITE.sub("", line))), line


def test_a_drill_is_worded_on_the_students_own_key(client, monkeypatch):
    """The other modules act for the student whose request it is; this one always used the platform's key."""
    from ai_core import student_keys

    seen = []
    monkeypatch.setattr(coach, "build_writer", lambda: seen.append(student_keys.acting()))
    cid = "d-key"
    s = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "sixty_seconds"}, headers=me(cid)).json()
    client.post(f"/v1/coach/sessions/{s['id']}/attempts", json={"text": CLEAN, "words": words(CLEAN)}, headers=me(cid))
    assert seen == [cid]


def test_the_question_put_again_is_the_last_one_really_answered(client):
    cid = "d-which"
    send(client, cid, "main", CLEAN, question="Explain how a hash map works.")
    send(client, cid, "short", "Not really, no.", question="Anything else to add?")
    send(client, cid, "end", CLEAN, question="Before we finish, do you have any questions for me?")
    for drill in ("re_answer", "three_sentences", "under_the_clock"):
        s = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": drill}, headers=me(cid)).json()
        assert s["prompt"] == "Explain how a hash map works.", drill


def test_second_attempt_at_a_topic_free_drill_compares_with_the_previous_attempt(client):
    cid = "d-prev"
    body = lambda t: {"text": t, "words": words(t), "question_end_ms": 1000}   # noqa: E731
    sid = lambda: client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "pause_dont_fill"}, headers=me(cid))  # noqa: E731
    assert sid().status_code == 424                                                    # nothing of theirs to read back yet
    send(client, cid, "own", UMMY)
    s1 = sid().json()
    assert s1["prompt_source"] == "own_turn" and UMMY in s1["prompt"]
    client.post(f"/v1/coach/sessions/{s1['id']}/attempts", json=body(UMMY), headers=me(cid))
    s2 = sid().json()                                                                  # the source turn is still the baseline
    assert s2["has_baseline"] is True


def test_under_the_clock_pressure_rises_with_each_sitting(client):
    cid = "d-clock"
    send(client, cid, "q", CLEAN, question="Why is a hash lookup fast?")
    limits = [client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "under_the_clock"},
                          headers=me(cid)).json()["time_limit_s"] for _ in range(4)]
    assert limits == [60, 45, 30, 20]                                                  # never below 20 s


def test_attempt_session_is_the_owners_only(client):
    cid = "d-own"
    s = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "sixty_seconds"}, headers=me(cid)).json()
    url = f"/v1/coach/sessions/{s['id']}/attempts"
    assert client.post(url, json={"text": CLEAN}, headers=me("asha")).status_code == 403
    assert client.post("/v1/coach/sessions/not-a-uuid/attempts", json={"text": CLEAN}, headers=me(cid)).status_code == 404


# ------------------------------------------------------------------ prescriptions (FR-17.14/26)
def test_prescription_service_only_then_done_by_an_attempt_and_skip_is_without_judgement(client):
    cid = "r-1"
    body = {"candidate_id": cid, "drill_id": "buy_thinking_time", "prescribed_by": "M16", "reason": "slow starts", "length_s": 30}
    assert client.post("/v1/coach/prescriptions", json=body, headers=me(cid)).status_code == 401
    rx = client.post("/v1/coach/prescriptions", json=body, headers=secret()).json()
    rx2 = client.post("/v1/coach/prescriptions", json={**body, "drill_id": "trade_off", "length_s": None}, headers=secret()).json()
    got = client.get(f"/v1/coach/candidates/{cid}/prescriptions", headers=me(cid)).json()
    assert got["adherence"] == {"open": 2, "done": 0, "skipped": 0}
    s = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "buy_thinking_time"}, headers=me(cid)).json()
    assert s["time_limit_s"] == 30                                                     # a shorter drill is honoured (FR-17.26)
    client.post(f"/v1/coach/sessions/{s['id']}/attempts", json={"text": CLEAN, "words": words(CLEAN)}, headers=me(cid))
    assert client.post(f"/v1/coach/candidates/{cid}/prescriptions/{rx2['id']}/skip", headers=me(cid)).json()["status"] == "skipped"
    final = client.get(f"/v1/coach/candidates/{cid}/prescriptions", headers=me(cid)).json()
    assert final["adherence"] == {"open": 0, "done": 1, "skipped": 1} and rx["status"] == "open"
    assert client.post(f"/v1/coach/candidates/{cid}/prescriptions/{rx2['id']}/skip", headers=me("asha")).status_code == 403
    assert client.post("/v1/coach/prescriptions", json={**body, "drill_id": "nope"}, headers=secret()).status_code == 404


# ------------------------------------------------------------------ feedback writer wiring (rule 4)
def _comparison_session(client, cid):
    send(client, cid, "o", UMMY, question="Explain a hash map.")
    return client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "re_answer"}, headers=me(cid)).json()


def test_model_lines_that_break_rule_4_are_cut_and_good_ones_kept(client):
    from sqlmodel import Session

    from backend_M17_Communication_Coach import db
    from backend_M17_Communication_Coach.tables import M17DrillSession
    s = _comparison_session(client, "w-1")
    with Session(db.engine) as dbs:
        sit = dbs.get(M17DrillSession, __import__("uuid").UUID(s["id"]))
        out = coach.attempt(dbs, upstreams.get_reader(), sit, {"text": CLEAN, "words": words(CLEAN), "question_end_ms": 1000},
                            writer=lambda facts: ["Your accent is clear. [1]", "Fillers fell by 90 percent! [1]", "Great job!",
                                                  f"{facts[0].text.split(':')[0]} improved. [1]"])
    assert out["words_by"] == "model"
    assert all("accent" not in x and "90" not in x for x in out["feedback"]) and out["feedback"]


def test_writer_off_without_a_key_and_on_with_one(monkeypatch):
    for k in ("GROQ_API_KEYS", "GROQ_API_KEY", "NVIDIA_API_KEYS", "NVIDIA_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    assert build_writer() is None                                          # no key: numbers only, never a raise
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    calls = []

    def post(url, key, body, timeout):
        calls.append((url, key, body))
        return {"choices": [{"message": {"content": json.dumps(["Your fillers fell from 9 to 2. [1]"])}}]}

    gen = build_writer(post)
    if gen is None:                                                        # the generation tier may be served by another provider
        pytest.skip("generation tier is not on a provider this test sets a key for")
    assert gen([make_fact(1, "Fillers: 2 (was 9)")]) == ["Your fillers fell from 9 to 2. [1]"]
    assert calls[0][1] == "test-key" and "Never mention accent" in calls[0][2]["messages"][0]["content"]


# ------------------------------------------------------------------ observations, built but NOT sent (private for now)
def _profile(*states):
    return Profile(tuple(ConceptState(c, s, n) for c, s, n in states), None, 5, "")


@pytest.mark.gate
def test_ac_17_4_observations_are_communication_only_behind_consent_and_never_for_untested():
    p = _profile(("filler_reduction", "needs_work", 4), ("pace_and_pausing", "untested", 0), ("answer_structuring", "steady", 5))
    assert build_observations("riya", p, practice_consent=False) == []
    got = build_observations("riya", p, practice_consent=True)
    assert {o["concept"] for o in got} == {"concept:filler_reduction", "concept:answer_structuring"}
    assert all(o["domain"] == "communication" and o["response_model"] == "none" and o["disposition"] == "coaching" for o in got)
    with pytest.raises(ValueError):
        build_observations("riya", _profile(("hash_maps", "needs_work", 4)), practice_consent=True)


def test_no_network_call_to_m04_exists_anywhere_in_m17():
    import pathlib
    src = "\n".join(p.read_text(encoding="utf-8") for p in pathlib.Path(coach.__file__).parent.glob("*.py") if p.name != "speech_shim.py")
    assert "8104" not in src.replace('"M04"', "") and "/observations" not in src      # private until connected
    assert Fact                                                                        # (imported only to keep the type honest)


def test_a_student_cannot_borrow_another_students_answer_as_a_drill_source(client):
    send(client, "owner-a", "private-turn", UMMY, question="Explain a hash map.")
    r = client.post("/v1/coach/sessions", json={"candidate_id": "thief-b", "drill_id": "re_answer", "source_turn_id": "private-turn"},
                    headers=me("thief-b"))
    assert r.status_code == 424 and "not one of yours" in r.json()["detail"]
    ok = client.post("/v1/coach/sessions", json={"candidate_id": "owner-a", "drill_id": "re_answer", "source_turn_id": "private-turn"},
                     headers=me("owner-a"))
    assert ok.status_code == 201


def test_a_student_cannot_skip_someone_elses_prescription(client):
    rx = client.post("/v1/coach/prescriptions", json={"candidate_id": "rx-owner", "drill_id": "trade_off"}, headers=secret()).json()
    # asha uses HER OWN path (so the path guard lets her in) but names rx-owner's prescription id.
    assert client.post(f"/v1/coach/candidates/asha/prescriptions/{rx['id']}/skip", headers=me("asha")).status_code == 404
    still = client.get("/v1/coach/candidates/rx-owner/prescriptions", headers=me("rx-owner")).json()
    assert still["adherence"]["open"] == 1 and still["adherence"]["skipped"] == 0


# ------------------------------------------------------------------ practice is not evidence
def test_practice_drills_never_count_toward_the_profile_or_the_trend(client):
    cid = "p-practice"
    send(client, cid, "pp-1", UMMY)
    for _ in range(3):
        s = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "pause_dont_fill"}, headers=me(cid)).json()
        client.post(f"/v1/coach/sessions/{s['id']}/attempts", headers=me(cid),
                    json={"text": CLEAN, "words": words(CLEAN), "question_end_ms": 1000})
    got = client.get(f"/v1/coach/candidates/{cid}/profile", headers=me(cid)).json()
    assert got["spoken_answers"] == 1 and got["focus"] is None and "1 of 3" in got["message"]
    trend = client.get(f"/v1/coach/candidates/{cid}/trend?measure=fillers_per_100w", headers=me(cid)).json()
    assert trend["answers"] == 1
