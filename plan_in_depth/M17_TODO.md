# M17 Communication Coach — TODO / status

Built from `CLAUDE.md` (the build guide), 2026-11-12 → 13. Counts below are from the last run, not copied from the guide.
Run everything: see `README.md` ("Check it").

## Where it stands
**Built end to end as an independent module, on fixtures, private (no M04/M16 link).** Backend + frontend + shared-counter
proposal + sender patches for M06/M20. Not yet run against live M11/M13 or in a real browser with a microphone.

| Check | Result |
|---|---|
| Backend tests | **144 pass, 3 skipped**, 21 of them `@pytest.mark.gate`; ruff clean (counted 2026-11-14 against a local Platform_Core 0.43.0; the earlier 97 was not reproduced: 94 + 3 skipped before this change). 2026-12-07 on Windows: **179 pass**, 27 gate, with M11's filler probe present (the AC-17.6 tests had errored there: its UTF-8 files were read as cp1252) |
| Shared counters (`_proposed_core`) | **38 pass**, incl. differential vs the ORIGINAL M06/M20 code on 1,500+ random texts each |
| Frontend | typecheck clean, **8 tests pass**, `vite build` OK |
| Mutation sweep (`scripts/mutation_sweep.py`) | **73 of 73** guarding lines, when broken, make a test fail (counted 2026-12-13 on Windows: 59 after the merge of `feat/m17-spec`, then 5 for the spelled-number rule of the feedback filter, 3 for the model-reply parsing in `llm.py`, 6 for the audit script's rate-limit handling and merge; the earlier 38 predate the spec branch). The frontend's 4 mutants were not re-run |
| Live wiring | real backend + real Vite dev server: ingest → profile focus → timeline → re-answer comparison all work through `:5217`'s proxy |
| Patches | M06 and M20 patches `patch --dry-run` clean, compile, and the M20 sender was run against a live M17 (answer landed, timeline built) |

Counted 2026-12-13 on Windows, on `feat/m17-spec` + `dec-10-ui` merged into `main` (PR #8): backend **217 pass, 3 skipped** (228 pass after the AC-17.5 script's 11 tests were added), ruff clean; frontend typecheck clean, **25 tests pass**, `vite build` OK. Not run on that date: a browser, a real microphone, the real M11/M13. The mutation sweep was run later the same day (row above). After the feedback-filter, `llm.py` and audit-script fixes the same day: backend **298 pass, 3 skipped**, ruff clean, mutation sweep **73 of 73**, and the real-model feedback audit (AC-17.5) **passed** (gates table, row 17.5). Next: [`M17_LIVE_RUN_CHECKLIST.md`](M17_LIVE_RUN_CHECKLIST.md).

## The communication round (2026-12-21, branch `communication-round`)
Asked for by the user: "a candidate walk through speaking, listening, reading, grammar, 1 v1 convo with ai face ... and
we can keep track of how many such rounds candidate attends". Built on branch `communication-round`, not merged.
- Five parts in one sitting (speaking, listening, reading, grammar, conversation), each checked in code and counted on
  its own; rounds counted per student. Tables `m17_round`, `m17_round_part`, `m17_round_line`; migration `0002`.
- Three additions to every answer: question parts (`parts.py`, measures `question_parts`/`parts_missed`), an opt-in
  grammar check for typed answers (`grammar.py`, `m17_grammar_on`), M14 floor share and missed entries (FR-17.18's
  listening half: `floor.share`, `floor.missed_entries`).
- `DELETE /v1/coach/candidate/{id}` (rights). M17 had no erase route before this.
- Counted 2026-12-21 on Windows: backend **389 pass** (1 fails here and on `main` alike: `test_deps...` expects no
  sibling module running, and the local ones were up); ruff clean. Frontend typecheck clean, **33 tests pass**,
  `vite build` OK.
- Later on 2026-12-21, at the user's word ("we are not testing a grade 5 student ... 2nd yr to 4th yr and beyond"):
  reading is six CAT-style passages of 470-520 words with five questions each (every answer quotes its line and says
  why); grammar is 39 placement-style items of four kinds, ten a round, mixed; options are shuffled per round (by hand,
  most answers had been written second). A walkthrough after each round, led by what did not land. The first short
  passages and school-level items are kept as `RETIRED_*` so older rounds still show. Counted: backend **397 pass**
  (the same `test_deps` one fails here and on `main`), frontend **38 tests**, typecheck and build clean; walked in Edge
  end to end, walkthrough included.
- Still 2026-12-21: drafts (`drafts/`, approved through `bank_approved.py`). Claude Code wrote 44 reading passages
  and 64 grammar items, for **50 passages and 103 grammar items** in all. None is live until a reviewer approves it;
  the review request is `communication_round_codex_review_request.md` in Final_Year_Project, and the review file is
  `plan_in_depth/bank_review.md`. Repeats are said in the round, the walkthrough and the list of rounds. A student's
  rounds are ordered by number, not start time (two rounds started at once sorted either way). Counted: backend
  **401 pass** (the same `test_deps` one fails here and on `main`), frontend **39 tests**, typecheck clean.
- **Not done:** a real-browser run of the round (voice, face, microphone) with a real model partner; the shell's
  `src/lib/erase.ts` entry for M17; M14 sending floor share and missed entries (ask below). The partner's choice of
  cast (Meera, Deepak, Ritu, Nisha) is written in `round_bank.PARTNERS`; the content bank (6 listening, 5 reading,
  32 grammar, 12 speaking, 16 topics) is hand-written and was not reviewed by a second person.

## The plan on `todo` (found and built 2026-12-10)
The original M17 spec is on this repo's `todo` branch. The build guide was written without it. Its §-numbers and
FR/AC/EC numbers are **its own** and do not match the guide's; below they are marked "plan".

Run on Linux that day: backend **220 pass**, ruff clean; frontend typecheck, **25 tests**, build; mutation sweep
**59 of 59**. Real backend + Vite, seeded demo answers, driven in headless Brave with no console errors: home, answer
timeline, STAR rebuild drill (typed), progress, card, both switches.

| Plan | State |
|---|---|
| FR-17.1/2, AC-17.1/2: 1 primary + 2 secondary items, each quoting the student | built (`leverage.py`, `GET .../coaching`) |
| FR-17.3 + §6.1: filler clusters, repetition, best moment, drift marker, time chart + table | built; `strong_close`/`tangent` segments not (no honest definition) |
| FR-17.4 "hear your moments" | **text only**: three captioned windows with times. No audio is kept, so no clip |
| FR-17.5/6, AC-17.5, §6.4: STAR rebuild | built without a model (own clauses reordered), overlap check, blank for what is missing |
| FR-17.7/8: the nine drills | built (19 drills in all). `emphasis` counts nothing (needs M12) |
| FR-17.9, 17.14 | already there |
| FR-17.10, AC-17.3: no accent coaching; Indian English forms | built, gate test |
| FR-17.11, AC-17.4, §6.5: the switch | widened to the plan's full list; removed without explanation; student-only |
| FR-17.12, §6.6: nudges | **90-second marker only**. Live pace bar and filler tally wait for a verbatim live transcript (M12) |
| FR-17.13: own baselines, typical ranges before | built; ranges only where M06 documents one (fillers 6, pace 190) |
| FR-17.15: "your English is fine" | built; needs M11 word confidence and M13 scores, else never said |
| FR-17.16 vernacular | **not built** (plan §15: confirm demand with the placement cell first) |
| FR-17.17: recovery phrases | built (`GET /v1/coach/phrases`, shown in "Buy thinking time") |
| EC-17.4, 5, 8, 10, 11, 12, 13 | built and tested |
| EC-17.6 Hindi answer | no filler rate. The plan's Hindi filler list is **not** built (the guide says code-switching is never a filler) |
| EC-17.9 bad mic | a microphone note below 0.72 confidence; intelligibility is **never** coached (needs a human reviewer) |
| AC-17.6..17.11 | pilot and fairness-corpus figures: not measurable without students or the 30-answer corpus |

### Choices made where the two differ (all changeable)
1. API stays under `/v1/coach` (plan says `/v1/coaching`, `/v1/drills`: the shell routes by one noun).
2. The profile's focus **is** the primary coaching item, so there is one focus, ranked by the plan's leverage table.
3. The guide's gate of 3 spoken answers is kept; the plan says 3 sessions.
4. One switch, not two: the old filler switch now also removes pauses, pace and the wait. Same stored column.
5. Opting out hides everything but answers are still stored, so turning it on again loses nothing. **Owner to confirm.**
6. The drift marker uses the plan's softer wording ("start to disengage"), plan §15 decision 1.
7. `signal` weights, the 0.2 repetition rate and the STAR phrase rules are starting values, **unmeasured**.

### Still needs you
- Audio store and retention (blocks real clips and tap-to-play).
- A verbatim live transcript (M12) for the live nudges; M12 for emphasis/monotone.
- **M06/M20 asks:** send `session_id` with each turn (without it, a sitting is one module on one day), and keep each
  word's `confidence` (without it the English notice and the mic note never appear). **M13:** nothing new.
- The branch is built on the unmerged `dec-10-ui` UI branch, so merge that first or together.

## Fixed 2026-12-09
- **A shared turn id could open another student's answer** (`?source_module=`): the guard checked the first row, the route served another. Both now keep only answers the caller may see.
- **Practice drills counted in the profile and the trend**; one interview answer and two read-backs named a focus. Both now read interview, viva and discussion answers only (as the card already did).
- **The drill room ended a spoken answer at a short silence, and "Stop listening" threw it away.** It now records until "I'm done" (`recording.ts`; sent by itself at 4 minutes) and transcribes the whole answer once.
- **Coach home said "Not enough spoken answers yet" whenever there was no focus.**

Counted that day: backend 178 pass, 3 skipped (27 gate), ruff clean; frontend typecheck, 19 tests, build; mutation sweep 40 of 40 (36 in the full run, the 4 changed ones run on their own). Seen in a browser with the real backend, a **stand-in M11 and a synthetic microphone**: recording continued through a 5 s silence and the result screen rendered. **Still not tried with a real microphone or the real M11.**
M06 followed up the same day: its sender now carries the wait and word timings (WePrepare/Mock_Interview_Engine#20, merged as #21).
`scripts/mutation_sweep.py` now runs on Windows too (2026-12-13): it finds `.venv/Scripts/python.exe`, and restores each file byte for byte, line endings included.

## Steps (guide §E)
| # | Step | State |
|---|---|---|
| 0 | Orient | done — findings below |
| 1 | Shared counters | done — `_proposed_core/ai_core/speech.py`, `MIGRATION.md`, vendored shim |
| 2 | Skeleton | done — `module.json`, ports, guard, `/health` `/v1/deps` `/status`, `audio_store` seam |
| 3 | Ingest + measures | done — `POST /v1/coach/turns` (service-only, idempotent), `m17_*` tables, M17 keeps its own copy of transcript+timings |
| 4 | Timeline | done — `GET /turns/{id}/timeline`; marks are offsets, `t_ms` derived at read |
| 5 | Live adapters + patches | done in code; **live M13 never reached** (not running here) — contract test uses the producer's shape from `router.py:362` |
| 6 | Timeline screen | done — typechecks, builds, tested as HTML; **not seen in a browser** |
| 7 | Profile + focus | done — all 15 communication concepts are profiled: 4 by gap from own best, 10 by presence (`detectors.py`, state `seen`), 1 by M14 evidence (`handling_interruptions`) |
| 8 | Drills (12 as data), comparison, trends | done |
| 9 | Drill room | done in code on `@ai/core` voice/turn-taking; **not exercised with a real mic**; no talking face (see gaps) |
| 10 | Feedback writer | done — rule-4 filter + `llm.py` (real model call path tested with a fake HTTP post only) |
| 11 | Platform wiring | prescriptions in (service-only) + adherence readable + skip; M06/M20 patches; **M04/M16 links deliberately off** (`observations.py` built+tested, never sent) |
| 12 | Progress screen + measuring | done; AC-17.6 measured on real data (below); AC-17.7/17.12 not measurable |
| 13 | Review | done — mutation sweep above; gaps listed below |

## Acceptance gates (guide §D7/§D9)
| AC | Result |
|---|---|
| 17.1 marks resolve | **pass**, tested at ingest, on the served timeline, and for M13 spans |
| 17.2 no typed pace/pause/filler | **pass** (schema + payload; stored nulls, not zeros) |
| 17.3 strangers refused | **pass** (`assert_refuses_strangers` + `assert_service_only`; also body-scoped, turn-id and session-id owners) |
| 17.4 M04 only `communication` | **pass for the builder** (never sent) |
| 17.5 feedback lines | **pass on a real model, 2026-12-13** (`scripts/measure_feedback.py`, `openai/gpt-oss-120b`, seed 17, 100 synthetic fact sets, temperature 0.3). One merged run: 87 sets from the third run plus a `--retry-failed` of its 13 failed sets, every set scored by the same filter. **98 of 100 sets answered** (the other 2 hit a per-day HTTP 429: 2% failed, under the 10% limit); **236 raw lines, the filter cut 3 (1.3%, all "a number its facts lack"), 233 shown, 0 hard problems shown** (no accent word, no uncited line, no number its facts lack, whether written as digits, words or ratios); 7 soft hints, all benign wording ("tone", "times", "several"; one borderline, "track your fluency", is about pace, not accent). Limits: synthetic values, one model on one day, 2 sets unmeasured, the 3 cut lines not read by a person yet. Before it passed, three runs were INCONCLUSIVE and each found a real defect, all fixed the same day: (1) run 1, 18% failed: `feedback.check_line` read digits only, so "one fewer than before" would pass; it now also reads numbers written as words ("six", "ninety-six", "a hundred and forty"; "one" only where something is counted) and derived quantities ("twice", "half", "percent", "%"); replayed over the 176 real lines it cuts 5 (2.8%) and no good line; (2) run 2, 19% failed: the reasoning model spent its 600-token cap thinking, so 17 replies were empty or cut off; `llm.py` now has cap 2000, reads a list from a code fence or a sentence, and treats an empty reply as a failure; (3) run 3, 13% failed: the provider's quota ran out at sets 88 to 100; the audit script now waits as long as `Retry-After` says (never over 90 s), records which 429 it was (per-minute or per-day, never the provider's message), and `--retry-failed` asks again for only the failed sets. Records: `Backend/feedback.json` and `feedback.merged.json` (git-ignored: model output). Still open: read the 3 cut lines; the 2 missing sets can be filled after the provider's reset. See `M17_LIVE_RUN_CHECKLIST.md` §3 |
| 17.6 filler accuracy | **measured**: on M11's annotated probe (`Voice_Engine/research/fillers`, 97 true fillers, M11's production prompt) precision **0.985** (65/66), recall **0.670** (65/97 = Whisper's ceiling, M11's own "two in three"); **0 invented** on 20 clean clips; M17's um/uh count equals M11's on all 200 clips. Limits: one American speaker, count-level match, only um/uh (the corpus annotates filled pauses only) |
| 17.7 pace vs hand count | **not measurable**: no clips with hand counts or durations. Pace = words / duration, unit-tested |
| 17.8 / 17.9 | pilot metrics; need real students |
| 17.10 timeline p95 ≤ 5 s | **measured locally**: ingest+timeline for a 120-word answer, 300 turns, SQLite, no network: median 97 ms, **p95 181 ms**. M13 lookup is capped at 2 s (`M17_UPSTREAM_TIMEOUT`) |
| 17.11 nothing "scored" | **pass** (`disposition: "coaching"` everywhere; no score field on any response) |
| 17.12 accuracy by accent group | **not measurable**: no Svarah clips |

## Findings from reading the other modules (Step 0)
- M11 keeps **no** transcript/word timings after `/voice/transcribe` ("Nothing is kept"); only consented WAV. → M17 stores its own copy.
- M06 and M20 sent **duration and silence, not per-word times** → M17 accepts that shape (pace + wait; pauses need word timings). **M06 now sends `silence_ms` and the word timings too** (2026-12-09, WePrepare/Mock_Interview_Engine#21), when one spoken turn is the whole answer; an answer split over several turns still sends neither. M20 still sends only duration and silence.
- M06 `delivery.py` and M20 `speaking.py` share filler rules; they differ on pace gate, repeats/restarts, hedges, empty answers (see `_proposed_core/MIGRATION.md`).
- The guide said 13 communication concepts; M04 has **15** (`disagreeing_respectfully`, `closing_questions`).
- The guide's M13 "key_point_coverage" is not in the evidence drawer route; M17 uses the drawer's verified spans instead.
- Code lives on `main` (Counselor, M06, M11); their default branch `todo` is docs only.

## Decisions I made while you were away (all changeable)
1. **M04/M16 left disconnected** (your call). No M04 outbox table; `observations.py` is the ready-to-connect builder.
2. **Audio retention undecided** (your call): `audio_store.py` seam, default keeps nothing, so playback (FR-17.5) is off.
3. **Pace gate = M20's** (≥ 2 s, whole number). **Hedge double-count kept** ("I'm not sure" = 2) for parity. Both are platform decisions.
4. **Focus = gap from own best OR excess over M06's filler norm (6/100 words)** — added because a consistent habit had no gap (found in the live run). Not in the guide.
5. **Drills without your own interview history use topic-free prompts** ("explain a concept you know well"), since M05/M01 aren't connected; this respects "never a question the student hasn't met".
6. **Concept states shown as words, not `MasteryBar`** (it needs a mastery number; M17 has none and must not invent one).
7. **Ingest accepts the transcript in the request** (M11 has none to fetch); `text` omitted → asks M11 (fixture now, nothing live).
8. **M06/M20 patches are a minimal best-effort sender, off unless `M0x_M17_BASE_URL` is set** — not an `ai_core.outbox` channel (that needs a table + retry policy in their repos).
9. **Counter changes inside M17**: "kind of"/"sort of" are fillers, run-on limit 35, "would" no longer ends an answer as unfinished (all the platform's own rules).

## Owner decisions (2026-11-12/13; all changeable)
- Build **independent first**, integrate later. M04 and M16 stay **disconnected (private)**; you connect the skill graph later.
- Audio retention is **undecided**; an S3-like store later behind `audio_store.py` (default keeps nothing).
- M17 keeps its **own copy** of transcript + timings (M11 keeps none).
- Pace gate = **M20's** (>= 2 s, whole number) until the platform picks one.
- Work was driven to the end without stopping between steps; every choice is listed above under "Decisions I made".

## Open questions for you (nothing is blocked on them)
1. **Pace rule for the platform:** M06 (gate 3 s, 1 decimal) or M20 (gate 2 s, whole number)? M17 uses M20's now.
2. **Hedge double-count:** "I'm not sure" counts as 2 hedges (kept for parity with M20). Keep, or fix and bump `COUNTER_VERSION`?
3. **Padding dilution:** per-100-word rates can be lowered by padding with clean text. Add a guard (e.g. also show per-minute / a minimum length), or accept?
4. **Other 11 concepts: answered by the build.** All 15 are profiled (counted 2026-12-13 from `PROFILED` in `profile.py`: 4 by gap, 10 by transcript-level presence detectors, 1 by M14 evidence; 15 unique). What stays open is quality, not coverage: the presence detectors are hand-written English phrase lists with no measured precision or recall. Measure them on real answers, or accept them as "seen / untested" only?
5. **Audio:** which store (S3?), how long to keep, and which consent covers it. Until then no playback (FR-17.5).
6. **Who connects M04/M16**, and should the M06/M20 senders become `ai_core.outbox` channels?
Also still open from the guide: share the outside M17 spec; owner (E1 vs E2/E3); languages beyond English; who sets `is_filler` on M11 segments (M17 does not).

## Verified vs NOT verified (honest summary)
**Verified (run, with counts above):** backend 175 tests (27 gates) + ruff; shared counters 38 tests incl. differential vs original M06/M20 code; frontend typecheck, 12 tests, build; mutation sweep 38/38; live backend + Vite proxy flow; M20 sender against a live M17; AC-17.6 on M11's annotated clips; AC-17.10 latency locally.
**Added 2026-11-18, from the Wexl English research (`M17_Wexl_English_Research.md`):** the communication card (`card.py`, `GET /v1/coach/candidates/{id}/card`, `/coach/card`): baseline (first 3 spoken interview or viva answers) against re-check (latest 3, once they do not overlap), habits seen, the one focus, a three-stage path over the 12 drills with progress and a next drill, printable, no score/level/rank (a gate test scans for them); `/drills` now returns each drill's `stage`; a `/coach/how-we-measure` page. Backend 175 tests (27 gates), frontend 12 tests. Looked at in the real site on a scratch database. **Not built from that research:** voice privacy notice, participation-only college view, pace and by-accent accuracy, grammar/vocabulary/pronunciation. **Seen in a browser (2026-11-16):** the real API and web app, a demo student seeded with 5 answers through the service route: the coach home (focus, habits, drills), an answer timeline with its marks on the student's own words, the drill room (prompt, timer, typed fallback, an attempt returning a comparison) and the progress screen all rendered with honest "not measured" wording. Defects found and fixed there: concept names read "Saying I Dont Know" (now written out for all 15), "1 answers" (now "1 answer"), and trend values showed raw milliseconds (now "1.0 s"). **NOT verified:** real M13 / M11 / M14 services; a real microphone (the pane has none: only the typed path was driven); M06/M20 full test suites with the patches; shell mounting `m17Routes`; AC-17.7, AC-17.12 (no clips); pilot gates AC-17.8/17.9; the 0.25 gap threshold and measure scales are starting values.
**Not built (guide):** FR-17.5 playback, FR-17.19 (M12), the listening half of FR-17.18 (floor share), talking face and barge-in persona in the drill room, M04 outbox.

## Not done / known gaps
- **FR-17.5** audio playback from a mark (no audio kept). **FR-17.18** is half built: `handling_interruptions` is read from a `floor.cut_ins` block M14 would send with a turn; floor share for listening is not. The block shape is MY proposal (GD_Arena not cloned), so it is an ask to M14: send `floor: {cut_ins: [{at_ms, recovered}]}` on `POST /v1/coach/turns`, where `recovered` is whether the student got back to their point. **FR-17.19** M12 lane (M12 not built).
- **Drill room has no talking face** (`TalkingHead`) — voice only; "Hold the floor" needs M11 barge-in persona cut-ins, which the room doesn't do yet.
- **All 15 concepts are profiled.** `handling_interruptions` shows only as `seen` from M14's floor report (recovered after a cut-in), never a gap, never the focus. The "Hold the floor" drill now reads `recovered_after_cut_in` and compares it with the last attempt (recovering is "better"; a no-cut-in attempt is "not compared", never "worse"). Still needs the barge-in persona in the drill room, which is not built. Four by gap from own best (fillers, pauses, structure/ttfw, run-ons); ten by presence flags in `detectors.py` (a project story with situation, action and result, thinking aloud, trade-offs, "I don't know, but", a number in the result, clarifying question, paraphrase, respectful disagreement, acknowledging feedback, closing question); one by M14 evidence (`handling_interruptions`). Presence concepts are only ever `seen` or `untested`: never a gap, never the focus, and not sent to M04 (its state vocabulary is unconfirmed). `handling_interruptions` stays `untested` until M14 sends a `floor.cut_ins` block, so it has no evidence today. The phrase lists are English, hand-written and unmeasured: no precision or recall figure exists for them.
- **Never run**: a real microphone session; the real M13; M06/M20 full test suites with the patches applied; the shell mounting `m17Routes` (the shell's code now does; not run from here).
- **Length is not quality**: closed for the two places a longer answer could look better. A per-100-word rate (fillers, hedges) falls when clean sentences are added, so `compare` now says `longer_answer` ("not comparable") instead of `better` when the attempt is over 1.25x the baseline's length, and the profile leaves answers over 1.5x the student's median length out of their "own best". Counts (pauses, restarts, run-ons) only rise with padding, so they were never at risk. Still open: FR-17.24 per-100w itself; the 1.25 and 1.5 ratios are starting values.
- Concept-state thresholds (0.25 gap, per-measure scales) are starting values; tune on real data.
- AC-17.6 recall for er/ah/hmm and lexical fillers ("you know", "like") is unmeasured (no annotation).

## Asks (other repos; nothing edited there)
- **Platform_Core:** ship `_proposed_core/ai_core/speech.py` as `ai_core.speech`; then delete the shim. **M06/M20:** follow `_proposed_core/MIGRATION.md` (two fixes: empty-answer `wpm`/`filler_rate` → `None`).
- **M06:** done. Its sender is in (2026-11-22) and, since #21 (2026-12-09), carries `silence_ms` and word timings for a one-turn spoken answer, so interview answers get a wait and pauses once that M06 build runs. Not seen end to end with a real microphone. Still open: answers split over several spoken turns send neither. **M20:** apply `patches/M20_send_turns_to_M17.patch` (or build an outbox channel). **M14:** equivalent patch once its repo is available.
- **M11:** a route returning stored transcript + word timings by turn id (it keeps none), or have each closer send words with the turn.
- **M13:** expose `key_point_coverage` per key point on the evidence route (CONTRACTS §4 says it does; the route doesn't).
- **Platform_Core CI/docs:** `CLAUDE.md` §H should say code is on `main`; §F uses `.venv/Scripts` (Windows) — Linux is `.venv/bin`.

- **M14:** send turns to M17 with `floor.share` and `floor.missed_entries` (checked 2026-12-21: it sends none yet).
