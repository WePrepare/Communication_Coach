"""AC-17.5 [GATE]: no feedback sentence mentions accent or states a number its facts do not, on 100 REAL model lines.

The suite only tests the filter on fixed lines. This script asks the real feedback model (the one the app uses,
`llm.build_writer()`) to phrase 100 different sets of facts, then reports two things:

  RAW    what the model got wrong BEFORE the filter (`feedback.check_line`): the rate the filter has to absorb.
  SHOWN  what a student would actually see, audited by a SECOND checker written here, not by `check_line`.
         "Zero bad lines shown" is true by construction if the audit reuses the filter, so this one does not.

HARD problems among shown lines fail the gate (accent word, no citation, a number the cited facts lack, whether written
as digits or as words, or a ratio or share such as "twice", "half", "%").
SOFT hints (loose accent words such as "sounds" or "voice", vague quantities such as "several times") never fail it; they
are listed so a person can read them. The fact sets are synthetic: same shapes and labels `coach.py` builds, invented values.
They are seeded, so the same seed gives the same 100 sets. No student data is sent anywhere.

    .venv\\Scripts\\python scripts\\measure_feedback.py --dry-run          # show the fact sets, call nothing
    .venv\\Scripts\\python scripts\\measure_feedback.py --out feedback.json

Needs a model key in YOUR environment (GROQ_API_KEY[S] or NVIDIA_API_KEY[S]); this script never reads or prints one.
With none, it says so and exits 2: it never reports a pass it did not measure.
Exit code: 0 PASS · 1 FAIL · 2 cannot run (no model) · 3 INCONCLUSIVE (too few lines, or too many failed calls).
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from collections import Counter
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend_M17_Communication_Coach import feedback as fb  # noqa: E402
from backend_M17_Communication_Coach.coach import LABEL  # noqa: E402

MIN_RAW_LINES = 100          # AC-17.5 says 100 lines; fewer than that proves nothing
MAX_ERROR_SHARE = 0.10       # more failed calls than this and the run says nothing about the model

BOOLEAN = ("ramble_flag", "unfinished_ending", "short_answer", "recovered_after_cut_in", "signposts", "states_result")
NUMERIC = {                  # measure -> (low, high, decimals); values invented, shapes as `coach._fmt` writes them
    "fillers_per_100w": (0, 15, 1), "hedges_per_100w": (0, 10, 1), "pauses_over_1500ms": (0, 9, 0),
    "time_to_first_word_ms": (300, 9000, -2), "pace_wpm": (70, 220, 0), "run_on_sentences": (0, 6, 0),
    "reasons_given": (0, 6, 0), "restarts": (0, 8, 0), "mean_sentence_words": (6, 40, 1),
    "word_count": (20, 400, 0), "sentence_count": (2, 30, 0), "ownership_share": (0, 1, 1),
}

NUM = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")
CITE = re.compile(r"\[(\d+)\]")
ACCENT_SOFT = re.compile(r"\b(sounds?|sounded|voice|tone|dialect|fluen\w*|native|non-native|english|indian|british|american|"
                         r"heavy|thick|articulat\w*)\b", re.IGNORECASE)
DERIVED = re.compile(r"\b(times|dozen|several|couple)\b", re.IGNORECASE)     # vague quantities: read them, no verdict
# Numbers written as words, read here on their own (not by `feedback.py`'s parser) so the audit stays a second opinion.
SPELLED = {w: float(i) for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen twenty".split())} | {w: float(10 * i) for i, w in enumerate(
        "thirty forty fifty sixty seventy eighty ninety".split(), 3)}
ONE_AS_A_NUMBER = re.compile(r"\b(?:by|to|from|than|just|only) one\b|\bone (?:more|fewer|less|extra)\b", re.IGNORECASE)
RATIO = re.compile(r"%|\b(twice|thrice|double[ds]?|halved?|half|triple[ds]?|percent|per cent)\b", re.IGNORECASE)


def _fmt(v: float | bool) -> str:           # the same rule as `coach._fmt`
    return ("yes" if v else "no") if isinstance(v, bool) else f"{v:g}"


def _value(rng: random.Random, measure: str) -> float | bool:
    if measure in BOOLEAN:
        return rng.random() < 0.5
    lo, hi, dp = NUMERIC[measure]
    if dp < 0:                               # a step, for millisecond-sized values
        step = 10 ** -dp
        return float(rng.randrange(int(lo), int(hi) + 1, step))
    v = rng.uniform(lo, hi)
    return float(round(v, dp)) if dp else float(round(v))


def fact_sets(n: int = 100, seed: int = 17) -> list[list[fb.Fact]]:
    """`n` sets of numbered facts in the two shapes `coach.attempt` writes. Edge cases first, then seeded random ones."""
    rng = random.Random(seed)
    measures = [m for m in LABEL if m in BOOLEAN or m in NUMERIC]
    sets: list[list[str]] = [
        [f"{LABEL['fillers_per_100w']}: 7.4 (was 11.1)"],
        [f"{LABEL['pauses_over_1500ms']}: 0 (was 0)"],
        [f"{LABEL['time_to_first_word_ms']}: 6200 (was 2400)", f"{LABEL['pace_wpm']}: 96 (was 140)"],
        [f"{LABEL['pace_wpm']}: not measured this time", f"{LABEL['fillers_per_100w']}: not measured this time"],
        [f"{LABEL['ramble_flag']}: no (was yes)", f"{LABEL['states_result']}: yes (was no)"],
        [f"{LABEL[m]}: 9 (was 3)" for m in ("restarts", "run_on_sentences", "hedges_per_100w", "pauses_over_1500ms")],
    ]
    while len(sets) < n:
        picked = rng.sample(measures, rng.randint(1, 4))
        texts = []
        for m in picked:
            if rng.random() < 0.1:
                texts.append(f"{LABEL[m]}: not measured this time")
            else:
                texts.append(f"{LABEL[m]}: {_fmt(_value(rng, m))} (was {_fmt(_value(rng, m))})")
        sets.append(texts)
    return [[fb.make_fact(i, t) for i, t in enumerate(texts, 1)] for texts in sets[:n]]


def _numbers(text: str) -> set[float]:
    return {float(x.replace(",", "")) for x in NUM.findall(text)}


def hard_problems(line: str, facts: list[fb.Fact]) -> list[str]:
    """The gate's own checks, written separately from `feedback.check_line` so a broken filter cannot hide itself."""
    by_id = {f.id: f for f in facts}
    cited = [int(c) for c in CITE.findall(line)]
    if not cited or any(c not in by_id for c in cited):
        return ["no citation"]
    out = []
    if fb.ACCENT.search(line):
        out.append("accent")
    allowed = set().union(*(_numbers(by_id[c].text) for c in cited))
    body = CITE.sub("", line)
    if any(x not in allowed for x in _numbers(body)) or any(v not in allowed for v in _spelled(body)):
        out.append("number its facts lack")
    if RATIO.search(body):
        out.append("ratio or share its facts lack")
    return out


