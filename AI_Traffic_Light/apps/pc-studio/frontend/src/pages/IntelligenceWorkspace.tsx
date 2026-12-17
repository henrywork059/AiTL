import { HistoricalDecisionEvidence, type HistoricalDecisionTarget } from "../components/HistoricalDecisionEvidence";
import { apiErrorMessage } from "../lib/apiClient";
import { useState } from "react";
import { fetchCameraInference, fetchInferenceStatusStrict, fetchCrosswalkSignalNetwork, type CrosswalkSignalNetwork, type CameraInferenceResult } from "../api";
import { CrossingEvidence } from "../components/CrossingEvidence";
import { DecisionEvidenceDetails } from "../components/DecisionEvidenceDetails";
import { TrackingDetails } from "../components/TrackingPresentation";
import { fetchJunctionNetworkOverview } from "../lib/junctionNetworkApi";
import { currentNetworkObservation, qualifiedDecisionContext } from "../lib/networkObservation";
import { inspectionSelection, chooseInspectionSource, type InspectionSelection } from "../lib/inspectionSelection";
import { validDetectionFrame, engineeringMotion } from "../lib/engineeringEvidence";
import { currentTracking } from "../lib/trackingPreviewState";
import { recordedCooperationContext } from "../lib/cooperationContext";
import { useObservationFreshness } from "../lib/useObservationFreshness";
import { useSerialPolling } from "../lib/useSerialPolling";
import type { JunctionNetworkOverview } from "../types/junctionNetwork";
import type { InferenceStatus } from "../types";
import type { AppPageId } from "../types/app";

