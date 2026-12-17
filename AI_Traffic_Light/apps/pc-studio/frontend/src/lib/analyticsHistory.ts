import type { ControllerTelemetrySample, SignalDecisionEvent, TrafficFlowEvent, TrafficHistoryPoint } from "../types";

export type HistoryScope = { source: string | null; junction: string | null; provenance: string; session: string | null };
export function scopeKey(scope: HistoryScope) { return JSON.stringify([scope.junction, scope.source, scope.provenance, scope.session]); }
export function sampleScope(item: { source_id?: string | null; intersection_id?: string | null; provenance?: string;
  session_generation?: number | null; source_epoch?: number | null; mode_generation?: number | null }): HistoryScope {
  const generations = [item.session_generation ?? null, item.source_epoch ?? null, item.mode_generation ?? null];
  return { source: item.source_id || null, junction: item.intersection_id || null, provenance: item.provenance || "unknown",
    session: generations.some(v => v !== null) ? JSON.stringify(generations) : null };
}
export function decisionScope(event: SignalDecisionEvent): HistoryScope {
  const d = event.details;
  const string = (value: unknown) => typeof value === "string" && value ? value : null;
  const generation = (value: unknown) => typeof value === "number" && Number.isSafeInteger(value) && value >= 0 ? value : null;
  return sampleScope({ source_id: string(d.source_id), intersection_id: string(d.intersection_id),
    provenance: string(d.provenance) ?? "unknown", session_generation: generation(d.session_generation),
    source_epoch: generation(d.source_epoch), mode_generation: generation(d.mode_generation) });
}
export function inTime(timestamp: number, start: number, end: number) {
  return Number.isFinite(timestamp) && timestamp >= start && timestamp <= end;
}
export function completedWaits(events: TrafficFlowEvent[]): number[] {
  return events.filter(e => e.event_type === "region_exit" && e.region_type === "pedestrian_waiting" &&
    e.class_name === "person" && typeof e.dwell_ms === "number" && Number.isFinite(e.dwell_ms) && e.dwell_ms >= 0)
    .map(e => e.dwell_ms!);
}
export function waitSummary(values: number[]): { count: number; mean: number; p50: number; p95: number } | null {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const percentile = (p: number) => sorted[Math.max(0, Math.ceil(p * sorted.length) - 1)];
  return { count: values.length, mean: values.reduce((a, b) => a + b, 0) / values.length,
    p50: percentile(.5), p95: percentile(.95) };
}
export function waitTrend(events: TrafficFlowEvent[]): { timestamp: number; mean: number; count: number }[] {
  const bins = new Map<number, number[]>();
  for (const event of events) {
    const values = completedWaits([event]);
    if (!values.length) continue;
    const minute = Math.floor(event.timestamp_ms / 60000) * 60000;
    const bin = bins.get(minute) ?? []; bin.push(values[0]); bins.set(minute, bin);
  }
  return [...bins].sort(([a], [b]) => a - b).map(([timestamp, values]) => ({
    timestamp, count: values.length, mean: values.reduce((a, b) => a + b, 0) / values.length,
  }));
}
export function passageBuckets(events: TrafficFlowEvent[]) {
  const bins = new Map<number, { bucket_start_ms: number; line_crossings: number; vehicles: number; pedestrians: number; region_entries: number; region_exits: number }>();
  const vehicles = new Set(["car", "bus", "truck", "motorcycle", "bicycle"]);
  for (const e of events) {
    const minute = Math.floor(e.timestamp_ms / 60000) * 60000;
    const bin = bins.get(minute) ?? { bucket_start_ms: minute, line_crossings: 0, vehicles: 0, pedestrians: 0, region_entries: 0, region_exits: 0 };
    if (e.event_type === "line_crossing") {
      bin.line_crossings++;
      if (e.class_name === "person") bin.pedestrians++;
      else if (vehicles.has(e.class_name)) bin.vehicles++;
    } else if (e.event_type === "region_entry") bin.region_entries++;
    else if (e.event_type === "region_exit") bin.region_exits++;
    bins.set(minute, bin);
  }
  return [...bins.values()].sort((a, b) => a.bucket_start_ms - b.bucket_start_ms);
}
export function historyPoints(points: TrafficHistoryPoint[], scope: string, start: number, end: number) {
  return points.filter(p => scopeKey(sampleScope(p)) === scope && inTime(p.recorded_at_ms, start, end));
}
export function csvText(headers: string[], rows: (string | number | null | undefined)[][]): string {
  const escape = (value: string | number | null | undefined) => {
    let text = value == null ? "" : String(value);
    if (typeof value === "string" && /^[=+\-@\t\r]/.test(text)) text = "'" + text;
    return '"' + text.replaceAll('"', '""') + '"';
  };
  return [headers, ...rows].map(row => row.map(escape).join(",")).join("\r\n");
}

