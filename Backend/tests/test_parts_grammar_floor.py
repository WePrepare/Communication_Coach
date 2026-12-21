"""Three additions to every answer: each part of the question checked, a grammar check the student switches on for
typed answers, and a group discussion's floor share and missed entries from M14."""
import pytest
from conftest import make_turn, typed_turn
from fastapi.testclient import TestClient

from backend_M17_Communication_Coach import grammar, parts, upstreams
from backend_M17_Communication_Coach.app import app
from backend_M17_Communication_Coach.measures import compute_measures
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
def _fixture_upstreams():
    upstreams.set_reader(FixtureUpstreams())
    yield
    upstreams.set_reader(None)


def states(question, answer):
    return [(p.text, p.state) for p in parts.check(question, answer)]


# ---------------------------------------------------------------- parts of a question
def test_a_two_part_question_is_checked_part_by_part():
    q = "What is a deadlock, and why does it happen?"
    assert states(q, "A deadlock is when two threads wait on each other forever.") == [
        ("What is a deadlock", "covered"), ("why does it happen", "missed")]
    assert states(q, "A deadlock is two threads waiting, because each holds the lock the other needs.") == [
        ("What is a deadlock", "covered"), ("why does it happen", "covered")]


def test_a_task_joined_with_and_is_its_own_part():
    assert states("Explain hashing and give an example.", "Hashing maps a key to a bucket.") == [
        ("Explain hashing", "covered"), ("give an example", "missed")]
    assert states("Explain hashing and give an example.", "Hashing maps keys. For example, a phone book.")[1][1] == \
        "covered"


def test_a_task_sentence_beside_a_question_counts_and_a_setup_sentence_does_not():
    got = states("Compare TCP and UDP. Which would you use for video calls?", "TCP is reliable, UDP is quick.")
    assert got == [("Compare TCP and UDP", "covered"), ("Which would you use for video calls", "missed")]
    got = states("Talk about a skill you taught yourself. How did you learn it, and what would you do differently?",
                 "I learnt chess from videos. Next time I would find a coach.")
    assert [s for _, s in got] == ["covered", "covered"]


def test_a_part_with_nothing_of_its_own_is_never_counted_against_anyone():
    got = states("What were they, and why did you pick one?", "I picked the second option.")
    assert got[0] == ("What were they", "unclear")


def test_a_clause_after_a_comma_is_not_a_new_question():
    assert len(parts.split("Describe a teacher, who changed how you study.")) == 1
    assert len(parts.split("What is a stack?")) == 1


def test_the_answer_measures_say_how_many_parts_and_which_were_missed():
    m = compute_measures(typed_turn("A deadlock is when two threads wait forever.",
                                    question="What is a deadlock, and why does it happen?"))
    assert m["question_parts"].value == 2 and m["parts_missed"].value == 1
    assert '"why does it happen"' in m["parts_missed"].note and "not meaning" in m["parts_missed"].note
    one = compute_measures(typed_turn("A stack is last in, first out.", question="What is a stack?"))
    assert one["question_parts"].value == 1 and one["parts_missed"].value is None
    none = compute_measures(typed_turn("A stack is last in, first out."))
    assert none["question_parts"].value is None and none["parts_missed"].note       # missing is null, never 0


# ---------------------------------------------------------------- grammar (typed, switched on)
SLIPS = {
    "He don't know.": "agreement", "They was late.": "agreement", "I could of done it.": "of_for_have",
    "Its a good plan.": "its_its", "Your welcome.": "your_youre", "Their is a bug.": "their_there",
    "It is more better.": "double_comparison", "I didn't went.": "base_after_did", "i think so": "capital_i",
    "We waited a hour.": "a_an", "She joined an university.": "a_an", "the the end": "repeated_word",
    "I learned alot.": "two_words", "It runs faster then the old one.": "then_than", "I has a laptop.": "agreement",
}
#: Indian English, and plain correct English that a careless rule would flag. None of these is a slip.
NOT_SLIPS = (
    "I am having two brothers.", "I am working here since 2022.", "Finish it today itself.",
    "Please do the needful.", "Can we prepone the meeting?", "Let us discuss about it.", "Buy small small things.",
    "It was very very good.", "She studies at a university.", "Wait an hour.", "He has an MBA.", "Send a PDF.",
    "Compare options a and b.", "for i in range(n)", "Each part has its own test.", "You have your right to ask.",
    "It got better then.", "A European trip.", "A one-off.", "I know that that is fine.", "It had had an effect.",
    "A user logs in.", "An honest answer.", "Thank you, that is welcome news.", "Mera naam Ravi hai.",
)


