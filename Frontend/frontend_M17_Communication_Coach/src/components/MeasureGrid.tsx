import { LABEL, SHOWN, showMeasure } from "../labels";
import type { Measure } from "../types";

/** One tile per measure. A measure that was not measured says so and why; it is never drawn as zero. */
export function MeasureGrid({ measures }: { measures: Record<string, Measure> }) {
  return (
    <dl className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
      {SHOWN.filter((k) => k in measures).map((k) => {
        const m = measures[k]!;
        return (
          <div key={k} className="rounded-2xl border border-line bg-surface-raised p-3">
            <dt className="text-xs text-ink-soft">{LABEL[k]}</dt>
            <dd className={m.value === null ? "mt-1 text-sm italic text-ink-soft" : "mt-1 text-xl font-semibold text-ink"}>
              {showMeasure(m)}
            </dd>
            {m.note && <p className="mt-1 text-xs text-ink-soft">{m.note}</p>}
          </div>
        );
      })}
    </dl>
  );
}
