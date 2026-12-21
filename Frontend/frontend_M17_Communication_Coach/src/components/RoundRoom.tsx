/**
 * /coach/round/:roundId — a communication round: speaking, listening, reading, grammar and a conversation, in one
 * sitting. Each part is checked in code and reports its own counts; nothing is added up, and nothing about accent is
 * judged. The partner (a person from the interview cast) reads the listening passage and holds the conversation, with
 * a face and voice from @ai/core; there is no audio code here.
 */

import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import {
  ApiError,
  Button,
  Card,
  ErrorNote,
  InterviewerPhoto,
  PageHeader,
  Spinner,
  TalkingHead,
  candidateIdOf,
  useInterviewerVoice,
  useSession,
} from "@ai/core";

import { useAnswerPart, useEndTalk, useFinishRound, useRound, useSkipPart, useTalk } from "../api";
import { show } from "../labels";
import { GRAMMAR_ASK, LETTERS, PART_NAME, PART_ORDER, marked, partWhat, percent, repeatNote, rightOf } from "../round";
import type {
  AttemptBody,
  ChoiceResult,
  ConversationLine,
  ConversationPart,
  ConversationResult,
  GrammarPart,
  PassagePart,
  Round,
  RoundPart,
  RoundPartName,
  SpeakingPart,
  SpeakingResult,
} from "../types";
import { MeasureGrid } from "./MeasureGrid";
import { clockMs, useSpokenAnswer } from "./useSpokenAnswer";

const said = (e: unknown): string => (e instanceof ApiError ? e.detail : "Something went wrong. Please try again.");
const link = "font-medium text-brand underline-offset-4 hover:underline";

type Voice = ReturnType<typeof useInterviewerVoice>;

/**
 * Say a line and hear when it has finished. With no voice (none in this browser, or switched off) the line "ends" at
 * once and the page shows it as text; a line that never starts is given up on after a while, so nobody is stuck.
 */
function useSay(voice: Voice) {
  const playing = useRef<{ key: string; seen: boolean; onEnd: () => void } | null>(null);
  const timer = useRef<number | null>(null);
  const finish = () => {
    const p = playing.current;
    playing.current = null;
    if (timer.current !== null) window.clearTimeout(timer.current);
    timer.current = null;
    p?.onEnd();
  };
  useEffect(() => {
    const p = playing.current;
    if (!p) return;
    if (voice.speakingKey === p.key) p.seen = true;
    else if (p.seen && voice.speakingKey === null) finish();
  }, [voice.speakingKey]);
  useEffect(() => () => { if (timer.current !== null) window.clearTimeout(timer.current); }, []);
  const audible = voice.supported && voice.enabled;
  const say = (text: string, key: string, onEnd: () => void) => {
    if (timer.current !== null) window.clearTimeout(timer.current);
    if (!audible) {
      playing.current = null;
      onEnd();
      return;
    }
    playing.current = { key, seen: false, onEnd };
    voice.speak(text, key);
    // A line that has not begun in 20 s is not coming (M11 down and no browser voice): carry on in text.
    timer.current = window.setTimeout(() => { if (playing.current && !playing.current.seen) finish(); }, 20_000);
  };
  return { say, audible, speaking: voice.speakingKey !== null };
}

export function PartnerFace({ round, voice, listening = false, thinking = false, caption }: {
  round: Round; voice: Voice; listening?: boolean; thinking?: boolean; caption?: string | null;
}) {
  const p = round.partner;
  const photo = <InterviewerPhoto persona={p.persona} name={p.name} fill backdrop />;
  return (
    <div className="relative aspect-video w-full overflow-hidden rounded-2xl bg-neutral-950 ring-1 ring-black/20">
      <TalkingHead
        persona={p.persona}
        name={p.name}
        speaking={voice.speakingKey !== null}
        expression={voice.expression}
        listening={listening}
        thinking={thinking}
        fallback={photo}
        className="absolute inset-0 h-full w-full"
      />
      {caption && (
        <div className="pointer-events-none absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/85 via-black/50 to-transparent px-8 pb-5 pt-14">
          <p className="mx-auto max-w-3xl text-center text-lg leading-snug text-white [text-wrap:balance]" aria-live="polite">{caption}</p>
        </div>
      )}
    </div>
  );
}

