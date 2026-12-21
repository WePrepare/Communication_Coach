"""What a round can be made of: the bank in ``round_bank.py``, plus drafts a person has approved.

New items are written as drafts (``bank_drafts.py``) and are never picked until their id is in
``bank_approved.APPROVED``. The review file (``plan_in_depth/bank_review.md``, made by ``scripts/bank_review.py``)
shows each draft with its answer, the line it rests on and why, for whoever approves it. Every item, draft or not,
passes the same checks in ``tests/test_rounds.py``: the answer's line is in the passage word for word, lengths and
kinds are right, the options are distinct, and nothing judges accent.
"""
from __future__ import annotations

from . import round_bank as rb
from .bank_approved import APPROVED
from .bank_drafts import DRAFT_GRAMMAR, DRAFT_LISTENING, DRAFT_READING


def _live(drafts: tuple) -> tuple:
    return tuple(d for d in drafts if d.id in APPROVED)


READING = (*rb.READING, *_live(DRAFT_READING))
LISTENING = (*rb.LISTENING, *_live(DRAFT_LISTENING))
GRAMMAR = (*rb.GRAMMAR, *_live(DRAFT_GRAMMAR))
DRAFTS = (*DRAFT_READING, *DRAFT_LISTENING, *DRAFT_GRAMMAR)
#: Every item ever used or written, drafts included, so any round can always be shown as it was.
BY_ID: dict[str, object] = {**rb.BY_ID, **{d.id: d for d in DRAFTS}}
