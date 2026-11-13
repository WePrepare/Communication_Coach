/**
 * M17 — Communication Coach · public surface.
 *
 * Anything not exported here is private to this module. Platform_Shell mounts `m17Routes` (/coach). Other modules link to
 * an answer's timeline at `/coach/answers/:turnId` (M06 notes, M20 report, M13 "how your answer was marked").
 */

export { m17Routes } from "./routes";
export { useProfile } from "./api";
export type { Profile, Timeline } from "./types";