function Stepper({ round, at, onPick }: { round: Round; at: RoundPartName | null; onPick: (p: RoundPartName) => void }) {
  return (
    <ol className="grid grid-cols-5 border-y border-line text-sm" aria-label="The five parts">
      {round.parts.map((p, i) => {
        const here = p.part === at;
        const state = p.status === "done" ? "done" : p.status === "skipped" ? "skipped" : here ? "now" : "";
        return (
          <li key={p.part}>
            <button
              type="button"
              disabled={round.status === "finished"}
              onClick={() => onPick(p.part)}
              aria-current={here ? "step" : undefined}
              className={`flex w-full flex-col items-start gap-0.5 px-3 py-2.5 text-left ${here ? "bg-surface-sunken" : ""}`}
            >
              <span className={here ? "font-semibold text-ink" : "text-ink"}>{i + 1}. {PART_NAME[p.part]}</span>
              <span className="text-xs text-ink-soft">{state || " "}</span>
            </button>
          </li>
        );
      })}
    </ol>
  );
}

function Options({ name, options, value, onChange }: {
  name: string; options: string[]; value: number | null; onChange: (i: number) => void;
}) {
  return (
    <div className="mt-2 space-y-1.5">
      {options.map((o, i) => (
        <label key={o} className="flex cursor-pointer items-start gap-2 text-ink">
          <input type="radio" className="mt-1" name={name} checked={value === i} onChange={() => onChange(i)} />
          <span>{o}</span>
        </label>
      ))}
    </div>
  );
}

function Questions({ id, questions, answers, setAnswers }: {
  id: string; questions: { ask: string; options: string[] }[]; answers: (number | null)[];
  setAnswers: (a: (number | null)[]) => void;
}) {
  return (
    <ol className="divide-y divide-line">
      {questions.map((q, i) => (
        <li key={q.ask} className="py-3">
          <p className="font-medium text-ink">{i + 1}. {q.ask}</p>
          <Options name={`${id}-${i}`} options={q.options} value={answers[i] ?? null}
            onChange={(v) => setAnswers(answers.map((a, j) => (j === i ? v : a)))} />
        </li>
      ))}
    </ol>
  );
}

// ---------------------------------------------------------------- the parts
function SpeakingStep({ round, part, voice }: { round: Round; part: SpeakingPart; voice: Voice }) {
  const answer = useAnswerPart(round.id);
  const [typed, setTyped] = useState("");
  const send = (body: AttemptBody | { text: string; modality: "typed" }) => answer.mutate({ part: "speaking", body });
  const spoken = useSpokenAnswer(send, { prompt: part.prompt });
  return (
    <Card title="Your question">
      <p className="text-lg text-ink">{part.prompt}</p>
      <div className="mt-4 flex flex-wrap items-center gap-3">
        <Button variant="secondary" size="sm" onClick={() => voice.speak(part.prompt, `round-${round.id}-prompt`)}>Hear it</Button>
        <Button disabled={spoken.writing || answer.isPending} onClick={spoken.listening ? spoken.done : () => spoken.begin()}>
          {spoken.listening ? "I'm done" : "Answer out loud"}
        </Button>
        {spoken.listening && (
          <span role="status" className="text-sm text-ink-soft">{spoken.mic.speaking ? "Hearing you…" : "Listening. Pause as long as you like."}</span>
        )}
      </div>
      {spoken.mic.error && <p className="mt-2 text-sm text-ink-soft">{spoken.mic.error} You can type your answer instead.</p>}
      {spoken.heardNothing && <p className="mt-2 text-sm text-ink-soft">I could not hear that. Try again, or type it below.</p>}
      <label className="mt-4 block text-sm text-ink-soft">
        Or type it (pace, pauses and fillers are then not measured)
        <textarea className="mt-1 w-full rounded-xl border border-line bg-surface p-2 text-ink" rows={4} value={typed} onChange={(e) => setTyped(e.target.value)} />
      </label>
      <Button className="mt-2" variant="secondary" disabled={typed.trim().length < 3 || answer.isPending}
        onClick={() => { spoken.cancel(); send({ text: typed.trim(), modality: "typed" }); }}>
        Send typed answer
      </Button>
      {spoken.writing && <Spinner label="Writing down your answer" />}
      {answer.isPending && <Spinner label="Counting your answer" />}
      {answer.isError && <ErrorNote message={said(answer.error)} />}
    </Card>
  );
}

