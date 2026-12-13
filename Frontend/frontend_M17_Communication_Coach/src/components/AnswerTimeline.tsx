/** /coach/answers/:turnId — one answer, moment by moment: words, pauses, fillers, key points. Reached from M06 notes, M20 report, M13. */

import { Link, useParams } from "react-router-dom";

import { Button, Card, ErrorNote, PageHeader, Spinner } from "@ai/core";

import { useDispute, useTimeline } from "../api";
import { StarRebuild } from "./StarRebuild";
import { TimeChart } from "./TimeChart";
import { MeasureGrid } from "./MeasureGrid";
import { Transcript } from "./Transcript";

export function AnswerTimeline() {
  const { turnId } = useParams();
  const q = useTimeline(turnId);
  const dispute = useDispute(turnId ?? "");

  if (q.isLoading) return <div className="p-8"><Spinner label="Loading your answer" /></div>;
  if (q.isError || !q.data) {
    return (
      <div className="mx-auto max-w-3xl p-8">
        <ErrorNote message="That answer is not here, or it is not yours." />
        <Link to="/coach" className="mt-4 inline-block font-medium text-brand underline-offset-4 hover:underline">Back to your coach</Link>
      </div>
    );
  }
  const t = q.data;
  const marks = Object.values(t.lanes).flat();
  const omitted = Object.entries(t.omitted);
  return (
    <div className="mx-auto w-full max-w-4xl px-6 py-6">
      <PageHeader
        eyebrow="Your answer"
        title={t.question ?? "How this answer sounded"}
        subtitle={
          t.modality === "typed"
            ? "A typed answer: structure only. Pace, pauses and fillers are not measured."
            : "Counted from your own words and timing. Nothing here is a score."
        }
      />
      <div className="mt-6 space-y-6">
        {t.mic_note && <p className="rounded-xl border border-line px-4 py-3 text-ink">{t.mic_note}</p>}
        {t.duration_ms !== null && !t.coaching_off && (
          <Card title="On one timeline" eyebrow="Content above, delivery below"><TimeChart timeline={t} /></Card>
        )}
        <Card title="What you said">
          <Transcript text={t.text} marks={marks} />
          {marks.some((m) => m.kind === "filler") && (
            <Button className="mt-3" size="sm" variant="ghost" disabled={dispute.isPending} onClick={() => dispute.mutate()}>
              The filler count is wrong: leave this answer out
            </Button>
          )}
        </Card>
        {!t.coaching_off && <StarRebuild turnId={t.turn_id} />}
        {t.missed_key_points.length > 0 && (
          <Card title="Key points not reached">
            <ul className="list-disc pl-5 text-sm text-ink">{t.missed_key_points.map((m) => <li key={m}>{m}</li>)}</ul>
          </Card>
        )}
        <section aria-label="Measures">
          <h2 className="mb-3 text-sm font-semibold text-ink">The numbers</h2>
          <MeasureGrid measures={t.measures} />
        </section>
        {(omitted.length > 0 || !t.audio.available) && (
          <Card title="Not shown, and why">
            <ul className="space-y-1 text-sm text-ink-soft">
              {omitted.map(([lane, why]) => <li key={lane}><span className="font-medium text-ink">{lane.replace("_", " ")}:</span> {why}</li>)}
              {!t.audio.available && <li><span className="font-medium text-ink">Playback:</span> {t.audio.reason}</li>}
            </ul>
          </Card>
        )}
        <Link to="/coach" className="inline-block font-medium text-brand underline-offset-4 hover:underline">Back to your coach</Link>
      </div>
    </div>
  );
}
