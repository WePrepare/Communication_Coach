import pytest
from conftest import make_turn

from backend_M17_Communication_Coach.fixtures import articulation_gap_history
from backend_M17_Communication_Coach.measures import compute_measures
from backend_M17_Communication_Coach.profile import AnswerRecord, build_profile

CLEAN = "A hash map hashes the key to a bucket. Lookup is constant time on average because buckets stay small."
UMMY = ("A hash map hashes the key. Um, um, then it goes to a bucket, you know, and um, you know, "
        "lookup is constant, um, on average, you know, because buckets stay small.")


def rec(i, text, **kw):
    t = make_turn(text, turn_id=f"t{i}", **kw)
    return AnswerRecord(t.turn_id, t.text, True, compute_measures(t))


def test_fr_17_8_under_three_answers_no_state_no_focus_and_says_so():
    p = build_profile([rec(1, CLEAN), rec(2, UMMY)])
    assert p.focus is None and all(s.state == "untested" for s in p.states)
    assert "2 of 3" in p.message and "counts against you" in p.message


def test_typed_answers_do_not_count_toward_the_gate():
    typed = AnswerRecord("x", CLEAN, False, {})
    assert build_profile([rec(1, CLEAN), rec(2, CLEAN), typed]).focus is None


def test_fr_17_9_exactly_one_focus_quoted_from_the_students_own_answer():
    hist = [rec(1, CLEAN), rec(2, CLEAN), rec(3, UMMY), rec(4, CLEAN)]
    p = build_profile(hist)
    assert p.focus.concept == "filler_reduction" and p.focus.drill_id == "pause_dont_fill"
    assert p.focus.quote in UMMY and "Um" in p.focus.quote
    assert [s.state for s in p.states if s.concept == "filler_reduction"] == ["needs_work"]


def test_consistent_student_has_no_focus():
    p = build_profile([rec(i, CLEAN) for i in range(4)])
    assert p.focus is None and "close to your own best" in p.message


@pytest.mark.gate
def test_ac_17_11_nothing_is_scored_and_no_single_number():
    p = build_profile([rec(i, CLEAN) for i in range(4)])
    assert p.disposition == "coaching"
    assert not any("score" in f for f in vars(p))                # no communication score field


def test_missing_measure_is_untested_not_weak():
    typed_like = [AnswerRecord(f"t{i}", CLEAN, True, {}) for i in range(4)]   # spoken but unmeasured
    assert all(s.state == "untested" for s in build_profile(typed_like).states)


def test_articulation_gap_fixture_for_m16():
    h = articulation_gap_history()
    p = build_profile(h)
    sig = p.articulation_signals
    assert sig["ttft_ms_median"] >= 5000 and sig["ramble_rate"] == 1.0
    assert sig["answers"] == 5


def test_a_consistent_habit_is_still_found_via_the_platform_norm():
    """Three equally filler-heavy answers have no gap from the student's own best; M06's norm (6 per 100 words) still flags it."""
    p = build_profile([rec(i, UMMY) for i in range(3)])
    assert p.focus is not None and p.focus.concept == "filler_reduction" and p.focus.quote in UMMY


def test_a_consistent_student_within_the_norm_has_no_focus():
    assert build_profile([rec(i, CLEAN) for i in range(4)]).focus is None


def test_only_the_excess_over_the_norm_counts_so_a_normal_rate_is_not_flagged():
    five_per_hundred = ("A hash map hashes the key to a bucket and um then it goes there and the lookup is constant time "
                        "on average because buckets stay small and the table is resized before it fills up so it works fine.")
    p = build_profile([rec(i, five_per_hundred) for i in range(4)])
    assert p.focus is None


@pytest.mark.gate
def test_a_very_long_clean_answer_does_not_become_the_best_answer_that_flags_the_rest():
    """Length is not quality: one padded answer has a diluted filler rate; it must not set the bar the others miss."""
    pad = " A tree keeps keys ordered and a hash map does not keep any order at all."
    plain = [rec(i, UMMY) for i in range(1, 4)]
    with_padded = plain + [rec(4, UMMY + pad * 15)]
    a = next(s for s in build_profile(plain).states if s.concept == "filler_reduction")
    b = next(s for s in build_profile(with_padded).states if s.concept == "filler_reduction")
    assert a.state == b.state
