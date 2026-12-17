import { apiErrorMessage } from "../lib/apiClient";
import { useState } from "react";
import { CrossingEvidence } from "../components/CrossingEvidence";
import { fetchCrosswalkSignalNetwork, fetchSignalStatus, fetchHealthStrict, fetchInferenceStatusStrict, fetchCameraInference } from "../api";
import { useObservationFreshness } from "../lib/useObservationFreshness";
import { useSerialPolling } from "../lib/useSerialPolling";
import { fetchJunctionNetworkOverview } from "../lib/junctionNetworkApi";
import { fetchNetworkExperiments } from "../lib/networkExperimentsApi";
import { currentNetworkObservation } from "../lib/networkObservation";
import { currentTracking } from "../lib/trackingPreviewState";
import type { SignalStatus } from "../types";
import type { AppPageId } from "../types/app";

type Open = (page: AppPageId) => void;
const COMPONENTS: { name: string; owner: string; input: string; output: string; page: AppPageId }[] = [
  { name: "Camera transport", owner: "remote_camera_manager / camera_frames", input: "Saved source profiles and received frames", output: "Source metadata and latest frame", page: "camera_settings" },
  { name: "Perception", owner: "inference / multi_camera_inference", input: "Camera frames and loaded model", output: "Source-scoped detections and diagnostics", page: "intelligence" },
  { name: "Tracking and analytics", owner: "object_tracking / experimental_tracking / traffic_flow", input: "Observed detections and configured regions", output: "Track and flow evidence where available", page: "traffic_analytics" },
  { name: "Signal policy", owner: "signal_rules / protected_crosswalk", input: "Qualified observations and configured rules", output: "Prototype phase, constraints and decision context", page: "traffic_logic" },
  { name: "Network configuration", owner: "intersection_network / junction_network_overview", input: "Junctions, source assignments and logical links", output: "Topology and attributed overview", page: "junction_network" },
  { name: "Research simulation", owner: "simulation_experiments / network_simulation_experiments / sumo_projection", input: "Explicit scenario settings and seeds", output: "Stored synthetic results and evidence", page: "research_lab" },
];
export function ArchitectureWorkspace({ onOpen }: { onOpen: Open }) {
  const [selected, setSelected] = useState(0);
  const item = COMPONENTS[selected];
  const [snapshot, setSnapshot] = useState<{ received: number; rows: string[]; links: string[]; errors: string[] } | null>(null);
  const { runNow } = useSerialPolling(async context => {
    const received = Date.now();
    const [health, network, model, signal, research] = await Promise.allSettled([
      fetchHealthStrict(context.signal), fetchJunctionNetworkOverview(context.signal), fetchInferenceStatusStrict(context.signal),
      fetchSignalStatus(context.signal), selected === 5 ? fetchNetworkExperiments(context.signal) : Promise.resolve(null),
    ]);
    if (!context.isCurrent()) return;
    const overview = network.status === "fulfilled" ? network.value : null;
    const inference = model.status === "fulfilled" ? model.value : null;
    const controller = signal.status === "fulfilled" ? signal.value : null;
    const node = overview?.junctions.find(j => j.id === overview.observation_intersection_id);
    const elapsed = Date.now() - received;
    const observed = overview && node && currentNetworkObservation(node, overview, elapsed);
    const camera = observed && node ? node.cameras.find(c => c.source_id === node.live.source_id) : null;
    let tracked = false;
    if (selected === 2 && observed && node?.live.source_id && inference?.model_loaded) {
      try {
        const result = await fetchCameraInference(node.live.source_id, context.signal);
        tracked = Boolean(result.diagnostics?.fresh && currentTracking(result.experimental_tracking, result.frame, node.live.source_id, inference.active_model_id));
      } catch { /* Missing tracking is not healthy. */ }
    }
    if (!context.isCurrent()) return;
    const rows = [overview ? `Reported ${overview.summary.streaming_esp_camera_count} streaming / ${overview.summary.assigned_esp_camera_count} assigned ESP32 cameras` : "Unavailable",
      inference ? inference.backend_available ? inference.model_loaded ? "Model loaded; source observation separately qualified" : "Inference backend available; no model loaded" : "Inference backend unavailable" : "Unavailable",
      selected === 2 && tracked ? "Qualified experimental tracking snapshot" : "Tracking health not established",
      controller ? controller.data_fresh ? "Fresh prototype policy data" : "Fallback or stale prototype data" : "Unavailable",
      overview ? `${overview.summary.junction_count} configured junctions; ${overview.summary.link_count} configured links` : "Unavailable",
      research.status === "fulfilled" && research.value?.prototype_only ? `${research.value.total} stored network simulation records; not execution health` : "Simulation execution health not established"];
    const links = [observed && camera?.stream_connected && inference?.model_loaded ? "Qualified observation from " + node?.live.source_id + " reported" : "Camera-to-perception transfer not established",
      tracked ? "Current source-matched experimental tracking reported" : "Perception-to-tracking transfer not established",
      observed && controller?.data_fresh ? "Current observation and prototype policy reported separately; causal transfer not established" : "Policy input transfer not established",
      overview ? "Configured topology only; live cooperation not established" : "Network topology unavailable"];
    const names = ["Backend", "Network", "Perception", "Signal", "Research"];
    const errors = [health, network, model, signal, research].flatMap((value, index) => value.status === "rejected" ? [names[index] + ": " + (apiErrorMessage(value.reason,"unavailable"))] : []);
    if (health.status === "fulfilled" && health.value.status !== "ok") errors.push("Backend health not confirmed.");
    if (health.status === "fulfilled" && health.value.safe_mode !== true) errors.push("Backend safe-mode status not confirmed.");
    setSnapshot({ received, rows, links, errors });
  }, 3000, {restartKey:selected});
  const recent = useObservationFreshness(snapshot?.received ?? null, 0);
  const rows = recent ? snapshot?.rows : undefined;
  const links = recent ? snapshot?.links : undefined;
  return <div className="page-stack">
    <section className="panel page-stack"><h2>System components</h2>
      <p>Explanatory view of existing software owners. Connections describe code responsibilities and do not establish live data transfer.</p>
      <div className="mesh-feature-grid">{COMPONENTS.map((c, index) => <button type="button" key={c.name} aria-pressed={selected === index} onClick={() => setSelected(index)}><strong>{c.name}</strong><span>{rows?.[index] ?? "Status unavailable or stale"}</span></button>)}</div>
    </section>
    <section className="panel page-stack"><h2>{item.name}</h2>
      <dl className="mesh-description"><dt>Code owner</dt><dd><code>{item.owner}</code></dd><dt>Inputs</dt><dd>{item.input}</dd><dt>Outputs</dt><dd>{item.output}</dd></dl>
      <p role="status">Reported status: {rows?.[selected] ?? "Unavailable or stale"}</p>
      <button type="button" onClick={() => onOpen(item.page)}>Open related workspace</button>
    </section>
    <section className="panel page-stack"><h2>Reported connection evidence</h2>
      <ul>{(["Camera → perception","Perception → tracking","Observation → policy","Junction relationships"]).map((label,index) => <li key={label}><strong>{label}: </strong>{links?.[index] ?? "Unavailable or stale"}</li>)}</ul>
      {snapshot?.errors.map(error => <p role="alert" className="error-message" key={error}>{error}</p>)}
      <button type="button" onClick={() => void runNow()}>Refresh component status</button>
      <p className="small-note">Read-only endpoint reports, not a service-level benchmark. No physical execution or unrecorded causal transfer is inferred.</p>
    </section>
  </div>;
}
const RESEARCH_GROUPS: { title: string; description: string; pages: AppPageId[] }[] = [
  { title: "Datasets", description: "Capture, inspect and annotate existing training data.", pages: ["dataset_capture", "dataset_review"] },
  { title: "Models and training", description: "Build datasets, train, export and manage local models through the existing tools.", pages: ["train_export", "model_registry"] },
  { title: "Experiments", description: "Inspect the stored evidence. Simulation execution remains an explicitly enabled research tool.", pages: ["evidence", "simulation_lab"] },
];
export function ResearchWorkspace({ onOpen, simulationTools }: { onOpen: Open; simulationTools: boolean }) {
  return <div className="page-stack">
    {RESEARCH_GROUPS.map(group => <section className="panel page-stack" key={group.title}><h2>{group.title}</h2><p>{group.description}</p>
      <div className="mesh-tool-nav">{group.pages.filter(page => simulationTools || page !== "simulation_lab").map(page =>
        <button key={page} type="button" onClick={() => onOpen(page)}>{({
          dataset_capture: "Capture", dataset_review: "Review and annotate", train_export: "Train and export",
          model_registry: "Model registry", evidence: "Stored evidence", simulation_lab: "Simulation tools"
        } as Partial<Record<AppPageId, string>>)[page] ?? page}</button>)}</div>
      {group.pages.includes("simulation_lab") && !simulationTools && <p className="small-note">Simulation execution is hidden. Use the Simulation tools toggle in the header, then choose Simulation tools here. Viewing stored evidence never starts a run.</p>}
    </section>)}
  </div>;
}

