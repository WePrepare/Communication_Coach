# Moving M06 and M20 onto `ai_core.speech` (for their owners, on their next Platform_Core bump)

Written 2026-11-12 from reading `Mock_Interview_Engine` and `Course_Viva` on `main`. M17 edits neither repo.
Proof the merge is faithful: `_proposed_core/tests/test_speech.py` runs the ORIGINAL `delivery.py` and
`speaking.py` against `ai_core.speech` on the modules' own test texts plus 1,500 seeded random texts each.
Every count agrees except the two deliberate differences below.

## Both modules
- Delete the duplicated lists/regexes (`_VOCAL`, `_LEXICAL`, `_PHRASES`, `_LIKE_FILLER`, `_DANGLING`, ...) and import from `ai_core.speech`.
- `fillers_in` is identical in both. M06's `Delivery.fillers` and M20's `measure()["fillers"]` keep their shape; keep the
  dict ORDER (M06's `top` filler is `Counter.most_common`, which breaks ties by insertion order). `speech.fillers_in` preserves it.
- Store `speech.COUNTER_VERSION` beside every stored count so trends can break at a change (EC-17.7).

## M06 `delivery.py`
- `analyse`: `fillers = speech.fillers_in(text)`; `repeats = len(speech.repeat_spans(text, unsure))`;
  `restarts = len(speech.restart_spans(text))`; `wpm = speech.pace_wpm(words, duration_s*1000, **speech.M06_PACE)`.
- **DIFFERENCE 1 (fix):** an empty answer longer than 3 s gave `wpm=0.0`; it is now `None` (rule 2).
- **DIFFERENCE 2 (fix):** `Delivery.filler_rate` returned `0.0` with no words; use `speech.per_100(...)`, which returns `None`.
  Callers that compare `filler_rate >= FILLER_RATE` need a `None` guard (`note()` already returns early below `MIN_WORDS`).
- `note`, `live_note`, `summarise` stay in M06 (wording is M06's).

## M20 `speaking.py`
- `fillers_in`, `hedges_in`, `framing`, `unfinished` become re-exports of `ai_core.speech`. `measure` keeps its shape;
  `wpm = speech.pace_wpm(words, duration_ms, **speech.M20_PACE)` (output identical).
- `summary`, `trend` stay in M20.

## Decisions for the platform (NOT made by this merge)
1. **Pace gate.** M06: more than 3 s, one decimal. M20: 2 s or more, whole number. Kept as `M06_PACE` / `M20_PACE`. M17 uses `M20_PACE`.
   One gate would put one number on the platform; changing it moves stored values, so it is a `COUNTER_VERSION` bump.
2. **Hedge double count.** `hedges_in("I'm not sure")` is 2 (both "i'm not sure" and "not sure" are in the list). M20 has always
   done this; pinned by `test_quirk_one_im_not_sure_counts_twice_as_m20_always_has`. Fix = remove the overlap = version bump.
3. **Repeats/restarts** exist only in M06 today. M20 could report them; M17 does.
