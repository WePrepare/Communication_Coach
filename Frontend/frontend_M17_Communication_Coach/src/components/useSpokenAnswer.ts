/**
 * One spoken answer: listen from a moment on, cut the audio when the student is done, write it down on the server
 * (@ai/core's M11 recogniser), hand back the body M17 measures. The drill room's way, shared by the round.
 *
 * `endOnPauseMs` ends the answer after a pause that long: a conversation takes its turn the way a person does. A
 * drill and the speaking part never set it, because pauses are what they measure.
 */

import { useCallback, useEffect, useRef, useState } from "react";

import { transcribeOnServer, useListening } from "@ai/core";

import { MAX_RECORDING_MS, attemptBody, cut, heard, quiet, start as startRecording, type Recording } from "../recording";
import type { AttemptBody } from "../types";

/** @ai/core's clock, which its microphone times are on. */
export const clockMs = (): number => Math.round(performance.timeOrigin + performance.now());

export function useSpokenAnswer(onAnswer: (body: AttemptBody) => void, opts: { prompt?: string; endOnPauseMs?: number } = {}) {
  const [listening, setListening] = useState(false);
  const [writing, setWriting] = useState(false);
  const [heardNothing, setHeardNothing] = useState(false);
  const recording = useRef<Recording>(startRecording(0));
  const pause = useRef<number | null>(null);
  const answerRef = useRef(onAnswer);
  answerRef.current = onAnswer;
  const optsRef = useRef(opts);
  optsRef.current = opts;
  const doneRef = useRef<() => void>(() => {});

  const clearPause = () => {
    if (pause.current !== null) window.clearTimeout(pause.current);
    pause.current = null;
  };

  const mic = useListening({
    enabled: listening,
    keepAudio: true,
    config: { releaseMs: 300 },
    onSpeechStart: (at) => {
      clearPause();
      recording.current = heard(recording.current, at);
    },
    onSpeechEnd: (at) => {
      recording.current = quiet(recording.current, at);
      const wait = optsRef.current.endOnPauseMs;
      if (wait) {
        clearPause();
        pause.current = window.setTimeout(() => doneRef.current(), wait);
      }
    },
  });

  /** Start listening. `askedAt` is when the question ended: the wait before the first word counts from there. */
  const begin = useCallback((askedAt: number = clockMs()) => {
    recording.current = startRecording(askedAt);
    setHeardNothing(false);
    setListening(true);
  }, []);

  const done = () => {
    clearPause();
    const r = recording.current;
    const span = cut(r, clockMs());
    const audio = span && mic.audioBetween(span.from, span.to); // cut BEFORE the microphone is released
    setListening(false);
    if (!audio) {
      setHeardNothing(true);
      return;
    }
    setWriting(true);
    transcribeOnServer(audio, optsRef.current.prompt)
      .then((asr) => {
        const body = attemptBody(r, asr);
        if (body) answerRef.current(body);
        else setHeardNothing(true);
      })
      .catch(() => setHeardNothing(true)) // the recogniser could not: type it instead
      .finally(() => setWriting(false));
  };
  doneRef.current = done;

  const cancel = useCallback(() => {
    clearPause();
    setListening(false);
  }, []);

  useEffect(() => {
    if (!listening) return;
    const id = window.setTimeout(() => doneRef.current(), MAX_RECORDING_MS);
    return () => window.clearTimeout(id);
  }, [listening]);
  useEffect(() => clearPause, []);

  return { listening, writing, heardNothing, mic, begin, done, cancel };
}
