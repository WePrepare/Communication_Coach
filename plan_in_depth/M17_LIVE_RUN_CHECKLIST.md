# M17 — live-run checklist

What has **never** been run, in the order that closes the most open items for the least effort. Written 2026-12-13.
Counts and status live in [`M17_TODO.md`](M17_TODO.md); this file is only the "how to run it for real".

Everything below uses things confirmed in the code on 2026-12-13: `M17_UPSTREAMS=live` switches M17 from fixtures to real
upstreams (`config.py`); an upstream's address is `<MODULE>_BASE_URL` (`ai_core/dependencies.py`); the feedback model is
`ai_core.models.resolve("generation")`, default `openai/gpt-oss-120b` on Groq or NVIDIA, keys `GROQ_API_KEY(S)` /
`NVIDIA_API_KEY(S)`; ports follow 8100+n (M11 8111, M13 8113, M06 8106, M20 8120, M17 8117). The student never types a key:
**you** put keys in the environment yourself; nothing here asks for them in a chat.

Ticking a box means you ran it and saw the result. Write what you saw in the TODO, with the date.

## 0. Before anything
- [ ] Clean tree on `main`; `cd Backend && .venv\Scripts\python -m pytest -q` and `ruff check .` pass.
- [ ] `.venv\Scripts\python scripts\mutation_sweep.py` ends `59 of 59 mutants killed` (about 20 minutes; touch nothing in `Backend/` while it runs).

## 1. Real M11 and M13 (closes "live M13 never reached")
1. Start M11 (Voice_Engine) and M13 (Evaluation_Engine) from their own repos, with their own setup.
2. In the shell that starts M17:
   ```powershell
   $env:M17_UPSTREAMS = "live"
   $env:M11_BASE_URL  = "http://127.0.0.1:8111"
   $env:M13_BASE_URL  = "http://127.0.0.1:8113"
   ```
3. Start M17 (`start_coach.bat`) and open `http://127.0.0.1:8117/v1/deps`.
   - [ ] M11 and M13 both show as reachable. If one is not, that is the finding; stop and record why.
4. Send one real answer the way M06 does (`README.md`, "Send it an answer"), using a `turn_id` that M13 has scored.
   - [ ] `GET /v1/coach/turns/{turn_id}/timeline` returns marks whose offsets resolve in the stored transcript (AC-17.1).
   - [ ] The key-point lane is present because M13 scored it. Then repeat with an unscored turn: the lane is **omitted with a reason**, not empty (EC-17.2).
   - [ ] With M13 stopped, the same call still answers and says what is missing (rule 3: a missing upstream narrows, never fails).

## 2. A real microphone, in a browser (closes "never tried with a real mic")
Only you can do this: the built-in browser pane has no microphone.
1. Start the web app (`cd Frontend && npm run dev`, `http://localhost:5217/coach`) with the live settings above.
2. Open a drill (for example "Sixty seconds"), allow the microphone, and answer for about 60 s **with a 5 s silence in the middle**.
   - [ ] Recording continued through the silence and ended only at "I'm done" (this was fixed 2026-12-09 and only seen with a synthetic mic).
   - [ ] The result screen shows your own words, with fillers, pauses and the wait marked.
   - [ ] Say "um" three times on purpose: M17's count is at least what you heard and never above it. Recognisers delete fillers, so a low count is expected and must be labelled a minimum.
3. Say a sentence mostly in Hindi: no filler rate appears for it, and no word in it is counted as a filler (EC-17.5/17.6).
4. Turn the filler/pace switch on in the coach home.
   - [ ] Pace, pauses, fillers and the wait disappear from timeline, profile and drills; the answers are still listed.

