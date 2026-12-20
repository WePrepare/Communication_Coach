"""Presence detectors for the concepts that have no rate (detectors.py): honest, never a gap, never longer-is-better."""
import pytest
from conftest import make_turn, typed_turn

from backend_M17_Communication_Coach import detectors as d
from backend_M17_Communication_Coach.measures import compute_measures
from backend_M17_Communication_Coach.models import Turn
from backend_M17_Communication_Coach.observations import build_observations
from backend_M17_Communication_Coach.profile import (
    PROFILED,
    AnswerRecord,
    ConceptState,
    Profile,
    build_profile,
)

NEUTRAL = ("A hash map hashes the key to a bucket. Lookup is constant time on average. "
           "Collisions are handled by chaining or open addressing.")

# detector -> (a sentence that shows the habit, the surface text it should mark)
POSITIVE = {
    "thinks_aloud": ("Let me think about the edge cases first. " + NEUTRAL, "let me think"),
    "names_tradeoff": (NEUTRAL + " The downside is memory, whereas a tree is slower but ordered.", "the downside"),
    "dont_know_next_step": ("I don't know that exactly, but I would look at the docs and test it. " + NEUTRAL,
                            "i don't know that exactly, but i would"),
    "quantifies_impact": ("We cut p95 latency from 800 ms to 200 ms. " + NEUTRAL, "800 ms"),
    "asks_clarifying_question": ("Just to clarify, can the input be empty? " + NEUTRAL, "just to clarify"),
    "paraphrases_question": ("So you're asking how lookup stays fast. " + NEUTRAL, "so you're asking"),
    "disagrees_respectfully": ("I see your point, but I would still index it. " + NEUTRAL, "i see your point, but"),
    "acknowledges_feedback": ("Thanks for the feedback, that's fair. " + NEUTRAL, "thanks for the feedback"),
    "asks_closing_question": (NEUTRAL + " What does a typical week on the team look like?", "what does a typical"),
    "tells_project_story": ("At my internship the problem was slow lookups. I built a hash index for it. "
                            "As a result the page loaded faster. " + NEUTRAL, "the problem was"),
    "signposts": ("I'll give you the what, then the why. " + NEUTRAL, "i'll give you"),
    "states_result": (NEUTRAL + " In the end the page loaded faster.", "in the end"),
    "opens_with_warmup": ("Well, " + NEUTRAL.lower(), "well"),
}


def present(name, text, **kw):
    m = compute_measures(make_turn(text, **kw))[name]
    return m


@pytest.mark.parametrize("opening", [
    "Um, " + NEUTRAL,
    "So basically " + NEUTRAL.lower(),
    "That's a good question. " + NEUTRAL,
    "What is a hash map? " + NEUTRAL,                          # the question put back (row 29 of the 20 Dec live run)
    "How does a hash map work? A hash map hashes the key to a bucket. Lookup is constant time.",
])
def test_answer_first_marks_a_first_sentence_that_is_not_the_answer(opening):
    m = present("opens_with_warmup", opening)
    assert m.value is True and m.spans
    first_sentence_end = opening.index(".") if "?" not in opening else opening.index("?")
    assert all(e <= first_sentence_end + 1 for _, e in m.spans)   # the mark sits in the first sentence


@pytest.mark.parametrize("opening", [
    NEUTRAL,
    "Constant time on average. " + NEUTRAL,
    "Let me think about the edge cases first. " + NEUTRAL,         # the think-aloud habit, not a warm-up
    NEUTRAL + " Is that clear? Well, that is the idea. Um, yes.",   # warm-up words later are not the opening
])
def test_answer_first_is_not_marked_when_the_answer_comes_first(opening):
    assert present("opens_with_warmup", opening).value is False


@pytest.mark.parametrize("name", sorted(POSITIVE))
def test_each_habit_is_seen_and_points_at_the_words_it_came_from(name):
    text, surface = POSITIVE[name]
    m = present(name, text)
    assert m.value is True and m.unit == "bool" and m.spans
    marked = " ".join(text[s:e].lower() for s, e in m.spans)
    assert surface in marked                                   # rule 1: offsets resolve to the student's own words


@pytest.mark.parametrize("name", sorted(POSITIVE))
def test_a_plain_technical_answer_shows_none_of_them(name):
    m = present(name, NEUTRAL)
    assert m.value is False and m.spans == ()                  # False, not None: it was measured and was not there


def test_every_presence_detector_has_a_test_and_a_concept():
    assert set(d.PRESENCE) == set(POSITIVE)
    assert set(d.CONCEPT_PRESENCE.values()) == set(d.PRESENCE) - {"signposts", "states_result", "opens_with_warmup"}   # drill-only


@pytest.mark.gate
@pytest.mark.parametrize("name", sorted(POSITIVE))
def test_padding_an_answer_never_changes_a_presence_flag(name):
    """Guide D9, 'length is not quality': padding with neutral sentences never turns a flag ON, so a longer answer can
    never look better. Only one flag may turn OFF: a closing question stops being the closing sentence once padded
    after, which is the definition working as intended. (A count would rise with length; a presence flag cannot.)"""
    text, _ = POSITIVE[name]
    pad = " This is a further neutral sentence about hash maps and buckets."
    for base in (NEUTRAL, text):
        before = present(name, base).value
        padded = present(name, base + pad * 12).value
        assert not (padded and not before)                          # padding never improves anything
        if name != "asks_closing_question":
            assert padded is before                                 # and for the rest it changes nothing at all


def test_closing_question_means_the_last_sentence_only():
    early = "What does a typical week on the team look like? " + NEUTRAL
    assert present("asks_closing_question", early).value is False


