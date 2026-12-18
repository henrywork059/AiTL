import type { JunctionGeometry, JunctionLink, JunctionOverviewNode, JunctionPosition } from "../types/junctionNetwork";

export type MapSourceKind = "physical" | "simulation" | "mixed" | "unknown";
export type NetworkMapNode = {
  id: string; label: string; position: JunctionPosition; kind: MapSourceKind; geometry?: JunctionGeometry;
  enabled: boolean; phase: string | null; warning: boolean; observed: boolean;
  alerts?: {severity: "info" | "warning" | "critical"; message: string}[];
  decision: string | null;
  sourceState: "streaming" | "online" | "configured" | "offline" | "unknown";
};
export const DEFAULT_JUNCTION_GEOMETRY: JunctionGeometry = { length: 18, width: 5.8, lanes: 2, rotation_deg: 0 };
export function customGeometry(geometry?: JunctionGeometry): boolean {
  return Boolean(geometry && (Boolean(geometry.lane_directions?.some(direction=>direction!=="unknown")) || Boolean(geometry.sensors?.length) || (geometry.shape ?? "midblock") !== "midblock" || (Object.keys(DEFAULT_JUNCTION_GEOMETRY) as (keyof JunctionGeometry)[]).some(key => geometry[key] !== DEFAULT_JUNCTION_GEOMETRY[key])));
}
export type MapOverlay = "overview" | "intelligence" | "perception" | "cooperation";
export function overlayMarker(node: NetworkMapNode, overlay: MapOverlay, linked: boolean): "marker" | "overlayAvailable" | "overlayUnknown" | "overlayConfigured" {
  if (overlay === "intelligence") return node.observed && node.decision ? "overlayAvailable" : "overlayUnknown";
  if (overlay === "perception") return node.observed ? "overlayAvailable" : node.sourceState === "streaming" || node.sourceState === "online" || node.sourceState === "configured" ? "overlayConfigured" : "overlayUnknown";
  if (overlay === "cooperation") return linked ? "overlayConfigured" : "overlayUnknown";
  return "marker";
}
export type MapLink = Pick<JunctionLink, "id" | "enabled" | "source_intersection_id" | "destination_intersection_id">;
export type SignalAspects = { vehicle: "red" | "amber" | "green" | null; pedestrian: "red" | "green" | "flashing_green" | null };

export function sourceKind(kinds: string[]): MapSourceKind {
  const physical = kinds.includes("esp32_cam");
  const simulation = kinds.includes("simulation");
  return physical && simulation ? "mixed" : physical ? "physical" : simulation ? "simulation" : "unknown";
}
export function mapNode(node: JunctionOverviewNode): NetworkMapNode {
  const observed = node.live.available && node.live.source_mapping_matched && node.live.observation_provenance !== "unavailable";
  return {
    id: node.id, label: node.label, position: node.position, enabled: node.enabled, geometry: node.geometry,
    kind: sourceKind(node.cameras.map(camera => camera.kind)),
    phase: observed ? node.live.phase : null, decision: observed ? node.live.decision : null, warning: node.warning_count > 0, observed,
    alerts: (node.warnings ?? []).map(w => ({severity:w.severity, message:w.message})),
    sourceState: node.cameras.some(c => c.stream_connected) ? "streaming" :
      node.cameras.some(c => c.device_reachable) ? "online" :
      node.cameras.some(c => c.saved) ? "configured" : node.cameras.length ? "offline" : "unknown",
  };
}
// These are the existing protected simulation phases. Unknown states stay dark.
export function phaseAspects(phase: string | null): SignalAspects {
  switch (phase) {
    case "vehicle_green": return { vehicle: "green", pedestrian: "red" };
    case "vehicle_yellow": return { vehicle: "amber", pedestrian: "red" };
    case "pedestrian_green": return { vehicle: "red", pedestrian: "green" };
    case "pedestrian_flashing": return { vehicle: "red", pedestrian: "flashing_green" };
    case "all_red": return { vehicle: "red", pedestrian: "red" };
    default: return { vehicle: null, pedestrian: null };
  }
}
// Logical layout coordinates are independent of GPS and of road geometry.
export function mapPosition(position: JunctionPosition): { x: number; z: number } {
  return { x: (position.x - 50) * 1.3, z: (position.y - 50) * 1.3 };
}
export function mapStructureKey(nodes: NetworkMapNode[], links: MapLink[]): string {
  return JSON.stringify([nodes.map(n => [n.id, n.position.x, n.position.y, n.kind, n.geometry ?? DEFAULT_JUNCTION_GEOMETRY]),
    links.map(l => [l.id, l.enabled, l.source_intersection_id, l.destination_intersection_id])]);
}

/** Stable priority independent of viewport, text search or WebGL availability. */
export function mapAlertNodes(nodes: NetworkMapNode[]): NetworkMapNode[] {
  const priority = (node: NetworkMapNode) => node.alerts?.some(a => a.severity === "critical") ? 3 : node.alerts?.some(a => a.severity === "warning") ? 2 : 1;
  return nodes.filter(n=>n.warning || Boolean(n.alerts?.length)).sort((a,b)=>priority(b)-priority(a)||a.label.localeCompare(b.label)||a.id.localeCompare(b.id));
}

/** Schematic sensor offsets are metres in the local road frame, not scaled road fractions. */
export function sensorLocalPosition(x:number,z:number,geometry:JunctionGeometry):{x:number;z:number} {
  return {x:x*18/geometry.length,z:z*5.8/geometry.width};
}
export function mapDetailLevel(distance:number): "far"|"middle"|"near" { return distance>145?"far":distance<55?"near":"middle"; }
