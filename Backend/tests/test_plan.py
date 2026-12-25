"""The plan (todo branch, M17_Communication_Coach.md): coaching items, STAR rebuild, moments, switches, edge cases."""
import json
import re

import pytest
from fastapi.testclient import TestClient

from backend_M17_Communication_Coach import leverage, moments, star, upstreams
from backend_M17_Communication_Coach.app import app
from backend_M17_Communication_Coach.drills import CATALOGUE, FLUENCY_DRILLS, RECOVERY_PHRASES
from backend_M17_Communication_Coach.feedback import ACCENT
from backend_M17_Communication_Coach.upstreams import FixtureUpstreams

CLEAN = "A hash map hashes the key to a bucket. Lookup is constant time on average because buckets stay small."
UMMY = ("Um, a hash map, um, hashes the key, you know, to a bucket, and, um, lookup is, you know, constant time, um, "
        "on average, I think, because, um, buckets stay small, you know.")
NO_RESULT = ("There was a project in my sixth semester with a tight deadline. I was doing the backend part. "
             "I built three endpoints for the review and I wrote the tests for them.")
RESULT = " In the end we shipped it a week early."
WE = ("There was a project in our college where we had a deadline. We built the backend and we wrote our tests. "
      "I fixed one bug. In the end we shipped it.")
FLUENCY_WORDS = ("filler", "restart", "repeat", "pause", "pace_wpm", "time_to_first_word", "stutter", "stammer",
                 "disab", "switched off")


#: Signed-in staff need an id too, or the dev resolver reads them as nobody and the test proves nothing.
ADMIN = {"X-Role": "admin", "X-Candidate-Id": "staff-1"}


def words(text, ms=450, start=2000, confidence=None):
    t, out = start, []
    for m in re.finditer(r"[A-Za-z']+", text):
        w = {"word": m.group(), "start_ms": t, "end_ms": t + ms}
        if confidence is not None:
            w["confidence"] = confidence
        out.append(w)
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


def send(client, cid, n, text, **kw):
    kw.setdefault("words", words(text))
    body = {"source_module": "M06", "turn_id": f"{cid}-{n}", "candidate_id": cid, "text": text,
            "question_end_ms": 1000, **kw}
    r = client.post("/v1/coach/turns", json=body, headers=secret())
    assert r.status_code == 201, r.text
    return r.json()


def get(client, cid, path):
    r = client.get(f"/v1/coach/candidates/{cid}/{path}", headers=me(cid))
    assert r.status_code == 200, r.text
    return r.json()


def put(client, cid, **body):
    r = client.put(f"/v1/coach/candidates/{cid}/settings", json=body, headers=me(cid))
    assert r.status_code == 200, r.text


def timeline(client, cid, n):
    return client.get(f"/v1/coach/turns/{cid}-{n}/timeline", headers=me(cid)).json()


def busy(client, cid):
    """A student with several habits at once."""
    send(client, cid, 0, NO_RESULT)
    send(client, cid, 1, NO_RESULT)
    send(client, cid, 2, CLEAN)
    send(client, cid, 3, UMMY, question_end_ms=0, words=words(UMMY, start=9000))
    send(client, cid, 4, UMMY)


# ---- coaching items ------------------------------------------------------------------------------------------------
@pytest.mark.gate
def test_at_most_three_items_exactly_one_primary_and_each_quotes_the_student(client):
    busy(client, "items")
    got = get(client, "items", "coaching")
    items = got["items"]
    assert 2 <= len(items) <= 3 and [i["rank"] for i in items].count("primary") == 1 and items[0]["rank"] == "primary"
    for item in items:
        assert item["evidence"], item["signal"]
        for e in item["evidence"]:
            n = int(e["turn_id"].split("-")[-1])
            text = timeline(client, "items", n)["text"]
            a, b = e["span"]
            assert text[a:b] == e["caption"] and e["clip_uri"] is None
    assert get(client, "items", "profile")["focus"]["concept"] == items[0]["concept"]      # one focus, not two
    assert '"score"' not in json.dumps(got) and "leverage" not in json.dumps(got)


def test_nothing_is_claimed_below_three_answers_and_no_problem_is_manufactured(client):
    send(client, "few", 0, UMMY)
    assert get(client, "few", "coaching")["items"] == [] and "below 3" in get(client, "few", "coaching")["message"]
    for i in range(3):
        send(client, "fine", i, CLEAN)
    fine = get(client, "fine", "coaching")
    assert fine["items"] == [] and "Nothing stands out" in fine["message"]


