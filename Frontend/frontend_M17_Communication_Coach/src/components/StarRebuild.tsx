/** Your story, in order, in your own words. A missing part is a blank for you to fill; nothing is ever written for you. */

import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { Button, Card } from "@ai/core";

import { useSaveResult, useStar } from "../api";

const PARTS = ["situation", "task", "action", "result"] as const;

export function StarRebuild({ turnId }: { turnId: string }) {
  const q = useStar(turnId);
  const save = useSaveResult(turnId);
  const go = useNavigate();
  const [text, setText] = useState("");
  const s = q.data;
  if (!s || !s.story) return null;
  return (
    <Card title="Your story, in order" eyebrow="Your words, reordered">
      {s.components ? (
        <dl className="space-y-3">
          {PARTS.map((p) => (
            <div key={p}>
              <dt className="text-xs font-semibold uppercase text-ink-soft">{p}</dt>
              <dd className="text-ink">
                {s.components![p] ?? (p === "result" && s.your_result ? (
                  <>{s.your_result} <span className="text-xs text-ink-soft">(added by you)</span></>
                ) : (
                  <span className="italic text-ink-soft">{s.prompts?.[p]}</span>
                ))}
              </dd>
            </div>
          ))}
        </dl>
      ) : (
        <ul className="space-y-1 text-ink">
          {s.segments.map((g) => <li key={g.start}><span className="text-xs uppercase text-ink-soft">{g.part ?? "other"}</span> {g.text}</li>)}
        </ul>
      )}
      {s.missing?.includes("result") && (
        <div className="mt-3">
          <label className="block text-sm text-ink-soft">
            You never said how it turned out. Your result:
            <input className="mt-1 w-full rounded-xl border border-line bg-surface p-2 text-ink" value={text} maxLength={600} onChange={(e) => setText(e.target.value)} />
          </label>
          <Button className="mt-2" size="sm" variant="secondary" disabled={!text.trim() || save.isPending} onClick={() => save.mutate(text.trim())}>Save</Button>
        </div>
      )}
      <div className="mt-4">
        <Button onClick={() => go(`/coach/drill/star_rebuild?turn=${encodeURIComponent(turnId)}`)}>Record it this way</Button>
      </div>
    </Card>
  );
}
