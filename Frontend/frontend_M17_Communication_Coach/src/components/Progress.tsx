/** /coach/progress — a small trend per measure against the student's OWN history. No ranks, no averages across students. */

import { Link } from "react-router-dom";

import { Card, PageHeader, Spinner, candidateIdOf, useSession } from "@ai/core";

import { useProfile, useTrend } from "../api";
import { CONCEPT_LABEL, LABEL, STATE_WORDS, UNIT_OF, answersCount, show } from "../labels";

const TRENDED = ["fillers_per_100w", "time_to_first_word_ms", "pace_wpm", "hedges_per_100w", "pauses_over_1500ms", "run_on_sentences"] as const;
const LOWER_IS_BETTER = new Set(["fillers_per_100w", "time_to_first_word_ms", "hedges_per_100w", "pauses_over_1500ms", "run_on_sentences"]);

function Spark({ segments }: { segments: { version: string; values: number[] }[] }) {
  const all = segments.flatMap((s) => s.values);
  const max = Math.max(...all, 1);
  const w = 220, h = 48, pad = 4;
  let x = 0;
  const step = (w - pad * 2) / Math.max(all.length - 1, 1);
  return (
    <svg viewBox={`0 0 ${w} ${h}`} className="h-12 w-full max-w-xs" role="img" aria-label={`Your last ${all.length} answers: ${all.join(", ")}`}>
      {segments.filter((s) => s.values.length).map((s, si) => {
        const pts = s.values.map((v) => { const px = pad + x * step; x += 1; return `${px},${h - pad - (v / max) * (h - pad * 2)}`; });
        return <polyline key={si} points={pts.join(" ")} fill="none" stroke="currentColor" strokeWidth="2" className="text-brand" />;
      })}
    </svg>
  );
}

function TrendCard({ cid, measure }: { cid: string; measure: string }) {
  const q = useTrend(cid, measure);
  const segs = q.data?.segments ?? [];
  const have = segs.filter((s) => s.values.length);
  const last = have.at(-1)?.values;
  if (q.isError) return null;                  // not a measure this student is shown
  return (
    <li className="rounded-xl border border-line p-4">
      <p className="text-sm font-medium text-ink">{LABEL[measure]}</p>
      {q.isLoading ? <Spinner label="Loading" /> : have.length === 0 ? (
        <p className="mt-1 text-sm italic text-ink-soft">Not enough measured answers yet. A trend needs three; {answersCount(q.data?.not_measured ?? 0)} had nothing to measure here.</p>
      ) : (
        <>
          <Spark segments={segs} />
          <p className="text-sm text-ink-soft">
            {show(last![0], UNIT_OF[measure])} → {show(last!.at(-1) ?? null, UNIT_OF[measure])} {LOWER_IS_BETTER.has(measure) ? "(lower is easier to follow)" : ""}
            {have.length > 1 && <span> · the counting method changed during this history, so each stretch stands alone</span>}
          </p>
        </>
      )}
    </li>
  );
}

export function Progress() {
  const cid = candidateIdOf(useSession());
  const profile = useProfile(cid);
  if (!cid) return <p className="p-8 text-ink-soft">Progress is for students. Sign in as a student.</p>;
  return (
    <div className="mx-auto w-full max-w-5xl px-6 py-6">
      <PageHeader eyebrow="Progress" title="Your answers over time" subtitle="Compared only with your own earlier answers. “Not measured” means there was nothing to count, not a low number." />
      <div className="mt-6 space-y-6">
        <Card title="Your habits">
          <ul className="grid sm:grid-cols-2 sm:gap-x-10">
            {profile.data?.states.map((s) => (
              <li key={s.concept} className="flex justify-between gap-3 border-b border-line py-2.5 text-sm">
                <span className="text-ink">{CONCEPT_LABEL(s.concept)}</span>
                <span className="text-ink-soft">{STATE_WORDS[s.state]}</span>
              </li>
            ))}
          </ul>
        </Card>
        {/* Round 3: six cards said the same "not enough answers yet"; until there are three spoken answers it is
            said once. */}
        {profile.data && (profile.data.spoken_answers ?? 0) < 3 ? (
          <p className="text-sm text-ink-soft">
            Trends for fillers, pace, pauses, hedges, run-on sentences and the time to your first word appear after three
            answers said out loud; you have {profile.data.spoken_answers ?? 0}. Typed answers don&rsquo;t count here.
          </p>
        ) : (
          <ul className="grid gap-3 sm:grid-cols-2">
            {TRENDED.map((m) => <TrendCard key={m} cid={cid} measure={m} />)}
          </ul>
        )}
        <Link to="/coach" className="inline-block font-medium text-brand underline-offset-4 hover:underline">Back to your coach</Link>
      </div>
    </div>
  );
}
