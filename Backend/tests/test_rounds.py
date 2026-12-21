"""The communication round: five parts in one sitting, each checked in code, counted per student, no round score."""
import json
import re
import urllib.error

import pytest
from fastapi.testclient import TestClient

from backend_M17_Communication_Coach import bank, bank_approved, bank_drafts, partner, round_bank, rounds, upstreams
from backend_M17_Communication_Coach.app import app
from backend_M17_Communication_Coach.round_bank import (
    CONVERSATION_REPLIES,
    GRAMMAR,
    GRAMMAR_PER_ROUND,
    LISTENING,
    READING,
    SPEAKING,
    TOPICS,
)
from backend_M17_Communication_Coach.upstreams import FixtureUpstreams


def student(cid):
    return {"X-Role": "student", "X-Candidate-Id": cid}


def secret():
    from ai_core import service
    return service.headers()


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _quiet(monkeypatch):
    """No model here: the partner asks its set questions, and the round says so."""
    upstreams.set_reader(FixtureUpstreams())
    monkeypatch.setattr(partner, "model_available", lambda _cid: False)
    monkeypatch.setattr(partner, "next_line", lambda history, topic, who, cid, n: (partner.scripted(topic, n), "script"))
    yield
    upstreams.set_reader(None)


def start(client, cid):
    got = client.post("/v1/coach/rounds", json={"candidate_id": cid}, headers=student(cid))
    assert got.status_code == 201, got.text
    return got.json()


def part(view, name):
    return next(p for p in view["parts"] if p["part"] == name)


def picks_of(view):
    from sqlmodel import Session

    from backend_M17_Communication_Coach import db
    with Session(db.engine) as s:
        return rounds.get(s, view["id"]).picks


def key_of(rnd, name):
    """The right answers as positions in the order the round SHOWS them: what a student who knew them would send."""
    picks = picks_of(rnd)
    if name == "grammar":
        selected = [bank.BY_ID[i] for i in picks["grammar"]]
        shown = [it["options"] for it in part(rnd, "grammar")["items"]]
    else:
        selected = list(bank.BY_ID[picks[name]].questions)
        shown = [q["options"] for q in part(rnd, name)["questions"]]
    return [opts.index(b.options[b.answer]) for b, opts in zip(selected, shown, strict=True)]


def wrong_of(rnd, name):
    """A wrong position for every question."""
    return [(k + 1) % len(opts) for k, opts in zip(key_of(rnd, name), shown_options(rnd, name), strict=True)]


def shown_options(rnd, name):
    if name == "grammar":
        return [it["options"] for it in part(rnd, "grammar")["items"]]
    return [q["options"] for q in part(rnd, name)["questions"]]


# ---------------------------------------------------------------- the bank
ALL_READING = (*READING, *bank_drafts.DRAFT_READING)
ALL_GRAMMAR = (*GRAMMAR, *bank_drafts.DRAFT_GRAMMAR)


def test_every_answer_is_in_its_passage_and_has_one_right_option():
    """Live items and drafts alike: a draft that fails here never even reaches review."""
    for p in (*LISTENING, *bank_drafts.DRAFT_LISTENING, *ALL_READING):
        assert len(p.questions) >= 3, p.id
        for q in p.questions:
            assert q.evidence in p.text, (p.id, q.evidence)
            assert 0 <= q.answer < len(q.options) and len(set(q.options)) == len(q.options), (p.id, q.ask)
    for g in ALL_GRAMMAR:
        assert 0 <= g.answer < len(g.options) and g.rule and g.kind in ("error", "correction", "pick", "which"), g.id
        assert len(set(g.options)) == len(g.options), g.id
        assert g.kind != "pick" or "___" in g.text, g.id
        if g.kind == "error":                       # the options are the sentence's own parts, then "No error"
            assert " ".join(g.options[:-1]) == g.text and g.options[-1] == round_bank.NO_ERROR, g.id
        if g.kind == "correction":                  # the first option keeps the bracketed part as written
            assert g.text[g.text.index("[") + 1:g.text.index("]")] == g.options[0], g.id