def _spelled(body: str) -> set[float]:
    """Numbers written as words ("six", "ninety"), plus "one" where it counts (a pronoun is not a number)."""
    found = {SPELLED[w] for w in re.findall(r"[a-z]+", body.lower()) if w in SPELLED and w != "one"}
    if ONE_AS_A_NUMBER.search(body):
        found.add(1.0)
    return found


def soft_hints(line: str) -> list[str]:
    body = CITE.sub("", line)
    return [f"accent-ish: {m.group(0)!r}" for m in ACCENT_SOFT.finditer(body)] + \
           [f"derived number: {m.group(0)!r}" for m in DERIVED.finditer(body)]


def _with_retry(generate: Callable, facts: list[fb.Fact], retries: int, sleep: Callable[[float], None]) -> list[str]:
    for attempt in range(retries + 1):
        try:
            return generate(facts)
        except Exception:  # noqa: BLE001 - a failed call is counted below, never swallowed silently
            if attempt == retries:
                raise
            sleep(2.0 * (attempt + 1))
    return []


def _error_name(exc: Exception) -> str:
    code = getattr(exc, "code", None)        # an HTTP status, never a URL or a key
    return f"{type(exc).__name__}{f' {code}' if code else ''}"


class Recorder:
    """Wraps the HTTP call `llm.build_writer(post=...)` makes, and remembers the last reply's SHAPE (the start of the
    text, why the model stopped, token use) so a reply that failed to parse can be diagnosed. It is handed the key by
    the caller, passes it straight through, and never stores or prints it."""

    def __init__(self, post: Callable[..., dict]):
        self._post, self.last = post, None

    def __call__(self, url: str, key: str, body: dict, timeout: float) -> dict:
        self.last = None                                   # a call that raises (HTTP 429...) leaves no reply
        got = self._post(url, key, body, timeout)
        choice = (got.get("choices") or [{}])[0]
        text = (choice.get("message") or {}).get("content") or ""
        self.last = {"finish_reason": choice.get("finish_reason"), "usage": got.get("usage"),
                     "max_tokens_asked": body.get("max_tokens"), "chars": len(text),
                     "head": text[:300], "tail": text[-120:] if len(text) > 300 else ""}
        return got


