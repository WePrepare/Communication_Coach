"""Step 3-5: ingest, stored measures, timeline, M13 evidence, alignment, live adapter (no sockets)."""
import pytest
from ai_core.evidence import sha256_hex
from ai_core.testing import assert_service_only
from fastapi.testclient import TestClient

from backend_M17_Communication_Coach import align, upstreams
from backend_M17_Communication_Coach import speech_shim as sp
from backend_M17_Communication_Coach.app import app
from backend_M17_Communication_Coach.m13 import adapt_evidence
from backend_M17_Communication_Coach.upstreams import FixtureUpstreams, LiveUpstreams

ANSWER = ("A hash map gives constant time lookup because it hashes the key to a bucket. "
          "Um, collisions are handled by chaining, you know, or by open addressing, I think.")
SECRET = {"X-Service-Secret": None}


def m11_words(text, ms=400, start=2000):
    import re
    t, out = start, []
    for m in re.finditer(r"[A-Za-z']+", text):
        out.append({"word": m.group(), "start_ms": t, "end_ms": t + ms, "confidence": 0.9})
        t += ms
    return out


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _fixture_upstreams():
    upstreams.set_reader(FixtureUpstreams())
    yield
    upstreams.set_reader(None)


def secret():
    from ai_core import service
    return service.headers()


def student(cid):
    return {"X-Role": "student", "X-Candidate-Id": cid}


def post_turn(client, cid="riya", tid="t-1", source="M06", **kw):
    body = {"source_module": source, "turn_id": tid, "candidate_id": cid, "text": ANSWER,
            "words": m11_words(ANSWER), "question_end_ms": 1000, **kw}
    return client.post("/v1/coach/turns", json=body, headers=secret())


def test_ingest_requires_the_service_secret_and_refuses_everyone_else(client):
    body = {"source_module": "M06", "turn_id": "x", "candidate_id": "riya", "text": ANSWER}
    assert client.post("/v1/coach/turns", json=body).status_code == 401
    assert client.post("/v1/coach/turns", json=body, headers=student("riya")).status_code == 401
    assert_service_only(client, app)


def test_ingest_measures_a_spoken_answer_and_stores_a_copy(client):
    r = post_turn(client, tid="t-spoken")
    assert r.status_code == 201
    got = r.json()
    assert got["created"] is True and got["modality"] == "spoken" and got["disposition"] == "coaching"
    m = got["measures"]
    assert m["pace_wpm"]["value"] and m["time_to_first_word_ms"]["value"] == 1000
    assert m["fillers_per_100w"]["value"] > 0 and "minimum" in m["fillers_per_100w"]["note"]


@pytest.mark.gate
def test_ec_17_10_same_turn_twice_is_one_row(client):
    a, b = post_turn(client, tid="t-dup").json(), post_turn(client, tid="t-dup").json()
    assert a["created"] is True and b["created"] is False and a["measures"] == b["measures"]


@pytest.mark.gate
def test_ac_17_2_a_typed_answer_stores_null_pace_pause_filler_not_zero(client):
    r = client.post("/v1/coach/turns", json={"source_module": "M06", "turn_id": "t-typed", "candidate_id": "riya",
                                              "text": ANSWER, "modality": "typed"}, headers=secret()).json()
    for name in ("pace_wpm", "time_to_first_word_ms", "pauses_over_1500ms", "fillers_per_100w", "restarts"):
        assert r["measures"][name]["value"] is None and r["measures"][name]["note"]
    tl = client.get("/v1/coach/turns/t-typed/timeline", headers=student("riya")).json()
    assert {m["kind"] for lane in tl["lanes"].values() for m in lane} <= {"word", "hedge"}
    assert all(m["t_ms"] is None for lane in tl["lanes"].values() for m in lane)


