import type { HistoricalDecisionTarget } from "../components/HistoricalDecisionEvidence";
import { apiErrorMessage } from "../lib/apiClient";
import { lazy, Suspense, useEffect, useMemo, useState } from "react";
import { fetchSignalDecisionHistory, fetchTrafficFlow, fetchTrafficHistory } from "../api";
import { TrafficFlowChart } from "../components/TrafficFlowChart";
import { TrafficHistoryChart } from "../components/TrafficHistoryChart";
import { usePresentation } from "../lib/PresentationContext";
import { WorkspaceVisibility } from "../lib/WorkspaceVisibility";
import { useSerialPolling } from "../lib/useSerialPolling";
import { fetchAnalyticsTelemetry, type AnalyticsTelemetry } from "../lib/analyticsTelemetryApi";
import { csvText, decisionScope, inTime, sampleScope, scopeKey, reliabilitySummary, matchingDecisionSample, indexDecisionSamples, policyKey, policyOptions, flowProfile, flowSourceTimestamp, flowFeature, historicalPage, retainedResponseNotice, selectHistoricalRecords, flowAnalytics, waitTrend, qualifiedRegionAnalytics, visitMetadata, sampledObservationEvidence, type HistoryScope } from "../lib/analyticsHistory";
import type { SignalDecisionEvent, TrafficFlow, TrafficHistory } from "../types";
import "../pages/trafficAnalytics.css";

