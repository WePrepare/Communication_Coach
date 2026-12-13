import json
from dataclasses import asdict

import pytest
from conftest import make_turn, typed_turn

from backend_M17_Communication_Coach.measures import SPEECH_ONLY, compute_measures

ANSWER = ("A hash map gives constant time lookup because it hashes the key to a bucket. "
          "Um, collisions are handled by chaining, you know, or by open addressing.")


def test_spoken_turn_yields_every_measure():
    m = compute_measures(make_turn(ANSWER))
    assert m["word_count"].value == 27
    assert m["pace_wpm"].value == pytest.approx(150, abs=1)     # 400 ms/word
    assert m["time_to_first_word_ms"].value == 1000
    assert m["fillers_per_100w"].value == pytest.approx(2 * 100 / 27, abs=0.01)
    assert "minimum" in m["fillers_per_100w"].note              # filler counts are a floor
    assert m["reasons_given"].value == 1


def test_pause_counted_and_located():
    t = make_turn(ANSWER, gaps={8: 2500})
    m = compute_measures(t)
    assert m["pauses_over_1500ms"].value == 1
    s, e = m["pauses_over_1500ms"].spans[0]
    assert t.text[s:e].strip() == ""                            # the gap sits between two words


@pytest.mark.gate
def test_ac_17_2_typed_answer_has_no_speech_values():
    m = compute_measures(typed_turn(ANSWER))
    for name in SPEECH_ONLY:
        assert m[name].value is None and m[name].note          # null, never 0, and says why
    assert m["hedges_per_100w"].value is not None               # text-level measures still work


@pytest.mark.gate
def test_ac_17_2_payload_scan_typed_json_has_no_zero_speech_values():
    payload = json.dumps({k: asdict(v) for k, v in compute_measures(typed_turn(ANSWER)).items()})
    data = json.loads(payload)
    assert all(data[n]["value"] is None for n in SPEECH_ONLY)


def test_ec_17_1_recogniser_deleted_fillers_not_measured_rest_computed():
    m = compute_measures(make_turn(ANSWER, fillers_reliable=False))
    assert m["fillers_per_100w"].value is None and "deletes" in m["fillers_per_100w"].note
    assert m["pace_wpm"].value is not None


def test_ec_17_4_short_answer_excluded_from_rates():
    m = compute_measures(make_turn("I don't know."))
    assert m["short_answer"].value is True
    assert m["pace_wpm"].value is None and m["fillers_per_100w"].value is None


def test_ec_17_5_code_switched_span_is_not_a_filler():
    text = "The index is stored in memory. Matlab yeh like bhai hmm theek hai, so it is fast enough."
    s = text.index("yeh")
    e = text.index("theek hai") + len("theek hai")
    plain = compute_measures(make_turn(text))["fillers_per_100w"].value
    switched = compute_measures(make_turn(text, non_english_spans=((s, e),)))
    assert plain > 0 and switched["fillers_per_100w"].value == 0
    assert switched["pace_wpm"].value is not None               # pace still counted


def test_ec_17_6_cut_off_not_marked_unfinished():
    t = "We could use a heap and then we pop the"
    assert compute_measures(make_turn(t))["unfinished_ending"].value is True
    m = compute_measures(make_turn(t, cut_off=True))["unfinished_ending"]
    assert m.value is None


def test_ec_17_8_filler_switch_off_stores_no_reason():
    m = compute_measures(make_turn(ANSWER, filler_coaching_off=True))
    assert not {"fillers_per_100w", "restarts"} & set(m)                       # removed, not explained
    assert "switched off" not in " ".join(x.note or "" for x in m.values()).lower()


def test_ramble_flag_on_run_on_sentence():
    long_one = " ".join(["and then we do another thing"] * 9) + "."
    assert compute_measures(make_turn(long_one))["ramble_flag"].value is True
    assert compute_measures(make_turn(ANSWER))["ramble_flag"].value is False


def test_length_is_not_quality_padding_never_improves_a_measure():
    base = compute_measures(make_turn(ANSWER))
    pad = " Um, so, you know, I mean, I think maybe it is sort of fine, um."
    padded = compute_measures(make_turn(ANSWER + pad * 3))
    assert padded["fillers_per_100w"].value >= base["fillers_per_100w"].value
    assert padded["hedges_per_100w"].value >= base["hedges_per_100w"].value
    assert padded["word_count"].value > base["word_count"].value


@pytest.mark.gate
def test_length_is_not_quality_clean_padding_is_never_credited_as_better():
    """The other direction of the padding rule: neutral sentences DILUTE a per-100-word rate, so a longer answer can
    look cleaner than it was. The comparison must not call that an improvement."""
    from backend_M17_Communication_Coach.compare import compare
    ummy = ("Um, a hash map, you know, um, hashes the key. Then, um, it goes to a bucket, you know, and um, lookups "
            "are constant on average, um, because buckets stay small.")
    clean = " A tree keeps keys ordered and a hash map does not keep any order at all."
    base, padded = compute_measures(make_turn(ummy)), compute_measures(make_turn(ummy + clean * 8))
    assert padded["fillers_per_100w"].value < base["fillers_per_100w"].value        # the dilution is real
    got = {d.measure: d.verdict for d in compare(base, padded)}
    assert got["fillers_per_100w"] == "longer_answer"                                # and is not called better
    assert "better" not in {v for k, v in got.items() if k.endswith("_per_100w")}
