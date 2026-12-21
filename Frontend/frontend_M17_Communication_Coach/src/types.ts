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
  /** Each part of the question, checked by words: covered, missed, or unclear (never counted against anyone). */
  question_parts?: QuestionPart[];
  /** Grammar slips in a typed answer, only when the student switched the check on. */
  grammar?: GrammarSlip[];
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
  /** Grammar slips in typed answers: off unless the student turns it on. Speech is never checked. */
  grammar_check_on: boolean;
}

export interface QuestionPart {
  text: string;
  start: number;
  end: number;
  state: "covered" | "missed" | "unclear";
}

export interface GrammarSlip {
  start: number;
  end: number;
  rule: string;
  hint: string;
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

// ---------------------------------------------------------------- the communication round
export type RoundPartName = "speaking" | "listening" | "reading" | "grammar" | "conversation";
export type PartStatus = "todo" | "done" | "skipped";

export interface ChoiceItem {
  ask: string;
  options: string[];
  chosen: number | null;
  answer: number;
  right: boolean;
  /** Listening and reading: where in the passage the answer was. */
  evidence?: string;
  /** Grammar: the rule, shown whether the answer was right or not. */
  rule?: string;
  kind?: GrammarKind;
}

export interface ChoiceResult {
  items: ChoiceItem[];
  right: number;
  answered: number;
  of: number;
  title?: string;
  passage?: string;
  replays?: number;
  heard?: boolean;
  words?: number;
  reading_ms?: number | null;
  reading_wpm?: number | null;
  note?: string | null;
}

export interface SpeakingResult {
  prompt: string;
  modality: "spoken" | "typed";
  turn_id: string;
  measures: Record<string, Measure>;
}

export interface ConversationResult {
  topic: string;
  partner: string;
  replies: number;
  talk_share: number | null;
  mean_reply_words: number | null;
  longest_reply_words: number | null;
  short_replies: number;
  questions_back: number;
  asked_again: number;
  partner_by: ("model" | "script")[];
  mean_wait_ms?: number | null;
  fillers_per_100w?: number | null;
  notes: Record<string, string>;
}

interface PartBase<N extends RoundPartName> {
  part: N;
  status: PartStatus;
  /** The round in which the student first had this passage, prompt or topic; null when it is new to them. */
  seen_in_round?: number | null;
  /** Grammar: how many of this round's items came up in an earlier round. */
  repeats?: number;
}

export interface SpeakingPart extends PartBase<"speaking"> {
  prompt: string;
  limit_s: number;
  result?: SpeakingResult;
}

export interface PassagePart<N extends "listening" | "reading"> extends PartBase<N> {
  title: string;
  /** Reading: always. Listening: only once it is done (it is heard first). */
  text?: string;
  /** Listening, before it is done: what the partner reads aloud. */
  say?: string;
  questions: { ask: string; options: string[] }[];
  result?: ChoiceResult;
}

/** error: spot the part with the error · correction: best version of the [bracketed] part · pick: fill the blank ·
 *  which: which sentence is correct. */
export type GrammarKind = "error" | "correction" | "pick" | "which";

export interface GrammarPart extends PartBase<"grammar"> {
  items: { id: string; kind: GrammarKind; text: string; options: string[] }[];
  result?: ChoiceResult;
}

export interface ConversationLine {
  speaker: "partner" | "student";
  text: string;
  by: "model" | "script" | null;
}

export interface ConversationPart extends PartBase<"conversation"> {
  topic: string;
  replies: number;
  lines: ConversationLine[];
  result?: ConversationResult;
}

export type RoundPart =
  | SpeakingPart
  | PassagePart<"listening">
  | PassagePart<"reading">
  | GrammarPart
  | ConversationPart;

export interface Round {
  id: string;
  candidate_id: string;
  number: number;
  status: "open" | "finished";
  started_at: string;
  finished_at: string | null;
  partner: { persona: string; name: string };
  /** Set when there is no model: the partner asks set questions, and says so. */
  partner_note: string | null;
  parts: RoundPart[];
  next: RoundPartName | null;
  note: string;
  disposition: "coaching";
}

export interface TalkReply {
  line: string | null;
  by: "model" | "script" | null;
  done: boolean;
  replies_left: number;
  result?: ConversationResult | null;
}

export interface TalkBody {
  text: string;
  modality: "spoken" | "typed";
  duration_ms?: number;
  wait_ms?: number;
  recogniser?: string;
  asked_again?: number;
}

export type PartSummary =
  | { status: "skipped" }
  | { status: "done"; repeat?: boolean; right?: number; of?: number; words?: number | null; fillers_per_100w?: number | null;
      parts_missed?: number | null; question_parts?: number | null; replies?: number; talk_share?: number | null;
      questions_back?: number };

export interface RoundHistory {
  candidate_id: string;
  started: number;
  finished: number;
  rounds: {
    id: string;
    number: number;
    status: "open" | "finished";
    started_at: string;
    finished_at: string | null;
    topic: string;
    partner: string;
    parts: Record<RoundPartName, PartSummary | null>;
  }[];
  note: string;
}

// ---------------------------------------------------------------- the walkthrough
export interface WalkPoint {
  title: string;
  lines: string[];
  /** The words it rests on: the student's own, or the passage line the answer came from. */
  quote: string | null;
  why: string | null;
  tip: string | null;
  drill: { id: string; name: string } | null;
  kind?: string;
}

export interface WalkStep {
  part: RoundPartName | "next";
  title: string;
  status: "done" | "skipped" | "not_done";
  headline: string;
  missed: WalkPoint[];
  landed: string[];
  facts: (string | { name: string; value: number | boolean | null; unit: string; note: string | null })[];
  /** What the partner says on this step. */
  say: string;
  question?: string;
  answer?: string;
  turn_id?: string;
  passage_title?: string | null;
  topic?: string;
  first?: { part: RoundPartName; title: string; tip: string | null } | null;
  drills?: { id: string; name: string }[];
}

export interface Walkthrough {
  round_id: string;
  candidate_id: string;
  number: number;
  status: "open" | "finished";
  partner: { persona: string; name: string };
  steps: WalkStep[];
  note: string;
}
