"""Where a kept answer's audio lives. UNDECIDED (retention and consent rules are the owner's call), so this is only
the seam: the default keeps nothing, and an S3 (or similar) store later implements the same three methods.

M17 never needs the audio to measure an answer (it works from the transcript and word timings); audio is only for
playback from a mark (FR-17.5) when it exists and consent covers it.
"""
from __future__ import annotations

from typing import Protocol

from . import config


class AudioStore(Protocol):
    def put(self, key: str, data: bytes, *, content_type: str = "audio/wav") -> None: ...

    def get(self, key: str) -> bytes | None: ...

    def delete(self, key: str) -> None: ...


class NullAudioStore:
    """Keeps nothing. Playback is simply unavailable; every mark still resolves in text (EC-17.3)."""

    def put(self, key: str, data: bytes, *, content_type: str = "audio/wav") -> None:
        return None

    def get(self, key: str) -> bytes | None:
        return None

    def delete(self, key: str) -> None:
        return None


def get_audio_store() -> AudioStore:
    if config.AUDIO_STORE == "none":
        return NullAudioStore()
    raise RuntimeError(f"M17_AUDIO_STORE={config.AUDIO_STORE!r}: no such store is built yet (only 'none').")
