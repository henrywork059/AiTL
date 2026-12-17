import { useEffect, useState } from "react";
import { fetchSimulationExperiment, fetchSimulationExperiments, simulationExperimentEvidenceUrl } from "../experimentApi";
import { fetchNetworkExperiment, fetchNetworkExperiments, networkExperimentExportUrl } from "../lib/networkExperimentsApi";
import { usePresentation } from "../lib/PresentationContext";
import { useSerialPolling } from "../lib/useSerialPolling";
import { NETWORK_METRICS, networkMetricValue, type NetworkExperiment, type NetworkMode } from "../types/networkExperiments";
import type { SimulationExperiment } from "../types/experiments";
import type { AppPageId } from "../types/app";

type Entry = { id: string; kind: "single" | "network"; label: string; time: number };
type Result = { kind: "single"; value: SimulationExperiment } | { kind: "network"; value: NetworkExperiment };
const key = (e: Entry) => e.kind + ":" + e.id;
const number = (v: unknown, unit: string) => typeof v === "number" && Number.isFinite(v) ? v.toLocaleString(undefined, { maximumFractionDigits: 2 }) + " " + unit : "Unavailable";
export function EvidenceWorkspace({ onOpen, simulationTools, target }: { onOpen: (page: AppPageId) => void; simulationTools: boolean; target?: { feature: string; kind: "single" | "network" } | null }) {
  const { t } = usePresentation();
  const [entries, setEntries] = useState<Entry[]>([]);
  const [selected, setSelected] = useState("");
  const [kind, setKind] = useState<"all" | "single" | "network">("all");
  useEffect(() => { if (target) { setKind(target.kind); setSelected(""); } }, [target]);
  const [result, setResult] = useState<{ key: string; value: Result } | null>(null);
  const [errors, setErrors] = useState<string[]>([]);
  const [detailError, setDetailError] = useState<string | null>(null);
  const { runNow } = useSerialPolling(async context => {
    const [single, network] = await Promise.allSettled([fetchSimulationExperiments(50, context.signal), fetchNetworkExperiments(context.signal)]);
    if (!context.isCurrent()) return;
    const list: Entry[] = [];
    if (single.status === "fulfilled" && single.value.prototype_only) list.push(...single.value.experiments.map(e => ({ id: e.run_id, kind: "single" as const, label: e.label, time: e.created_at_ms })));
    if (network.status === "fulfilled") list.push(...network.value.experiments.map(e => ({ id: e.run_id, kind: "network" as const, label: e.label, time: e.created_at_ms })));
    setEntries(list.sort((a, b) => b.time - a.time));
    setErrors([single, network].flatMap((r, i) => r.status === "rejected" ? [`${i ? "Network" : "Single-junction"} records unavailable: ${r.reason instanceof Error ? r.reason.message : "request failed"}`] : []));
  }, 30000);
  const visibleEntries = entries.filter(e => kind === "all" || e.kind === kind);
  const entry = visibleEntries.find(e => key(e) === selected) ?? visibleEntries[0];
  const selectedKey = entry ? key(entry) : "";
  useEffect(() => {
    if (!entry) return;
    const controller = new AbortController();
    setDetailError(null);
    const load = async () => {
      try {
        let value: Result;
        if (entry.kind === "single") {
          const v = await fetchSimulationExperiment(entry.id, controller.signal);
          if (v.run_id !== entry.id || !v.prototype_only) throw new Error("Stored run identity or scope did not match.");
          value = { kind: "single", value: v };
        } else value = { kind: "network", value: await fetchNetworkExperiment(entry.id, controller.signal) };
        if (!controller.signal.aborted) setResult({ key: selectedKey, value });
      } catch (error) {
        if (!controller.signal.aborted) setDetailError(error instanceof Error ? error.message : "Stored run unavailable.");
      }
    };
    void load();
    return () => controller.abort();
  // The key identifies the stored immutable run.
  }, [selectedKey]);
  const detail = result?.key === selectedKey ? result.value : null;
  return <div className="page-stack">
    <section className="panel page-stack">
      <h2>{t("Stored evidence")}</h2>
      <p>{t("Inspect executed prototype simulations, their settings and limitations. Physical validation records are currently unavailable here.")}</p>
      {target && <p className="small-note">Opened from {target.feature}. Related simulation category only; not proof of this individual capability.</p>}
      <div className="mesh-filter-row">
        <label>{t("Evidence type")}<select value={kind} onChange={e => { setKind(e.target.value as typeof kind); setSelected(""); }}><option value="all">{t("All simulations")}</option><option value="single">{t("Single-junction")}</option><option value="network">{t("Network")}</option></select></label>
        <label>{t("Stored run")}<select value={selectedKey} onChange={e => setSelected(e.target.value)}>
          {!entry && <option value="">{t("No stored runs")}</option>}
          {visibleEntries.map(e => <option key={key(e)} value={key(e)}>{e.label || e.id} · {e.kind} · {new Date(e.time).toLocaleString()}</option>)}
        </select></label>
        <button type="button" onClick={() => void runNow()}>{t("Refresh records")}</button>
        {simulationTools && <button type="button" onClick={() => onOpen("simulation_lab")}>{t("Open research tools")}</button>}
      </div>
      {errors.map(e => <p key={e} className="error-message" role="alert">{e}</p>)}
      {detailError && <p className="error-message" role="alert">{detailError}</p>}
      {!entry && <p>{t("No executed simulation record is available in the returned listing.")}</p>}
      {entry && !detail && !detailError && <p role="status">{t("Loading selected record…")}</p>}
    </section>
    {detail && <section className="panel page-stack">
      <span className="status-pill">{t("Executed simulation · prototype")}</span>
      <h2>{detail.value.label || detail.value.run_id}</h2>
      <dl className="mesh-description">
        <dt>{t("Run")}</dt><dd>{detail.value.run_id}</dd>
        <dt>{t("Created")}</dt><dd>{new Date(detail.value.created_at_ms).toLocaleString()}</dd>
        <dt>{t("Duration")}</dt><dd>{number(detail.value.scenario.duration_seconds, "s")}</dd>
        <dt>{t("Seed")}</dt><dd>{number(detail.value.scenario.seed, "")}</dd>
        <dt>{t("Density")}</dt><dd>{detail.value.scenario.density ?? "Unavailable"}</dd>
        <dt>{t("Sample interval")}</dt><dd>{number(detail.value.scenario.sample_interval_seconds, "s")}</dd>
        <dt>{t("Method")}</dt><dd>{t(detail.kind === "single" ? "Isolated fixed and adaptive passes using the same scenario settings." : "Stored two-intersection synthetic network comparison.")}</dd>
        <dt>{t("Scope")}</dt><dd>{detail.value.scope_note || "Unavailable"}</dd>
      </dl>
      {detail.kind === "single" ? <SingleEvidence value={detail.value} /> : <NetworkEvidence value={detail.value} />}
      <p className="small-note">{t("Simulation results are conditional on the stored scenario. Independent field accuracy, uncertainty across seeds and hardware execution remain unverified.")}</p>
      <details><summary>{t("Full stored scenario and limitations")}</summary><pre>{JSON.stringify(detail.value.scenario, null, 2)}</pre></details>
    </section>}
  </div>;
}

