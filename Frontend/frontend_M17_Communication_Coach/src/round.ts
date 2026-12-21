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
      return "A passage of about five hundred words and five questions, as in a placement or CAT verbal section. The passage stays on the page.";
    case "grammar":
      return "Ten questions of the kind placement tests ask: spot the error, correct the underlined part, fill the blank, or pick the correct sentence. Each shows its rule after.";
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
  const counted = s.right !== undefined && s.of !== undefined ? `${s.right} of ${s.of}` : "done";
  return s.repeat ? `${counted} (repeat)` : counted;
}

export const STATE_OF_PART: Record<string, string> = {
  covered: "taken up",
  missed: "not taken up",
  unclear: "can't tell from the words",
};

/** What a grammar question asks, by its kind. */
export const GRAMMAR_ASK: Record<string, string> = {
  error: "Which part has the error? If none does, choose \u201cNo error\u201d.",
  correction: "Choose the best version of the underlined part. The first option keeps it as it is.",
  pick: "Choose what fits the blank.",
  which: "Which sentence is correct?",
};

/** A sentence with its [bracketed] part marked, as pieces: the marked piece is the one to underline. */
export function marked(text: string): { text: string; mark: boolean }[] {
  const out: { text: string; mark: boolean }[] = [];
  const re = /\[([^\]]*)\]/g;
  let at = 0;
  for (let m = re.exec(text); m; m = re.exec(text)) {
    if (m.index > at) out.push({ text: text.slice(at, m.index), mark: false });
    out.push({ text: m[1] ?? "", mark: true });
    at = m.index + m[0].length;
  }
  if (at < text.length) out.push({ text: text.slice(at), mark: false });
  return out;
}

export const LETTERS = ["a", "b", "c", "d", "e", "f"];

/** Said before a part the student has had before: what they remember counts too, so it is not a fresh test. */
export function repeatNote(part: { part: string; seen_in_round?: number | null; repeats?: number }): string | null {
  if (part.part === "grammar") {
    const n = part.repeats ?? 0;
    return n > 0 ? `${n} of these questions came up in an earlier round. They are marked as repeats.` : null;
  }
  if (!part.seen_in_round) return null;
  const what = part.part === "speaking" ? "question" : part.part === "conversation" ? "topic" : "passage";
  return `You had this ${what} in round ${part.seen_in_round}. What you remember counts here too, so it is marked as a repeat and not compared with a new one.`;
}
