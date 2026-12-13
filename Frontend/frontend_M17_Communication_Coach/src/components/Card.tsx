/**
 * /coach/card — the communication card: where you started, where you are, what shows up, the path, what is next.
 * Words and the student's own numbers. No score, no level, no rank, and nobody else on it. Printable.
 */

import { Link, useNavigate } from "react-router-dom";

import { Button, Card, EmptyState, ErrorNote, PageHeader, Spinner, candidateIdOf, useSession } from "@ai/core";

import { useCard } from "../api";
import { CONCEPT_LABEL, UNIT_OF, VERDICT_WORDS, show } from "../labels";

const when = (iso: string) => new Date(iso).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });

export function CommunicationCard() {
  const session = useSession();
  const cid = candidateIdOf(session);
  const card = useCard(cid);
  const go = useNavigate();

  if (!cid) return <p className="p-8 text-ink-soft">The card is for students. Sign in as a student to see yours.</p>;
  if (card.isLoading) return <div className="p-8"><Spinner label="Loading" /></div>;
  if (card.isError || !card.data) {
    return <div className="mx-auto max-w-3xl p-8"><ErrorNote message="Your card could not be loaded." onRetry={() => card.refetch()} /></div>;
  }
  const c = card.data;

  if (c.coaching_off) {
    return <div className="mx-auto max-w-3xl p-8"><EmptyState title="Communication coaching is off" action={<Link to="/coach">Back to your coach</Link>}>{c.changes_note}</EmptyState></div>;
  }

  return (
    <div className="mx-auto w-full max-w-4xl px-6 py-6 print:max-w-none print:px-0">
      <PageHeader
        eyebrow="Communication coach"
        title="Your communication card"
        subtitle="Where you started, where you are, and what to do next. Compared only with your own earlier answers."
        actions={<Button variant="secondary" onClick={() => window.print()} className="print:hidden">Print or save as PDF</Button>}
      />

      <div className="mt-6 space-y-6">
        <p className="text-sm text-ink-soft">{c.how_to_read}</p>

        <Card title="Where you started, and where you are" eyebrow="Baseline and re-check">
          {!c.baseline ? (
            <EmptyState icon="mic" title="Your baseline is not ready yet">{c.changes_note}</EmptyState>
          ) : (
            <>
              <p className="text-sm text-ink-soft">
                Baseline: your first {c.baseline.answers} spoken answers ({when(c.baseline.from)}
                {c.baseline.from !== c.baseline.to ? ` to ${when(c.baseline.to)}` : ""}).
                {c.latest && <> Re-check: your latest {c.latest.answers} ({when(c.latest.from)} to {when(c.latest.to)}).</>}
              </p>
              {c.latest ? (
                <table className="mt-3 w-full text-left text-sm">
                  <thead>
                    <tr className="text-ink-soft">
                      <th className="py-1 pr-3 font-medium">Measure</th><th className="pr-3 font-medium">Baseline</th>
                      <th className="pr-3 font-medium">Now</th><th className="font-medium">What changed</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-line">
                    {c.changes.map((x) => (
                      <tr key={x.measure}>
                        <td className="py-1.5 pr-3 text-ink">{x.label}</td>
                        <td className="pr-3">{show(x.before, UNIT_OF[x.measure])}</td>
                        <td className="pr-3">{show(x.after, UNIT_OF[x.measure])}</td>
                        <td>{VERDICT_WORDS[x.verdict] ?? "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p className="mt-3 text-ink">{c.changes_note}</p>
              )}
              {c.latest && c.changes_note && <p className="mt-3 text-sm text-ink-soft">{c.changes_note}</p>}
            </>
          )}
        </Card>

        <Card title="What shows up in your answers">
          {c.habits.seen.length === 0 && c.habits.steady.length === 0 ? (
            <p className="text-ink-soft">
              {c.baseline ? "No habit is showing up as steady yet." : "Nothing is claimed until you have three spoken answers."}
            </p>
          ) : (
            <ul className="space-y-1 text-ink">
              {c.habits.seen.map((h) => <li key={h}>{CONCEPT_LABEL(h)}: showing up in your answers</li>)}
              {c.habits.steady.map((h) => <li key={h}>{CONCEPT_LABEL(h)}: steady</li>)}
            </ul>
          )}
          {c.focus && (
            <div className="mt-4 border-t border-line pt-3">
              <p className="text-sm text-ink-soft">Your one focus</p>
              <p className="text-ink">{CONCEPT_LABEL(c.focus.concept)}</p>
              <blockquote className="mt-2 border-l-4 border-line pl-3 text-ink-soft">“{c.focus.quote}”</blockquote>
              <p className="mt-1 text-xs text-ink-soft">From your own answer.</p>
            </div>
          )}
        </Card>

        <Card title="Your path" eyebrow={`${c.drills_done} of ${c.drills_total} drills tried`}>
          <div className="space-y-4">
            {c.path.map((s) => (
              <div key={s.stage}>
                <p className="font-medium text-ink">{s.title}</p>
                <p className="text-sm text-ink-soft">{s.blurb}</p>
                <ul className="mt-2 flex flex-wrap gap-2">
                  {s.drills.map((d) => (
                    <li key={d.id}>
                      <Link
                        to={`/coach/drill/${d.id}`}
                        className={`rounded-full border px-3 py-1 text-sm ${d.done ? "border-brand text-brand" : "border-line text-ink-soft"}`}
                      >
                        {d.done ? "✓ " : ""}{d.name}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
          {c.next_drill ? (
            <div className="mt-4 border-t border-line pt-3 print:hidden">
              <p className="text-ink">Next: <strong>{c.next_drill.name}</strong>. {c.next_drill.why}</p>
              <div className="mt-2"><Button onClick={() => go(`/coach/drill/${c.next_drill!.id}`)}>Start “{c.next_drill.name}”</Button></div>
            </div>
          ) : (
            <p className="mt-4 border-t border-line pt-3 text-ink">You have tried every drill. Re-answering a real question is the best way to keep going.</p>
          )}
        </Card>

        <p className="text-sm text-ink-soft print:hidden">
          <Link to="/coach/how-we-measure" className="font-medium text-brand underline-offset-4 hover:underline">How we measure, and what we do not</Link>
          {" · "}
          <Link to="/coach" className="font-medium text-brand underline-offset-4 hover:underline">Back to your coach</Link>
        </p>
      </div>
    </div>
  );
}
