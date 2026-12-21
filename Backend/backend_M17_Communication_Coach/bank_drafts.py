"""Drafts for the round bank, gathered from ``drafts/``. None reaches a student until its id is in
``bank_approved.APPROVED``.

Same shapes and rules as ``round_bank.py``: reading at the level of a placement or CAT verbal section a step simpler;
grammar at placement level, leaving out anything where usage is divided or that would mark Indian English usage wrong.
"""
from __future__ import annotations

import importlib
import pkgutil

from . import drafts


def _gather(prefix: str) -> tuple:
    found: list = []
    for info in sorted(pkgutil.iter_modules(drafts.__path__), key=lambda m: m.name):
        if info.name.startswith(prefix):
            found.extend(importlib.import_module(f"{drafts.__name__}.{info.name}").ITEMS)
    return tuple(found)


DRAFT_READING: tuple = _gather("reading_")
DRAFT_LISTENING: tuple = _gather("listening_")
DRAFT_GRAMMAR: tuple = _gather("grammar_")