def test_clarifying_question_must_come_before_the_answer():
    late = NEUTRAL + " Just to clarify, can the input be empty?"
    assert present("asks_clarifying_question", late).value is False


def test_a_question_mark_in_sentence_one_is_a_clarifying_move():
    assert present("asks_clarifying_question", "Is the list sorted? " + NEUTRAL).value is True


@pytest.mark.parametrize("text", [
    "I built a hash index for the lookups.",                                       # an action alone
    "At my internship the problem was slow lookups. I built a hash index.",        # no result
    "The problem was slow lookups. As a result the page loaded faster.",           # no action
    "I built it. As a result it was faster.",                                      # no situation
])
def test_a_story_needs_a_situation_an_action_and_a_result(text):
    assert present("tells_project_story", text).value is False


def test_the_story_marks_its_situation_action_and_result_in_order():
    text, _ = POSITIVE["tells_project_story"]
    m = present("tells_project_story", text)
    assert [text[s:e].lower() for s, e in m.spans] == ["at my internship", "the problem was", "i built", "as a result"]


def test_dont_know_alone_is_not_the_habit_it_needs_a_way_forward():
    assert present("dont_know_next_step", "I don't know. " + NEUTRAL).value is False
    assert present("dont_know_next_step", "I don't know. But I would try it and measure.").value is False  # new sentence
    assert present("dont_know_next_step", "I don't know, but I would try it and measure.").value is True


def test_ec_17_4_a_few_words_still_count_for_saying_i_dont_know():
    m = compute_measures(make_turn("I don't know, but I would look it up."))
    assert m["short_answer"].value is True and m["dont_know_next_step"].value is True


def test_bare_numbers_and_big_o_are_not_impact():
    assert present("quantifies_impact", "It is O(1) on average, and O(n) in the worst case with 2 buckets.").value is False
    for ok in ("It reduced load time by 40 percent.", "Throughput doubled.", "We served 10k users.", "Cut cost by 3x."):
        assert present("quantifies_impact", ok).value is True, ok


def test_typed_answers_get_presence_flags_too_and_still_no_speech_values():
    m = compute_measures(typed_turn("Let me think about the trade-off first. " + NEUTRAL))
    assert m["thinks_aloud"].value is True and m["names_tradeoff"].value is True
    assert m["pace_wpm"].value is None and m["fillers_per_100w"].value is None      # AC-17.2 untouched


def test_hinglish_stretches_are_never_read_as_evidence():
    text = "Let me think about it first. " + NEUTRAL
    turn = make_turn(text)
    assert compute_measures(turn)["thinks_aloud"].value is True
    skipped = Turn(turn.source_module, turn.turn_id, turn.candidate_id, text, words=turn.words,
                   question_end_ms=turn.question_end_ms, non_english_spans=((0, 28),))
    assert compute_measures(skipped)["thinks_aloud"].value is False                 # EC-17.5


# ---- the profile -----------------------------------------------------------------------------------------------------
def rec(i, text, spoken=True):
    t = make_turn(text, turn_id=f"t{i}")
    return AnswerRecord(t.turn_id, t.text, spoken, compute_measures(t))


def state_of(profile, concept):
    return next(s for s in profile.states if s.concept == concept)


def test_all_fifteen_concepts_are_profiled_and_the_gate_still_holds():
    assert len(PROFILED) == 15 and "handling_interruptions" in PROFILED
    p = build_profile([rec(1, POSITIVE["thinks_aloud"][0]), rec(2, NEUTRAL)])         # two answers: below the gate
    assert len(p.states) == 15 and all(s.state == "untested" and s.evidence_count == 0 for s in p.states)


def test_a_habit_shown_is_seen_with_the_count_of_answers_behind_it():
    hist = [rec(1, POSITIVE["thinks_aloud"][0]), rec(2, POSITIVE["names_tradeoff"][0]),
            rec(3, POSITIVE["thinks_aloud"][0]), rec(4, NEUTRAL)]
    p = build_profile(hist)
    assert state_of(p, "thinking_aloud") == ConceptState("thinking_aloud", "seen", 2)
    assert state_of(p, "explaining_tradeoffs") == ConceptState("explaining_tradeoffs", "seen", 1)


@pytest.mark.gate
def test_rule_5_a_habit_never_shown_is_untested_never_weak_and_never_the_focus():
    p = build_profile([rec(i, NEUTRAL) for i in range(1, 7)])
    for concept in d.CONCEPT_PRESENCE:
        assert state_of(p, concept).state == "untested", concept
    assert not any(s.state == "needs_work" and s.concept in d.CONCEPT_PRESENCE for s in p.states)
    assert p.focus is None or p.focus.concept not in d.CONCEPT_PRESENCE


def test_typed_answers_do_not_count_toward_seen():
    typed = AnswerRecord("x", "Let me think first.", False, compute_measures(typed_turn("Let me think first.")))
    p = build_profile([rec(1, NEUTRAL), rec(2, NEUTRAL), rec(3, NEUTRAL), typed])
    assert state_of(p, "thinking_aloud").state == "untested"


def test_seen_is_not_sent_to_m04_until_its_state_vocabulary_is_agreed():
    p = Profile((ConceptState("thinking_aloud", "seen", 3), ConceptState("filler_reduction", "needs_work", 4)), None, 5, "")
    got = build_observations("riya", p, practice_consent=True)
    assert [o["concept"] for o in got] == ["concept:filler_reduction"]


def test_the_existing_gap_concepts_are_unchanged():
    ummy = ("A hash map hashes the key. Um, um, then it goes to a bucket, you know, and um, you know, "
            "lookup is constant, um, on average, you know, because buckets stay small.")
    p = build_profile([rec(i, ummy) for i in range(1, 5)])
    assert state_of(p, "filler_reduction").state == "needs_work"
