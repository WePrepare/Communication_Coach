import os
import sys
import tempfile
from pathlib import Path

_TMP = tempfile.mkdtemp(prefix="m17-tests-")
os.environ["M17_DATABASE_URL"] = f"sqlite:///{Path(_TMP, 'test.db').as_posix()}"   # before config is imported
# No student's key is fetched from M04 in a test: the platform's keys (there are none here) or nothing.
os.environ["STUDENT_KEYS"] = "off"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend_M17_Communication_Coach import speech_shim as sp  # noqa: E402
from backend_M17_Communication_Coach.models import Turn, Word  # noqa: E402


def make_turn(text, *, gaps=None, ms_per_word=400, start_ms=2000, question_end_ms=1000, **kw):
    """Spoken turn with synthetic word timings; ``gaps`` = {word_index: extra_ms_before}."""
    gaps, t, words = gaps or {}, start_ms, []
    for i, w in enumerate(sp.words(text)):
        t += gaps.get(i, 0)
        words.append(Word(w.start, w.end, t, t + ms_per_word))
        t += ms_per_word
    kw.setdefault("question_end_ms", question_end_ms)
    return Turn("M06", kw.pop("turn_id", "t1"), "c1", text, words=tuple(words), **kw)


def typed_turn(text, **kw):
    return Turn("M06", "t_typed", "c1", text, modality="typed", **kw)
