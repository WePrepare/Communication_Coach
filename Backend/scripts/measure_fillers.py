"""AC-17.6: M17's filler counter against M11's human-annotated DisfluencySpeech probe (Voice_Engine/research/fillers).

Each row has the TRUE number of filled pauses (from the corpus's own `{F uh, }` annotation) and what Whisper wrote under
a given prompt. We count um/uh in what Whisper wrote and compare. Matching is by COUNT per clip (the rows carry no
positions), so precision = min(counted, true) / counted and recall = min(counted, true) / true.

    .venv/bin/python scripts/measure_fillers.py [path/to/Voice_Engine/research/fillers]
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend_M17_Communication_Coach import speech_shim as sp  # noqa: E402

DEFAULT = Path(os.getenv("M17_SIBLINGS", Path(__file__).resolve().parents[3])) / "Voice_Engine/research/fillers"


def load(root: Path) -> list[dict]:
    rows = json.loads((root / "probe.json").read_text(encoding="utf-8")) + json.loads((root / "confirm.json").read_text(encoding="utf-8"))
    return [r for r in rows if r["kind"] in ("fillers", "none")]


def score(rows: list[dict]) -> dict:
    counted = [sp.fillers_in(r["text"]).get("um/uh", 0) for r in rows]
    true = [r["fillers_true"] for r in rows]
    tp = sum(min(c, t) for c, t in zip(counted, true, strict=True))
    n, t = sum(counted), sum(true)
    return {"clips": len(rows), "true": t, "counted": n, "true_positive": tp,
            "precision": tp / n if n else None, "recall": tp / t if t else None, "invented": n - tp}


def main(root: Path) -> None:
    rows = load(root)
    same = sum(1 for r in rows if sp.fillers_in(r["text"]).get("um/uh", 0) == r["fillers_heard"])
    print(f"M17 um/uh equals M11's own count on {same} of {len(rows)} clips")
    for prompt in ("today", "openai", "plain", "short"):
        for kind in ("fillers", "none"):
            sel = [r for r in rows if r["prompt"] == prompt and r["kind"] == kind]
            if sel:
                s = score(sel)
                p = "n/a" if s["precision"] is None else f"{s['precision']:.3f}"
                r_ = "n/a" if s["recall"] is None else f"{s['recall']:.3f}"
                print(f"{prompt:7} {kind:8} clips={s['clips']:3} true={s['true']:3} counted={s['counted']:3} precision={p} recall={r_}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
