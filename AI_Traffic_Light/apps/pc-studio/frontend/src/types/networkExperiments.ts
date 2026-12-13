import type { JunctionLink } from "./junctionNetwork";

export const NETWORK_MODES = ["fixed", "adaptive", "cooperative", "pedestrian_aware_cooperative", "class_aware_cooperative", "emergency_baseline_cooperative", "emergency_priority_cooperative"] as const;
export type NetworkMode = typeof NETWORK_MODES[number];
export const NETWORK_MODE_LABELS: Record<NetworkMode, string> = {
  fixed: "Fixed", adaptive: "Local adaptive", cooperative: "Cooperative",
  pedestrian_aware_cooperative: "Pedestrian-aware cooperative", class_aware_cooperative: "Class-aware cooperative",
  emergency_baseline_cooperative: "Emergency baseline", emergency_priority_cooperative: "Emergency priority",
};
export type NetworkExperimentScenario = {
  kind: "two_intersection_network"; duration_seconds: number; density: "light" | "normal" | "busy";
  seed: number; sample_interval_seconds: number; profile_override: string | null; transfer_share_percent: number;
  link: JunctionLink; source_intersection: { id: string; label?: string }; destination_intersection: { id: string; label?: string };
  comparison: string[];
  [key: string]: unknown;
};
export type NetworkModeResult = {
  mode: string; network_metrics: Record<string, unknown>; timeline: unknown[];
};
export type NetworkExperiment = {
  run_id: string; created_at_ms: number; label: string; scenario: NetworkExperimentScenario;
  prototype_only: true; scope_note: string;
  decision_evidence?: { record_count?: number; applied_count?: number; records?: unknown[] };
} & Partial<Record<NetworkMode, NetworkModeResult>>;
export type NetworkExperimentSummary = { run_id: string; created_at_ms: number; label: string; scenario: Partial<NetworkExperimentScenario> };
export type NetworkExperimentList = { experiments: NetworkExperimentSummary[]; total: number; prototype_only: true };
export type NetworkExperimentInput = {
  duration_seconds: number; density: "light" | "normal" | "busy"; seed: number; sample_interval_seconds: number;
  profile: null; label: string; link_id: string; transfer_share_percent: number; emergency_event_enabled: boolean;
};
export const NETWORK_METRICS = [
  { key: "total_vehicle_wait_seconds", label: "Total vehicle waiting", unit: "vehicle·s", lower: true },
  { key: "total_pedestrian_wait_seconds", label: "Total pedestrian waiting", unit: "person·s", lower: true },
  { key: "total_vehicle_queue_average", label: "Mean vehicle queue", unit: "vehicles", lower: true },
  { key: "total_pedestrian_queue_average", label: "Mean pedestrian queue", unit: "people", lower: true },
  { key: "corridor_completed_per_minute", label: "Completed corridor trips", unit: "trips/min", lower: false },
  { key: "corridor_travel_average", label: "Mean corridor travel time", unit: "s", lower: true },
] as const;
export type NetworkMetricKey = typeof NETWORK_METRICS[number]["key"];

/** A recorded zero is a value. Missing modes/metrics and empty travel support are unavailable. */
export function networkMetricValue(result: NetworkExperiment, mode: NetworkMode, key: NetworkMetricKey): number | null {
  const payload = result[mode];
  if (!payload || payload.mode !== mode) return null;
  const metrics = payload.network_metrics;
  if (!metrics || typeof metrics !== "object") return null;
  let value: unknown;
  if (key === "corridor_travel_average") {
    const travel = metrics.corridor_travel_time as { count?: unknown; average_seconds?: unknown } | undefined;
    value = travel && typeof travel.count === "number" && travel.count > 0 ? travel.average_seconds : null;
  } else value = metrics[key];
  return typeof value === "number" && Number.isFinite(value) && value >= 0 ? value : null;
}

export function isNetworkExperiment(value: unknown, expectedId?: string): value is NetworkExperiment {
  if (!value || typeof value !== "object") return false;
  const result = value as Partial<NetworkExperiment>;
  const scenario = result.scenario;
  return typeof result.run_id === "string" && /^netexp_[A-Za-z0-9._-]{1,88}$/.test(result.run_id)
    && (expectedId === undefined || result.run_id === expectedId) && result.prototype_only === true
    && scenario?.kind === "two_intersection_network" && typeof scenario.link?.id === "string"
    && typeof scenario.source_intersection?.id === "string" && typeof scenario.destination_intersection?.id === "string"
    && typeof scenario.link.travel_time_seconds === "number" && Number.isFinite(scenario.link.travel_time_seconds) && scenario.link.travel_time_seconds >= 0
    && Number.isInteger(scenario.seed) && scenario.seed >= 0 && Number.isInteger(scenario.duration_seconds) && scenario.duration_seconds > 0
    && Number.isInteger(scenario.sample_interval_seconds) && scenario.sample_interval_seconds > 0
    && ["light", "normal", "busy"].includes(scenario.density);
}
