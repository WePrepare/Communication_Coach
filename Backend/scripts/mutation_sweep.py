"""Step 13: break each guarding line on purpose and confirm a test FAILS. Always restores the file.

    .venv/bin/python scripts/mutation_sweep.py              # Linux / macOS
    .venv\\Scripts\\python scripts\\mutation_sweep.py          # Windows
prints KILLED / SURVIVED per mutant. A SURVIVED line means a rule or gate whose guard no test
notices: fix the test, not this list. Each file is restored byte for byte (line endings included),
even if the sweep is interrupted. Run it on a clean tree and touch nothing in Backend/ while it runs.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

B = Path(__file__).resolve().parents[1]
P = B / "backend_M17_Communication_Coach"


def _venv_python() -> str:
    """The project venv's interpreter on either platform; the running one if there is no venv."""
    for rel in (".venv/Scripts/python.exe", ".venv/bin/python"):
        candidate = B / rel
        if candidate.exists():
            return str(candidate)
    return sys.executable


PY = _venv_python()

# (rule/gate, file, exact old text, replacement)
MUTANTS = [
    ("R1 marks resolve (AC-17.1)", "timeline.py", "return Mark(lane, kind, s, e, text[s:e], _t_ms(words, s), label, _t_end(words, s, e))", "return Mark(lane, kind, s, e, text[s:e + 1], _t_ms(words, s), label, _t_end(words, s, e))"),
    ("R1 alignment keeps order", "align.py", "cursor = m.end()", "cursor = 0"),
    ("R1 M13 offsets only on identical text", "m13.py", 'a.get("checksum") == mine and a.get("text") == text', "True"),
    ("R1 M13 quote must match the offsets", "m13.py", "or normalise_quote(text[s:e]) != normalise_quote(sp_.get(\"quote\", \"\"))", ""),
    ("R1 M13 unverified spans dropped", "m13.py", "if (not sp_.get(\"verified\")", "if (False"),
    ("R2 typed -> null (AC-17.2)", "measures.py", 'out[name] = _missing(name, unit, "Typed answer: not measured.")', "out[name] = _m(name, 0, unit)"),
    ("R2 recogniser-deleted fillers -> null", "measures.py", "if not turn.fillers_reliable:", "if False:"),
    ("R2 no words -> rate None not 0", "speech_shim.py", "return 100.0 * count / word_count if word_count else None", "return 100.0 * count / word_count if word_count else 0.0"),
    ("R2 short duration -> no pace", "speech_shim.py", "if duration_ms <= min_ms if strictly_over else duration_ms < min_ms:", "if False:"),
    ("R2 compare: missing side not compared", "compare.py", "if bv is None or av is None:", "if False:"),
    ("profile: platform norm finds a consistent habit", "leverage.py", "g = max(g, (mean(vals) - NORMS[measure]) / scale)", "pass"),
    ("R2 profile: under 3 answers claims nothing", "profile.py", "if len(spoken) < MIN_SPOKEN_ANSWERS:\n        return Profile(", "if False:\n        return Profile("),
    ("R3 every upstream optional (module.json)", "../../module.json", '"health_path": "/health",\n      "required": false\n    },\n    {\n      "module": "M06"', '"health_path": "/health",\n      "required": true\n    },\n    {\n      "module": "M06"'),
    ("R3 M13 down narrows, never raises", "upstreams.py", "except Exception as exc:  # noqa: BLE001 - an absent module narrows the answer, it does not stop it", "except ZeroDivisionError as exc:"),
    ("R4 accent cut", "feedback.py", "if ACCENT.search(line):", "if False:"),
    ("R4 foreign number cut", "feedback.py", "if any(n not in allowed", "if False and any(n not in allowed"),
    ("R4 spelled-out number cut", "feedback.py", 'if _states_number_in_words(CITE.sub("", line), allowed):', "if False:"),
    ("R4 derived quantity cut (twice, half, %)", "feedback.py", "if _DERIVED.search(text):\n        return True", "if False:\n        return True"),
    ("R4 compound numbers are read whole", "feedback.py", "return nxt in _UNITS and 0 < _UNITS[nxt] < 10 and plain", "return False"),
    ("R4 'one' counts only where something is counted", "feedback.py", "return after in _ONE_COUNTS_NEXT or (before in _ONE_BEFORE and after not in _ONE_NOT_BEFORE_NEXT)", "return True"),
    ("R4 'and' joins only after hundred", "feedback.py", 'if prev in _UNITS and 0 < _UNITS[prev] < 10:\n        return nxt == "hundred" and plain', 'if prev in _UNITS and 0 < _UNITS[prev] < 10:\n        return (nxt == "hundred" or nxt in _UNITS) and (plain or bool(_GAP_AND.match(gap)))'),
    ("R4 no-citation cut", "feedback.py", "if not cited or any(c not in by_id for c in cited):", "if False:"),
    ("model reply: token headroom for a reasoning model", "llm.py", "MAX_TOKENS = 2000", "MAX_TOKENS = 600"),
    ("model reply: a list inside a sentence is read", "llm.py", "if 0 <= start < end:", "if False:"),
    ("model reply: empty or cut-off is a failure, not []", "llm.py", 'raise ValueError(f"no JSON list in the reply (finish_reason={finish!r}, {len(text)} chars)")', "return []"),
    ("R4 model failure falls back", "feedback.py", "except Exception:  # noqa: BLE001", "except ZeroDivisionError:  # noqa: BLE001"),
    ("R5/AC-17.11 disposition is coaching", "models.py", 'DISPOSITION = "coaching"', 'DISPOSITION = "scored"'),
    ("AC-17.3 router guard", "router.py", ", dependencies=[Depends(enforce_access)])", ")"),
    ("AC-17.3 guard is not a no-op", "access.py", "    principal = principal_from_headers(dict(request.headers))\n", "    return None\n"),
    ("AC-17.3 turn owner resolved", "access.py", "return (visible(rows, principal) or rows)[0].candidate_id if rows else None", "return None"),
    ("AC-17.3 shared turn id", "router.py", "visible(turns_named(session, turn_id, source_module), principal)", "turns_named(session, turn_id, source_module)"),
    ("practice is not evidence", "coach.py", "rows = _own_turns(db, candidate_id)[::-1]               #", "rows = db.exec(select(M17Turn).where(M17Turn.candidate_id == candidate_id)).all()  #"),
    ("AC-17.3 body-scoped candidate", "router.py", "require_candidate(principal, body.candidate_id)", "pass"),
    ("service-only ingest", "router.py", '@router.post("/turns", dependencies=[Depends(require_service)], status_code=201)', '@router.post("/turns", status_code=201)'),
    ("service-only prescribe", "router.py", '@router.post("/prescriptions", dependencies=[Depends(require_service)], status_code=201)', '@router.post("/prescriptions", status_code=201)'),
    ("EC-17.10 idempotent ingest", "coach.py", "if found is not None:\n        return found, False", "if False:\n        return found, False"),
    ("EC-17.1 browser recogniser", "coach.py", 'fillers_reliable=recogniser != "browser"', "fillers_reliable=True"),
    ("EC-17.5 code-switch not a filler", "measures.py", "return [s for s in spans if not any(a <= s.start < b for a, b in skip)]", "return list(spans)"),
    ("EC-17.6 cut-off not unfinished", "measures.py", 'if turn.cut_off else _m("unfinished_ending"', 'if False else _m("unfinished_ending"'),
    ("EC-17.7 trend breaks at version", "compare.py", 'segments[-1]["version"] != version', "False"),
    ("EC-17.8 switch turns filler coaching off", "measures.py", "if turn.filler_coaching_off:", "if False:"),
    ("drill source must be the student's own", "coach.py", "if src is None:\n            raise NotAllowed(\"That answer is not one of yours", "if False:\n            raise NotAllowed(\"That answer is not one of yours"),
    ("skip only your own prescription", "coach.py", "if rx is None or rx.candidate_id != candidate_id:", "if rx is None:"),
    ("FR-17.26 shorter drill honoured", "coach.py", "limit = rx.length_s", "pass"),
    ("FR-17.23 pressure rises", "coach.py", "limit = max(20, limit - 15 * prior)", "pass"),
    ("plan: at most three items", "leverage.py", "if len(out) == 3:\n            break", "if False:\n            break"),
    ("plan: an item without evidence is dropped", "leverage.py", "if not ev:\n            continue", "if False:\n            continue"),
    ("plan: no Result ever goes first", "leverage.py", "key=lambda s: (not s.forced, -s.leverage))", "key=lambda s: -s.leverage)"),
    ("plan: short answers leave baselines", "leverage.py", "return record.spoken and (record.duration_ms is None or record.duration_ms >= MIN_MS)", "return record.spoken"),
    ("plan: plateau changes the drill", "leverage.py", "stuck = not out and plateaued(sig.signal, logged)", "stuck = False"),
    ("plan: English notice needs clear speech", "leverage.py", "mean(heard) >= ASR_CLEAR and", ""),
    ("plan: English notice needs adequate content", "leverage.py", "and all(scored)", ""),
    ("plan: rewrite rejected", "star.py", "verified = overlap >= MIN_OVERLAP", "verified = True"),
    ("plan: drift marker needs content after it", "moments.py", "return best, (risk if best is not None and best > risk else None)", "return best, risk"),
    ("plan: switch removes measures", "measures.py", "        for name in FLUENCY:\n            del out[name]", "        pass"),
    ("plan: switch removes timeline marks", "timeline.py", "if not turn.filler_coaching_off:           #", "if True:           #"),
    ("plan: switch removes concepts", "profile.py", "if not (fluency_off and c in FLUENCY_CONCEPTS))", ")"),
    ("plan: switch hides drill measures", "coach.py", "d[\"measures_read\"] = tuple(m for m in d[\"measures_read\"] if m not in FLUENCY)", "pass"),
    ("plan: switch refuses fluency drills", "coach.py", "if drill_id in FLUENCY_DRILLS and fluency_off(db, candidate_id):", "if False:"),
    ("plan: switches are the student's alone", "router.py", "if principal is None or not principal.is_self(candidate_id):", "if False:"),
    ("plan: opt-out empties coaching", "coach.py", "if base[\"coaching_off\"]:", "if False:"),
    ("plan: disputed count leaves baselines", "measures.py", "if turn.fillers_disputed:", "if False:"),
    ("plan: mostly non-English has no filler rate", "measures.py", "elif _mostly_other(turn):", "elif False:"),
    ("plan: bad mic is named as the mic", "coach.py", "meta.asr_confidence < LOW_CONFIDENCE else None,", "meta.asr_confidence < 0 else None,"),
    ("AC-17.4 communication concepts only", "observations.py", "if st.concept not in COMMUNICATION_CONCEPTS:", "if False:"),
    ("AC-17.4 consent first", "observations.py", "if not practice_consent:", "if False:"),
    ("AC-17.4 untested never reported", "observations.py", 'if st.state == "untested":', "if False:"),
    # the audit script (AC-17.5 evidence): a run that cannot survive a rate limit proves nothing about the model
    ("audit: Retry-After is waited", "../scripts/measure_feedback.py",
     "sleep(max(asked, 1.0) if asked is not None else 2.0 * (attempt + 1))", "sleep(2.0 * (attempt + 1))"),
    ("audit: a quota-sized wait is not retried", "../scripts/measure_feedback.py",
     "if asked is not None and asked > MAX_RETRY_WAIT:", "if False:"),
    ("audit: a 429's message is never kept", "../scripts/measure_feedback.py",
     '"limit": _limit_kind(body) if code == 429 else None}', '"limit": body if code == 429 else None}'),
    ("audit: only failed sets are asked again", "../scripts/measure_feedback.py",
     'if r["error"] is None:', "if False:"),
    ("audit: records from two models are not merged", "../scripts/measure_feedback.py",
     "if model and before not in (None, model):", "if False:"),
    ("audit: the earlier record is never overwritten", "../scripts/measure_feedback.py",
     'out = out or str(Path(args.retry_failed).with_suffix(".merged.json"))', "out = out or args.retry_failed"),
]


def run_tests() -> str:
    r = subprocess.run(
        [PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"],
        cwd=B, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return "SURVIVED" if r.returncode == 0 else "KILLED"


def main() -> int:
    if run_tests() != "SURVIVED":
        print("the unmutated suite is not green; fix that first")
        return 2
    survived = []
    for label, rel, old, new in MUTANTS:
        path = (P / rel).resolve()
        raw = path.read_bytes()                       # restored from these exact bytes
        text = raw.decode("utf-8")
        crlf = "\r\n" in text                         # patterns are written with \n
        text = text.replace("\r\n", "\n")
        if text.count(old) != 1:
            print(f"BAD MUTANT (pattern matches {text.count(old)}x): {label}")
            survived.append(label)
            continue
        mutated = text.replace(old, new)
        if crlf:
            mutated = mutated.replace("\n", "\r\n")
        path.write_bytes(mutated.encode("utf-8"))
        try:
            verdict = run_tests()
        finally:
            path.write_bytes(raw)
        print(f"{verdict:9} {label}")
        if verdict == "SURVIVED":
            survived.append(label)
    print(f"\n{len(MUTANTS) - len(survived)} of {len(MUTANTS)} mutants killed")
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main())
