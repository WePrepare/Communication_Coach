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
};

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

export const CONCEPT_LABEL = (c: string): string => c.replace(/_/g, " ");

export const STATE_WORDS: Record<string, string> = {
  untested: "Not tested yet",
  steady: "Steady",
  seen: "Showing up in your answers",
  needs_work: "Worth practising",
};
