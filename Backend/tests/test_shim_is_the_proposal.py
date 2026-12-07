"""The vendored shim must be byte-for-byte the proposal (below its header), so M17 never counts differently
from what is proposed to Platform_Core."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_shim_matches_proposed_core_speech():
    shim = (ROOT / "Backend/backend_M17_Communication_Coach/speech_shim.py").read_text(encoding="utf-8")
    proposal = (ROOT / "_proposed_core/ai_core/speech.py").read_text(encoding="utf-8")
    assert shim.endswith(proposal) and shim.startswith("# TEMPORARY VENDORED COPY")
