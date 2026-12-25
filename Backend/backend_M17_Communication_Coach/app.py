"""M17 — Communication Coach, on its reserved port 8117 (PORTS.txt).

    .venv/bin/python -m uvicorn backend_M17_Communication_Coach.app:app --port 8117
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from ai_core import capacity
from ai_core.modules_meta import ModuleStatus, module_status
from ai_core.signed_identity import install_from_env
from ai_core.student_keys import ActingStudentMiddleware
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import config, db
from .audio_store import get_audio_store
from .router import router

MODULE_ID = "M17"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # With IDENTITY_SECRET set (the shell's), only the shell's signed X-Identity names
    # a caller; X-Role and X-Candidate-Id no longer do (FINDINGS B2). A deployment sets
    # AI_REQUIRE_SIGNED_IDENTITY=1 so a missing secret stops the boot, here, loudly.
    install_from_env()
    capacity.install()  # how many requests can wait at once
    db.init()
    yield


app = FastAPI(title="M17 — Communication Coach", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.ORIGINS, allow_methods=["*"], allow_headers=["*"])
#: A student's request is their work: the sentence after a drill uses their own Groq key when they saved one
#: (`ai_core.student_keys`), as in every other module.
app.add_middleware(ActingStudentMiddleware)
app.include_router(router)


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {
        "status": "ok",
        "module": MODULE_ID,
        "upstreams": config.UPSTREAMS,
        "audio_store": type(get_audio_store()).__name__,
    }


@app.get("/v1/deps", tags=["meta"])
def deps() -> list:
    """What M17 degrades without (the platform's shape)."""
    from .upstreams import registry

    return registry().statuses() if config.MODULE_JSON.exists() else []


@app.get("/status", response_model=ModuleStatus, tags=["meta"])
def status() -> ModuleStatus:
    return module_status(MODULE_ID)
