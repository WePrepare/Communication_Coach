/** M17 — Communication Coach · API client. One hook per backend endpoint, and no hook without one. */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@ai/core";

import type {
  AttemptBody,
  AttemptResult,
  Coaching,
  CommunicationCard,
  Drill,
  Moments,
  Phrase,
  Prescription,
  Prescriptions,
  Profile,
  Round,
  RoundHistory,
  RoundPartName,
  Session,
  Settings,
  StarRebuild,
  TalkBody,
  TalkReply,
  Timeline,
  Trend,
  Walkthrough,
} from "./types";

const C = "/v1/coach";

export const m17Keys = {
  profile: (cid: string) => ["m17", "profile", cid] as const,
  drills: (cid: string) => ["m17", "drills", cid] as const,
  coaching: (cid: string) => ["m17", "coaching", cid] as const,
  moments: (cid: string) => ["m17", "moments", cid] as const,
  star: (turnId: string) => ["m17", "star", turnId] as const,
  phrases: ["m17", "phrases"] as const,
  timeline: (turnId: string) => ["m17", "timeline", turnId] as const,
  trend: (cid: string, measure: string) => ["m17", "trend", cid, measure] as const,
  prescriptions: (cid: string) => ["m17", "prescriptions", cid] as const,
  settings: (cid: string) => ["m17", "settings", cid] as const,
  card: (cid: string) => ["m17", "card", cid] as const,
  round: (id: string) => ["m17", "round", id] as const,
  rounds: (cid: string) => ["m17", "rounds", cid] as const,
  walkthrough: (id: string) => ["m17", "walkthrough", id] as const,
};

export function useProfile(cid: string | null) {
  return useQuery({
    queryKey: m17Keys.profile(cid ?? ""),
    queryFn: () => api.get<Profile>(`${C}/candidates/${cid}/profile`),
    enabled: !!cid,
  });
}

/** The catalogue as offered to this student: their switches take drills out of it. */
export function useDrills(cid: string | null) {
  return useQuery({
    queryKey: m17Keys.drills(cid ?? ""),
    queryFn: () => api.get<Drill[]>(`${C}/candidates/${cid}/drills`),
    enabled: !!cid,
  });
}

export function useCoaching(cid: string | null) {
  return useQuery({
    queryKey: m17Keys.coaching(cid ?? ""),
    queryFn: () => api.get<Coaching>(`${C}/candidates/${cid}/coaching`),
    enabled: !!cid,
  });
}

export function useMoments(cid: string | null) {
  return useQuery({
    queryKey: m17Keys.moments(cid ?? ""),
    queryFn: () => api.get<Moments>(`${C}/candidates/${cid}/moments`),
    enabled: !!cid,
  });
}

export function usePhrases(enabled: boolean) {
  return useQuery({ queryKey: m17Keys.phrases, queryFn: () => api.get<Phrase[]>(`${C}/phrases`), enabled, staleTime: Infinity });
}

export function useStar(turnId: string | undefined) {
  return useQuery({
    queryKey: m17Keys.star(turnId ?? ""),
    queryFn: () => api.get<StarRebuild>(`${C}/turns/${encodeURIComponent(turnId ?? "")}/star-rebuild`),
    enabled: !!turnId,
    retry: false,
  });
}

export function useSaveResult(turnId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (text: string) => api.post<StarRebuild>(`${C}/turns/${encodeURIComponent(turnId)}/star-rebuild/result`, { text }),
    onSuccess: (data) => qc.setQueryData(m17Keys.star(turnId), data),
  });
}

export function useDispute(turnId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post<Timeline>(`${C}/turns/${encodeURIComponent(turnId)}/dispute-fillers`, {}),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["m17"] }),
  });
}

export function useTimeline(turnId: string | undefined) {
  return useQuery({
    queryKey: m17Keys.timeline(turnId ?? ""),
    queryFn: () => api.get<Timeline>(`${C}/turns/${encodeURIComponent(turnId ?? "")}/timeline`),
    enabled: !!turnId,
    retry: false,
  });
}

export function useTrend(cid: string | null, measure: string) {
  return useQuery({
    queryKey: m17Keys.trend(cid ?? "", measure),
    retry: false,
    queryFn: () => api.get<Trend>(`${C}/candidates/${cid}/trend?measure=${encodeURIComponent(measure)}`),
    enabled: !!cid,
  });
}

export function usePrescriptions(cid: string | null) {
  return useQuery({
    queryKey: m17Keys.prescriptions(cid ?? ""),
    queryFn: () => api.get<Prescriptions>(`${C}/candidates/${cid}/prescriptions`),
    enabled: !!cid,
  });
}

