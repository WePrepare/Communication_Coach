"""`scripts/measure_feedback.py` (AC-17.5 on real model lines): tested here with fake models, so no socket and no key.
What matters most: the audit catches a line the FILTER let through (test_a_broken_filter_is_caught)."""
from __future__ import annotations

import io
import json
import re
import sys
import urllib.error
from pathlib import Path
from types import SimpleNamespace

import pytest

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


class _Limited(Exception):
    """What a provider's HTTP 429 looks like to the retry loop: a status and the response headers."""

    def __init__(self, retry_after):
        super().__init__("rate limited")
        self.code, self.headers = 429, {"Retry-After": retry_after}


def _limited_once_then(good, retry_after):
    state = {"n": 0}

    def generate(facts):
        state["n"] += 1
        if state["n"] == 1:
            raise _Limited(retry_after)
        return good(facts)
    return generate


def test_a_retry_after_hint_is_waited_not_the_default_backoff():
    waits: list[float] = []
    rep = mfb.run(mfb.fact_sets(1), _limited_once_then(_good, "7"), retries=2, sleep=waits.append)
    assert rep["failed_calls"] == 0 and waits == [7.0]


def test_a_retry_after_that_is_not_a_number_falls_back_to_the_default_wait():
    waits: list[float] = []
    mfb.run(mfb.fact_sets(1), _limited_once_then(_good, "Wed, 21 Oct 2026 07:28:00 GMT"), retries=2, sleep=waits.append)
    assert waits == [2.0]


def test_a_wait_longer_than_the_cap_is_not_waited_for_and_not_hammered():
    """A daily quota says "try again in an hour": retrying three times in a minute only burns calls."""
    waits: list[float] = []
    calls = {"n": 0}

    def daily(_facts):
        calls["n"] += 1
        raise _Limited("3600")
    rep = mfb.run(mfb.fact_sets(3), daily, retries=2, sleep=waits.append)
    assert calls["n"] == 3 and waits == []                      # one call per set, no waiting
    assert rep["failed_calls"] == 3 and rep["errors"] == {"_Limited 429": 3}


def test_the_recorder_names_a_429s_kind_and_never_keeps_the_providers_message():
    body = b'{"error":{"message":"Rate limit reached in organization org_SECRET123 on tokens per day (TPD): Limit 1"}}'

    def post(*_a):
        raise urllib.error.HTTPError("http://model", 429, "Too Many Requests", {"Retry-After": "420"}, io.BytesIO(body))
    rec = mfb.Recorder(post)
    with pytest.raises(urllib.error.HTTPError):
        rec("http://model", "SECRET-KEY-123", {}, 1.0)
    assert rec.last is None
    assert rec.last_error == {"status": 429, "retry_after_s": 420.0, "limit": "per-day"}
    assert "SECRET123" not in repr(rec.last_error) and "SECRET-KEY" not in repr(rec.last_error)


@pytest.mark.parametrize("message, kind", [
    ("requests per minute (RPM): Limit 30", "per-minute"), ("tokens per minute (TPM)", "per-minute"),
    ("requests per day (RPD): Limit 1000", "per-day"), ("You have hit the daily limit", "per-day"),
    ("Too many requests", "unknown"), ("", "unknown")])
def test_a_429s_message_is_read_for_its_kind(message, kind):
    assert mfb._limit_kind(message) == kind


def test_a_failure_that_is_not_an_http_status_has_no_detail_and_a_non_429_has_no_kind():
    def boom(*_a):
        raise OSError("connection reset")
    rec = mfb.Recorder(boom)
    with pytest.raises(OSError):
        rec("u", "k", {}, 1.0)
    assert rec.last_error is None

    def server_error(*_a):
        raise urllib.error.HTTPError("http://model", 503, "Unavailable", {}, io.BytesIO(b"per day"))
    rec = mfb.Recorder(server_error)
    with pytest.raises(urllib.error.HTTPError):
        rec("u", "k", {}, 1.0)
    assert rec.last_error == {"status": 503, "retry_after_s": None, "limit": None}


def test_rate_limits_are_counted_by_kind_and_a_daily_one_is_said_plainly():
    def down(_facts):
        raise _Limited("3600")
    detail = {"status": 429, "retry_after_s": 3600.0, "limit": "per-day"}
    rep = mfb.run(mfb.fact_sets(3), down, retries=0, sleep=_no_sleep, last_error=lambda: detail)
    assert rep["rate_limits"] == {"per-day": 3}
    assert all(r["error_detail"] == detail for r in rep["records"])
    text = mfb.summary(rep, "m")
    assert "per-day" in text and "daily" in text

    def broken(_facts):
        raise RuntimeError("model unavailable")
    plain = mfb.run(mfb.fact_sets(3), broken, retries=0, sleep=_no_sleep)
    assert plain["rate_limits"] == {} and "daily" not in mfb.summary(plain, "m")


SETS = mfb.fact_sets()
BAD = {tuple(f.text for f in SETS[i - 1]) for i in (2, 4, 6)}          # three distinct edge-case sets


def _fails_on_bad(facts):
    if tuple(f.text for f in facts) in BAD:
        raise OSError("HTTP 429")
    return _good(facts)