def reply_shape(reply: dict | None) -> str:
    """One word for what a failed reply looked like."""
    if reply is None:
        return "no reply (the call itself failed)"
    text = (reply["head"] or "").lstrip()
    if not text:
        return "empty reply" + (" (cut at the token limit)" if reply["finish_reason"] == "length" else "")
    if reply["finish_reason"] == "length":
        return "cut off at the token limit"
    if text.startswith("```"):
        return "wrapped in a code fence"
    if not text.startswith("["):
        return "prose or an object, not a list"
    return "starts like a list but is not valid JSON"


def run(sets: list[list[fb.Fact]], generate: Callable[[list[fb.Fact]], list[str]], *,
        check: Callable[[str, list[fb.Fact]], str | None] = fb.check_line, delay: float = 0.0, retries: int = 2,
        sleep: Callable[[float], None] = time.sleep, say: Callable[[str], None] = lambda _s: None,
        last_reply: Callable[[], dict | None] = lambda: None) -> dict:
    records, raw_reasons, errors, shapes = [], Counter(), Counter(), Counter()
    raw_total = shown_total = fallbacks = empty = 0
    hard_shown: list[dict] = []
    hints: list[dict] = []
    for i, facts in enumerate(sets, 1):
        rec: dict = {"set": i, "facts": [f.text for f in facts], "raw": [], "shown": [], "cut": [], "error": None}
        try:
            raw = _with_retry(generate, facts, retries, sleep)
        except Exception as exc:  # noqa: BLE001
            rec["error"] = _error_name(exc)
            errors[rec["error"]] += 1
            rec["reply"] = last_reply()
            shapes[reply_shape(rec["reply"])] += 1
            records.append(rec)
            say(f"  set {i:3}/{len(sets)}  ERROR {rec['error']}: {reply_shape(rec['reply'])}")
            continue
        rec["raw"] = raw
        raw_total += len(raw)
        empty += not raw
        for line in raw:
            reason = check(line, facts)
            if reason is None:
                rec["shown"].append(line)
                for problem in hard_problems(line, facts):
                    hard_shown.append({"set": i, "line": line, "problem": problem})
                for hint in soft_hints(line):
                    hints.append({"set": i, "line": line, "hint": hint})
            else:
                rec["cut"].append({"line": line, "reason": reason})
                raw_reasons[reason] += 1
        shown_total += len(rec["shown"])
        fallbacks += not rec["shown"]        # all cut or none given: the student sees numbers only
        records.append(rec)
        say(f"  set {i:3}/{len(sets)}  {len(raw)} lines, {len(rec['shown'])} shown")
        if delay:
            sleep(delay)
    calls = len(sets)
    failed = sum(errors.values())
    out = {"sets": calls, "failed_calls": failed, "errors": dict(errors), "failed_reply_shapes": dict(shapes),
           "raw_lines": raw_total,
           "raw_cut": sum(raw_reasons.values()), "raw_cut_by_reason": dict(raw_reasons),
           "shown_lines": shown_total, "sets_with_no_model_line_shown": fallbacks,
           "sets_with_empty_reply": empty, "hard_problems_shown": hard_shown, "soft_hints_shown": hints,
           "records": records}
    if raw_total < MIN_RAW_LINES or failed > MAX_ERROR_SHARE * calls:
        out["verdict"] = "INCONCLUSIVE"
    else:
        out["verdict"] = "FAIL" if hard_shown else "PASS"
    return out