def test_no_result_in_any_story_is_the_primary_item_even_beside_a_louder_habit(client):
    send(client, "noresult", 0, NO_RESULT, session_id="a")
    send(client, "noresult", 1, NO_RESULT, session_id="a")
    send(client, "noresult", 2, UMMY, session_id="a")
    send(client, "noresult", 3, UMMY, session_id="b")          # coached last sitting, and it still comes first
    got = get(client, "noresult", "coaching")["items"]
    assert got[0]["signal"] == "star_incomplete" and got[0]["drill_id"] == "star_rebuild"
    assert "filler_density" in [i["signal"] for i in got[1:]]
    states = {s["concept"]: s["state"] for s in get(client, "noresult", "profile")["states"]}
    assert states["project_storytelling"] == "needs_work"           # the list agrees with the focus


def test_saying_we_more_than_i_is_coached_as_ownership(client):
    for i in range(3):
        send(client, "wewe", i, WE)
    assert get(client, "wewe", "coaching")["items"][0]["signal"] == "ownership"
    assert leverage.ownership_share("I built it and we shipped it.") == 0.5
    assert leverage.ownership_share("It is a table.") is None


def test_an_answer_under_eight_seconds_is_not_in_any_baseline(client):
    send(client, "short", 0, CLEAN)
    send(client, "short", 1, CLEAN)
    send(client, "short", 2, "Um, um, um, you know, it is, um, a table, um, of keys.")       # about six seconds
    got = get(client, "short", "coaching")
    assert got["items"] == []
    assert get(client, "short", "card")["answers"]["spoken"] == 2


def test_the_same_item_three_sittings_running_changes_the_framing_and_the_drill(client):
    for i in range(5):
        send(client, "stuck", i, UMMY, session_id=f"s{i}")
    first = get(client, "stuck", "coaching")
    top = first["items"][0]
    assert top["signal"] == "filler_density" and top["plateau"] and first["plateau"]
    assert top["drill_id"] == "hear_yourself" and top["observation"] == leverage.KINDS["filler_density"].other_observation


def test_one_sitting_shows_only_what_that_sitting_shows(client):
    for i in range(3):
        send(client, "sit", i, UMMY, session_id="old")
    send(client, "sit", 3, CLEAN, session_id="new")
    assert get(client, "sit", "coaching?session_id=old")["items"]
    assert get(client, "sit", "coaching?session_id=new")["items"] == []


def test_typical_ranges_are_labelled_before_three_answers_and_the_students_own_after(client):
    send(client, "base", 0, UMMY)
    early = get(client, "base", "profile")["baselines"]
    assert early["fillers_per_100w"]["kind"] == "typical_range" and "not yours yet" in early["fillers_per_100w"]["note"]
    assert "time_to_first_word_ms" not in early                                 # no documented range, none invented
    send(client, "base", 1, UMMY)
    send(client, "base", 2, UMMY)
    assert get(client, "base", "profile")["baselines"]["fillers_per_100w"]["kind"] == "yours"


@pytest.mark.gate
def test_the_cap_holds_with_more_than_three_habits_and_an_unquotable_one_is_dropped():
    from backend_M17_Communication_Coach.profile import AnswerRecord

    record = AnswerRecord("t", CLEAN, True, {}, "M06")
    signals = [leverage.Signal(name, 1.0, 1.0, (record,)) for name in leverage.KINDS]
    got = leverage.items([record], signals, (), lambda d: 1)
    assert len(got) == 3 and [i["rank"] for i in got] == ["primary", "secondary", "secondary"]
    empty = leverage.Signal("rambling", 9.0, 9.0, ())
    got = leverage.items([record], [empty, signals[0]], (), lambda d: 1)
    assert [i["signal"] for i in got] == [signals[0].signal] and got[0]["rank"] == "primary"


# ---- "your English is not the issue" ---------------------------------------------------------------------------------
def _evidence(text, level):
    from ai_core.evidence import sha256_hex
    return {"artifacts": [{"artifact_id": "a", "text": text, "checksum": sha256_hex(text), "intact": True}],
            "dimensions": [{"dimension_key": "correctness", "calibrated_score": level, "spans": []},
                           {"dimension_key": "communication", "calibrated_score": 0, "spans": []}]}


