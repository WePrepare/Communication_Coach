# M17 — TODO · Communication Coach

> **Completion: 0%** — 0 of 17 functional requirements met. **No repository.** The spec is written and, for several modules, reviewed; nothing is built. The requirement count is the spec's own, so this is a measure of scope ahead rather than of progress behind.
>
> _Method: `(met + ½ × partial) ÷ total`, counted from the spec, 2026-08-28. One measure applied the same way to all nineteen modules so they compare; it counts requirements, not screens or gates._

Task list for taking **M17 — Communication Coach** to 100% of [M17_Communication_Coach.md](M17_Communication_Coach.md).

> **This is the branch that holds the plan.** The `todo` branch carries the
> spec and this list and nothing else, so the module's own history stays
> about its code. Sync it here when something lands.

> **Read this first when starting a session on M17.** It is the running state of
> the module: what is done, what is next, and what is deliberately deferred.
> Update it as things land — a stale list is worse than no list, because the
> next session trusts it.

- **Repo:** `Communication_Coach`

Legend: ✅ done · 🟡 partly done · ⬜ not started

---

### 2026-10-05 — from the voice research (M11, Revision 2)

- "Hear yourself" and every item that plays the student's own audio (FR-17.1)
  need M11's per-turn audio, stored with consent (FR-11.19; Revision 2 day 12).
