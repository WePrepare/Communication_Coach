"""The feedback model's replies (`llm.build_writer`). Found by the first real-model audit (2026-12-13): about 1 reply in 6
from a reasoning model (`openai/gpt-oss-120b`) came back EMPTY with finish_reason "length", because its 600-token cap was
spent thinking. The app then silently fell back to numbers only. Replies are fake here: no socket, no key."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from backend_M17_Communication_Coach import llm
from backend_M17_Communication_Coach.feedback import make_fact, write_feedback

FACTS = [make_fact(1, "Fillers: 2 (was 9)")]
LINE = "Your fillers fell from 9 to 2. [1]"


def _writer(monkeypatch, reply, finish="stop", seen=None):
    route = SimpleNamespace(model="m", provider=SimpleNamespace(base_url="http://model"), keys=["k"])
    monkeypatch.setattr(llm, "resolve", lambda *a, **k: route)

    def post(_url, _key, body, _timeout):
        if seen is not None:
            seen.append(body)
        return {"choices": [{"message": {"content": reply}, "finish_reason": finish}]}
    return llm.build_writer(post)


def test_the_token_cap_leaves_room_for_a_reasoning_model_to_think_and_still_answer(monkeypatch):
    seen: list[dict] = []
    _writer(monkeypatch, f'["{LINE}"]', seen=seen)(FACTS)
    assert seen[0]["max_tokens"] >= 2000


def test_a_plain_json_list_is_read(monkeypatch):
    assert _writer(monkeypatch, f'["{LINE}"]')(FACTS) == [LINE]


def test_a_reply_without_a_finish_reason_is_read_as_before(monkeypatch):
    """Older fake replies, and some providers, carry no finish_reason at all."""
    route = SimpleNamespace(model="m", provider=SimpleNamespace(base_url="http://model"), keys=["k"])
    monkeypatch.setattr(llm, "resolve", lambda *a, **k: route)
    gen = llm.build_writer(lambda *_a: {"choices": [{"message": {"content": f'["{LINE}"]'}}]})
    assert gen(FACTS) == [LINE]


def test_json_wrapped_in_a_code_fence_is_read(monkeypatch):
    assert _writer(monkeypatch, f'```json\n["{LINE}"]\n```')(FACTS) == [LINE]


def test_a_list_inside_a_sentence_is_read(monkeypatch):
    assert _writer(monkeypatch, f'Here you go: ["{LINE}"] Hope that helps.')(FACTS) == [LINE]


def test_an_empty_reply_is_a_failure_that_falls_back_to_numbers(monkeypatch):
    gen = _writer(monkeypatch, "", finish="length")
    with pytest.raises(ValueError, match="length"):
        gen(FACTS)
    assert write_feedback(FACTS, gen) == write_feedback(FACTS)          # the student still gets the numbers


def test_a_reply_cut_off_mid_list_is_a_failure_not_a_partial_list(monkeypatch):
    gen = _writer(monkeypatch, f'["{LINE}", "Your pau', finish="length")
    with pytest.raises(ValueError, match="length"):
        gen(FACTS)


def test_a_reply_with_no_content_at_all_is_a_failure(monkeypatch):
    with pytest.raises(ValueError):
        _writer(monkeypatch, None)(FACTS)


def test_an_object_instead_of_a_list_gives_no_lines(monkeypatch):
    assert _writer(monkeypatch, '{"lines": []}')(FACTS) == []


def test_the_failure_message_never_carries_the_replys_text(monkeypatch):
    with pytest.raises(ValueError) as err:
        _writer(monkeypatch, "SECRET-STUDENT-WORDS", finish="stop")(FACTS)
    assert "SECRET-STUDENT-WORDS" not in str(err.value)