@pytest.mark.parametrize("cid,level,confidence,expected", [
    ("eng-yes", 3, 0.93, True), ("eng-weak", 2, 0.93, False), ("eng-unclear", 3, 0.6, False),
    ("eng-unknown", 3, None, False),
])
def test_english_is_fine_is_said_only_when_content_clarity_and_structure_all_say_so(client, cid, level, confidence, expected):
    for i in range(3):
        send(client, cid, i, NO_RESULT, words=words(NO_RESULT, confidence=confidence),
             m13_evidence=_evidence(NO_RESULT, level))
    got = get(client, cid, "coaching")
    assert got["items"][0]["signal"] == "star_incomplete" and got["english_is_not_the_issue"] is expected


def test_the_marks_are_asked_for_when_the_answer_came_before_them(client):
    """An interview answer reaches M17 before M13 has scored it, and its words carry no confidence: the note was never
    said to anybody. The answer's own figure is read, and M13 is asked at the time the note would be shown."""
    for i in range(3):
        send(client, "eng-late", i, NO_RESULT, asr_confidence=0.93)
    assert get(client, "eng-late", "coaching")["english_is_not_the_issue"] is False      # not scored yet: not said
    upstreams.set_reader(FixtureUpstreams(evidence={f"eng-late-{i}": _evidence(NO_RESULT, 3) for i in range(3)}))
    assert get(client, "eng-late", "coaching")["english_is_not_the_issue"] is True
    upstreams.set_reader(FixtureUpstreams(evidence={f"eng-late-{i}": _evidence(NO_RESULT, 2) for i in range(3)}))
    assert get(client, "eng-late", "coaching")["english_is_not_the_issue"] is False


def test_the_answers_own_confidence_is_enough_for_the_microphone_note(client):
    send(client, "mic2", 0, CLEAN, asr_confidence=0.5)
    send(client, "mic2", 1, CLEAN, asr_confidence=0.95)
    assert "microphone" in timeline(client, "mic2", 0)["mic_note"] and timeline(client, "mic2", 1)["mic_note"] is None


def test_a_bad_microphone_is_called_a_microphone_problem(client):
    send(client, "mic", 0, CLEAN, words=words(CLEAN, confidence=0.5))
    send(client, "mic", 1, CLEAN, words=words(CLEAN, confidence=0.95))
    assert "microphone" in timeline(client, "mic", 0)["mic_note"] and timeline(client, "mic", 1)["mic_note"] is None


# ---- the fluency switch ---------------------------------------------------------------------------------------------
@pytest.mark.gate
def test_the_switch_removes_every_fluency_reference_everywhere_and_explains_nothing(client):
    cid = "quiet"
    busy(client, cid)
    client.post("/v1/coach/prescriptions", headers=secret(), json={"candidate_id": cid, "drill_id": "pause_dont_fill"})
    put(client, cid, filler_coaching_off=True)
    surfaces = [get(client, cid, p) for p in ("profile", "coaching", "card", "drills", "prescriptions", "moments")]
    surfaces.append({k: v for k, v in timeline(client, cid, 4).items() if k != "text"})
    blob = json.dumps(surfaces).lower().replace("filler_coaching_off", "")
    blob = blob.replace(json.dumps(timeline(client, cid, 4)["text"]).lower()[1:-1], "")
    for s in surfaces[:1]:
        blob = blob.replace(json.dumps(s["articulation_signals"]).lower(), "")
        assert s["articulation_signals"].get("ttft_ms_median") is None
    # The student's own quoted words may contain anything; what the coach SAYS may not.
    for quote in (UMMY, NO_RESULT, CLEAN):
        for sentence in re.split(r"(?<=\.)\s+", quote):
            blob = blob.replace(sentence.lower(), "")
    blob = blob.replace(moments.ATTENTION_NOTE.lower(), "")
    for word in FLUENCY_WORDS:
        assert word not in blob, (word, blob[max(0, blob.find(word) - 200):blob.find(word) + 80])
    for measure in ("fillers_per_100w", "pace_wpm", "pauses_over_1500ms"):
        r = client.get(f"/v1/coach/candidates/{cid}/trend", params={"measure": measure}, headers=me(cid))
        assert r.status_code == 404
    for drill in FLUENCY_DRILLS:
        r = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": drill}, headers=me(cid))
        assert r.status_code == 424 and "filler" not in r.text.lower()
    assert get(client, cid, "coaching")["items"]                                    # structure is still coached


