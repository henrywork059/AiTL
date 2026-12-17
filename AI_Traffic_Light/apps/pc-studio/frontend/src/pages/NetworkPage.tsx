import { useEffect, useMemo, useState } from "react";
import { PhysicalShowcase } from "../components/PhysicalShowcase";
import { NetworkMap } from "../components/network/NetworkMap";
import { JunctionInspector } from "../components/network/JunctionInspector";
import { VisionPanel, type VisionMode } from "../components/network/VisionPanel";
import { fetchJunctionNetworkOverview } from "../lib/junctionNetworkApi";
import { customGeometry } from "../lib/networkMapModel";
import { currentMapSimulation, currentNetworkObservation, mergeNetworkEvents, networkEvents, networkMapNodes, type SeenNetworkEvent } from "../lib/networkObservation";
import { fetchSimulationScene, type SimulationScene } from "../lib/remoteCameraApi";
import { ApiRequestError } from "../lib/apiClient";
import { inspectionSelection, type InspectionSelection } from "../lib/inspectionSelection";
import { useWorkspaceVisible } from "../lib/WorkspaceVisibility";
import { usePresentation } from "../lib/PresentationContext";
import { useObservationFreshness } from "../lib/useObservationFreshness";
import { useSerialPolling } from "../lib/useSerialPolling";
import type { JunctionNetworkOverview } from "../types/junctionNetwork";
import type { AppPageId } from "../types/app";
import type { CameraStatus } from "../types";