const MeasurementTools = lazy(() => import("./TrafficAnalyticsPage").then(module => ({ default: module.TrafficAnalyticsPage })));
type Tab = "Traffic" | "Efficiency" | "Intelligence" | "Reliability";
type Data = { key: string; receivedAt: number; history: TrafficHistory | null; flow: TrafficFlow | null; decisions: SignalDecisionEvent[] | null; telemetry: AnalyticsTelemetry | null; errors: string[] };
const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
const localInput = (ms: number) => {
  const d = new Date(ms);
  return new Date(ms - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
};
const scopeLabel = (scope: HistoryScope) => `${scope.junction ?? "Unassigned junction"} · ${scope.source ?? "Unknown source"} · ${scope.provenance} · ${scope.session ? "Session " + scope.session : "Session unknown"}`;
const seconds = (value: unknown) => typeof value === "number" && Number.isFinite(value) && value >= 0 ? (value / 1000).toFixed(2) + " s" : "Unavailable";
function download(name: string, content: string) {
  const url = URL.createObjectURL(new Blob([content], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a"); link.href = url; link.download = name; link.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function WaitChart({ points }: { points: ReturnType<typeof waitTrend> }) {
  if (!points.length) return <p className="small-note">No completed pedestrian waiting-region visits in this interval.</p>;
  const first = points[0].timestamp, last = points[points.length - 1].timestamp;
  const max = Math.max(1, ...points.map(p => p.mean));
  const x = (t: number) => first === last ? 450 : 50 + (t - first) / (last - first) * 810;
  const y = (v: number) => 210 - v / max * 180;
  return <div className="traffic-chart-wrap">
    <svg viewBox="0 0 900 250" className="traffic-history-chart" role="img" aria-label="Mean completed pedestrian wait per minute in seconds">
      <path d="M50 25V210H870" className="traffic-chart-axis" fill="none" />
      {[0, .5, 1].map(r => <g key={r}><line x1="50" x2="870" y1={y(max * r)} y2={y(max * r)} className="traffic-chart-grid" />
        <text x="44" y={y(max * r) + 4} textAnchor="end" className="traffic-chart-label">{(max * r / 1000).toFixed(1)}s</text></g>)}
      {points.map(p => <circle key={p.timestamp} cx={x(p.timestamp)} cy={y(p.mean)} r="4" fill="var(--color-chart-pedestrian)">
        <title>{new Date(p.timestamp).toLocaleString()} · {seconds(p.mean)} · {p.count} samples</title>
      </circle>)}
      {[points[0], ...(points.length > 1 ? [points[points.length - 1]] : [])].map(p => <text key={p.timestamp} x={x(p.timestamp)} y="235" textAnchor="middle" className="traffic-chart-label">{new Date(p.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</text>)}
    </svg>
    <p className="small-note">Each point is the mean of completed waiting-region visits in that minute.</p>
  </div>;
}
export function AnalyticsWorkspace({ target = null, onDecision }: { target?: { id: string; sourceId?: string | null } | null; onDecision?:(record:HistoricalDecisionTarget)=>void }) {
  const { t: translate } = usePresentation();
  const [tab, setTab] = useState<Tab>("Traffic");
  const [tools, setTools] = useState(false);
  const [visitedTools, setVisitedTools] = useState(false);
  const [windowSize, setWindowSize] = useState("15");
  const [from, setFrom] = useState(() => localInput(Date.now() - 3600000));
  const [to, setTo] = useState(() => localInput(Date.now()));
  const [scope, setScope] = useState("");
  const [requestedSource,setRequestedSource] = useState<string|null>(null);
  const [junction, setJunction] = useState<string | null>(null);
  useEffect(() => { if (target) { setJunction(target.id); setScope(""); setStrategy(""); setCategory(""); setProfile(""); setClassFilter(""); setFeature(""); } }, [target]);
  const [category, setCategory] = useState("");
  const [strategy, setStrategy] = useState("");
  const [profile, setProfile] = useState("");
  const [classFilter, setClassFilter] = useState("");
  const [feature, setFeature] = useState("");
  const [decisionPage, setDecisionPage] = useState(0);
  const [eventPage, setEventPage] = useState(0);
  const [data, setData] = useState<Data | null>(null);
  const [telemetrySession, setTelemetrySession] = useState("");
  const querySource = junction && target?.id === junction ? target.sourceId : requestedSource;
  const key = JSON.stringify([windowSize,telemetrySession,querySource]);
  const minutes = windowSize === "custom" ? 0 : Number(windowSize);
  const { runNow } = useSerialPolling(async context => {
    const results = await Promise.allSettled([
      fetchTrafficHistory(minutes, null, context.signal, querySource),
      fetchTrafficFlow(minutes, null, null, null, context.signal, querySource),
      fetchSignalDecisionHistory(2000, context.signal, querySource),
      fetchAnalyticsTelemetry(telemetrySession, context.signal),
    ]);
    if (!context.isCurrent()) return;
    const errors = results.flatMap((r, i) => r.status === "rejected" ? [`${["Occupancy", "Flow", "Controller history", "Controller telemetry"][i]} · ${apiErrorMessage(r.reason,"unavailable")}`] : []);
    setData({ key, receivedAt: Date.now(), history: results[0].status === "fulfilled" ? results[0].value : null,
      flow: results[1].status === "fulfilled" ? results[1].value : null,
      decisions: results[2].status === "fulfilled" ? results[2].value.events : null, telemetry: results[3].status === "fulfilled" ? results[3].value : null, errors });
  }, windowSize === "custom" ? 30000 : 10000, { enabled: !tools, restartKey: key });
  const current = data?.key === key ? data : null;
  const scopes = useMemo(() => {
    const items = new Map<string, { scope: HistoryScope; latest: number }>();
    const add = (s: HistoryScope, time: number) => {
      const k = scopeKey(s), old = items.get(k);
      if (!old || old.latest < time) items.set(k, { scope: s, latest: time });
    };
    current?.history?.points.forEach(p => add(sampleScope(p), p.recorded_at_ms));
    current?.flow?.events.forEach(e => add(sampleScope(e), e.timestamp_ms));
    current?.decisions?.forEach(e => add(decisionScope(e), e.timestamp_ms));
    return [...items].sort((a, b) => b[1].latest - a[1].latest);
  }, [current]);
  const visibleScopes = junction ? scopes.filter(([, value]) => value.scope.junction === junction && (!target?.sourceId || target.id !== junction || value.scope.source === target.sourceId)) : scopes;
  const selected = scope || visibleScopes[0]?.[0] || "";
  useEffect(() => { if (!scope && selected) setScope(selected); }, [scope, selected]);
  useEffect(() => { setEventPage(0); setDecisionPage(0); }, [selected, windowSize, tab, from, to, strategy, profile, classFilter, feature, category]);
  const now = current?.receivedAt ?? Date.now();
  const start = windowSize === "custom" ? new Date(from).getTime() : minutes ? now - minutes * 60000 : 0;
  const end = windowSize === "custom" ? new Date(to).getTime() : now;
  const validRange = Number.isFinite(start) && Number.isFinite(end) && start <= end;
  const { scopedPoints, scopedEvents, scopedDecisions: decisions, points, events, decisions: filteredDecisions } =
    selectHistoricalRecords(current?.history?.points ?? [], current?.flow?.events ?? [], current?.decisions ?? [],
      {scope:selected,start,end,strategy,profile,className:classFilter,feature,decisionCategory:category});
  const frameIndex = useMemo(() => indexDecisionSamples(current?.history?.points ?? []), [current?.history]);
  const categories = [...new Set(decisions.map(e => e.event_type))].sort();
  const strategies = policyOptions([...scopedPoints.map(p => p.strategy), ...scopedEvents.map(e => e.strategy),
    ...decisions.map(e => e.details.strategy), ...(strategy ? [JSON.parse(strategy)] : [])]);
  const profiles = policyOptions([...scopedPoints.map(p => p.signal_profile), ...scopedEvents.map(flowProfile),
    ...decisions.map(e => e.details.signal_profile), ...(profile ? [JSON.parse(profile)] : [])]);
  const classes = [...new Set([...scopedEvents.map(e => e.class_name), ...(classFilter ? [classFilter] : [])])].sort();
  const features = [...new Set([...scopedEvents.map(flowFeature), ...(feature ? [feature] : [])])].sort();
  const featureLabel = (key: string) => { const [kind, id] = JSON.parse(key); return id === null ? "Unknown feature" : kind + ": " + id; };
  const telemetry = current?.telemetry;
  const archive = data?.telemetry?.archive;
  const archivedSessions = (archive?.sessions ?? []).filter(item=>item.session !== data?.telemetry?.current_session);
  const telemetryRows = validRange ? (telemetry?.samples ?? []).filter(s=>inTime(s.timestamp_ms,start,end)) : [];
  const reliability = reliabilitySummary(telemetry?.samples ?? [],telemetry?.interval_ms ?? 0,start,end);
  const reliabilityPairs = reliability.allocatedPairs + reliability.unallocatedPairs;
  const eventRows = historicalPage(events.slice().reverse(), eventPage);
  const visibleDecisions = filteredDecisions.filter(e => tab !== "Reliability" || /incident|recovery|reset|reinitial|fallback|safety|hold/i.test(e.event_type));
  const decisionRows = historicalPage(visibleDecisions.slice().reverse(), decisionPage);
  const { buckets, regionBuckets, vehicles, pedestrians, lineEvents, otherLineEvents, otherEvents, directions } = flowAnalytics(events);
  const lifecycle = qualifiedRegionAnalytics(events,current?.flow?.events ?? []);
  const { waitEvents, waits, visitTrend } = lifecycle;
  const coverage = sampledObservationEvidence(scopedPoints,current?.history?.sample_interval_ms ?? 0);
  const filterKey = JSON.stringify([selected, windowSize, from, to, strategy, profile, classFilter, feature, category]);
  function exportRows() {
    if (tab === "Traffic") download("mesh-traffic-events.csv", csvText(
      ["timestamp_ms", "source_id", "junction_id", "provenance", "session_generation", "source_epoch", "mode_generation", "source_frame_number", "source_timestamp_ms", "strategy", "signal_profile", "event_id", "event_type", "class", "line_id", "region_id", "direction", "dwell_ms", "visit_id", "visit_quality", "qualified_dwell_ms", "censor_reason", "lifecycle_recorded_at_ms", "observation_role"],
      events.slice().reverse().map(e => [e.timestamp_ms, e.source_id, e.intersection_id, e.provenance, e.session_generation, e.source_epoch, e.mode_generation, e.source_frame_number, flowSourceTimestamp(e), e.strategy, JSON.parse(policyKey(flowProfile(e))), e.event_id, e.event_type, e.class_name, e.line_id, e.region_id, e.direction, e.dwell_ms, visitMetadata(e).id, visitMetadata(e).quality, visitMetadata(e).dwell, visitMetadata(e).censorReason,e.lifecycle_recorded_at_ms,e.observation_role])));
    else if (tab === "Efficiency") download("mesh-wait-visits.csv", csvText(
      ["timestamp_ms", "source_id", "junction_id", "provenance", "session_generation", "source_epoch", "mode_generation", "source_frame_number", "source_timestamp_ms", "strategy", "signal_profile", "event_id", "region_id", "visit_id", "visit_quality", "qualified_dwell_ms"],
      waitEvents.slice().reverse().map(e => [e.timestamp_ms, e.source_id, e.intersection_id, e.provenance, e.session_generation, e.source_epoch, e.mode_generation, e.source_frame_number, flowSourceTimestamp(e), e.strategy, JSON.parse(policyKey(flowProfile(e))), e.event_id, e.region_id, visitMetadata(e).id, visitMetadata(e).quality, visitMetadata(e).dwell])));
    else download("mesh-controller-events.csv", csvText(["timestamp_ms", "event_id", "event_type", "details", "scope"],
      visibleDecisions.slice().reverse().map(e => [e.timestamp_ms, e.event_id, e.event_type, JSON.stringify(e.details), scopeKey(decisionScope(e))])));
  }
  function exportTelemetry() {
    if (!telemetry) return;
    download("mesh-controller-telemetry.csv",csvText(["backend_session","timestamp_ms","monotonic_ms","category","strategy","profile","phase","incident_hold","fallback_reason","observation_available","source_id","junction_id","provenance","session_generation","source_epoch","mode_generation","source_timestamp_ms","source_frame_number"],telemetryRows.slice().reverse().map(s=>[telemetry.session,s.timestamp_ms,s.monotonic_ms,s.category,s.strategy,s.profile,s.phase,s.incident_hold==null?null:String(s.incident_hold),s.fallback_reason,String(s.observation_available),s.source_id,s.intersection_id,s.provenance,s.session_generation,s.source_epoch,s.mode_generation,s.source_timestamp_ms,s.source_frame_number])));
  }
  function exportOccupancy() {
    download("mesh-occupancy-samples.csv", csvText(
      ["recorded_at_ms", "source_timestamp_ms", "source_id", "junction_id", "provenance", "session_generation", "source_epoch", "mode_generation", "strategy", "signal_profile", "schema_version", "frame_number", "vehicles", "pedestrians", "vehicles_waiting", "pedestrians_waiting", "pedestrians_crossing", "class_counts", "phase", "decision", "output_kind", "recommended_phase", "recommended_decision"],
      points.slice().reverse().map(p => [p.recorded_at_ms, p.source_timestamp_ms, p.source_id, p.intersection_id, p.provenance, p.session_generation, p.source_epoch, p.mode_generation, p.strategy, p.signal_profile, p.schema_version, p.source_frame_number, p.vehicles, p.pedestrians, p.vehicles_waiting, p.pedestrians_waiting, p.pedestrians_crossing, p.class_counts==null?null:JSON.stringify(p.class_counts), p.phase, p.decision,p.output_kind,p.recommended_phase,p.recommended_decision])));
  }
  return <div className="page-stack">
    <div className="mesh-tool-nav" role="group" aria-label="Analytics views">
      {(["Traffic", "Efficiency", "Intelligence", "Reliability"] as const).map(t => <button type="button" key={t} aria-pressed={!tools && tab === t}
        onClick={() => { setTab(t); setTools(false); }}>{translate(t)}</button>)}
      <button type="button" aria-pressed={tools} onClick={() => { setVisitedTools(true); setTools(!tools); }}>Measurement tools</button>
    </div>
    {!tools && <>
      <section className="panel page-stack">
        <div className="mesh-filter-row">
          <label>Time interval<select value={windowSize} onChange={e => setWindowSize(e.target.value)}>
            <option value="15">Last 15 minutes</option><option value="60">Last hour</option><option value="360">Last 6 hours</option>
            <option value="0">All retained</option><option value="custom">Custom interval</option>
          </select></label>
          {windowSize === "custom" && <><label>From<input type="datetime-local" value={from} onChange={e => setFrom(e.target.value)} /></label>
            <label>To<input type="datetime-local" value={to} onChange={e => setTo(e.target.value)} /></label></>}
          {junction && <p className="small-note">Selected junction: {junction}{target?.id === junction && target.sourceId ? " · Source: " + target.sourceId : ""} <button type="button" onClick={() => { setJunction(null); setScope(""); setRequestedSource(null); setStrategy(""); setCategory(""); setProfile(""); setClassFilter(""); setFeature(""); }}>Show all junctions</button></p>}
          {!junction && requestedSource && <button type="button" onClick={()=>{setRequestedSource(null);setScope("");}}>Discover all retained sources</button>}
          <label>Junction / source / provenance<select value={selected} onChange={e => { setScope(e.target.value); setRequestedSource(e.target.value ? JSON.parse(e.target.value)[1] : null); setStrategy(""); setCategory(""); setProfile(""); setClassFilter(""); setFeature(""); }}>
            {!visibleScopes.length && !selected && <option value="">No attributed records</option>}
            {selected && !visibleScopes.some(([key]) => key === selected) && <option value={selected}>{scopeLabel({junction: JSON.parse(selected)[0], source: JSON.parse(selected)[1], provenance: JSON.parse(selected)[2], session: JSON.parse(selected)[3]})} — no retained records</option>}
            {visibleScopes.map(([k, s]) => <option key={k} value={k}>{scopeLabel(s.scope)}</option>)}
          </select></label>
          {(tab === "Intelligence" || tab === "Reliability") && <>
            <label>Event category<select value={category} onChange={e => setCategory(e.target.value)}><option value="">All recorded events</option>
              {category && !categories.includes(category) && <option value={category}>{category} — no matching records</option>}{categories.map(c => <option key={c} value={c}>{c.replaceAll("_", " ")}</option>)}</select></label>
          </>}
          <label>Strategy<select value={strategy} onChange={e => setStrategy(e.target.value)}><option value="">All strategies</option>
            {strategies.map(s => <option key={s.key} value={s.key}>{s.label}</option>)}</select></label>
          <label>Signal profile<select value={profile} onChange={e=>setProfile(e.target.value)}><option value="">All profiles</option>{profiles.map(p=><option key={p.key} value={p.key}>{p.label}</option>)}</select></label>
          {(tab==="Traffic" || tab==="Efficiency") && <><label>Event class<select value={classFilter} onChange={e=>setClassFilter(e.target.value)}><option value="">All classes</option>{classes.map(c=><option key={c}>{c}</option>)}</select></label><label>Track feature<select value={feature} onChange={e=>setFeature(e.target.value)}><option value="">All lines and regions</option>{features.map(f=><option key={f} value={f}>{featureLabel(f)}</option>)}</select></label></>}
          <button type="button" onClick={() => void runNow()}>Refresh</button>
          <button type="button" onClick={exportRows} disabled={!selected || !validRange || (tab==="Traffic"||tab==="Efficiency"?!current?.flow:!current?.decisions)}>Export filtered CSV</button>
          {tab === "Traffic" && <button type="button" onClick={exportOccupancy} disabled={!current?.history || !selected || !validRange}>Export occupancy CSV</button>}
        </div>
        <p className="small-note">Times use {zone}. Records are bounded to the latest 10,000 occupancy samples, 50,000 flow events and 2,000 controller events. Older records may be outside this view. Sources are kept separate.</p>
        <p className="small-note">Occupancy: {current?.history ? retainedResponseNotice(current.history.points.length,current.history.stored_samples,10000,minutes,current.history) : "Unavailable"}. Flow: {current?.flow ? retainedResponseNotice(current.flow.events.length,current.flow.stored_events,50000,minutes,current.flow) : "Unavailable"}. Decisions: {current?.decisions ? retainedResponseNotice(current.decisions.length,null,2000,0) : "Unavailable"}.</p>
        <p className="small-note">Strategy and signal profile are separate recorded fields. Unknown is not a known policy. The policy filters apply to all scoped records; flow records without a profile match only All profiles or Unknown. Event class and track feature apply only to flow/visits, not whole-frame occupancy; decision category applies only to decisions. Global controller sampling has its own scope below.</p>
        <p className="small-note">Global record capacities remain in force; optional source policies are configured in System settings: occupancy configured cap {current?.history?.max_samples ?? "Unavailable"}, flow configured cap {current?.flow?.max_events ?? "Unavailable"}. Controller telemetry is separated by backend session. Analytics filters change display/export only. Explicit source retention policies can prune metadata during compaction. A busy source can consume the global cap; selected-source requests filter before API limits. Global discovery can still omit older source identities; clear the scope to rediscover available sources. This workspace does not guarantee independent retention.</p>
        <p className="small-note">Matched after local filters: {current?.history ? points.length : "Unavailable"} occupancy samples · {current?.flow ? events.length : "Unavailable"} flow events · {current?.decisions ? visibleDecisions.length : "Unavailable"} controller events. No full observation coverage is implied.</p>
        {!validRange && <p className="error-message">Choose a valid interval.</p>}
        {current?.errors.map(error => <p key={error} className="error-message" role="alert">{error}</p>)}
        {!current && <p role="status">Loading history…</p>}
      </section>
      {tab === "Traffic" && <section className="panel page-stack">
        <h2>Passages and sampled occupancy</h2>
        <div className="metric-grid">
          <div className="metric-card"><span>Vehicle line crossings</span><strong>{current?.flow && selected && validRange ? vehicles : "Unavailable"}</strong></div>
          <div className="metric-card"><span>Pedestrian line crossings</span><strong>{current?.flow && selected && validRange ? pedestrians : "Unavailable"}</strong></div>
          <div className="metric-card"><span>Occupancy samples</span><strong>{current?.history ? points.length : "Unavailable"}</strong></div>
          <div className="metric-card"><span>Observed crossing-region visits</span><strong>{current?.flow && selected && validRange ? lifecycle.crossingVisits : "Unavailable"}</strong><small>Not completed physical traversals</small></div>
        </div>
        <h3>Track-line events per minute</h3>{current?.flow ? <TrafficFlowChart buckets={buckets} /> : <p role="status">Flow endpoint unavailable — no line-event chart.</p>}
        <h3>Track-region events per minute</h3>{current?.flow ? <TrafficFlowChart buckets={regionBuckets} series="regions" /> : <p role="status">Flow endpoint unavailable — no region-event chart.</p>}
        <p className="small-note">Counts represent track-line events within one source, not completed traversals. Multiple lines can count the same track; tracks may be lost or reused. Physical traversal coverage is unavailable. {current?.flow ? `${lineEvents} retained line events, including ${otherLineEvents} outside vehicle/pedestrian series; ${otherEvents} events of other types are present only in the record table and CSV.` : "Flow counts unavailable."}</p>
        <p className="small-note">{current?.history ? <>Retained sampled-frame evidence: {coverage.distinctFrames} distinct exactly attributed frames · {coverage.unknown} samples without complete identity · {coverage.distinctFrames > 1 ? seconds(coverage.spanMs) : "Unavailable"} sampled span. {coverage.validCadence ? coverage.gaps + " observed gaps exceeding twice the configured sampling cadence." : "Cadence unavailable."} {coverage.duplicateSamples} repeated samples · {coverage.adjacentPairs} positive adjacent pairs · {coverage.nonIncreasingPairs} non-increasing pairs. {coverage.validCadence && coverage.adjacentPairs > 0 ? `Within-cadence intervals ${seconds(coverage.withinCadenceMs)}; gap intervals ${seconds(coverage.gapMs)}.` : "Interval support unavailable."} Coverage evidence uses the retained source/session and time interval, independent of strategy/profile filters. Retention and missing observations can introduce gaps; this is not detector uptime or a coverage denominator.</> : "Sampled observation evidence unavailable — occupancy endpoint missing."}</p>
        <h3>Directional track-line events</h3>{current?.flow ? <EventTable headings={["Line ID", "Direction", "Class", "Events"]} rows={directions.map(item => [item.line, item.direction, item.className, String(item.count)])} /> : <p>Directional event records unavailable.</p>}
        <h3>Sampled occupancy</h3>{current?.history ? <TrafficHistoryChart points={points} /> : <p>Occupancy history unavailable.</p>}
        <p className="small-note">Presence samples cannot be added to obtain throughput.</p>
        {current?.history && <PagedTable key={filterKey + ":occupancy"} records={points.slice().reverse()} headings={["Recorded time", "Frame", "Vehicles", "Pedestrians", "Strategy", "Signal profile"]} renderRow={p=>[new Date(p.recorded_at_ms).toLocaleString(),String(p.source_frame_number),String(p.vehicles),String(p.pedestrians),p.strategy ?? "Unknown",p.signal_profile ?? "Unknown"]} />}
        <h3>Retained flow records</h3>
        {current?.flow ? <><PageControl index={eventRows.index} count={eventRows.count} total={events.length} onPage={setEventPage} />
        <EventTable headings={["Time", "Event ID", "Class", "Event", "Scope", "Direction", "Recorded dwell", "Visit ID", "Visit qualification", "Qualified dwell", "Censor reason", "Lifecycle recorded", "Observation role"]} rows={eventRows.rows.map(e =>
          [new Date(e.timestamp_ms).toLocaleString(), e.event_id, e.class_name, e.event_type, featureLabel(flowFeature(e)), e.direction ?? "—", seconds(e.dwell_ms), visitMetadata(e).id ?? "Unknown", visitMetadata(e).quality, seconds(visitMetadata(e).dwell ?? undefined), visitMetadata(e).censorReason ?? "—",e.lifecycle_recorded_at_ms?new Date(e.lifecycle_recorded_at_ms).toLocaleString():"—",e.observation_role??"Current event context"])} /></> : <p>Flow record table unavailable.</p>}
      </section>}
      {tab === "Efficiency" && <section className="panel page-stack">
        <h2>Observed pedestrian waiting-region visits</h2>
        <div className="metric-grid">
          {[["Mean", waits?.mean], ["Median", waits?.p50], ["95th percentile", waits?.p95]].map(([label, value]) =>
            <div className="metric-card" key={String(label)}><span>{label}</span><strong>{seconds(typeof value === "number" ? value : undefined)}</strong></div>)}
          <div className="metric-card"><span>Qualified prototype visits</span><strong>{current?.flow && selected && validRange ? (waits?.count ?? 0) : "Unavailable"}</strong></div>
        </div>
        {current?.flow ? <><WaitChart points={visitTrend} />
        <PagedTable key={filterKey + ":waits"} records={waitEvents.slice().reverse()} headings={["Exit time", "Event ID", "Region", "Frame", "Visit ID", "Dwell"]} renderRow={e=>[new Date(e.timestamp_ms).toLocaleString(),e.event_id,e.region_id ?? "Unknown",String(e.source_frame_number),visitMetadata(e).id ?? "Unknown",seconds(visitMetadata(e).dwell ?? undefined)]} /></> : <p>Waiting-visit evidence unavailable — flow endpoint missing.</p>}
        <p className="small-note">Only explicitly observed entry/exit visits without detected gaps or region geometry changes contribute. Recorded dwell is region presence, not proof of stationary waiting.  {current?.flow ? <>Across the filtered flow records: {lifecycle.leftCensoredEntries} left-censored entries · {lifecycle.additionalRetainedEntries} additional entries for the same retained track/region · {lifecycle.blockedQualifiedExits} otherwise-qualified exits blocked by conflicting retained terminal evidence · {lifecycle.censorRecords} distinct censor records · {lifecycle.censoredExits} censored exits · {lifecycle.unknownExits} unknown exits · {lifecycle.ambiguousExits} ambiguous visits · {lifecycle.unresolvedEntries} unmatched retained entries. Software retirement censors retain the last observed timestamp; their lifecycle-recorded time is separate and is not a new camera frame. Unmatched entries may reflect retention, process termination or an ongoing visit, not proven losses.</> : "Lifecycle counts unavailable."} Physical traversal, vehicle delay and continuous observation coverage remain unavailable.</p>
      </section>}
      {(tab === "Intelligence" || tab === "Reliability") && <section className="panel page-stack">
        <h2>{tab === "Intelligence" ? "Controller decision records" : "Recorded safety and recovery events"}</h2>
        <p className="small-note">Controller history records prototype events. Unattributed records appear under Unknown source. Availability and physical execution are unverified.</p>
        {tab === "Reliability" && <section className="page-stack"><h3>Controller sampling — {telemetrySession ? "archived backend session" : "current backend session"}</h3><label>Backend session<select value={telemetrySession} onChange={e=>setTelemetrySession(e.target.value)}><option value="">Current backend session</option>{telemetrySession && !archivedSessions.some(item=>item.session===telemetrySession) && <option value={telemetrySession}>{telemetrySession} — session not listed</option>}{archivedSessions.map(item=><option key={item.session} value={item.session}>{new Date(item.newest_timestamp_ms).toLocaleString()} · {item.session.slice(0,8)} · {item.retained_samples} samples</option>)}</select></label><p className="small-note">Global simulation-controller telemetry, independent of the junction/source, event, strategy and profile filters above; only the selected session and time interval apply. Not hardware uptime. Durations are estimates between adjacent same-state samples; transitions and gaps are excluded. Monotonic clocks are never joined across sessions.</p><p className="small-note">{telemetry?.archive?.available ? "Durable metadata archive: " + telemetry.archive.retained_samples + " / " + telemetry.archive.capacity + " samples, " + telemetry.archive.retained_session_count + " retained sessions." : "Durable archive unavailable or not supported by backend."} {telemetry?.archive?.write_failures_current_session ? "Current backend session archive write failures: " + telemetry.archive.write_failures_current_session + "." : ""} {telemetry?.retained_samples !== undefined && telemetry.retained_samples > telemetry.samples.length ? "Response limited to " + telemetry.samples.length + " of " + telemetry.retained_samples + " retained session samples." : ""} {telemetrySession && !telemetryRows.length ? "No samples in this interval; select All retained or a different time interval." : ""}</p>
          <div className="metric-grid">{Object.entries(reliability.durations).map(([label,value])=><div className="metric-card" key={label}><span>{label.replaceAll("_"," ")}</span><strong>{reliability.allocatedPairs>0?seconds(value):"Unavailable"}</strong></div>)}<div className="metric-card"><span>Unallocated intervals</span><strong>{reliabilityPairs>0?seconds(reliability.unallocated):"Unavailable"}</strong></div><div className="metric-card"><span>Observed fallback recoveries</span><strong>{reliabilityPairs>0?reliability.recoveryTransitions:"Unavailable"}</strong></div></div><p>{telemetryRows.length} sampled records · {telemetry?.session ?? "Session unavailable"}. {reliability.allocatedPairs} allocated intervals ({reliability.allocatedPairs ? seconds(reliability.allocatedMs) : "unavailable"}) · {reliability.unallocatedPairs} unallocated intervals · {reliability.invalidPairs} invalid monotonic intervals. The denominator is retained in-window adjacent samples only, not elapsed system uptime.</p><p>Observed fallback entries: {reliabilityPairs>0?reliability.faultTransitions:"Unavailable"}. Global fallback transitions: {reliability.sourceQualifiedTransitions} same qualified observation scope · {reliability.unattributedTransitions} missing observation attribution · {reliability.crossScopeTransitions} changed observation scope. A global transition does not establish recovery of an individual camera. No availability percentage is inferred outside sampled intervals.</p><button disabled={!telemetryRows.length} onClick={exportTelemetry}>Export controller samples CSV</button><PagedTable key={JSON.stringify([windowSize,from,to,telemetry?.session])} records={telemetryRows.slice().reverse()} headings={["Time", "State", "Strategy", "Profile", "Fallback reason", "Observation source", "Junction", "Provenance"]} renderRow={s=>[new Date(s.timestamp_ms).toLocaleString(),s.category,s.strategy ?? "Unknown",s.profile ?? "Unknown",s.fallback_reason ?? "—",s.observation_available?s.source_id ?? "Unknown":"Unavailable",s.observation_available?s.intersection_id ?? "Unknown":"Unavailable",s.observation_available?s.provenance ?? "Unknown":"Unavailable"]} /></section>}
        {current?.decisions && <PageControl index={decisionRows.index} count={decisionRows.count} total={visibleDecisions.length} onPage={setDecisionPage} />}
        {decisionRows.rows.map((event, i) => <details className="mesh-history-event" key={event.event_id ?? (event.timestamp_ms + ":" + event.event_type + ":" + i)}>
            <summary>{new Date(event.timestamp_ms).toLocaleString()} · {event.event_type.replaceAll("_", " ")}</summary>
            <p>Recorded outcome: {typeof event.details.outcome==="string"?event.details.outcome:"Unavailable / not recorded"} · Physical execution: unavailable.</p>
            {(() => { const sample=matchingDecisionSample(event,frameIndex);return sample?<p>Exact attributed occupancy frame {sample.source_frame_number}: {sample.vehicles} vehicles · {sample.pedestrians} pedestrians · {sample.output_kind??"output kind unknown"}</p>:<p>No matching retained source/session/frame sample.</p>; })()}
            {onDecision&&<button type="button" onClick={()=>onDecision({event:structuredClone(event),sample:structuredClone(matchingDecisionSample(event,frameIndex)??null)})}>Inspect this exact decision in Intelligence</button>}
            <pre>{JSON.stringify(event.details, null, 2)}</pre>
          </details>)}
        {!visibleDecisions.length && <p>{current?.decisions ? "No matching controller records." : "Controller history endpoint unavailable."}</p>}
      </section>}
    </>}
    {visitedTools && <WorkspaceVisibility active={tools}><Suspense fallback={<p role="status">Loading measurement tools…</p>}><MeasurementTools /></Suspense></WorkspaceVisibility>}
  </div>;
}
function PageControl({index,count,total,onPage}: {index:number;count:number;total:number;onPage:(page:number)=>void}) {
  return <div className="button-row"><button disabled={index===0} onClick={()=>onPage(index-1)}>Previous</button><span>{index+1} / {count} · {total} matching records</span><button disabled={index+1>=count} onClick={()=>onPage(index+1)}>Next</button></div>;
}
function PagedTable<T>({records,headings,renderRow}: {records:T[];headings:string[];renderRow:(record:T)=>string[]}) {
  const [page,setPage]=useState(0);
  const result=historicalPage(records,page);
  return <><PageControl index={result.index} count={result.count} total={records.length} onPage={setPage} /><EventTable headings={headings} rows={result.rows.map(renderRow)} /></>;
}
function EventTable({ headings, rows }: { headings: string[]; rows: string[][] }) {
  if (!rows.length) return <p className="small-note">No matching events.</p>;
  return <div className="traffic-event-table-wrap"><table className="traffic-event-table">
    <thead><tr>{headings.map(h => <th key={h}>{h}</th>)}</tr></thead>
    <tbody>{rows.map((row, i) => <tr key={i}>{row.map((v, j) => <td key={j}>{v}</td>)}</tr>)}</tbody>
  </table></div>;
}
