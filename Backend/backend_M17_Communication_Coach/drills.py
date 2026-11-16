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


CATALOGUE: tuple[Drill, ...] = (
    Drill("answer_first", "Answer first", ("answer_structuring",),
          "Answer a direct question; sentence one must be the answer.", 90,
          ("mean_sentence_words", "ramble_flag", "time_to_first_word_ms"), "strong_concept_question"),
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
)
BY_ID = {d.id: d for d in CATALOGUE}


def drill_for_concept(concept: str) -> Drill | None:
    return next((d for d in CATALOGUE if concept in d.concepts), None)
