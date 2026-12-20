"""Drill catalogue as data (FR-17.10, D2 + D9). A drill never uses a question the student has not met."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Drill:
    id: str
    name: str
    concepts: tuple[str, ...]
    instruction: str
    time_limit_s: int
    measures_read: tuple[str, ...]
    prompt_source: str
    steps: tuple[str, ...] = ()


CATALOGUE: tuple[Drill, ...] = (
    Drill("answer_first", "Answer first", ("answer_structuring",),
          "Answer a direct question; sentence one must be the answer.", 90,
          ("opens_with_warmup", "mean_sentence_words", "ramble_flag", "time_to_first_word_ms"),
          "strong_concept_question"),
    Drill("sixty_seconds", "Sixty seconds", ("summarising_concisely",),
          "Explain a concept you know well in 60 seconds.", 60,
          ("run_on_sentences", "word_count"), "strong_concept_question"),
    Drill("pause_dont_fill", "Pause, don't fill", ("filler_reduction", "pace_and_pausing"),
          "Read your own earlier answer back, replacing fillers with silent beats.", 120,
          ("fillers_per_100w", "pauses_over_1500ms"), "own_turn"),
    Drill("re_answer", "Re-answer", ("focus",),
          "Re-answer a real question from your own interview.", 120,
          ("fillers_per_100w", "pace_wpm", "time_to_first_word_ms", "ramble_flag", "hedges_per_100w"),
          "own_turn"),
    Drill("clarify_first", "Clarify first", ("clarifying_questions", "active_listening"),
          "You get a deliberately ambiguous question; ask before you answer.", 90,
          ("time_to_first_word_ms",), "ambiguous_question"),
    Drill("think_aloud", "Think aloud", ("thinking_aloud",),
          "Solve an easy problem while narrating.", 120,
          ("pauses_over_1500ms", "reasons_given"), "strong_concept_question"),
    Drill("trade_off", "Trade-off", ("explaining_tradeoffs",),
          "Compare two options you know; name both sides and choose.", 120,
          ("reasons_given",), "strong_concept_question"),
    Drill("tell_the_project", "Tell the project", ("project_storytelling", "quantifying_impact"),
          "Two-minute story from one of your own resume claims.", 120,
          ("reasons_given", "ramble_flag"), "own_resume_claim"),
    Drill("i_dont_know_but", "I don't know, but", ("saying_i_dont_know",),
          "You get a question beyond your mastery; say so first, then offer a next step.", 90,
          ("hedges_per_100w", "short_answer"), "beyond_mastery_question"),
    Drill("hold_the_floor", "Hold the floor", ("handling_interruptions",),
          "A persona cuts in mid-answer; recover and finish the thread.", 120,
          ("recovered_after_cut_in", "unfinished_ending"), "own_turn"),
    Drill("buy_thinking_time", "Buy thinking time", ("pace_and_pausing",),
          "Say out loud what you will do before answering.", 90,
          ("time_to_first_word_ms",), "strong_concept_question"),
    Drill("under_the_clock", "Under the clock", ("pace_and_pausing",),
          "Timed answers at rising pressure.", 60,
          ("time_to_first_word_ms", "fillers_per_100w"), "own_turn"),
    Drill("hear_yourself", "Hear yourself", ("filler_reduction",),
          "Read your own three busiest filler moments, then say each one again cleanly.", 120,
          ("fillers_per_100w",), "own_turn",
          ("Read the three moments below. Just notice; there is nothing to fix yet.",
           "Say the same ideas again, leaving a silent beat where a filler was.")),
    Drill("three_sentences", "Answer in three sentences", ("summarising_concisely",),
          "Answer the same question in three sentences. Do it three times.", 60,
          ("sentence_count", "word_count", "run_on_sentences"), "own_turn",
          ("Sentence one: the answer.", "Sentence two: the reason.", "Sentence three: one example. Then stop.")),
    Drill("star_rebuild", "STAR rebuild", ("project_storytelling",),
          "Your own story, put in order: situation, task, action, result. Then record it again.", 60,
          ("states_result", "run_on_sentences"), "own_turn",
          ("Read your story in order.", "Fill in any blank in your own words.", "Record it again in 60 seconds.")),
    Drill("signpost", "Signpost it", ("answer_structuring",),
          "Open by saying what is coming, such as \"I'll give you the what, then the why\".", 90,
          ("signposts",), "own_turn", ("First sentence: say the shape of your answer.", "Then follow it.")),
    Drill("i_not_we", "I, not we", ("project_storytelling",),
          "Retell your own team story with your part made clear.", 120,
          ("ownership_share",), "own_turn", ("Name what the team was doing once.", "Then say what you did, as \"I\".")),
    Drill("emphasis", "Emphasis", ("summarising_concisely",),
          "Pick the three words that carry your meaning and stress them when you record.", 90,
          (), "own_turn", ("Pick three words.", "Record, leaning on them.",
                           "The coach does not measure stress yet; judge this one yourself.")),
    Drill("explain_simply", "Explain it to a 12-year-old", ("summarising_concisely",),
          "Explain a concept you know with no jargon at all.", 120,
          ("mean_sentence_words", "run_on_sentences"), "strong_concept_question",
          ("Use words a twelve-year-old knows.", "If you need a term, say what it means.")),
)
BY_ID = {d.id: d for d in CATALOGUE}


#: Switched off together with fluency coaching (plan §6.5): never offered, never started, never listed as asked.
FLUENCY_DRILLS = frozenset({"pause_dont_fill", "buy_thinking_time", "under_the_clock", "hear_yourself"})
FLUENCY_CONCEPTS = frozenset({"filler_reduction", "pace_and_pausing"})

#: Plan §6.8: six honest ways to buy thinking time.
RECOVERY_PHRASES = (
    ("Restate the question", "So you're asking how I'd handle this if the input changes."),
    ("Frame the approach", "There are two ways to look at this. Let me take the simpler one first."),
    ("Name the constraint", "Before I answer, is memory a constraint here?"),
    ("Think aloud honestly", "Let me think about the edge cases for a second."),
    ("Structure the answer", "I'll give you the what, then the why."),
    ("Reset honestly", "I want to give you a better answer than the one I started. Can I restart?"),
)


def drill_for_concept(concept: str) -> Drill | None:
    return next((d for d in CATALOGUE if concept in d.concepts), None)
