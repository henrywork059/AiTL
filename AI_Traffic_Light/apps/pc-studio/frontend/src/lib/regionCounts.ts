import type { Detection, Zone } from "../types";
import type { CrosswalkConfig } from "../types/crosswalks";

export function cameraRegions(config: CrosswalkConfig | null, sourceId: string): Zone[] {
  if (!config) return [];
  const zones: Zone[] = [];
  for (const crossing of config.crosswalks) {
    const sides = (["a", "b"] as const).filter(side => crossing[`camera_side_${side}_id`] === sourceId);
    for (const region of crossing.regions) {
      for (const side of sides) {
        if (region.camera_side && region.camera_side !== side) continue;
        if (!region.camera_side && sides.length === 2 && side === "b" && !region.vertices_by_side?.b) continue;
        zones.push({ id: JSON.stringify([crossing.id, side, region.id]),
          label: `${crossing.label} · ${region.label} (${side.toUpperCase()})`,
          type: "counting_region", polygon: region.vertices_by_side?.[side] ?? region.vertices });
      }
    }
  }
  return zones;
}

export function pointInRegion([x, y]: [number, number], polygon: [number, number][]): boolean {
  let inside = false;
  for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
    const [xi, yi] = polygon[i], [xj, yj] = polygon[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

export function regionClassCounts(
  regions: Zone[], detections: Detection[], imageWidth: number, imageHeight: number,
): Record<string, Record<string, number>> {
  const counts = Object.fromEntries(regions.map((region) => [region.id, {} as Record<string, number>]));
  if (![imageWidth, imageHeight].every(n => Number.isFinite(n) && n > 0)) return counts;
  for (const detection of detections) {
    // Bottom-center acts as the object's ground-contact point.
    const [x1, , x2, y2] = detection.box_xyxy;
    const point: [number, number] = [(x1 + x2) * 0.5 * 1280 / imageWidth, y2 * 720 / imageHeight];
    // Assign once for this camera if edited regions overlap.
    const region = regions.find((item) => pointInRegion(point, item.polygon));
    if (region) counts[region.id][detection.class_name] = (counts[region.id][detection.class_name] ?? 0) + 1;
  }
  return counts;
}
