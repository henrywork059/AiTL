/** Topology attached to an already source-qualified decision; never message evidence. */
export function recordedCooperationContext(decision: Record<string, unknown> | null) {
  if (!decision) return null;
  const activeFlag = typeof decision.cooperative_control_active === "boolean" ? decision.cooperative_control_active : null;
  const raw = decision.neighbor_context;
  const neighbors = Array.isArray(raw) ? raw.flatMap((value: unknown) => {
    if (!value || typeof value !== "object") return [];
    const row = value as Record<string, unknown>;
    const {link_id, direction, neighbor_intersection_id, local_approach, neighbor_approach, travel_time_seconds, enabled} = row;
    if (typeof link_id !== "string" || !link_id || (direction !== "inbound" && direction !== "outbound") ||
        typeof neighbor_intersection_id !== "string" || !neighbor_intersection_id ||
        typeof local_approach !== "string" || typeof neighbor_approach !== "string" ||
        typeof travel_time_seconds !== "number" || !Number.isFinite(travel_time_seconds) || travel_time_seconds < 0 ||
        typeof enabled !== "boolean") return [];
    return [{linkId:link_id, direction, neighborId:neighbor_intersection_id, localApproach:local_approach,
      neighborApproach:neighbor_approach, travelSeconds:travel_time_seconds, enabled}];
  }) : null;
  // Reject incomplete/ambiguous records rather than interpreting them as no links.
  const valid = Array.isArray(raw) && neighbors !== null && neighbors.length === raw.length &&
    new Set(neighbors.map(n => JSON.stringify([n.linkId,n.direction]))).size === neighbors.length;
  return {activeFlag, neighbors:valid ? neighbors : null};
}
