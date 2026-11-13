"""ai_core.speech (proposed): the merge of M06 delivery.py and M20 speaking.py.

Three kinds of test:
1. PORTED — the counter-level assertions from M06 test_delivery.py and M20 test_bank_marking/test_progress,
   run against the merged module unchanged.
2. DIFFERENTIAL — the ORIGINAL M06/M20 code and the merged code on the same texts must agree exactly.
   Needs the sibling clones (set M17_SIBLINGS, default: the folder beside this repo). Skipped, loudly, if absent.
3. OFFSETS — every span points at the words it claims (rule 1).
"""
from __future__ import annotations

import importlib.util
import os
import random
import sys
from pathlib import Path

import pytest

_PROPOSAL = Path(__file__).resolve().parents[1] / "ai_core" / "speech.py"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod          # dataclasses resolve string annotations through sys.modules
    spec.loader.exec_module(mod)
    return mod


# Loaded by PATH: once the real `ai_core` is installed (v0.43.1 has no `speech`), `import ai_core.speech`
# would look in the installed package and miss this proposal.
sp = _load(_PROPOSAL, "proposed_ai_core_speech")

SIB = Path(os.getenv("M17_SIBLINGS", Path(__file__).resolve().parents[3]))
M06_FILE = SIB / "Mock_Interview_Engine/Backend/backend_M06_Mock_Interview_Engine/delivery.py"
M20_FILE = SIB / "Course_Viva/Backend/backend_M20_Course_Viva/speaking.py"


needs_siblings = pytest.mark.skipif(
    not (M06_FILE.exists() and M20_FILE.exists()),
    reason=f"sibling clones not found at {SIB}; differential parity NOT checked",
)

# ---- corpus: texts from M06 test_delivery.py and M20 test_progress.py (verbatim) -----------------------
HABIT = ("So basically a hash map, basically, takes the key and basically runs it through a hash "
         "function, and basically that gives you an index into an array, and then you basically "
         "go straight to that slot instead of searching the whole thing, which is why it is fast "
         "on average.")
NATURAL = ("A hash map runs the key through a hash function, which gives an index into an array of "
           "buckets. You go straight to that bucket instead of scanning, so lookup is constant time "
           "on average. Actually, that only holds while the keys spread evenly and the table is "
           "resized before it fills up.")
LIKE_AS_VERB = ("I would like to use a hash map here, because it looks like the natural fit: the lookup "
                "is constant on average, and things like duplicate detection become a single pass over "
                "the data with a set, which I like for its simplicity and its predictable cost.")
LIKE_AS_FILLER = ("So it's, like, you take the key, like, and you hash it, and, like, you get an index, "
                  "and like, um, you go to that bucket and, like, check it, and that's like the whole "
                  "thing really, it's constant time on average if the keys spread out nicely.")
RESTARTS = ("The the lookup is, sorry, let me rephrase, the key is hashed to a bucket, no wait, the "
            "the hash gives an index, and I mean the index picks the bucket, sorry, the bucket then "
            "holds the entry, and you read it directly without scanning the rest of the table.")
VOCAL = ("Um, so a hash map, uh, takes the key and, um, runs it through a hash function, uh, "
         "which gives an index into an array, and, um, you go straight to that bucket instead "
         "of, uh, searching the whole thing, so lookup is, um, constant time on average.")
CLEAN = "A page is evicted when memory is full, because a new page needs a frame."
HESITANT = "Um, so I think, um, maybe a page is evicted when memory is full, you know."
CORPUS = [HABIT, NATURAL, LIKE_AS_VERB, LIKE_AS_FILLER, RESTARTS, VOCAL, CLEAN, HESITANT]


# ================= 1. PORTED from M06 test_delivery.py =================
def test_m06_a_habitual_filler_is_counted():
    assert sp.fillers_in(HABIT)["basically"] == 5


def test_m06_natural_answer_has_at_most_one_filler():
    assert sum(sp.fillers_in(NATURAL).values()) <= 1


def test_m06_like_as_a_verb_or_comparison_is_not_a_filler():
    assert sp.fillers_in(LIKE_AS_VERB).get("like", 0) == 0
    assert sp.fillers_in(LIKE_AS_FILLER)["like"] >= 5


def test_m06_restarts_and_repeats_are_counted():
    assert len(sp.repeat_spans(RESTARTS)) >= 2 and len(sp.restart_spans(RESTARTS)) >= 3


def test_m06_a_repeat_inside_a_garbled_stretch_is_the_recogniser_not_the_student():
    text = "The the key is hashed to a bucket and read directly from that bucket every time."
    assert len(sp.repeat_spans(text)) == 1
    assert sp.repeat_spans(text, unsure=[(0, 7)]) == []