## 3. A real model writing feedback (AC-17.5, "100 real lines")
- Keys: set `GROQ_API_KEY` (or `NVIDIA_API_KEY`) in your own shell. Do not paste it anywhere.
- The script is `Backend/scripts/measure_feedback.py`. The suite alone only checks the filter on 120 fixed lines; this asks the
  real model (the one the app uses) to phrase 100 seeded, synthetic fact sets in the shapes `coach.py` writes. No student data is sent.
  ```powershell
  cd Backend
  .venv\Scripts\python scripts\measure_feedback.py --dry-run     # look at the fact sets first, calls nothing
  .venv\Scripts\python scripts\measure_feedback.py --out feedback.json
  ```
  It reports RAW lines (what the model got wrong before the filter, and why) and SHOWN lines (what a student would see),
  and audits the shown lines with a second checker that does not reuse `check_line`, so a broken filter cannot hide itself.
  **Gate:** zero HARD problems among shown lines (accent word, no citation, a number the facts lack).
  The SOFT hints it lists ("sounds", "twice", "%") do not fail the gate: read them.
  Exit code 0 PASS · 1 FAIL · 2 no model configured · 3 INCONCLUSIVE (under 100 lines, or over 10% of calls failed).
- [x] First run 2026-12-13: INCONCLUSIVE (18% of calls failed; see the TODO's AC-17.5 row). Run again with `--delay 2` to stay under
  the rate limit; the summary now names what each failed reply looked like (code fence, cut off at the token limit, prose...).
- [x] Second run 2026-12-13: INCONCLUSIVE again (19% failed), but it named the cause: the reasoning model ran out of its 600-token
  cap (12 empty replies, 5 cut off). Fixed in `llm.py` (cap 2000, tolerant parse).
- [x] Third run 2026-12-13 (fixed `llm.py`, `--delay 3`): INCONCLUSIVE by 3 sets. No token-limit failures at all, but sets 88 to 100
  (13 in a row, after 87 clean calls) all got HTTP 429: the provider's quota ran out mid-run.
- [x] Fourth run 2026-12-13, **PASS** (`--retry-failed feedback.json --delay 3`: 13 calls, not 100; the earlier file is never
  overwritten, the merged result is written beside it as `feedback.merged.json`). 11 of the 13 failed sets answered; sets 99 and 100
  hit a per-day HTTP 429 again, so 2 of 100 sets are unmeasured (2%, under the 10% limit). Merged: 236 raw lines, the filter cut 3,
  233 shown, **0 hard problems**, 7 soft hints. Recorded in the TODO's gates table, row 17.5.
- [ ] Optional: fill the 2 missing sets once the provider's daily limit has reset:
  `.venv\Scripts\python scripts\measure_feedback.py --retry-failed feedback.merged.json`  (add `--dry-run` first to see which sets).
  If a 429 says "per-day", wait for the reset or use another key; the script no longer retries a wait longer than 90 s.
- [ ] Read the 3 lines the filter cut in `feedback.merged.json` and decide whether any rule needs widening. (The 7 soft hints were
  read: benign wording; "track your fluency" is about pace, not accent, so it stays a hint.)
- Limits to state when you report it: synthetic values, one model on one day, temperature 0.3 as in production.

## 4. M06 and M20 suites with the patches
- [ ] Copy `Mock_Interview_Engine` and `Course_Viva` to a scratch folder (do not edit the real repos), apply
  `patches/` there, and run each repo's own full test suite. Record pass counts before and after.
- [ ] `session_id` and per-word `confidence`: confirm whether each sender now includes them. Without them the "your English
  is fine" notice and the bad-mic note never appear (see TODO, "Still needs you").

## 5. Measurements that need data from you
- **AC-17.7 pace.** Record 20 short answers (30–60 s). Count the words by hand, note the duration. Compare to M17's pace; target within 5%.
- **Detector accuracy.** Take 30–50 real spoken answers, label by hand which of the ten presence concepts each shows, and
  compare to `detectors.py`. Report precision and recall per concept; the phrase lists have no figures today.
- **Thresholds.** The 0.25 gap, the per-measure scales, the 0.2 repetition rate, the 1.25 and 1.5 length ratios and the signal
  weights are all starting values. Tune them only on these real answers, and record the numbers used.

## Not on this list (needs decisions or other teams, not a run)
Audio retention (store, how long, which consent) · M12 (body language, live nudges, emphasis) · connecting M04/M16 ·
the pilot for AC-17.8 and AC-17.9 · Svarah clips for AC-17.12 · vernacular support (FR-17.16).