type Snapshot = { overview: JunctionNetworkOverview; received: number; inference: CameraInferenceResult | null; model: InferenceStatus | null; source: string | null; crossings: CrosswalkSignalNetwork | null; requestStarted: number };
export function IntelligenceWorkspace({ onOpen, inspection, onInspection, historicalDecision, onCloseHistorical }: { historicalDecision?:HistoricalDecisionTarget|null; onCloseHistorical?:()=>void; onOpen: (page: AppPageId) => void; inspection?: InspectionSelection | null; onInspection?: (selection: InspectionSelection) => void }) {
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
  const [junctionId, setJunctionId] = useState("");
  const [sourceId, setSourceId] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<"Perception" | "Tracking" | "Decisions" | "Cooperation">("Perception");
  const requestedId = inspection?.id ?? junctionId;
  const node = requestedId ? snapshot?.overview.junctions.find(j => j.id === requestedId) : snapshot?.overview.junctions[0];
  const source = node ? chooseInspectionSource(node.source_ids, inspection?.id === node.id ? inspection.preferredSourceId : sourceId, node.primary_source_id) : null;
  const publishSelection = () => { if (node) onInspection?.({...inspectionSelection(node, inspection ?? null), preferredSourceId:source}); };
  const { runNow } = useSerialPolling(async context => {
    try {
      const requestStarted = Date.now();
      const [overview, model, inference, crossings] = await Promise.all([
        fetchJunctionNetworkOverview(context.signal),
        fetchInferenceStatusStrict(context.signal).catch(() => null),
        source ? fetchCameraInference(source, context.signal).catch(() => null) : Promise.resolve(null),
        tab === "Decisions" || tab === "Cooperation" ? fetchCrosswalkSignalNetwork(context.signal).catch(() => null) : Promise.resolve(null),
      ]);
      if (!context.isCurrent()) return;
      setSnapshot({ overview, received: Date.now(), requestStarted, model, source, crossings, inference: inference?.source_id === source ? inference : null });
      setError(null);
    } catch (reason) {
      if (context.isCurrent()) { setSnapshot(null); setError(apiErrorMessage(reason, "Inspection unavailable.")); }
    }
  }, 1500, { restartKey: JSON.stringify([source, tab]) });
  const matching = snapshot && snapshot.source === source ? snapshot.inference : null;
  const observed = snapshot?.overview.junctions.find(j => j.id === snapshot?.overview.observation_intersection_id);
  const observedAge = snapshot && observed?.live.source_timestamp_ms != null ? snapshot.overview.generated_at_ms - observed.live.source_timestamp_ms : null;
  const observationFresh = useObservationFreshness(snapshot?.requestStarted ?? null, observedAge);
  const frameFresh = useObservationFreshness(snapshot?.requestStarted ?? null, matching?.diagnostics?.frame_age_ms ?? null);
  const topologyFresh = useObservationFreshness(snapshot?.requestStarted ?? null, 0);
  const frame = topologyFresh && frameFresh && snapshot?.model?.model_loaded && matching?.model_id === snapshot.model.active_model_id && validDetectionFrame(matching?.frame,source) && matching?.diagnostics?.fresh ? matching.frame : null;
  const tracking = currentTracking(matching?.experimental_tracking, frame, source ?? "", snapshot?.model?.active_model_id ?? null);
  const motion = engineeringMotion(tracking,Date.now());
  const predictions = motion.filter(track=>track.prediction);
  const nextExpiry = predictions.length ? Math.min(...predictions.map(track => track.prediction!.expires_at_ms)) : null;
  useObservationFreshness(nextExpiry, 0, 0); // Re-render when the next reported prediction expires.
  const live = Boolean(node && snapshot && source === node.live.source_id && observationFresh && currentNetworkObservation(node, snapshot.overview, Date.now() - snapshot.requestStarted));
  const decision = qualifiedDecisionContext(node,live,source);
  const cooperation = recordedCooperationContext(decision);
  const crossingFresh = useObservationFreshness(snapshot?.requestStarted ?? null, 0);
  const crossingIds = Object.values(snapshot?.overview.network.intersections.find(j => j.id === node?.id)?.crosswalk_edges ?? {}).filter((id): id is string => typeof id === "string");
  const crossings = crossingFresh && snapshot?.crossings ? crossingIds.flatMap(id => snapshot.crossings?.crosswalks[id] ? [snapshot.crossings.crosswalks[id]] : []) : [];
  const related = snapshot?.overview.links.filter(l => l.source_intersection_id === node?.id || l.destination_intersection_id === node?.id) ?? [];
  return <div className="page-stack">
    {historicalDecision&&<HistoricalDecisionEvidence target={historicalDecision} onClose={()=>onCloseHistorical?.()}/>}
    <section className="panel page-stack">
      <h2>Read-only intelligence inspection</h2>
      <div className="mesh-filter-row">
        <label>Junction<select value={node?.id ?? ""} onChange={e => { setJunctionId(e.target.value); setSourceId(""); const chosen = snapshot?.overview.junctions.find(j => j.id === e.target.value); if (chosen) onInspection?.(inspectionSelection(chosen, inspection ?? null)); }}>
          {!node && <option value="">Unavailable</option>}
          {snapshot?.overview.junctions.map(j => <option key={j.id} value={j.id}>{j.label}</option>)}
        </select></label>
        <label>Assigned source<select value={source ?? ""} onChange={e => { setSourceId(e.target.value); if (node && node.source_ids.includes(e.target.value)) onInspection?.({...inspectionSelection(node, inspection ?? null), preferredSourceId:e.target.value}); }}>
          {!source && <option value="">No assigned source</option>}
          {node?.source_ids.map(id => <option key={id} value={id}>{id}</option>)}
        </select></label>
        <button type="button" onClick={() => void runNow()}>Refresh</button>
        <button type="button" onClick={() => { publishSelection(); onOpen("live_ai"); }}>Open camera inspection</button>
      </div>
      {error && <p className="error-message" role="alert">{error}</p>}
      <p className="small-note">Selection reads existing evidence. It does not switch the active source or change a controller.</p>
    </section>
    <div className="mesh-tool-nav" role="group" aria-label="Intelligence views">
      {(["Perception", "Tracking", "Decisions", "Cooperation"] as const).map(t => <button key={t} type="button" aria-pressed={t === tab} onClick={() => setTab(t)}>{t}</button>)}
    </div>
    {tab === "Perception" && <section className="panel page-stack"><h2>Perception evidence</h2>
      <dl className="mesh-description">
        <dt>Model</dt><dd>{topologyFresh ? snapshot?.model?.active_model_id ?? "Unavailable" : "Unavailable"}</dd>
        <dt>Backend</dt><dd>{topologyFresh ? snapshot?.model?.backend ?? "Unavailable" : "Unavailable"}</dd>
        <dt>Source</dt><dd>{source ?? "Unavailable"}</dd>
        <dt>Frame</dt><dd>{frame ? frame.source_frame_number ?? "Unavailable" : "Unavailable or stale"}</dd>
        <dt>Inference latency</dt><dd>{frame && matching?.diagnostics?.inference_latency_ms != null ? matching.diagnostics.inference_latency_ms.toFixed(1) + " ms" : "Unavailable"}</dd>
        <dt>Detections</dt><dd>{frame ? frame.detections.length : "Unavailable"}</dd>
      </dl>
      {matching?.error && <p className="warning-box">{matching.error}</p>}
      {frame && <><p>Frame identity: {frame.frame_id} · {new Date(frame.timestamp_ms).toLocaleString()} · {frame.image_width} × {frame.image_height} px</p><svg role="img" aria-label="Recorded detection box coordinates, not camera imagery" viewBox={`0 0 ${frame.image_width} ${frame.image_height}`} style={{width:"100%",maxHeight:340,border:"1px solid currentColor"}}>{frame.detections.map(d=><rect key={d.id} x={d.box_xyxy[0]} y={d.box_xyxy[1]} width={d.box_xyxy[2]-d.box_xyxy[0]} height={d.box_xyxy[3]-d.box_xyxy[1]} fill="none" stroke="var(--color-primary)" vectorEffect="non-scaling-stroke"/>)}</svg><div className="table-scroll"><table className="data-table"><thead><tr><th>Class</th><th>Confidence</th><th>Original box (px)</th></tr></thead><tbody>{frame.detections.map(d=><tr key={d.id}><td>{d.class_name}</td><td>{(100*d.confidence).toFixed(1)}%</td><td>{d.box_xyxy.map(v=>v.toFixed(1)).join(", ")}</td></tr>)}</tbody></table></div></>}
      <p className="small-note">The coordinate plot renders recorded boxes, not camera imagery or calibrated road positions. A detection is not a verified road-user identity. Open camera inspection for the matching image when available.</p>
    </section>}
    {tab === "Tracking" && <><TrackingDetails data={matching?.experimental_tracking} available={tracking} junctionId={node?.id} />
      <section className="panel"><h2>Prediction</h2><p>Predictions are advisory and available only with a current qualified experimental track and its recorded horizon.</p>
        {tracking?.observation && <svg role="img" aria-label="Observed trails (solid) and unexpired predictions (dashed)" viewBox={`0 0 ${tracking.observation.width} ${tracking.observation.height}`} style={{width:"100%",maxHeight:340,border:"1px solid currentColor"}}>{motion.map(track=><g key={track.trackId}>{track.observed.length>1 && <polyline data-engineering-observed points={track.observed.map(p=>p.join(",")).join(" ")} fill="none" stroke="var(--color-chart-vehicle)" strokeWidth="3"/>}{track.prediction && <polyline data-engineering-prediction points={track.prediction.points.map(p=>p.join(",")).join(" ")} fill="none" stroke="var(--color-primary)" strokeWidth="3" strokeDasharray="8 6"/>}</g>)}</svg>}
        {predictions.length ? <div className="table-scroll"><table className="data-table"><thead><tr><th>Track</th><th>Horizon (ms)</th><th>Expiry</th><th>Uncertainty (m)</th></tr></thead><tbody>{predictions.map(track => <tr key={track.trackId}><td>{track.trackId}</td><td>{track.prediction!.horizon_ms}</td><td>{new Date(track.prediction!.expires_at_ms).toLocaleTimeString()}</td><td>{track.prediction!.uncertainty_m ?? "Unavailable"}</td></tr>)}</tbody></table></div> : <p>Prediction evidence unavailable or expired.</p>}
      </section></>}
    {tab === "Decisions" && <section className="panel page-stack"><h2>Current decision evidence</h2>
      {live && node ? <><p className="status-pill">{node.live.observation_provenance}</p>
        <dl className="mesh-description"><dt>Source</dt><dd>{node.live.source_id}</dd><dt>Phase</dt><dd>{node.live.phase ?? "Unavailable"}</dd>
          <dt>Decision</dt><dd>{node.live.decision ?? "Unavailable"}</dd><dt>Reason</dt><dd>{node.live.decision_reason ?? "Unavailable"}</dd>
          <dt>Observed at</dt><dd>{node.live.source_timestamp_ms ? new Date(node.live.source_timestamp_ms).toLocaleString() : "Unavailable"}</dd></dl>
        <DecisionEvidenceDetails context={decision} expanded />
        {decision && <dl className="mesh-description"><dt>Recorded decision ID</dt><dd>{String(decision.decision_id ?? "Unavailable")}</dd><dt>Attributed frame</dt><dd>{String(decision.source_frame_number ?? "Unavailable")}</dd><dt>Recommended decision</dt><dd>{String(decision.recommended_decision ?? "Unavailable")}</dd><dt>Reported prototype decision</dt><dd>{String(decision.decision ?? "Unavailable")}</dd><dt>Accepted request / causal application</dt><dd>Not independently established by this live explanation</dd><dt>Physical execution</dt><dd>Unavailable</dd></dl>}
      </> : <p>No current junction observation. Candidate reasoning and execution confirmation are unavailable.</p>}
      <button type="button" onClick={() => { publishSelection(); onOpen("traffic_analytics"); }}>Open decision history</button>
      <p className="small-note">Prototype phase and decision data do not confirm physical signal execution.</p>
    </section>}
    <section className="panel page-stack" aria-label="Evidence stages"><h2>Inspection stages</h2><p className="small-note">Explanatory structure only. The following independently qualified records are not proof of causal transfer between stages.</p><ol><li>Perception — {frame ? `recorded frame ${frame.source_frame_number}, ${frame.detections.length} detections` : "unavailable"}</li><li>Tracking — {tracking ? `experimental record for frame ${tracking.observation?.frame_number}` : "unavailable"}</li><li>Policy — {decision ? `attributed live explanation ${String(decision.decision_id ?? "(ID unavailable)")}` : "unavailable"}</li><li>Physical feedback — unavailable</li></ol></section>
    {(tab === "Decisions" || tab === "Cooperation") && <section className="panel page-stack"><h2>Mapped crossing verification and virtual priority</h2>
      {crossings.length && snapshot ? crossings.map(crossing => <CrossingEvidence key={crossing.crosswalk_id} crossing={crossing} receivedAt={snapshot.requestStarted} />) : <p>No current mapped crossing controller evidence.</p>}
      <p className="small-note">Crossing evidence belongs to its own assigned cameras; it is not the selected global camera observation.</p>
    </section>}
    {tab === "Cooperation" && <><section className="panel page-stack"><h2>Configured relationships</h2>
      {!topologyFresh || !node ? <p>Current topology unavailable or stale.</p> : related.length ? related.map(l => <div key={l.id}><strong>{l.source_intersection_id} → {l.destination_intersection_id}</strong>
        <p>{l.source_approach} · {l.destination_approach} · {l.travel_time_seconds} s configured · {l.enabled ? "enabled" : "disabled"}</p></div>) : <p>No configured links for this junction.</p>}
      <p className="small-note">Configured links describe topology, not observed traffic transfer.</p>
    </section><section className="panel page-stack"><h2>Recorded decision neighbour context</h2>
      {decision && cooperation ? <>
        <p>Decision {String(decision.decision_id ?? "ID unavailable")} · source {String(decision.source_id ?? "Unavailable")} · frame {String(decision.source_frame_number ?? "Unavailable")}</p>
        <p>Cooperative-control flag: {cooperation.activeFlag === null ? "Unavailable" : cooperation.activeFlag ? "Reported active (not execution proof)" : "Reported inactive"}</p>
        {cooperation.neighbors === null ? <p>Recorded neighbour metadata unavailable or invalid.</p> : cooperation.neighbors.length === 0 ? <p>No neighbours recorded in this decision context.</p> :
          <div className="table-scroll"><table className="data-table"><thead><tr><th>Link</th><th>Direction</th><th>Neighbour</th><th>Approaches (local / neighbour)</th><th>Configured travel (s)</th><th>Configured state</th></tr></thead><tbody>{cooperation.neighbors.map(n => <tr key={JSON.stringify([n.linkId,n.direction])}><td>{n.linkId}</td><td>{n.direction}</td><td>{n.neighborId}</td><td>{n.localApproach} / {n.neighborApproach}</td><td>{n.travelSeconds}</td><td>{n.enabled ? "Enabled" : "Disabled"}</td></tr>)}</tbody></table></div>}
      </> : <p>No fresh source-qualified decision neighbour context.</p>}
      <p className="small-note">Recorded neighbour context contains topology metadata only. Live message delivery, observed transfer and cooperative execution evidence are unavailable; the controller flag does not establish physical execution.</p>
    </section></>}
  </div>;
}
