#!/usr/bin/env bash
# API on :8117 (BACKEND_PORT overrides). First time: see CLAUDE.md section F for setup.
cd "$(dirname "$0")/Backend" && exec .venv/bin/python -m uvicorn backend_M17_Communication_Coach.app:app --port "${BACKEND_PORT:-8117}"
