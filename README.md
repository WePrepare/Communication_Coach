# M17 — Communication Coach

Where a student who knows the answer learns to say it. It lays each spoken answer on a timeline (words, pauses, fillers,
key points), finds the one habit that costs the student most, and gives short spoken drills for it. Everything it reports
is **counted in code** from the student's own transcript and timing; a model only phrases feedback, and only from numbered
facts. Nothing it produces is a score. It coaches one thing first and at most two more, each quoting the student,
and rebuilds a rambling story in their own words (the plan is on the `todo` branch). Spec and rules: [`CLAUDE.md`](CLAUDE.md). Status and open decisions:
[`plan_in_depth/M17_TODO.md`](plan_in_depth/M17_TODO.md).

Runs **on its own** (every other module is optional): API `:8117`, web `:5217`, route noun `coach` → `/v1/coach/...`.

## The communication round
`/coach/rounds` and `/coach/round/:id`: one sitting with five parts, about fifteen minutes.
- **Speaking**: one question that asks two things, answered out loud (or typed). It is an ordinary M17 answer: measured,
  with a timeline, and each part of the question is checked.
- **Listening**: someone from the interview cast reads a passage aloud (`@ai/core` voice and face); three questions on
  what was heard; the passage is shown only with the answers.
- **Reading**: a passage and three questions; the reading time is kept.
- **Grammar**: eight items, each showing its rule after. None marks an Indian English form wrong.
- **Conversation**: a relaxed 1-to-1 chat with the same person on an everyday topic, about six replies. The partner is a
  model on the student's own key that only talks; with no model it asks set questions and says so. Counted from the
  student's own lines: share of the talking, reply length, questions asked back, times they asked to hear it again, and
  (unless the fluency switch is on) the wait before a reply and fillers.

Every part is checked in code (`rounds.py`, `round_bank.py`, `partner.py`); each reports its own counts and nothing is
added up: no round score, level or rank. Rounds are counted per student (`GET /v1/coach/candidates/{id}/rounds`).

Also on every answer: **each part of a multi-part question** is checked by words (`parts.py`); an **opt-in grammar
check** for typed answers (`grammar.py`, Settings switch; speech is never checked); a group discussion's **floor share
and missed entries** when M14 sends them. `DELETE /v1/coach/candidate/{id}` erases everything M17 keeps about a student.

## Run it
```bash
# backend (Python 3.11+; ai-core is pinned to Platform_Core v0.43.1)
python -m venv Backend/.venv && Backend/.venv/bin/pip install -e "Backend[dev]"
./start_coach.sh                          # http://127.0.0.1:8117  (/health, /v1/deps, /docs)

# frontend (Node 22)
cd Frontend && npm install && npm run dev  # http://localhost:5217/coach
```
Send it an answer (what M06 / M20 do when a spoken turn closes — see `patches/`):
```bash
curl -X POST localhost:8117/v1/coach/turns -H 'Content-Type: application/json' \
     -H "X-Service-Secret: $(python -c 'from ai_core import service; print(service.secret())')" \
     -d '{"source_module":"M06","turn_id":"t1","candidate_id":"riya","text":"Um, a hash map ...","duration_ms":9000,"silence_ms":2600}'
```

## Check it
```bash
cd Backend && .venv/bin/python -m pytest -q && .venv/bin/python -m pytest -q -m gate && .venv/bin/python -m ruff check .
.venv/bin/python scripts/mutation_sweep.py        # breaks each guarding line, expects a test to fail
.venv/bin/python scripts/measure_fillers.py       # AC-17.6 against M11's annotated probe (needs Voice_Engine beside this repo)
cd ../Frontend && npm run typecheck && npm test && npm run build
cd ../_proposed_core && ../Backend/.venv/bin/python -m pytest -q   # the shared counters proposed for Platform_Core
```

## Layout
`Backend/backend_M17_Communication_Coach/` · `Frontend/frontend_M17_Communication_Coach/` (exports `m17Routes`) ·
`_proposed_core/` (`ai_core.speech` + migration note for M06/M20) · `patches/` (M06/M20 → M17 senders) · `module.json` · `PORTS.txt`.
