/**
 * One answer on one time axis: what you got right above the line, how it sounded below. The two markers are said in
 * words, and the table under the chart carries everything the chart does.
 */

import { clock } from "../labels";
import type { Timeline } from "../types";

const KIND: Record<string, string> = {
  key_point: "Key point", pause: "Pause", filler_cluster: "Fillers close together", filler: "Filler",
  restart: "Restart", repetition: "Going over it again",
};

export function events(t: Timeline) {
  return [...(t.lanes.key_points ?? []), ...(t.lanes.delivery ?? [])]
    .filter((m) => m.kind !== "hedge" && m.t_ms !== null)
    .sort((a, b) => a.t_ms! - b.t_ms!);
}

export function TimeChart({ timeline }: { timeline: Timeline }) {
  const total = timeline.duration_ms;
  const list = events(timeline);
  if (!total || (list.length === 0 && timeline.lead_time_ms === null)) return null;
  const pct = (ms: number) => `${Math.min(100, (ms / total) * 100)}%`;
  const bar = (above: boolean) =>
    list.filter((m) => (m.kind === "key_point") === above).map((m, i) => (
      <span
        key={`${m.kind}-${m.start}-${i}`}
        className={`absolute h-3 rounded-sm ${above ? "bottom-1/2 bg-brand" : "top-1/2 border border-ink-soft bg-surface-raised"}`}
        style={{ left: pct(m.t_ms!), width: `max(4px, ${pct(Math.max(0, (m.t_end_ms ?? m.t_ms!) - m.t_ms!))})` }}
        title={`${clock(m.t_ms!)} ${KIND[m.kind]}: ${m.surface.trim()}`}
      />
    ));
  return (
    <div>
      <div className="relative h-10" role="img" aria-label={`Timeline of a ${clock(total)} answer; the table below lists it`}>
        <span className="absolute inset-x-0 top-1/2 border-t border-line" />
        {bar(true)}
        {bar(false)}
      </div>
      <p className="flex justify-between font-mono text-xs text-ink-soft"><span>0:00</span><span>{clock(total)}</span></p>
      <ul className="mt-2 space-y-1 text-sm text-ink">
        {timeline.lead_time_ms !== null && timeline.lead_time_ms > 1500 && <li>{(timeline.lead_time_ms / 1000).toFixed(1)} s of silence before you started.</li>}
        {timeline.best_content_moment_ms !== null && <li>Your latest key point arrived at {clock(timeline.best_content_moment_ms)}.</li>}
        {timeline.attention_risk_ms !== null && (
          <li>
            From about {clock(timeline.attention_risk_ms)} you may be losing the listener.
            <span className="block text-xs text-ink-soft">{timeline.attention_note}</span>
          </li>
        )}
      </ul>
      {list.length > 0 && (
        <details className="mt-3 text-sm">
          <summary className="cursor-pointer text-ink-soft">The same as a table</summary>
          <table className="mt-2 w-full text-left">
            <thead className="text-ink-soft"><tr><th className="font-medium">At</th><th className="font-medium">What</th><th className="font-medium">Your words</th></tr></thead>
            <tbody>
              {list.map((m, i) => (
                <tr key={i} className="border-t border-line">
                  <td className="py-1 pr-3 font-mono">{clock(m.t_ms!)}</td><td className="pr-3">{KIND[m.kind]}</td><td>{m.surface.trim() || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </details>
      )}
    </div>
  );
}
