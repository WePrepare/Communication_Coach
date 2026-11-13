"""Where M17 keeps things. Every path and port can be overridden from the environment; nothing here is a secret."""
import os
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parent

#: PORTS.txt: M17 is API 8117, web 5217. Formula 8100+n / 5200+n; never hard-coded elsewhere.
PORT = int(os.getenv("BACKEND_PORT", "8117"))
DATABASE_URL = os.getenv("M17_DATABASE_URL", f"sqlite:///{(BACKEND / 'dev.db').as_posix()}")
MODULE_JSON = ROOT / "module.json"
#: "none" keeps no audio (the default: retention is undecided). A real store (S3 or similar) plugs into audio_store.
AUDIO_STORE = os.getenv("M17_AUDIO_STORE", "none")
#: Which upstream adapters to use: "fixture" (canned, no network; the default) or "live" (real HTTP to M13).
UPSTREAMS = os.getenv("M17_UPSTREAMS", "fixture")
#: Kept under the 5 s timeline target (AC-17.10): the key-point lane is optional, so a slow M13 is not worth waiting for.
UPSTREAM_TIMEOUT_S = float(os.getenv("M17_UPSTREAM_TIMEOUT", "2"))
ORIGINS = ["http://localhost:5217", "http://127.0.0.1:5217", "http://localhost:5173"]
