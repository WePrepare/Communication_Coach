/**
 * /coach/how-we-measure — what the coach counts, what it does not, how accurate it has been shown to be, and what is
 * kept. Plain words, with the limits stated. Every figure here is one we measured, with the conditions it was measured in.
 */

import { Link } from "react-router-dom";

import { Card, PageHeader } from "@ai/core";

export function HowWeMeasure() {
  return (
    <div className="mx-auto w-full max-w-3xl px-6 py-6">
      <PageHeader
        eyebrow="Communication coach"
        title="How we measure, and what we do not"
        subtitle="So you can judge the numbers on your card for yourself."
      />
      <div className="mt-6 space-y-6">
        <Card title="What we count">
          <ul className="list-disc space-y-1 pl-5 text-ink">
            <li>How long you waited before you started, how fast you spoke, and where you paused for over a second and a half.</li>
            <li>Filler words and hedges per 100 words, restarts, and run-on sentences.</li>
            <li>Whether you opened with the answer, gave reasons, and rambled.</li>
            <li>Whether a story you told says how it turned out, and how often you say "I" against "we".</li>
            <li>Where an answer goes over what you already said. The line for "most panels start to disengage" is general interview guidance, not a measurement of your panel.</li>
            <li>Habits that show up: thinking aloud, naming a trade-off, saying "I don't know, but...", a number in the result, asking a question.</li>
          </ul>
          <p className="mt-3 text-sm text-ink-soft">
            Every number points at the exact words it came from, so you can check it against your own answer.
          </p>
        </Card>

        <Card title="What we do not do">
          <ul className="list-disc space-y-1 pl-5 text-ink">
            <li>We do not score your accent or pronunciation, and we do not grade grammar or vocabulary.</li>
            <li>There is no overall score, level or rank, and no comparison with other students.</li>
            <li>Speaking in Hinglish is never counted as a mistake or a filler.</li>
            <li>A typed answer gets no pace, pause or filler numbers. They are marked "not measured", never zero.</li>
            <li>A longer answer is not a better one. A rate that fell only because you said more is not counted as an improvement.</li>
          </ul>
        </Card>

        <Card title="How accurate it is">
          <p className="text-ink">
            One check is done so far: counting "um" and "uh" against hand-marked recordings. On 200 clips of a single speaker it
            counted 98.5% of the fillers it reported correctly, and found about two in three of the ones that were really there
            (67%). So a filler count is a <strong>minimum</strong>: speech recognition drops some, and your real number may be higher.
          </p>
          <p className="mt-3 text-ink">
            <strong>Not checked yet:</strong> how closely the pace matches a hand count, and whether the counts are equally
            accurate for different accents. Until they are, treat pace and filler numbers as a guide, not a measurement.
          </p>
          <p className="mt-3 text-sm text-ink-soft">
            The coach has also not been tried with a group of real students yet, so we cannot yet say how much it helps.
          </p>
        </Card>

        <Card title="What is kept">
          <p className="text-ink">
            Today no recording of your voice is kept. What is kept is the text of your answer and the timing of each word, so the
            card can show you your own words. Only you and a WePrepare admin can see them.
          </p>
        </Card>

        <p className="text-sm text-ink-soft">
          <Link to="/coach/card" className="font-medium text-brand underline-offset-4 hover:underline">Your card</Link>
          {" · "}
          <Link to="/coach" className="font-medium text-brand underline-offset-4 hover:underline">Back to your coach</Link>
        </p>
      </div>
    </div>
  );
}