const MAX_REPLAYS = 2;

function ListeningStep({ round, part, voice }: { round: Round; part: PassagePart<"listening">; voice: Voice }) {
  const answer = useAnswerPart(round.id);
  const { say, audible } = useSay(voice);
  const [plays, setPlays] = useState(0);
  const [heardOnce, setHeardOnce] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [answers, setAnswers] = useState<(number | null)[]>(part.questions.map(() => null));
  const text = part.say ?? "";
  const play = () => {
    setPlaying(true);
    setPlays((n) => n + 1);
    say(text, `round-${round.id}-listen-${plays}`, () => { setPlaying(false); setHeardOnce(true); });
  };
  return (
    <div className="space-y-4">
      <PartnerFace round={round} voice={voice} />
      <Card title={part.title}>
        {!audible && (
          <>
            <p className="text-sm text-ink-soft">No voice is available in this browser, so read it instead. The round notes that it was read, not heard.</p>
            <p className="mt-3 whitespace-pre-wrap text-ink">{text}</p>
          </>
        )}
        {audible && (
          <div className="flex flex-wrap items-center gap-3">
            <Button disabled={playing || plays > MAX_REPLAYS} onClick={play}>
              {plays === 0 ? `Listen to ${round.partner.name}` : "Hear it again"}
            </Button>
            <span className="text-sm text-ink-soft">
              {playing ? "Listening…" : plays === 0 ? "Listen closely: the passage is not shown until you answer." : `Played ${plays} ${plays === 1 ? "time" : "times"}.`}
            </span>
          </div>
        )}
      </Card>
      {(heardOnce || !audible) && (
        <Card title="What you heard">
          <Questions id={`${round.id}-listen`} questions={part.questions} answers={answers} setAnswers={setAnswers} />
          <Button className="mt-3" disabled={answer.isPending || playing}
            onClick={() => answer.mutate({ part: "listening", body: { answers, replays: Math.max(0, plays - 1), heard: audible } })}>
            Check my answers
          </Button>
          {answer.isError && <ErrorNote message={said(answer.error)} />}
        </Card>
      )}
    </div>
  );
}

function ReadingStep({ round, part }: { round: Round; part: PassagePart<"reading"> }) {
  const answer = useAnswerPart(round.id);
  const opened = useRef(clockMs());
  const [answers, setAnswers] = useState<(number | null)[]>(part.questions.map(() => null));
  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Card title={part.title}>
        <p className="whitespace-pre-wrap leading-relaxed text-ink">{part.text}</p>
      </Card>
      <Card title="Questions">
        <Questions id={`${round.id}-read`} questions={part.questions} answers={answers} setAnswers={setAnswers} />
        <Button className="mt-3" disabled={answer.isPending}
          onClick={() => answer.mutate({ part: "reading", body: { answers, reading_ms: clockMs() - opened.current } })}>
          Check my answers
        </Button>
        {answer.isError && <ErrorNote message={said(answer.error)} />}
      </Card>
    </div>
  );
}

/** A sentence with its [bracketed] part underlined. */
export function Marked({ text }: { text: string }) {
  return (
    <>
      {marked(text).map((p, i) => (p.mark ? <u key={i} className="decoration-2 underline-offset-4">{p.text}</u> : <span key={i}>{p.text}</span>))}
    </>
  );
}

function GrammarStep({ round, part }: { round: Round; part: GrammarPart }) {
  const answer = useAnswerPart(round.id);
  const [answers, setAnswers] = useState<(number | null)[]>(part.items.map(() => null));
  return (
    <Card title="Grammar">
      <ol className="divide-y divide-line">
        {part.items.map((g, i) => (
          <li key={g.id} className="py-4">
            <p className="text-sm text-ink-soft">{i + 1}. {GRAMMAR_ASK[g.kind]}</p>
            {g.kind !== "which" && <p className="mt-1 text-ink"><Marked text={g.text} /></p>}
            <Options
              name={`${round.id}-${g.id}`}
              options={g.kind === "error" ? g.options.map((o, k) => (k < g.options.length - 1 ? `(${LETTERS[k]}) ${o}` : o)) : g.options}
              value={answers[i] ?? null}
              onChange={(v) => setAnswers(answers.map((a, j) => (j === i ? v : a)))}
            />
          </li>
        ))}
      </ol>
      <Button className="mt-3" disabled={answer.isPending} onClick={() => answer.mutate({ part: "grammar", body: { answers } })}>
        Check my answers
      </Button>
      {answer.isError && <ErrorNote message={said(answer.error)} />}
    </Card>
  );
}