def test_reading_is_at_placement_level():
    from backend_M17_Communication_Coach import speech_shim as sp
    for p in ALL_READING:
        assert 450 <= len(sp.words(p.text)) <= 650, (p.id, len(sp.words(p.text)))
        assert len(p.questions) == 5 and all(len(q.options) == 4 for q in p.questions), p.id
        kinds = {q.kind for q in p.questions}
        assert "main_idea" in kinds and "inference" in kinds and kinds <= set(round_bank_kinds()), (p.id, kinds)
        assert all(q.why for q in p.questions if q.kind != "detail"), p.id
    assert {g.kind for g in GRAMMAR} == {"error", "correction", "pick", "which"}


def round_bank_kinds():
    from backend_M17_Communication_Coach.walkthrough import KIND_TIP
    return KIND_TIP


def test_a_round_mixes_the_kinds_of_grammar_question(client):
    v = start_direct("round-mix")
    kinds = [bank.BY_ID[i].kind for i in v.picks["grammar"]]
    assert len(kinds) == GRAMMAR_PER_ROUND and set(kinds) == {"error", "correction", "pick", "which"}


def test_retired_items_still_show_an_old_round():
    for old in (*round_bank.RETIRED_READING, *round_bank.RETIRED_GRAMMAR):
        assert round_bank.BY_ID[old.id] is old
        assert old not in READING and old not in GRAMMAR


def start_direct(cid):
    from sqlmodel import Session

    from backend_M17_Communication_Coach import db
    with Session(db.engine) as s:
        r = rounds.start(s, cid)
        s.expunge(r)
        return r


def test_ids_are_unique_and_a_round_never_runs_short():
    ids = [x.id for x in (*LISTENING, *READING, *GRAMMAR, *SPEAKING, *TOPICS, *bank.DRAFTS,
                          *round_bank.RETIRED_READING, *round_bank.RETIRED_GRAMMAR)]
    assert len(ids) == len(set(ids))
    assert len(GRAMMAR) >= GRAMMAR_PER_ROUND * 3            # three rounds before a grammar item comes back
    assert all(len(t.follow_ups) + len(round_bank.GENERIC_FOLLOW_UPS) >= CONVERSATION_REPLIES for t in TOPICS)


def test_nothing_in_the_bank_judges_how_someone_speaks():
    text = json.dumps([repr(x) for x in (*LISTENING, *READING, *GRAMMAR, *SPEAKING, *TOPICS, *bank.DRAFTS)]).lower()
    assert not re.search(r"\baccent|pronunciation|native speaker", text)


def test_every_speaking_prompt_asks_more_than_one_thing():
    from backend_M17_Communication_Coach import parts
    assert all(len(parts.split(p.text)) >= 2 for p in SPEAKING)


# ---------------------------------------------------------------- a round, part by part
def test_a_round_has_five_parts_in_order_and_no_score(client):
    v = start(client, "round-a")
    assert [p["part"] for p in v["parts"]] == list(rounds.PARTS)
    assert v["next"] == "speaking" and v["number"] == 1 and v["status"] == "open"
    assert "score" not in json.dumps(v).lower().replace("no round score", "")
    assert v["partner_note"] == partner.NO_MODEL
    listen = part(v, "listening")
    assert "text" not in listen and listen["say"]          # heard first; the passage is shown with the answers
    assert all("answer" not in q for q in listen["questions"])
    assert part(v, "conversation")["lines"][0]["speaker"] == "partner"
    assert start(client, "round-a")["id"] == v["id"]        # one open round at a time


def test_listening_counts_what_the_passage_said_and_shows_where(client):
    v = start(client, "round-listen")
    right = key_of(v, "listening")
    wrong_first = [wrong_of(v, "listening")[0], *right[1:]]
    got = client.post(f"/v1/coach/rounds/{v['id']}/listening", json={"answers": wrong_first, "replays": 1},
                      headers=student("round-listen")).json()
    r = part(got, "listening")["result"]
    assert (r["right"], r["of"], r["replays"]) == (len(right) - 1, len(right), 1)
    assert r["items"][0]["right"] is False and r["items"][0]["evidence"] in r["passage"]
    assert part(got, "listening")["text"]                   # now the passage can be read
    again = client.post(f"/v1/coach/rounds/{v['id']}/listening", json={"answers": right},
                        headers=student("round-listen"))
    assert again.status_code == 409