// Track-line events are not unique journeys. Do not infer missing direction.
export function directionalPassages(events: TrafficFlowEvent[]) {
  const groups = new Map<string, { line: string; direction: string; className: string; count: number }>();
  for (const event of events) {
    if (event.event_type !== "line_crossing") continue;
    const line = event.line_id || "Unknown line", direction = event.direction || "Unknown direction";
    const key = JSON.stringify([line, direction, event.class_name]);
    const item = groups.get(key) ?? { line, direction, className: event.class_name, count: 0 };
    item.count++; groups.set(key, item);
  }
  return [...groups.values()].sort((a,b) => a.line.localeCompare(b.line) || a.direction.localeCompare(b.direction) || a.className.localeCompare(b.className));
}

/** Only adjacent, same-state samples within twice the cadence contribute an estimate.
 * Transitions, pauses, mode/profile changes and gaps remain unallocated. */
export function reliabilitySummary(samples: ControllerTelemetrySample[], intervalMs: number, start: number, end: number) {
  const durations = { unavailable: 0, fixed: 0, test: 0, fallback: 0, adaptive_fresh: 0 };
  let unallocated = 0, recoveryTransitions = 0, faultTransitions = 0;
  for (let i = 1; i < samples.length; i++) {
    const a = samples[i-1], b = samples[i];
    const dt = b.monotonic_ms - a.monotonic_ms, wall = b.timestamp_ms - a.timestamp_ms;
    if (!inTime(a.timestamp_ms,start,end) || !inTime(b.timestamp_ms,start,end) || !Number.isFinite(dt) || dt <= 0) continue;
    const contiguous = dt <= intervalMs * 2 && wall > 0 && Math.abs(dt-wall) <= 250;
    const samePolicy = a.strategy === b.strategy && a.profile === b.profile;
    if (contiguous && samePolicy && a.category === b.category && Object.prototype.hasOwnProperty.call(durations,a.category)) durations[a.category] += dt;
    else {
      unallocated += dt;
      if (contiguous && samePolicy && a.category === "fallback" && b.category === "adaptive_fresh") recoveryTransitions++;
      if (contiguous && samePolicy && a.category === "adaptive_fresh" && b.category === "fallback") faultTransitions++;
    }
  }
  return {durations, unallocated, recoveryTransitions, faultTransitions};
}
export function matchingDecisionSample(event: SignalDecisionEvent, points: TrafficHistoryPoint[]) {
  const scope = decisionScope(event), d = event.details;
  if (!scope.source || !scope.junction || scope.provenance === "unknown" || !scope.session || !Number.isSafeInteger(d.session_generation) || !Number.isSafeInteger(d.mode_generation) || !Number.isFinite(d.source_timestamp_ms) || !Number.isFinite(d.source_frame_number)) return null;
  return points.find(p => scopeKey(sampleScope(p)) === scopeKey(scope) && p.source_timestamp_ms === d.source_timestamp_ms && p.source_frame_number === d.source_frame_number) ?? null;
}
export function uniqueEventRecords<T extends {event_id?: string}>(records: T[]): T[] {
  const seen = new Set<string>();
  return records.filter(record => { if (!record.event_id) return true; if (seen.has(record.event_id)) return false; seen.add(record.event_id); return true; });
}
