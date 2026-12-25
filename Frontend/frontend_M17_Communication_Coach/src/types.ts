/** M17 API shapes: what the backend (`router.py`/`coach.py`) returns. Every response carries `disposition: "coaching"`. */

export type Verdict = "better" | "worse" | "same" | "not_compared" | "longer_answer" | "n/a";

export interface Measure {
  /** null = NOT MEASURED. Never rendered as 0 (platform rule 2). */
  value: number | boolean | null;
  unit: string;
  note: string | null;
}

export interface Mark {
  lane: string;
  kind: "word" | "pause" | "filler" | "filler_cluster" | "hedge" | "restart" | "repetition" | "key_point";
  start: number;
  end: number;
  surface: string;
  t_ms: number | null;
  label: string | null;
  t_end_ms?: number | null;
}

export interface Timeline {
  turn_id: string;
  source_module: string;
  modality: "spoken" | "typed";
  text: string;
  question: string | null;
  counter_version: string;
  lanes: Record<string, Mark[]>;
  /** Lanes left out, each with the reason a student can read. */
  omitted: Record<string, string>;
  measures: Record<string, Measure>;
  missed_key_points: string[];
  audio: { available: boolean; reason: string };
  duration_ms: number | null;
  lead_time_ms: number | null;
  best_content_moment_ms: number | null;
  attention_risk_ms: number | null;
  attention_note: string | null;
  mic_note: string | null;
  coaching_off: boolean;
  disposition: "coaching";
}

export interface Drill {
  id: string;
  name: string;
  concepts: string[];
  instruction: string;
  time_limit_s: number;
  measures_read: string[];
  prompt_source: string;
  steps: string[];
}

export interface ConceptState {
  concept: string;
  state: "untested" | "steady" | "needs_work" | "seen";
  evidence_count: number;
}

export interface Focus {
  concept: string;
  measure: string;
  /** From the student's own answer. */
  quote: string;
  turn_id: string;
  drill_id: string | null;
}

export interface Profile {
  candidate_id: string;
  states: ConceptState[];
  focus: Focus | null;
  focus_drill?: Drill;
  spoken_answers: number;
  message: string;
  articulation_signals: Record<string, number | null>;
  coaching_off: boolean;
  disposition: "coaching";
}

export interface Prescription {
  id: string;
  drill: string;
  name: string;
  prescribed_by: string;
  reason: string | null;
  length_s: number | null;
  status: "open" | "done" | "skipped";
}

export interface Prescriptions {
  open: Prescription[];
  all: Prescription[];
  adherence: { open: number; done: number; skipped: number };
}

export interface Session {
  id: string;
  drill: Drill;
  prompt: string;
  prompt_source: "own_turn" | "student_choice";
  time_limit_s: number;
  has_baseline: boolean;
}

export interface ComparisonRow {
  measure: string;
  label: string;
  before: number | boolean | null;
  after: number | boolean | null;
  verdict: Verdict;
}

export interface AttemptResult {
  attempt_id: string;
  timeline: Timeline;
  baseline: "source_turn" | "previous_attempt" | null;
  comparison: ComparisonRow[];
  what_changed: string;
  feedback: string[];
  words_by: "model" | "numbers";
}

export interface AttemptBody {
  text: string;
  words?: { word: string; start_ms: number; end_ms: number }[];
  duration_ms?: number;
  silence_ms?: number;
  recogniser?: string;
  /** How sure the recogniser was, 0 to 1: a low one is a microphone note, never coaching. */
  asr_confidence?: number;
}

export interface Trend {
  measure: string;
  label: string;
  /** One run per counter version: a counter change is a break, never a jump. */
  segments: { version: string; values: number[] }[];
  answers: number;
  not_measured: number;
}

export interface Settings {
  /** The fluency switch: fillers, restarts, pauses, pace and the wait before starting. */
  filler_coaching_off: boolean;
  coaching_off: boolean;
}

export interface CardWindow {
  from: string;
  to: string;
  answers: number;
  measures: Record<string, { value: number | null; unit: string; note: string | null }>;
}

export interface CardChange {
  measure: string;
  label: string;
  before: number | boolean | null;
  after: number | boolean | null;
  verdict: Verdict;
}

export interface CardStage {
  stage: string;
  title: string;
  blurb: string;
  drills: { id: string; name: string; attempts: number; done: boolean }[];
}

/** The communication card. No score, level, rank or class average appears anywhere in it. */
export interface CommunicationCard {
  candidate_id: string;
  disposition: "coaching";
  coaching_off: boolean;
  how_to_read: string;
  answers: { spoken: number; needed_for_baseline: number; needed_for_recheck: number };
  baseline: CardWindow | null;
  latest: CardWindow | null;
  changes: CardChange[];
  changes_note: string | null;
  habits: { seen: string[]; steady: string[] };
  focus: { concept: string; quote: string; turn_id: string } | null;
  path: CardStage[];
  drills_done: number;
  drills_total: number;
  next_drill: { id: string; name: string; why: string } | null;
}

export interface CoachEvidence {
  kind: "transcript_span";
  turn_id: string;
  source_module: string;
  span: [number, number];
  t_start_ms: number | null;
  t_end_ms: number | null;
  clip_uri: string | null;
  /** The student's own words. */
  caption: string;
}

export interface CoachingItem {
  rank: "primary" | "secondary";
  signal: string;
  concept: string;
  observation: string;
  why_it_matters: string;
  action: string;
  evidence: CoachEvidence[];
  drill_id: string;
  estimated_minutes: number;
  baseline_comparison: { usual: number; latest: number; measure: string } | null;
  plateau: boolean;
}

export interface Coaching {
  items: CoachingItem[];
  message: string;
  english_is_not_the_issue: boolean;
  coaching_off: boolean;
}

export interface Moments {
  moments: { turn_id: string; caption: string; t_start_ms: number; fillers: number }[];
  audio: { available: boolean; reason: string };
}

export interface StarRebuild {
  story: boolean;
  message?: string;
  segments: { start: number; end: number; text: string; part: string | null }[];
  components?: Record<string, string | null> | null;
  missing?: string[];
  prompts?: Record<string, string>;
  verified?: boolean;
  your_result: string | null;
  original_text: string;
}

export interface Phrase {
  move: string;
  say: string;
}
