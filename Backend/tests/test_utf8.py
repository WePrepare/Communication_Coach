"""The probe data is UTF-8. Windows reads a file as cp1252 unless told otherwise (FINDINGS M7)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import measure_fillers as mf  # noqa: E402


def test_the_filler_probe_loads_whatever_the_machines_default_encoding(tmp_path):
    # "č" is the bytes C4 8D, and cp1252 has no character at 8D.
    row = {"kind": "fillers", "text": "um, Dvořáček"}
    for name in ("probe.json", "confirm.json"):
        (tmp_path / name).write_text(json.dumps([row], ensure_ascii=False), encoding="utf-8")
    assert mf.load(tmp_path) == [row, row]
