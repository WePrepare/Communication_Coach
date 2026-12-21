/** /coach/rounds — every communication round a student has done: how many, and what each part found, over time. */

import { Link, useNavigate } from "react-router-dom";

import { ApiError, Button, Card, EmptyState, ErrorNote, PageHeader, Spinner, candidateIdOf, useSession } from "@ai/core";

import { useRounds, useStartRound } from "../api";
import { PART_NAME, PART_ORDER, summaryText } from "../round";

const said = (e: unknown): string => (e instanceof ApiError ? e.detail : "Something went wrong. Please try again.");
const day = (iso: string): string => new Date(iso).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });

export function Rounds() {
  const cid = candidateIdOf(useSession());
  const rounds = useRounds(cid);
  const start = useStartRound(cid);
  const go = useNavigate();

  if (!cid) return <p className="p-8 text-ink-soft">Rounds are for students. Sign in as a student to see yours.</p>;
  if (rounds.isLoading) return <div className="p-8"><Spinner label="Loading your rounds" /></div>;
  const h = rounds.data;
  const open = h?.rounds.find((r) => r.status === "open");
  const begin = () => start.mutate(undefined, { onSuccess: (r) => go(`/coach/round/${r.id}`) });

  return (
    <div className="mx-auto w-full max-w-6xl px-6 py-6">
      <PageHeader
        eyebrow="Communication coach"
        title="Your communication rounds"
        subtitle={`Speaking, listening, reading, grammar and a conversation, in one sitting. ${h?.note ?? ""}`}
        actions={<Button onClick={begin} disabled={start.isPending}>{open ? `Continue round ${open.number}` : "Start a round"}</Button>}
      />
      <div className="mt-6 space-y-6">
        {start.isError && <ErrorNote message={said(start.error)} />}
        {rounds.isError && <ErrorNote message="Your rounds could not be loaded. Try again in a moment." />}
        {h && h.started === 0 && (
          <EmptyState icon="mic" title="No rounds yet" action={<Button onClick={begin} disabled={start.isPending}>Start your first round</Button>}>
            A round takes about fifteen minutes. Each part is checked on its own; there is no round score.
          </EmptyState>
        )}
        {h && h.started > 0 && (
          <Card title={`${h.started} ${h.started === 1 ? "round" : "rounds"} started · ${h.finished} finished`}>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[56rem] text-sm">
                <thead className="text-left text-ink-soft">
                  <tr>
                    <th className="py-2 pr-4 font-medium">Round</th>
                    {PART_ORDER.map((p) => <th key={p} className="py-2 pr-4 font-medium">{PART_NAME[p]}</th>)}
                    <th className="py-2 font-medium"><span className="sr-only">Open</span></th>
                  </tr>
                </thead>
                <tbody>
                  {h.rounds.map((r) => (
                    <tr key={r.id} className="border-t border-line align-top">
                      <td className="py-2.5 pr-4 text-ink">
                        <span className="font-medium">{r.number}</span>
                        <span className="block text-xs text-ink-soft">{day(r.started_at)}{r.status === "open" ? " · open" : ""}</span>
                        <span className="block text-xs text-ink-soft">{r.topic} with {r.partner}</span>
                      </td>
                      {PART_ORDER.map((p) => <td key={p} className="py-2.5 pr-4 text-ink">{summaryText(p, r.parts[p])}</td>)}
                      <td className="py-2.5">
                        <Link to={r.status === "finished" ? `/coach/round/${r.id}/walkthrough` : `/coach/round/${r.id}`}
                          className="font-medium text-brand underline-offset-4 hover:underline">
                          {r.status === "finished" ? "Walkthrough" : "Continue"}
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