function SingleEvidence({ value }: { value: SimulationExperiment }) {
  const {t}=usePresentation();
  return <>
    <h3>{t("Recorded waiting distributions")}</h3>
    <table className="traffic-event-table"><thead><tr><th>{t("Road user")}</th><th>{t("Mode")}</th><th>{t("Samples")}</th><th>{t("Mean")}</th><th>{t("95th percentile")}</th></tr></thead>
      <tbody>{(["vehicle", "pedestrian"] as const).flatMap(group => (["fixed", "adaptive"] as const).map(mode => {
        const w = value[mode].metrics.waiting[group];
        return <tr key={group + mode}><td>{t(group)}</td><td>{t(mode)}</td><td>{w.count}</td><td>{w.count ? number(w.average_seconds, "s") : "Unavailable"}</td><td>{w.count ? number(w.p95_seconds, "s") : "Unavailable"}</td></tr>;
      }))}</tbody>
    </table>
    <a href={simulationExperimentEvidenceUrl(value.run_id)}>{t("Export stored evidence")}</a>
  </>;
}
function NetworkEvidence({ value }: { value: NetworkExperiment }) {
  const {t}=usePresentation();
  return <>
    <h3>{t("Recorded network metrics")}</h3>
    <p className="small-note">Recorded comparison modes: {value.scenario.comparison?.join(", ") || "Unavailable"}. Synthetic transfer share: {number(value.scenario.transfer_share_percent, "%")}.</p>
    <p>Decision evidence records: {number(value.decision_evidence?.record_count, "")} · Applied: {number(value.decision_evidence?.applied_count, "")}</p>
    <div className="button-row wrap-row"><a href={networkExperimentExportUrl(value.run_id)}>{t("Export network metrics")}</a><a href={networkExperimentExportUrl(value.run_id, true)}>{t("Export network evidence")}</a></div>
    {value.scenario.comparison?.map(mode => <details key={mode}><summary>{mode}</summary>
      <dl className="mesh-description">{NETWORK_METRICS.map(m => <div key={m.key}><dt>{m.label}</dt><dd>{number(networkMetricValue(value, mode as NetworkMode, m.key), m.unit)}</dd></div>)}</dl>
    </details>)}
  </>;
}
