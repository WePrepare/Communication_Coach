/** M17 — Communication Coach · API client. One hook per backend endpoint, and no hook without one. */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@ai/core";

import type {
  AttemptBody,
  AttemptResult,
  CommunicationCard,
  Drill,
  Prescription,
  Prescriptions,
  Profile,
  Session,
  Settings,
  Timeline,
  Trend,
} from "./types";

const C = "/v1/coach";

export const m17Keys = {
  profile: (cid: string) => ["m17", "profile", cid] as const,
  drills: ["m17", "drills"] as const,
  timeline: (turnId: string) => ["m17", "timeline", turnId] as const,
  trend: (cid: string, measure: string) => ["m17", "trend", cid, measure] as const,
  prescriptions: (cid: string) => ["m17", "prescriptions", cid] as const,
  settings: (cid: string) => ["m17", "settings", cid] as const,
  card: (cid: string) => ["m17", "card", cid] as const,
};

export function useProfile(cid: string | null) {
  return useQuery({
    queryKey: m17Keys.profile(cid ?? ""),
    queryFn: () => api.get<Profile>(`${C}/candidates/${cid}/profile`),
    enabled: !!cid,
  });
}

export function useDrills() {
  return useQuery({ queryKey: m17Keys.drills, queryFn: () => api.get<Drill[]>(`${C}/drills`), staleTime: Infinity });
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
    mutationFn: (body: Settings) => api.put<Settings>(`${C}/candidates/${cid}/settings`, body),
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
