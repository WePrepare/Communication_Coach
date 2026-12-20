"""Transcript-level evidence for the communication concepts that have no rate to count (guide D2).

These answer "did this habit show up in this answer?", never "how much": every result is a yes/no with the words it came
from. That is deliberate, and it is what the platform's rules need:

* **Length is not quality** (guide D9). A count would rise with a longer answer; a presence flag cannot, and padding an
  answer with neutral sentences changes nothing (tested).
* **Nothing a student lacks lowers a score** (rule 5). Not saying "let me think" is not a weakness: an answer may not
  have called for it. Absence is therefore never a gap; the profile only ever reports these as ``seen`` or ``untested``.
* Phrases are English. Words inside code-switched spans are skipped by the caller (EC-17.5), and nothing here looks at
  accent, pronunciation or fluency.

This module is M17's own. It is NOT part of the shared platform counters (``speech_shim``), so it does not change
``COUNTER_VERSION`` and M06/M20 never see it.
"""
from __future__ import annotations

import re

from . import speech_shim as sp

_B = r"(?<![a-z'])", r"(?![a-z'])"


def _alt(*phrases: str) -> re.Pattern[str]:
    """Whole-phrase alternation on folded text. Spaces in a phrase match any run of whitespace."""
    body = "|".join(re.escape(p).replace(r"\ ", r"\s+") for p in phrases)
    return re.compile(f"{_B[0]}(?:{body}){_B[1]}")


def _spans(text: str, pattern: re.Pattern[str], kind: str) -> list[sp.Span]:
    return [sp.Span(m.start(), m.end(), kind) for m in pattern.finditer(sp.fold(text))]


_THINKS_ALOUD = _alt("let me think", "let me start by", "let me walk through", "let me work through", "i would start by",
                     "i'd start by", "i'll start by", "my approach would be", "my first step", "first i would",
                     "first, i would", "let me break this down", "thinking out loud", "thinking aloud", "let me see")
_TRADEOFF = _alt("trade-off", "tradeoff", "trade off", "on the other hand", "the downside", "the upside",
                 "the drawback", "the advantage", "the disadvantage", "pros and cons", "at the cost of",
                 "whereas", "the price of that", "in exchange for")
_DONT_KNOW = _alt("i don't know", "i do not know", "i'm not familiar", "i am not familiar", "i haven't worked with",
                  "i have not worked with", "i haven't used", "i have not used", "i'm not sure about that",
                  "i'm not certain")
_NEXT_STEP = _alt("but i would", "but i'd", "but i can", "what i would do", "i would look", "i'd look", "i would try",
                  "i'd try", "i would find out", "i'd find out", "i would read", "i'd start by", "my guess would be",
                  "my best guess", "if i had to guess", "from what i know")
_CLARIFY = _alt("can i assume", "should i assume", "may i assume", "just to clarify", "to clarify", "do you mean",
                "could you clarify", "can you clarify", "when you say", "what do you mean", "are we assuming",
                "is it okay if i assume", "before i answer", "a quick question")
_PARAPHRASE = _alt("so you're asking", "so you are asking", "if i understand", "if i'm understanding",
                   "what you're asking", "so the question is", "to make sure i understand", "let me make sure i",
                   "if i heard you", "so what you're saying")
_DISAGREE = re.compile(
    rf"{_B[0]}(?:i\s+(?:see|understand|hear)\s+(?:your|that|the)\s+(?:point|concern|view)|that's\s+a\s+fair\s+point|"
    rf"fair\s+point|good\s+point|i\s+agree\s+with\s+(?:part|some)\s+of\s+that)[^.?!]{{0,40}}?"
    rf"{_B[0]}(?:but|however|though|although){_B[1]}"
    rf"|{_B[0]}(?:i\s+respectfully|i\s+take\s+a\s+slightly\s+different\s+view|i\s+see\s+it\s+a\s+bit\s+differently|"
    rf"i\s+see\s+it\s+slightly\s+differently|i\s+might\s+disagree\s+a\s+little){_B[1]}")
_ACKNOWLEDGE = _alt("thanks for the feedback", "thank you for the feedback", "thank you for pointing", "thanks for pointing",
                    "good point", "that's a good point", "that's fair", "you're right", "you are right",
                    "i hadn't considered", "i had not considered", "i hadn't thought of", "i'll work on that",
                    "i will work on that", "noted", "that's helpful", "that makes sense, i will")
_CLOSER = _alt("what are the next steps", "what would success look like", "what does a typical", "how does the team",
               "could you tell me more about", "what does the team", "what are the biggest challenges",
               "what would my first", "do you have any feedback", "what should i")
_QUANT_NUM = re.compile(
    r"(?<![a-z0-9.])\d[\d,]*(?:\.\d+)?\s?(?:%|percent\b|x\b|times\b|ms\b|milliseconds\b|seconds\b|minutes\b|hours\b|"
    r"days\b|users\b|requests\b|customers\b|k\b|lakh\b|crore\b|million\b|billion\b)")
