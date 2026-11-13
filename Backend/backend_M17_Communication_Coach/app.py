"""M17 — Communication Coach, on its reserved port 8117 (PORTS.txt).

    .venv/bin/python -m uvicorn backend_M17_Communication_Coach.app:app --port 8117
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from ai_core.modules_meta import ModuleStatus, module_status
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import config, db
from .audio_store import get_audio_store
from .router import router

MODULE_ID = "M17"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init()
    yield


app = FastAPI(title="M17 — Communication Coach", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.ORIGINS, allow_methods=["*"], allow_headers=["*"])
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
