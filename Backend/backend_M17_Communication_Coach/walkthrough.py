"""After a round: a walk through each part, led by what did not land. Computed in code, never by a model (rule 4).

Every point quotes what it rests on: the student's own words, or the passage line the answer came from (rule 1). Each
part keeps its own counts and nothing is added up (rule 5). Speaking and the conversation are also set against the
student's previous round, the only baseline M17 ever uses: their own.

The thresholds for the conversation are starting values, to be tuned on real rounds.
"""
from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from sqlmodel import Session, col, select

from . import parts as question_parts
from . import speech_shim as sp
from .bank import BY_ID
from .compare import compare
from .drills import BY_ID as DRILLS
from .measures import FLUENCY
from .round_bank import CONVERSATION_REPLIES, NO_ERROR, GrammarItem, Passage, Question
from .rounds import NO_TOTAL, PARTS, _lines, _partner, _parts
from .tables import M17Round, M17RoundPart, M17Turn

DISPOSITION = "coaching"
SHORT_REPLY_WORDS = 5
LOW_SHARE, HIGH_SHARE = 0.35, 0.75          # starting values
TITLE = {"speaking": "Speaking", "listening": "Listening", "reading": "Reading", "grammar": "Grammar",
         "conversation": "Conversation"}

#: How to catch each kind of question next time: the same advice a good verbal-section coach gives.
KIND_TIP = {
    "detail": "The answer is said in so many words. Find the line about the thing the question names, and match it; "
              "an option that sounds right but is not in the passage is the usual trap.",
    "main_idea": "Pick the option that covers the whole passage, not one paragraph. Too narrow (one detail) and too "
                 "broad ('always', 'every') are the usual wrong answers.",
    "inference": "It is not said outright; it must follow from a line. Ask: if this line is true, what else has to "
                 "be true? Reject options that need something the passage never says.",
    "vocabulary": "Read the sentence before and after: the meaning in context usually comes from a contrast "
                  "('strengths' against 'only habits') or an example right beside it.",
    "attitude": "Look at the writer's own words for things (praise, doubt, warning, 'not all bad'), not at the "
                "topic. Extreme options are rarely the writer's view.",
    "purpose": "Ask why the writer put this example in: to illustrate, to contrast, or to warn. Look at the sentence "
               "it supports.",
    "application": "Find the passage's own advice first, then pick the option that does exactly that; options that "
                   "repeat the mistake the passage describes are the trap.",
}

#: What each measure's change means for the next round, and the drill that practises it.
MEASURE_TIP = {
    "fillers_per_100w": ("Pause instead of filling: a second of silence sounds surer than 'um'.", "pause_dont_fill"),
    "pauses_over_1500ms": ("Long pauses mid-answer: say what you are going to do ('Two things: ...') before you "
                           "think through it.", "buy_thinking_time"),
    "time_to_first_word_ms": ("A longer wait before starting: a short opener ('Let me think about that for a "
                              "second') holds the floor while you think.", "buy_thinking_time"),
    "hedges_per_100w": ("More 'I think' and 'maybe' than last time: say the answer plainly, then qualify it once.",
                        "answer_first"),
    "restarts": ("More restarts than last time: finish the sentence you began, even if it is not perfect.",
                 "pause_dont_fill"),
    "run_on_sentences": ("More run-on sentences than last time: stop after a point.", "three_sentences"),
    "mean_wait_ms": ("A longer wait before your replies than last time.", "buy_thinking_time"),
}
COMPARED = ("fillers_per_100w", "pauses_over_1500ms", "time_to_first_word_ms", "hedges_per_100w", "restarts",
            "run_on_sentences")
LABEL = {"fillers_per_100w": "Fillers per 100 words", "pauses_over_1500ms": "Pauses over 1.5 seconds",
         "time_to_first_word_ms": "Wait before the first word", "hedges_per_100w": "Hedges per 100 words",
         "restarts": "Restarts", "run_on_sentences": "Run-on sentences", "mean_wait_ms": "Wait before a reply"}
_WHY_PART = re.compile(r"^\s*why\b", re.IGNORECASE)
KIND_TITLE = {"detail": "Detail questions", "main_idea": "Main-idea questions", "inference": "Inference questions",
              "vocabulary": "Meaning-in-context questions", "attitude": "Questions on the writer's attitude",
              "purpose": "Questions on why the writer says something",
              "application": "Questions that apply the passage's advice"}


def _bare(text: str) -> str:
    """For a sentence that carries on after it: no closing full stop, question mark or quote of its own."""
    return text.strip().rstrip(".?!\u201d\"").rstrip(".?!").strip()