_QUANT_CHANGE = re.compile(
    rf"{_B[0]}(?:reduced|increased|improved|cut|saved|grew|boosted|lowered|raised|dropped)\b[^.?!]{{0,40}}?\bby\s+\d")
_QUANT_WORD = _alt("doubled", "tripled", "halved", "twice as fast", "twice as many", "cut in half")
_STORY_SITUATION = _alt("when i was", "at my internship", "during my internship", "in my project", "in my final year project",
                        "in my college project", "in my capstone", "our team was", "we were working on", "the problem was",
                        "the situation was", "the challenge was", "at the time")
_STORY_ACTION = _alt("i built", "i implemented", "i designed", "i decided", "i led", "i wrote", "i created", "i developed",
                     "i set up", "i proposed", "my role was", "i took ownership", "i refactored", "i optimised",
                     "i optimized", "i fixed", "i introduced")
_STORY_RESULT = _alt("as a result", "which led to", "that led to", "this led to", "which reduced", "which improved",
                     "ended up", "in the end", "the result was", "we shipped", "we launched", "the outcome was",
                     "so we were able")


def thinks_aloud(text: str) -> list[sp.Span]:
    """Said what they were about to do before doing it (concept ``thinking_aloud``)."""
    return _spans(text, _THINKS_ALOUD, "thinks_aloud")


def names_tradeoff(text: str) -> list[sp.Span]:
    """Named a cost or a second side (concept ``explaining_tradeoffs``). Words only: whether both sides are right is not judged."""
    return _spans(text, _TRADEOFF, "tradeoff")


def says_dont_know(text: str) -> list[sp.Span]:
    return _spans(text, _DONT_KNOW, "dont_know")


def dont_know_with_next_step(text: str) -> list[sp.Span]:
    """"I don't know, but I would ..." (concept ``saying_i_dont_know``): the admission and a way forward, within one breath."""
    low = sp.fold(text)
    out: list[sp.Span] = []
    for m in _DONT_KNOW.finditer(low):
        window = low[m.end(): m.end() + 160]
        end_of_thought = re.search(r"[.?!]\s+[a-z]", window)
        scope = window[: end_of_thought.end()] if end_of_thought else window
        nxt = _NEXT_STEP.search(scope)
        if nxt:
            out.append(sp.Span(m.start(), m.end() + nxt.end(), "dont_know_next_step"))
    return out


def quantifies_impact(text: str) -> list[sp.Span]:
    """A figure with a unit, or a stated change by an amount (concept ``quantifying_impact``). Bare numbers like O(1) are not."""
    low = sp.fold(text)
    found = [m for p in (_QUANT_NUM, _QUANT_CHANGE, _QUANT_WORD) for m in p.finditer(low)]
    return sorted((sp.Span(m.start(), m.end(), "quantified") for m in found), key=lambda s: (s.start, s.end))


def asks_clarifying_question(text: str) -> list[sp.Span]:
    """A clarifying move in the first two sentences, before the answer (concept ``clarifying_questions``)."""
    sents = sp.sentence_spans(text)[:2]
    out = [s for s in _spans(text, _CLARIFY, "clarify") if any(a.start <= s.start < a.end for a in sents)]
    if sents and sents[0].of(text).rstrip().endswith("?"):
        out.append(sp.Span(sents[0].start, sents[0].end, "clarify"))
    return sorted(set(out), key=lambda s: (s.start, s.end))


def paraphrases_question(text: str) -> list[sp.Span]:
    """Checked they had understood before answering (concept ``active_listening``)."""
    return _spans(text, _PARAPHRASE, "paraphrase")


def disagrees_respectfully(text: str) -> list[sp.Span]:
    """Acknowledged the other view, then differed (concept ``disagreeing_respectfully``)."""
    return _spans(text, _DISAGREE, "disagree")


def acknowledges_feedback(text: str) -> list[sp.Span]:
    """Took a correction without arguing or collapsing (concept ``receiving_feedback``)."""
    return _spans(text, _ACKNOWLEDGE, "acknowledge")


def tells_project_story(text: str) -> list[sp.Span]:
    """A situation, an action and a result, all three, in one answer (concept ``project_storytelling``).

    All three or nothing: a lone "I built X" is an action, not a story, and is not marked. Whether the story is a good one,
    or true, is not judged. The result marks are the words that show it ended somewhere; a figure in it is a separate flag
    (``quantifies_impact``)."""
    parts = [_spans(text, p, k) for p, k in
             ((_STORY_SITUATION, "situation"), (_STORY_ACTION, "action"), (_STORY_RESULT, "result"))]
    return sorted((s for part in parts for s in part), key=lambda s: (s.start, s.end)) if all(parts) else []