@pytest.mark.gate
def test_only_the_student_sees_or_changes_their_switches(client):
    staff = {"X-Role": "placement_officer", "X-Candidate-Id": "staff-2"}
    assert client.get("/v1/coach/candidates/quiet/profile", headers=ADMIN).status_code == 200      # a real admin
    for headers in (staff, ADMIN, me("someone-else"), {}):
        assert client.get("/v1/coach/candidates/quiet/settings", headers=headers).status_code in (401, 403)
        r = client.put("/v1/coach/candidates/quiet/settings", json={"coaching_off": True}, headers=headers)
        assert r.status_code in (401, 403)


def test_opting_out_removes_the_section_and_turning_it_on_brings_it_back(client):
    cid = "optout"
    busy(client, cid)
    put(client, cid, coaching_off=True)
    assert get(client, cid, "coaching")["items"] == [] and get(client, cid, "drills") == []
    assert get(client, cid, "profile")["states"] == [] and get(client, cid, "card")["path"] == []
    t = timeline(client, cid, 4)
    assert t["lanes"] == {} and t["measures"] == {} and t["coaching_off"]
    r = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "answer_first"}, headers=me(cid))
    assert r.status_code == 424
    put(client, cid, coaching_off=False)
    assert get(client, cid, "coaching")["items"]


# ---- disputes and moments -------------------------------------------------------------------------------------------
def test_hear_your_moments_gives_three_captions_with_times_and_no_audio(client):
    for i in range(4):
        send(client, "hear", i, UMMY)
    got = get(client, "hear", "moments")
    assert len(got["moments"]) == 3 and got["audio"]["available"] is False
    for m in got["moments"]:
        a, b = m["span"]
        assert UMMY[a:b] == m["caption"] and m["t_end_ms"] - m["t_start_ms"] == moments.CLIP_MS and m["fillers"] >= 2
    sit = client.post("/v1/coach/sessions", json={"candidate_id": "hear", "drill_id": "hear_yourself"}, headers=me("hear"))
    assert sit.status_code == 201 and "busiest moments" in sit.json()["prompt"]


def test_a_disputed_filler_count_leaves_the_baselines(client):
    cid = "dispute"
    send(client, cid, 0, CLEAN)
    send(client, cid, 1, CLEAN)
    send(client, cid, 2, UMMY)
    assert get(client, cid, "coaching")["items"]
    url = f"/v1/coach/turns/{cid}-2/dispute-fillers"
    assert client.post(url, headers=ADMIN).status_code == 403
    after = client.post(url, headers=me(cid)).json()
    assert after["measures"]["fillers_per_100w"]["value"] is None
    assert not any(m["kind"] == "filler" for m in after["lanes"]["delivery"])
    assert get(client, cid, "coaching")["items"] == []


# ---- STAR rebuild ---------------------------------------------------------------------------------------------------
STORIES = [
    NO_RESULT, NO_RESULT + RESULT, WE,
    "So there was this project we did in 6th sem, it was a group of four, and basically the deadline was very tight, and "
    "I was doing the backend part mostly but I had to help with the frontend, and eventually we finished it.",
    "At my internship the problem was slow search. I was responsible for the index. I built a cache. "
    "That led to pages loading twice as fast.",
]


@pytest.mark.gate
@pytest.mark.parametrize("text", STORIES)
def test_a_rebuild_uses_the_students_own_words_and_never_invents_a_part(text):
    got = star.rebuild(text)
    assert got["story"] and got["verified"] and got["word_overlap_ratio"] >= 0.8
    said = set(re.findall(r"[a-z']+", text.lower()))
    for part, line in got["components"].items():
        if line is None:
            assert part in got["missing"] and got["prompts"][part].endswith("?")
        else:
            assert set(re.findall(r"[a-z']+", line.lower())) <= said


@pytest.mark.gate
def test_a_rewritten_rebuild_fails_the_overlap_check_and_is_not_shown(monkeypatch):
    assert star.word_overlap("I spearheaded a transformative initiative delivering stakeholder value", NO_RESULT) < 0.8
    monkeypatch.setattr(star, "word_overlap", lambda *_: 0.5)
    got = star.rebuild(NO_RESULT)
    assert got["verified"] is False and got["components"] is None and got["segments"]


