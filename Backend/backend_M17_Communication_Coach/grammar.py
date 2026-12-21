"""Grammar slips in a TYPED answer, found by fixed rules in code: no model, no score (rules 4 and 5).

Only for a student who switched it on (Settings), and only for typed answers: speech is not written English, and
grammar in speech is not judged anywhere in M17. Each rule is narrow on purpose, so what it flags is a slip in any
written English, and it misses far more than it flags. It never flags an established Indian English form: "I am
having two brothers", "I am working here since 2022", "today itself", "do the needful", "prepone", "discuss about",
"small small things", "very very good". A test holds that list.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

#: After "a": vowel letters that sound like a consonant (a university, a user, a one-off).
_YOU_SOUND = re.compile(r"^(?:u[bcfgklmnprst][aeiou]|uni|ure|eu|one|once|ewe)", re.IGNORECASE)
#: After "an": a silent h (an hour, an honest answer).
_SILENT_H = re.compile(r"^(?:hour|honest|honou?r|heir)", re.IGNORECASE)
#: Said both ways: "a herb" and "an herb", "a historic" and "an historic". Never flagged.
_EITHER = frozenset({"herb", "herbs", "historic", "historical", "hotel"})
#: "a and b", "a in arr": a letter used as a name, not an article.
_NOT_A_NOUN = frozenset({"and", "or", "is", "are", "was", "in", "on", "of", "at", "as", "if", "it", "a", "an", "i",
                         "to", "the", "with", "for", "by"})
_PAST = ("went|came|saw|took|gave|made|got|wrote|knew|thought|told|found|began|ran|ate|spoke|broke|chose|drove|"
         "forgot|understood|brought|bought|taught|sent|felt|paid|said|sold|won|did")
_COMPARED = ("better|best|worse|worst|easier|easiest|faster|fastest|bigger|biggest|smaller|smallest|simpler|harder|"
             "quicker|larger|cheaper|stronger")
_I_THEN = ("am|was|have|had|think|thought|will|would|can|could|did|do|don't|feel|felt|guess|know|knew|want|wanted|"
           "learned|learnt|used|need|needed|got|went|made|believe|tried|started|worked|found")
#: Typing a word twice by accident. Only small words: repeating a content word is often Indian English
#: reduplication ("small small things", "very very good"), which is not a slip.
_DOUBLED = ("the|a|an|is|are|was|were|to|of|in|on|and|for|it|we|you|he|she|they|with|at|by|be|this|my|i")
_ARTICLE = re.compile(r"\b(a|an)\s+([A-Za-z][\w'-]*)", re.IGNORECASE)

_I = re.IGNORECASE
_RULES: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (re.compile(rf"\b({_DOUBLED})\s+\1\b", _I), "repeated_word", "The same word twice in a row."),
    (re.compile(r"\b(?:could|should|would|must|might)\s+of\b", _I), "of_for_have",
     "Could have, should have, would have: 'of' is how it sounds, not how it is written."),
    (re.compile(r"\b(?:he|she|it)\s+don't\b", _I), "agreement", "With he, she or it: doesn't."),
    (re.compile(r"\b(?:they|we|you)\s+was\b", _I), "agreement", "They, we and you take were."),
    (re.compile(r"\b(?:they|we|you|i)\s+is\b", _I), "agreement", "Is goes with he, she or it."),
    (re.compile(r"\b(?:he|she|it)\s+are\b", _I), "agreement", "With he, she or it: is."),
    (re.compile(r"\b(?:i|they|we|you)\s+has\b", _I), "agreement", "Has goes with he, she or it; here, have."),
    (re.compile(rf"\b(?:did|didn't|did not|does|doesn't|does not|do not|don't)\s+(?:{_PAST})\b", _I),
     "base_after_did", "After did or does, use the base form: didn't go, not didn't went."),
    (re.compile(rf"\b(?:more|most)\s+(?:{_COMPARED})\b", _I), "double_comparison",
     "Use -er or more, not both: better, not more better."),
    (re.compile(r"\bits\s+(?:a|an|the|not|been|going|also|just|because|so)\b", _I), "its_its",
     "It's (it is) needs the apostrophe here."),
    (re.compile(r"\byour\s+(?:not\b|going\s+to\b|welcome(?=\s*(?:[.!,]|$)))", _I), "your_youre",
     "You're (you are) here, not your."),
    (re.compile(r"\btheir\s+(?:is|are|was|were)\b", _I), "their_there",
     "There is, there are; their means belonging to them."),
    (re.compile(r"\b(?:more|less|better|worse|rather|bigger|smaller|faster|slower)\s+then\s+"
                r"(?=(?:the|a|an|me|you|we|they|him|her|it|that|this|before|ever|expected|usual|\d)\b)", _I),
     "then_than", "Than compares; then is about time."),
    (re.compile(r"\balot\b", _I), "two_words", "A lot is two words."),
    (re.compile(rf"(?<![\w'])i(?=\s+(?:{_I_THEN})\b|'(?:m|ve|ll|d)\b)"), "capital_i",
     "I, the word for yourself, is always a capital."),
)


@dataclass(frozen=True)
class Slip:
    start: int
    end: int
    rule: str
    hint: str


def _articles(text: str) -> list[Slip]:
    out = []
    for m in _ARTICLE.finditer(text):
        art, word = m.group(1).lower(), m.group(2)
        if word.lower() in _NOT_A_NOUN | _EITHER or (word.isupper() and len(word) > 1):   # acronym: an MBA, a PDF
            continue
        vowel_sound = (word[0].lower() in "aeiou" and not _YOU_SOUND.match(word)) or bool(_SILENT_H.match(word))
        if art == "a" and vowel_sound:
            out.append(Slip(m.start(), m.end(), "a_an", "A vowel sound takes an: an apple, an hour."))
        elif art == "an" and not vowel_sound:
            out.append(Slip(m.start(), m.end(), "a_an", "A consonant sound takes a: a book, a university."))
    return out


def check(text: str, skip: tuple[tuple[int, int], ...] | list = ()) -> list[Slip]:
    """Every slip, in order, as offsets into ``text``. Nothing inside a code-switched stretch (``skip``) is read."""
    plain = text.replace("\u2019", "'")                  # a curly apostrophe is one character too: offsets hold
    found = [Slip(m.start(), m.end(), rule, hint) for pattern, rule, hint in _RULES for m in pattern.finditer(plain)]
    found += _articles(plain)
    seen: set[tuple[int, int]] = set()
    out = []
    for s in sorted(found, key=lambda s: (s.start, s.end)):
        if (s.start, s.end) in seen or any(a <= s.start < b for a, b in skip):
            continue
        seen.add((s.start, s.end))
        out.append(s)
    return out
