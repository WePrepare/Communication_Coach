/**
 * /coach/drill/:drillId — a spoken exercise: the prompt (said aloud if you like), a timer, the microphone (or typing),
 * and on finish your attempt's timeline beside your baseline with one sentence on what changed.
 * Voice and transcription are @ai/core's (M11); there is no audio code here.
 */

import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";

import { Button, Card, ErrorNote, PageHeader, Spinner, ApiError, candidateIdOf, transcribeOnServer, useInterviewerVoice, useListening, useSession } from "@ai/core";

import { useDrills, usePhrases, useStartSession, useSubmitAttempt } from "../api";
import { show } from "../labels";
import { MAX_RECORDING_MS, attemptBody, cut, heard, quiet, start as startRecording, type Recording } from "../recording";
import type { AttemptResult, Session } from "../types";
import { MeasureGrid } from "./MeasureGrid";
import { Transcript } from "./Transcript";

/** @ai/core's clock, which its microphone times are on. */
const clockMs = (): number => Math.round(performance.timeOrigin + performance.now());

/** The server's own sentence for a refusal (e.g. "Do an interview first…"), or a plain fallback. */
const said = (e: unknown): string => (e instanceof ApiError ? e.detail : "Something went wrong. Please try again.");

const VERDICT: Record<string, string> = {
  better: "better", worse: "worse", same: "the same", not_compared: "not compared", longer_answer: "not comparable: longer answer", "n/a": "—",
};

function Timer({ limit, running }: { limit: number; running: boolean }) {
  const [left, setLeft] = useState(limit);
  useEffect(() => setLeft(limit), [limit]);
  useEffect(() => {
    if (!running) return;
    const id = window.setInterval(() => setLeft((s) => s - 1), 1000);
    return () => window.clearInterval(id);
  }, [running]);
  return (
    <p className="font-mono text-2xl text-ink" aria-live="off">
      {left >= 0 ? `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}` : "time"}
      {left < 0 && <span className="ml-2 text-sm font-sans text-ink-soft">Finish your thought; no rush.</span>}
    </p>
  );
}

