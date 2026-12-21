"""Write plan_in_depth/bank_review.md: every reading passage and grammar item, live and draft, with its answer.

    cd Backend && .venv/Scripts/python.exe scripts/bank_review.py

For the person (or reviewer) who approves drafts: each question shows its options in the bank's order with the answer
marked, the line it rests on and why. Options are shuffled per round when shown to a student, so no question may
refer to another option ("both of the above").
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend_M17_Communication_Coach import bank, bank_approved, bank_drafts  # noqa: E402
from backend_M17_Communication_Coach import speech_shim as sp  # noqa: E402
from backend_M17_Communication_Coach.round_bank import GRAMMAR, LISTENING, READING  # noqa: E402

OUT = ROOT.parent / "plan_in_depth" / "bank_review.md"
LETTERS = "abcdef"


def status(item) -> str:
    if item in (*READING, *GRAMMAR, *LISTENING):
        return "live"
    return "approved" if item.id in bank_approved.APPROVED else "draft"


def passage(p) -> list[str]:
    out = [f"### `{p.id}` · {p.title} · {status(p)} · {len(sp.words(p.text))} words", "", *[f"> {line}" if line else ">"
                                                                                        for line in p.text.split("\n")], ""]
    for i, q in enumerate(p.questions, 1):
        out.append(f"**Q{i}** ({q.kind}) {q.ask}")
        out.append("")
        for k, o in enumerate(q.options):
            out.append(f"- ({LETTERS[k]}) {o}{'  **← answer**' if k == q.answer else ''}")
        out += ["", f"Line: \u201c{q.evidence}\u201d", ""]
        if q.why:
            out += [f"Why: {q.why}", ""]
    return out


def grammar(g) -> list[str]:
    out = [f"**`{g.id}`** · {g.kind} · {status(g)}", "", g.text, ""]
    for k, o in enumerate(g.options):
        out.append(f"- ({LETTERS[k]}) {o}{'  **← answer**' if k == g.answer else ''}")
    return [*out, "", f"Rule: {g.rule}", ""]


def main() -> None:
    reading = (*READING, *bank_drafts.DRAFT_READING)
    gram = (*GRAMMAR, *bank_drafts.DRAFT_GRAMMAR)
    lines = [
        "# Communication round: the bank, for review",
        "",
        "Made by `Backend/scripts/bank_review.py`; do not edit by hand. Live items reach students now; drafts reach "
        "nobody until their id is in `bank_approved.py`.",
        "",
        f"- Reading: {len(reading)} passages ({sum(status(p) == 'draft' for p in reading)} drafts)",
        f"- Grammar: {len(gram)} items ({sum(status(g) == 'draft' for g in gram)} drafts)",
        f"- Listening: {len(LISTENING)} passages (live)",
        f"- Approved drafts: {len(bank_approved.APPROVED)}; live pool now {len(bank.READING)} reading, "
        f"{len(bank.GRAMMAR)} grammar",
        "",
        "## Reading",
        "",
    ]
    for p in reading:
        lines += passage(p)
    lines += ["## Grammar", ""]
    for g in gram:
        lines += grammar(g)
    OUT.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(reading)} passages, {len(gram)} grammar items)")


if __name__ == "__main__":
    main()
