import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { RoundCard } from "../components/CoachHome";
import { PartResult } from "../components/RoundRoom";
import { StepBody, stepState } from "../components/RoundWalkthrough";
import { GRAMMAR_ASK, PART_ORDER, marked, partWhat, percent, repeatNote, rightOf, summaryText } from "../round";
import type { RoundPart, WalkStep } from "../types";

const html = (node: React.ReactNode) => renderToStaticMarkup(<MemoryRouter>{node}</MemoryRouter>);

describe("a round's counts are per part and never a score", () => {
  it("says right of how many, and a blank is not answered, not wrong", () => {
    expect(rightOf({ right: 2, of: 3, answered: 3 })).toBe("2 of 3");
    expect(rightOf({ right: 1, of: 3, answered: 2 })).toBe("1 of 3 (1 not answered)");
  });

  it("a missing share is not measured, never 0%", () => {
    expect(percent(null)).toBe("not measured");
    expect(percent(0.42)).toBe("42%");
  });

  it("each part's line in the list of rounds", () => {
    expect(summaryText("grammar", { status: "done", right: 6, of: 8 })).toBe("6 of 8");
    expect(summaryText("listening", null)).toBe("not done");
    expect(summaryText("reading", { status: "skipped" })).toBe("skipped");
    expect(summaryText("speaking", { status: "done", words: 120, parts_missed: 1, question_parts: 2 })).toBe("120 words, 1 of 2 parts taken up");
    expect(summaryText("conversation", { status: "done", replies: 1, talk_share: 0.5, questions_back: 0 })).toBe("1 reply, 50% of the talking, 0 asked back");
  });

  it("no part's description calls anything a score, a level or a rank", () => {
    const words = PART_ORDER.map((p) => partWhat(p, "Meera")).join(" ").toLowerCase();
    expect(words).not.toMatch(/score|level|rank|percentile|grade/);
    expect(partWhat("conversation", "Meera")).toContain("Nothing about your accent is judged");
  });
});

describe("what a part found", () => {
  it("shows the right answer and where the passage said it", () => {
    const part = {
      part: "listening", status: "done", title: "A notice", questions: [],
      result: {
        right: 1, of: 2, answered: 1, replays: 0, heard: true, passage: "The library closes at midnight.",
        items: [
          { ask: "When does it close?", options: ["Nine", "Midnight"], chosen: 1, answer: 1, right: true, evidence: "closes at midnight" },
          { ask: "Who runs it?", options: ["Staff", "Students"], chosen: null, answer: 0, right: false, evidence: "The library" },
        ],
      },
    } as RoundPart;
    const out = html(<PartResult part={part} />);
    expect(out).toContain("1 of 2 (1 not answered)");
    expect(out).toContain("Not answered.");
    expect(out).toContain("closes at midnight");
    expect(out).toContain("Heard 1 time.");
  });

  it("a skipped part counts against nothing", () => {
    expect(html(<PartResult part={{ part: "grammar", status: "skipped", items: [] } as RoundPart} />)).toContain("counts against nothing");
  });

  it("a conversation's missing timings read 'not measured', and the fluency switch leaves them out", () => {
    const base = {
      topic: "food", partner: "Meera", replies: 3, talk_share: 0.4, mean_reply_words: 9.3, longest_reply_words: 14,
      short_replies: 1, questions_back: 1, asked_again: 0, partner_by: ["script"] as ("model" | "script")[], notes: {},
    };
    const typed = html(<PartResult part={{ part: "conversation", status: "done", topic: "food", replies: 6, lines: [],
      result: { ...base, mean_wait_ms: null, fillers_per_100w: null, notes: { mean_wait_ms: "Typed replies: not measured." } } } as RoundPart} />);
    expect(typed).toContain("not measured");
    expect(typed).toContain("Typed replies: not measured.");
    expect(typed).toContain("40%");
    const off = html(<PartResult part={{ part: "conversation", status: "done", topic: "food", replies: 6, lines: [], result: base } as RoundPart} />);
    expect(off).not.toContain("Fillers per 100 words");
    expect(off).not.toContain("Wait before you started");
  });
});

