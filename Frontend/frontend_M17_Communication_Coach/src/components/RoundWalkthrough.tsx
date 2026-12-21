/**
 * /coach/round/:roundId/walkthrough — after a round, the partner walks the student through it, part by part, led by
 * what did not land: the question, what they chose, the answer, the line it came from, why, and what to do next time.
 * Everything is worked out on the server, in code; the partner only reads it out. No round score.
 */

import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { ApiError, Button, ErrorNote, PageHeader, Spinner, candidateIdOf, useInterviewerVoice, useSession } from "@ai/core";

import { useStartRound, useWalkthrough } from "../api";
import { show, LABEL } from "../labels";
import type { Round, WalkPoint, WalkStep } from "../types";
import { Marked, PartnerFace } from "./RoundRoom";

const said = (e: unknown): string => (e instanceof ApiError ? e.detail : "Something went wrong. Please try again.");
const link = "font-medium text-brand underline-offset-4 hover:underline";

/** How a step reads in the row of steps: what is left to look at, never a mark. */
export function stepState(s: WalkStep): string {
  if (s.part === "next") return "";
  if (s.status === "skipped") return "skipped";
  if (s.status === "not_done") return "not done";
  if (s.missed.length === 0) return "all landed";
  return `${s.missed.length} to look at`;
}

export function Point({ p }: { p: WalkPoint }) {
  return (
    <li className="py-4">
      <p className="font-medium text-ink"><Marked text={p.title} /></p>
      {p.lines.map((l) => <p key={l} className="mt-1 text-sm text-ink">{l}</p>)}
      {p.quote && (
        <blockquote className="mt-2 border-l-2 border-line pl-3 text-sm italic text-ink-soft">{"\u201c"}{p.quote}{"\u201d"}</blockquote>
      )}
      {p.why && <p className="mt-2 text-sm text-ink"><span className="font-medium">Why: </span>{p.why}</p>}
      {p.tip && <p className="mt-1 text-sm text-ink-soft"><span className="font-medium text-ink">Next time: </span>{p.tip}</p>}
      {p.drill && (
        <Link to={`/coach/drill/${p.drill.id}`} className={`mt-2 inline-block text-sm ${link}`}>Practise it: {p.drill.name} →</Link>
      )}
    </li>
  );
}

function Fact({ f }: { f: WalkStep["facts"][number] }) {
  if (typeof f === "string") return <li>{f}</li>;
  return <li>{LABEL[f.name] ?? f.name}: {show(f.value, f.unit === "wpm" ? "wpm" : f.unit === "ms" ? "ms" : "")}</li>;
}

export function StepBody({ step, onAgain }: { step: WalkStep; onAgain?: () => void }) {
  if (step.part === "next") {
    return (
      <div className="space-y-5">
        {step.first ? (
          <div>
            <p className="text-sm text-ink-soft">One thing first</p>
            <p className="mt-1 text-lg font-medium text-ink"><Marked text={step.first.title} /></p>
            {step.first.tip && <p className="mt-1 text-ink-soft">{step.first.tip}</p>}
          </div>
        ) : (
          <p className="text-ink">Everything in this round landed. The next one brings new passages and a new topic.</p>
        )}
        {(step.drills ?? []).length > 0 && (
          <div>
            <p className="text-sm text-ink-soft">Drills for what didn't land</p>
            <ul className="mt-1 divide-y divide-line">
              {(step.drills ?? []).map((d) => (
                <li key={d.id} className="py-2"><Link to={`/coach/drill/${d.id}`} className={link}>{d.name} →</Link></li>
              ))}
            </ul>
          </div>
        )}
        {onAgain && <Button onClick={onAgain}>Start another round</Button>}
      </div>
    );
  }
  return (
    <div className="space-y-5">
      <p className="text-2xl font-semibold text-ink">{step.headline}</p>
      {step.status !== "done" && <p className="text-ink-soft">It counts against nothing.</p>}
      {step.question && (
        <div className="text-sm">
          <p className="text-ink-soft">The question</p>
          <p className="mt-0.5 text-ink">{step.question}</p>
          {step.answer && (
            <details className="mt-2">
              <summary className="cursor-pointer text-ink-soft">Your answer</summary>
              <p className="mt-1 whitespace-pre-wrap text-ink">{step.answer}</p>
              {step.turn_id && <Link to={`/coach/answers/${encodeURIComponent(step.turn_id)}`} className={`mt-1 inline-block ${link}`}>Open it on its timeline</Link>}
            </details>
          )}
        </div>
      )}
      {step.passage_title && <p className="text-sm text-ink-soft">Passage: {step.passage_title}</p>}
      {step.missed.length > 0 && (
        <section aria-label="What didn't land">
          <h3 className="text-sm font-semibold text-ink">What didn't land</h3>
          <ol className="divide-y divide-line">{step.missed.map((p) => <Point key={p.title} p={p} />)}</ol>
        </section>
      )}
      {step.status === "done" && step.missed.length === 0 && <p className="text-ink">Everything in this part landed.</p>}
      {step.landed.length > 0 && (
        <details className="text-sm">
          <summary className="cursor-pointer text-ink-soft">What landed ({step.landed.length})</summary>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-ink">{step.landed.map((l) => <li key={l}><Marked text={l} /></li>)}</ul>
        </details>
      )}
      <Facts facts={step.facts} />
    </div>
  );
}

