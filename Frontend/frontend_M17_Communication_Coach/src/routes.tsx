/** M17 — Communication Coach · routes. `coach` is a noun no other module's screens use. */

import { Route } from "react-router-dom";

import { AnswerTimeline } from "./components/AnswerTimeline";
import { CommunicationCard } from "./components/Card";
import { CoachHome } from "./components/CoachHome";
import { DrillRoom } from "./components/DrillRoom";
import { HowWeMeasure } from "./components/HowWeMeasure";
import { Progress } from "./components/Progress";

export const m17Routes = (
  <Route key="m17">
    <Route path="/coach" element={<CoachHome />} />
    <Route path="/coach/answers/:turnId" element={<AnswerTimeline />} />
    <Route path="/coach/drill/:drillId" element={<DrillRoom />} />
    <Route path="/coach/progress" element={<Progress />} />
    <Route path="/coach/card" element={<CommunicationCard />} />
    <Route path="/coach/how-we-measure" element={<HowWeMeasure />} />
  </Route>
);
