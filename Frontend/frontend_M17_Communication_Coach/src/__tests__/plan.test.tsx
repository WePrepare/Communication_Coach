import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { CoachingCards } from "../components/Coaching";
import { TimeChart, events } from "../components/TimeChart";
import { Transcript } from "../components/Transcript";
import { clock } from "../labels";
import type { Coaching, CoachingItem, Mark, Timeline } from "../types";

const item = (signal: string, rank: CoachingItem["rank"]): CoachingItem => ({
  rank, signal, concept: "project_storytelling", observation: `Observation ${signal}.`, why_it_matters: "Why.", action: "Do.",
  evidence: [{ kind: "transcript_span", turn_id: "t1", source_module: "M06", span: [0, 7], t_start_ms: 0, t_end_ms: 1, clip_uri: null, caption: "I built" }],
  drill_id: "star_rebuild", estimated_minutes: 1, baseline_comparison: null, plateau: false,
});
const coaching = (fine: boolean): Coaching => ({
  items: [item("star_incomplete", "primary"), item("rambling", "secondary")], message: "", english_is_not_the_issue: fine, coaching_off: false,
});
const render = (el: React.ReactElement) => renderToStaticMarkup(<MemoryRouter>{el}</MemoryRouter>);

describe("coaching items", () => {
  it("quotes the student under every item", () => {
    const html = render(<CoachingCards coaching={coaching(false)} />);
    expect(html.match(/I built/g)).toHaveLength(2);
    expect(html).not.toContain("English");
  });

  it("says the English is not the issue only when the server says so", () => {
    expect(render(<CoachingCards coaching={coaching(true)} />)).toContain("Your English is not the issue here");
  });
});

const mark = (kind: Mark["kind"], t: number, lane = "delivery"): Mark =>
  ({ lane, kind, start: 0, end: 2, surface: "um", t_ms: t, t_end_ms: t + 500, label: null });
const timeline = (over: Partial<Timeline> = {}): Timeline => ({
  turn_id: "t1", source_module: "M06", modality: "spoken", text: "um", question: null, counter_version: "speech-1",
  lanes: { delivery: [mark("filler", 70_000), mark("hedge", 1)], key_points: [mark("key_point", 108_000, "key_points")] },
  omitted: {}, measures: {}, missed_key_points: [], audio: { available: false, reason: "" }, duration_ms: 124_000,
  lead_time_ms: 3800, best_content_moment_ms: 108_000, attention_risk_ms: 60_000, attention_note: "General guidance.",
  mic_note: null, coaching_off: false, disposition: "coaching", ...over,
});

describe("the time chart", () => {
  it("orders events in time and leaves hedges to the transcript", () => {
    expect(events(timeline()).map((m) => m.kind)).toEqual(["filler", "key_point"]);
  });

  it("says both markers in words and offers a table", () => {
    const html = render(<TimeChart timeline={timeline()} />);
    expect(html).toContain("arrived at 1:48");
    expect(html).toContain("From about 1:00");
    expect(html).toContain("General guidance.");
    expect(html).toContain("<table");
    expect(clock(124_000)).toBe("2:04");
  });

  it("draws nothing without times (a typed answer)", () => {
    expect(render(<TimeChart timeline={timeline({ duration_ms: null })} />)).toBe("");
  });

  it("does not paint a filler cluster over the words twice", () => {
    expect(render(<Transcript text="um" marks={[mark("filler_cluster", 0)]} />)).not.toContain("mk-filler_cluster");
  });
});