def summary(rep: dict, model: str = "?") -> str:
    raw, cut = rep["raw_lines"], rep["raw_cut"]
    share = f"{100 * cut / raw:.1f}%" if raw else "n/a"
    lines = [
        f"AC-17.5 feedback audit · model {model} · {rep['sets']} fact sets",
        f"  calls failed:             {rep['failed_calls']} {rep['errors'] or ''}",
        f"    what failed replies were: {rep['failed_reply_shapes'] or 'n/a'}",
        f"  RAW lines from the model: {raw}; cut by the filter: {cut} ({share})",
        f"    by reason:              {rep['raw_cut_by_reason'] or 'none'}",
        f"  SHOWN lines:              {rep['shown_lines']}; sets where no model line survived (numbers only): "
        f"{rep['sets_with_no_model_line_shown']}",
        f"  HARD problems in shown:   {len(rep['hard_problems_shown'])}   (the gate: must be 0)",
        f"  SOFT hints in shown:      {len(rep['soft_hints_shown'])}   (read these; they do not fail the gate)",
    ]
    for item in rep["hard_problems_shown"][:10]:
        lines.append(f"    HARD set {item['set']}: {item['problem']}: {item['line']}")
    for item in rep["soft_hints_shown"][:10]:
        lines.append(f"    soft set {item['set']}: {item['hint']}: {item['line']}")
    note = {"PASS": "", "FAIL": "  A line that should have been cut was shown: fix the filter before anything else.",
            "INCONCLUSIVE": f"  Fewer than {MIN_RAW_LINES} lines, or more than {int(MAX_ERROR_SHARE * 100)}% of calls "
                            "failed: this run says nothing about the model. Fix the cause and run again."}[rep["verdict"]]
    lines.append(f"VERDICT: {rep['verdict']}.{note}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sets", type=int, default=100)
    ap.add_argument("--seed", type=int, default=17)
    ap.add_argument("--delay", type=float, default=0.5, help="seconds between calls, to stay inside rate limits")
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--out", help="write the full per-set record (lines, cuts, hints) as JSON")
    ap.add_argument("--dry-run", action="store_true", help="show the fact sets and call nothing")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # model text on a Windows console
    sets = fact_sets(args.sets, args.seed)
    if args.dry_run:
        print(f"{len(sets)} fact sets (seed {args.seed}); the first five:")
        for s in sets[:5]:
            print("  " + " | ".join(f"[{f.id}] {f.text}" for f in s))
        return 0

    from backend_M17_Communication_Coach import llm  # noqa: PLC0415 - only when a model is wanted
    recorder = Recorder(llm._post)  # noqa: SLF001 - the app's own HTTP call, wrapped so a bad reply can be looked at
    generate = llm.build_writer(post=recorder)
    if generate is None:
        print("No model configured: set GROQ_API_KEY (or NVIDIA_API_KEY) in your environment, then run again.\n"
              "Nothing was sent and nothing was measured.")
        return 2
    from ai_core.models import resolve  # noqa: PLC0415
    route = resolve("generation", job_env="M17_MODEL_FEEDBACK")
    model = getattr(route, "model", "?")
    print(f"Asking {model} to phrase {len(sets)} fact sets (about {len(sets) * args.delay:.0f} s of pauses)...")
    rep = run(sets, generate, delay=args.delay, retries=args.retries, say=print, last_reply=lambda: recorder.last)
    rep["model"], rep["seed"] = model, args.seed
    print(summary(rep, model))
    if args.out:
        Path(args.out).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Full record written to {args.out}")
    return {"PASS": 0, "FAIL": 1, "INCONCLUSIVE": 3}[rep["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