def test_an_unanswered_question_is_not_answered_not_wrong(client):
    v = start(client, "round-blank")
    n = len(part(v, "reading")["questions"])
    got = client.post(f"/v1/coach/rounds/{v['id']}/reading", json={"answers": [None] * n, "reading_ms": 1200},
                      headers=student("round-blank")).json()
    r = part(got, "reading")["result"]
    assert (r["right"], r["answered"], r["of"]) == (0, 0, n)
    assert r["reading_wpm"] is None and r["note"] == "Reading time not measured."     # a 1.2 s "read" is a click


def test_answers_must_fit_the_questions(client):
    v = start(client, "round-fit")
    bad = client.post(f"/v1/coach/rounds/{v['id']}/grammar", json={"answers": [0]}, headers=student("round-fit"))
    assert bad.status_code == 422
    n = len(part(v, "grammar")["items"])
    worse = client.post(f"/v1/coach/rounds/{v['id']}/grammar", json={"answers": [9] * n}, headers=student("round-fit"))
    assert worse.status_code == 422


def test_reading_time_and_grammar_rules(client):
    v = start(client, "round-read")
    got = client.post(f"/v1/coach/rounds/{v['id']}/reading",
                      json={"answers": key_of(v, "reading"), "reading_ms": 60_000}, headers=student("round-read")).json()
    r = part(got, "reading")["result"]
    assert r["right"] == r["of"] and r["reading_wpm"] == r["words"]
    got = client.post(f"/v1/coach/rounds/{v['id']}/grammar", json={"answers": key_of(v, "grammar")},
                      headers=student("round-read")).json()
    g = part(got, "grammar")["result"]
    assert g["right"] == g["of"] == GRAMMAR_PER_ROUND and all(i["rule"] for i in g["items"])


def test_speaking_is_an_ordinary_answer_with_its_parts_checked(client):
    v = start(client, "round-speak")
    body = {"text": "I learned guitar from videos. I would start with a teacher next time because I picked up bad "
                    "habits early on.", "modality": "typed"}
    got = client.post(f"/v1/coach/rounds/{v['id']}/speaking", json=body, headers=student("round-speak")).json()
    m = part(got, "speaking")["result"]["measures"]
    assert m["pace_wpm"]["value"] is None and m["fillers_per_100w"]["value"] is None    # typed: not measured
    assert m["question_parts"]["value"] >= 2 and m["parts_missed"]["value"] is not None
    tid = part(got, "speaking")["result"]["turn_id"]
    assert client.get(f"/v1/coach/turns/{tid}/timeline", headers=student("round-speak")).status_code == 200
    profile = client.get("/v1/coach/candidates/round-speak/profile", headers=student("round-speak")).json()
    assert profile["spoken_answers"] == 0                     # practice never feeds the profile


def test_the_conversation_is_counted_from_the_students_own_lines(client):
    cid = "round-talk"
    v = start(client, cid)
    replies = [
        {"text": "Mostly dal chawal, my mother makes the best one.", "modality": "spoken", "duration_ms": 3000,
         "wait_ms": 800},
        {"text": "Sorry, can you repeat that?", "modality": "spoken", "duration_ms": 1200, "wait_ms": 400},
        {"text": "Yes, I tried once in the hostel. It was a disaster, honestly. What about you, do you cook?",
         "modality": "spoken", "duration_ms": 5000, "wait_ms": 1200, "asked_again": 1},
        {"text": "Okay.", "modality": "typed"},
        {"text": "I think home food just tastes better because you know who made it.", "modality": "typed"},
    ]
    for body in replies:
        got = client.post(f"/v1/coach/rounds/{v['id']}/talk", json=body, headers=student(cid)).json()
        assert got["done"] is False and got["by"] == "script" and got["line"]
    last = client.post(f"/v1/coach/rounds/{v['id']}/talk", json={"text": "Thanks, this was fun.", "modality": "typed"},
                       headers=student(cid)).json()
    assert last["done"] is True and last["line"].startswith("I've really enjoyed this")
    r = last["result"]
    assert r["replies"] == CONVERSATION_REPLIES == 6
    assert r["questions_back"] == 2 and r["asked_again"] == 2 and r["short_replies"] == 2
    assert r["mean_wait_ms"] == 800 and 0 < r["talk_share"] < 1 and r["partner_by"] == ["script"]
    view = client.get(f"/v1/coach/rounds/{v['id']}", headers=student(cid)).json()
    lines = part(view, "conversation")["lines"]
    assert [ln["speaker"] for ln in lines[:3]] == ["partner", "student", "partner"]
    assert len({ln["text"] for ln in lines if ln["speaker"] == "partner"}) == len(
        [ln for ln in lines if ln["speaker"] == "partner"])  # never the same line twice