def _drill(drill_id: str | None) -> dict | None:
    d = DRILLS.get(drill_id or "")
    return {"id": d.id, "name": d.name} if d else None


def _point(title: str, *, lines: list[str] | None = None, quote: str | None = None, why: str | None = None,
           tip: str | None = None, drill: str | None = None) -> dict:
    return {"title": title, "lines": lines or [], "quote": quote, "why": why or None, "tip": tip, "drill": _drill(drill)}


def _fmt(value: float | int | None, unit: str = "") -> str:
    if value is None:
        return "not measured"
    if unit == "ms":
        return f"{value / 1000:.1f} s"
    return str(round(value, 1)) if isinstance(value, float) else str(value)


def _previous(db: Session, rnd: M17Round, part: str) -> tuple[M17Round, M17RoundPart] | None:
    """The student's most recent earlier round in which this part was done."""
    rows = db.exec(select(M17Round).where(M17Round.candidate_id == rnd.candidate_id, M17Round.id != rnd.id,
                                          M17Round.number < rnd.number)
                   .order_by(col(M17Round.number).desc())).all()
    for r in rows:
        found = _parts(db, r).get(part)
        if found is not None and found.status == "done":
            return r, found
    return None


def _not_done(part: str, row: M17RoundPart | None, partner: str) -> dict:
    status = row.status if row else "not_done"
    word = "skipped" if status == "skipped" else "not done"
    return {"part": part, "title": TITLE[part], "status": status, "headline": f"{TITLE[part]} was {word} this round.",
            "missed": [], "landed": [], "facts": [], "drill": None,
            "say": f"We {'skipped' if status == 'skipped' else 'did not get to'} {part} this time. It counts against "
                   f"nothing."}


# ---------------------------------------------------------------- speaking
def _speaking(db: Session, rnd: M17Round, row: M17RoundPart, measures_of: Callable, fluency_off: bool) -> dict:
    turn = db.get(M17Turn, row.turn_pk) if row.turn_pk else None
    prompt = row.result.get("prompt", "")
    text = turn.text if turn else ""
    got = measures_of(db, turn.id) if turn else {}
    found = question_parts.check(prompt, text)
    covered = [p for p in found if p.state != "missed"]
    missed, landed = [], []
    for p in found:
        if p.state == "missed":
            missed.append(_point(f"You didn't take up \u201c{p.text}\u201d",
                                 lines=[f"The question asked {len(found)} things; your answer used none of the words "
                                        f"of this one."],
                                 tip="Say the parts back before you start (\u201cWhat it's like, and why it works for "
                                     "me: ...\u201d), then answer them in that order.", drill="signpost"))
        elif p.state == "covered":
            landed.append(f"You took up \u201c{p.text}\u201d.")
    reasons = got.get("reasons_given")
    why_parts = [p for p in found if _WHY_PART.match(p.text)]
    if why_parts and all(p.state != "missed" for p in why_parts) and reasons is not None and reasons.value == 0:
        missed.append(_point("A 'why' was asked, and no reason was given",
                             tip="A why-part needs a 'because' or a 'so that' in the answer.", drill="answer_first"))
    elif reasons is not None and reasons.value:
        landed.append("You gave a reason, which is what a 'why' wants.")
    sentences = [s.of(text).strip() for s in sp.sentence_spans(text)]
    if (m := got.get("unfinished_ending")) and m.value:
        missed.append(_point("The answer trailed off", quote=sentences[-1] if sentences else None,
                             tip="Land on a closing sentence that sums up: \u201cSo that's why ...\u201d.",
                             drill="sixty_seconds"))
    elif text:
        landed.append("You finished the answer cleanly.")
    if (m := got.get("ramble_flag")) and m.value and m.spans:
        a, b = m.spans[0]
        missed.append(_point("A sentence ran on", quote=text[a:b][:240],
                             tip="Break it where you say 'and' or 'so' for the third time.", drill="three_sentences"))
    if (m := got.get("short_answer")) and m.value:
        missed.append(_point("A very short answer (under ten words)", quote=text,
                             tip="After the first sentence, add one example or one reason.", drill="sixty_seconds"))
    before = _previous(db, rnd, "speaking")
    if before and before[1].turn_pk and turn is not None:
        names = [n for n in COMPARED if not (fluency_off and n in FLUENCY)]
        for d in compare(measures_of(db, before[1].turn_pk), got, names):
            unit = "ms" if d.measure.endswith("_ms") else ""
            change = f"{LABEL[d.measure]}: {_fmt(d.before, unit)} in round {before[0].number}, {_fmt(d.after, unit)} now"
            if d.verdict == "worse":
                tip, drill = MEASURE_TIP[d.measure]
                missed.append(_point(change, tip=tip, drill=drill))
            elif d.verdict == "better":
                landed.append(change + ".")
    shows = ("word_count", "pace_wpm", "time_to_first_word_ms", "pauses_over_1500ms", "fillers_per_100w")
    facts = [{"name": k, "value": got[k].value, "unit": got[k].unit, "note": got[k].note} for k in shows
             if k in got and not (fluency_off and k in FLUENCY)]
    headline = (f"{len(covered)} of {len(found)} parts of the question taken up" if len(found) > 1
                else f"{len(sp.words(text))} words")
    say = (f"On the speaking question, you took up {len(covered)} of the {len(found)} parts."
           if len(found) > 1 else "On the speaking question:")
    if missed:
        say += f" The thing to look at: {_bare(missed[0]['title'])}."
    else:
        say += " Everything it asked for was there."
    return {"part": "speaking", "title": TITLE["speaking"], "status": "done", "headline": headline,
            "question": prompt, "answer": text, "modality": row.result.get("modality"), "turn_id": row.result.get("turn_id"),
            "missed": missed, "landed": landed, "facts": facts, "say": say}


