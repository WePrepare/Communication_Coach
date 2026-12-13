"""The feedback phrasing model (rule 4): a model only SAYS numbered facts; ``feedback.check_line`` cuts what it gets wrong.

``build_writer()`` returns ``generate(facts) -> list[str]``, or None when there is no usable model — then feedback is
numbers only. Every failure inside ``generate`` raises, and ``feedback.write_feedback`` falls back; nothing here is trusted."""
from __future__ import annotations

import json
import urllib.request
from collections.abc import Callable

from ai_core.models import USER_AGENT, resolve

from .feedback import Fact

# A reasoning model spends tokens thinking BEFORE it writes. At 600 the first real audit saw about 1 reply in 6 come back
# empty (finish_reason "length"), so the app fell back to numbers only. The cap is headroom, not a target: the reply is
# a few short sentences.
MAX_TOKENS = 2000

SYSTEM = ("You phrase feedback about how a student SPOKE an answer. You are given numbered facts, already counted. "
          "Write one short, kind, concrete sentence per fact you use, ending with the fact's marker like [1]. "
          "Use only numbers that appear in the fact you cite. Never mention accent, pronunciation or how someone sounds. "
          "Never praise without saying what was good. Reply with a JSON list of strings.")


def _post(url: str, key: str, body: dict, timeout: float) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def _json_value(content: str | None, finish: str | None) -> object:
    """The JSON in a model's reply, tolerating a code fence or a sentence around it. Raises ValueError if there is none:
    an empty or cut-off reply is a FAILURE (the caller falls back to numbers), never a silent empty list.
    Whatever this returns still passes through `feedback.check_line`, line by line: nothing here is trusted."""
    text = (content or "").strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    start, end = text.find("["), text.rfind("]")           # also reads a list inside a code fence or a sentence
    if 0 <= start < end:
        try:
            return json.loads(text[start:end + 1])
        except ValueError:
            pass
    raise ValueError(f"no JSON list in the reply (finish_reason={finish!r}, {len(text)} chars)")   # never the text itself


def build_writer(post: Callable[..., dict] = _post) -> Callable[[list[Fact]], list[str]] | None:
    route = resolve("generation", job_env="M17_MODEL_FEEDBACK")   # never raises
    if not route:
        return None

    def generate(facts: list[Fact]) -> list[str]:
        body = {"model": route.model, "temperature": 0.3, "max_tokens": MAX_TOKENS,
                "messages": [{"role": "system", "content": SYSTEM},
                             {"role": "user", "content": "\n".join(f"[{f.id}] {f.text}" for f in facts)}]}
        got = post(f"{route.provider.base_url}/chat/completions", route.keys[0], body, 30.0)
        choice = got["choices"][0]
        lines = _json_value(choice["message"].get("content"), choice.get("finish_reason"))
        return [str(x) for x in lines] if isinstance(lines, list) else []

    return generate