describe("the round on the coach's home page", () => {
  it("offers a first round, then counts them, then continues an open one", () => {
    expect(html(<RoundCard started={0} finished={0} open={null} starting={false} onStart={() => {}} />)).toContain("Start a round");
    const some = html(<RoundCard started={3} finished={2} open={null} starting={false} onStart={() => {}} />);
    expect(some).toContain("3 rounds started · 2 finished");
    expect(some).toContain("Start another round");
    expect(html(<RoundCard started={3} finished={2} open={3} starting={false} onStart={() => {}} />)).toContain("Continue round 3");
  });
});

describe("grammar at placement level", () => {
  it("underlines the bracketed part and keeps every other character", () => {
    const text = "She prefers [working alone than working] in a group.";
    const pieces = marked(text);
    expect(pieces.map((p) => p.text).join("")).toBe(text.replace("[", "").replace("]", ""));
    expect(pieces.filter((p) => p.mark).map((p) => p.text)).toEqual(["working alone than working"]);
    expect(marked("No brackets here.")).toEqual([{ text: "No brackets here.", mark: false }]);
  });

  it("says what each kind of question asks", () => {
    for (const k of ["error", "correction", "pick", "which"]) expect(GRAMMAR_ASK[k], k).toBeTruthy();
    expect(GRAMMAR_ASK.error).toContain("No error");
  });
});

describe("the walkthrough", () => {
  const step: WalkStep = {
    part: "reading", title: "Reading", status: "done", headline: "3 of 5 right",
    missed: [{
      title: "Why does the writer call credit 'a cushion'?", lines: ["You chose: \u201cIt is free\u201d", "The answer: \u201cIt protects them\u201d"],
      quote: "not a convenience but a cushion", why: "A cushion softens a fall.", tip: "Ask what must be true.",
      drill: { id: "signpost", name: "Signpost it" }, kind: "inference",
    }],
    landed: ["What is the passage mainly about?"], facts: ["Read at about 180 words a minute (523 words)."],
    say: "In reading, 3 of 5 landed.", passage_title: "The kirana store's quiet advantage",
  };

  it("leads with what didn't land: the choice, the answer, the line, why, and what to do", () => {
    const html = html_(<StepBody step={step} />);
    expect(html.indexOf("What didn&#x27;t land")).toBeLessThan(html.indexOf("What landed"));
    for (const bit of ["3 of 5 right", "You chose:", "The answer:", "not a convenience but a cushion", "A cushion softens a fall.",
      "Ask what must be true.", "/coach/drill/signpost", "Read at about 180 words"]) expect(html, bit).toContain(bit);
  });

  it("names what is left to look at, never a mark", () => {
    expect(stepState(step)).toBe("1 to look at");
    expect(stepState({ ...step, missed: [] })).toBe("all landed");
    expect(stepState({ ...step, status: "skipped" })).toBe("skipped");
    expect(html_(<StepBody step={{ ...step, status: "skipped", missed: [], landed: [], facts: [], headline: "Reading was skipped this round." }} />))
      .toContain("counts against nothing");
  });

  it("ends with one thing first and the drills for it", () => {
    const next: WalkStep = { part: "next", title: "What next", status: "done", headline: "One thing first", missed: [], landed: [], facts: [],
      say: "", first: { part: "conversation", title: "You didn't ask Ritu anything back", tip: "One question back." },
      drills: [{ id: "three_sentences", name: "Answer in three sentences" }] };
    const out = html_(<StepBody step={next} />);
    expect(out).toContain("You didn&#x27;t ask Ritu anything back");
    expect(out).toContain("/coach/drill/three_sentences");
    expect(out.toLowerCase()).not.toMatch(/score|level|rank/);
  });
});

function html_(node: React.ReactNode) {
  return renderToStaticMarkup(<MemoryRouter>{node}</MemoryRouter>);
}

describe("a repeat says so", () => {
  it("names the round it first came in, and the list of rounds marks it", () => {
    expect(repeatNote({ part: "reading", seen_in_round: 2 })).toContain("You had this passage in round 2");
    expect(repeatNote({ part: "conversation", seen_in_round: 3 })).toContain("this topic in round 3");
    expect(repeatNote({ part: "reading", seen_in_round: null })).toBeNull();
    expect(repeatNote({ part: "grammar", repeats: 4 })).toContain("4 of these questions");
    expect(repeatNote({ part: "grammar", repeats: 0 })).toBeNull();
    expect(summaryText("reading", { status: "done", right: 4, of: 5, repeat: true })).toBe("4 of 5 (repeat)");
  });
});