# ---------------------------------------------------------------- listening and reading
def _choices(rnd: M17Round, part: str, row: M17RoundPart) -> dict:
    r = row.result
    passage = BY_ID.get(rnd.picks.get(part, ""))
    questions: tuple[Question, ...] = passage.questions if isinstance(passage, Passage) else ()
    missed, landed = [], []
    for i, it in enumerate(r.get("items", [])):
        q = questions[i] if i < len(questions) else None
        if it["right"]:
            landed.append(it["ask"])
            continue
        chosen = "Not answered." if it["chosen"] is None else f"You chose: \u201c{it['options'][it['chosen']]}\u201d"
        # Older submissions did not save explanations. Only use a bank explanation
        # when it still describes the exact question, options and evidence shown.
        matches = (q is not None and q.ask == it["ask"] and q.evidence == it.get("evidence")
                   and sorted(q.options) == sorted(it["options"])
                   and q.options[q.answer] == it["options"][it["answer"]])
        kind = it.get("kind", q.kind if q and matches else None)
        missed.append(_point(it["ask"], lines=[chosen, f"The answer: \u201c{it['options'][it['answer']]}\u201d"],
                             quote=it.get("evidence"), why=it.get("why", q.why if q and matches else None),
                             tip=KIND_TIP.get(kind)))
        missed[-1]["kind"] = kind
    right, of, answered = r.get("right", 0), r.get("of", 0), r.get("answered", 0)
    headline = f"{right} of {of} right" + (f" \u00b7 {of - answered} not answered" if answered < of else "")
    facts = []
    if (first_round := rnd.picks.get("seen_before", {}).get(part)) is not None:
        facts.append(f"You had this passage in round {first_round}, so what you remembered counts here too: it is "
                     "marked as a repeat, and not compared with a new one.")
    if part == "listening":
        facts.append(f"Heard {r.get('replays', 0) + 1} time{'s' if r.get('replays', 0) else ''}."
                     if r.get("heard", True) else "Read, not heard: no voice was available.")
    elif r.get("reading_wpm"):
        facts.append(f"Read at about {r['reading_wpm']} words a minute ({r.get('words')} words).")
    word = "listening" if part == "listening" else "reading"
    if missed:
        first = missed[0]
        answer_text = _bare(first["lines"][1].removeprefix("The answer: ").strip("\u201c\u201d"))
        say = (f"In {word}, {right} of {of} landed. The one to look at: {_bare(first['title'])}? The answer was: "
               f"{answer_text}, from the line: {_bare(first['quote'] or '')}.")
    else:
        say = f"In {word}, all {of} landed."
    return {"part": part, "title": TITLE[part], "status": "done", "headline": headline,
            "passage_title": r.get("title") or (passage.title if isinstance(passage, Passage) else None),
            "missed": missed, "landed": landed, "facts": facts, "say": say}


# ---------------------------------------------------------------- grammar
def _tidy(sentence: str) -> str:
    """One stop where two met: an option that ends in its own full stop or comma, set into a sentence that
    has one after the gap, read "…that feeling.." and "…last semester,." (21 Dec live run, #86). An
    ellipsis is left alone."""
    sentence = re.sub(r"[,;:]\s*([.?!])", r"\1", sentence)
    sentence = re.sub(r"(?<!\.)\.\.(?!\.)", ".", sentence)
    return re.sub(r"([?!])\.", r"\1", sentence)


