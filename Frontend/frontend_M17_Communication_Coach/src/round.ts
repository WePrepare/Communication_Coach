/** The communication round in words: what each part is, and what it found, counted per part and never added up. */

import type { PartSummary, RoundPartName } from "./types";

export const PART_ORDER: RoundPartName[] = ["speaking", "listening", "reading", "grammar", "conversation"];

export const PART_NAME: Record<RoundPartName, string> = {
  speaking: "Speaking",
  listening: "Listening",
  reading: "Reading",
  grammar: "Grammar",
  conversation: "Conversation",
};

/** What the student does in each part, before they start it. */
export function partWhat(part: RoundPartName, partner: string): string {
  switch (part) {
    case "speaking":
      return "Answer one question out loud. It asks two things: take up both. About a minute and a half.";
    case "listening":
      return `${partner} reads a short passage aloud, about a minute. Then three questions on what you heard. You can hear it twice more.`;
    case "reading":
      return "A short passage and three questions. The passage stays on the page. Take as long as you like.";
    case "grammar":
      return "Eight short sentences: pick the word or the sentence that fits. Each one shows its rule after.";
    case "conversation":
      return `A relaxed chat with ${partner} about an everyday topic, about six replies. Nothing about your accent is judged.`;
  }
}

/** "2 of 3", and how many were left blank. A blank is not answered, not wrong. */
export function rightOf(r: { right: number; of: number; answered?: number }): string {
  const blank = r.answered === undefined ? 0 : r.of - r.answered;
  return `${r.right} of ${r.of}${blank > 0 ? ` (${blank} not answered)` : ""}`;
}

/** A share as people say it. Missing is "not measured", never 0%. */
export function percent(x: number | null | undefined): string {
  return x === null || x === undefined ? "not measured" : `${Math.round(x * 100)}%`;
}

/** One part of one round, in a few words, for the list of rounds. */
export function summaryText(part: RoundPartName, s: PartSummary | null): string {
  if (s === null) return "not done";
  if (s.status === "skipped") return "skipped";
  if (part === "speaking") {
    const words = s.words ?? null;
    const parts = s.parts_missed !== null && s.parts_missed !== undefined && s.question_parts
      ? `, ${s.question_parts - s.parts_missed} of ${s.question_parts} parts taken up`
      : "";
    return `${words === null ? "answered" : `${words} words`}${parts}`;
  }
  if (part === "conversation") {
    const replies = s.replies ?? 0;
    return `${replies} ${replies === 1 ? "reply" : "replies"}, ${percent(s.talk_share)} of the talking, ${s.questions_back ?? 0} asked back`;
  }
  return s.right !== undefined && s.of !== undefined ? `${s.right} of ${s.of}` : "done";
}

export const STATE_OF_PART: Record<string, string> = {
  covered: "taken up",
  missed: "not taken up",
  unclear: "can't tell from the words",
};
