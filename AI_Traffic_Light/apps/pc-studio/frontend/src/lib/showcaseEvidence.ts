import { currentNetworkObservation, qualifiedDecisionContext } from "./networkObservation";
import type { JunctionNetworkOverview, JunctionOverviewNode } from "../types/junctionNetwork";

export type ShowcaseEvidence = "physical_camera" | "simulation" | "manual_test" | "unavailable";
export function showcaseEvidence(overview: JunctionNetworkOverview | undefined, node: JunctionOverviewNode | undefined,
  selectedSource: string | null, statusAvailable: boolean, elapsedMs: number): ShowcaseEvidence {
  if (!overview || !node || !statusAvailable || !node.enabled || !selectedSource ||
      !node.live.pipeline_source_active || selectedSource !== node.live.source_id ||
      overview.observation_provenance !== node.live.observation_provenance ||
      !currentNetworkObservation(node, overview, elapsedMs)) return "unavailable";
  const camera = node.cameras.find(item => item.source_id === selectedSource);
  if (node.live.observation_provenance === "manual_test") return "manual_test";
  if (overview.simulation_enabled && node.live.observation_provenance === "simulation" && camera?.kind === "simulation") return "simulation";
  if (!overview.simulation_enabled && node.live.observation_provenance === "ai_detection" &&
      camera?.kind === "esp32_cam" && camera.saved && camera.stream_connected) return "physical_camera";
  return "unavailable";
}
export function showcaseDecision(node: JunctionOverviewNode | undefined, evidence: ShowcaseEvidence, source: string | null) {
  return qualifiedDecisionContext(node, evidence !== "unavailable", source);
}