export function DrillRoom() {
  const { drillId = "" } = useParams();
  const [params] = useSearchParams();
  const cid = candidateIdOf(useSession());
  const start = useStartSession(cid);
  // The drill's own name and instruction before it starts, so the page isn't just "Practise" (2026-12-10).
  const drill = useDrills(cid).data?.find((d) => d.id === drillId);
  const phrases = usePhrases(drillId === "buy_thinking_time");
  // A quiet marker, in drills only and off unless asked for (never in an interview: this is not an interview room).
  const [nudge, setNudge] = useState(false);
  const [long, setLong] = useState(false);
  const submit = useSubmitAttempt(cid);
  const voice = useInterviewerVoice(null);
  const [sit, setSit] = useState<Session | null>(null);
  const [result, setResult] = useState<AttemptResult | null>(null);
  const [typed, setTyped] = useState("");
  const [listening, setListening] = useState(false);
  const [writing, setWriting] = useState(false);
  const [heardNothing, setHeardNothing] = useState(false);
  const recording = useRef<Recording>(startRecording(0));
  const sitRef = useRef<Session | null>(null);
  sitRef.current = sit;

  const send = useCallback(
    (body: Parameters<typeof submit.mutate>[0]["body"]) => {
      const s = sitRef.current;
      if (!s) return;
      submit.mutate({ sessionId: s.id, body }, { onSuccess: setResult });
    },
    [submit],
  );

  // A silence never ends a drill answer: the student does, with the button.
  const mic = useListening({
    enabled: listening,
    keepAudio: true,
    config: { releaseMs: 300 },
    onSpeechStart: (at) => { recording.current = heard(recording.current, at); },
    onSpeechEnd: (at) => { recording.current = quiet(recording.current, at); },
  });

  const answerAloud = () => {
    voice.stop();                                                    // the prompt read aloud is not part of the answer
    recording.current = startRecording(clockMs());
    setHeardNothing(false);
    setListening(true);
  };

  const done = () => {
    const r = recording.current;
    const span = cut(r, clockMs());
    const audio = span && mic.audioBetween(span.from, span.to);   // cut BEFORE the microphone is released
    setListening(false);
    if (!audio) { setHeardNothing(true); return; }
    setWriting(true);
    transcribeOnServer(audio, sitRef.current?.prompt)
      .then((asr) => {
        const body = attemptBody(r, asr);
        if (body) send(body);
        else setHeardNothing(true);
      })
      .catch(() => setHeardNothing(true))                          // the recogniser could not: type it instead
      .finally(() => setWriting(false));
  };
  const doneRef = useRef(done);
  doneRef.current = done;
  useEffect(() => {
    if (!listening) return;
    const id = window.setTimeout(() => doneRef.current(), MAX_RECORDING_MS);
    return () => window.clearTimeout(id);
  }, [listening]);

  useEffect(() => {
    setLong(false);
    if (!listening || !nudge) return;
    const id = window.setTimeout(() => setLong(true), 90_000);
    return () => window.clearTimeout(id);
  }, [listening, nudge]);

  const begin = () => {
    setResult(null);
    setHeardNothing(false);
    setListening(false);
    start.mutate(
      { drill_id: drillId, source_turn_id: params.get("turn") ?? undefined },
      { onSuccess: (s) => { setSit(s); voice.speak(s.prompt.split("\n")[0] ?? s.prompt, `drill-${s.id}`); } },
    );
  };

  if (!cid) return <p className="p-8 text-ink-soft">Drills are for students. Sign in as a student.</p>;

  return (
    <div className="mx-auto w-full max-w-4xl px-6 py-6">
      <PageHeader eyebrow="Drill" title={sit?.drill.name ?? drill?.name ?? "Practise"} subtitle={sit?.drill.instruction ?? drill?.instruction ?? "A short spoken exercise. Nothing here is scored."} />
      <div className="mt-6 space-y-6">
        {start.isError && <ErrorNote message={said(start.error)} onRetry={begin} />}
        {!sit && !start.isPending && <Button onClick={begin}>Start</Button>}
        {start.isPending && <Spinner label="Getting your question" />}

        {sit && !result && (
          <Card title={sit.prompt_source === "own_turn" ? "From your own interview" : "Your prompt"}>
            <p className="whitespace-pre-wrap text-lg text-ink">{sit.prompt}</p>
            {sit.drill.steps.length > 0 && (
              <ol className="mt-3 list-decimal space-y-1 pl-5 text-sm text-ink-soft">{sit.drill.steps.map((s) => <li key={s}>{s}</li>)}</ol>
            )}
            {phrases.data && (
              <ul className="mt-3 space-y-1 text-sm text-ink">
                {phrases.data.map((p) => <li key={p.move}><span className="text-ink-soft">{p.move}:</span> “{p.say}”</li>)}
              </ul>
            )}
            <div className="mt-4 flex flex-wrap items-center gap-4">
              <Timer limit={sit.time_limit_s} running={listening || typed.length > 0} />
              <Button variant="secondary" size="sm" disabled={listening} onClick={() => voice.speak(sit.prompt, `drill-${sit.id}-again`)}>Hear it again</Button>
              <Button disabled={writing || submit.isPending} onClick={listening ? done : answerAloud}>
                {listening ? "I'm done" : "Answer out loud"}
              </Button>
              {listening && <span role="status" className="text-sm text-ink-soft">{mic.speaking ? "Hearing you…" : "Listening. Pause as long as you like."}</span>}
            </div>
            <label className="mt-2 flex items-center gap-2 text-sm text-ink-soft">
              <input type="checkbox" checked={nudge} onChange={(e) => setNudge(e.target.checked)} />
              Tell me quietly when I pass 90 seconds
            </label>
            {long && <p role="status" className="text-sm text-ink-soft">You've been going 90 seconds.</p>}
            {mic.error && <p className="mt-2 text-sm text-ink-soft">{mic.error} You can type your answer instead.</p>}
            {heardNothing && <p className="mt-2 text-sm text-ink-soft">I could not hear that. Try again, or type it below.</p>}
            <label className="mt-4 block text-sm text-ink-soft">
              Or type it (typed answers get structure feedback only; pace, pauses and fillers are not measured)
              <textarea className="mt-1 w-full rounded-xl border border-line bg-surface p-2 text-ink" rows={4} value={typed} onChange={(e) => setTyped(e.target.value)} />
            </label>
            <Button className="mt-2" variant="secondary" disabled={typed.trim().length < 3 || writing || submit.isPending} onClick={() => { setListening(false); send({ text: typed.trim() }); }}>Send typed answer</Button>
            {writing && <Spinner label="Writing down your answer" />}
            {submit.isPending && <Spinner label="Counting your answer" />}
            {submit.isError && <ErrorNote message={said(submit.error)} />}
          </Card>
        )}

        {result && <Result r={result} again={begin} />}
      </div>
    </div>
  );
}

function Result({ r, again }: { r: AttemptResult; again: () => void }) {
  const marks = Object.values(r.timeline.lanes).flat();
  return (
    <>
      <Card title="What changed">
        <p className="text-lg text-ink">{r.what_changed}</p>
        {r.feedback.length > 0 && (
          <ul className="mt-3 list-disc space-y-1 pl-5 text-ink">
            {r.feedback.map((f) => <li key={f}>{f.replace(/\s*\[\d+\]/g, "")}</li>)}
          </ul>
        )}
        <p className="mt-2 text-xs text-ink-soft">{r.words_by === "model" ? "Worded by a model from the counted facts." : "Plain counts: no model was used for the wording."}</p>
      </Card>
      {r.comparison.length > 0 && (
        <Card title={r.baseline === "source_turn" ? "Your answer then and now" : "Your last attempt and this one"}>
          <table className="w-full text-sm">
            <thead className="text-left text-ink-soft"><tr><th className="py-1 font-medium">Measure</th><th className="font-medium">Before</th><th className="font-medium">Now</th><th className="font-medium">So far</th></tr></thead>
            <tbody>
              {r.comparison.map((c) => (
                <tr key={c.measure} className="border-t border-line">
                  <td className="py-1.5 text-ink">{c.label}</td><td>{show(c.before)}</td><td>{show(c.after)}</td><td>{VERDICT[c.verdict]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
      <Card title="This attempt"><Transcript text={r.timeline.text} marks={marks} /></Card>
      <MeasureGrid measures={r.timeline.measures} />
      <div className="flex flex-wrap gap-4">
        <Button onClick={again}>Try again</Button>
        <Link to={`/coach/answers/${encodeURIComponent(r.timeline.turn_id)}`} className="self-center font-medium text-brand underline-offset-4 hover:underline">Open this answer</Link>
        <Link to="/coach" className="self-center font-medium text-brand underline-offset-4 hover:underline">Back to your coach</Link>
      </div>
    </>
  );
}
