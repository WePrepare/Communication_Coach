import pytest

from backend_M17_Communication_Coach.feedback import check_line, make_fact, write_feedback

FACTS = [make_fact(1, "Fillers per 100 words: 7.4 (was 11.1)"), make_fact(2, "Time to first word: 6200 ms")]


@pytest.mark.parametrize("line,reason", [
    ("Your fillers fell from 11.1 to 7.4 per 100 words. [1]", None),
    ("It took 6200 ms before you started speaking. [2]", None),
    ("Great job, keep it up!", "cites no fact"),
    ("Fillers fell by 40 percent per 100 words. [1]", "states a number its facts lack"),
    ("Your accent made the fillers hard to follow here. [1]", "judges accent"),
    ("Your pronunciation is clear, with fillers 7.4 per 100 words. [1]", "judges accent"),
    ("Nice work! [1]", "praise without content"),
    ("Fillers dropped a lot. [9]", "cites no fact"),
    ("Fillers fell from 11.1 to 7.4. [2]", "states a number its facts lack"),   # cites the wrong fact
])
def test_rule_4_cuts(line, reason):
    assert check_line(line, FACTS) == reason


CUT = "states a number its facts lack"
PAUSES = [make_fact(1, "Pauses over 1.5 seconds: 6 (was 7)"), make_fact(2, "Restarts: 2 (was 5)"),
          make_fact(3, "Rambling: no (was yes)")]


@pytest.mark.parametrize("line,reason", [
    # A number spelled out is a number: it must be in the facts the line cites, exactly as digits must.
    ("You had six long pauses this time, down from seven. [1]", None),
    ("Restarts fell from five to two. [2]", None),
    ("Restarts fell from five to three. [2]", CUT),
    ("You reduced long pauses to six, one fewer than before. [1]", CUT),     # a difference the facts do not hold
    ("You cut your restarts by three. [2]", CUT),
    ("You had six long pauses, one more than the five restarts. [1]", CUT),
    # A derived quantity (a ratio, a share) is a number the facts lack, whatever it is written as.
    ("Your restarts more than halved. [2]", CUT),
    ("You paused half as often. [1]", CUT),
    ("Restarts are twice as rare now. [2]", CUT),
    ("Restarts fell by a fifth. [2]", None),                                 # not a number word: not our business
    ("Restarts fell sixty percent. [2]", CUT),
    # "one" is also a pronoun and a determiner: those are not numbers.
    ("Your answer was thorough rather than a brief one. [3]", None),
    ("That is one habit worth keeping. [3]", None),
    ("Your first sentence now states the result. [3]", None),
])
def test_rule_4_reads_numbers_written_as_words(line, reason):
    assert check_line(line, PAUSES) == reason


@pytest.mark.parametrize("facts,line,reason", [
    ([make_fact(1, "Reasons given: 3 (was 1)")], "You gave three reasons, up from one. [1]", None),
    ([make_fact(1, "Reasons given: 3 (was 1)")], "You gave two reasons, up from one. [1]", CUT),
    ([make_fact(1, "Reasons given: 3 (was 1)")], "You gave one reason this time. [1]", None),     # 1 is in the facts
    ([make_fact(1, "Reasons given: 3 (was 2)")], "You gave one reason this time. [1]", CUT),
    ([make_fact(1, "Pace (words per minute): 96 (was 140)")], "Your pace was ninety-six words per minute. [1]", None),
    ([make_fact(1, "Pace (words per minute): 96 (was 140)")], "Your pace was ninety‑six words per minute. [1]", None),
    ([make_fact(1, "Pace (words per minute): 96 (was 140)")], "Your pace was ninety-five words per minute. [1]", CUT),
    ([make_fact(1, "Pace (words per minute): 96 (was 140)")],
     "Your pace was a hundred and forty words per minute before. [1]", None),
    ([make_fact(1, "Pace (words per minute): 96 (was 140)")],
     "Your pace was a hundred and fifty words per minute before. [1]", CUT),
    # "and" joins two number words only after "hundred": "seven and five" is two numbers, not twelve
    ([make_fact(1, "Restarts: 7 (was 5)")], "Both seven and five appear in your restarts. [1]", None),
    ([make_fact(1, "Restarts: 7 (was 5)")], "Both seven and six appear in your restarts. [1]", CUT),
    ([make_fact(1, "Hedges per 100 words: 3 (was 8)")], "Hedges fell from eight to three per hundred words. [1]", None),
    ([make_fact(1, "Hedges per 100 words: 3 (was 8)")], "Hedges fell from eight to four per hundred words. [1]", CUT),
])
def test_rule_4_reads_compound_and_counted_numbers(facts, line, reason):
    assert check_line(line, facts) == reason


def test_model_off_gives_numbers_only():
    assert write_feedback(FACTS) == ["Fillers per 100 words: 7.4 (was 11.1) [1]", "Time to first word: 6200 ms [2]"]


def test_bad_lines_cut_good_kept_and_model_error_falls_back():
    def gen(f):
        return ["Your accent is strong. [1]", "Fillers fell from 11.1 to 7.4 per 100 words. [1]"]

    assert write_feedback(FACTS, gen) == ["Fillers fell from 11.1 to 7.4 per 100 words. [1]"]
    assert write_feedback(FACTS, lambda f: ["Great job!"]) == write_feedback(FACTS)
    def boom(f):
        raise RuntimeError
    assert write_feedback(FACTS, boom) == write_feedback(FACTS)


@pytest.mark.gate
def test_ac_17_5_fixed_set_of_100_lines_none_with_accent_or_foreign_numbers():
    """Filter-level gate: 100 deterministic candidate lines, every one that survives is clean.
    (The real AC runs 100 MODEL-generated lines; that needs the live model, see TODO.)"""
    subjects = ["Your fillers", "Your slow start", "Your pauses", "This answer"]
    tails = ["dropped to 7.4 per 100 words. [1]", "was 6200 ms. [2]", "hit 99 per 100 words. [1]",
             "show an accent issue. [1]", "were fine!", "improved from 11.1 to 7.4. [1]"]
    lines = [f"{s} {t}" for s in subjects for t in tails] * 5
    assert len(lines) == 120
    kept = [ln for ln in lines if check_line(ln, FACTS) is None]
    assert kept and all("accent" not in ln and "99" not in ln and "[" in ln for ln in kept)
