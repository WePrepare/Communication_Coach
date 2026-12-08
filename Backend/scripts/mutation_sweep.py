"""Step 13: break each guarding line on purpose and confirm a test FAILS. Always restores the file.

    .venv/bin/python scripts/mutation_sweep.py          # prints KILLED / SURVIVED per mutant
A SURVIVED line means a rule or gate whose guard no test notices: fix the test, not this list.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

B = Path(__file__).resolve().parents[1]
P = B / "backend_M17_Communication_Coach"
PY = str(B / ".venv/bin/python")

# (rule/gate, file, exact old text, replacement)
MUTANTS = [
    ("R1 marks resolve (AC-17.1)", "timeline.py", "return Mark(lane, kind, s, e, text[s:e], _t_ms(words, s), label)", "return Mark(lane, kind, s, e, text[s:e + 1], _t_ms(words, s), label)"),
    ("R1 alignment keeps order", "align.py", "cursor = m.end()", "cursor = 0"),
    ("R1 M13 offsets only on identical text", "m13.py", 'a.get("checksum") == mine and a.get("text") == text', "True"),
    ("R1 M13 quote must match the offsets", "m13.py", "or normalise_quote(text[s:e]) != normalise_quote(sp_.get(\"quote\", \"\"))", ""),
    ("R1 M13 unverified spans dropped", "m13.py", "if (not sp_.get(\"verified\")", "if (False"),
    ("R2 typed -> null (AC-17.2)", "measures.py", 'out[name] = _missing(name, unit, "Typed answer: not measured.")', "out[name] = _m(name, 0, unit)"),
    ("R2 recogniser-deleted fillers -> null", "measures.py", "if not turn.fillers_reliable:", "if False:"),
    ("R2 no words -> rate None not 0", "speech_shim.py", "return 100.0 * count / word_count if word_count else None", "return 100.0 * count / word_count if word_count else 0.0"),
    ("R2 short duration -> no pace", "speech_shim.py", "if duration_ms <= min_ms if strictly_over else duration_ms < min_ms:", "if False:"),
    ("R2 compare: missing side not compared", "compare.py", "if bv is None or av is None:", "if False:"),
    ("profile: platform norm finds a consistent habit", "profile.py", "gap = max(gap, (mean(vals) - NORMS[measure]) / scale)", "pass"),
    ("R2 profile: under 3 answers claims nothing", "profile.py", "if len(spoken) < MIN_SPOKEN_ANSWERS:\n        return Profile(", "if False:\n        return Profile("),
    ("R3 every upstream optional (module.json)", "../../module.json", '"health_path": "/health",\n      "required": false\n    },\n    {\n      "module": "M06"', '"health_path": "/health",\n      "required": true\n    },\n    {\n      "module": "M06"'),
    ("R3 M13 down narrows, never raises", "upstreams.py", "except Exception as exc:  # noqa: BLE001 - an absent module narrows the answer, it does not stop it", "except ZeroDivisionError as exc:"),
    ("R4 accent cut", "feedback.py", "if ACCENT.search(line):", "if False:"),
    ("R4 foreign number cut", "feedback.py", "if any(n not in allowed", "if False and any(n not in allowed"),
    ("R4 no-citation cut", "feedback.py", "if not cited or any(c not in by_id for c in cited):", "if False:"),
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
    ("AC-17.4 communication concepts only", "observations.py", "if st.concept not in COMMUNICATION_CONCEPTS:", "if False:"),
    ("AC-17.4 consent first", "observations.py", "if not practice_consent:", "if False:"),
    ("AC-17.4 untested never reported", "observations.py", 'if st.state == "untested":', "if False:"),
]


def run_tests() -> str:
    r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"], cwd=B, capture_output=True, text=True)
    return "SURVIVED" if r.returncode == 0 else "KILLED"


def main() -> int:
    if run_tests() != "SURVIVED":
        print("the unmutated suite is not green; fix that first")
        return 2
    survived = []
    for label, rel, old, new in MUTANTS:
        path = (P / rel).resolve()
        original = path.read_text(encoding="utf-8")
        if original.count(old) != 1:
            print(f"BAD MUTANT (pattern matches {original.count(old)}x): {label}")
            survived.append(label)
            continue
        path.write_text(original.replace(old, new), encoding="utf-8")
        try:
            verdict = run_tests()
        finally:
            path.write_text(original, encoding="utf-8")
        print(f"{verdict:9} {label}")
        if verdict == "SURVIVED":
            survived.append(label)
    print(f"\n{len(MUTANTS) - len(survived)} of {len(MUTANTS)} mutants killed")
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main())
