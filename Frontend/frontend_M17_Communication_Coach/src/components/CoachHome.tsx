/** /coach — the one focus (a sentence and a quote from the student's own answer), its drill, open prescriptions. */

import { Link, useNavigate } from "react-router-dom";

import { Button, Card, EmptyState, PageHeader, Spinner, candidateIdOf, useSession } from "@ai/core";

import { useDrills, usePrescriptions, useProfile, useSaveSettings, useSettings, useSkip } from "../api";
import { CONCEPT_LABEL, STATE_WORDS, answersCount, noFocusHeading } from "../labels";

export function CoachHome() {
  const session = useSession();
  const cid = candidateIdOf(session);
  const profile = useProfile(cid);
  const rx = usePrescriptions(cid);
  const drills = useDrills();
  const settings = useSettings(cid);
  const save = useSaveSettings(cid);
  const skip = useSkip(cid);
  const go = useNavigate();

  if (!cid) return <p className="p-8 text-ink-soft">The coach is for students. Sign in as a student to see yours.</p>;
  if (profile.isLoading) return <div className="p-8"><Spinner label="Loading" /></div>;
  const p = profile.data;
  const none = noFocusHeading(p?.spoken_answers);

  return (
    <div className="mx-auto w-full max-w-5xl px-6 py-6">
      <PageHeader
        eyebrow="Communication coach"
        title="Say it the way you know it"
        subtitle="Short spoken drills on the one habit that costs you most. Counted from your own answers, never judged."
        actions={<Link to="/coach/card" className="text-sm font-medium text-brand underline-offset-4 hover:underline">Your communication card</Link>}
      />

      <div className="mt-6 space-y-6">
        {p && p.focus ? (
          <Card title="Your one focus" eyebrow={CONCEPT_LABEL(p.focus.concept)}>
            <p className="text-ink">{p.message}</p>
            <blockquote className="mt-3 border-l-4 border-line pl-4 text-ink-soft">“{p.focus.quote}”</blockquote>
            <p className="mt-1 text-xs text-ink-soft">From your own answer.</p>
            <div className="mt-4 flex flex-wrap gap-3">
              {p.focus_drill && (
                <Button onClick={() => go(`/coach/drill/${p.focus_drill!.id}`)}>Start “{p.focus_drill.name}”</Button>
              )}
              <Link to={`/coach/answers/${encodeURIComponent(p.focus.turn_id)}`} className="self-center font-medium text-brand underline-offset-4 hover:underline">
                See that answer
              </Link>
            </div>
          </Card>
        ) : (
          <EmptyState
            title={none.title}
            action={none.needsAnswers ? <Link to="/mock" className="font-medium text-brand underline-offset-4 hover:underline">Start an interview</Link> : undefined}
          >
            {/* 2026-12-10: the coach counts answers spoken out loud. "Do a first interview"
                was said to students with several typed interviews behind them. */}
            {none.needsAnswers && p
              ? `The coach listens to answers you say out loud: ${p.spoken_answers ?? 0} of 3 so far. Typed answers don't count here. In your next interview or viva, press the mic and answer aloud. Nothing here counts against you.`
              : p?.message ?? "Check that the coach is running, then reload the page."}
          </EmptyState>
        )}

        {rx.data && rx.data.open.length > 0 && (
          <Card title="Asked of you">
            <ul className="divide-y divide-line">
              {rx.data.open.map((r) => (
                <li key={r.id} className="flex flex-wrap items-center gap-3 py-2">
                  <div className="min-w-0 flex-1">
                    <p className="font-medium text-ink">{r.name}{r.length_s ? ` · ${Math.round(r.length_s / 60 * 10) / 10} min` : ""}</p>
                    {r.reason && <p className="text-sm text-ink-soft">{r.reason}</p>}
                  </div>
                  <Button size="sm" onClick={() => go(`/coach/drill/${r.drill}`)}>Do it</Button>
                  <Button size="sm" variant="ghost" onClick={() => skip.mutate(r.id)}>Skip</Button>
                </li>
              ))}
            </ul>
          </Card>
        )}

        <Card title="Your habits" action={<Link to="/coach/progress" className="text-sm font-medium text-brand underline-offset-4 hover:underline">Progress</Link>}>
          <ul className="grid gap-2 sm:grid-cols-2">
            {p?.states.map((s) => (
              <li key={s.concept} className="flex items-center justify-between rounded-xl border border-line px-3 py-2 text-sm">
                <span className="text-ink">{CONCEPT_LABEL(s.concept)}</span>
                <span className="text-ink-soft">
                  {STATE_WORDS[s.state]}{s.state !== "untested" ? ` · ${answersCount(s.evidence_count)}` : ""}
                </span>
              </li>
            ))}
          </ul>
        </Card>

        <Card title="All drills">
          <ul className="grid gap-3 sm:grid-cols-2">
            {drills.data?.map((d) => (
              <li key={d.id} className="rounded-2xl border border-line bg-surface-raised p-3">
                <p className="font-medium text-ink">{d.name} <span className="text-xs font-normal text-ink-soft">· {Math.round(d.time_limit_s / 60 * 10) / 10} min</span></p>
                <p className="mt-1 text-sm text-ink-soft">{d.instruction}</p>
                <Link to={`/coach/drill/${d.id}`} className="mt-2 inline-block text-sm font-medium text-brand underline-offset-4 hover:underline">Start</Link>
              </li>
            ))}
          </ul>
        </Card>

        <label className="flex items-center gap-2 text-sm text-ink-soft">
          <input
            type="checkbox"
            checked={settings.data?.filler_coaching_off ?? false}
            onChange={(e) => save.mutate({ filler_coaching_off: e.target.checked })}
          />
          Turn off filler and restart coaching
        </label>
      </div>
    </div>
  );
}
