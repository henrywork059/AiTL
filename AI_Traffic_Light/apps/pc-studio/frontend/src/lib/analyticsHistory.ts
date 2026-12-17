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

// A backend session is not a camera session. Only complete observation scope
// metadata supports a source-qualified reliability transition.
function telemetryObservationScope(sample: ControllerTelemetrySample): string | null {
  const valid = (v: unknown) => typeof v === "number" && Number.isSafeInteger(v) && v >= 0;
  const provenance = sample.provenance;
  if (!sample.observation_available || !sample.source_id || !sample.intersection_id ||
      !["simulation","esp32_stream","external_upload"].includes(provenance ?? "") ||
      !valid(sample.session_generation) || !valid(sample.mode_generation) ||
      !(valid(sample.source_epoch) || (sample.source_epoch === null && provenance !== "esp32_stream"))) return null;
  return JSON.stringify([sample.source_id,sample.intersection_id,provenance,sample.session_generation,sample.source_epoch,sample.mode_generation]);
}

/** Only adjacent, same-state samples within twice the cadence contribute an estimate.
 * Transitions, pauses, mode/profile changes and gaps remain unallocated. */
export function reliabilitySummary(samples: ControllerTelemetrySample[], intervalMs: number, start: number, end: number) {
  const durations = { unavailable: 0, fixed: 0, test: 0, fallback: 0, adaptive_fresh: 0 };
  let unallocated = 0, recoveryTransitions = 0, faultTransitions = 0, allocatedPairs = 0, unallocatedPairs = 0, invalidPairs = 0;
  let sourceQualifiedTransitions = 0, unattributedTransitions = 0, crossScopeTransitions = 0;
  for (let i = 1; i < samples.length; i++) {
    const a = samples[i-1], b = samples[i];
    const dt = b.monotonic_ms - a.monotonic_ms, wall = b.timestamp_ms - a.timestamp_ms;
    if (!inTime(a.timestamp_ms,start,end) || !inTime(b.timestamp_ms,start,end)) continue;
    if (!Number.isFinite(dt) || dt <= 0) { invalidPairs++; continue; }
    const contiguous = Number.isFinite(intervalMs) && intervalMs > 0 && dt <= intervalMs * 2 && wall > 0 && Math.abs(dt-wall) <= 250;
    const samePolicy = a.strategy === b.strategy && a.profile === b.profile;
    const aScope = telemetryObservationScope(a), bScope = telemetryObservationScope(b);
    const sameObservationScope = !a.observation_available && !b.observation_available ||
      aScope !== null && aScope === bScope;
    if (contiguous && samePolicy && sameObservationScope && a.category === b.category && Object.prototype.hasOwnProperty.call(durations,a.category)) {
      durations[a.category] += dt; allocatedPairs++;
    } else {
      unallocated += dt; unallocatedPairs++;
      if (contiguous && samePolicy &&
          ((a.category === "fallback" && b.category === "adaptive_fresh") ||
           (a.category === "adaptive_fresh" && b.category === "fallback"))) {
        if (b.category === "adaptive_fresh") recoveryTransitions++; else faultTransitions++;
        if (aScope === null || bScope === null) unattributedTransitions++;
        else if (aScope !== bScope) crossScopeTransitions++;
        else sourceQualifiedTransitions++;
      }
    }
  }
  const allocatedMs = Object.values(durations).reduce((sum, value) => sum + value, 0);
  return {durations, allocatedMs, unallocated, allocatedPairs, unallocatedPairs, invalidPairs, recoveryTransitions, faultTransitions, sourceQualifiedTransitions, unattributedTransitions, crossScopeTransitions};
}
/** An exact join needs a fully recorded observation identity, not a nearby timestamp.
 * Simulation/external frames may explicitly have no camera epoch; physical sessions may not. */
