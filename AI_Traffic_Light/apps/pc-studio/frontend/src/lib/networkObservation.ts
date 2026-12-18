import { fallbackJunctionNode } from "./junctionNetworkView";
import { customGeometry, mapNode, type NetworkMapNode } from "./networkMapModel";
import type { JunctionConfig, JunctionNetworkOverview, JunctionOverviewNode } from "../types/junctionNetwork";

// The backend observation contract uses TRACKING_MAX_GAP_MS (5000).
export const NETWORK_OBSERVATION_MAX_AGE_MS = 5000;

export function currentNetworkObservation(node: JunctionOverviewNode, overview: JunctionNetworkOverview,
  elapsedSinceReceiptMs: number): boolean {
  const live = node.live;
  if (!overview.source_mapping_matched || live.observation_provenance !== overview.observation_provenance || !Number.isFinite(elapsedSinceReceiptMs) || elapsedSinceReceiptMs < 0 || !node.enabled || !live.available || !live.source_mapping_matched || live.observation_provenance === "unavailable" ||
      !live.source_id || live.source_id !== overview.current_frame_source_id ||
      node.id !== overview.observation_intersection_id || !node.source_ids.includes(live.source_id) ||
      live.source_timestamp_ms == null) return false;
  const age = overview.generated_at_ms - live.source_timestamp_ms + Math.max(0, elapsedSinceReceiptMs);
  return age >= 0 && age <= NETWORK_OBSERVATION_MAX_AGE_MS;
}
export function networkMapNodes(overview: JunctionNetworkOverview, elapsedMs: number, available: boolean): NetworkMapNode[] {
  return overview.junctions.map(node => {
    const mapped = mapNode(node);
    const current = available && currentNetworkObservation(node, overview, elapsedMs);
    if (current) {
      const critical = node.events.filter(e=>e.severity==="critical").map(e=>({severity:"critical" as const,message:[e.label,e.detail].filter(Boolean).join(" · ")}));
      return {...mapped, warning:mapped.warning || critical.length>0, alerts:[...(mapped.alerts ?? []),...critical]};
    }
    return { ...mapped, observed: false, phase: null, decision: null, ...(!available ? { sourceState: "unknown" as const, warning: false, alerts: [] } : {}) };
  });
}
export type SeenNetworkEvent = { key: string; junction: string; source: string; label: string; detail: string | null;
  provenance: string | null; severity: string; firstSeenMs: number; lastSeenMs: number };
export function networkEvents(overview: JunctionNetworkOverview, elapsedMs: number): SeenNetworkEvent[] {
  return overview.junctions.flatMap(node => currentNetworkObservation(node, overview, elapsedMs)
    ? node.events.map(event => ({
      key: JSON.stringify([node.id, node.live.source_id, event.type, event.label, event.detail, event.provenance]),
      junction: node.label, source: node.live.source_id!, label: event.label, detail: event.detail, provenance: event.provenance,
      severity: event.severity, firstSeenMs: overview.generated_at_ms, lastSeenMs: overview.generated_at_ms,
    })) : []);
}
type SceneIdentity = { source_id: string; width: number; height: number;
  vehicles?: unknown; pedestrians?: unknown;
  observation?: { source_id: string; observation_kind: string; received_at_ms: number } };
// Protective allocation limit for the map, not a measured performance target.
// Reject the entire scene rather than silently presenting an incomplete crowd.
export const NETWORK_MAP_MAX_SYNTHETIC_ACTORS = 256;
export function mapSceneWithinBudget(scene: Pick<SceneIdentity, "vehicles" | "pedestrians">): boolean {
  return Array.isArray(scene.vehicles) && Array.isArray(scene.pedestrians) &&
    scene.vehicles.length + scene.pedestrians.length <= NETWORK_MAP_MAX_SYNTHETIC_ACTORS;
}
export function currentMapSimulation<T extends SceneIdentity>(scene: T | null, overview: JunctionNetworkOverview,
  elapsedMs: number): { junctionId: string; scene: T } | null {
  if (!scene || !mapSceneWithinBudget(scene) || !overview.simulation_enabled || overview.observation_provenance !== "simulation" ||
      !overview.source_mapping_matched || scene.source_id !== overview.current_frame_source_id ||
      scene.observation?.source_id !== scene.source_id || scene.observation.observation_kind !== "synthetic_ground_truth" ||
      !Number.isFinite(scene.width) || !Number.isFinite(scene.height) || scene.width <= 0 || scene.height <= 0) return null;
  const age = overview.generated_at_ms - scene.observation.received_at_ms + Math.max(0, elapsedMs);
  const node = overview.junctions.find(item => item.id === overview.observation_intersection_id);
  return node && !customGeometry(node.geometry) && currentNetworkObservation(node, overview, elapsedMs) && age >= 0 && age <= NETWORK_OBSERVATION_MAX_AGE_MS
    ? { junctionId: node.id, scene } : null;
}

