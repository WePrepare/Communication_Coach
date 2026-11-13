"""AC-17.6 against M11's annotated probe. Skipped, loudly, when the research data is not beside this repo."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import measure_fillers as mf  # noqa: E402

pytestmark = pytest.mark.skipif(not (mf.DEFAULT / "probe.json").exists(),
                                reason=f"M11 filler probe not found at {mf.DEFAULT}; AC-17.6 NOT measured")


@pytest.fixture(scope="module")
def rows():
    return mf.load(mf.DEFAULT)


def test_ac_17_6_precision_on_the_production_prompt_is_at_least_90_percent(rows):
    s = mf.score([r for r in rows if r["prompt"] == "plain" and r["kind"] == "fillers"])
    assert s["true"] >= 90 and s["precision"] >= 0.90, s          # target (proposed): precision >= 0.90


def test_ac_17_6_no_filler_is_invented_on_clips_that_have_none(rows):
    s = mf.score([r for r in rows if r["kind"] == "none"])
    assert s["clips"] >= 20 and s["counted"] == 0, s


def test_ac_17_6_recall_is_m11s_ceiling_not_ours(rows):
    """Recall is what Whisper wrote down. Counting every um/uh it DID write is exactly M11's own count, on every clip."""
    from backend_M17_Communication_Coach import speech_shim as sp
    assert all(sp.fillers_in(r["text"]).get("um/uh", 0) == r["fillers_heard"] for r in rows)
    s = mf.score([r for r in rows if r["prompt"] == "plain" and r["kind"] == "fillers"])
    assert 0.55 <= s["recall"] <= 0.80, s                         # "about two in three" (M11, 2026-10-23)