def test_retry_failed_asks_only_the_failed_sets_and_merges_them_into_the_earlier_run():
    first = mfb.run(SETS, _fails_on_bad, retries=0, sleep=_no_sleep)
    assert first["failed_calls"] == 3
    asked: list[tuple] = []

    def good(facts):
        asked.append(tuple(f.text for f in facts))
        return _good(facts)
    merged = mfb.retry_failed(first, good, retries=0, sleep=_no_sleep)
    assert set(asked) == BAD and len(asked) == 3                   # 3 calls, not 100
    assert [r["set"] for r in merged["records"]] == list(range(1, 101))
    assert merged["merged"] == {"kept_from_earlier_run": 97, "re_run": 3, "still_failed": 0}
    full = mfb.run(SETS, _good, sleep=_no_sleep)                   # the same as a clean run of all 100
    for key in ("sets", "failed_calls", "raw_lines", "raw_cut", "shown_lines", "hard_problems_shown",
                "soft_hints_shown", "verdict"):
        assert merged[key] == full[key], key
    assert "merged" not in full


def test_a_set_that_fails_again_stays_failed_and_is_counted():
    first = mfb.run(SETS, _fails_on_bad, retries=0, sleep=_no_sleep)
    merged = mfb.retry_failed(first, _fails_on_bad, retries=0, sleep=_no_sleep)
    assert merged["failed_calls"] == 3 and merged["merged"]["still_failed"] == 3 and merged["merged"]["re_run"] == 3


def test_with_nothing_failed_nothing_is_asked():
    full = mfb.run(SETS, _good, sleep=_no_sleep)

    def never(_facts):
        raise AssertionError("the model was asked")
    merged = mfb.retry_failed(full, never, sleep=_no_sleep)
    assert merged["merged"] == {"kept_from_earlier_run": 100, "re_run": 0, "still_failed": 0}


def test_retry_failed_refuses_a_record_from_another_model():
    first = mfb.run(SETS, _fails_on_bad, retries=0, sleep=_no_sleep) | {"model": "model-a"}
    with pytest.raises(ValueError, match="model"):
        mfb.retry_failed(first, _good, model="model-b", sleep=_no_sleep)


@pytest.mark.parametrize("record", [{}, {"records": "no"}, {"records": [{"set": 1}]}, [], None])
def test_retry_failed_refuses_what_is_not_an_audit_record(record):
    with pytest.raises(ValueError, match="not an audit record"):
        mfb.retry_failed(record, _good, sleep=_no_sleep)


def test_main_retry_failed_writes_a_new_file_and_never_overwrites_the_original(tmp_path, monkeypatch, capsys):
    import ai_core.models as ai_models
    first = mfb.run(SETS, _fails_on_bad, retries=0, sleep=_no_sleep) | {"model": "test-model", "seed": 17}
    src = tmp_path / "feedback.json"
    src.write_text(json.dumps(first, ensure_ascii=False), encoding="utf-8")
    before = src.read_bytes()
    monkeypatch.setattr(llm, "build_writer", lambda *a, **k: _good)
    monkeypatch.setattr(ai_models, "resolve", lambda *a, **k: SimpleNamespace(model="test-model"))
    assert mfb.main(["--retry-failed", str(src), "--delay", "0"]) == 0
    assert src.read_bytes() == before
    merged = json.loads((tmp_path / "feedback.merged.json").read_text(encoding="utf-8"))
    assert merged["merged"]["re_run"] == 3 and merged["verdict"] == "PASS" and merged["model"] == "test-model"
    assert "3 failed" in capsys.readouterr().out


def test_main_retry_failed_dry_run_lists_the_failed_sets_and_builds_no_model(tmp_path, monkeypatch, capsys):
    first = mfb.run(SETS, _fails_on_bad, retries=0, sleep=_no_sleep)
    src = tmp_path / "feedback.json"
    src.write_text(json.dumps(first, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(llm, "build_writer", lambda *a, **k: pytest.fail("a model was built"))
    assert mfb.main(["--retry-failed", str(src), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "3 failed sets" in out and "[2, 4, 6]" in out


def test_main_retry_failed_with_a_file_that_is_not_json_says_so(tmp_path, monkeypatch, capsys):
    src = tmp_path / "notes.txt"
    src.write_text("these are not json", encoding="utf-8")
    monkeypatch.setattr(llm, "build_writer", lambda *a, **k: pytest.fail("a model was built"))
    assert mfb.main(["--retry-failed", str(src)]) == 2
    assert "is not JSON" in capsys.readouterr().out


def test_main_retry_failed_with_something_that_is_not_a_record_says_so_and_sends_nothing(tmp_path, monkeypatch, capsys):
    src = tmp_path / "other.json"
    src.write_text('{"hello": 1}', encoding="utf-8")
    monkeypatch.setattr(llm, "build_writer", lambda *a, **k: pytest.fail("a model was built"))
    assert mfb.main(["--retry-failed", str(src)]) == 2
    assert "not an audit record" in capsys.readouterr().out


def test_main_retry_failed_with_a_missing_file_says_so_and_sends_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(llm, "build_writer", lambda *a, **k: pytest.fail("a model was built"))
    assert mfb.main(["--retry-failed", str(tmp_path / "nope.json")]) == 2
    assert "nope.json" in capsys.readouterr().out


def test_without_a_model_it_says_so_and_sends_nothing(monkeypatch, capsys):
    monkeypatch.setattr(llm, "build_writer", lambda *a, **k: None)
    assert mfb.main(["--sets", "5"]) == 2
    assert "Nothing was sent" in capsys.readouterr().out


def test_dry_run_calls_nothing(capsys):
    assert mfb.main(["--dry-run", "--sets", "8"]) == 0
    assert "8 fact sets" in capsys.readouterr().out