def test_ending_a_conversation_with_nothing_said_skips_it(client):
    v = start(client, "round-quiet")
    got = client.post(f"/v1/coach/rounds/{v['id']}/talk/end", headers=student("round-quiet")).json()
    assert got["done"] is True and got["result"] is None
    view = client.get(f"/v1/coach/rounds/{v['id']}", headers=student("round-quiet")).json()
    assert part(view, "conversation")["status"] == "skipped"


def test_the_fluency_switch_hides_waits_and_fillers_in_the_conversation(client):
    cid = "round-fluency"
    client.put(f"/v1/coach/candidates/{cid}/settings", json={"filler_coaching_off": True}, headers=student(cid))
    v = start(client, cid)
    client.post(f"/v1/coach/rounds/{v['id']}/talk", json={"text": "Um, I like biryani a lot, um, really.",
                                                         "modality": "spoken", "duration_ms": 3000, "wait_ms": 900},
                headers=student(cid))
    got = client.post(f"/v1/coach/rounds/{v['id']}/talk/end", headers=student(cid)).json()
    assert got["done"] is True
    r = part(client.get(f"/v1/coach/rounds/{v['id']}", headers=student(cid)).json(), "conversation")["result"]
    assert "mean_wait_ms" not in r and "fillers_per_100w" not in r


def test_rounds_are_counted_and_each_part_kept_over_time(client):
    cid = "round-history"
    first = start(client, cid)
    client.post(f"/v1/coach/rounds/{first['id']}/grammar", json={"answers": key_of(first, "grammar")},
                headers=student(cid))
    client.post(f"/v1/coach/rounds/{first['id']}/parts/listening/skip", headers=student(cid))
    done = client.post(f"/v1/coach/rounds/{first['id']}/finish", headers=student(cid)).json()
    assert done["status"] == "finished" and done["finished_at"]
    second = start(client, cid)
    assert second["id"] != first["id"] and second["number"] == 2
    # what was seen least comes first: no grammar item from round one comes back in round two
    assert not set(picks_of(first)["grammar"]) & set(picks_of(second)["grammar"])
    h = client.get(f"/v1/coach/candidates/{cid}/rounds", headers=student(cid)).json()
    assert (h["started"], h["finished"]) == (2, 1)
    old = next(r for r in h["rounds"] if r["number"] == 1)
    assert old["parts"]["grammar"] == {"status": "done", "right": GRAMMAR_PER_ROUND, "of": GRAMMAR_PER_ROUND}
    assert old["parts"]["listening"] == {"status": "skipped"} and old["parts"]["speaking"] is None
    assert "total" not in json.dumps(h) and "score" not in json.dumps(h).replace("no round score", "")
    late = client.post(f"/v1/coach/rounds/{first['id']}/reading", json={"answers": [0, 0, 0]}, headers=student(cid))
    assert late.status_code == 409


def test_another_student_cannot_see_or_answer_a_round(client):
    v = start(client, "round-owner")
    assert client.get(f"/v1/coach/rounds/{v['id']}", headers=student("someone-else")).status_code == 403
    took = client.post(f"/v1/coach/rounds/{v['id']}/grammar", json={"answers": [0] * GRAMMAR_PER_ROUND},
                       headers=student("someone-else"))
    assert took.status_code == 403
    assert client.post("/v1/coach/rounds", json={"candidate_id": "round-owner"},
                       headers=student("someone-else")).status_code == 403
    assert client.get("/v1/coach/rounds/not-a-round", headers=student("round-owner")).status_code == 404


# ---------------------------------------------------------------- the partner
def test_a_partner_line_that_judges_is_never_said():
    assert partner.clean("Your accent is lovely! Tell me more.") is None
    assert partner.clean("Good grammar there. What else?") is None
    assert partner.clean("That sounds like a tough interview.") is None
    assert partner.clean('Meera: "Oh nice! I love that place."') == "Oh nice! I love that place."
    long = " ".join(["This is a sentence with seven words."] * 12)
    assert len(partner.clean(long).split()) <= partner.MAX_WORDS


class _Route:
    model = "test-model"
    keys = ("k-1",)

    class provider:  # noqa: N801 - the shape ai_core.models.Route has
        base_url = "https://example.invalid/v1"

    def __bool__(self):
        return True