- The "pause instead of filler" drill — a soft beep on every filler — needs
  fillers detected as they are said. The browser's recogniser deletes most of
  them (M12's Trap 1), so it cannot drive the beep; the drill waits on M12's
  choice of a verbatim transcription.

---

## 0. Ideas and scouting

Things worth building that did not come from the spec — usually from reading
somebody else's implementation. **New ideas go at the top of this section.**

The rule we keep arriving at: borrow a **technique**, not a **component**. The
platform's contracts — character offsets, per-fact provenance, permanent
evidence — are more demanding than general-purpose tools assume, so integration
usually costs more than reimplementing the one idea we actually wanted.

_Nothing scouted for this module yet._

---

## 1. Where the module stands

| | |
|---|---|
| Status | **Not started.** No code exists — no backend, no frontend, no tests. |
| Spec | Written, and the source of every row below. |
| Scope | 17 functional requirements (10 of them P0), 11 acceptance metrics (5 release-blocking), 13 edge cases. |

Everything below is ⬜ because nothing is built. That is the honest state and
it is worth writing down rather than leaving three sections saying
_To fill in._ — the point of this list is that the next session can start from
it instead of re-reading a six-hundred-line spec.

---

## 2. Functional requirements

Spec §4, verbatim. This is the authoritative list.

| FR | | Priority |
|---|---|---|
| FR-17.1 | ⬜ Every coaching item carries a transcript span or audio timestamp | P0 |
| FR-17.2 | ⬜ Cap: 1 primary + 2 secondary coaching items per session | P0 |
| FR-17.3 | ⬜ Fused delivery + content timeline per answer | P0 |
| FR-17.4 | ⬜ "Hear your moments" clip generation | P0 |
| FR-17.5 | ⬜ STAR rebuild constrained to the student's own words | P0 |
| FR-17.6 | ⬜ Missing STAR components left as blanks, never invented | P0 |
| FR-17.7 | ⬜ Nine drill types, each ≤ 10 minutes | P1 |
| FR-17.8 | ⬜ Drills use the student's own material where available | P1 |
| FR-17.9 | ⬜ Re-record flow with immediate before/after comparison | P1 |
| FR-17.10 | ⬜ Never coach accent or native-likeness | P0 |
| FR-17.11 | ⬜ Respect the speech-disability declaration everywhere | P0 |
| FR-17.12 | ⬜ Real-time nudges only in Practice/drill modes | P0 |
| FR-17.13 | ⬜ Personal baselines after ≥3 sessions; typical ranges before | P0 |
| FR-17.14 | ⬜ Longitudinal improvement tracking with trend, not session delta | P1 |
| FR-17.15 | ⬜ Explicit "your English is fine" message when true | P1 |
| FR-17.16 | ⬜ Vernacular scaffolding in Practice mode | P2 |
| FR-17.17 | ⬜ Recovery-phrase bank for buying thinking time | P1 |

---

## 3. Acceptance gates

Spec §13. A **[GATE]** is release-blocking; the rest are tracked.

| AC | | Target |
|---|---|---|
| AC-17.1 **[GATE]** | ⬜ Every coaching item has resolvable evidence | 100% |
| AC-17.2 **[GATE]** | ⬜ Coaching items per session | ≤ 3, exactly 1 primary |
| AC-17.3 **[GATE]** | ⬜ Accent/native-likeness coaching | 0 instances |
| AC-17.4 **[GATE]** | ⬜ Disability declaration suppresses everywhere | end-to-end test |
| AC-17.5 **[GATE]** | ⬜ STAR rebuild word overlap | ≥ 0.80, 100% of rebuilds |
| AC-17.6 | ⬜ Students who reduce filler density over 3 sessions | ≥ 50% |
| AC-17.7 | ⬜ Students who complete ≥1 drill | ≥ 45% |
| AC-17.8 | ⬜ Drill completion rate once started | ≥ 75% |
| AC-17.9 | ⬜ "This feedback was specific to me" (survey) | ≥ 85% |
| AC-17.10 | ⬜ Structure score improvement over 5 sessions | ≥ 0.5 levels mean |
| AC-17.11 | ⬜ Coaching-item distribution across L1 groups | no significant difference |

---

## 4. Edge cases

Spec §12. Listed in full, because several are one afternoon each and are the
difference between a demo and a product.

| EC | | Expected behaviour |
|---|---|---|
| EC-17.1 | ⬜ Text-mode session (no audio) | Language/structure coaching only; delivery section absent with an explanation |
| EC-17.2 | ⬜ Disability declared | Disfluency channel fully suppressed; no gap in the report is explained to anyone |
| EC-17.3 | ⬜ Fewer than 3 sessions | Typical-range bands, labelled; no "your usual" comparisons |
| EC-17.4 | ⬜ Student is already excellent | Coaching shifts to nuance (emphasis, closing strength); never manufacture a problem |
| EC-17.5 | ⬜ Answer too short to analyse (< 8 s) | Skipped; not counted in baselines |
| EC-17.6 | ⬜ Answer entirely in Hindi | Structure coaching applies; filler lexicon switches; no language penalty |
| EC-17.7 | ⬜ STAR rebuild overlap < 0.80 | Rebuild suppressed; labelled segments shown instead |
| EC-17.8 | ⬜ No Result in any story, ever | Becomes the primary coaching item — it's the most common and most costly gap |
| EC-17.9 | ⬜ Low ASR confidence but clear speech (bad mic) | Mic issue detected → suggest the fix; **never** coached as intelligibility |
| EC-17.10 | ⬜ Student disputes a filler count | Play the clips; if wrong, flag the detector and exclude the turn |
| EC-17.11 | ⬜ Drill makes a metric worse | Reported honestly with the "that's normal" framing; trend uses the session baseline, not the drill |
| EC-17.12 | ⬜ Student opts out of communication coaching | Fully respected; the section disappears; scores unaffected |
| EC-17.13 | ⬜ Same coaching item three sessions running | Change the framing and the drill; if still unmoved, escalate to M16 as a plateau |

---

## 5. Data model

Spec §5 declares 8 types. None exist.

| Type | | |
|---|---|---|
| `CoachingItem` | ⬜ | Not written |
| `CoachEvidence` | ⬜ | Not written |
| `FusedTimeline` | ⬜ | Not written |
| `TimelineSegment` | ⬜ | Not written |
| `STARRebuild` | ⬜ | Not written |
| `Drill` | ⬜ | Not written |
| `DrillAttempt` | ⬜ | Not written |
| `CommunicationProfile` | ⬜ | Not written |

---

## 6. Deferred — inter-module

Not gaps in this module. Each needs a module that is not built or not wired
yet, and each is listed so it is not mistaken for an oversight.

The spec names **M12, M13, M16, M19**. Until those are wired, anything
depending on them is blocked rather than unstarted, and the distinction
matters: one is work waiting to be done and the other is work that cannot
begin.

---

## 7. First moves

When work begins, the order that has worked on M01 and M02:

1. **The manifest and the ports.** `module.json` with `depends_on` declaring
   every upstream as OPTIONAL, each with an `on_missing` sentence a student
   can act on. Rule 2: a missing dependency narrows scope, never quality, and
   never silently.
2. **Identity before endpoints.** Router-level `enforce_access` on
   `ai_core.identity`, so no route can be written without it. A per-route
   check is the one somebody omits on the sixteenth endpoint, and the
   sixteenth endpoint is the one that leaks.
3. **The P0 that carries the module's name**, not the easiest one.
4. **Contract gates from the first commit** — every route has a client, every
   hook has a screen, every response field is declared on the frontend. M01
   shipped ten routes nobody could reach before these existed.
5. **A golden corpus before the third extraction fix**, not after. On M02 it
   found four real bugs within an hour of existing.