def _corrected(g: GrammarItem) -> str:
    right = g.options[g.answer]
    if g.kind == "correction":
        return _tidy(re.sub(r"\[[^\]]*\]", lambda _: right, g.text))
    if g.kind == "pick":
        return _tidy(g.text.replace("___", right))
    if g.kind == "which":
        return right
    return g.text


def _grammar(rnd: M17Round, row: M17RoundPart) -> dict:
    r = row.result
    items = [BY_ID.get(i) for i in rnd.picks.get("grammar", [])]
    missed, landed = [], []
    for i, it in enumerate(r.get("items", [])):
        g = items[i] if i < len(items) and isinstance(items[i], GrammarItem) else None
        # The saved answer is a position in the displayed (possibly shuffled)
        # options. Keep that order and wording together, even after a bank edit.
        if all(key in it for key in ("ask", "options", "answer", "kind", "rule")):
            g = GrammarItem(g.id if g else "", it["kind"], it["ask"], tuple(it["options"]),
                            it["answer"], it["rule"])
        if g is None:
            continue
        if it["right"]:
            if g.kind == "error" and g.options[g.answer] != NO_ERROR:
                landed.append(f"You spotted the error in “{g.options[g.answer]}”. {g.rule}")
            else:
                landed.append(_corrected(g))
            continue
        chosen = it["chosen"]
        mine = "Not answered." if chosen is None else f"You chose: \u201c{it['options'][chosen]}\u201d"
        if g.kind == "error":
            title = g.text
            where = ("It was correct as it stood." if g.options[g.answer] == NO_ERROR
                     else f"The error is in: \u201c{g.options[g.answer]}\u201d")
            lines = [mine, where]
        else:
            title = _corrected(g)
            lines = [mine]
        missed.append(_point(title, lines=lines, tip=g.rule))
        missed[-1]["kind"] = g.kind
    right, of = r.get("right", 0), r.get("of", 0)
    again = len(rnd.picks.get("seen_before", {}).get("grammar", {}))
    facts = [f"{again} of these {of} came up in an earlier round, so memory counts for those too."] if again else []
    say = f"In grammar, {right} of {of}."
    if missed:
        say += f" One rule to keep: {missed[0]['tip']}"
    return {"part": "grammar", "title": TITLE["grammar"], "status": "done", "headline": f"{right} of {of} right",
            "missed": missed, "landed": landed, "facts": facts, "say": say}


# ---------------------------------------------------------------- conversation
def _conversation(db: Session, rnd: M17Round, row: M17RoundPart, fluency_off: bool) -> dict:
    r = row.result
    who = _partner(rnd).name
    mine = [ln for ln in _lines(db, rnd) if ln.speaker == "student"]
    replies = len(mine)
    share = r.get("talk_share")
    missed, landed = [], []
    if replies < CONVERSATION_REPLIES:
        # One reply of six read "all landed" and "it went back and forth the way a chat should": every check
        # below needs two or three replies to say anything (21 Dec live run, #85).
        missed.append(_point(f"The chat stopped after {replies} of {CONVERSATION_REPLIES} replies",
                             tip=f"Stay for all {CONVERSATION_REPLIES}: most of what this part notices, like "
                                 "asking back and sharing the talking, only shows over a few turns."))
    short = sorted((ln for ln in mine if len(sp.words(ln.text)) < SHORT_REPLY_WORDS), key=lambda ln: len(ln.text))
    if short and (len(short) >= 2 or len(short) * 2 >= replies):
        missed.append(_point(f"{len(short)} of your {replies} replies were under {SHORT_REPLY_WORDS} words",
                             quote=" / ".join(ln.text for ln in short[:3]),
                             tip=f"Add one detail or one reason to a short answer. It gives {who} something to pick "
                                 "up, the way a person would.", drill="three_sentences"))
    if r.get("questions_back", 0) == 0 and replies >= 3:
        missed.append(_point(f"You didn't ask {who} anything back",
                             tip="One question back (\u201cAnd you? Do you cook?\u201d) turns an interview into a "
                                 "conversation."))
    elif r.get("questions_back", 0):
        landed.append(f"You asked {who} something back {r['questions_back']} "
                      f"time{'s' if r['questions_back'] > 1 else ''}.")
    if share is not None and replies >= 2:
        pct = f"{round(share * 100)}%"
        if share < LOW_SHARE:
            missed.append(_point(f"{who} did most of the talking: your share was {pct}",
                                 tip="Aim for about half: answer, then add an example or an opinion of your own."))
        elif share > HIGH_SHARE:
            missed.append(_point(f"You did most of the talking: {pct}",
                                 tip=f"Leave room: make one point, then let {who} come back on it."))
        else:
            landed.append(f"The talking was shared: yours was {pct}.")
    if r.get("asked_again"):
        landed.append("When you missed something, you asked rather than guessed.")
    before = _previous(db, rnd, "conversation")
    if before and not fluency_off:
        for name in ("mean_wait_ms", "fillers_per_100w"):
            a, b = before[1].result.get(name), r.get(name)
            if a is None or b is None or a == b:
                continue
            unit = "ms" if name.endswith("_ms") else ""
            change = f"{LABEL[name]}: {_fmt(a, unit)} in round {before[0].number}, {_fmt(b, unit)} now"
            if b > a:
                tip, drill = MEASURE_TIP[name]
                missed.append(_point(change, tip=tip, drill=drill))
            else:
                landed.append(change + ".")
    headline = (f"{replies} repl{'y' if replies == 1 else 'ies'}" +
                (f" \u00b7 {round(share * 100)}% of the talking" if share is not None else ""))
    say = f"In the conversation, you replied {replies} time{'s' if replies != 1 else ''}."
    say += f" The thing to look at: {_bare(missed[0]['title'])}." if missed else " It went back and forth the way a chat should."
    return {"part": "conversation", "title": TITLE["conversation"], "status": "done", "headline": headline,
            "topic": r.get("topic"), "missed": missed, "landed": landed, "facts": [], "say": say,
            "partner_by": r.get("partner_by", [])}


