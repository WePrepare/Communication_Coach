"""The person a student talks with in a communication round: a conversation, never a judge.

The partner is a model on the STUDENT'S own key (``ai_core.student_keys``), as every model call made for one student
is. It only talks; nothing it says is read back as a measure (rule 4). What is measured about the conversation is
counted in code from the student's own lines (rounds.py).

Every line is checked in code before it is said. A line that comments on the student's English, accent, grammar or
fluency, or talks about tests, scores or feedback, is replaced with a fixed one, and so is any line when there is no
model: the partner then asks the topic's own questions in order, and the round says so.
"""
from __future__ import annotations

import logging
import re
import urllib.error
from collections.abc import Callable, Sequence

from ai_core import student_keys
from ai_core.models import resolve

from .llm import _post
from .round_bank import GENERIC_FOLLOW_UPS, Partner, Topic

log = logging.getLogger(__name__)

#: A reasoning model thinks before it writes (llm.MAX_TOKENS): headroom, not a target.
MAX_TOKENS = 1500
MAX_WORDS = 55
TIMEOUT_S = 20.0

SYSTEM = (
    "You are {name}, having a relaxed one-to-one chat with a college student in India about {topic}. Talk like a "
    "real person over chai: one to three short sentences, react to what they just said, sometimes share a small "
    "opinion or experience of your own, and ask at most one question at a time. Use simple, friendly Indian English. "
    "Never correct, grade or comment on their English, grammar, accent, pronunciation or fluency. Never mention "
    "interviews, tests, scores or feedback. If they ask you something, answer it briefly before you ask anything. "
    "No lists, emojis, or stage directions. Reply with only the words you say."
)
#: What the partner may never say: the conversation is not a test, and nothing about how someone speaks is judged.
_JUDGING = re.compile(
    r"\b(?:accent|pronunciation|pronounce|grammar|grammatical|fluency|fluent|your english|vocabulary|score|scored|"
    r"rating|marks?|feedback|interview|test|assessment|evaluate|evaluation)\b", re.IGNORECASE)
_SPEAKER = re.compile(r"^\s*[A-Z][a-z]+\s*:\s*")
_SENTENCE = re.compile(r"[^.!?]+[.!?]*")

CLOSING = "I've really enjoyed this. Thanks for chatting with me about {topic}!"
NO_MODEL = ("Your partner is asking set questions this time, because no model is available. Add your own key in "
            "Settings for a partner who answers what you say.")


def scripted(topic: Topic, replies_so_far: int) -> str:
    """The topic's own questions first, then general ones; never the same line twice in a round."""
    lines = (*topic.follow_ups, *GENERIC_FOLLOW_UPS)
    return lines[min(max(replies_so_far - 1, 0), len(lines) - 1)]


def clean(text: str) -> str | None:
    """The line as it will be said, or None when it may not be said at all."""
    line = _SPEAKER.sub("", (text or "").strip()).strip().strip('"\u201c\u201d').strip()
    line = re.sub(r"\s+", " ", re.sub(r"[*_#>`]", "", line)).strip()
    if not line or _JUDGING.search(line):
        return None
    kept, count = [], 0
    for m in _SENTENCE.finditer(line):
        piece = m.group().strip()
        n = len(piece.split())
        if kept and count + n > MAX_WORDS:
            break
        kept.append(piece)
        count += n
    return " ".join(kept) if kept else None


def _reply_text(got: dict) -> str:
    choice = got["choices"][0]
    content = choice["message"].get("content")
    if not (content or "").strip():
        raise ValueError(f"empty reply (finish_reason={choice.get('finish_reason')!r})")
    return str(content)


def next_line(history: Sequence[tuple[str, str]], topic: Topic, partner: Partner, candidate_id: str,
              replies_so_far: int, post: Callable[..., dict] = _post) -> tuple[str, str]:
    """(line, by): what the partner says next, and whether a model ("model") or the bank ("script") wrote it.

    ``history`` is [(speaker, text), ...] with speaker "partner" or "student", oldest first."""
    with student_keys.acting_for(candidate_id):
        route = resolve("generation", job_env="M17_MODEL_PARTNER")      # never raises
        if not route:
            return scripted(topic, replies_so_far), "script"
        messages = [{"role": "system", "content": SYSTEM.format(name=partner.name, topic=topic.name)}]
        messages += [{"role": "assistant" if who == "partner" else "user", "content": text} for who, text in history]
        body = {"model": route.model, "temperature": 0.8, "max_tokens": MAX_TOKENS, "messages": messages}
        key = route.keys[0]
        try:
            line = clean(_reply_text(post(f"{route.provider.base_url}/chat/completions", key, body, TIMEOUT_S)))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:300]
            student_keys.note_refusal(exc.code, detail, key)                # Settings tells them if their day is used up
            log.info("M17 partner fell back to a set question: HTTP %s", exc.code)
            line = None
        except Exception as exc:  # noqa: BLE001 - every failure falls back to a set question
            log.info("M17 partner fell back to a set question: %s", type(exc).__name__)
            line = None
    return (line, "model") if line else (scripted(topic, replies_so_far), "script")


def model_available(candidate_id: str) -> bool:
    with student_keys.acting_for(candidate_id):
        return bool(resolve("generation", job_env="M17_MODEL_PARTNER"))