def test_the_partner_talks_through_a_model_and_falls_back_when_it_fails(monkeypatch):
    monkeypatch.undo()                                       # the real next_line, with a fake model behind it
    monkeypatch.setattr(partner, "resolve", lambda *a, **k: _Route())
    sent = {}

    def post(url, key, body, timeout):
        sent.update(body)
        return {"choices": [{"message": {"content": "Ha, same here! Which dish do you make best?"}}]}

    topic, who = TOPICS[0], round_bank.PARTNERS[0]
    line, by = partner.next_line([("partner", topic.opener), ("student", "Dal.")], topic, who, "c1", 1, post=post)
    assert (line, by) == ("Ha, same here! Which dish do you make best?", "model")
    assert sent["messages"][0]["role"] == "system" and who.name in sent["messages"][0]["content"]
    assert [m["role"] for m in sent["messages"][1:]] == ["assistant", "user"]

    def judging(url, key, body, timeout):
        return {"choices": [{"message": {"content": "Your English is very fluent!"}}]}

    assert partner.next_line([], topic, who, "c1", 1, post=judging) == (partner.scripted(topic, 1), "script")

    def refused(url, key, body, timeout):
        raise urllib.error.HTTPError(url, 429, "rate limit", {}, None)

    monkeypatch.setattr(partner.student_keys, "note_refusal", lambda *a: None)
    assert partner.next_line([], topic, who, "c1", 2, post=refused) == (partner.scripted(topic, 2), "script")


# ---------------------------------------------------------------- erasing a student
def test_delete_everything_takes_every_m17_row_about_one_student_and_nothing_else(client):
    from sqlmodel import Session, select

    from backend_M17_Communication_Coach import db, rights

    for cid in ("erase-me", "keep-me"):
        v = start(client, cid)
        client.post(f"/v1/coach/rounds/{v['id']}/speaking", json={"text": "I would pick Pune because it is calm.",
                                                                 "modality": "typed"}, headers=student(cid))
        client.post(f"/v1/coach/rounds/{v['id']}/talk", json={"text": "Biryani, always."}, headers=student(cid))
        client.post("/v1/coach/turns", json={"source_module": "M06", "turn_id": f"t-{cid}", "candidate_id": cid,
                                             "text": "A queue is first in, first out.", "modality": "typed"},
                    headers=secret())
        client.put(f"/v1/coach/candidates/{cid}/settings", json={"grammar_check_on": True}, headers=student(cid))
    assert client.delete("/v1/coach/candidate/erase-me", headers=student("keep-me")).status_code == 403
    got = client.delete("/v1/coach/candidate/erase-me", headers=student("erase-me")).json()
    assert got["module"] == "M17" and {"m17_turn", "m17_round", "m17_round_line", "m17_measure",
                                       "m17_grammar_on"} <= set(got["deleted"])
    with Session(db.engine) as s:
        for table in rights._ours():
            if "candidate_id" in table.c:
                assert not s.exec(select(table).where(table.c.candidate_id == "erase-me")).all(), table.name
    kept = client.get("/v1/coach/candidates/keep-me/rounds", headers=student("keep-me")).json()
    assert kept["started"] == 1
    assert client.get("/v1/coach/candidates/erase-me/rounds", headers=student("erase-me")).json()["started"] == 0


# ---------------------------------------------------------------- the walkthrough
def walk(client, cid, v):
    got = client.get(f"/v1/coach/rounds/{v['id']}/walkthrough", headers=student(cid))
    assert got.status_code == 200, got.text
    return {s["part"]: s for s in got.json()["steps"]}, got.json()