def test_m06_pace_only_when_the_room_says_how_long():
    n = len(sp.words(NATURAL))
    assert sp.pace_wpm(n, None, **sp.M06_PACE) is None
    fast = sp.pace_wpm(n, 12000, **sp.M06_PACE)
    assert fast and fast > 190                                  # M06 FAST_WPM


def test_m06_um_and_uh_are_counted_when_the_recogniser_keeps_them():
    assert sp.fillers_in(VOCAL)["um/uh"] == 7


# ================= 1. PORTED from M20 =================
def test_m20_fillers_are_counted_the_way_m06_counts_them():
    found = sp.fillers_in("Um, so basically, like, FIFO evicts, you know, the oldest page.")
    assert found == {"um/uh": 1, "basically": 1, "like": 1, "you know": 1}


def test_m20_an_answer_that_stops_mid_thought_is_unfinished():
    assert sp.unfinished("FIFO evicts the page that")
    assert sp.unfinished("it depends on the...")
    assert not sp.unfinished("FIFO evicts the oldest page.")


def test_m20_pace_whole_number_from_duration():
    assert sp.pace_wpm(6, 3000, **sp.M20_PACE) == 120


def test_m20_hesitations_and_framing_are_counted_from_the_words():
    assert sp.hedges_in("I think it is maybe LRU, probably.") == 3
    assert sp.hedges_in("He thinks it is LRU.") == 0
    f = sp.framing(HESITANT)
    assert f["direct"] is False and f["reasons"] == 0
    f = sp.framing(CLEAN)
    assert f["direct"] is True and f["reasons"] == 1 and f["sentences"] == 1
    assert sp.framing(" ".join(["word"] * 40) + ".")["run_on"] == 1


# ================= pinned quirks and the one deliberate fix =================
def test_quirk_one_im_not_sure_counts_twice_as_m20_always_has():
    spans = sp.hedge_spans("Honestly I'm not sure about it.")
    assert [s.of("Honestly I'm not sure about it.") for s in spans] == ["I'm not sure", "not sure"]
    assert sp.hedges_in("Honestly I'm not sure about it.") == 2      # <- a COUNTER_VERSION decision


def test_rate_with_no_words_is_none_not_zero():
    assert sp.per_100(0, 0) is None and sp.per_100(3, 0) is None
    assert sp.per_100(3, 50) == 6.0


def test_pace_gates_differ_per_module_on_purpose():
    assert sp.pace_wpm(10, 3000, **sp.M06_PACE) is None              # M06: must be MORE than 3 s
    assert sp.pace_wpm(10, 3000, **sp.M20_PACE) == 200
    assert sp.pace_wpm(10, 2500, **sp.M20_PACE) == 240 and sp.pace_wpm(10, 1999, **sp.M20_PACE) is None


@pytest.mark.parametrize("n,run_on", [(34, 0), (35, 0), (36, 1)])
def test_run_on_boundary_is_more_than_35_words(n, run_on):
    assert sp.framing(" ".join(["word"] * n) + ".")["run_on"] == run_on == len(sp.run_on_spans(" ".join(["word"] * n) + "."))


def test_kind_of_and_sort_of_are_fillers_not_hedges():
    t = "It is kind of fast and sort of simple."
    assert sp.fillers_in(t) == {"kind of": 1, "sort of": 1} and sp.hedges_in(t) == 0


# ================= 3. OFFSETS (rule 1) =================
def _all_spans(text, unsure=()):
    return (sp.filler_spans(text) + sp.hedge_spans(text) + sp.reason_spans(text) + sp.sentence_spans(text)
            + sp.repeat_spans(text, list(unsure)) + sp.restart_spans(text) + sp.run_on_spans(text)
            + sp.words(text))


@pytest.mark.parametrize("text", CORPUS)
def test_every_span_resolves_to_the_words_it_claims(text):
    for s in _all_spans(text):
        assert 0 <= s.start < s.end <= len(text)
        got = s.of(text).lower()
        if s.kind in ("um/uh", "basically", "actually", "literally", "honestly", "like", "you know",
                      "i mean", "kind of", "sort of"):
            assert got == s.kind or (s.kind == "um/uh" and got in sp._VOCAL)
        if s.kind == "like":
            assert got == "like"
        if s.kind == "hedge":
            assert got in sp._HEDGES
        if s.kind == "reason":
            assert got in sp._REASONS


@pytest.mark.parametrize("text", CORPUS)
def test_counts_equal_the_number_of_spans(text):
    assert sum(sp.fillers_in(text).values()) == len(sp.filler_spans(text))
    assert sp.framing(text)["reasons"] == len(sp.reason_spans(text))
    assert sp.hedges_in(text) == len(sp.hedge_spans(text))


def test_fold_never_changes_length():
    odd = "İstanbul um KELVINK, uh"
    assert len(sp.fold(odd)) == len(odd)
    assert [s.of(odd) for s in sp.filler_spans(odd)] == ["um", "uh"]