def _first_thing(step: dict) -> dict:
    """A skill, not a single question: for listening and reading, the kind of question missed most; for grammar,
    the first rule missed; for speaking and the conversation, the first point."""
    missed = step["missed"]
    if step["part"] in ("listening", "reading"):
        kinds = [m.get("kind") or "detail" for m in missed]
        kind = max(dict.fromkeys(kinds), key=kinds.count)
        return {"part": step["part"], "title": f"{KIND_TITLE.get(kind, 'Detail questions')} in {step['part']}",
                "tip": KIND_TIP.get(kind)}
    if step["part"] == "grammar":
        return {"part": "grammar", "title": "A grammar rule: " + _bare(missed[0]["tip"] or missed[0]["title"]),
                "tip": None}
    return {"part": step["part"], "title": missed[0]["title"], "tip": missed[0]["tip"]}


# ---------------------------------------------------------------- the whole walk
def walkthrough(db: Session, rnd: M17Round, measures_of: Callable, fluency_off: bool = False) -> dict[str, Any]:
    done = _parts(db, rnd)
    who = _partner(rnd)
    steps = []
    for part in PARTS:
        row = done.get(part)
        if row is None or row.status != "done":
            steps.append(_not_done(part, row, who.name))
        elif part == "speaking":
            steps.append(_speaking(db, rnd, row, measures_of, fluency_off))
        elif part in ("listening", "reading"):
            steps.append(_choices(rnd, part, row))
        elif part == "grammar":
            steps.append(_grammar(rnd, row))
        else:
            steps.append(_conversation(db, rnd, row, fluency_off))
    # One thing first: the part with the most that did not land, then its first point. Not a score: a starting place.
    worst = max((s for s in steps if s["missed"]), key=lambda s: len(s["missed"]), default=None)
    drills, seen = [], set()
    for s in steps:
        for m in s["missed"]:
            if m["drill"] and m["drill"]["id"] not in seen:
                seen.add(m["drill"]["id"])
                drills.append(m["drill"])
    if worst is None:
        next_say = "Everything in this round landed. The next one brings new passages and a new topic."
        first = None
    else:
        first = _first_thing(worst)
        next_say = (f"That's the round. If you work on one thing before the next one, make it this: "
                    f"{_bare(first['title']).lower()}.")
    steps.append({"part": "next", "title": "What next", "status": "done", "headline": "One thing first",
                  "first": first, "drills": drills[:3], "missed": [], "landed": [], "facts": [], "say": next_say})
    return {"round_id": str(rnd.id), "candidate_id": rnd.candidate_id, "number": rnd.number, "status": rnd.status,
            "partner": {"persona": who.persona, "name": who.name}, "steps": steps, "note": NO_TOTAL,
            "disposition": DISPOSITION}