def test_a_missing_result_is_a_blank_the_student_fills(client):
    send(client, "star", 0, NO_RESULT)
    url = "/v1/coach/turns/star-0/star-rebuild"
    got = client.get(url, headers=me("star")).json()
    assert got["missing"] == ["result"] and got["components"]["result"] is None and got["your_result"] is None
    filled = client.post(url + "/result", json={"text": "We got an A."}, headers=me("star")).json()
    assert filled["your_result"] == "We got an A." and filled["components"]["result"] is None
    assert client.get(url, headers=me("other")).status_code == 403
    sit = client.post("/v1/coach/sessions", json={"candidate_id": "star", "drill_id": "star_rebuild"}, headers=me("star"))
    assert "RESULT: We got an A." in sit.json()["prompt"]
    assert not star.rebuild(CLEAN)["story"]


# ---- the timeline ---------------------------------------------------------------------------------------------------
def test_the_drift_marker_fires_only_when_content_comes_after_it():
    assert moments.markers([], [10_000, 108_000]) == (108_000, 60_000)
    assert moments.markers([], [10_000, 31_000]) == (31_000, None)
    assert moments.markers([(80_000, 100_000)], [10_000]) == (10_000, None)          # rambling at the end
    assert moments.markers([(30_000, 42_000), (43_000, 52_000)], [70_000]) == (70_000, 30_000)
    assert moments.markers([], []) == (None, None)
    assert "not something measured" in moments.ATTENTION_NOTE


def test_circling_is_marked_and_length_alone_is_not():
    circling = ("The cache stores recent search results in memory. "
                "So the cache stores those recent search results in memory, the memory cache.")
    assert [circling[a:b] for a, b in moments.repetition_spans(circling)]
    varied = ("The cache stores recent results in memory. A miss goes to the database. "
              "Eviction removes whichever entry nobody touched lately. Writes invalidate matching keys immediately.")
    assert moments.repetition_spans(varied) == []


def test_new_marks_resolve_and_the_timeline_says_where_things_happened(client):
    send(client, "tl", 0, UMMY)
    got = timeline(client, "tl", 0)
    kinds = {m["kind"] for m in got["lanes"]["delivery"]}
    assert "filler_cluster" in kinds and got["duration_ms"] and got["lead_time_ms"] == 1000
    for lane in got["lanes"].values():
        for m in lane:
            assert got["text"][m["start"]:m["end"]] == m["surface"]
            assert m["t_end_ms"] is None or m["t_ms"] is None or m["t_end_ms"] >= m["t_ms"]


# ---- fairness -------------------------------------------------------------------------------------------------------
INDIAN_ENGLISH = ("Please do the needful. We can prepone the review and I will revert back. My cousin brother passed out "
                  "years back. I have a doubt, so we can discuss about it when he is out of station.")


@pytest.mark.gate
def test_indian_english_is_never_flagged_and_nothing_mentions_accent(client):
    for i in range(3):
        send(client, "ie", i, INDIAN_ENGLISH)
    assert get(client, "ie", "coaching")["items"] == []
    assert not [m for m in timeline(client, "ie", 0)["lanes"]["delivery"] if m["kind"] in ("filler", "hedge", "restart")]
    said = " ".join([" ".join((k.observation, k.other_observation, k.why, k.action)) for k in leverage.KINDS.values()]
                    + [d.instruction + " ".join(d.steps) for d in CATALOGUE] + [a + b for a, b in RECOVERY_PHRASES])
    assert not ACCENT.search(said)


def test_a_mostly_non_english_answer_gets_no_filler_rate(client):
    text = "Um dekho yeh table mein key ko hash karte hain aur bucket milta hai um bas"
    got = send(client, "hindi", 0, text, non_english_spans=[[3, len(text)]])
    assert got["measures"]["fillers_per_100w"]["value"] is None


def test_six_recovery_phrases_are_served(client):
    assert len(client.get("/v1/coach/phrases", headers=me("x")).json()) == 6


def test_a_worse_drill_attempt_is_framed_as_normal(client):
    cid = "normal"
    send(client, cid, 0, CLEAN, question="What is a hash map?")
    sit = client.post("/v1/coach/sessions", json={"candidate_id": cid, "drill_id": "re_answer"}, headers=me(cid)).json()
    r = client.post(f"/v1/coach/sessions/{sit['id']}/attempts", headers=me(cid),
                    json={"text": UMMY, "words": words(UMMY), "question_end_ms": 1000}).json()
    assert "That is normal" in r["what_changed"]
