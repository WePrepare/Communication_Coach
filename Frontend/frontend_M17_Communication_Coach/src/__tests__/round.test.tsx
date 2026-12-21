import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { RoundCard } from "../components/CoachHome";
import { PartResult } from "../components/RoundRoom";
import { PART_ORDER, partWhat, percent, rightOf, summaryText } from "../round";
import type { RoundPart } from "../types";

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