function exactFrameKey(v: Record<string, unknown>): string | null {
  const validInt = (value: unknown) => typeof value === "number" && Number.isSafeInteger(value) && value >= 0;
  if (typeof v.source_id !== "string" || !v.source_id || typeof v.intersection_id !== "string" || !v.intersection_id ||
      typeof v.provenance !== "string" || !["simulation", "esp32_stream", "external_upload"].includes(v.provenance) ||
      !validInt(v.session_generation) || !validInt(v.mode_generation) ||
      !(validInt(v.source_epoch) || (v.source_epoch === null && ["simulation", "external_upload"].includes(v.provenance))) ||
      !validInt(v.source_timestamp_ms) || !validInt(v.source_frame_number)) return null;
  return JSON.stringify([v.source_id, v.intersection_id, v.provenance, v.session_generation, v.source_epoch,
    v.mode_generation, v.source_timestamp_ms, v.source_frame_number]);
}
/** Multiple retained matches are ambiguous and are intentionally not joined. */
export function indexDecisionSamples(points: TrafficHistoryPoint[]) {
  const index = new Map<string, TrafficHistoryPoint | null>();
  for (const point of points) {
    const key = exactFrameKey(point);
    if (key !== null) index.set(key, index.has(key) ? null : point);
  }
  return index;
}
export function matchingDecisionSample(event: SignalDecisionEvent, points: TrafficHistoryPoint[] | ReadonlyMap<string, TrafficHistoryPoint | null>) {
  const key = exactFrameKey(event.details);
  if (key === null) return null;
  return (Array.isArray(points) ? indexDecisionSamples(points) : points).get(key) ?? null;
}
export function uniqueEventRecords<T extends {event_id?: string}>(records: T[]): T[] {
  const seen = new Set<string>();
  return records.filter(record => { if (!record.event_id) return true; if (seen.has(record.event_id)) return false; seen.add(record.event_id); return true; });
}

/** Empty selector means all; the encoded null option selects unrecorded metadata explicitly. */
export function policyKey(value: unknown): string {
  return JSON.stringify(typeof value === "string" && value.length > 0 ? value : null);
}
export function policyOptions(values: unknown[]) {
  return [...new Set(values.map(policyKey))].sort().map(key => ({
    key, label: (JSON.parse(key) as string | null) ?? "Unknown / not recorded",
  }));
}
export function policyMatches(value: unknown, selection: string): boolean {
  return !selection || policyKey(value) === selection;
}
export function flowProfile(event: TrafficFlowEvent): unknown {
  // Additive field only, if present on a recorded event. Never join or infer policy from another frame.
  return (event as TrafficFlowEvent & { signal_profile?: unknown }).signal_profile;
}
export function flowSourceTimestamp(event: TrafficFlowEvent): number | null {
  const value = (event as TrafficFlowEvent & { source_timestamp_ms?: unknown }).source_timestamp_ms;
  return typeof value === "number" && Number.isSafeInteger(value) && value >= 0 ? value : null;
}
export function flowFeature(event: TrafficFlowEvent): string {
  return JSON.stringify(event.line_id ? ["line", event.line_id] : event.region_id ? ["region", event.region_id] : ["unknown", null]);
}
export function historicalPage<T>(records: T[], page: number, pageSize = 100) {
  const count = Math.max(1, Math.ceil(records.length / pageSize));
  const index = Math.max(0, Math.min(page, count - 1));
  return { count, index, rows: records.slice(index * pageSize, (index + 1) * pageSize) };
}
export function retainedResponseNotice(returned: number, stored: number | null, cap: number, minutes: number, response?: unknown) {
  const scope = (response as {source_scope?: {retained_count?: number; matched_before_limit?: number; returned_count?: number}} | null)?.source_scope;
  const retained = scope?.retained_count, matched = scope?.matched_before_limit;
  if (typeof retained === "number" && Number.isSafeInteger(retained) && typeof matched === "number" &&
      Number.isSafeInteger(matched) && retained >= matched && matched >= returned && scope?.returned_count === returned) {
    return `${returned} returned / ${retained} retained; ${matched} matched before limit; request cap ${cap}` +
      (matched > returned ? ` — query truncated: ${matched - returned} matching records omitted` : " — no query-limit omissions reported") +
      (retained > matched ? ` — ${retained - matched} retained records outside server query` : "");
  }
  return `${returned} returned${stored === null ? "" : " / " + stored + " retained"}; request cap ${cap}` +
    (returned >= cap ? " — cap reached; older matching records may be omitted" : "") +
    (stored !== null && stored > returned && minutes > 0 ? " — time window and/or cap excludes retained records" : "") +
    (stored !== null && stored > returned && minutes === 0 ? " — " + (stored - returned) + " retained records omitted" : "");
}

export type HistoricalFilters = { scope: string; start: number; end: number; strategy: string; profile: string;
  className: string; feature: string; decisionCategory: string };
