/**
 * What one spoken drill answer is: everything from the first word until the student says they are done.
 *
 * An interview room takes the turn at a short silence. A drill must not: pauses are what several drills practise and
 * what M17 measures. Times are on @ai/core's clock (ms).
 */

import type { AttemptBody } from "./types";

/** @ai/core keeps this much audio; a longer answer would lose its beginning, so the room sends it at this point. */
export const MAX_RECORDING_MS = 4 * 60_000 - 5_000;
/** A moment before the first loud frame, where the first word is, and a little after the last. */
const BEFORE_MS = 300;
const AFTER_MS = 250;

export interface Recording {
  askedAt: number;
  firstSpeechAt: number | null;
  /** When the current silence began; null while speaking. */
  quietAt: number | null;
}

export const start = (askedAt: number): Recording => ({ askedAt, firstSpeechAt: null, quietAt: null });
export const heard = (r: Recording, at: number): Recording => ({ ...r, firstSpeechAt: r.firstSpeechAt ?? at, quietAt: null });
export const quiet = (r: Recording, at: number): Recording => ({ ...r, quietAt: at });

/** The stretch of audio to write down when the student is done, or null when nothing was said. */
export function cut(r: Recording, now: number): { from: number; to: number } | null {
  if (r.firstSpeechAt === null) return null;
  return { from: r.firstSpeechAt - BEFORE_MS, to: r.quietAt === null ? now : r.quietAt + AFTER_MS };
}

export function attemptBody(
  r: Recording,
  asr: { text: string; words: { word: string; start_ms: number; end_ms: number }[]; duration_ms: number; mean_confidence?: number },
): AttemptBody | null {
  const text = asr.text.trim();
  if (!text || r.firstSpeechAt === null) return null;
  return {
    text,
    words: asr.words.map((w) => ({ word: w.word, start_ms: w.start_ms, end_ms: w.end_ms })),
    duration_ms: asr.duration_ms,
    silence_ms: Math.max(0, r.firstSpeechAt - r.askedAt),
    recogniser: "m11",
    asr_confidence: asr.mean_confidence,
  };
}