def test_ec_17_1_browser_recogniser_means_fillers_not_measured_and_says_why(client):
    r = post_turn(client, tid="t-browser", recogniser="browser").json()
    assert r["measures"]["fillers_per_100w"]["value"] is None and "deletes" in r["measures"]["fillers_per_100w"]["note"]
    assert r["measures"]["pace_wpm"]["value"] is not None
    tl = client.get("/v1/coach/turns/t-browser/timeline", headers=student("riya")).json()
    assert "deletes" in tl["omitted"]["delivery"]


@pytest.mark.gate
def test_ac_17_1_every_stored_and_served_mark_resolves_in_the_stored_transcript(client):
    post_turn(client, tid="t-marks")
    tl = client.get("/v1/coach/turns/t-marks/timeline", headers=student("riya")).json()
    marks = [m for lane in tl["lanes"].values() for m in lane]
    assert {m["kind"] for m in marks} >= {"word", "filler", "hedge"}
    assert all(tl["text"][m["start"]:m["end"]] == m["surface"] and m["start"] < m["end"] for m in marks)
    assert tl["audio"]["available"] is False and "recording" in tl["audio"]["reason"]      # EC-17.3


def test_timeline_is_the_owners_only(client):
    post_turn(client, tid="t-private")
    assert client.get("/v1/coach/turns/t-private/timeline", headers=student("asha")).status_code == 403
    assert client.get("/v1/coach/turns/t-private/timeline", headers=student("riya")).status_code == 200
    assert client.get("/v1/coach/turns/no-such/timeline", headers=student("riya")).status_code == 404


def test_no_transcript_sent_and_m11_has_none_is_a_clear_424_and_nothing_stored(client):
    r = client.post("/v1/coach/turns", json={"source_module": "M06", "turn_id": "t-none", "candidate_id": "riya"},
                    headers=secret())
    assert r.status_code == 424 and "cannot be coached yet" in r.json()["detail"]
    assert client.get("/v1/coach/turns/t-none/timeline", headers=student("riya")).status_code == 404


def test_transcript_pulled_from_m11_when_not_sent(client):
    upstreams.set_reader(FixtureUpstreams(transcripts={"t-pull": {"text": ANSWER, "words": m11_words(ANSWER)}}))
    r = client.post("/v1/coach/turns", json={"source_module": "M20", "turn_id": "t-pull", "candidate_id": "riya",
                                              "question_end_ms": 1000}, headers=secret())
    assert r.status_code == 201 and r.json()["measures"]["pace_wpm"]["value"]


def test_ec_17_5_code_switched_span_is_not_a_filler(client):
    text = "The index lives in memory. Matlab yeh like bhai hmm theek hai, so it is fast enough for us."
    s, e = text.index("yeh"), text.index("theek hai") + 9
    plain = post_turn(client, tid="t-cs-a", text=text, words=m11_words(text)).json()
    sw = post_turn(client, tid="t-cs-b", text=text, words=m11_words(text), non_english_spans=[[s, e]]).json()
    assert plain["measures"]["fillers_per_100w"]["value"] > sw["measures"]["fillers_per_100w"]["value"]
    assert sw["measures"]["pace_wpm"]["value"] is not None


def test_ec_17_6_cut_off_answer_is_not_marked_unfinished(client):
    t = "We could use a heap and then we pop the"
    assert post_turn(client, tid="t-c1", text=t, words=m11_words(t)).json()["measures"]["unfinished_ending"]["value"] is True
    assert post_turn(client, tid="t-c2", text=t, words=m11_words(t), cut_off=True).json()["measures"]["unfinished_ending"]["value"] is None


def test_ec_17_8_switch_turns_off_filler_coaching_and_stores_no_reason(client):
    post_turn(client, cid="switch-kid", tid="t-sw")
    before = client.get("/v1/coach/turns/t-sw/timeline", headers=student("switch-kid")).json()
    assert before["measures"]["fillers_per_100w"]["value"] is not None
    got = client.put("/v1/coach/candidates/switch-kid/settings", json={"filler_coaching_off": True},
                     headers=student("switch-kid")).json()
    assert got == {"filler_coaching_off": True, "coaching_off": False}             # nothing else, in particular no reason
    after = client.get("/v1/coach/turns/t-sw/timeline", headers=student("switch-kid")).json()
    assert "fillers_per_100w" not in after["measures"] and "restarts" not in after["measures"]
    assert not any(m["kind"] in ("filler", "restart") for m in after["lanes"]["delivery"])