/** All consumers use one retained, explicitly filtered set. No cross-source or nearest-time policy fill. */
export function selectHistoricalRecords(history: TrafficHistoryPoint[], flow: TrafficFlowEvent[], decisionHistory: SignalDecisionEvent[], filters: HistoricalFilters) {
  const {scope, start, end, strategy, profile, className, feature, decisionCategory} = filters;
  const valid = Number.isFinite(start) && Number.isFinite(end) && start <= end;
  const scopedPoints = valid ? historyPoints(history, scope, start, end) : [];
  const scopedEvents = valid ? uniqueEventRecords(flow.filter(e => scopeKey(sampleScope(e)) === scope)).filter(e => inTime(e.timestamp_ms,start,end)) : [];
  const scopedDecisions = valid ? uniqueEventRecords(decisionHistory.filter(e => scopeKey(decisionScope(e)) === scope)).filter(e => inTime(e.timestamp_ms,start,end)) : [];
  return { scopedPoints, scopedEvents, scopedDecisions,
    points: scopedPoints.filter(p => policyMatches(p.strategy,strategy) && policyMatches(p.signal_profile,profile)),
    events: scopedEvents.filter(e => policyMatches(e.strategy,strategy) && policyMatches(flowProfile(e),profile) &&
      (!className || e.class_name === className) && (!feature || flowFeature(e) === feature)),
    decisions: scopedDecisions.filter(e => policyMatches(e.details.strategy,strategy) && policyMatches(e.details.signal_profile,profile) &&
      (!decisionCategory || e.event_type === decisionCategory)) };
}
export function flowAnalytics(events: TrafficFlowEvent[]) {
  const lineEvents = events.filter(e => e.event_type === "line_crossing");
  const regionEvents = events.filter(e => e.event_type === "region_entry" || e.event_type === "region_exit");
  const buckets = passageBuckets(lineEvents), regionBuckets = passageBuckets(regionEvents);
  const vehicles = buckets.reduce((sum,b) => sum + b.vehicles,0), pedestrians = buckets.reduce((sum,b) => sum + b.pedestrians,0);
  const waitEvents = regionEvents.filter(e => completedWaits([e]).length > 0);
  return {buckets, regionBuckets, vehicles, pedestrians, lineEvents: lineEvents.length,
    otherLineEvents: lineEvents.length - vehicles - pedestrians, otherEvents: events.length - lineEvents.length - regionEvents.length,
    waitEvents, waits: waitSummary(completedWaits(waitEvents)), waitTrend: waitTrend(waitEvents), directions: directionalPassages(lineEvents)};
}

type VisitFields = { visit_id?: unknown; visit_quality?: unknown; qualified_dwell_ms?: unknown; censor_reason?: unknown };
export function visitMetadata(event: TrafficFlowEvent) {
  const v = event as TrafficFlowEvent & VisitFields;
  return {
    id: typeof v.visit_id === "string" && v.visit_id ? v.visit_id : null,
    quality: typeof v.visit_quality === "string" ? v.visit_quality : "unknown",
    dwell: typeof v.qualified_dwell_ms === "number" && Number.isFinite(v.qualified_dwell_ms) && v.qualified_dwell_ms >= 0 ? v.qualified_dwell_ms : null,
    censorReason: typeof v.censor_reason === "string" ? v.censor_reason : null,
  };
}

