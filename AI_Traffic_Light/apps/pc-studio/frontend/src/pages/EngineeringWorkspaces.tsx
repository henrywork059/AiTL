import { useState } from "react";
import { CrossingEvidence } from "../components/CrossingEvidence";
import { fetchCrosswalkSignalNetwork, fetchSignalStatus } from "../api";
import { useObservationFreshness } from "../lib/useObservationFreshness";
import { useSerialPolling } from "../lib/useSerialPolling";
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
  return <div className="page-stack">
    <section className="panel page-stack"><h2>System components</h2>
      <p>Explanatory view of existing software owners. Connections describe code responsibilities and do not establish live data transfer.</p>
      <div className="mesh-feature-grid">{COMPONENTS.map((c, index) => <button type="button" key={c.name} aria-pressed={selected === index} onClick={() => setSelected(index)}>{c.name}</button>)}</div>
    </section>
    <section className="panel page-stack"><h2>{item.name}</h2>
      <dl className="mesh-description"><dt>Code owner</dt><dd><code>{item.owner}</code></dd><dt>Inputs</dt><dd>{item.input}</dd><dt>Outputs</dt><dd>{item.output}</dd></dl>
      <button type="button" onClick={() => onOpen(item.page)}>Open related workspace</button>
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
      {group.pages.includes("simulation_lab") && !simulationTools && <p className="small-note">Use Simulation tools in the header to access isolated experiments, benchmarks and the fake-only demonstration.</p>}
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
    setErrors([signal, crosswalk].flatMap((r, i) => r.status === "rejected" ? [`${i ? "Crosswalk" : "Signal"} status unavailable: ${r.reason instanceof Error ? r.reason.message : "request failed"}`] : []));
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