/** A pause this long ends a reply, as it would with a person. The "I'm done" button ends it sooner. */
const TURN_PAUSE_MS = 2_000;

function ConversationStep({ round, part, voice, onDone }: {
  round: Round; part: ConversationPart; voice: Voice; onDone: () => void;
}) {
  const talk = useTalk(round.id);
  const end = useEndTalk(round.id);
  const { say, audible } = useSay(voice);
  const [lines, setLines] = useState<ConversationLine[]>(part.lines);
  const [started, setStarted] = useState(false);
  const [phase, setPhase] = useState<"partner" | "student" | "thinking">("partner");
  const [typed, setTyped] = useState("");
  const askedAt = useRef(clockMs());
  const again = useRef(0);
  const partnerLast = [...lines].reverse().find((l) => l.speaker === "partner")?.text ?? "";
  const replies = lines.filter((l) => l.speaker === "student").length;

  const yourTurn = () => {
    askedAt.current = clockMs();
    setPhase("student");
    if (audible) spoken.begin(askedAt.current);
  };
  const speakLine = (text: string, key: string) => {
    spoken.cancel();
    setPhase("partner");
    say(text, key, yourTurn);
  };
  const reply = (body: { text: string; modality: "spoken" | "typed"; duration_ms?: number; silence_ms?: number; recogniser?: string }) => {
    spoken.cancel();
    setPhase("thinking");
    setLines((ls) => [...ls, { speaker: "student", text: body.text, by: null }]);
    talk.mutate(
      { text: body.text, modality: body.modality, duration_ms: body.duration_ms, wait_ms: body.silence_ms,
        recogniser: body.recogniser, asked_again: again.current },
      {
        onSuccess: (r) => {
          again.current = 0;
          if (r.line) setLines((ls) => [...ls, { speaker: "partner", text: r.line ?? "", by: r.by }]);
          if (r.done) {
            if (r.line) say(r.line, `round-${round.id}-close`, onDone);
            else onDone();
          } else if (r.line) speakLine(r.line, `round-${round.id}-line-${lines.length + 2}`);
        },
        onError: () => setPhase("student"),
      },
    );
  };
  const spoken = useSpokenAnswer(
    (b) => reply({ text: b.text, modality: "spoken", duration_ms: b.duration_ms, silence_ms: b.silence_ms, recogniser: b.recogniser }),
    { endOnPauseMs: TURN_PAUSE_MS },
  );

  const begin = () => {
    setStarted(true);
    speakLine(partnerLast, `round-${round.id}-line-${lines.length}`);
  };
  const sayAgain = () => {
    again.current += 1;
    speakLine(partnerLast, `round-${round.id}-again-${lines.length}-${again.current}`);
  };
  const caption = phase === "partner" || !audible ? partnerLast : null;

  return (
    <div className="space-y-4">
      <PartnerFace round={round} voice={voice} listening={phase === "student"} thinking={phase === "thinking"}
        caption={started ? caption : null} />
      {!started ? (
        <Card title={`A chat about ${part.topic}`}>
          <p className="text-ink">
            {round.partner.name} will start. Answer the way you would talk to anyone: there is no right answer, and you can ask
            things back. After about {part.replies} replies {round.partner.name} wraps up.
          </p>
          {round.partner_note && <p className="mt-2 text-sm text-ink-soft">{round.partner_note}</p>}
          <Button className="mt-4" onClick={begin}>Start the conversation</Button>
        </Card>
      ) : (
        <Card title={`Talking with ${round.partner.name}`} action={<span className="text-sm text-ink-soft">{replies} of about {part.replies} replies</span>}>
          <div className="flex flex-wrap items-center gap-3">
            {phase === "student" && audible && (
              <Button disabled={spoken.writing} onClick={spoken.done}>{spoken.listening ? "I'm done" : "Send"}</Button>
            )}
            {phase === "student" && audible && !spoken.listening && !spoken.writing && (
              <Button variant="secondary" onClick={() => spoken.begin(askedAt.current)}>Answer out loud</Button>
            )}
            <Button variant="secondary" size="sm" disabled={phase !== "student"} onClick={sayAgain}>Say that again</Button>
            <span role="status" className="text-sm text-ink-soft">
              {phase === "partner" ? `${round.partner.name} is talking…`
                : phase === "thinking" ? `${round.partner.name} is thinking…`
                : spoken.writing ? "Writing down what you said…"
                : spoken.listening ? (spoken.mic.speaking ? "Hearing you…" : "Your turn. It sends when you pause.")
                : "Your turn."}
            </span>
          </div>
          {spoken.heardNothing && <p className="mt-2 text-sm text-ink-soft">I could not hear that. Say it again, or type it.</p>}
          {spoken.mic.error && <p className="mt-2 text-sm text-ink-soft">{spoken.mic.error} You can type instead.</p>}
          <form className="mt-4 flex gap-2" onSubmit={(e) => { e.preventDefault(); if (typed.trim()) { reply({ text: typed.trim(), modality: "typed" }); setTyped(""); } }}>
            <input className="h-10 min-w-0 flex-1 rounded-lg border border-line bg-surface px-3 text-ink" placeholder="Or type your reply"
              value={typed} onChange={(e) => setTyped(e.target.value)} disabled={phase === "thinking"} aria-label="Type your reply" />
            <Button variant="secondary" disabled={!typed.trim() || phase === "thinking"}>Send</Button>
          </form>
          <ul className="mt-5 divide-y divide-line text-sm">
            {lines.map((l, i) => (
              <li key={`${i}-${l.speaker}`} className="flex gap-3 py-2">
                <span className="w-16 shrink-0 text-ink-soft">{l.speaker === "partner" ? round.partner.name : "You"}</span>
                <span className="text-ink">{l.text}</span>
              </li>
            ))}
          </ul>
          <div className="mt-4 flex flex-wrap gap-3">
            <Button variant="ghost" size="sm" disabled={end.isPending || talk.isPending}
              onClick={() => { spoken.cancel(); voice.stop("pause"); end.mutate(undefined, { onSuccess: onDone }); }}>
              End the conversation
            </Button>
          </div>
          {(talk.isError || end.isError) && <ErrorNote message={said(talk.error ?? end.error)} />}
        </Card>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- what each part found
function ChoiceResultView({ r, passage }: { r: ChoiceResult; passage?: string }) {
  return (
    <>
      <p className="text-2xl font-semibold text-ink">{rightOf(r)}</p>
      {r.note && <p className="mt-1 text-sm text-ink-soft">{r.note}</p>}
      {r.reading_wpm != null && <p className="mt-1 text-sm text-ink-soft">Read at about {r.reading_wpm} words a minute ({r.words} words).</p>}
      {r.replays !== undefined && r.heard !== false && (
        <p className="mt-1 text-sm text-ink-soft">Heard {r.replays + 1} {r.replays === 0 ? "time" : "times"}.</p>
      )}
      <ol className="mt-3 divide-y divide-line">
        {r.items.map((it, i) => (
          <li key={`${i}-${it.ask}`} className="py-2.5 text-sm">
            <p className="font-medium text-ink">{i + 1}. <Marked text={it.ask} /></p>
            <p className="mt-0.5 text-ink">
              {it.chosen === null ? "Not answered." : it.right ? `Right: ${it.options[it.answer]}.` : `You chose “${it.options[it.chosen]}”. It was “${it.options[it.answer]}”.`}
            </p>
            {it.evidence && <p className="mt-0.5 text-ink-soft">The passage: “{it.evidence}”</p>}
            {it.rule && <p className="mt-0.5 text-ink-soft">{it.rule}</p>}
          </li>
        ))}
      </ol>
      {passage && (
        <details className="mt-3 text-sm">
          <summary className="cursor-pointer text-ink-soft">The passage</summary>
          <p className="mt-2 whitespace-pre-wrap text-ink">{passage}</p>
        </details>
      )}
    </>
  );
}

function SpeakingResultView({ r }: { r: SpeakingResult }) {
  return (
    <>
      <p className="text-sm text-ink-soft">{r.modality === "typed" ? "Typed: pace, pauses and fillers are not measured." : "Counted from your words and timing."}</p>
      <MeasureGrid measures={r.measures} />
      {r.measures.parts_missed?.note && <p className="mt-2 text-sm text-ink-soft">{r.measures.parts_missed.note}</p>}
      <Link to={`/coach/answers/${encodeURIComponent(r.turn_id)}`} className={`mt-3 inline-block text-sm ${link}`}>Open this answer</Link>
    </>
  );
}

function ConversationResultView({ r }: { r: ConversationResult }) {
  const rows: [string, string, string | undefined][] = [
    ["Replies", String(r.replies), undefined],
    ["Your share of the talking", percent(r.talk_share), undefined],
    ["Words in a reply, on average", r.mean_reply_words === null ? "not measured" : String(r.mean_reply_words), undefined],
    ["Longest reply", r.longest_reply_words === null ? "not measured" : `${r.longest_reply_words} words`, undefined],
    ["Replies under five words", String(r.short_replies), undefined],
    ["Questions you asked back", String(r.questions_back), undefined],
    ["Times you asked to hear something again", String(r.asked_again), undefined],
  ];
  if ("mean_wait_ms" in r) rows.push(["Wait before you started a reply", show(r.mean_wait_ms ?? null, "ms"), r.notes.mean_wait_ms]);
  if ("fillers_per_100w" in r) rows.push(["Fillers per 100 words", show(r.fillers_per_100w ?? null), r.notes.fillers_per_100w]);
  return (
    <>
      <dl className="grid sm:grid-cols-2 sm:gap-x-10">
        {rows.map(([k, v, note]) => (
          <div key={k} className="flex items-baseline justify-between gap-3 border-b border-line py-2 text-sm">
            <dt className="text-ink">{k}{note && <span className="block text-xs text-ink-soft">{note}</span>}</dt>
            <dd className="shrink-0 font-medium text-ink">{v}</dd>
          </div>
        ))}
      </dl>
      <p className="mt-2 text-xs text-ink-soft">
        {r.partner_by.includes("model") ? `${r.partner} was a model that only talks: nothing it said was used to count anything.` : `${r.partner} asked set questions this time.`}
      </p>
    </>
  );
}

export function PartResult({ part }: { part: RoundPart }) {
  if (part.status === "skipped") return <p className="text-sm text-ink-soft">Skipped. A skipped part is just not done; it counts against nothing.</p>;
  if (!part.result) return null;
  switch (part.part) {
    case "speaking":
      return <SpeakingResultView r={part.result} />;
    case "conversation":
      return <ConversationResultView r={part.result} />;
    case "listening":
      return <ChoiceResultView r={part.result} passage={part.result.passage} />;
    default:
      return <ChoiceResultView r={part.result} />;
  }
}

// ---------------------------------------------------------------- the page
export function RoundRoom() {
  const { roundId = "" } = useParams();
  const cid = candidateIdOf(useSession());
  const q = useRound(roundId);
  const skip = useSkipPart(roundId);
  const finish = useFinishRound(roundId);
  const go = useNavigate();
  const round = q.data;
  const voice = useInterviewerVoice(null, { personaId: round?.partner.persona ?? null });
  // The part on screen stays put when it is answered, so its result shows; "Next" moves on.
  const [picked, setPicked] = useState<RoundPartName | null>(null);
  useEffect(() => {
    if (round && picked === null && round.next !== null) setPicked(round.next);
  }, [round, picked]);
  const at: RoundPartName | null = picked ?? round?.next ?? null;
  const part = useMemo(() => round?.parts.find((p) => p.part === at) ?? null, [round, at]);
  const allDone = !!round && round.parts.every((p) => p.status !== "todo");

  useEffect(() => () => voice.stop("pause"), []); // eslint-disable-line react-hooks/exhaustive-deps -- leaving the page stops the voice

  if (q.isLoading) return <div className="p-8"><Spinner label="Loading your round" /></div>;
  if (q.isError || !round) {
    return (
      <div className="mx-auto max-w-3xl p-8">
        <ErrorNote message="That round is not here, or it is not yours." />
        <Link to="/coach/rounds" className={`mt-4 inline-block ${link}`}>Your rounds</Link>
      </div>
    );
  }
  const mine = cid === round.candidate_id;
  const finished = round.status === "finished";
  const nextTodo = PART_ORDER.find((p) => round.parts.find((x) => x.part === p)?.status === "todo" && p !== at) ?? null;

  return (
    <div className="mx-auto w-full max-w-5xl px-6 py-6">
      <PageHeader
        eyebrow="Communication round"
        title={`Round ${round.number}${finished ? ": what each part found" : ""}`}
        subtitle={`Speaking, listening, reading, grammar and a conversation with ${round.partner.name}. ${round.note}`}
        actions={<Link to="/coach/rounds" className={`text-sm ${link}`}>All your rounds</Link>}
      />
      <div className="mt-6 space-y-6">
        {!finished && <Stepper round={round} at={at} onPick={(p) => { voice.stop("pause"); setPicked(p); }} />}
        {finished && (
          <Link to={`/coach/round/${round.id}/walkthrough`} className="inline-flex h-10 items-center rounded-full bg-brand px-5 text-sm font-semibold text-on-brand hover:bg-brand-hover">
            Walk through this round
          </Link>
        )}

        {finished || !mine ? (
          round.parts.map((p) => (
            <Card key={p.part} title={PART_NAME[p.part]}>
              {p.status === "todo" ? <p className="text-sm text-ink-soft">Not done in this round.</p> : <PartResult part={p} />}
            </Card>
          ))
        ) : part && part.status === "todo" ? (
          <>
            <p className="text-ink-soft">{partWhat(part.part, round.partner.name)}</p>
            {repeatNote(part) && <p className="rounded-xl border border-line px-4 py-3 text-sm text-ink">{repeatNote(part)}</p>}
            {part.part === "speaking" && <SpeakingStep key={round.id} round={round} part={part} voice={voice} />}
            {part.part === "listening" && <ListeningStep key={round.id} round={round} part={part} voice={voice} />}
            {part.part === "reading" && <ReadingStep key={round.id} round={round} part={part} />}
            {part.part === "grammar" && <GrammarStep key={round.id} round={round} part={part} />}
            {part.part === "conversation" && (
              <ConversationStep key={round.id} round={round} part={part} voice={voice} onDone={() => { q.refetch(); }} />
            )}
            <button type="button" className="text-sm text-ink-soft underline-offset-4 hover:underline" disabled={skip.isPending}
              onClick={() => { voice.stop("pause"); skip.mutate(part.part, { onSuccess: () => setPicked(null) }); }}>
              Skip this part
            </button>
          </>
        ) : part ? (
          <Card title={`${PART_NAME[part.part]}: what it found`}>
            <PartResult part={part} />
          </Card>
        ) : null}

        {!finished && mine && (
          <div className="flex flex-wrap items-center gap-4 border-t border-line pt-4">
            {part && part.status !== "todo" && nextTodo && (
              <Button onClick={() => setPicked(nextTodo)}>Next: {PART_NAME[nextTodo]}</Button>
            )}
            <Button variant={allDone ? "primary" : "ghost"} disabled={finish.isPending} onClick={() => { voice.stop("pause"); finish.mutate(undefined, { onSuccess: () => go(`/coach/round/${roundId}/walkthrough`) }); }}>
              {allDone ? "Finish the round" : "Finish the round now"}
            </Button>
            {!allDone && <span className="text-sm text-ink-soft">Parts not done stay not done; they count against nothing.</span>}
            {finish.isError && <ErrorNote message={said(finish.error)} />}
          </div>
        )}
        {finished && (
          <div className="flex flex-wrap gap-4">
            <Link to={`/coach/round/${round.id}/walkthrough`} className={link}>Walk through this round</Link>
            <Link to="/coach/rounds" className={link}>All your rounds</Link>
            <Link to="/coach" className={link}>Back to your coach</Link>
          </div>
        )}
      </div>
    </div>
  );
}