# ------------------------------------------------------------------ alignment
def test_align_maps_m11_words_onto_characters_in_order_and_skips_what_it_cannot_find():
    text = "Um, a hash map, a hash map works."
    ws = align.align_words(text, [{"word": "Um,", "start_ms": 0, "end_ms": 1}, {"word": "a", "start_ms": 2, "end_ms": 3},
                                  {"word": "hash", "start_ms": 4, "end_ms": 5}, {"word": "ghost", "start_ms": 6, "end_ms": 7},
                                  {"word": "map", "start_ms": 8, "end_ms": 9}])
    assert [text[w.start:w.end] for w in ws] == ["Um", "a", "hash", "map"] and ws[-1].t_end_ms == 9


# ------------------------------------------------------------------ M13 evidence
def drawer(text, *, checksum=None, intact=True, quote=None, start=2, end=22, verified=True, art="a1"):
    q = text[start:end] if quote is None else quote
    return {"turn_id": "t", "artifacts": [{"artifact_id": "a1", "artifact_type": "transcript", "text": text,
                                           "checksum": checksum or sha256_hex(text), "intact": intact, "neutralised": []}],
            "dimensions": [{"dimension_key": "correctness", "missing_key_points": ["load factor"], "spans": [
                {"quote": q, "start": start, "end": end, "t_ms": 1200, "artifact_id": art, "verified": verified}]}]}


def test_m13_is_really_asked_unless_a_test_says_otherwise(monkeypatch):
    """A server started without M17_UPSTREAMS ran on the canned reader, so no answer ever showed its key points."""
    import importlib

    from backend_M17_Communication_Coach import config
    monkeypatch.delenv("M17_UPSTREAMS")
    try:
        assert importlib.reload(config).UPSTREAMS == "live"
    finally:
        monkeypatch.undo()
        importlib.reload(config)


def test_m13_evidence_becomes_key_points_only_when_it_is_the_same_text():
    ok = adapt_evidence(drawer(ANSWER), ANSWER)
    assert ok["key_points"] == [{"start": 2, "end": 22, "label": "correctness", "covered": True}]
    assert ok["missed"] == ["load factor"]
    for bad in (drawer(ANSWER, intact=False), drawer(ANSWER + " extra", ), drawer(ANSWER, checksum="deadbeef")):
        assert "omitted_reason" in adapt_evidence(bad, ANSWER)
    for bad in (drawer(ANSWER, verified=False), drawer(ANSWER, quote="not what was said"), drawer(ANSWER, art="a2"),
                drawer(ANSWER, start=5, end=9999)):
        got = adapt_evidence(bad, ANSWER)
        assert "key_points" not in got and "omitted_reason" in got
    assert adapt_evidence(None, ANSWER) is None


def test_key_point_lane_comes_from_m13_live_adapter_and_marks_resolve(client):
    payload = drawer(ANSWER)
    upstreams.set_reader(LiveUpstreams(fetch=lambda module, path, cid: payload if module == "M13" and "/evidence" in path else None))
    post_turn(client, tid="t-kp")
    tl = client.get("/v1/coach/turns/t-kp/timeline", headers=student("riya")).json()
    kp = tl["lanes"]["key_points"][0]
    assert tl["text"][kp["start"]:kp["end"]] == kp["surface"] == ANSWER[2:22] and kp["t_ms"] is not None
    assert tl["missed_key_points"] == ["load factor"]


def test_ec_17_2_unscored_turn_has_no_key_point_lane_and_says_why(client):
    post_turn(client, tid="t-unscored")
    tl = client.get("/v1/coach/turns/t-unscored/timeline", headers=student("riya")).json()
    assert "key_points" not in tl["lanes"] and "not scored" in tl["omitted"]["key_points"]