def test_the_walkthrough_leads_with_what_did_not_land_and_shows_where_it_came_from(client):
    cid = "walk-kid"
    v = start(client, cid)
    picks = picks_of(v)
    rc = bank.BY_ID[picks["reading"]]
    wrong = wrong_of(v, "reading")[:2] + key_of(v, "reading")[2:]
    client.post(f"/v1/coach/rounds/{v['id']}/reading", json={"answers": wrong, "reading_ms": 240_000},
                headers=student(cid))
    g_ids = picks["grammar"]
    g_answers = [None, *key_of(v, "grammar")[1:]]
    client.post(f"/v1/coach/rounds/{v['id']}/grammar", json={"answers": g_answers}, headers=student(cid))
    prompt = round_bank.BY_ID[picks["speaking"]].text
    client.post(f"/v1/coach/rounds/{v['id']}/speaking", json={"text": "It is my terrace at night. It is quiet and "
                                                                     "cool up there and the city lights are far away.",
                                                             "modality": "typed"}, headers=student(cid))
    for text in ("Yes.", "Mostly rice.", "Not really, no.", "I guess so."):
        client.post(f"/v1/coach/rounds/{v['id']}/talk", json={"text": text}, headers=student(cid))
    client.post(f"/v1/coach/rounds/{v['id']}/talk/end", headers=student(cid))
    client.post(f"/v1/coach/rounds/{v['id']}/parts/listening/skip", headers=student(cid))
    client.post(f"/v1/coach/rounds/{v['id']}/finish", headers=student(cid))
    steps, whole = walk(client, cid, v)

    assert list(steps) == [*rounds.PARTS, "next"]
    reading = steps["reading"]
    assert reading["headline"] == "3 of 5 right" and len(reading["missed"]) == 2 and len(reading["landed"]) == 3
    for m, q in zip(reading["missed"], rc.questions[:2], strict=True):
        assert m["title"] == q.ask and m["quote"] == q.evidence and m["quote"] in rc.text
        assert m["lines"][0].startswith("You chose:") and m["tip"] and (m["why"] or q.kind == "detail")
    assert "words a minute" in reading["facts"][0]

    grammar = steps["grammar"]
    assert grammar["headline"] == f"{GRAMMAR_PER_ROUND - 1} of {GRAMMAR_PER_ROUND} right"
    (miss,) = grammar["missed"]
    first = bank.BY_ID[g_ids[0]]
    assert miss["lines"][0] == "Not answered." and miss["tip"] == first.rule
    assert "[" not in miss["title"] and "___" not in miss["title"]

    assert steps["listening"]["status"] == "skipped" and steps["listening"]["missed"] == []
    assert "counts against nothing" in steps["listening"]["say"]

    talk = steps["conversation"]
    titles = [m["title"] for m in talk["missed"]]
    assert any("under 5 words" in t for t in titles) and any("anything back" in t for t in titles)
    assert "Yes." in next(m["quote"] for m in talk["missed"] if "under 5 words" in m["title"])

    speaking = steps["speaking"]
    assert speaking["question"] == prompt and speaking["answer"].startswith("It is my terrace")
    assert any(m["title"].startswith("You didn't take up") for m in speaking["missed"]) or speaking["landed"]

    nxt = steps["next"]
    assert nxt["first"]["part"] == "conversation"           # the part with the most that did not land
    assert len({d["id"] for d in nxt["drills"]}) == len(nxt["drills"]) <= 3
    text = json.dumps(whole).lower()
    assert "score" not in text.replace("no round score", "") and "level" not in text and "rank" not in text


def test_speaking_is_set_against_the_students_own_previous_round(client):
    cid = "walk-again"
    first = start(client, cid)
    um = {"text": "So my favourite place is the library because it is quiet and I can focus on reading there for hours.",
          "duration_ms": 9000, "silence_ms": 900}
    client.post(f"/v1/coach/rounds/{first['id']}/speaking", json=um, headers=student(cid))
    client.post(f"/v1/coach/rounds/{first['id']}/finish", headers=student(cid))
    second = start(client, cid)
    worse = {"text": "Um so my place is, um, the terrace because, uh, it is quiet and, um, I can think there, um, "
                     "for a long time.", "duration_ms": 9000, "silence_ms": 900}
    client.post(f"/v1/coach/rounds/{second['id']}/speaking", json=worse, headers=student(cid))
    steps, _ = walk(client, cid, second)
    fill = next(m for m in steps["speaking"]["missed"] if m["title"].startswith("Fillers per 100 words"))
    assert "in round 1" in fill["title"] and fill["drill"]["id"] == "pause_dont_fill"


def test_a_stranger_cannot_read_a_walkthrough(client):
    v = start(client, "walk-owner")
    assert client.get(f"/v1/coach/rounds/{v['id']}/walkthrough", headers=student("walk-stranger")).status_code == 403


