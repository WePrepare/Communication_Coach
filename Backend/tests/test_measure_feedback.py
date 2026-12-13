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
    rep = mfb.run(mfb.fact_sets(), lambda facts: [f"You spoke twice as fast as before [{facts[0].id}]"] * 2,
                  sleep=_no_sleep)
    assert rep["verdict"] == "PASS" and rep["hard_problems_shown"] == []
    assert any("twice" in h["hint"] for h in rep["soft_hints_shown"])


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


def test_without_a_model_it_says_so_and_sends_nothing(monkeypatch, capsys):
    monkeypatch.setattr(llm, "build_writer", lambda *a, **k: None)
    assert mfb.main(["--sets", "5"]) == 2
    assert "Nothing was sent" in capsys.readouterr().out


def test_dry_run_calls_nothing(capsys):
    assert mfb.main(["--dry-run", "--sets", "8"]) == 0
    assert "8 fact sets" in capsys.readouterr().out