export function NetworkPage({ cameraStatus, onConfigure, onAnalytics, inspection, onInspection, onOpen }: { onOpen: (page: AppPageId) => void; cameraStatus: CameraStatus | null; onConfigure: (id: string) => void; onAnalytics: (id: string) => void; inspection?: InspectionSelection | null; onInspection?: (selection: InspectionSelection) => void }) {
  const { t, active } = usePresentation();
  const [snapshot, setSnapshot] = useState<{ data: JunctionNetworkOverview; receivedAt: number } | null>(null);
  const [available, setAvailable] = useState(false);
  const [localSelected, setSelected] = useState<string | null>(null);
  const selected = inspection?.id ?? localSelected;
  const visible = useWorkspaceVisible();
  const [error, setError] = useState<string | null>(null);
  const [feed, setFeed] = useState<SeenNetworkEvent[]>([]);
  const [scene, setScene] = useState<SimulationScene | null>(null);
  const [vision, setVision] = useState<VisionMode>("closed");
  const [mapDetail,setMapDetail]=useState<"far"|"middle"|"near">("far");
  const [visionSources, setVisionSources] = useState<Record<string, string>>({});
  const { runNow } = useSerialPolling(async context => {
    try {
      const started = Date.now();
      const data = await fetchJunctionNetworkOverview(context.signal);
      if (!context.isCurrent()) return;
      setSnapshot({ data, receivedAt: started }); setAvailable(true); setError(null);
      setSelected(current => current && data.junctions.some(node => node.id === current) ? current : data.network.active_intersection_id);
      const events = networkEvents(data, Date.now()-started);
      if (events.length) setFeed(current => mergeNetworkEvents(current, events));
      let nextScene: SimulationScene | null = null;
      if (data.simulation_enabled && data.source_mapping_matched && data.observation_provenance === "simulation" && data.current_frame_source_id) {
        try { nextScene = await fetchSimulationScene(data.current_frame_source_id, context.signal); } catch { /* Scene unavailable. */ }
      }
      if (context.isCurrent()) setScene(nextScene);
    } catch (reason) {
      if (!context.isCurrent()) return;
      setAvailable(false); setScene(null);
      const detail = reason instanceof ApiRequestError ? [reason.code, reason.requestId].filter(Boolean).join(" · ") : "";
      setError(`${reason instanceof Error ? reason.message : "Network unavailable."}${detail ? " · " + detail : ""}`);
    }
  }, 1000);
  const data = snapshot?.data;
  const observed = data?.junctions.find(j => j.id === data?.observation_intersection_id);
  const age = data && observed?.live.source_timestamp_ms != null ? data.generated_at_ms - observed.live.source_timestamp_ms : null;
  const fresh = useObservationFreshness(snapshot?.receivedAt ?? null, age);
  const overviewFresh = useObservationFreshness(snapshot?.receivedAt ?? null, 0);
  const statusAvailable = available && overviewFresh;
  const elapsed = snapshot ? Math.max(0, Date.now() - snapshot.receivedAt) : 0;
  const nodes = useMemo(() => data ? networkMapNodes(data, fresh ? elapsed : elapsed + 5001, statusAvailable) : [], [data, elapsed, statusAvailable, fresh]);
  const current = data?.junctions.find(node => node.id === selected);
  useEffect(() => {
    if (!visible || !statusAvailable || !data || !inspection || current) return;
    const fallback = data.junctions.find(node => node.id === data.network.active_intersection_id);
    if (fallback) onInspection?.(inspectionSelection(fallback, null));
  }, [visible,statusAvailable,data,inspection,current,onInspection]);
  useEffect(() => {
    if (visible && statusAvailable && current && onInspection) onInspection(inspectionSelection(current, inspection ?? null));
  }, [visible, statusAvailable, current, inspection, onInspection]);
  const selectNode = (id: string) => { setSelected(id); const node = data?.junctions.find(item => item.id === id); if (node && statusAvailable) onInspection?.(inspectionSelection(node, inspection ?? null)); };
  const preferredSource = current && inspection?.id === current.id ? inspection.preferredSourceId : current ? visionSources[current.id] ?? current.primary_source_id ?? current.source_ids[0] ?? null : null;
  const currentLive = Boolean(data && current && preferredSource === current.live.source_id && statusAvailable && fresh && currentNetworkObservation(current, data, elapsed));
  const activeEventKeys = new Set(data && statusAvailable && fresh ? networkEvents(data,elapsed).map(event=>event.key) : []);
  const simulation = data && statusAvailable && fresh ? currentMapSimulation(scene, data, elapsed) : null;
  return <div className="page-stack">
    <div className="mesh-network-summary">
      <span className="status-pill muted">{data ? `${data.summary.junction_count} configured junctions` : t("Network unavailable")}</span>
      <span className="status-pill muted">{statusAvailable ? t("Overview connected") : t("Overview unavailable")}</span>
      <button type="button" onClick={() => void runNow()}>{t("Refresh")}</button>
    </div>
    {error && <p className="error-message" role="alert">{error} {data && t("Showing last known topology only.")}</p>}
    {active && <PhysicalShowcase overview={data} node={current} source={current && inspection?.id === current.id ? inspection.preferredSourceId : current ? visionSources[current.id] ?? current.primary_source_id ?? current.source_ids[0] ?? null : null} statusAvailable={statusAvailable} elapsedMs={elapsed} onVision={() => setVision("pinned")} onTechnology={() => onOpen("technology")} onEvidence={() => onOpen("evidence")} />}
    <div className={`mesh-network-layout${vision !== "closed" ? " has-vision" : ""}`}>
      <div className={`mesh-map-column${vision !== "closed" ? " has-vision" : ""}`}>
        <div className="mesh-map-primary">
        {observed && data?.simulation_enabled && customGeometry(observed.geometry) && <p className="small-note">Synthetic road users are hidden on custom schematic geometry because its coordinates do not match the simulator.</p>}
        <NetworkMap nodes={nodes} links={data?.links ?? []} selected={selected} onSelect={selectNode} simulation={simulation} onDetailChange={setMapDetail} />
        {mapDetail==="near" && current && <section className="panel compact-panel" aria-label="Near junction details"><h3>{current.label} · junction detail</h3><p>{currentLive ? current.live.decision_reason ?? "Decision reason unavailable" : "Current selected-source decision unavailable"}</p><p className="small-note">Saved camera regions use original image coordinates, not a calibrated road projection. Inspect them in Vision.</p><button type="button" disabled={!statusAvailable || !current.source_ids.length} onClick={()=>setVision("pinned")}>Inspect camera regions</button></section>}
        </div>
        {vision !== "closed" && !statusAvailable && <p className="warning-box" role="status">{t("Vision paused until assigned sources can be verified.")}</p>}
        {vision !== "closed" && current && statusAvailable && <VisionPanel key={current.id} node={current} mode={vision}
          overview={snapshot} cameraStatus={cameraStatus} sourceId={inspection?.id === current.id ? inspection.preferredSourceId : visionSources[current.id] ?? null} onMode={setVision}
          onSource={id => { setVisionSources(previous => ({ ...previous, [current.id]: id })); if (current.source_ids.includes(id)) onInspection?.({...inspectionSelection(current, inspection ?? null), preferredSourceId:id}); }} />}
      </div>
      <div className="mesh-network-inspection">
      {current && statusAvailable && preferredSource !== current.live.source_id && <p className="small-note">The selected inspection camera is not the current attributed controller observation. Its live demand and decision are unavailable here.</p>}
      <JunctionInspector node={current} current={currentLive} statusAvailable={statusAvailable} links={data?.links ?? []}
        onVision={() => setVision("pinned")} onConfigure={() => current && onConfigure(current.id)} onAnalytics={() => current && onAnalytics(current.id)} />
      </div>
    </div>
    <section className="panel">
      <div className="panel-header"><h2>{t("Significant observations")}</h2><span className="status-pill muted">{t("This view")}</span></div>
      <p className="small-note">First/last seen in this view. Identical observations are grouped even across gaps; neither repetition nor disappearance establishes a new occurrence or resolution. Retains at most 40 groups, not a historical decision log.</p>
      {feed.length ? <ul className="mesh-event-list">{feed.map(event => <li key={event.key}>
        <strong>{event.label}</strong><span>{event.junction} · {event.source} · {event.provenance ?? "unknown"} · {event.severity} · {activeEventKeys.has(event.key) ? "Currently reported" : "Not currently verified"} · First {new Date(event.firstSeenMs).toLocaleString()} · Last {new Date(event.lastSeenMs).toLocaleString()}</span>
        {event.detail && <p>{event.detail}</p>}
      </li>)}</ul> : <p>No qualifying observations have been seen.</p>}
    </section>
  </div>;
}