export function DiagnosticsWorkspace({ onOpen }: { onOpen: Open }) {
  const [reportedStatus, setStatus] = useState<SignalStatus | null>(null);
  const [receivedAt, setReceivedAt] = useState<number | null>(null);
  const [reportedNetwork, setNetwork] = useState<Awaited<ReturnType<typeof fetchCrosswalkSignalNetwork>> | null>(null);
  const [errors, setErrors] = useState<string[]>([]);
  const { runNow } = useSerialPolling(async context => {
    const startedAt = Date.now();
    const [signal, crosswalk] = await Promise.allSettled([fetchSignalStatus(context.signal), fetchCrosswalkSignalNetwork(context.signal)]);
    if (!context.isCurrent()) return;
    setReceivedAt(startedAt);
    setStatus(signal.status === "fulfilled" ? signal.value : null);
    setNetwork(crosswalk.status === "fulfilled" ? crosswalk.value : null);
    setErrors([signal, crosswalk].flatMap((r, i) => r.status === "rejected" ? [`${i ? "Crosswalk" : "Signal"} status unavailable: ${apiErrorMessage(r.reason,"request failed")}`] : []));
  }, 3000);
  const recent = useObservationFreshness(receivedAt, 0);
  const status = recent ? reportedStatus : null;
  const network = recent ? reportedNetwork : null;
  return <div className="page-stack">
    <section className="panel page-stack"><h2>Safety and service status</h2>
      <p className="warning-box">Prototype and simulation only. Public-road signal control is unavailable.</p>
      <dl className="mesh-description">
        <dt>Controller data</dt><dd>{status ? status.data_fresh ? "Fresh" : "Fallback or stale" : "Unavailable"}</dd>
        <dt>Prototype phase</dt><dd>{status?.phase ?? "Unavailable"}</dd>
        <dt>Protected clearance</dt><dd>{status ? status.pedestrian_clear ? "Reported active" : "Reported inactive" : "Unavailable"}</dd>
        <dt>Incident hold</dt><dd>{status ? String(status.incident_hold) : "Unavailable"}</dd>
        <dt>Fallback reason</dt><dd>{status?.fallback_reason ?? (status ? "None reported" : "Unavailable")}</dd>
        <dt>Hardware actuation</dt><dd>{network ? network.hardware_actuation_enabled ? "Reported enabled · investigate" : "Reported disabled" : "Unavailable"}</dd>
        <dt>Movement conflicts configured</dt><dd>{network ? String(network.movement_conflicts_configured) : "Unavailable"}</dd>
      </dl>
      {errors.map(e => <p key={e} role="alert" className="error-message">{e}</p>)}
      <button type="button" onClick={() => void runNow()}>Refresh status</button>
      <p className="small-note">Status is reported by the existing prototype services. It does not confirm hardware execution or field safety.</p>
    </section>
    <section className="panel page-stack"><h2>Crossing controller diagnostics</h2>
      {network && receivedAt !== null ? Object.values(network.crosswalks).map(crossing => <CrossingEvidence key={crossing.crosswalk_id} crossing={crossing} receivedAt={receivedAt} />) : <p>Crossing status unavailable.</p>}
      <p className="small-note">Software-only requests and interlocks; no confirmed physical movement.</p>
    </section>
    <section className="panel page-stack"><h2>Diagnostic tools</h2>
      <p>Camera diagnostics are started explicitly in their existing workspace. Review logs for request IDs and error codes.</p>
      <div className="mesh-tool-nav">{(["camera_diagnostics", "logs", "dashboard"] as const).map(page => <button type="button" key={page} onClick={() => onOpen(page)}>{page === "camera_diagnostics" ? "Camera diagnostics" : page === "logs" ? "Backend logs" : "Service overview"}</button>)}</div>
    </section>
  </div>;
}