def test_the_right_answer_is_not_always_in_the_same_place(client):
    """Written by hand, most answers sat second: a student would learn to pick (b). Each round shuffles them."""
    import uuid
    from collections import Counter
    from types import SimpleNamespace
    fixed = SimpleNamespace(id=uuid.UUID(int=17))                  # a fixed round, so the check is not luck
    places = Counter()
    for p in (*ALL_READING, *LISTENING):
        for i, q in enumerate(p.questions):
            places[rounds._order(fixed, f"{p.id}:{i}", len(q.options)).index(q.answer)] += 1
    for g in ALL_GRAMMAR:
        if g.kind in ("pick", "which"):                           # the kinds shuffled in full
            places[rounds._order(fixed, g.id, len(g.options), g.kind).index(g.answer)] += 1
    total = sum(places.values())
    assert len(places) == 4 and max(places.values()) < total * 0.4, places
    v = start(client, "shuffle-kid")
    for it in part(v, "grammar")["items"]:
        g = bank.BY_ID[it["id"]]
        if g.kind == "error":
            assert it["options"] == list(g.options)              # parts stay in sentence order, "No error" last
        if g.kind == "correction":
            assert it["options"][0] == g.options[0]              # "as written" stays first
        assert sorted(it["options"]) == sorted(g.options)


def test_an_impossible_reading_speed_is_not_shown(client):
    v = start(client, "speed-kid")
    got = client.post(f"/v1/coach/rounds/{v['id']}/reading", json={"answers": key_of(v, "reading"), "reading_ms": 6_000},
                      headers=student("speed-kid")).json()
    r = part(got, "reading")["result"]
    assert r["reading_wpm"] is None and "faster than the passage can be read" in r["note"]


def test_a_draft_reaches_a_round_only_once_it_is_approved():
    approved = bank_approved.APPROVED
    assert approved <= {d.id for d in bank.DRAFTS}, "an approved id that is not a draft"
    live = {x.id for x in (*bank.READING, *bank.LISTENING, *bank.GRAMMAR)}
    for d in bank.DRAFTS:
        assert (d.id in live) == (d.id in approved), d.id
        assert bank.BY_ID[d.id] is d                      # still shown, if a round ever had it


def test_a_repeat_is_recorded_with_the_round_it_first_came_in(client):
    from sqlmodel import Session

    from backend_M17_Communication_Coach import db
    cid = "repeat-kid"
    with Session(db.engine) as s:
        for _ in range(len(bank.READING)):
            rounds.finish(s, rounds.start(s, cid))
        last = rounds.start(s, cid)
        before = last.picks["seen_before"]
        first = {r.picks["reading"]: r.number for r in s.exec(
            rounds.select(rounds.M17Round).where(rounds.M17Round.candidate_id == cid)).all() if r.id != last.id}
        assert before["reading"] == first[last.picks["reading"]]
        assert before["grammar"] and all(n < last.number for n in before["grammar"].values())
        view = rounds.view(s, last)
        assert part(view, "reading")["seen_in_round"] == before["reading"] and part(view, "grammar")["repeats"] > 0
        h = rounds.history(s, cid)
        newest = h["rounds"][0]
        assert newest["number"] == last.number


def test_no_option_points_at_another_option():
    """Options are shuffled per round, so 'all of the above' or 'both (a) and (b)' would point at the wrong ones."""
    import re as _re
    cross = _re.compile(r"\b(?:all|none|both|neither) of the (?:above|below|options)\b|\boption [a-d]\b|\([a-d]\)\s+and\s+\(",
                        _re.IGNORECASE)
    for p in (*LISTENING, *ALL_READING):
        for q in p.questions:
            assert not any(cross.search(o) for o in q.options), (p.id, q.ask)
    for g in ALL_GRAMMAR:
        assert not any(cross.search(o) for o in g.options), g.id


def test_no_item_uses_the_words_m17_never_shows():
    """M17 shows no score, level or rank (rule 5), and its tests look for those words in what a student sees."""
    import re as _re
    banned = _re.compile(r"\b(?:score[sd]?|level[s]?|rank(?:s|ed|ing)?)\b", _re.IGNORECASE)
    for p in (*LISTENING, *ALL_READING):
        texts = [p.title, p.text, *(t for q in p.questions for t in (q.ask, *q.options, q.why))]
        assert not any(banned.search(t) for t in texts), p.id
    for g in ALL_GRAMMAR:
        assert not any(banned.search(t) for t in (g.text, *g.options, g.rule)), g.id