def test_live_adapter_is_none_when_m13_is_down_and_asks_the_right_url():
    seen = []
    live = LiveUpstreams(fetch=lambda m, p, c: seen.append((m, p, c)))
    assert live.evidence("abc", "riya") is None and seen == [("M13", "/v1/evaluations/abc/evidence", "riya")]
    assert live.transcript("abc") is None                         # M11 keeps none; the closer of the turn sends it


def test_live_adapter_http_failure_is_none_not_a_raise(monkeypatch):
    import urllib.error
    import urllib.request

    def refuse(*a, **k):                                           # no socket is opened: the call is replaced
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    assert LiveUpstreams()._http("M13", "/v1/evaluations/x/evidence", "riya") is None


def test_m06_m20_shape_duration_and_silence_without_word_timings_gives_pace_and_wait_but_not_pauses(client):
    """M06 and M20 send how long the student spoke and how long they waited, not per-word times (checked in their code)."""
    r = client.post("/v1/coach/turns", json={"source_module": "M20", "turn_id": "t-room", "candidate_id": "riya", "text": ANSWER,
                                              "duration_ms": 12000, "silence_ms": 3400}, headers=secret()).json()
    m = r["measures"]
    assert r["modality"] == "spoken" and m["pace_wpm"]["value"] == round(len(sp.words(ANSWER)) / (12000 / 60000)) == 145 and m["time_to_first_word_ms"]["value"] == 3400
    assert m["pauses_over_1500ms"]["value"] is None and "word timings" in m["pauses_over_1500ms"]["note"]
    tl = client.get("/v1/coach/turns/t-room/timeline", headers=student("riya")).json()
    assert all(mk["t_ms"] is None for lane in tl["lanes"].values() for mk in lane)       # marks resolve in text, with no times
    assert any(mk["kind"] == "filler" for mk in tl["lanes"]["delivery"])


def test_too_short_a_duration_gives_no_pace_not_a_huge_one(client):
    r = client.post("/v1/coach/turns", json={"source_module": "M20", "turn_id": "t-blip", "candidate_id": "riya", "text": ANSWER,
                                              "duration_ms": 1500}, headers=secret()).json()
    assert r["measures"]["pace_wpm"]["value"] is None


def test_align_keeps_repeated_words_in_order_each_on_its_own_characters():
    text = "a hash map, a hash map"
    ws = align.align_words(text, [{"word": w, "start_ms": i * 10, "end_ms": i * 10 + 5}
                                  for i, w in enumerate(["a", "hash", "map", "a", "hash", "map"])])
    assert [(w.start, w.end) for w in ws] == [(0, 1), (2, 6), (7, 10), (12, 13), (14, 18), (19, 22)]
    assert [w.t_start_ms for w in ws] == [0, 10, 20, 30, 40, 50]


# ------------------------------------------------------------------ one id, two modules
def test_a_shared_turn_id_never_opens_one_students_answer_to_another(client):
    for source, cid, text in (("M06", "twin-a", "Mine is about hash maps."), ("M20", "twin-b", "Theirs is about queues.")):
        client.post("/v1/coach/turns", json={"source_module": source, "turn_id": "t-twin", "candidate_id": cid,
                                             "text": text}, headers=secret())
    url = "/v1/coach/turns/t-twin/timeline"
    assert client.get(url + "?source_module=M20", headers=student("twin-a")).status_code == 403
    assert client.get(url + "?source_module=M06", headers=student("twin-b")).status_code == 403
    for cid, text in (("twin-a", "Mine is about hash maps."), ("twin-b", "Theirs is about queues.")):
        for query in ("", "?source_module=M06" if cid == "twin-a" else "?source_module=M20"):
            got = client.get(url + query, headers=student(cid))
            assert got.status_code == 200 and got.json()["text"] == text, (cid, query, got.text)
    assert client.get(url, headers=student("someone-else")).status_code == 403
