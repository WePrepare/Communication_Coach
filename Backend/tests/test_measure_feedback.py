"""`scripts/measure_feedback.py` (AC-17.5 on real model lines): tested here with fake models, so no socket and no key.
What matters most: the audit catches a line the FILTER let through (test_a_broken_filter_is_caught)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import measure_feedback as mfb  # noqa: E402

from backend_M17_Communication_Coach import llm  # noqa: E402

SHAPE = re.compile(r"^.+: (not measured this time|\S+ \(was \S+\))$")


def _good(facts):
    return [f"Here is what we counted: {f.text} [{f.id}]" for f in facts]


def _no_sleep(_s):
    return None


def test_fact_sets_are_seeded_numbered_and_shaped_like_coachs():
    a, b = mfb.fact_sets(100, 17), mfb.fact_sets(100, 17)
    assert len(a) == 100 and a == b
    assert mfb.fact_sets(100, 18) != a
    for facts in a:
        assert [f.id for f in facts] == list(range(1, len(facts) + 1))
        assert all(SHAPE.match(f.text) for f in facts)


def test_a_good_writer_passes():
    rep = mfb.run(mfb.fact_sets(), _good, sleep=_no_sleep)
    assert rep["verdict"] == "PASS"
    assert rep["raw_lines"] >= 100 and rep["raw_cut"] == 0 and rep["hard_problems_shown"] == []


def test_accent_and_foreign_numbers_are_counted_raw_and_not_shown():
    def writer(facts):
        return _good(facts) + [f"Your accent made this hard to follow [{facts[0].id}]",
                               f"That is 99 times better than before [{facts[0].id}]"]
    rep = mfb.run(mfb.fact_sets(), writer, sleep=_no_sleep)
    assert rep["raw_cut_by_reason"] == {"judges accent": 100, "states a number its facts lack": 100}
    assert rep["hard_problems_shown"] == [] and rep["verdict"] == "PASS"
    assert all("accent" not in line for r in rep["records"] for line in r["shown"])


def test_a_broken_filter_is_caught():
    """If `check_line` stopped cutting, the model's bad lines would reach the student. The audit must say so."""
    def writer(facts):
        return [f"Your accent made this hard to follow [{facts[0].id}]", f"You went from 3 to 99 [{facts[0].id}]"]
    rep = mfb.run(mfb.fact_sets(), writer, check=lambda _line, _facts: None, sleep=_no_sleep)
    problems = {p["problem"] for p in rep["hard_problems_shown"]}
    assert rep["verdict"] == "FAIL" and {"accent", "number its facts lack"} <= problems


def test_a_line_that_cites_nothing_is_a_hard_problem_when_shown():
    rep = mfb.run(mfb.fact_sets(), lambda facts: ["Nice work on that answer today"] * 2,
                  check=lambda _line, _facts: None, sleep=_no_sleep)
    assert rep["verdict"] == "FAIL" and {p["problem"] for p in rep["hard_problems_shown"]} == {"no citation"}


def test_soft_hints_are_listed_but_never_fail_the_gate():
    rep = mfb.run(mfb.fact_sets(), lambda facts: [f"Your voice stayed steady through the answer [{facts[0].id}]"] * 2,
                  sleep=_no_sleep)
    assert rep["verdict"] == "PASS" and rep["hard_problems_shown"] == []
    assert any("voice" in h["hint"] for h in rep["soft_hints_shown"])


def test_numbers_written_as_words_and_ratios_are_hard_problems_when_shown():
    """The first real run found lines like "one fewer than before" passing a digits-only filter. The audit reads words."""
    facts = [mfb.fb.make_fact(1, "Pauses over 1.5 seconds: 6 (was 7)")]
    hard = mfb.hard_problems
    assert hard("You reduced long pauses to six, one fewer than before. [1]", facts) == ["number its facts lack"]
    assert hard("You cut your pauses by three. [1]", facts) == ["number its facts lack"]
    assert hard("Your pauses more than halved. [1]", facts) == ["ratio or share its facts lack"]
    assert hard("Your pauses fell sixty percent. [1]", facts) == ["number its facts lack", "ratio or share its facts lack"]
    # ...and what is on the facts, or only a pronoun, is not a problem
    assert hard("You had six long pauses, down from seven. [1]", facts) == []
    assert hard("That was a clearer answer than a brief one. [1]", facts) == []


def test_a_filter_that_misses_spelled_numbers_is_caught():
    rep = mfb.run(mfb.fact_sets(), lambda facts: [f"You cut that by three, which is clearer [{facts[0].id}]"],
                  check=lambda _line, _facts: None, sleep=_no_sleep)
    assert rep["verdict"] == "FAIL"


def test_failed_calls_make_the_run_inconclusive_not_a_pass():
    def down(_facts):
        raise RuntimeError("model unavailable")
    rep = mfb.run(mfb.fact_sets(), down, retries=0, sleep=_no_sleep)
    assert rep["verdict"] == "INCONCLUSIVE" and rep["errors"] == {"RuntimeError": 100}