@pytest.mark.parametrize(("text", "rule"), SLIPS.items())
def test_each_rule_finds_its_slip_where_it_is(text, rule):
    found = grammar.check(text)
    assert [s.rule for s in found] == [rule], text
    assert text[found[0].start:found[0].end].strip()


@pytest.mark.parametrize("text", NOT_SLIPS)
def test_indian_english_and_correct_english_are_never_flagged(text):
    assert grammar.check(text) == [], [(s.rule, text[s.start:s.end]) for s in grammar.check(text)]


def test_code_switched_stretches_are_not_read():
    text = "Main bola its a plan, and its a good plan."
    assert len(grammar.check(text)) == 2
    assert len(grammar.check(text, [(0, 20)])) == 1


def test_grammar_is_measured_only_for_a_typed_answer_with_the_switch_on():
    text = "Its a queue, they was right."
    assert "grammar_slips" not in compute_measures(typed_turn(text))                          # off: not there at all
    on = compute_measures(typed_turn(text, grammar_check_on=True))["grammar_slips"]
    assert on.value == 2 and [text[a:b] for a, b in on.spans] == ["Its a", "they was"]
    assert "grammar_slips" not in compute_measures(make_turn(text, grammar_check_on=True))   # speech: never


def test_the_switch_is_the_students_and_the_timeline_lists_the_slips(client):
    cid = "grammar-kid"
    client.post("/v1/coach/turns", json={"source_module": "M06", "turn_id": "t-gram", "candidate_id": cid,
                                         "text": "Its a queue, they was right.", "modality": "typed"},
                headers=secret())
    before = client.get("/v1/coach/turns/t-gram/timeline", headers=student(cid)).json()
    assert before["grammar"] == [] and "grammar_slips" not in before["measures"]
    assert client.put(f"/v1/coach/candidates/{cid}/settings", json={"grammar_check_on": True},
                      headers=student("someone-else")).status_code == 403
    got = client.put(f"/v1/coach/candidates/{cid}/settings", json={"grammar_check_on": True}, headers=student(cid))
    assert got.json()["grammar_check_on"] is True
    after = client.get("/v1/coach/turns/t-gram/timeline", headers=student(cid)).json()
    assert after["measures"]["grammar_slips"]["value"] == 2
    assert [g["rule"] for g in after["grammar"]] == ["its_its", "agreement"] and all(g["hint"] for g in after["grammar"])


# ---------------------------------------------------------------- a group discussion's floor (FR-17.18)
def test_floor_share_and_missed_entries_are_shown_when_m14_sends_them():
    m = compute_measures(make_turn("I think we should start with the cost, because it decides the rest.",
                                   floor_share=0.18, missed_entries=3, cut_ins=((4000, True),)))
    assert (m["floor_share"].value, m["missed_entries"].value) == (0.18, 3)
    plain = compute_measures(make_turn("I think we should start with the cost, because it decides the rest."))
    assert plain["floor_share"].value is None and plain["missed_entries"].value is None and plain["floor_share"].note


def test_m14_floor_evidence_is_kept_with_the_answer(client):
    body = {"source_module": "M14", "turn_id": "gd-1", "candidate_id": "gd-kid",
            "text": "I would like to add one point here, because cost matters most.", "duration_ms": 6000,
            "floor": {"cut_ins": [{"at_ms": 3000, "recovered": True}], "share": 0.22, "missed_entries": 2}}
    assert client.post("/v1/coach/turns", json=body, headers=secret()).status_code == 201
    got = client.get("/v1/coach/turns/gd-1/timeline", headers=student("gd-kid")).json()["measures"]
    assert got["floor_share"]["value"] == 0.22 and got["missed_entries"]["value"] == 2
    bad = {**body, "turn_id": "gd-2", "floor": {"share": 1.5}}
    assert client.post("/v1/coach/turns", json=bad, headers=secret()).status_code == 422