def test_saved_grammar_keeps_original_sentence_and_rule_after_bank_edit():
    from types import SimpleNamespace

    from backend_M17_Communication_Coach import walkthrough

    original = round_bank.GrammarItem("gc_wordy", "correction", "We [was] ready.",
                                      ("was", "were", "is", "be"), 1, "Use 'were' with 'we'.")
    items, right, answered = rounds._choices([original], [1], [[0, 2, 3, 1]])
    row = SimpleNamespace(result={"items": items, "right": right, "answered": answered, "of": 1})
    rnd = SimpleNamespace(picks={"grammar": [original.id]})
    miss, = walkthrough._grammar(rnd, row)["missed"]
    assert miss["title"] == "We were ready."
    assert miss["tip"] == original.rule and "“is”" in miss["lines"][0]


def test_saved_reading_keeps_original_explanation_after_bank_edit():
    from types import SimpleNamespace

    from backend_M17_Communication_Coach import walkthrough

    old = round_bank.Question("What does the bell suggest?", ("A break", "A fire", "A test", "A visit"),
                              0, "They put their books away.", "inference", "They stopped working.")
    items, right, answered = rounds._choices([old], [0], [[2, 0, 3, 1]])
    row = SimpleNamespace(result={"items": items, "right": right, "answered": answered, "of": 1})
    rnd = SimpleNamespace(picks={"reading": READING[0].id})
    miss, = walkthrough._choices(rnd, "reading", row)["missed"]
    assert (miss["kind"], miss["why"], miss["quote"]) == (old.kind, old.why, old.evidence)
    assert "A break" in miss["lines"][1]
    # Earlier rounds stored the prompt and options but no explanation. Do not attach an unrelated one.
    items[0].pop("why", None)
    items[0].pop("kind", None)
    legacy, = walkthrough._choices(rnd, "reading", row)["missed"]
    assert legacy["why"] is None


def test_walkthrough_identifies_the_error_instead_of_presenting_it_as_correct():
    from types import SimpleNamespace

    from backend_M17_Communication_Coach import walkthrough

    questions = [bank.BY_ID["ge_neither_nor"], bank.BY_ID["ge_strict_ok"]]
    items, right, answered = rounds._choices(questions, [q.answer for q in questions],
                                             [list(range(len(q.options))) for q in questions])
    row = SimpleNamespace(result={"items": items, "right": right, "answered": answered, "of": 2})
    rnd = SimpleNamespace(picks={"grammar": [q.id for q in questions]})
    error, correct = walkthrough._grammar(rnd, row)["landed"]
    assert "You spotted" in error and questions[0].options[questions[0].answer] in error
    assert questions[0].rule in error
    assert correct == questions[1].text


def test_a_chat_stopped_after_one_reply_is_not_all_landed(client):
    """21 Dec live run, #85: one reply of six, and the walkthrough said the conversation "all landed"."""
    cid = "walk-short-chat"
    v = start(client, cid)
    client.post(f"/v1/coach/rounds/{v['id']}/talk", json={"text": "I like cricket and reading thrillers on "
                                                                  "weekends, mostly at home with my family."},
                headers=student(cid))
    client.post(f"/v1/coach/rounds/{v['id']}/talk/end", headers=student(cid))
    for skipped in ("speaking", "listening", "reading", "grammar"):
        client.post(f"/v1/coach/rounds/{v['id']}/parts/{skipped}/skip", headers=student(cid))
    client.post(f"/v1/coach/rounds/{v['id']}/finish", headers=student(cid))
    steps, _ = walk(client, cid, v)
    talk = steps["conversation"]
    assert talk["missed"], "one reply of six is not a chat that all landed"
    assert talk["missed"][0]["title"].startswith(f"The chat stopped after 1 of {CONVERSATION_REPLIES}")
    assert "back and forth" not in talk["say"]


def test_an_answer_set_into_its_sentence_has_one_stop():
    """21 Dec live run, #86: "…that feeling.." and "…last semester,."."""
    from backend_M17_Communication_Coach.walkthrough import _tidy

    assert _tidy("I love that feeling..") == "I love that feeling."
    assert _tidy("If he had studied harder last semester,.") == "If he had studied harder last semester."
    assert _tidy("Wait...") == "Wait..."
    assert _tidy("Really?.") == "Really?"
