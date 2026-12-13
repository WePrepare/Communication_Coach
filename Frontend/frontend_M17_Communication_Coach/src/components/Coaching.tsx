/** The coaching items: one primary and at most two more, each quoting the student: what happened, why it matters, what to do. */

import { Link, useNavigate } from "react-router-dom";

import { Button, Card } from "@ai/core";

import { CONCEPT_LABEL } from "../labels";
import type { Coaching, CoachingItem } from "../types";

const answerLink = "font-medium text-brand underline-offset-4 hover:underline";

function Quote({ item }: { item: CoachingItem }) {
  const first = item.evidence[0]!;
  return (
    <>
      <blockquote className="mt-3 border-l-4 border-line pl-4 text-ink-soft">“{first.caption}”</blockquote>
      <p className="mt-1 text-xs text-ink-soft">
        From your own answer. <Link to={`/coach/answers/${encodeURIComponent(first.turn_id)}`} className={answerLink}>See that answer</Link>
      </p>
    </>
  );
}

export function EnglishIsFine() {
  return (
    <p className="rounded-xl border border-brand px-4 py-3 text-ink">
      Your English is not the issue here. Your content holds up and your words come through clearly; what to work on is
      how the answer is put together.
    </p>
  );
}

export function CoachingCards({ coaching }: { coaching: Coaching }) {
  const go = useNavigate();
  const [primary, ...rest] = coaching.items;
  if (!primary) return null;
  return (
    <>
      {coaching.english_is_not_the_issue && <EnglishIsFine />}
      <Card title="Your one focus" eyebrow={CONCEPT_LABEL(primary.concept)}>
        <p className="text-lg text-ink">{primary.observation}</p>
        <p className="mt-1 text-ink-soft">{primary.why_it_matters}</p>
        <p className="mt-1 text-ink">{primary.action}</p>
        <Quote item={primary} />
        <div className="mt-4">
          <Button onClick={() => go(`/coach/drill/${primary.drill_id}`)}>Do the drill · {primary.estimated_minutes} min</Button>
        </div>
      </Card>
      {rest.length > 0 && (
        <Card title="Also worth a look">
          <ul className="divide-y divide-line">
            {rest.map((i) => (
              <li key={i.signal} className="py-3">
                <p className="text-ink">{i.observation} <span className="text-ink-soft">{i.why_it_matters}</span></p>
                <Quote item={i} />
                <Link to={`/coach/drill/${i.drill_id}`} className={`mt-1 inline-block text-sm ${answerLink}`}>{i.action} →</Link>
              </li>
            ))}
          </ul>
        </Card>
      )}
    </>
  );
}