# ================= 2. DIFFERENTIAL against the original code =================
VOCAB = ["um", "uh", "er", "hmm", "so", "basically", "actually", "like", "you", "know", "i", "mean", "kind", "of",
         "sort", "think", "maybe", "probably", "not", "sure", "i'm", "because", "that", "had", "the", "a", "hash",
         "map", "key", "bucket", "sorry", "wait", "no", "let", "me", "rephrase", "and", "but", "to", "is", "it",
         "constant", "time", "which", "means", "if", "might", "be", "could", "since", "therefore", "I", "UM",
         "Basically", "LIKE", "O(1)", "x2", "don't", "'", "e.g."]
# Every entry of every ORIGINAL word list (read from M06/M20, not from the module under test, so dropping a
# list entry in the merge cannot also drop it from the test vocabulary).
if M06_FILE.exists() and M20_FILE.exists():
    _o6, _o20 = _load(M06_FILE, "orig_m06_vocab"), _load(M20_FILE, "orig_m20_vocab")
    VOCAB += sorted(_o6._VOCAL | _o20._WARM_UP | _o20._DANGLING) + list(_o6._LEXICAL) + list(_o6._PHRASES)
    VOCAB += list(_o20._HEDGES) + list(_o20._REASONS)
PUNCT = ["", "", "", ",", ",", ".", ".", "!", "?", "...", "\n", " -"]


def _random_text(rng: random.Random) -> str:
    n = rng.randint(0, 60)
    out = []
    for _ in range(n):
        out.append(rng.choice(VOCAB) + rng.choice(PUNCT))
    if rng.random() < 0.3:        # a sentence right around the run-on limit (RUN_ON_WORDS = 35)
        out.append(" ".join(["word"] * rng.randint(30, 40)) + rng.choice([".", "!", "?"]))
    return rng.choice(["", " ", "  "]) + " ".join(out)


def _random_unsure(rng: random.Random, text: str):
    return [(a, a + rng.randint(1, 20)) for a in (rng.randint(0, max(len(text), 1)) for _ in range(rng.randint(0, 3)))]


@needs_siblings
def test_differential_m06_analyse_exact():
    m06 = _load(M06_FILE, "orig_m06_delivery")
    rng = random.Random(1706)
    for text in CORPUS + [_random_text(rng) for _ in range(1500)]:
        unsure = _random_unsure(rng, text)
        dur = rng.choice([None, 0, 2.5, 3, 3.01, 7.3, 12, 60.5])
        old = m06.analyse(text, spoken=True, unsure=unsure, duration_s=dur)
        assert old.words == len(sp.words(text)), text
        assert old.fillers == sp.fillers_in(text), text
        assert list(old.fillers) == list(sp.fillers_in(text)), "insertion order feeds Counter.most_common"
        assert old.repeats == len(sp.repeat_spans(text, unsure)), (text, unsure)
        assert old.restarts == len(sp.restart_spans(text)), text
        new_wpm = sp.pace_wpm(old.words, dur * 1000 if dur else None, **sp.M06_PACE)
        if old.words == 0:
            # DOCUMENTED DIFFERENCE: M06 says 0.0 wpm for an empty answer; M20 and the merge say None (rule 2).
            assert new_wpm is None and old.wpm in (0.0, None)
        else:
            assert old.wpm == new_wpm, (dur, old.wpm, new_wpm)


@needs_siblings
def test_differential_m20_measure_exact():
    m20 = _load(M20_FILE, "orig_m20_speaking")
    rng = random.Random(2020)
    for text in CORPUS + [_random_text(rng) for _ in range(1500)]:
        dur = rng.choice([None, 0, 1500, 1999, 2000, 3000, 8123, 45000])
        old = m20.measure(text, {"spoken": True, "duration_ms": dur})
        assert old["words"] == len(sp.words(text)), text
        assert old["fillers"] == sp.fillers_in(text), text
        assert old["hedges"] == sp.hedges_in(text), text
        assert old["framing"] == sp.framing(text), text
        assert old["unfinished"] == sp.unfinished(text), text
        assert old["wpm"] == sp.pace_wpm(old["words"], dur, **sp.M20_PACE), (dur, old["wpm"])
        assert m20.fillers_in(text) == sp.fillers_in(text)
        assert m20.hedges_in(text) == sp.hedges_in(text)


@needs_siblings
def test_differential_m06_and_m20_agree_on_fillers_so_one_number_holds():
    m06, m20 = _load(M06_FILE, "orig_m06b"), _load(M20_FILE, "orig_m20b")
    rng = random.Random(7)
    for text in CORPUS + [_random_text(rng) for _ in range(500)]:
        assert m06.analyse(text).fillers == m20.fillers_in(text) == sp.fillers_in(text)
