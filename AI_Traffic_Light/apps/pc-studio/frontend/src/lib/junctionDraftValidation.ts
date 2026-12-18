import type { JunctionNetworkConfig } from "../types/junctionNetwork";

/** Preliminary checks only. The existing backend remains the authority on save. */
export function validateJunctionDraft(draft: JunctionNetworkConfig): string[] {
  const errors: string[] = [];
  const ids = new Set<string>(), sources = new Set<string>();
  for (const node of draft.intersections) {
    if (ids.has(node.id)) errors.push("Duplicate junction ID: " + node.id);
    ids.add(node.id);
    if (!node.label.trim()) errors.push("A junction needs a label: " + node.id);
    if (![node.position.x, node.position.y].every(n => Number.isFinite(n) && n >= 0 && n <= 100))
      errors.push("Map position must be within 0–100: " + node.id);
    if (node.geometry) {
      const { length, width, lanes, rotation_deg } = node.geometry;
      if (node.geometry.shape && !["midblock", "four_arm", "t_junction"].includes(node.geometry.shape)) errors.push("Invalid schematic road shape: " + node.id);
      if (![length, width, lanes, rotation_deg].every(Number.isFinite) || length < 12 || length > 36 || width < 4 || width > 12 || !Number.isInteger(lanes) || lanes < 1 || lanes > 4 || rotation_deg < 0 || rotation_deg > 359)
        errors.push("Invalid schematic geometry: " + node.id);
      const { lane_directions: directions, sensors } = node.geometry;
      if (directions != null && (!Array.isArray(directions) || directions.length !== lanes || directions.some(value => !["forward", "reverse", "unknown"].includes(value))))
        errors.push("Specify one valid direction per lane: " + node.id);
      if (sensors != null && (!Array.isArray(sensors) || sensors.length > 4 || sensors.some(sensor => {
        if (!sensor || typeof sensor !== "object" || Object.keys(sensor).sort().join(",") !== "heading_deg,height,x,z") return true;
        return !([[sensor.x, -9, 9], [sensor.z, -6, 6], [sensor.height, .5, 5], [sensor.heading_deg, 0, 359]] as const)
          .every(([value, min, max]) => Number.isFinite(value) && value >= min && value <= max);
      }))) errors.push("Invalid schematic sensor placement: " + node.id);
    }
    if (node.primary_source_id && !node.source_ids.includes(node.primary_source_id))
      errors.push("Primary source must be assigned: " + node.id);
    for (const source of node.source_ids) {
      if (sources.has(source)) errors.push("Camera assigned more than once: " + source);
      sources.add(source);
    }
  }
  if (!ids.has(draft.active_intersection_id)) errors.push("The active junction is missing.");
  for (const link of draft.links) {
    if (!ids.has(link.source_intersection_id) || !ids.has(link.destination_intersection_id))
      errors.push("Link references a missing junction: " + link.id);
    if (link.source_intersection_id === link.destination_intersection_id) errors.push("Link must join distinct junctions: " + link.id);
    if (!Number.isFinite(link.travel_time_seconds) || link.travel_time_seconds <= 0) errors.push("Link travel time must be positive: " + link.id);
  }
  return errors;
}