def asks_closing_question(text: str) -> list[sp.Span]:
    """Ended by asking something about the role or team (concept ``closing_questions``): the LAST sentence only."""
    sents = sp.sentence_spans(text)
    if not sents:
        return []
    last = sents[-1]
    if last.of(text).rstrip().endswith("?") or _CLOSER.search(sp.fold(last.of(text))):
        return [sp.Span(last.start, last.end, "closing_question")]
    return []


_SIGNPOST = _alt("i'll give you", "i will give you", "i'll explain", "i will explain", "two things", "three things",
                 "two parts", "three parts", "two ways", "three ways", "first the", "i'll start with", "i will start with",
                 "let me cover", "i'll cover")
_RESULT_WORDS = _alt("as a result", "which led to", "that led to", "this led to", "which reduced", "which improved",
                     "ended up", "in the end", "the result was", "the outcome was", "we shipped", "we launched",
                     "we finished", "i finished", "i shipped", "eventually")


def signposts(text: str) -> list[sp.Span]:
    """Said what was coming, in the first two sentences."""
    first = sp.sentence_spans(text)[:2]
    return [s for s in _spans(text, _SIGNPOST, "signpost") if any(a.start <= s.start < a.end for a in first)]


_WARM_UP_WORD = re.compile(r"(?:um+|uh+|er+m?|hmm+|well|okay|ok|yeah|so|basically)(?![a-z'])")
_WARM_UP_PHRASE = _alt("that's a good question", "good question", "great question", "interesting question",
                       "that's a tough one", "how do i put this")


def opens_with_warmup(text: str) -> list[sp.Span]:
    """The first sentence is not an answer: a question put back, a filler or "well, so...", or a compliment on the
    question (drill ``answer_first``). The habit is flagged where it shows; an answer that starts straight in has
    nothing to mark. The question itself is not visible here, so what counts as "the answer" is what it is not.

    Only the first sentence is read, so padding after it changes nothing. "Let me think" is not marked: it is the
    habit the think-aloud drill asks for."""
    sents = sp.sentence_spans(text)
    if not sents:
        return []
    first = sents[0]
    low = sp.fold(text)
    start = first.start
    while start < first.end and low[start].isspace():
        start += 1
    lead = _WARM_UP_WORD.match(low, start)
    if lead:
        return [sp.Span(lead.start(), lead.end(), "warm_up")]
    phrase = next((m for m in _WARM_UP_PHRASE.finditer(low) if first.start <= m.start() < first.end), None)
    if phrase:
        return [sp.Span(phrase.start(), phrase.end(), "warm_up")]
    if first.of(text).rstrip().endswith("?"):
        return [sp.Span(first.start, first.end, "warm_up")]
    return []


def states_result(text: str) -> list[sp.Span]:
    """Said how it turned out."""
    return sorted(_spans(text, _RESULT_WORDS, "result") + [s for s in quantifies_impact(text)],
                  key=lambda s: (s.start, s.end))


#: measure name -> detector. Every one is a presence flag over the answer's own words.
PRESENCE = {
    "thinks_aloud": thinks_aloud,
    "names_tradeoff": names_tradeoff,
    "dont_know_next_step": dont_know_with_next_step,
    "quantifies_impact": quantifies_impact,
    "asks_clarifying_question": asks_clarifying_question,
    "paraphrases_question": paraphrases_question,
    "disagrees_respectfully": disagrees_respectfully,
    "acknowledges_feedback": acknowledges_feedback,
    "asks_closing_question": asks_closing_question,
    "tells_project_story": tells_project_story,
    "signposts": signposts,
    "states_result": states_result,
    "opens_with_warmup": opens_with_warmup,
}

#: concept -> the presence measure that shows it, read from the transcript. ``handling_interruptions`` has no honest
#: transcript detector: its evidence is M14's floor report, so it lives in ``EVIDENCE_PRESENCE`` instead.
CONCEPT_PRESENCE = {
    "thinking_aloud": "thinks_aloud",
    "explaining_tradeoffs": "names_tradeoff",
    "saying_i_dont_know": "dont_know_next_step",
    "quantifying_impact": "quantifies_impact",
    "clarifying_questions": "asks_clarifying_question",
    "active_listening": "paraphrases_question",
    "disagreeing_respectfully": "disagrees_respectfully",
    "receiving_feedback": "acknowledges_feedback",
    "closing_questions": "asks_closing_question",
    "project_storytelling": "tells_project_story",
}

#: Concepts shown by evidence another module reports, not by words. Same rules as CONCEPT_PRESENCE: only ever seen or
#: untested, never a gap, never the focus. Being cut in on, or not being, says nothing against the student.
EVIDENCE_PRESENCE = {
    "handling_interruptions": "recovered_after_cut_in",
}
