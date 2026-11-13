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
