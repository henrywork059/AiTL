import { apiErrorMessage } from "../lib/apiClient";
import { useEffect, useRef, useState } from "react";
import { confirmAction, useNotifications } from "../components/Overlays";
import { fetchJunctionNetworkOverview } from "../lib/junctionNetworkApi";
import { createExperimentOperationGate, chooseStoredRunId, verifiedExperimentResult } from "../lib/experimentRunState";
import { deleteNetworkExperiment, exportCombinedNetworkEvidence, fetchNetworkExperiment, fetchNetworkExperiments, networkExperimentExportUrl, runNetworkExperiment } from "../lib/networkExperimentsApi";
import type { JunctionLink } from "../types/junctionNetwork";
import { NETWORK_METRICS, NETWORK_MODES, NETWORK_MODE_LABELS, networkMetricValue, type NetworkExperiment, type NetworkExperimentSummary, type NetworkMetricKey } from "../types/networkExperiments";
import "./networkExperiments.css";

function format(value: number | null) { return value === null ? "Unavailable" : new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(value); }

export type NetworkViewPreference = {selectedId?:string;metricKey:NetworkMetricKey};
type NetworkDraft = {duration:number;density:"light"|"normal"|"busy";seed:number;interval:number;transfer:number;emergency:boolean;label:string;linkId:string};
export function NetworkExperimentsPage({draft,onDraftChange,view,onViewChange}:{draft?:NetworkDraft;onDraftChange?:(value:NetworkDraft)=>void;view?:NetworkViewPreference;onViewChange?:(value:NetworkViewPreference)=>void}={}) {
  const [duration, setDuration] = useState(draft?.duration ?? 120);
  const [density, setDensity] = useState<"light" | "normal" | "busy">(draft?.density ?? "normal");
  const [seed, setSeed] = useState(draft?.seed ?? 27027);
  const [interval, setInterval] = useState(draft?.interval ?? 1);
  const [transfer, setTransfer] = useState(draft?.transfer ?? 70);
  const [emergency, setEmergency] = useState(draft?.emergency ?? true);
  const [label, setLabel] = useState(draft?.label ?? "");
  const [links, setLinks] = useState<JunctionLink[]>([]);
  const [linkId, setLinkId] = useState(draft?.linkId ?? "");
  useEffect(()=>{onDraftChange?.({duration,density,seed,interval,transfer,emergency,label,linkId});},[duration,density,seed,interval,transfer,emergency,label,linkId,onDraftChange]);
  const [topologyError, setTopologyError] = useState<string | null>(null);
  const [runs, setRuns] = useState<NetworkExperimentSummary[]>([]);
  const [listingAvailable, setListingAvailable] = useState(false);
  const [selectedId, setSelectedId] = useState(view?.selectedId ?? "");
  const [loaded, setLoaded] = useState<NetworkExperiment | null>(null);
  const [combinedExport, setCombinedExport] = useState<{ runId: string; url: string } | null>(null);
  const result = verifiedExperimentResult(selectedId, loaded);
  const [metricKey, setMetricKey] = useState<NetworkMetricKey>(view?.metricKey ?? "total_vehicle_wait_seconds");
  const metric = NETWORK_METRICS.find(item => item.key === metricKey)!;
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  useNotifications(error, notice);
  const gate = useRef(createExperimentOperationGate()).current;
  const pending = useRef<AbortController | null>(null);
  const confirming = useRef(false);
  const lifetime = useRef(Symbol("network-workspace"));

  async function perform(task: (current: () => boolean, signal: AbortSignal) => Promise<void>) {
    const operation = gate.begin();
    if (!operation) return;
    const controller = new AbortController(); pending.current = controller;
    setBusy(true); setError(null); setNotice(null);
    try { await task(operation.isCurrent, controller.signal); }
    catch (reason) { if (operation.isCurrent() && !controller.signal.aborted) setError(apiErrorMessage(reason, "Network experiment unavailable. Refresh and retry.")); }
    finally { if (operation.isCurrent()) { operation.finish(); pending.current = null; setBusy(false); } }
  }

  async function loadRun(id: string, current: () => boolean, signal: AbortSignal) {
    if (!current()) return;
    setSelectedId(id); onViewChange?.({selectedId:id,metricKey}); setLoaded(null);
    if (!id) return;
    const next = await fetchNetworkExperiment(id, signal);
    if (current()) setLoaded(next);
  }

  async function refresh(preferred?: string) {
    await perform(async (current, signal) => {
      setLoaded(null); setListingAvailable(false);
      const [listing, topology] = await Promise.allSettled([fetchNetworkExperiments(signal), fetchJunctionNetworkOverview(signal)]);
      if (!current()) return;
      if (topology.status === "fulfilled") {
        const enabled = new Set(topology.value.network.intersections.filter(item => item.enabled).map(item => item.id));
        const nextLinks = topology.value.network.links.filter(item => item.enabled && item.source_intersection_id !== item.destination_intersection_id && enabled.has(item.source_intersection_id) && enabled.has(item.destination_intersection_id));
        setLinks(nextLinks); setLinkId(old => nextLinks.some(item => item.id === old) ? old : nextLinks[0]?.id ?? ""); setTopologyError(null);
      } else {
        setLinks([]); setLinkId(""); setTopologyError("Configured intersection links are unavailable. Stored comparisons remain readable; refresh before starting a run.");
      }
      if (listing.status === "rejected") throw listing.reason;
      setRuns(listing.value.experiments); setListingAvailable(true);
      await loadRun(chooseStoredRunId(listing.value.experiments, preferred), current, signal);
    });
  }

  useEffect(() => { void refresh(view?.selectedId); return () => { lifetime.current = Symbol("retired-network-workspace"); gate.retire(); pending.current?.abort(); }; }, []);
  useEffect(() => () => { if (combinedExport) URL.revokeObjectURL(combinedExport.url); }, [combinedExport]);
  useEffect(() => { setCombinedExport(null); }, [selectedId]);

  const valid = links.some(item => item.id === linkId) && Number.isInteger(seed) && seed >= 0 && seed <= 2147483647
    && Number.isInteger(duration) && duration >= 30 && duration <= 1800 && Number.isInteger(interval) && interval >= 1 && interval <= 10
    && Number.isInteger(transfer) && transfer >= 0 && transfer <= 100;
  async function run() {
    if (busy || !valid) return;
    await perform(async (current, signal) => {
      const next = await runNetworkExperiment({ duration_seconds: duration, density, seed, sample_interval_seconds: interval, profile: null, label, link_id: linkId, transfer_share_percent: transfer, emergency_event_enabled: emergency }, signal);
      if (!current()) return;
      const summary: NetworkExperimentSummary = { run_id: next.run_id, created_at_ms: next.created_at_ms, label: next.label, scenario: next.scenario };
      setRuns(old => [summary, ...old.filter(item => item.run_id !== next.run_id)].slice(0, 50)); setSelectedId(next.run_id); onViewChange?.({selectedId:next.run_id,metricKey}); setLoaded(next); setListingAvailable(true);
      setNotice("Synthetic network comparison saved. The selected result is independent of the next-run draft.");
      try {
        const listing = await fetchNetworkExperiments(signal);
        if (current()) setRuns(listing.experiments.some(item => item.run_id === next.run_id) ? listing.experiments : [summary, ...listing.experiments].slice(0, 50));
      } catch { if (current()) setError("Comparison saved; the stored-run list could not be refreshed. The verified result and exports remain available."); }
    });
  }

  async function remove() {
    if (busy || !result || confirming.current) return;
    confirming.current = true;
    const id = result.run_id;
    const generation = lifetime.current;
    let approved: boolean;
    try { approved = await confirmAction(`Delete stored network comparison ${id}? This removes only its experiment JSON; saved topology, rules, captures and models are unchanged.`); }
    finally { confirming.current = false; }
    if (!approved || lifetime.current !== generation) return;
    await perform(async (current, signal) => {
      setLoaded(null);
      const response = await deleteNetworkExperiment(id, signal);
      if (!current()) return;
      if (response.deleted !== true || response.run_id !== id) throw new Error("Network comparison deletion was not confirmed. Refresh stored runs before continuing.");
      setSelectedId(""); onViewChange?.({selectedId:"",metricKey}); setRuns(old => old.filter(item => item.run_id !== id)); setNotice("Stored network comparison deleted.");
    });
  }

  async function exportCombined() {
    if (busy || !result) return;
    const id = result.run_id;
    setCombinedExport(null);
    await perform(async (current, signal) => {
      const blob = await exportCombinedNetworkEvidence(id, signal);
      if (!current()) return;
      setCombinedExport({ runId: id, url: URL.createObjectURL(blob) });
      setNotice("Combined evidence ZIP prepared. Use the download link for this verified stored synthetic run.");
    });
  }

  const values = result ? NETWORK_MODES.map(mode => ({ mode, value: networkMetricValue(result, mode, metricKey) })) : [];
  const maximum = Math.max(1, ...values.map(item => item.value ?? 0));
  return <div className="page-stack network-experiments" aria-busy={busy}>
    <section className="panel">
      <header className="panel-header"><div><h2>Network policy comparisons</h2><p className="placeholder-copy">Run the existing isolated two-intersection queue model with identical synthetic arrivals across seven policies. No camera observations, live controller changes or physical outputs.</p></div><span className="status-pill muted">Executed synthetic simulation</span></header>
      <fieldset className="network-run-fields" disabled={busy}><legend>Next network run</legend>
        <label>Configured directed link<select aria-label="Network experiment link" value={linkId} onChange={event => setLinkId(event.target.value)}><option value="">{links.length ? "Choose a link" : "No eligible configured links"}</option>{links.map(link => <option key={link.id} value={link.id}>{link.id} · {link.source_intersection_id} → {link.destination_intersection_id}</option>)}</select></label>
        <label>Duration (seconds)<input aria-label="Network duration" type="number" min={30} max={1800} step={1} value={duration} onChange={event => setDuration(Number(event.target.value))} /></label>
        <label>Density<select aria-label="Network density" value={density} onChange={event => setDensity(event.target.value as typeof density)}><option value="light">Light</option><option value="normal">Normal</option><option value="busy">Busy</option></select></label>
        <label>Seed<input aria-label="Network seed" type="number" min={0} max={2147483647} step={1} value={seed} onChange={event => setSeed(Number(event.target.value))} /></label>
        <label>Sample interval (seconds)<input aria-label="Network sample interval" type="number" min={1} max={10} step={1} value={interval} onChange={event => setInterval(Number(event.target.value))} /></label>
        <label>Transfer share (%)<input aria-label="Network transfer share" type="number" min={0} max={100} step={1} value={transfer} onChange={event => setTransfer(Number(event.target.value))} /></label>
        <label>Run label<input aria-label="Network run label" maxLength={80} value={label} onChange={event => setLabel(event.target.value)} /></label>
        <label className="network-event-toggle"><input aria-label="Synthetic emergency event" type="checkbox" checked={emergency} onChange={event => setEmergency(event.target.checked)} />Include configured synthetic emergency event at 15 s</label>
      </fieldset>
      {topologyError ? <p className="error-message" role="alert">{topologyError}</p> : !links.length && <p className="small-note">Create an enabled link between two enabled junctions in Network before running a comparison. Existing stored results do not require current topology.</p>}
      <div className="button-row"><button type="button" className="primary" disabled={busy || !valid} onClick={() => void run()}>Run network comparison</button><button type="button" disabled={busy} onClick={() => void refresh(selectedId || undefined)}>Refresh network runs</button></div>
      <p className="small-note">The existing backend owns all policy defaults and protected transitions. Other recorded policy settings are included in each result's scenario. This benchmark does not match the native simulator or establish field effectiveness.</p>
    </section>
    <section className="panel">
      <header className="panel-header"><h2>Stored network comparisons</h2></header>
      <label>Selected stored run<select aria-label="Stored network comparison" disabled={busy || !listingAvailable} value={selectedId} onChange={event => { const id = event.target.value; void perform((current, signal) => loadRun(id, current, signal)); }}><option value="">No network comparison selected</option>{runs.map(item => <option key={item.run_id} value={item.run_id}>{item.label || item.run_id} · seed {item.scenario.seed ?? "not recorded"} · {item.scenario.duration_seconds ?? "?"} s</option>)}</select></label>
      {error && <p className="error-message" role="alert">{error}</p>}
      {!listingAvailable && !busy && <p className="small-note">Stored-run list unavailable. Refresh to verify saved comparisons.</p>}
      {!result && <p className="small-note" role="status">{busy ? "Loading network comparison…" : listingAvailable && !runs.length ? "No stored network comparisons yet." : "No verified network comparison selected. Select a run or refresh to retry."}</p>}
      {result && <>
        <div className="network-result-provenance" data-network-result={result.run_id}><strong>{result.label || result.run_id}</strong><span>Stored seed {result.scenario.seed} · {result.scenario.duration_seconds} s · {result.scenario.density} · sample every {result.scenario.sample_interval_seconds} s</span><span>Link {result.scenario.link.id}: {result.scenario.source_intersection.id} → {result.scenario.destination_intersection.id} · configured travel {result.scenario.link.travel_time_seconds} s · transfer {result.scenario.transfer_share_percent}%</span><span>Profile override: {result.scenario.profile_override ?? "None (configured junction/active profile)"} · {result.decision_evidence?.record_count ?? "Unavailable"} decision records</span></div>
        <div className="button-row network-experiment-actions">
          {!busy && <><a className="button secondary" href={networkExperimentExportUrl(result.run_id)}>Export network samples CSV</a><a className="button secondary" href={networkExperimentExportUrl(result.run_id, true)}>Export decisions CSV</a></>}
          <button type="button" disabled={busy} onClick={() => void exportCombined()}>Combined evidence ZIP</button>
          {!busy && combinedExport?.runId === result.run_id && <a className="button secondary" href={combinedExport.url} download="mesh_master_evidence.zip">Download combined evidence ZIP</a>}
          <button type="button" className="danger" disabled={busy} onClick={() => void remove()}>Delete network run</button>
        </div>
        <p className="small-note">Combined evidence contains this selected stored synthetic experiment, its CSVs and hash manifest. It adds no live camera, physical hardware or endurance measurement.</p>
        <label>Chart metric<select aria-label="Network chart metric" value={metricKey} disabled={busy} onChange={event => {const key=event.target.value as NetworkMetricKey;setMetricKey(key);onViewChange?.({selectedId,metricKey:key});}}>{NETWORK_METRICS.map(item => <option key={item.key} value={item.key}>{item.label} ({item.unit})</option>)}</select></label>
        <p className="small-note">{metric.lower ? "Lower" : "Higher"} is preferable for this metric. Bars use one zero-based scale for the selected metric; unavailable support is not zero. Compare policies within this stored synthetic run only.</p>
        <div className="network-metric-chart" aria-label={`${metric.label} by synthetic policy`}>{values.map(({ mode, value }) => <div key={mode} className="network-metric-row" data-network-chart-mode={mode}><span>{NETWORK_MODE_LABELS[mode]}</span><span className="network-metric-track" aria-hidden="true"><span style={{ width: `${(value ?? 0) / maximum * 100}%` }} /></span><strong>{format(value)}{value !== null && ` ${metric.unit}`}</strong></div>)}</div>
        <div className="network-comparison-table" role="region" aria-label="Network policy metric comparison" tabIndex={0}><table><caption className="visually-hidden">Stored synthetic network policy results; all wait totals are agent-seconds, not per-agent averages.</caption><thead><tr><th scope="col">Policy</th>{NETWORK_METRICS.map(item => <th key={item.key} scope="col">{item.label}<small>{item.unit}</small></th>)}</tr></thead><tbody>{NETWORK_MODES.map(mode => <tr key={mode} data-network-table-mode={mode}><th scope="row">{NETWORK_MODE_LABELS[mode]}</th>{NETWORK_METRICS.map(item => <td key={item.key} data-network-metric={item.key}>{format(networkMetricValue(result, mode, item.key))}</td>)}</tr>)}</tbody></table></div>
        <details><summary>Recorded scenario and identity</summary><p className="small-note">Execution Git SHA and physical-resource measurements were not recorded by this existing result contract. Exporter/application version must not be substituted for execution identity.</p><pre>{JSON.stringify({ run_id: result.run_id, created_at_ms: result.created_at_ms, scenario: result.scenario, scope_note: result.scope_note }, null, 2)}</pre></details>
      </>}
    </section>
  </div>;
}
