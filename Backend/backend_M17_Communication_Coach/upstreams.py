"""What M17 reads from other modules. Every failure is ``None``, never a raise: a module that is down narrows the
answer, it does not stop it, and ``/v1/deps`` names which (rule 3).

    M11  the words of a spoken answer, when each was said, and whether the recogniser kept um/uh
    M13  the key points an answer landed, with character offsets (CONTRACTS.md §4)

Shapes are the PRODUCERS' own: M11 ``asr.ASRResult`` (``words[{word,start_ms,end_ms,confidence}]``) and M13's
``GET /v1/evaluations/{turn_id}/evidence``. ``FixtureUpstreams`` (no network) and ``LiveUpstreams`` (real HTTP).
"""
from __future__ import annotations

from typing import Any, Protocol

from ai_core.dependencies import DependencyRegistry

from . import config


class Reader(Protocol):
    def transcript(self, turn_id: str) -> dict[str, Any] | None:
        """``{"text", "words": [{"word","start_ms","end_ms","confidence"}], "fillers_reliable": bool,
        "question_end_ms": int | None, "language_spans": [[start, end], ...]}`` or None if M11 is down."""

    def evidence(self, turn_id: str, candidate_id: str) -> dict[str, Any] | None:
        """M13's evidence drawer payload for the turn (see ``m13.adapt_evidence``), or None if M13 is down / unscored."""


class FixtureUpstreams:
    """Canned, no network: what the tests and a first run use. ``down=True`` plays a module that is not answering."""

    def __init__(self, transcripts: dict[str, dict] | None = None, evidence: dict[str, dict] | None = None,
                 *, m11_down: bool = False, m13_down: bool = False) -> None:
        self._t, self._e = transcripts or {}, evidence or {}
        self._m11_down, self._m13_down = m11_down, m13_down

    def transcript(self, turn_id: str) -> dict[str, Any] | None:
        return None if self._m11_down else self._t.get(turn_id)

    def evidence(self, turn_id: str, candidate_id: str) -> dict[str, Any] | None:
        return None if self._m13_down else self._e.get(turn_id)


class LiveUpstreams:
    """Real HTTP, always on the student's behalf (their identity is forwarded so M13 decides by its own rule).

    M11 keeps no transcript after a call (checked in its code, 2026-11-12), so ``transcript`` is honestly None: the
    module that closed the turn sends the words with it. ``fetch`` is injectable so tests open no sockets."""

    def __init__(self, fetch=None, timeout_s: float = config.UPSTREAM_TIMEOUT_S) -> None:
        self._fetch, self.timeout_s = fetch or self._http, timeout_s

    def _http(self, module: str, path: str, candidate_id: str) -> Any | None:
        import json
        import logging
        import urllib.request

        from ai_core import service
        from ai_core.guard import identity_headers

        dep = registry().get(module)
        if dep is None:
            return None
        req = urllib.request.Request(f"{dep.base_url.rstrip('/')}{path}", headers={
            **identity_headers(candidate_id), **service.headers(), "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s) as r:
                return json.loads(r.read())
        except Exception as exc:  # noqa: BLE001 - an absent module narrows the answer, it does not stop it
            logging.getLogger("uvicorn.error").info("M17: %s %s unavailable: %s", module, path, exc)
            return None

    def transcript(self, turn_id: str) -> dict[str, Any] | None:
        return None

    def evidence(self, turn_id: str, candidate_id: str) -> dict[str, Any] | None:
        got = self._fetch("M13", f"/v1/evaluations/{turn_id}/evidence", candidate_id)
        return got if isinstance(got, dict) else None


_reader: Reader | None = None


def get_reader() -> Reader:
    global _reader
    if _reader is None:
        if config.UPSTREAMS == "live":
            _reader = LiveUpstreams()
        elif config.UPSTREAMS == "fixture":
            _reader = FixtureUpstreams()
        else:
            raise RuntimeError(f"M17_UPSTREAMS={config.UPSTREAMS!r}: use 'fixture' or 'live'.")
    return _reader


def set_reader(reader: Reader | None) -> None:
    """Replace what M17 reads from. For tests, and for nothing else."""
    global _reader
    _reader = reader


def registry() -> DependencyRegistry:
    return DependencyRegistry.from_manifest(config.MODULE_JSON)
