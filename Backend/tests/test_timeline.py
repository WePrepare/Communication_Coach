import pytest
from conftest import make_turn, typed_turn

from backend_M17_Communication_Coach.models import DISPOSITION
from backend_M17_Communication_Coach.timeline import build_timeline, mark_resolves

ANSWER = ("A hash map gives constant time lookup because it hashes the key to a bucket. "
          "Um, collisions are handled by chaining, you know, or by the the open addressing, I think.")


def _eval(t):
    s = t.text.index("constant time lookup")
    return {"key_points": [{"start": s, "end": s + len("constant time lookup"), "label": "O(1) lookup"}]}


def _all_marks(tl):
    return [m for lane in tl.lanes.values() for m in lane]


@pytest.mark.gate
def test_ac_17_1_every_mark_resolves_at_its_own_offsets():
    t = make_turn(ANSWER, gaps={10: 2200})
    tl = build_timeline(t, _eval(t))
    marks = _all_marks(tl)
    assert {m.kind for m in marks} >= {"word", "filler", "hedge", "restart", "pause", "key_point"}
    assert all(mark_resolves(m, t.text) for m in marks)


def test_t_ms_derived_from_alignment_and_updates_on_realign():
    t = make_turn(ANSWER)
    kp = build_timeline(t, _eval(t)).lanes["key_points"][0]
    realigned = make_turn(ANSWER, start_ms=5000)                # EC-17.9: M11 re-aligns
    kp2 = build_timeline(realigned, _eval(realigned)).lanes["key_points"][0]
    assert (kp.start, kp.end) == (kp2.start, kp2.end)           # offsets untouched
    assert kp2.t_ms - kp.t_ms == 3000                           # times follow the new alignment


def test_ec_17_2_unscored_turn_omits_key_points_with_reason():
    tl = build_timeline(make_turn(ANSWER))
    assert "key_points" not in tl.lanes and "not scored" in tl.omitted["key_points"]


def test_typed_timeline_has_no_time_and_no_speech_marks():
    t = typed_turn(ANSWER)
    tl = build_timeline(t)
    kinds = {m.kind for m in _all_marks(tl)}
    assert kinds <= {"word", "hedge"} and "delivery" in tl.omitted
    assert all(m.t_ms is None for m in _all_marks(tl))


def test_recogniser_deleted_fillers_not_shown_with_reason():
    tl = build_timeline(make_turn(ANSWER, fillers_reliable=False))
    assert not any(m.kind == "filler" for m in tl.lanes["delivery"])
    assert "deletes um/uh" in tl.omitted["delivery"]


def test_disposition_is_coaching():
    assert build_timeline(make_turn(ANSWER)).disposition == DISPOSITION == "coaching"
