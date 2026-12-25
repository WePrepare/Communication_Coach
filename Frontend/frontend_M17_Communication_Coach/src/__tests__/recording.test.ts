import { describe, expect, it } from "vitest";

import { attemptBody, cut, heard, quiet, start } from "../recording";

const asr = { text: " I would use a cache. ", words: [{ word: "I", start_ms: 300, end_ms: 450 }], duration_ms: 9000 };

describe("A spoken drill answer ends when the student says so", () => {
  it("keeps everything from the first word to the last, however long the silences", () => {
    let r = start(1_000);
    r = quiet(heard(r, 3_000), 5_000);
    r = quiet(heard(r, 11_000), 12_000); // six silent seconds in between
    expect(cut(r, 20_000)).toEqual({ from: 2_700, to: 12_250 });
  });

  it("pressing done mid-sentence keeps what is being said", () => {
    const r = heard(quiet(heard(start(1_000), 3_000), 5_000), 6_000);
    expect(cut(r, 8_000)).toEqual({ from: 2_700, to: 8_000 });
  });

  it("done with nothing said has nothing to send", () => {
    expect(cut(start(1_000), 9_000)).toBeNull();
  });

  it("sends the words, their times, how long, and the wait before the first one", () => {
    const r = heard(start(1_000), 3_500);
    expect(attemptBody(r, asr)).toEqual({
      text: "I would use a cache.",
      words: [{ word: "I", start_ms: 300, end_ms: 450 }],
      duration_ms: 9000,
      silence_ms: 2500,
      recogniser: "m11",
    });
  });

  it("says how clearly it was heard, so a bad microphone is called one", () => {
    expect(attemptBody(heard(start(0), 10), { ...asr, mean_confidence: 0.61 })?.asr_confidence).toBe(0.61);
  });

  it("noise with no words in it is not an answer", () => {
    expect(attemptBody(heard(start(0), 10), { text: "  ", words: [], duration_ms: 400 })).toBeNull();
  });
});
