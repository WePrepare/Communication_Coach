/**
 * The transcript with its marks. A mark's words come from character offsets into the STORED transcript (platform rule 1),
 * so what is highlighted is exactly what was said. Each kind is named in words (title and legend), never by colour alone.
 */

import type { Mark } from "../types";

const WORDS: Record<string, string> = {
  filler: "filler (um, uh, you know…)",
  hedge: "hedge (I think, maybe…)",
  restart: "restart or repeat",
  repetition: "going over what you already said",
  key_point: "key point you landed",
  pause: "pause over 1.5 s",
};

interface Piece {
  text: string;
  kinds: string[];
  pauseBefore: boolean;
}

export function pieces(text: string, marks: Mark[]): Piece[] {
  const styled = marks.filter((m) => m.kind !== "word" && m.kind !== "pause" && m.kind !== "filler_cluster");
  const pauses = new Set(marks.filter((m) => m.kind === "pause").map((m) => m.start));
  const cuts = new Set<number>([0, text.length]);
  for (const m of styled) {
    cuts.add(m.start);
    cuts.add(m.end);
  }
  for (const p of pauses) cuts.add(p);
  const sorted = [...cuts].filter((c) => c >= 0 && c <= text.length).sort((a, b) => a - b);
  const out: Piece[] = [];
  for (let i = 0; i < sorted.length - 1; i++) {
    const a = sorted[i]!;
    const b = sorted[i + 1]!;
    if (a === b) continue;
    out.push({
      text: text.slice(a, b),
      kinds: [...new Set(styled.filter((m) => m.start <= a && m.end >= b).map((m) => m.kind))],
      pauseBefore: pauses.has(a),
    });
  }
  return out;
}

export function Transcript({ text, marks }: { text: string; marks: Mark[] }) {
  const present = new Set(marks.map((m) => m.kind));
  return (
    <div>
      <p className="whitespace-pre-wrap text-base leading-8 text-ink" data-testid="transcript">
        {pieces(text, marks).map((p, i) => (
          <span key={i}>
            {p.pauseBefore && (
              <span className="mk-pause" title={WORDS.pause}>
                pause
              </span>
            )}
            <span className={p.kinds.map((k) => `mk-${k}`).join(" ")} title={p.kinds.map((k) => WORDS[k]).join("; ") || undefined}>
              {p.text}
            </span>
          </span>
        ))}
      </p>
      <ul className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-ink-soft" aria-label="What the marks mean">
        {(["filler", "hedge", "restart", "repetition", "key_point", "pause"] as const)
          .filter((k) => present.has(k))
          .map((k) => (
            <li key={k} className="flex items-center gap-1.5">
              <span className={k === "pause" ? "mk-pause" : `mk-${k} px-1`}>{k === "pause" ? "pause" : "abc"}</span>
              {WORDS[k]}
            </li>
          ))}
      </ul>
    </div>
  );
}
