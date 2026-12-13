# M17 Communication Coach — Build Guide for Claude Code

> **How to use this file.** Save it as `CLAUDE.md` in the root of the new repo
> `WePrepare/Communication_Coach` (or keep it as `plan_in_depth/M17_Communication_Coach.md` and
> put one line in `CLAUDE.md`: "Read plan_in_depth/M17_Communication_Coach.md first in every session").
> Then tell Claude Code: **"Follow M17_BUILD_GUIDE.md. Start with Step 0, then do one step at a time and stop after each for my review."**

---

## A. Instructions to Claude Code (read first, every session)

You are building **M17 — Communication Coach**, one module of the WePrepare AI Interviewer platform.
This repo holds ONE module. Work through **Section E (Build steps)** in order. After each step: run the
checks in Section F, update `plan_in_depth/M17_TODO.md`, commit, and **stop and report** before the next step.

Do not edit any other repository. If something is needed elsewhere (Platform_Core, M06, M20, M14, the shell),
write it as an "ask" in `plan_in_depth/M17_TODO.md` §7 and, where the plan says so, as a diff file in `./patches/`.

If this file conflicts with code you read in a sibling repo, **stop and ask**; do not guess.
Section **D9** holds requirements taken from the other modules' plans (M13, M16, M11, M20, M06). Treat D9 as part of the spec in D1–D8; where they overlap, the stricter one applies.
A separate M17 spec exists outside the org (M13's review cites its §6); this guide is built from the contracts
the shipped modules hold for M17. If the user shares that spec, it wins, and this file gets revised on purpose.

### Identity
| | |
|---|---|
| Repo | `Communication_Coach` · Module id `M17` · Phase 3 · Owner E1 (per registry) |
| Ports | API `8117`, web `5217` (formula: 8100+n / 5200+n). Never hardcode; read `BACKEND_PORT` / `VITE_API_BASE` |
| Route noun | `coach` → `/v1/coach/...` (must not collide with another module's noun; the shell proxies by first path segment) |
| Backend package | `Backend/backend_M17_Communication_Coach` |
| Frontend package | `Frontend/frontend_M17_Communication_Coach` (`@ai/m17-communication-coach`), exports `m17Routes` |
| Tables | prefixed `m17_`; SQLite in dev via `ai_core.db` |
| Foundation | `Platform_Core` **pinned by tag**, currently `v0.43.1`. Never track `main`. pip: `ai-core @ git+https://github.com/WePrepare/Platform_Core@v0.43.1#subdirectory=python` · npm: `@ai/core: github:WePrepare/Platform_Core#v0.43.1` |
| Template | Copy the **shape** of `WePrepare/Counselor` (M16): `access.py app.py config.py db.py keys.py llm.py models.py router.py upstreams.py tests/ module.json PORTS.txt dependencies.txt scripts/ start_*.bat plan_in_depth/`, and Frontend `src/routes.tsx`, `src/index.ts`, `src/standalone.tsx`. Read those files; do not guess their contents |

### The platform's five rules (each must be a test, not a comment)
1. **Every fact points at the words it came from**: character offsets into a stored transcript. Offsets are the contract; `t_ms` is derived from M11's word alignment at read time.
2. **A missing measurement is `null`, never `0`.** Typed answers have NO pace, pause or filler values.
3. **A missing upstream narrows scope, never quality, and says so.** `module.json` lists every upstream as `required: false` with an `on_missing` sentence a student can act on.
4. **Diagnosis is computed in code; a model only phrases it.** Feedback lines are cut if they cite no fact, state a number the facts lack, praise without content, or mention accent.
5. **Nothing a student lacks lowers a score.** No ranks, no class averages, no single "communication score".

### Hard constraints
- **Identity:** `candidate_guard(...)` on the router; staff/service routes use `require_role` / `require_service`. Run `assert_refuses_strangers` in the suite.
- **M04 observations:** domain `communication` ONLY, `response_model: none`, behind practice consent, through an `ai_core.outbox` Channel. Never touch a technical concept.
- **No accent scoring.** Code-switched speech (Hinglish) is not a filler. A per-student switch turns off filler/restart coaching; store no reason.
- **No model in the measure path.** A model only writes feedback sentences, via `ai_core.models.resolve("generation")` (never raises). Model off → numbers-only feedback.
- Tests open no sockets and need no API key. Never execute anything from user content.
- Count what you ran; do not copy numbers from this file into the TODO.

---

## B. What M17 is

M17 is where a student who knows the answer learns to say it. It takes the spoken answers the platform already
records, lays each one on a timeline (words, pauses, fillers, key points landed), and prescribes short spoken
drills on the one habit that costs the student most. Everything it reports is counted in code from the student's
own audio and transcript; a model only phrases the feedback. The thing it must get right is the diagnosis M16 names:
telling apart "does not know it" from "knows it but cannot say it", so nobody is sent to practise more DSA when
the problem is delivery.

- **Depends on (all optional at runtime):** M11, M13, M06, M20, M14, M04, M16, M12
- **Feeds:** M04 (communication concepts only), M16, M19

### What already exists to build on
| Piece | Where | What M17 does with it |
|---|---|---|
| Word-level timings; transcript that keeps "um"/"uh" | M11 (`asr.SPOKEN_STYLE`) | Time axis of the timeline; pause and pace measures |
| Filler/hedge/framing/unfinished counters | Written twice: M06 `delivery.py`, M20 `speaking.py` | Merge into one shared module, then use it |
| `key_point_coverage` + evidence spans with offsets | M13 `GET /v1/evaluations/{turn_id}/evidence`; `CONTRACTS.md` §4 | Key-point marks on the timeline |
| Communication concepts | M04 `concepts.yaml`, domain `communication` | The constructs M17 measures; no new vocabulary |
| Articulation-gap diagnosis | M16 spec: "M17 communication drills, NOT more DSA" | M17 is where M16 sends the student |
| `measured_by: communication` on JD requirements | M02 `classify.py` (nothing consumes it yet) | M17 becomes the consumer |
| Voice, faces, turn-taking, barge-in | `@ai/core` voice client | The drill room, no new audio code |
| Floor share, interruptions, missed entries | M14 debrief | Evidence for listening / interruption handling |
| Delivery vector from audio + camera | M12 (not built; `FusedAssessment`) | Optional extra lane |

M04 communication concept ids (**15**, read from Memory's `concepts.yaml` on 2026-11-12; the two after `receiving_feedback` were missing from the first draft of this guide): `answer_structuring`, `clarifying_questions`, `thinking_aloud`, `explaining_tradeoffs`,
`summarising_concisely`, `saying_i_dont_know`, `pace_and_pausing`, `filler_reduction`, `active_listening`,
`handling_interruptions`, `quantifying_impact`, `project_storytelling`, `receiving_feedback`, `disagreeing_respectfully`, `closing_questions` (all `concept:<id>`).

### Scope
| Question | Owner |
|---|---|
| How did this answer sound, moment by moment, and what should I practise? | **M17** |
| Raw signals from audio/video (prosody, gaze, posture) | M12 |
| Was the content right? | M13 |
| Which problem is the bottleneck: knowledge, articulation or composure? | M16, using M17's profile |
| Speaking measures inside a viva report | M20, reading the same shared counters |

M17 does not read the camera and does not decide what a student should study.

---

## C. How it works

Analysis runs after an answer is finished, never on the conversation's hot path, so M17 adds no latency to any room.

1. **Collect.** When M06, M20 or M14 closes a spoken turn, M17 receives the turn id, pulls the verbatim transcript and word timings from M11, and (if scored) the evidence drawer from M13.
2. **Measure.** Per answer: pace (words/min), time to first word, pauses > 1.5 s and where they fall, fillers by type, hedges, whether the first sentence answers the question, sentence length and run-ons, reasons given, unfinished ending, restarts.
3. **Fuse.** `build_timeline(turn, delivery, eval)` aligns four lanes on one axis: words; delivery events (pause, filler, hedge, restart); key points covered (M13 spans → `t_ms` through M11's alignment); M12's lane when present.
4. **Profile.** Each communication concept gets a state from counted evidence, minimum **three** spoken answers before anything is claimed. The profile names one **focus**: the habit with the largest gap from the student's own best answers.
5. **Prescribe.** Focus → a drill from the catalogue. M16 can also prescribe one directly.
6. **Drill.** A 60–120 s spoken exercise; the attempt's timeline appears at once beside the baseline.
7. **Re-answer.** The signature drill: re-answer a real question from the student's own interview; two timelines side by side.
8. **Record.** With practice consent, send observations to M04 for communication concepts only.

---

## D. Specification

### D1. Functional requirements (20; P0 unless marked)
| FR | Requirement | Pri |
|---|---|---|
| FR-17.1 | Ingest a closed spoken turn from M06, M20 or M14 by id, idempotently | P0 |
| FR-17.2 | Per-answer delivery measures computed in code from transcript + word timings; no model in the measure path | P0 |
| FR-17.3 | One shared implementation of the counters used by M06, M20 and M17 | P0 |
| FR-17.4 | Fused timeline; every mark resolves to character offsets and a time | P0 |
| FR-17.5 | Play the student's audio from any mark when a recording exists and consent covers it | P1 |
| FR-17.6 | Map M13 key-point coverage onto the timeline; omit the lane with a stated reason when unscored | P0 |
| FR-17.7 | Communication profile: a state per concept with the count of answers behind it | P0 |
| FR-17.8 | Minimum-evidence gate: no state or focus below three spoken answers; say so plainly | P0 |
| FR-17.9 | Exactly one focus, with evidence quoted from the student's own answers | P0 |
| FR-17.10 | Drill catalogue keyed by concept: prompt source, time limit, measures read | P0 |
| FR-17.11 | Drill room: spoken prompt, timed answer, immediate timeline, baseline beside it | P0 |
| FR-17.12 | Re-answer drill from the student's own interview questions, before/after | P0 |
| FR-17.13 | Feedback sentences by a model from numbered facts; cut if no fact cited, number not in facts, or accent judged | P0 |
| FR-17.14 | Accept prescriptions from M16; report adherence back | P1 |
| FR-17.15 | Observations to M04, domain `communication` only, behind consent | P0 |
| FR-17.16 | Typed answers: structure/framing only; pace, pauses, fillers "not measured", never zero | P0 |
| FR-17.17 | Per-measure trend over the student's own history, version-scoped (counter change ≠ improvement) | P1 |
| FR-17.18 | Read M14 floor/interruption evidence into listening and interruption handling | P1 |
| FR-17.19 | Consume M12 delivery vector as optional lane/evidence | P2 |
| FR-17.20 | Standalone: `/health`, `/v1/deps`, fixture adapters for every upstream, `candidate_guard` on the router | P0 |

### D2. Drill catalogue (10 drills; implement as data)
| Drill | Concept | What the student does | What is counted |
|---|---|---|---|
| Answer first | answer_structuring | Answers a direct question; sentence one must be the answer | Does sentence one answer; words before first key point |
| Sixty seconds | summarising_concisely | Explains a mastered concept in 60 s | Key points/min; run-ons; overrun |
| Pause, don't fill | filler_reduction, pace_and_pausing | Reads own earlier answer back, replacing fillers with silent beats | Fillers/min vs baseline; pause placement |
| Re-answer | the focus | Re-answers a past interview question | Before/after on every measure |
| Clarify first | clarifying_questions, active_listening | Gets a deliberately ambiguous question | Question before answer; time to it |
| Think aloud | thinking_aloud | Solves an easy problem narrating | Silent stretches > 5 s; reasons given |
| Trade-off | explaining_tradeoffs | Compares two options they know | Both sides named; reason for each; stated choice |
| Tell the project | project_storytelling, quantifying_impact | 2-minute story from one of their own M01 resume claims | Situation/action/result present; a number in the result |
| I don't know, but | saying_i_dont_know | Gets a question beyond their mastery | Says so in first sentence; offers a next step; hedges/min |
| Hold the floor | handling_interruptions | A persona cuts in mid-answer (M11 barge-in) | Recovery time; thread finished |

Prompts come from: M05 questions on concepts the student is **strong** in (content is not the obstacle), their M01 claims, and their own M06/M20 turns. A drill never uses a question the student has not yet met in a scored interview.

### D3. API
All routes under `/v1/coach`.
| Route | Purpose |
|---|---|
| `POST /v1/coach/turns` | Ingest `{source_module, turn_id, candidate_id}`; service-secret only; idempotent on `(source_module, turn_id)` |
| `GET /v1/coach/turns/{turn_id}/timeline` | Fused timeline: lanes, marks with offsets and `t_ms`, what was omitted and why |
| `GET /v1/coach/candidates/{id}/profile` | State per concept, the focus, evidence counts |
| `GET /v1/coach/candidates/{id}/trend?measure=` | One measure over time, version-scoped |
| `GET /v1/coach/drills` | Catalogue |
| `POST /v1/coach/sessions` | Start a drill `{drill_id, source_turn_id?}` |
| `POST /v1/coach/sessions/{id}/attempts` | Submit attempt (M11 transcript ref); returns timeline + comparison |
| `POST /v1/coach/prescriptions` | M16 prescribes a drill; service-secret only |
| `GET /v1/coach/candidates/{id}/prescriptions` | Open prescriptions + adherence |
| `GET /v1/deps` · `/health` · `/status` | As every module |

### D4. Data model (all `m17_`)
`m17_turn` (source module, turn id, candidate, transcript checksum, spoken|typed, counter version) ·
`m17_measure` (turn, name, value|null, unit, offsets counted from) · `m17_mark` (turn, lane, kind, `[start,end)` offsets) ·
`m17_profile_state` (candidate, concept, state, evidence count, updated_at) · `m17_drill_session` + `m17_attempt` (drill, source turn, attempt turn, comparison) ·
`m17_prescription` (who, drill, status) · `m17_m04_outbox` (an `ai_core.outbox` channel).

### D5. Contracts with other modules
- **`ai_core.speech` (new, in Platform_Core).** Counters from M06 `delivery.py` + M20 `speaking.py`, merged, with `COUNTER_VERSION`. Lands before any other M17 code. M06 and M20 move to it on their next bump.
- **M11.** Needs verbatim transcript + word timings **by turn id**. **OPEN:** does M11 keep them after the session ends? If not, store a copy at ingest and record an ask for an M11 route.
- **M13.** Read-only, through the evidence drawer already published for M17.
- **M04.** Observations `domain: communication` with an `EvidenceRef` to the transcript artifact; consent checked first.
- **M16.** Reads the profile for its articulation-gap rule; writes prescriptions.
- **M06, M20, M14.** Each calls `POST /v1/coach/turns` when a spoken turn closes, through its existing outbox; each lists M17 in `module.json` as optional with an `on_missing` sentence.
- **Shell.** Adds the `coach` noun to its proxy table and mounts `m17Routes` at `/coach` (ask, not an edit).

### D6. Screens (mounted at `/coach`, built on `@ai/core`)
1. **Coach home** — the one focus (a sentence + a quote from the student's own answer), its drill, open prescriptions. Under three answers: low-data state and a button to do a first interview/viva.
2. **Answer timeline** — transcript with fillers/hedges/pauses marked, key points pinned, play head. Reached from M06 notes, M20 report, M13 "how your answer was marked".
3. **Drill room** — persona face + voice, prompt, timer, mic; on finish, attempt timeline beside baseline and one sentence on what changed.
4. **Progress** — a small trend per measure against the student's own first sessions; "not measured" where no spoken evidence; `MasteryBar` for concept states so untested never looks weak.

### D7. Acceptance gates (mark `@pytest.mark.gate`; "proposed" targets are starting numbers for the user to set)
| AC | Gate | Target |
|---|---|---|
| AC-17.1 **[GATE]** | Every timeline mark resolves at its own offsets in the stored transcript | 100% |
| AC-17.2 **[GATE]** | No pace/pause/filler value ever produced for a typed answer | schema + payload scan in CI |
| AC-17.3 **[GATE]** | Every candidate route refuses strangers (`assert_refuses_strangers`) | pass |
| AC-17.4 **[GATE]** | No M17 observation targets a concept outside domain `communication` | pass, by test |
| AC-17.5 **[GATE]** | No feedback sentence mentions accent or states a number its facts do not | fixed set of 100 generated lines |
| AC-17.6 | Filler counting vs annotated speech (M11's DisfluencySpeech clips) | precision ≥ 0.90; report recall with M11's transcription ceiling (proposed) |
| AC-17.7 | Pace vs hand count on 20 clips | within 5% (proposed) |
| AC-17.8 | Drill completion rate | ≥ 70% (proposed; pilot) |
| AC-17.9 | Students whose focus measure improves after five drills | ≥ 60% (proposed; pilot) |
| AC-17.10 | Timeline ready after a turn closes | p95 ≤ 5 s (proposed) |

### D8. Edge cases (each needs a test)
| EC | Case | Behaviour |
|---|---|---|
| 17.1 | M11 down; browser recogniser wrote the answer | Recognisers delete fillers: filler measures "not measured", rest computed, page says why |
| 17.2 | Turn not scored by M13 | Timeline without key-point lane, with the reason |
| 17.3 | No recording kept / consent withdrawn | No playback; marks still resolve in text |
| 17.4 | Answer of a few words ("I don't know") | Excluded from pace/filler rates; counted for `saying_i_dont_know` |
| 17.5 | Code-switched speech | Not a filler or error; pace still counted |
| 17.6 | Student cut off by the interviewer | Measures stop at the cut; not marked unfinished |
| 17.7 | Counters change version | Trends break at the version line, no false jump |
| 17.8 | Stutter / disclosed speech difference | Per-student switch turns off restart and filler coaching; infer and store nothing about why |
| 17.9 | M11 re-aligns a transcript | Times update on next read; stored offsets untouched |
| 17.10 | Same turn ingested twice | One row; second call returns the first result |

---

### D9. Added from the other modules' plans (read on their `todo` branches)

No M17 file exists on any branch or repo I can reach. These additions come from what M13, M16, M11, M20, M06 and M04 say M17 must do or must not do.

**New requirements**
| FR | Requirement | Pri | Source |
|---|---|---|---|
| FR-17.21 | Expose the three signals M16's articulation-gap rule reads: time to first word (TTFT) per answer, a structure score (opens with the answer, sentence length, reasons given), and a ramble flag | P0 | M16 §6.4b: "structure score low, ramble detector firing, TTFT high" |
| FR-17.22 | Every M17 output carries `disposition: "coaching"` and contributes to no numeric score in M13 and to no technical concept in M04 | P0 | M13 AC-13.17; communication dimensions map only to `domain=communication` |
| FR-17.23 | "Under the clock" drill: timed answers at rising pressure, for composure | P1 | M16: TTFT up more than 60% under a timer → graded exposure |
| FR-17.24 | Normalise counts per 100 words; the wait before answering is counted from the end of the question; pace is spoken answers only | P0 | M20 and M06 convention, so one number on the platform |
| FR-17.25 | Show the trend over the last five answers once there are three | P1 | M20 AC-20.6 |
| FR-17.26 | Honour M16's drill-length changes (a 10-minute drill instead of 40 after advice was ignored); report skipped drills without judgement | P1 | M16 §6.5, FR-16.8 |
| FR-17.27 | Communication is compared, never scored: before/after side by side, no 0–4 number for communication | P0 | M13: humans are more consistent comparing two answers than scoring one |

**New drill:** *Buy thinking time* (concept `pace_and_pausing`). The student says out loud what they are going to do before answering ("let me think about the edge cases first"). Counted: silent gap before the first word; whether a plan sentence came first. M16's counselor screen already promises "a 10-min drill: buying thinking time out loud".

**New constraints**
- **Length is not quality.** M13 found that models reward long answers, which teaches students to ramble. No M17 measure may rise because an answer is longer. Add a test: padding an answer with filler sentences never improves a measure.
- **Filler counts from a recogniser are a floor.** Recognisers delete "um" and "uh" (M11 and M06 found this). M11's prompt kept 35 of 53 fillers where the plain one kept 0. Any filler figure from an uncertain transcript is labelled a minimum.
- **Code-switching.** M11 FR-11.22 and Trap 7: Hinglish is a competent answer. Use `detected_languages` on transcript segments and never count words in non-English spans as fillers or errors.
- **Accent fairness.** M11 measures word error rate by accent group on Svarah. Report M17's filler and pace accuracy by accent group too, so a gap is visible rather than hidden.
- **Hand M16 a test fixture.** M16 tests 15 synthetic student histories. Provide an M17 profile fixture for a pure articulation-gap student (right answers, slow starts, rambling).

**Gates added**
| AC | Gate | Target |
|---|---|---|
| AC-17.11 **[GATE]** | Nothing M17 emits is `disposition: "scored"`, and nothing feeds an M13 numeric or a non-communication M04 concept | 0 violations, by test |
| AC-17.12 | Filler and pace accuracy reported by accent group on M11's Svarah clips | Reported; any gap named (proposed) |

**Decisions this adds**
- Who sets `is_filler` on M11's transcript segments? The field says "set later by M12". M12 is not built, so M17 could set it. Ask the user.
- M16 treats fewer than 5 sessions as low data; this guide uses 3 spoken answers. Align the two, or keep both and say why.
- M11's spec says audio is stored per turn with aligned word times, so timings are meant to outlive a session. Whether the code does it is still to be checked in Step 0.

---

## E. Build steps (12 days; stop after each step for review)

**Step 0 — Orient (no code).** Read this file, including D9. Also check: does any `todo` branch or `plan_in_depth` folder in a sibling repo mention M17 beyond what D9 lists? Read in sibling repos: Counselor (whole backend, `module.json`, `scripts/`, Frontend routes/standalone), `Platform_Core/python/ai_core` (identity, guard, service, outbox, models, evidence, versions, testing), `Mock_Interview_Engine/.../delivery.py`, `Course_Viva/.../speaking.py`, `Evaluation_Engine/CONTRACTS.md` §4 and its evidence route, `Voice_Engine`'s transcript/word-timing routes. Report: (a) what M11 exposes and whether word timings outlive a session, (b) exact differences between `delivery.py` and `speaking.py` counters, (c) anything in this guide that conflicts with the code. Write nothing.

**Step 1 — Day 1: shared counters.** In `./_proposed_core/ai_core/speech.py` + tests: merge both counter sets with `COUNTER_VERSION`; ported tests from BOTH modules so every existing count reproduces exactly. Also write the note of what M06 and M20 must change. Until the user tags a Platform_Core release, vendor a copy as `backend_M17_Communication_Coach/speech_shim.py` marked TEMPORARY.
*Done when:* both modules' existing counts reproduce exactly.

**Step 2 — Day 2: skeleton.** Counselor-shaped repo: `module.json` (M06, M11, M13, M04, M16, M20, M14, M12 optional with `on_missing`), `PORTS.txt` row, `candidate_guard`, `/health`, `/v1/deps`, `/status`, fixture adapters for M11, M13, M04, `plan_in_depth/M17_TODO.md` in the Counselor TODO format.
*Done when:* `/health` + `/v1/deps` green; strangers refused (AC-17.3).

**Step 3 — Day 3: ingest + measures.** `POST /v1/coach/turns` (service secret, idempotent), `m17_turn`, `m17_measure`. Typed turns → null pace/pause/filler (AC-17.2). Fixtures: spoken, typed, unscored, cut-off turns.
*Done when:* a fixture turn yields every measure; typed yields nulls; ingest twice = one row (EC-17.10).

**Step 4 — Day 4: timeline.** `build_timeline(turn, delivery, eval)` with word, delivery and key-point lanes (+ optional M12 lane); omitted-lane reasons in the response.
*Done when:* AC-17.1 passes on fixtures.

**Step 5 — Day 5: live adapters.** Live HTTP adapters for M11 and M13 behind the fixture seam; contract tests against captured shapes (as M06's `test_contracts.py` does). Write the patch for M06 to send turns (`./patches/`).
*Done when:* a real interview answer has a timeline. Record the M11 word-timing answer in the TODO.

**Step 6 — Day 6: timeline screen.** Answer Timeline screen with `@ai/core` components, exported as `m17Routes`, plus `standalone.tsx`. Write the shell proxy-table note in the TODO.
*Done when:* opening an answer from a fixture shows the timeline in the browser.

**Step 7 — Day 7: profile + focus.** Profile per concept (ids above), three-answer gate (FR-17.8), honest low-data state, one focus with a quoted line from the student's answer.
*Done when:* low-data state and a named focus both render.

**Step 8 — Day 8: drills (first three).** Catalogue as data; implement Answer first, Sixty seconds, Re-answer; session/attempt routes returning a comparison against baseline; version-scoped trends.
*Done when:* a drill attempt returns a comparison.

**Step 9 — Day 9: drill room.** On the `@ai/core` voice client (`useInterviewerVoice`, `useTurnTaking`, `TalkingHead`): spoken prompt, timer, mic, immediate timeline beside baseline.
*Done when:* a drill is sat by voice end to end.

**Step 10 — Day 10: feedback writer + remaining drills.** Model phrases numbered facts; lines cut per rule 4 (copy the approach and tests from Counselor's `script.py`); model off → numbers-only. Implement the other seven drills.
*Done when:* AC-17.5 passes on a fixed set of 100 lines.

**Step 11 — Day 11: platform wiring.** M04 outbox channel (communication only, consent first; AC-17.4). M16 prescriptions in, adherence out. Diff files in `./patches/` for M06, M20, M14 to send closed spoken turns to `POST /v1/coach/turns` through their outboxes.
*Done when:* an observation lands in M04 behind consent (fixture or live).

**Step 12 — Day 12: shell mount, progress, measure.** Progress screen; shell mount notes; measure AC-17.6 (fillers vs annotated speech) and AC-17.7 (pace vs hand count) and fill the gates table in the TODO with the real values.
*Done when:* every gate row has a measured value or an honest "not yet measurable, because …".

**Step 13 — Review before push.** Act as a demanding reviewer who has not seen this work. For each of the five rules and each gate, confirm a test that FAILS when the rule is broken (revert the guarding line and confirm). List anything unverified. Run all checks. Report counts you actually ran.

After step 13: M12's lane when M12 exists; pilot numbers for AC-17.8 and AC-17.9.

---

## F. Checks to run before every commit
(Paths below are Windows. On Linux/macOS use `.venv/bin/python`, and the frontend check is `cd Frontend && npm run typecheck && npm test`.
Build status and the full command list: `README.md`; status and open decisions: `plan_in_depth/M17_TODO.md`.)

```
cd Backend
.venv/Scripts/python -m pytest              # no network, no key
.venv/Scripts/python -m pytest -m gate
.venv/Scripts/python -m ruff check .
cd ../Frontend && npx tsc --noEmit
```
First-time setup: `python -m venv Backend/.venv && Backend/.venv/Scripts/python -m pip install -e "Backend[dev]"`, then `cd Frontend && npm install`.
Launch: `start_coach.bat` (API :8117, web :5217).

Commit messages: imperative, say what changed for a student. Update `plan_in_depth/M17_TODO.md` in the same commit.

---

## G. Open decisions (record the user's answers in the TODO; do not decide them yourself)
- [x] Share/merge the existing M17 spec with this guide. **Found 2026-12-10** on this repo's `todo` branch
  (`plan_in_depth/M17_Communication_Coach.md`, 27 Aug). It is built into the module; where it and this guide differ,
  the stricter rule was kept. The differences are listed in `plan_in_depth/M17_TODO.md` ("The plan on `todo`").
- [x] Does M11 keep word timings after a session? **No** (checked in code, 2026-11-12: `/voice/transcribe` says "Nothing is kept"). **Decision (recommended, accepted):** M17 stores its own copy of the transcript + word timings at ingest.
- [ ] Audio retention: how long, under which consent? **Undecided.** Direction: object storage (S3 or similar) later. Until then audio sits behind `audio_store.py`, which keeps nothing by default.
- [x] M17 before M12, or together? **M17 first, on audio + text alone** (M12 is not built). The module is built **independent first**; integration comes after it is finished.
- [x] Do drill results feed M04, or stay inside M17? **Stay private for now** (decision 2026-11-12). The owner connects M04 (and M16) later. No M04 outbox is built until then; M04/M16 are not in `module.json` `depends_on`.
- [ ] Languages: English with code-switching tolerated, or other languages too? (Built as: English, code-switched spans never counted as fillers.)
- [ ] Owner: registry says E1; M20's speaking measures were built under E2/E3.
- [x] Pace rule. **Decision (recommended, accepted):** M17 uses M20's gate (>= 2 s, whole number) until the platform picks one; see `_proposed_core/MIGRATION.md`.

## H. Setup checklist (the user does this before Step 0)
> Note (2026-11-12): `Counselor`, `Mock_Interview_Engine` and `Voice_Engine` have their **code on `main`**; their default branch `todo` holds only plan docs.
1. Create empty public repo `WePrepare/Communication_Coach`.
2. Clone beside it: `Platform_Core`, `Counselor`, `Mock_Interview_Engine`, `Course_Viva`, `Voice_Engine`, `Evaluation_Engine`, `Memory`, `Platform_Shell`.
3. Put this file in `Communication_Coach/` as `CLAUDE.md`. Start Claude Code inside `Communication_Coach/` and run `/add-dir ../Counselor ../Platform_Core ../Mock_Interview_Engine ../Course_Viva ../Voice_Engine ../Evaluation_Engine ../Memory`.
4. Tell Claude Code: "Follow M17_BUILD_GUIDE.md. Start with Step 0."