import { lazy, Suspense, useEffect, useMemo, useState } from "react";
import { fetchSignalDecisionHistory, fetchTrafficFlow, fetchTrafficHistory, fetchControllerTelemetry } from "../api";
import { TrafficFlowChart } from "../components/TrafficFlowChart";
import { TrafficHistoryChart } from "../components/TrafficHistoryChart";
import { usePresentation } from "../lib/PresentationContext";
import { WorkspaceVisibility } from "../lib/WorkspaceVisibility";
import { useSerialPolling } from "../lib/useSerialPolling";
import { completedWaits, csvText, decisionScope, directionalPassages, historyPoints, inTime, passageBuckets, sampleScope, scopeKey, reliabilitySummary, matchingDecisionSample, uniqueEventRecords, waitSummary, waitTrend, type HistoryScope } from "../lib/analyticsHistory";
import type { ControllerTelemetry, SignalDecisionEvent, TrafficFlow, TrafficHistory } from "../types";
import "../pages/trafficAnalytics.css";

const MeasurementTools = lazy(() => import("./TrafficAnalyticsPage").then(module => ({ default: module.TrafficAnalyticsPage })));
type Tab = "Traffic" | "Efficiency" | "Intelligence" | "Reliability";
type Data = { key: string; history: TrafficHistory | null; flow: TrafficFlow | null; decisions: SignalDecisionEvent[] | null; telemetry: ControllerTelemetry | null; errors: string[] };
const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
const localInput = (ms: number) => {
  const d = new Date(ms);
  return new Date(ms - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
};
const scopeLabel = (scope: HistoryScope) => `${scope.junction ?? "Unassigned junction"} · ${scope.source ?? "Unknown source"} · ${scope.provenance} · ${scope.session ? "Session " + scope.session : "Session unknown"}`;
const seconds = (value: number | undefined) => value === undefined ? "Unavailable" : (value / 1000).toFixed(2) + " s";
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
export function AnalyticsWorkspace({ target = null }: { target?: { id: string; sourceId?: string | null } | null }) {
  const { t: translate } = usePresentation();
  const [tab, setTab] = useState<Tab>("Traffic");
  const [tools, setTools] = useState(false);
  const [visitedTools, setVisitedTools] = useState(false);
  const [windowSize, setWindowSize] = useState("15");
  const [from, setFrom] = useState(() => localInput(Date.now() - 3600000));
  const [to, setTo] = useState(() => localInput(Date.now()));
  const [scope, setScope] = useState("");
  const [junction, setJunction] = useState<string | null>(null);
  useEffect(() => { if (target) { setJunction(target.id); setScope(""); setStrategy(""); setCategory(""); } }, [target]);
  const [category, setCategory] = useState("");
  const [strategy, setStrategy] = useState("");
  const [profile, setProfile] = useState("");
  const [classFilter, setClassFilter] = useState("");
  const [eventPage, setEventPage] = useState(0);
  const [data, setData] = useState<Data | null>(null);
  const key = windowSize;
  const minutes = windowSize === "custom" ? 0 : Number(windowSize);
  const { runNow } = useSerialPolling(async context => {
    const results = await Promise.allSettled([
      fetchTrafficHistory(minutes, null, context.signal),
      fetchTrafficFlow(minutes, null, null, null, context.signal),
      fetchSignalDecisionHistory(2000, context.signal),
      fetchControllerTelemetry(context.signal),
    ]);
    if (!context.isCurrent()) return;
    const errors = results.flatMap((r, i) => r.status === "rejected" ? [`${["Occupancy", "Flow", "Controller history", "Controller telemetry"][i]} · ${r.reason instanceof Error ? r.reason.message : "unavailable"}`] : []);
    setData({ key, history: results[0].status === "fulfilled" ? results[0].value : null,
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
  useEffect(() => { setProfile(""); setClassFilter(""); setEventPage(0); }, [selected, windowSize, tab, target]);
  const now = Date.now();
  const start = windowSize === "custom" ? new Date(from).getTime() : minutes ? now - minutes * 60000 : 0;
  const end = windowSize === "custom" ? new Date(to).getTime() : now;
  const validRange = Number.isFinite(start) && Number.isFinite(end) && start <= end;
  const scopedPoints = validRange ? historyPoints(current?.history?.points ?? [], selected, start, end) : [];
  const points = scopedPoints.filter(p => (!strategy || p.strategy === strategy) && (!profile || p.signal_profile === profile));
  const scopedEvents = validRange ? uniqueEventRecords(current?.flow?.events ?? []).filter(e => scopeKey(sampleScope(e)) === selected && inTime(e.timestamp_ms, start, end)) : [];
  const events = scopedEvents.filter(e => (!strategy || e.strategy === strategy) && (!classFilter || e.class_name === classFilter));
  const decisions = validRange ? uniqueEventRecords(current?.decisions ?? []).filter(e => scopeKey(decisionScope(e)) === selected && inTime(e.timestamp_ms, start, end)) : [];
  const categories = [...new Set(decisions.map(e => e.event_type))].sort();
  const strategies = [...new Set([
    ...(current?.history?.points ?? []).filter(p => scopeKey(sampleScope(p)) === selected).map(p => p.strategy),
    ...(current?.flow?.events ?? []).filter(e => scopeKey(sampleScope(e)) === selected).map(e => e.strategy),
    ...decisions.map(e => e.details.strategy)
  ].filter((v): v is string => typeof v === "string"))].sort();
  const filteredDecisions = decisions.filter(e => (!category || e.event_type === category) && (!strategy || e.details.strategy === strategy));
  const profiles = [...new Set(scopedPoints.map(p=>p.signal_profile).filter((v): v is string => typeof v==="string"))].sort();
  const classes = [...new Set(scopedEvents.map(e=>e.class_name))].sort();
  const telemetry = current?.telemetry;
  const telemetryRows = validRange ? (telemetry?.samples ?? []).filter(s=>inTime(s.timestamp_ms,start,end)) : [];
  const reliability = reliabilitySummary(telemetry?.samples ?? [],telemetry?.interval_ms ?? 0,start,end);
  const eventPageCount = Math.max(1,Math.ceil(events.length/100));
  const pageIndex = Math.min(eventPage,eventPageCount-1);
  const visibleDecisions = filteredDecisions.filter(e => tab !== "Reliability" || /incident|recovery|reset|reinitial|fallback|safety|hold/i.test(e.event_type));
  const buckets = passageBuckets(events.filter(e => e.event_type === "line_crossing")), waits = waitSummary(completedWaits(events));
  const vehicles = events.filter(e => e.event_type === "line_crossing" && ["car", "bus", "truck", "motorcycle", "bicycle"].includes(e.class_name)).length;
  const pedestrians = events.filter(e => e.event_type === "line_crossing" && e.class_name === "person").length;
  function exportRows() {
    if (tab === "Traffic") download("mesh-traffic-events.csv", csvText(
      ["timestamp_ms", "source_id", "junction_id", "provenance", "session_generation", "source_epoch", "mode_generation", "strategy", "event_id", "event_type", "class", "line_id", "region_id", "direction", "dwell_ms"],
      events.map(e => [e.timestamp_ms, e.source_id, e.intersection_id, e.provenance, e.session_generation, e.source_epoch, e.mode_generation, e.strategy, e.event_id, e.event_type, e.class_name, e.line_id, e.region_id, e.direction, e.dwell_ms])));
    else if (tab === "Efficiency") download("mesh-wait-visits.csv", csvText(
      ["timestamp_ms", "source_id", "junction_id", "provenance", "session_generation", "source_epoch", "mode_generation", "strategy", "event_id", "region_id", "dwell_ms"],
      events.filter(e => completedWaits([e]).length).map(e => [e.timestamp_ms, e.source_id, e.intersection_id, e.provenance, e.session_generation, e.source_epoch, e.mode_generation, e.strategy, e.event_id, e.region_id, e.dwell_ms])));
    else download("mesh-controller-events.csv", csvText(["timestamp_ms", "event_id", "event_type", "details", "scope"],
      visibleDecisions.map(e => [e.timestamp_ms, e.event_id, e.event_type, JSON.stringify(e.details), scopeKey(decisionScope(e))])));
  }
  function exportTelemetry() {
    if (!telemetry) return;
    download("mesh-controller-telemetry.csv",csvText(["backend_session","timestamp_ms","monotonic_ms","category","strategy","profile","phase","incident_hold","fallback_reason","observation_available","source_id","junction_id","provenance","session_generation","source_epoch","mode_generation"],telemetryRows.map(s=>[telemetry.session,s.timestamp_ms,s.monotonic_ms,s.category,s.strategy,s.profile,s.phase,s.incident_hold==null?null:String(s.incident_hold),s.fallback_reason,String(s.observation_available),s.source_id,s.intersection_id,s.provenance,s.session_generation,s.source_epoch,s.mode_generation])));
  }
  function exportOccupancy() {
    download("mesh-occupancy-samples.csv", csvText(
      ["recorded_at_ms", "source_timestamp_ms", "source_id", "junction_id", "provenance", "session_generation", "source_epoch", "mode_generation", "strategy", "signal_profile", "schema_version", "frame_number", "vehicles", "pedestrians", "vehicles_waiting", "pedestrians_waiting", "pedestrians_crossing", "class_counts", "phase", "decision", "output_kind", "recommended_phase", "recommended_decision"],
      points.map(p => [p.recorded_at_ms, p.source_timestamp_ms, p.source_id, p.intersection_id, p.provenance, p.session_generation, p.source_epoch, p.mode_generation, p.strategy, p.signal_profile, p.schema_version, p.source_frame_number, p.vehicles, p.pedestrians, p.vehicles_waiting, p.pedestrians_waiting, p.pedestrians_crossing, p.class_counts==null?null:JSON.stringify(p.class_counts), p.phase, p.decision,p.output_kind,p.recommended_phase,p.recommended_decision])));
  }
  return <div className="page-stack">
    <div className="mesh-tool-nav" role="group" aria-label="Analytics views">
      {(["Traffic", "Efficiency", "Intelligence", "Reliability"] as const).map(t => <button type="button" key={t} aria-pressed={!tools && tab === t}
        onClick={() => { setTab(t); setTools(false); setCategory(""); setStrategy(""); }}>{translate(t)}</button>)}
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
          {junction && <p className="small-note">Selected junction: {junction}{target?.id === junction && target.sourceId ? " · Source: " + target.sourceId : ""} <button type="button" onClick={() => { setJunction(null); setScope(""); }}>Show all junctions</button></p>}
          <label>Junction / source / provenance<select value={selected} onChange={e => { setScope(e.target.value); setStrategy(""); setCategory(""); }}>
            {!visibleScopes.length && !selected && <option value="">No attributed records</option>}
            {selected && !visibleScopes.some(([key]) => key === selected) && <option value={selected}>Selected scope — no retained records</option>}
            {visibleScopes.map(([k, s]) => <option key={k} value={k}>{scopeLabel(s.scope)}</option>)}
          </select></label>
          {(tab === "Intelligence" || tab === "Reliability") && <>
            <label>Event category<select value={category} onChange={e => setCategory(e.target.value)}><option value="">All recorded events</option>
              {categories.map(c => <option key={c} value={c}>{c.replaceAll("_", " ")}</option>)}</select></label>
          </>}
          <label>Strategy<select value={strategy} onChange={e => setStrategy(e.target.value)}><option value="">All recorded strategies</option>
            {strategies.map(s => <option key={s} value={s}>{s}</option>)}</select></label>
          {tab==="Traffic" && <label>Occupancy profile<select value={profile} onChange={e=>setProfile(e.target.value)}><option value="">All recorded profiles</option>{profiles.map(p=><option key={p}>{p}</option>)}</select></label>}
          {tab==="Traffic" && <label>Event class<select value={classFilter} onChange={e=>{setClassFilter(e.target.value);setEventPage(0);}}><option value="">All classes</option>{classes.map(c=><option key={c}>{c}</option>)}</select></label>}
          <button type="button" onClick={() => void runNow()}>Refresh</button>
          <button type="button" onClick={exportRows} disabled={!selected || !validRange || (tab==="Traffic"||tab==="Efficiency"?!current?.flow:!current?.decisions)}>Export filtered CSV</button>
          {tab === "Traffic" && <button type="button" onClick={exportOccupancy} disabled={!points.length}>Export occupancy CSV</button>}
        </div>
        <p className="small-note">Times use {zone}. Records are bounded to the latest 10,000 occupancy samples, 50,000 flow events and 2,000 controller events. Older records may be outside this view. Sources are kept separate.</p>
        <p className="small-note">Returned before local filters: {current?.history?.points.length ?? "Unavailable"} occupancy samples · {current?.flow?.events.length ?? "Unavailable"} flow events · {current?.decisions?.length ?? "Unavailable"} controller events. A bounded response is not full observation coverage.</p>
        {!validRange && <p className="error-message">Choose a valid interval.</p>}
        {current?.errors.map(error => <p key={error} className="error-message" role="alert">{error}</p>)}
        {!current && <p role="status">Loading history…</p>}
      </section>
      {tab === "Traffic" && <section className="panel page-stack">
        <h2>Passages and sampled occupancy</h2>
        <div className="metric-grid">
          <div className="metric-card"><span>Vehicle line crossings</span><strong>{buckets.length ? vehicles : "Unavailable"}</strong></div>
          <div className="metric-card"><span>Pedestrian line crossings</span><strong>{buckets.length ? pedestrians : "Unavailable"}</strong></div>
          <div className="metric-card"><span>Occupancy samples</span><strong>{current?.history ? points.length : "Unavailable"}</strong></div>
        </div>
        <h3>Tracked passages per minute</h3><TrafficFlowChart buckets={buckets} />
        <p className="small-note">Counts represent track-line events within one source. Tracks may be lost or reused. Observation coverage is unavailable.</p>
        <h3>Directional track-line events</h3><EventTable headings={["Line ID", "Direction", "Class", "Events"]} rows={directionalPassages(events).map(item => [item.line, item.direction, item.className, String(item.count)])} />
        <h3>Sampled occupancy</h3><TrafficHistoryChart points={points} />
        <p className="small-note">Presence samples cannot be added to obtain throughput.</p>
        <p className="small-note">Event class filters the event chart, directional totals, event table and event CSV; occupancy profile filters occupancy only.</p>
        <div className="button-row"><button disabled={pageIndex===0} onClick={()=>setEventPage(pageIndex-1)}>Previous events</button><span>{pageIndex+1} / {eventPageCount} · {events.length} retained matching events</span><button disabled={pageIndex+1>=eventPageCount} onClick={()=>setEventPage(pageIndex+1)}>Next events</button></div>
        <EventTable headings={["Time", "Class", "Event", "Scope", "Direction"]} rows={events.slice().reverse().slice(pageIndex*100,(pageIndex+1)*100).map(e =>
          [new Date(e.timestamp_ms).toLocaleString(), e.class_name, e.event_type, e.line_label ?? e.region_label ?? "—", e.direction ?? "—"])} />
      </section>}
      {tab === "Efficiency" && <section className="panel page-stack">
        <h2>Completed pedestrian waiting visits</h2>
        <div className="metric-grid">
          {[["Mean", waits?.mean], ["Median", waits?.p50], ["95th percentile", waits?.p95]].map(([label, value]) =>
            <div className="metric-card" key={String(label)}><span>{label}</span><strong>{seconds(typeof value === "number" ? value : undefined)}</strong></div>)}
          <div className="metric-card"><span>Completed visits</span><strong>{waits?.count ?? "Unavailable"}</strong></div>
        </div>
        <WaitChart points={waitTrend(events)} />
        <p className="small-note">A wait is the recorded dwell of a person exiting a pedestrian waiting region. Incomplete or lost visits are excluded. Vehicle delay, true crossing duration and coverage are unavailable.</p>
      </section>}
      {(tab === "Intelligence" || tab === "Reliability") && <section className="panel page-stack">
        <h2>{tab === "Intelligence" ? "Controller decision records" : "Recorded safety and recovery events"}</h2>
        <p className="small-note">Controller history records prototype events. Unattributed records appear under Unknown source. Availability and physical execution are unverified.</p>
        {tab === "Reliability" && <section className="page-stack"><h3>Controller sampling — current backend session</h3><p className="small-note">Global simulation-controller telemetry, independent of the junction/source and event/strategy filters above; only the time interval applies. Not hardware uptime. Samples are retained in memory until restart. Durations are estimates between adjacent same-state samples; transitions and gaps are excluded.</p>
          <div className="metric-grid">{Object.entries(reliability.durations).map(([label,value])=><div className="metric-card" key={label}><span>{label.replaceAll("_"," ")}</span><strong>{telemetryRows.length>1?seconds(value):"Unavailable"}</strong></div>)}<div className="metric-card"><span>Unallocated intervals</span><strong>{telemetryRows.length>1?seconds(reliability.unallocated):"Unavailable"}</strong></div><div className="metric-card"><span>Observed fallback recoveries</span><strong>{telemetryRows.length>1?reliability.recoveryTransitions:"Unavailable"}</strong></div></div><p>{telemetryRows.length} sampled records · {telemetry?.session ?? "Session unavailable"}</p><p>Observed fallback entries: {telemetryRows.length>1?reliability.faultTransitions:"Unavailable"}. No availability percentage is inferred outside sampled intervals.</p><button disabled={!telemetryRows.length} onClick={exportTelemetry}>Export controller samples CSV</button></section>}
        {visibleDecisions
          .slice().reverse().slice(0, 200).map((event, i) => <details className="mesh-history-event" key={event.event_id ?? (event.timestamp_ms + ":" + event.event_type + ":" + i)}>
            <summary>{new Date(event.timestamp_ms).toLocaleString()} · {event.event_type.replaceAll("_", " ")}</summary>
            <p>Recorded outcome: {typeof event.details.outcome==="string"?event.details.outcome:"Unavailable / not recorded"} · Physical execution: unavailable.</p>
            {(() => { const sample=matchingDecisionSample(event,scopedPoints);return sample?<p>Exact attributed occupancy frame {sample.source_frame_number}: {sample.vehicles} vehicles · {sample.pedestrians} pedestrians · {sample.output_kind??"output kind unknown"}</p>:<p>No matching retained source/session/frame sample.</p>; })()}
            <pre>{JSON.stringify(event.details, null, 2)}</pre>
          </details>)}
        {!visibleDecisions.length && <p>No matching controller records.</p>}
      </section>}
    </>}
    {visitedTools && <WorkspaceVisibility active={tools}><Suspense fallback={<p role="status">Loading measurement tools…</p>}><MeasurementTools /></Suspense></WorkspaceVisibility>}
  </div>;
}
function EventTable({ headings, rows }: { headings: string[]; rows: string[][] }) {
  if (!rows.length) return <p className="small-note">No matching events.</p>;
  return <div className="traffic-event-table-wrap"><table className="traffic-event-table">
    <thead><tr>{headings.map(h => <th key={h}>{h}</th>)}</tr></thead>
    <tbody>{rows.map((row, i) => <tr key={i}>{row.map((v, j) => <td key={j}>{v}</td>)}</tr>)}</tbody>
  </table></div>;
}
