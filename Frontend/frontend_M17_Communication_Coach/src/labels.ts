import type { Measure } from "./types";

/** Plain names for measures. Mirrors `coach.LABEL` on the backend. */
export const LABEL: Record<string, string> = {
  time_to_first_word_ms: "Time to first word",
  pace_wpm: "Pace",
  fillers_per_100w: "Fillers per 100 words",
  hedges_per_100w: "Hedges per 100 words",
  pauses_over_1500ms: "Pauses over 1.5 seconds",
  restarts: "Restarts",
  run_on_sentences: "Run-on sentences",
  reasons_given: "Reasons given",
  mean_sentence_words: "Words per sentence",
  ramble_flag: "Rambling",
  unfinished_ending: "Left unfinished",
  recovered_after_cut_in: "Got back to your point after being cut in on",
  sentence_count: "Sentences",
  signposts: "Said what was coming",
  states_result: "Said how it turned out",
  ownership_share: "Share of I (against we)",
  word_count: "Words",
  question_parts: "Parts in the question",
  parts_missed: "Parts of the question not taken up",
  floor_share: "Your share of the group's speaking time",
  missed_entries: "Times you started to come in and did not get the floor",
  grammar_slips: "Grammar slips (typed, your switch)",
};

/** Minutes and seconds into an answer. */
export const clock = (ms: number): string => `${Math.floor(ms / 60000)}:${String(Math.floor(ms / 1000) % 60).padStart(2, "0")}`;

/** The measure order a student reads, most useful first. */
export const SHOWN = [
  "time_to_first_word_ms",
  "pace_wpm",
  "fillers_per_100w",
  "hedges_per_100w",
  "pauses_over_1500ms",
  "restarts",
  "run_on_sentences",
  "reasons_given",
  "mean_sentence_words",
] as const;

/** A value for people. `null` is "not measured", never 0 (platform rule 2). */
export function show(value: number | boolean | null, unit = ""): string {
  if (value === null) return "not measured";
  if (typeof value === "boolean") return value ? "yes" : "no";
  const n = Number.isInteger(value) ? String(value) : value.toFixed(1);
  if (unit === "ms") return value >= 1000 ? `${(value / 1000).toFixed(1)} s` : `${n} ms`;
  if (unit === "wpm") return `${n} words/min`;
  return n;
}

export function showMeasure(m: Measure | undefined): string {
  return m ? show(m.value, m.unit) : "not measured";
}

/** Plain names for the 15 communication concepts. Written out, not derived: "saying_i_dont_know" must read "Saying I don't know". */
const CONCEPTS: Record<string, string> = {
  answer_structuring: "Structuring an answer",
  clarifying_questions: "Asking clarifying questions",
  thinking_aloud: "Thinking aloud",
  explaining_tradeoffs: "Explaining trade-offs",
  summarising_concisely: "Summarising concisely",
  saying_i_dont_know: "Saying \"I don't know\"",
  pace_and_pausing: "Pace and pausing",
  filler_reduction: "Filler words",
  active_listening: "Active listening",
  handling_interruptions: "Handling interruptions",
  quantifying_impact: "Quantifying impact",
  project_storytelling: "Telling a project story",
  receiving_feedback: "Receiving feedback",
  disagreeing_respectfully: "Disagreeing respectfully",
  closing_questions: "Asking closing questions",
};

export const CONCEPT_LABEL = (c: string): string => CONCEPTS[c] ?? c.replace(/_/g, " ");

/** "1 answer", "5 answers": a count read aloud should not say "1 answers". */
export const answersCount = (n: number): string => `${n} answer${n === 1 ? "" : "s"}`;

export const STATE_WORDS: Record<string, string> = {
  untested: "Not tested yet",
  steady: "Steady",
  seen: "Showing up in your answers",
  needs_work: "Worth practising",
};

/** The unit a measure is shown in. Shared by the progress screen and the card. */
export const UNIT_OF: Record<string, string> = { time_to_first_word_ms: "ms", pace_wpm: "wpm" };

/** What a before-and-after verdict says, in words. "Better" is only ever said of a measure that fell or rose fairly. */
export const VERDICT_WORDS: Record<string, string> = {
  better: "Better",
  worse: "Went the other way",
  same: "About the same",
  not_compared: "Not compared (nothing to count)",
  longer_answer: "Not comparable: your later answers are longer",
  "n/a": "—",
};

/** Spoken interview or viva answers the profile needs before it names a focus (the backend's MIN_SPOKEN_ANSWERS). */
const ANSWERS_NEEDED = 3;

/** The coach home's heading when there is no focus: too few answers is not the same as nothing standing out. */
export function noFocusHeading(spokenAnswers: number | undefined): { title: string; needsAnswers: boolean } {
  if (spokenAnswers === undefined) return { title: "Your coach could not load", needsAnswers: false };
  return spokenAnswers < ANSWERS_NEEDED
    ? { title: "Not enough spoken answers yet", needsAnswers: true }
    : { title: "No habit stands out", needsAnswers: false };
}
