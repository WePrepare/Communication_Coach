import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import { LABEL, SHOWN, show } from "../labels";
import { MeasureGrid } from "../components/MeasureGrid";
import { Transcript, pieces } from "../components/Transcript";
import type { Mark, Measure } from "../types";

const TEXT = "A hash map hashes the key. Um, lookup is constant, you know, I think.";
const at = (s: string, kind: Mark["kind"]): Mark => {
  const start = TEXT.indexOf(s);
  return { lane: "delivery", kind, start, end: start + s.length, surface: s, t_ms: null, label: null };
};

describe("Transcript marks (platform rule 1: marks are character offsets)", () => {
  it("never loses or reorders a character, whatever the marks", () => {
    const marks = [at("Um", "filler"), at("you know", "filler"), at("I think", "hedge"), at("lookup is constant", "key_point")];
    expect(pieces(TEXT, marks).map((p) => p.text).join("")).toBe(TEXT);
  });

  it("puts each kind on exactly the characters it names", () => {
    const marks = [at("Um", "filler"), at("I think", "hedge")];
    const styled = pieces(TEXT, marks).filter((p) => p.kinds.length);
    expect(styled.map((p) => [p.text, p.kinds[0]])).toEqual([["Um", "filler"], ["I think", "hedge"]]);
  });

  it("layers a filler inside a key point instead of dropping either", () => {
    const inner = at("Um", "filler");
    const outer = { ...at("Um, lookup", "key_point") };
    const both = pieces(TEXT, [outer, inner]).find((p) => p.text === "Um")!;
    expect(both.kinds.sort()).toEqual(["filler", "key_point"]);
  });

  it("draws a pause where the gap is, and names every kind in words, not colour", () => {
    const gap = TEXT.indexOf(" lookup");
    const pause: Mark = { lane: "delivery", kind: "pause", start: gap, end: gap + 1, surface: " ", t_ms: 1, label: null };
    const html = renderToStaticMarkup(<Transcript text={TEXT} marks={[at("Um", "filler"), at("I think", "hedge"), pause]} />);
    expect(html).toContain("pause over 1.5 s");
    expect(html).toContain("filler (um, uh");
    expect(html).toContain("hedge (I think");
    expect(html).toContain('aria-label="What the marks mean"');
  });

  it("with no marks it is just the text and no legend entries", () => {
    const html = renderToStaticMarkup(<Transcript text={TEXT} marks={[]} />);
    expect(html).toContain("A hash map hashes the key.");
    expect(html).not.toContain("<li");
  });
});

describe("Measures (platform rule 2: missing is not zero)", () => {
  const m = (value: Measure["value"], unit: string, note: string | null = null): Measure => ({ value, unit, note });

  it("a null measure reads 'not measured' with its reason, and is never drawn as 0", () => {
    const html = renderToStaticMarkup(
      <MeasureGrid measures={{ pace_wpm: m(null, "wpm", "Typed answer: not measured."), fillers_per_100w: m(0, "per 100 words") }} />,
    );
    expect(html).toContain("not measured");
    expect(html).toContain("Typed answer: not measured.");
    // The real zero (no fillers) IS shown as a number; the missing one is not.
    expect(html).toMatch(/Fillers per 100 words<\/dt><dd[^>]*>0</);
    expect(html).not.toMatch(/Pace<\/dt><dd[^>]*>0/);
  });

  it("formats waits and pace for people", () => {
    expect(show(2600, "ms")).toBe("2.6 s");
    expect(show(450, "ms")).toBe("450 ms");
    expect(show(140, "wpm")).toBe("140 words/min");
    expect(show(null)).toBe("not measured");
    expect(show(true)).toBe("yes");
  });

  it("every measure shown has a plain name", () => {
    for (const k of SHOWN) expect(LABEL[k]).toBeTruthy();
  });
});
