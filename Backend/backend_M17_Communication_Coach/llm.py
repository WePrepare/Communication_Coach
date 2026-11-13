"""The feedback phrasing model (rule 4): a model only SAYS numbered facts; ``feedback.check_line`` cuts what it gets wrong.

``build_writer()`` returns ``generate(facts) -> list[str]``, or None when there is no usable model — then feedback is
numbers only. Every failure inside ``generate`` raises, and ``feedback.write_feedback`` falls back; nothing here is trusted."""
from __future__ import annotations

import json
import urllib.request
from collections.abc import Callable

from ai_core.models import USER_AGENT, resolve

from .feedback import Fact

SYSTEM = ("You phrase feedback about how a student SPOKE an answer. You are given numbered facts, already counted. "
          "Write one short, kind, concrete sentence per fact you use, ending with the fact's marker like [1]. "
          "Use only numbers that appear in the fact you cite. Never mention accent, pronunciation or how someone sounds. "
          "Never praise without saying what was good. Reply with a JSON list of strings.")


def _post(url: str, key: str, body: dict, timeout: float) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def build_writer(post: Callable[..., dict] = _post) -> Callable[[list[Fact]], list[str]] | None:
    route = resolve("generation", job_env="M17_MODEL_FEEDBACK")   # never raises
    if not route:
        return None

    def generate(facts: list[Fact]) -> list[str]:
        body = {"model": route.model, "temperature": 0.3, "max_tokens": 600,
                "messages": [{"role": "system", "content": SYSTEM},
                             {"role": "user", "content": "\n".join(f"[{f.id}] {f.text}" for f in facts)}]}
        got = post(f"{route.provider.base_url}/chat/completions", route.keys[0], body, 30.0)
        lines = json.loads(got["choices"][0]["message"]["content"])
        return [str(x) for x in lines] if isinstance(lines, list) else []

    return generate
