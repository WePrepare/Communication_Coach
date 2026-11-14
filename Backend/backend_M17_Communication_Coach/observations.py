"""What M17 WOULD tell M04 — built, tested, and NOT sent. M17 is private until the owner connects the skill graph
(decision 2026-11-12), so nothing here calls out and no outbox table exists.

Rules it holds so connecting later is a switch, not a rewrite (guide FR-17.15 / AC-17.4):
  * domain ``communication`` ONLY, and only the concepts in ``concepts.py``; anything else raises;
  * nothing is built without the student's practice consent;
  * ``response_model: none`` and the transcript turn as evidence, never a score.
PROVISIONAL: the field names are the guide's wording, not M04's endpoint contract — confirm against M04 when connecting.
"""
from __future__ import annotations

from .concepts import COMMUNICATION_CONCEPTS
from .profile import Profile


def build_observations(candidate_id: str, profile: Profile, *, practice_consent: bool) -> list[dict]:
    if not practice_consent:
        return []
    out = []
    for st in profile.states:
        if st.state == "untested":                       # nothing missing is ever reported as a weakness
            continue
        if st.state == "seen":                           # presence evidence only; M04's state vocabulary is unconfirmed
            continue
        if st.concept not in COMMUNICATION_CONCEPTS:
            raise ValueError(f"{st.concept!r} is not a communication concept; M17 never touches another domain")
        out.append({"candidate_id": candidate_id, "domain": "communication", "concept": f"concept:{st.concept}",
                    "state": st.state, "evidence_count": st.evidence_count, "response_model": "none",
                    "disposition": "coaching"})
    return out