/** Prototype region visits, not unique journeys or confirmed physical traversal. */
export function qualifiedRegionAnalytics(events: TrafficFlowEvent[], retainedContext = events) {
  // A filter must not hide conflicting terminal evidence still present in the retained response.
  const keyFor = (e: TrafficFlowEvent) => {
    const id = visitMetadata(e).id;
    return id ? JSON.stringify([scopeKey(sampleScope(e)), id]) : null;
  };
  const contextCensors = new Set<string>(), contextExits = new Map<string, number>();
  for (const event of retainedContext) {
    const key = keyFor(event);
    if (!key) continue;
    if (event.event_type === "region_censor") contextCensors.add(key);
    if (event.event_type === "region_exit") contextExits.set(key, (contextExits.get(key) ?? 0) + 1);
  }
  const entryGroups = new Map<string, Set<string>>();
  let leftCensoredEntries = 0;
  const entries = new Set<string>(), terminal = new Set<string>(), censors = new Set<string>();
  const exits = new Map<string, TrafficFlowEvent | null>();
  let unknownExits = 0, censoredExits = 0;
  for (const event of events) {
    const meta = visitMetadata(event);
    const key = meta.id ? JSON.stringify([scopeKey(sampleScope(event)), meta.id]) : null;
    if (event.event_type === "region_entry" && key && !entries.has(key)) {
      entries.add(key);
      if (meta.quality === "left_censored") leftCensoredEntries++;
      if (event.track_id && event.region_id) {
        const groupKey = JSON.stringify([scopeKey(sampleScope(event)), event.track_id, event.region_id]);
        const group = entryGroups.get(groupKey) ?? new Set<string>();
        group.add(key); entryGroups.set(groupKey, group);
      }
    }
    if (event.event_type === "region_censor" && key) { terminal.add(key); censors.add(key); }
    if (event.event_type !== "region_exit") continue;
    if (key) terminal.add(key);
    if (meta.quality === "left_censored" || meta.quality === "tracking_gap") { censoredExits++; continue; }
    if (meta.quality !== "observed_entry_exit" || meta.dwell === null || !key) { unknownExits++; continue; }
    exits.set(key, exits.has(key) ? null : event);
  }
  const completed = [...exits.entries()].flatMap(([key,event]) =>
    event && !contextCensors.has(key) && contextExits.get(key) === 1 ? [event] : []);
  const blockedQualifiedExits = [...exits.entries()].filter(([key,event]) =>
    event !== null && (contextCensors.has(key) || contextExits.get(key) !== 1)).length;
  const additionalRetainedEntries = [...entryGroups.values()].reduce((n,group) => n + Math.max(0,group.size - 1),0);
  const waitEvents = completed.filter(e => e.class_name === "person" && e.region_type === "pedestrian_waiting");
  const waitValues = waitEvents.map(e => visitMetadata(e).dwell!);
  return {completed, waitEvents, waits: waitSummary(waitValues),
    visitTrend: waitTrend(waitEvents.map(e => ({...e,dwell_ms:visitMetadata(e).dwell!}))),
    crossingVisits: completed.filter(e => e.region_type === "crossing").length,
    censorRecords: censors.size, unknownExits, censoredExits, leftCensoredEntries, additionalRetainedEntries, blockedQualifiedExits,
    unresolvedEntries: [...entries].filter(key => !terminal.has(key)).length,
    ambiguousExits: [...exits.values()].filter(event => event === null).length};
}

/** Coverage evidence is restricted to distinct retained, exactly attributed sampled frames.
 * The elapsed span and cadence gaps are not continuous detection coverage or uptime. */
export function sampledObservationEvidence(points: TrafficHistoryPoint[], intervalMs: number) {
  const groups = new Map<string, Map<string, number>>();
  let unknown = 0;
  for (const point of points) {
    const key = exactFrameKey(point);
    if (key === null) { unknown++; continue; }
    const scope = scopeKey(sampleScope(point)), group = groups.get(scope) ?? new Map<string, number>();
    group.set(key,point.source_timestamp_ms); groups.set(scope,group);
  }
  let distinctFrames = 0, adjacentPairs = 0, gaps = 0, withinCadenceMs = 0, spanMs = 0, gapMs = 0, nonIncreasingPairs = 0;
  const validCadence = Number.isFinite(intervalMs) && intervalMs > 0;
  for (const group of groups.values()) {
    const stamps = [...group.values()];
    distinctFrames += stamps.length;
    spanMs += stamps.length > 1 ? stamps.reduce((max,v)=>Math.max(max,v),stamps[0]) - stamps.reduce((min,v)=>Math.min(min,v),stamps[0]) : 0;
    if (!validCadence) continue;
    for (let i=1; i<stamps.length; i++) {
      const dt = stamps[i]-stamps[i-1];
      if (dt <= 0) { nonIncreasingPairs++; continue; }
      adjacentPairs++;
      if (dt <= 2*intervalMs) withinCadenceMs += dt;
      else { gaps++; gapMs += dt; }
    }
  }
  return {distinctFrames, unknown, duplicateSamples: points.length - unknown - distinctFrames, spanMs, adjacentPairs, gaps, withinCadenceMs, gapMs, nonIncreasingPairs, validCadence};
}