/**
 * The numbers, under their own heading and apart from what landed: listed straight under "What landed (4)",
 * four "not measured" lines of a typed answer read as four things that landed (21 Dec live run, #84). What a
 * typed answer cannot measure is said once, by name, not as a line each.
 */
function Facts({ facts }: { facts: WalkStep["facts"] }) {
  if (facts.length === 0) return null;
  const measured = facts.filter((f) => typeof f === "string" || (f.value !== null && f.value !== undefined));
  const unmeasured = facts.filter((f): f is Exclude<typeof f, string> => typeof f !== "string" && (f.value === null || f.value === undefined));
  return (
    <section aria-label="The numbers" className="text-sm">
      <h3 className="font-semibold text-ink">The numbers</h3>
      {measured.length > 0 && <ul className="mt-1 space-y-0.5 text-ink-soft">{measured.map((f, i) => <Fact key={i} f={f} />)}</ul>}
      {unmeasured.length > 0 && (
        <p className="mt-1 text-ink-faint">
          Not measured this time: {unmeasured.map((f) => (LABEL[f.name] ?? f.name).toLowerCase()).join(", ")}.
        </p>
      )}
    </section>
  );
}

export function RoundWalkthrough() {
  const { roundId = "" } = useParams();
  const cid = candidateIdOf(useSession());
  const q = useWalkthrough(roundId);
  const w = q.data;
  const voice = useInterviewerVoice(null, { personaId: w?.partner.persona ?? null });
  const start = useStartRound(cid);
  const go = useNavigate();
  const [at, setAt] = useState(0);
  const [reading, setReading] = useState(false);
  const spoken = useRef<string | null>(null);

  const step = w?.steps[at] ?? null;
  useEffect(() => {
    if (!reading || !step || !w) return;
    const key = `walk-${w.round_id}-${at}`;
    if (spoken.current === key) return;
    spoken.current = key;
    voice.speak(step.say, key);
  }, [reading, step, at, w, voice]);
  useEffect(() => () => voice.stop("pause"), []); // eslint-disable-line react-hooks/exhaustive-deps -- leaving stops the voice

  if (q.isLoading) return <div className="p-8"><Spinner label="Going through your round" /></div>;
  if (q.isError || !w || !step) {
    return (
      <div className="mx-auto max-w-3xl p-8">
        <ErrorNote message="That round is not here, or it is not yours." />
        <Link to="/coach/rounds" className={`mt-4 inline-block ${link}`}>Your rounds</Link>
      </div>
    );
  }
  const move = (i: number) => {
    voice.stop("pause");
    spoken.current = null;
    setAt(Math.max(0, Math.min(w.steps.length - 1, i)));
  };
  // The face takes a Round's partner; only the partner is read from it.
  const asRound = { partner: w.partner } as Round;
  const mine = cid === w.candidate_id;

  return (
    <div className="mx-auto w-full max-w-6xl px-6 py-6">
      <PageHeader
        eyebrow={`Communication round ${w.number} · walkthrough`}
        title="What landed, and what didn't"
        subtitle={`${w.partner.name} goes through each part with you, starting with what to work on. ${w.note}`}
        actions={<Link to={`/coach/round/${w.round_id}`} className={`text-sm ${link}`}>Back to the round</Link>}
      />
      <ol className="mt-6 grid grid-cols-3 border-y border-line text-sm sm:grid-cols-6" aria-label="The walkthrough's steps">
        {w.steps.map((s, i) => (
          <li key={s.part}>
            <button type="button" onClick={() => move(i)} aria-current={i === at ? "step" : undefined}
              className={`flex w-full flex-col items-start gap-0.5 px-3 py-2.5 text-left ${i === at ? "bg-surface-sunken" : ""}`}>
              <span className={i === at ? "font-semibold text-ink" : "text-ink"}>{s.title}</span>
              <span className="text-xs text-ink-soft">{stepState(s) || " "}</span>
            </button>
          </li>
        ))}
      </ol>
      <div className="mt-6 grid gap-8 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
        <div className="space-y-3">
          <PartnerFace round={asRound} voice={voice} caption={reading ? step.say : null} />
          <div className="flex flex-wrap items-center gap-3">
            {!reading ? (
              <Button variant="secondary" size="sm" onClick={() => { spoken.current = null; setReading(true); }}>
                {w.partner.name}, talk me through it
              </Button>
            ) : (
              <Button variant="secondary" size="sm" onClick={() => { voice.stop("pause"); setReading(false); }}>Just let me read</Button>
            )}
          </div>
          {!reading && <p className="text-sm text-ink-soft">{step.say}</p>}
        </div>
        <div>
          <StepBody step={step} onAgain={mine ? () => start.mutate(undefined, { onSuccess: (r) => go(`/coach/round/${r.id}`) }) : undefined} />
          {start.isError && <ErrorNote message={said(start.error)} />}
          <div className="mt-6 flex flex-wrap items-center gap-3 border-t border-line pt-4">
            <Button variant="ghost" disabled={at === 0} onClick={() => move(at - 1)}>Back</Button>
            {at < w.steps.length - 1 ? (
              <Button onClick={() => move(at + 1)}>Next: {w.steps[at + 1]?.title}</Button>
            ) : (
              <Link to="/coach/rounds" className={link}>All your rounds</Link>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