export function useSkip(cid: string | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (rxId: string) => api.post<Prescription>(`${C}/candidates/${cid}/prescriptions/${rxId}/skip`, {}),
    onSuccess: () => qc.invalidateQueries({ queryKey: m17Keys.prescriptions(cid ?? "") }),
  });
}

export function useSettings(cid: string | null) {
  return useQuery({
    queryKey: m17Keys.settings(cid ?? ""),
    queryFn: () => api.get<Settings>(`${C}/candidates/${cid}/settings`),
    enabled: !!cid,
  });
}

export function useSaveSettings(cid: string | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: Partial<Settings>) => api.put<Settings>(`${C}/candidates/${cid}/settings`, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["m17"] }),
  });
}

export function useStartSession(cid: string | null) {
  return useMutation({
    mutationFn: (v: { drill_id: string; source_turn_id?: string }) =>
      api.post<Session>(`${C}/sessions`, { candidate_id: cid, ...v }),
  });
}

export function useSubmitAttempt(cid: string | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (v: { sessionId: string; body: AttemptBody }) =>
      api.post<AttemptResult>(`${C}/sessions/${v.sessionId}/attempts`, v.body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["m17"], predicate: (q) => q.queryKey[1] !== "drills" && !!cid }),
  });
}

export function useCard(cid: string | null) {
  return useQuery({
    queryKey: m17Keys.card(cid ?? ""),
    queryFn: () => api.get<CommunicationCard>(`${C}/candidates/${cid}/card`),
    enabled: !!cid,
  });
}

// ---------------------------------------------------------------- the communication round
export function useRounds(cid: string | null) {
  return useQuery({
    queryKey: m17Keys.rounds(cid ?? ""),
    queryFn: () => api.get<RoundHistory>(`${C}/candidates/${cid}/rounds`),
    enabled: !!cid,
  });
}

export function useRound(roundId: string | undefined) {
  return useQuery({
    queryKey: m17Keys.round(roundId ?? ""),
    queryFn: () => api.get<Round>(`${C}/rounds/${encodeURIComponent(roundId ?? "")}`),
    enabled: !!roundId,
    retry: false,
  });
}

/** A new round, or the one already open: a student has one round going at a time. */
export function useStartRound(cid: string | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post<Round>(`${C}/rounds`, { candidate_id: cid }),
    onSuccess: (r) => {
      qc.setQueryData(m17Keys.round(r.id), r);
      qc.invalidateQueries({ queryKey: m17Keys.rounds(cid ?? "") });
    },
  });
}

/** One part's answers. The round comes back with the part's result in it. */
export function useAnswerPart(roundId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (v: { part: Exclude<RoundPartName, "conversation">; body: object }) =>
      api.post<Round>(`${C}/rounds/${encodeURIComponent(roundId)}/${v.part}`, v.body),
    onSuccess: (r) => {
      qc.setQueryData(m17Keys.round(r.id), r);
      qc.invalidateQueries({ queryKey: ["m17", "rounds"] });
    },
  });
}

export function useSkipPart(roundId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (part: RoundPartName) => api.post<Round>(`${C}/rounds/${encodeURIComponent(roundId)}/parts/${part}/skip`, {}),
    onSuccess: (r) => qc.setQueryData(m17Keys.round(r.id), r),
  });
}

export function useTalk(roundId: string) {
  return useMutation({
    mutationFn: (body: TalkBody) => api.post<TalkReply>(`${C}/rounds/${encodeURIComponent(roundId)}/talk`, body),
  });
}

export function useEndTalk(roundId: string) {
  return useMutation({
    mutationFn: () => api.post<TalkReply>(`${C}/rounds/${encodeURIComponent(roundId)}/talk/end`, {}),
  });
}

export function useFinishRound(roundId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post<Round>(`${C}/rounds/${encodeURIComponent(roundId)}/finish`, {}),
    onSuccess: (r) => {
      qc.setQueryData(m17Keys.round(r.id), r);
      qc.invalidateQueries({ queryKey: ["m17", "rounds"] });
    },
  });
}

/** After a round: part by part, led by what did not land. */
export function useWalkthrough(roundId: string | undefined) {
  return useQuery({
    queryKey: m17Keys.walkthrough(roundId ?? ""),
    queryFn: () => api.get<Walkthrough>(`${C}/rounds/${encodeURIComponent(roundId ?? "")}/walkthrough`),
    enabled: !!roundId,
    retry: false,
  });
}
