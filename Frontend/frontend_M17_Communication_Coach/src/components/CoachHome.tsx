/** /coach — the one focus with its evidence (and at most two more), the drills, what was asked of you, your switches. */

import { Link, useNavigate } from "react-router-dom";

import { Button, Card, EmptyState, PageHeader, Spinner, candidateIdOf, useSession } from "@ai/core";

import { useCoaching, useDrills, useMoments, usePrescriptions, useProfile, useRounds, useSaveSettings, useSettings, useSkip, useStartRound } from "../api";
import { CoachingCards } from "./Coaching";
import { CONCEPT_LABEL, STATE_WORDS, answersCount, clock, noFocusHeading } from "../labels";

export function CoachHome() {
  const session = useSession();
  const cid = candidateIdOf(session);
  const profile = useProfile(cid);
  const rx = usePrescriptions(cid);
  const drills = useDrills(cid);
  const coaching = useCoaching(cid);
  const moments = useMoments(cid);
  const settings = useSettings(cid);
  const save = useSaveSettings(cid);
  const skip = useSkip(cid);
  const rounds = useRounds(cid);
  const startRound = useStartRound(cid);
  const go = useNavigate();

  if (!cid) return <p className="p-8 text-ink-soft">The coach is for students. Sign in as a student to see yours.</p>;
  if (profile.isLoading) return <div className="p-8"><Spinner label="Loading" /></div>;
  const p = profile.data;
  const none = noFocusHeading(p?.spoken_answers);

  if (p?.coaching_off) {
    return (
      <div className="mx-auto w-full max-w-3xl px-6 py-6">
        <EmptyState title="Communication coaching is off" action={<Button onClick={() => save.mutate({ coaching_off: false })}>Turn it on</Button>}>
          Nothing about how you speak is shown. Your marks elsewhere are not affected.
        </EmptyState>
      </div>
    );
  }

  return (
    <div className="mx-auto w-full max-w-5xl px-6 py-6">
      <PageHeader
        eyebrow="Communication coach"
        title="Say it the way you know it"
        subtitle="Short spoken drills on the one habit that costs you most. Counted from your own answers, never judged."
        actions={<Link to="/coach/card" className="text-sm font-medium text-brand underline-offset-4 hover:underline">Your communication card</Link>}
      />

      <div className="mt-6 space-y-6">
        {coaching.data && coaching.data.items.length > 0 ? (
          <CoachingCards coaching={coaching.data} />
        ) : (
          <EmptyState
            icon="mic"
            title={none.title}
            action={
              none.needsAnswers ? (
                <Link to="/mock" className="inline-flex h-10 items-center rounded-full bg-brand px-5 text-sm font-semibold text-on-brand hover:bg-brand-hover">
                  Start an interview
                </Link>
              ) : undefined
            }
          >
            {/* 2026-12-10: the coach counts answers spoken out loud. "Do a first interview"
                was said to students with several typed interviews behind them. */}
            {none.needsAnswers && p
              ? `The coach listens to answers you say out loud: ${p.spoken_answers ?? 0} of 3 so far. Typed answers don't count here. In your next interview or viva, press the mic and answer aloud. Nothing here counts against you.`
              : coaching.data?.message ?? p?.message ?? "The coach isn't available right now. Try reloading in a moment."}
          </EmptyState>
        )}

        <RoundCard
          started={rounds.data?.started ?? 0}
          finished={rounds.data?.finished ?? 0}
          open={rounds.data?.rounds.find((r) => r.status === "open")?.number ?? null}
          starting={startRound.isPending}
          onStart={() => startRound.mutate(undefined, { onSuccess: (r) => go(`/coach/round/${r.id}`) })}
        />

        {moments.data && moments.data.moments.length > 0 && (
          <Card title="Your moments" action={<Link to="/coach/drill/hear_yourself" className="text-sm font-medium text-brand underline-offset-4 hover:underline">Practise these</Link>}>
            <ul className="divide-y divide-line">
              {moments.data.moments.map((m) => (
                <li key={`${m.turn_id}-${m.t_start_ms}`} className="py-2">
                  <Link to={`/coach/answers/${encodeURIComponent(m.turn_id)}`} className="text-ink hover:text-brand">
                    <span className="mr-2 font-mono text-xs text-ink-soft">{clock(m.t_start_ms)}</span>“{m.caption}”
                  </Link>
                </li>
              ))}
            </ul>
            <p className="mt-2 text-xs text-ink-soft">{moments.data.audio.reason}</p>
          </Card>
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
          {/* Round 3: hairline rows in two columns, not seventeen boxes inside a card. */}
          <ul className="grid sm:grid-cols-2 sm:gap-x-10">
            {p?.states.map((s) => (
              <li key={s.concept} className="flex items-center justify-between gap-3 border-b border-line py-2.5 text-sm">
                <span className="text-ink">{CONCEPT_LABEL(s.concept)}</span>
                <span className="text-ink-soft">
                  {STATE_WORDS[s.state]}{s.state !== "untested" ? ` · ${answersCount(s.evidence_count)}` : ""}
                </span>
              </li>
            ))}
          </ul>
        </Card>

        <Card title="All drills">
          {/* Round 3: each drill is one row you can click, not a filled card inside a card. */}
          <ul className="grid sm:grid-cols-2 sm:gap-x-10">
            {drills.data?.map((d) => (
              <li key={d.id} className="border-b border-line">
                <Link to={`/coach/drill/${d.id}`} className="group flex items-start gap-4 py-3.5">
                  <span className="min-w-0 flex-1">
                    <span className="block font-medium text-ink group-hover:text-brand">
                      {d.name} <span className="text-xs font-normal text-ink-soft">· {Math.round(d.time_limit_s / 60 * 10) / 10} min</span>
                    </span>
                    <span className="mt-1 block text-sm text-ink-soft">{d.instruction}</span>
                  </span>
                  <span className="shrink-0 pt-0.5 text-sm font-medium text-brand">Start →</span>
                </Link>
              </li>
            ))}
          </ul>
        </Card>

        <fieldset className="space-y-2 text-sm text-ink-soft">
          <legend className="sr-only">Your settings</legend>
          <label className="flex items-start gap-2">
            <input
              type="checkbox"
              className="mt-1"
              checked={settings.data?.filler_coaching_off ?? false}
              onChange={(e) => save.mutate({ filler_coaching_off: e.target.checked })}
            />
            <span>
              Don't measure or coach how fluently I speak: fillers, restarts, pauses, pace or how quickly I start. No reason
              needed, none is stored, and staff cannot see this setting.
            </span>
          </label>
          <label className="flex items-start gap-2">
            <input
              type="checkbox"
              className="mt-1"
              checked={settings.data?.grammar_check_on ?? false}
              onChange={(e) => save.mutate({ grammar_check_on: e.target.checked })}
            />
            <span>
              Point out grammar slips in my typed answers. Off unless you turn it on. Spoken answers are never checked for
              grammar, and Indian English is not a slip.
            </span>
          </label>
          <button type="button" className="font-medium text-brand underline-offset-4 hover:underline" onClick={() => save.mutate({ coaching_off: true })}>
            Turn communication coaching off
          </button>
        </fieldset>
      </div>
    </div>
  );
}

/** The communication round: all five skills in one sitting, and how many rounds so far. */
export function RoundCard({ started, finished, open, starting, onStart }: {
  started: number; finished: number; open: number | null; starting: boolean; onStart: () => void;
}) {
  return (
    <Card
      title="Communication round"
      action={started > 0 ? <Link to="/coach/rounds" className="text-sm font-medium text-brand underline-offset-4 hover:underline">Your rounds</Link> : undefined}
    >
      <p className="text-ink">
        Speaking, listening, reading, grammar, and a conversation with someone from the interview cast, in one sitting of
        about fifteen minutes. Each part is checked on its own; there is no round score.
      </p>
      <div className="mt-4 flex flex-wrap items-center gap-4">
        <Button onClick={onStart} disabled={starting}>{open !== null ? `Continue round ${open}` : started > 0 ? "Start another round" : "Start a round"}</Button>
        {started > 0 && (
          <span className="text-sm text-ink-soft">
            {started} {started === 1 ? "round" : "rounds"} started · {finished} finished
          </span>
        )}
      </div>
    </Card>
  );
}
