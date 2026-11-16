import { describe, expect, it } from "vitest";

import { CONCEPT_LABEL, answersCount } from "../labels";

const CONCEPTS = [
  "answer_structuring", "clarifying_questions", "thinking_aloud", "explaining_tradeoffs", "summarising_concisely",
  "saying_i_dont_know", "pace_and_pausing", "filler_reduction", "active_listening", "handling_interruptions",
  "quantifying_impact", "project_storytelling", "receiving_feedback", "disagreeing_respectfully", "closing_questions",
];

describe("concept names", () => {
  it("every one of the 15 has a written name, not a guess from its id", () => {
    for (const c of CONCEPTS) expect(CONCEPT_LABEL(c), c).not.toBe(c.replace(/_/g, " "));
  });

  it("reads as plain sentence-case text a student would write", () => {
    expect(CONCEPT_LABEL("saying_i_dont_know")).toBe('Saying "I don\'t know"');
    expect(CONCEPT_LABEL("pace_and_pausing")).toBe("Pace and pausing");
    expect(CONCEPT_LABEL("not_a_concept")).toBe("not a concept");        // an unknown id still shows something
  });
});

describe("counts read aloud", () => {
  it("says '1 answer', not '1 answers'", () => {
    expect(answersCount(1)).toBe("1 answer");
    expect(answersCount(0)).toBe("0 answers");
    expect(answersCount(5)).toBe("5 answers");
  });
});