// Keep the last applied topology and transport status, but never carry expired
// observation data into the older coordinate editor or crosswalk panel.
export function qualifiedLegacyOverview(overview: JunctionNetworkOverview, elapsedMs: number): JunctionNetworkOverview {
  const junctions = overview.junctions.map(node => currentNetworkObservation(node, overview, elapsedMs) ? node :
    { ...node, live: unavailableLive(node), events: [], event_count: 0 });
  const current = overview.junctions.some(node => currentNetworkObservation(node, overview, elapsedMs));
  return { ...overview, junctions, ...(current ? {} : {
    observation_provenance: "unavailable" as const, current_frame_source_id: null,
    source_mapping_matched: false, crosswalk_region_counts: {},
    summary: { ...overview.summary, event_count: 0, heavy_vehicle_junction_count: 0, heavy_pedestrian_junction_count: 0 },
  }) };
}
function unavailableLive(node: JunctionOverviewNode): JunctionOverviewNode["live"] {
  return { ...node.live, available: false, pipeline_source_active: false, source_mapping_matched: false,
    source_id: null, observation_provenance: "unavailable", phase: null, decision: null,
    decision_reason: null, evaluated_at_ms: null, source_timestamp_ms: null, decision_context: null, class_counts: null, queue: null,
    vehicle: { total: 0, waiting: 0, load: "unavailable" },
    pedestrian: { total: 0, waiting: 0, crossing: 0, load: "unavailable" } };
}
export function draftObservationNode(config: JunctionConfig, activeId: string, applied: JunctionOverviewNode | undefined): JunctionOverviewNode {
  // A changed source assignment is not a new observation or a live connection.
  if (!applied || JSON.stringify(applied.source_ids) !== JSON.stringify(config.source_ids))
    return fallbackJunctionNode(config, activeId);
  return applied;
}

/** A decision explanation must belong to this exact qualified observation. */
export function qualifiedDecisionContext(node: JunctionOverviewNode | undefined, current: boolean, source?: string | null): Record<string, unknown> | null {
  const d = node?.live.decision_context;
  if (!node || !current || !d || d.source_mapping_matched !== true || d.intersection_id !== node.id ||
      d.source_id !== node.live.source_id || (source !== undefined && source !== d.source_id) ||
      d.source_timestamp_ms !== node.live.source_timestamp_ms || node.live.source_timestamp_ms == null) return null;
  return d;
}

/** View-local grouped observations, not occurrence counts or durable event history. */
export function mergeNetworkEvents(previous: SeenNetworkEvent[], current: SeenNetworkEvent[], limit = 40): SeenNetworkEvent[] {
  const byKey = new Map(previous.map(event => [event.key,event]));
  for (const event of current) {
    const old = byKey.get(event.key);
    byKey.set(event.key, old ? {...event, firstSeenMs: Math.min(old.firstSeenMs,event.firstSeenMs), lastSeenMs:Math.max(old.lastSeenMs,event.lastSeenMs)} : event);
  }
  return [...byKey.values()].sort((a,b)=>b.lastSeenMs-a.lastSeenMs || a.key.localeCompare(b.key)).slice(0,limit);
}
export type VisionOverview = {data:JunctionNetworkOverview; receivedAt:number};
export function visionSignalEvidence(snapshot: VisionOverview | null, source: string, junction: string | undefined, now: number) {
  if (!snapshot || !source) return null;
  const elapsed = now-snapshot.receivedAt;
  if (!Number.isFinite(elapsed) || elapsed<0 || elapsed>NETWORK_OBSERVATION_MAX_AGE_MS) return null;
  const node = snapshot.data.junctions?.find(n=>n.id===snapshot.data.observation_intersection_id);
  if (!node || (junction && junction!==node.id) || node.live.source_id!==source || !currentNetworkObservation(node,snapshot.data,elapsed)) return null;
  return {junction:node.id, source, phase:node.live.phase, provenance:node.live.observation_provenance,
    ageMs:snapshot.data.generated_at_ms-node.live.source_timestamp_ms!+elapsed,
    outputKind:qualifiedDecisionContext(node,true,source)?.output_kind === "simulated_controller_phase" ? "Simulated controller phase" : "Prototype recommendation / display"};
}
