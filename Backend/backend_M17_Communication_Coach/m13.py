"""M13's evidence drawer -> M17's key-point lane (FR-17.6). Read-only.

Shape is the producer's (Evaluation_Engine ``router.py`` ``read_evidence``): ``artifacts[{artifact_id, text, checksum,
intact}]`` and ``dimensions[{dimension_key, missing_key_points, spans[{quote,start,end,t_ms,artifact_id,verified}]}]``.
M13 offsets point into ITS stored artifact, so they are used only when that artifact is byte-identical to the transcript
M17 holds (sha256 match) — otherwise the lane is omitted with the reason, never drawn on the wrong words."""
from __future__ import annotations

from ai_core.evidence import normalise_quote, sha256_hex

#: M13 rubrics run 0-4 and call 3 "adequate". Only this yes/no is kept: M17 stores and serves no score (rule 5).
ADEQUATE = 3.0


def content_adequate(payload: dict) -> bool | None:
    got = [v for d in payload.get("dimensions", []) if d.get("dimension_key") != "communication"
           for v in [d.get("calibrated_score", d.get("credited_score"))] if isinstance(v, (int, float))]
    return sum(got) / len(got) >= ADEQUATE if got else None


def adapt_evidence(payload: dict | None, text: str) -> dict | None:
    """``{"key_points": [...], "missed": [...]}`` or ``{"omitted_reason": ...}``; None when M13 said nothing."""
    if not payload:
        return None
    adequate = content_adequate(payload)
    known = {} if adequate is None else {"adequate": adequate}
    mine = sha256_hex(text)
    artifact = next((a for a in payload.get("artifacts", [])
                     if a.get("intact") and a.get("checksum") == mine and a.get("text") == text), None)
    if artifact is None:
        return {"omitted_reason": "This answer was scored on a different text than the one shown, "
                                  "so its key points are not drawn on these words.", **known}
    seen, points, missed = set(), [], []
    for dim in payload.get("dimensions", []):
        missed += [m for m in dim.get("missing_key_points") or [] if m not in missed]
        for sp_ in dim.get("spans", []):
            s, e = sp_.get("start"), sp_.get("end")
            if (not sp_.get("verified") or str(sp_.get("artifact_id")) != str(artifact["artifact_id"])
                    or not isinstance(s, int) or not isinstance(e, int) or not 0 <= s < e <= len(text)
                    or normalise_quote(text[s:e]) != normalise_quote(sp_.get("quote", ""))
                    or (s, e) in seen):
                continue
            seen.add((s, e))
            points.append({"start": s, "end": e, "label": dim.get("dimension_key"), "covered": True})
    if not points:
        return {"omitted_reason": "M13 scored this answer but pinned no verified words to it.", "missed": missed, **known}
    return {"key_points": sorted(points, key=lambda p: p["start"]), "missed": missed, **known}