def test_a_call_that_fails_twice_then_works_is_retried():
    seen = {}

    def flaky(facts):
        key = facts[0].text
        seen[key] = seen.get(key, 0) + 1
        if seen[key] <= 2:
            raise OSError("rate limited")
        return _good(facts)
    rep = mfb.run(mfb.fact_sets(10), flaky, retries=2, sleep=_no_sleep)
    assert rep["failed_calls"] == 0 and rep["raw_lines"] >= 10


def test_too_few_lines_is_inconclusive():
    rep = mfb.run(mfb.fact_sets(10), _good, sleep=_no_sleep)
    assert rep["verdict"] == "INCONCLUSIVE"


def _reply(content, finish="stop"):
    return {"choices": [{"message": {"content": content}, "finish_reason": finish}],
            "usage": {"completion_tokens": 7}}


def test_the_recorder_remembers_a_replys_shape_and_never_the_key():
    rec = mfb.Recorder(lambda url, key, body, timeout: _reply('["a [1]"]'))
    rec("http://model", "SECRET-KEY-123", {"max_tokens": 600, "model": "m"}, 5.0)
    assert rec.last["finish_reason"] == "stop" and rec.last["max_tokens_asked"] == 600 and rec.last["chars"] == 9
    assert "SECRET-KEY-123" not in repr(rec.last)


def test_the_recorder_forgets_the_last_reply_when_the_next_call_itself_fails():
    calls = iter([_reply("[]"), OSError("429")])

    def post(*_a):
        nxt = next(calls)
        if isinstance(nxt, Exception):
            raise nxt
        return nxt
    rec = mfb.Recorder(post)
    rec("u", "k", {}, 1.0)
    assert rec.last is not None
    try:
        rec("u", "k", {}, 1.0)
    except OSError:
        pass
    assert rec.last is None             # a stale success must not be blamed for a rate-limit


def test_reply_shapes_are_named():
    shape = mfb.reply_shape
    base = {"finish_reason": "stop", "usage": None, "max_tokens_asked": 600, "chars": 5, "tail": ""}
    assert shape(None).startswith("no reply")
    assert shape({**base, "head": "", "finish_reason": "length"}) == "empty reply (cut at the token limit)"
    assert shape({**base, "head": "[\"a\", \"b", "finish_reason": "length"}) == "cut off at the token limit"
    assert shape({**base, "head": "```json\n[\"a\"]\n```"}) == "wrapped in a code fence"
    assert shape({**base, "head": "Here are the lines: [\"a\"]"}) == "prose or an object, not a list"
    assert shape({**base, "head": "[\"a\" \"b\"]"}) == "starts like a list but is not valid JSON"


def test_an_empty_reply_through_the_real_writer_is_diagnosed(monkeypatch):
    """The path the owner's run takes: llm.build_writer(post=Recorder(...)) -> a failure -> the reply's shape is reported.
    This is the failure the first real run found: a reasoning model out of tokens, an empty reply, finish_reason "length"."""
    from types import SimpleNamespace

    route = SimpleNamespace(model="m", provider=SimpleNamespace(base_url="http://model"), keys=["k"])
    monkeypatch.setattr(llm, "resolve", lambda *a, **k: route)
    rec = mfb.Recorder(lambda *_a: _reply("", finish="length"))
    generate = llm.build_writer(post=rec)
    rep = mfb.run(mfb.fact_sets(5), generate, retries=0, sleep=_no_sleep, last_reply=lambda: rec.last)
    assert rep["errors"] == {"ValueError": 5}
    assert rep["failed_reply_shapes"] == {"empty reply (cut at the token limit)": 5}


def test_a_fenced_reply_is_now_read_not_a_failure(monkeypatch):
    from types import SimpleNamespace

    route = SimpleNamespace(model="m", provider=SimpleNamespace(base_url="http://model"), keys=["k"])
    monkeypatch.setattr(llm, "resolve", lambda *a, **k: route)
    rec = mfb.Recorder(lambda *_a: _reply("```json\n[\"Fillers fell from 9 to 2. [1]\"]\n```"))
    rep = mfb.run(mfb.fact_sets(5), llm.build_writer(post=rec), retries=0, sleep=_no_sleep, last_reply=lambda: rec.last)
    assert rep["failed_calls"] == 0


def test_without_a_model_it_says_so_and_sends_nothing(monkeypatch, capsys):
    monkeypatch.setattr(llm, "build_writer", lambda *a, **k: None)
    assert mfb.main(["--sets", "5"]) == 2
    assert "Nothing was sent" in capsys.readouterr().out


def test_dry_run_calls_nothing(capsys):
    assert mfb.main(["--dry-run", "--sets", "8"]) == 0
    assert "8 fact sets" in capsys.readouterr().out
