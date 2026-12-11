from conftest import make_turn

from backend_M17_Communication_Coach.compare import compare, trend
from backend_M17_Communication_Coach.drills import BY_ID, CATALOGUE, drill_for_concept
from backend_M17_Communication_Coach.measures import compute_measures

BEFORE = "Um, a hash map, um, hashes the key, you know, to a bucket, um, and lookup is constant time."
AFTER = "A hash map hashes the key to a bucket, so lookup is constant time on average."


def test_comparison_side_by_side_with_directions_no_score():
    d = {x.measure: x for x in compare(compute_measures(make_turn(BEFORE)), compute_measures(make_turn(AFTER)))}
    assert d["fillers_per_100w"].verdict == "better"
    assert d["pace_wpm"].verdict == "n/a"                       # no direction claimed for pace
    assert not any(hasattr(x, "score") for x in d.values())


def test_missing_side_is_not_compared_never_zero():
    short = compute_measures(make_turn("I don't know."))
    d = {x.measure: x for x in compare(compute_measures(make_turn(BEFORE)), short)}
    assert d["fillers_per_100w"].verdict == "not_compared" and d["fillers_per_100w"].after is None


def test_ec_17_7_trend_breaks_at_counter_version():
    pts = [("v1", 9.0), ("v1", 8.0), ("v1", 7.0), ("v2", 2.0), ("v2", 1.0), ("v2", 1.5)]
    segs = trend(pts)
    assert [s["version"] for s in segs] == ["v1", "v2"]
    assert segs[0]["values"] == [9.0, 8.0, 7.0] and segs[1]["values"] == [2.0, 1.0, 1.5]


def test_trend_needs_three_and_keeps_last_five_and_drops_none():
    assert trend([("v1", 3.0), ("v1", None), ("v1", 2.0)])[0]["values"] == []
    assert trend([("v1", float(i)) for i in range(8)])[0]["values"] == [3.0, 4.0, 5.0, 6.0, 7.0]


def test_catalogue_is_data_with_every_drill_reading_measures():
    assert len(CATALOGUE) == 19 and len(BY_ID) == 19            # the guide's 12 + 7 from the plan
    assert all(d.time_limit_s <= 600 for d in CATALOGUE)       # plan: nothing over ten minutes
    assert [d.id for d in CATALOGUE if not d.measures_read] == ["emphasis"]   # stress is not measured (needs M12)
    assert drill_for_concept("filler_reduction").id == "pause_dont_fill"


def test_a_lower_rate_at_the_same_length_is_still_better_and_a_worse_one_is_still_worse():
    from backend_M17_Communication_Coach.models import Measure
    m = lambda f, w: {"fillers_per_100w": Measure("fillers_per_100w", f, "per 100 words"),   # noqa: E731
                      "word_count": Measure("word_count", w, "words")}
    assert compare(m(9.0, 100), m(3.0, 110))[0].verdict == "better"
    assert compare(m(3.0, 100), m(9.0, 300))[0].verdict == "worse"            # longer and still worse: say so
    assert compare(m(9.0, 100), m(3.0, 300))[0].verdict == "longer_answer"
