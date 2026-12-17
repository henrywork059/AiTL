import { fetchSignalRules } from "../api";
import { apiErrorMessage } from "../lib/apiClient";
import { confirmAction, useNotifications } from "../components/Overlays";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { PointerEvent as ReactPointerEvent } from "react";
import { NetworkMap } from "../components/network/NetworkMap";
import { DEFAULT_JUNCTION_GEOMETRY, mapNode } from "../lib/networkMapModel";
import { draftObservationNode, networkMapNodes, qualifiedLegacyOverview } from "../lib/networkObservation";
import { useObservationFreshness } from "../lib/useObservationFreshness";
import { sameConfig } from "../lib/configComparison";
import { useDraftExitGuard } from "../lib/useDraftExitGuard";
import { validateJunctionDraft } from "../lib/junctionDraftValidation";
import { JunctionNodeCard } from "../components/junctions/JunctionNodeCard";
import { CrosswalkNetworkPanel } from "../components/CrosswalkNetworkPanel";
import { fetchCrosswalks } from "../lib/crosswalksApi";
import type { Crosswalk, CrosswalkConfig } from "../types/crosswalks";
import { fetchJunctionNetworkOverview, resetJunctionNetwork, saveJunctionNetwork } from "../lib/junctionNetworkApi";
import {
  JUNCTION_LOAD_LABELS,
  clampNumber,
  cloneJunctionNetworkConfig,
  fallbackJunctionNode,
  junctionEventClass,
  junctionLoadClass,
  junctionPhaseLabel,
  junctionWarningClass,
  nextJunctionNetworkId,
  stagePhysicalPrototypePair,
} from "../lib/junctionNetworkView";
import { useSerialPolling } from "../lib/useSerialPolling";
import type { PollingContext } from "../lib/pollingScope";
import type { CameraStatus } from "../types";
import { JUNCTION_EDGES, JUNCTION_EDGE_LABELS } from "../types/junctionNetwork";
import type {
  JunctionEdge,
  JunctionCameraView,
  JunctionConfig,
  JunctionLink,
  JunctionNetworkConfig,
  JunctionNetworkOverview,
} from "../types/junctionNetwork";
import "./junctionNetworkPage.css";

type Props = {
  cameraStatus: CameraStatus | null;
  target?: { id: string } | null;
  showSimulationTools: boolean;
  changingMode: boolean;
  onSimulationChange: (enabled: boolean) => Promise<void>;
  onOpenDevices?: () => void;
};

export function JunctionNetworkPage({ cameraStatus, showSimulationTools, changingMode, onSimulationChange, target, onOpenDevices }: Props) {
  const [profileNames,setProfileNames]=useState<string[]>([]);
  const [profileError,setProfileError]=useState<string|null>(null);
  useEffect(()=>{let current=true;void fetchSignalRules().then(config=>{if(current)setProfileNames(Object.keys(config.profiles));}).catch(reason=>{if(current)setProfileError(apiErrorMessage(reason));});return()=>{current=false;};},[]);
  const [overview, setOverview] = useState<JunctionNetworkOverview | null>(null);
  const [overviewAvailable, setOverviewAvailable] = useState(false);
  const [overviewReceivedAt, setOverviewReceivedAt] = useState<number | null>(null);
  const [savedConfig, setSavedConfig] = useState<JunctionNetworkConfig | null>(null);
  const [previousApplied, setPreviousApplied] = useState<JunctionNetworkConfig | null>(null);
  const [draft, setDraft] = useState<JunctionNetworkConfig | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [selectedEdge, setSelectedEdge] = useState<JunctionEdge>("north");
  const [crosswalkConfig, setCrosswalkConfig] = useState<CrosswalkConfig | null>(null);
  const crosswalks: Crosswalk[] = useMemo(() => crosswalkConfig?.crosswalks ?? [], [crosswalkConfig]);
  const [crosswalkError, setCrosswalkError] = useState<string | null>(null);
  const [linkTarget, setLinkTarget] = useState("");
  const [linkTargetEdge, setLinkTargetEdge] = useState<JunctionEdge>("north");
  const [saving, setSaving] = useState(false);
  const [validated, setValidated] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  useNotifications(error, notice);
  const canvasRef = useRef<HTMLDivElement>(null);
  const dragRef = useRef<{ id: string; pointerId: number; offsetX: number; offsetY: number } | null>(null);

  const load = useCallback(async (replaceDraft: boolean, context?: PollingContext) => {
    const next = await fetchJunctionNetworkOverview(context?.signal);
    if (context && !context.isCurrent()) return;
    setOverview(next);
    setOverviewReceivedAt(Date.now());
    setOverviewAvailable(true);
    if (replaceDraft) {
      const config = cloneJunctionNetworkConfig(next.network);
      setSavedConfig(config);
      setDraft(cloneJunctionNetworkConfig(config));
      setSelectedId((current) => current && config.intersections.some((item) => item.id === current)
        ? current
        : config.active_intersection_id);
    }
  }, []);

  useEffect(() => {
    void load(true).catch((nextError) => {
      setError(apiErrorMessage(nextError, "Junction Network could not be loaded."));
    });
  }, [load]);

  const refreshCrosswalks = useCallback(async (context?:PollingContext) => {
    try {
      const next=await fetchCrosswalks(context?.signal);
      if(context && !context.isCurrent())return;
      setCrosswalkConfig(next);
      setCrosswalkError(null);
    } catch (nextError) {
      if(!context || context.isCurrent())setCrosswalkError(apiErrorMessage(nextError, "Crosswalks could not be loaded."));
    }
  }, []);

  useEffect(() => {
    void refreshCrosswalks();
  }, [refreshCrosswalks]);
  useSerialPolling(refreshCrosswalks, 5000, { immediate: false });

  const pollOverview = useCallback(async (context: PollingContext) => {
    try {
      await load(false, context);
    } catch {
      if (context.isCurrent()) setOverviewAvailable(false);
    }
  }, [load]);

  const { waitForIdle: waitForOverviewIdle } = useSerialPolling(pollOverview, 1000, { enabled: Boolean(draft) && !saving, immediate: false });
  const overviewFresh = useObservationFreshness(overviewReceivedAt, 0);
  const observationNode = overview?.junctions.find(node => node.id === overview.observation_intersection_id);
  const observationAge = overview && observationNode?.live.source_timestamp_ms != null ? overview.generated_at_ms - observationNode.live.source_timestamp_ms : null;
  const observationFresh = useObservationFreshness(overviewReceivedAt, observationAge);
  const currentOverview = useMemo(() => overviewAvailable && overviewFresh && !saving && overview ?
    qualifiedLegacyOverview(overview, observationFresh ? Math.max(0, Date.now() - (overviewReceivedAt ?? Date.now())) : 5001) : null,
    [overviewAvailable, overviewFresh, saving, overview, observationFresh, overviewReceivedAt]);

  const loaded = Boolean(draft);
  useEffect(() => {
    if (loaded && target && draft?.intersections.some(j => j.id === target.id)) setSelectedId(target.id);
  // Select only when the requested junction changes or the draft first loads.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [loaded, target]);

  const dirty = useMemo(
    () => Boolean(savedConfig && draft && JSON.stringify(savedConfig) !== JSON.stringify(draft)),
    [savedConfig, draft],
  );

  useDraftExitGuard(dirty || saving);
  const staleDraft = Boolean(savedConfig && overview && !sameConfig(savedConfig, overview.network));
  const selectedConfig = useMemo(
    () => draft?.intersections.find((item) => item.id === selectedId) ?? null,
    [draft, selectedId],
  );

  const overviewById = useMemo(
    () => new Map((currentOverview?.junctions ?? []).map((item) => [item.id, item])),
    [currentOverview],
  );

  const currentMapNodes = useMemo(() => currentOverview ? new Map(networkMapNodes(currentOverview,
    observationFresh ? Math.max(0, Date.now() - (overviewReceivedAt ?? Date.now())) : 5001, true).map(node => [node.id, node])) : new Map(), [currentOverview, observationFresh, overviewReceivedAt]);
  const draftMapNodes = useMemo(() => (draft?.intersections ?? []).map(config => {
    const actual = overviewById.get(config.id);
    const sameSources = actual && JSON.stringify(actual.source_ids) === JSON.stringify(config.source_ids);
    const mapped = sameSources ? currentMapNodes.get(config.id) : null;
    const node = mapped ?? mapNode(fallbackJunctionNode(config, draft?.active_intersection_id ?? ""));
    return { ...node, label: config.label, position: config.position, enabled: config.enabled, geometry: config.geometry };
  }), [draft, overviewById, currentMapNodes]);

  const configById = useMemo(
    () => new Map((draft?.intersections ?? []).map((item) => [item.id, item])),
    [draft],
  );

  const availableCameras: JunctionCameraView[] = useMemo(
    () => overview?.available_cameras ?? [],
    [overview],
  );

  const savedCameraIds = useMemo(
    () => new Set(availableCameras.map((camera) => camera.source_id)),
    [availableCameras],
  );

  const crosswalkById = useMemo(
    () => new Map(crosswalks.map((crosswalk) => [crosswalk.id, crosswalk])),
    [crosswalks],
  );

  const crosswalkOwnerById = useMemo(() => {
    const owners = new Map<string, string>();
    for (const junction of draft?.intersections ?? []) {
      for (const edge of JUNCTION_EDGES) {
        const id = junction.crosswalk_edges[edge];
        if (id) owners.set(id, junction.id + ":" + edge);
      }
    }
    return owners;
  }, [draft]);

  const cameraOwnerBySource = useMemo(() => {
    const owners = new Map<string, JunctionConfig>();
    for (const junction of draft?.intersections ?? []) {
      for (const sourceId of junction.source_ids) owners.set(sourceId, junction);
    }
    return owners;
  }, [draft]);

  const selectedOverview = selectedConfig && draft
    ? draftObservationNode(selectedConfig, draft.active_intersection_id, overviewById.get(selectedConfig.id))
    : null;

  const otherMappedSources = selectedConfig?.source_ids.filter((sourceId) => !savedCameraIds.has(sourceId)) ?? [];

  const relatedLinks = useMemo(
    () => draft && selectedId
      ? draft.links.filter((link) => link.source_intersection_id === selectedId || link.destination_intersection_id === selectedId)
      : [],
    [draft, selectedId],
  );

  const linkTargets = useMemo(
    () => draft && selectedId ? draft.intersections.filter((item) => item.id !== selectedId) : [],
    [draft, selectedId],
  );

  useEffect(() => {
    if (!linkTarget || !linkTargets.some((item) => item.id === linkTarget)) {
      setLinkTarget(linkTargets[0]?.id ?? "");
    }
  }, [linkTarget, linkTargets]);

  function mutateConfig(mutator: (next: JunctionNetworkConfig) => void) {
    if (saving) return;
    setDraft((current) => {
      if (!current) return current;
      const next = cloneJunctionNetworkConfig(current);
      mutator(next);
      return next;
    });
    setNotice(null);
  }

  function mutateJunction(id: string, mutator: (junction: JunctionConfig) => void) {
    mutateConfig((next) => {
      const junction = next.intersections.find((item) => item.id === id);
      if (junction) mutator(junction);
    });
  }

  const validationCurrent = Boolean(draft && validated === JSON.stringify(draft));
  function focusWorkflow(target: string) {
    const element = document.getElementById(target);
    if (!element) return;
    element.scrollIntoView({block:"center",behavior:"auto"});
    element.focus({preventScroll:true});
  }

  function validate() {
    if (!draft) return;
    const issues = validateJunctionDraft(draft);
    setValidated(issues.length ? null : JSON.stringify(draft));
    setError(issues.length ? issues.join(" · ") : null);
    setNotice(issues.length ? null : "Draft checks passed. The server will validate again when applied.");
  }
  async function save() {
    if (!draft || !savedConfig || saving || !validationCurrent || staleDraft) return;
    setSaving(true);
    setError(null);
    try {
      await waitForOverviewIdle();
      setOverviewAvailable(false);
      const saved = await saveJunctionNetwork(draft, savedConfig);
      setPreviousApplied(cloneJunctionNetworkConfig(savedConfig));
      setSavedConfig(cloneJunctionNetworkConfig(saved));
      setDraft(cloneJunctionNetworkConfig(saved));
      try { await load(false); } catch { setOverviewAvailable(false); }
      setSelectedId((current) => current && saved.intersections.some((item) => item.id === current)
        ? current
        : saved.active_intersection_id);
      setNotice("Junction layout, links, camera and crosswalk edge assignments saved.");
    } catch (nextError) {
      setValidated(null);
      try { await load(false); } catch { setOverviewAvailable(false); }
      setError(apiErrorMessage(nextError, "Junction network could not be saved."));
    } finally {
      setSaving(false);
    }
  }

  async function discardDraft() {
    if (!savedConfig || saving || !dirty || !(await confirmAction("Discard unsaved junction configuration changes?"))) return;
    setDraft(cloneJunctionNetworkConfig(savedConfig));
    setSelectedId(current => savedConfig.intersections.some(item => item.id === current) ? current : savedConfig.active_intersection_id);
    setValidated(null); setError(null); setNotice("Unsaved junction changes discarded.");
  }

  async function stageRollback() {
    if (!previousApplied || saving || staleDraft || (dirty && !(await confirmAction("Replace the current unsaved draft with the previous applied configuration?")))) return;
    setDraft(cloneJunctionNetworkConfig(previousApplied));
    setSelectedId(current => previousApplied.intersections.some(item => item.id === current) ? current : previousApplied.active_intersection_id);
    setValidated(null); setError(null); setNotice("Previous applied revision staged as a draft. Validate and apply explicitly to restore it.");
  }

  async function reloadApplied() {
    if (saving || (dirty && !(await confirmAction("Discard unsaved junction changes and reload the latest applied configuration?")))) return;
    setSaving(true); setError(null);
    try { await waitForOverviewIdle(); await load(true); setValidated(null); setNotice("Latest applied junction configuration loaded."); }
    catch (reason) { setError(apiErrorMessage(reason, "Reload failed; draft retained.")); }
    finally { setSaving(false); }
  }

  async function reset() {
    if (saving || staleDraft || !(await confirmAction("Reset the junction network to the default single-junction configuration?" + (dirty ? " Unsaved edits will also be discarded." : "")))) return;
    setSaving(true);
    setError(null);
    try {
      await waitForOverviewIdle();
      setOverviewAvailable(false);
      if (!savedConfig) throw new Error("Applied configuration unavailable.");
      const saved = await resetJunctionNetwork(savedConfig);
      setPreviousApplied(cloneJunctionNetworkConfig(savedConfig));
      setSavedConfig(cloneJunctionNetworkConfig(saved));
      setDraft(cloneJunctionNetworkConfig(saved));
      setSelectedId(saved.active_intersection_id);
      try { await load(false); } catch { setOverviewAvailable(false); }
      setNotice("Junction network reset to defaults.");
    } catch (nextError) {
      setError(apiErrorMessage(nextError, "Junction network could not be reset."));
    } finally {
      setSaving(false);
    }
  }

  function addPhysicalPair() {
    if (!draft || saving) return;
    try {
      const next = stagePhysicalPrototypePair(draft);
      mutateConfig(current => { current.intersections = next.intersections; });
      setSelectedId("physical_model_a");
      setNotice("Physical model pair staged, disabled and unassigned. Assign actual saved cameras and crossings before enabling; validate and apply explicitly.");
    } catch (reason) { setError(apiErrorMessage(reason, "Cannot stage model pair.")); }
  }

  function addJunction() {
    if (!draft || draft.intersections.length >= 16) return;
    const id = nextJunctionNetworkId("junction", draft.intersections.map((item) => item.id));
    const index = draft.intersections.length;
    mutateConfig((next) => {
      next.intersections.push({
        id,
        label: `Junction ${index + 1}`,
        enabled: true,
        source_ids: [],
        primary_source_id: null,
        zone_ids: [],
        crosswalk_edges: { north: null, east: null, south: null, west: null },
        signal_profile: "Normal",
        position: {
          x: clampNumber(28 + (index % 4) * 18, 8, 92),
          y: clampNumber(28 + (index % 3) * 20, 8, 92),
        },
      });
    });
    setSelectedId(id);
  }

  async function removeSelected() {
    if (!draft || !selectedConfig || draft.intersections.length <= 1) return;
    if (!(await confirmAction(`Remove ${selectedConfig.label} and all connected lines from this draft?`))) return;
    const removedId = selectedConfig.id;
    const replacement = draft.intersections.find((item) => item.id !== removedId)?.id ?? null;
    mutateConfig((next) => {
      next.intersections = next.intersections.filter((item) => item.id !== removedId);
      next.links = next.links.filter((link) => link.source_intersection_id !== removedId && link.destination_intersection_id !== removedId);
      if (next.active_intersection_id === removedId && replacement) next.active_intersection_id = replacement;
    });
    setSelectedId(replacement);
  }

  function cameraOwner(sourceId: string): JunctionConfig | null {
    return cameraOwnerBySource.get(sourceId) ?? null;
  }

  async function toggleCamera(sourceId: string, checked: boolean) {
    if (!selectedConfig) return;
    const owner = cameraOwner(sourceId);
    if (checked && owner && owner.id !== selectedConfig.id) {
      if (!(await confirmAction(`Reassign ${sourceId} from ${owner.label} to ${selectedConfig.label}?`))) return;
    }
    mutateConfig((next) => {
      for (const junction of next.intersections) {
        if (junction.id !== selectedConfig.id && junction.source_ids.includes(sourceId)) {
          junction.source_ids = junction.source_ids.filter((item) => item !== sourceId);
          if (junction.primary_source_id === sourceId) junction.primary_source_id = junction.source_ids[0] ?? null;
        }
      }
      const junction = next.intersections.find((item) => item.id === selectedConfig.id);
      if (!junction) return;
      if (checked) {
        if (!junction.source_ids.includes(sourceId)) junction.source_ids.push(sourceId);
        if (!junction.primary_source_id) junction.primary_source_id = sourceId;
      } else {
        junction.source_ids = junction.source_ids.filter((item) => item !== sourceId);
        if (junction.primary_source_id === sourceId) junction.primary_source_id = junction.source_ids[0] ?? null;
      }
    });
  }

  function addLink() {
    if (!draft || !selectedConfig || !linkTarget) return;
    if (draft.links.some((link) => link.source_intersection_id === selectedConfig.id && link.destination_intersection_id === linkTarget)) {
      setError("That directed junction connection already exists.");
      return;
    }
    const id = nextJunctionNetworkId("link", draft.links.map((item) => item.id));
    mutateConfig((next) => next.links.push({
      id,
      enabled: true,
      source_intersection_id: selectedConfig.id,
      destination_intersection_id: linkTarget,
      source_approach: `edge_${JUNCTION_EDGE_LABELS[selectedEdge]}`,
      destination_approach: `edge_${JUNCTION_EDGE_LABELS[linkTargetEdge]}`,
      travel_time_seconds: 10,
    }));
  }

  function mutateLink(id: string, mutator: (link: JunctionLink) => void) {
    mutateConfig((next) => {
      const link = next.links.find((item) => item.id === id);
      if (link) mutator(link);
    });
  }

  function positionFromPointer(id: string, event: ReactPointerEvent) {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const offset = dragRef.current;
    const x = clampNumber(((event.clientX - rect.left - (offset?.offsetX ?? 0)) / rect.width) * 100, 5, 95);
    const y = clampNumber(((event.clientY - rect.top - (offset?.offsetY ?? 0)) / rect.height) * 100, 7, 93);
    mutateJunction(id, (junction) => {
      junction.position = { x: Number(x.toFixed(2)), y: Number(y.toFixed(2)) };
    });
  }

  function beginDrag(id: string, event: ReactPointerEvent<HTMLButtonElement>) {
    if (event.button !== 0) return;
    event.preventDefault();
    event.stopPropagation();
    setSelectedId(id);
    const rect = canvasRef.current?.getBoundingClientRect();
    const position = draft?.intersections.find((junction) => junction.id === id)?.position;
    if (!rect || !position) return;
    dragRef.current = {
      id, pointerId: event.pointerId,
      offsetX: event.clientX - rect.left - rect.width * position.x / 100,
      offsetY: event.clientY - rect.top - rect.height * position.y / 100,
    };
    canvasRef.current?.setPointerCapture(event.pointerId);
  }

  function moveDrag(event: ReactPointerEvent<HTMLDivElement>) {
    const drag = dragRef.current;
    if (drag && drag.pointerId === event.pointerId) positionFromPointer(drag.id, event);
  }

  function endDrag(event: ReactPointerEvent<HTMLDivElement>) {
    const drag = dragRef.current;
    if (!drag || drag.pointerId !== event.pointerId) return;
    if (canvasRef.current?.hasPointerCapture(event.pointerId)) {
      canvasRef.current.releasePointerCapture(event.pointerId);
    }
    dragRef.current = null;
  }

  if (!draft || !overview) {
    return (
      <div className="page-stack junction-network-page">
        {crosswalkConfig && <CrosswalkNetworkPanel config={crosswalkConfig} overview={currentOverview} onSaved={setCrosswalkConfig} onRefresh={refreshCrosswalks} simulationEnabled={Boolean(cameraStatus?.simulation_enabled && !cameraStatus.simulation_paused)} />}
        <section className="panel">
          <h2>Network</h2>
          <p className="placeholder-copy">Loading legacy junction topology and camera status...</p>
          {error && <p className="error-message">{error}</p>}
        </section>
      </div>
    );
  }

  const summary = overview.summary;

  return (
    <div className="page-stack junction-network-page">
      {crosswalkConfig && <CrosswalkNetworkPanel config={crosswalkConfig} overview={currentOverview} onSaved={setCrosswalkConfig} onRefresh={refreshCrosswalks} simulationEnabled={Boolean(cameraStatus?.simulation_enabled && !cameraStatus.simulation_paused)} />}
      {crosswalkError && <p role="alert" className="error-message">{crosswalkError}</p>}
      {!currentOverview && <p role="status" className="warning-box">Live junction status unavailable. Saved topology and draft edits retained.</p>}
      <details className="junction-advanced-config" open>
        <summary>Junction topology and source assignments{dirty ? " · Unsaved changes" : ""}</summary>
      <section className="panel junction-network-toolbar">
        <div className="junction-network-title-row">
          <div>
            <h2>Junction configuration</h2>
            <p className="placeholder-copy">Existing junction, camera assignments and directed topology remain available as advanced controls.</p>
          </div>
          <div className="junction-network-actions">
            <button id="builder-create" type="button" onClick={addJunction} disabled={draft.intersections.length >= 16}>Add junction</button>
            <button type="button" onClick={addPhysicalPair} disabled={saving || ["physical_model_a","physical_model_b"].every(id => draft.intersections.some(item => item.id === id))}>Stage physical model pair</button>
            <button id="builder-validate" type="button" onClick={validate} disabled={!dirty || saving}>Validate draft</button>
            <button id="builder-apply" className="primary" type="button" onClick={() => void save()} disabled={!dirty || saving || !validationCurrent || staleDraft}>{saving ? "Applying..." : "Apply junction configuration"}</button>
            <button type="button" onClick={() => void discardDraft()} disabled={!dirty || saving}>Discard draft</button>
            <button type="button" onClick={() => void reloadApplied()} disabled={saving}>Reload applied configuration</button>
            <button type="button" onClick={() => void stageRollback()} disabled={!previousApplied || saving || staleDraft}>Stage previous applied revision</button>
            <button type="button" onClick={() => void reset()} disabled={saving || staleDraft}>Reset</button>
          </div>
        </div>
        <section className="junction-workflow" aria-label="Guided junction setup">
          <h3>Guided junction setup</h3>
          <p className="small-note">Use the existing controls in order. These shortcuts do not connect cameras, activate a junction or apply changes automatically.</p>
          <ol>
            <li><button type="button" onClick={()=>focusWorkflow("builder-create")}>Create or select</button><span>{draft.intersections.length} draft junctions · {selectedConfig?.label ?? "Select a junction"}</span></li>
            <li><button type="button" onClick={()=>focusWorkflow("builder-cameras")} disabled={!selectedConfig}>Assign cameras</button>{onOpenDevices && <button type="button" onClick={onOpenDevices}>Open Devices to connect</button>}<span>{selectedConfig?.source_ids.length ?? 0} assigned in draft; connection is verified separately.</span></li>
            <li><button type="button" onClick={()=>focusWorkflow("builder-map")}>Position on map</button><span>Schematic coordinates, not GPS.</span></li>
            <li><button type="button" onClick={()=>focusWorkflow("builder-geometry")} disabled={!selectedConfig}>Configure geometry and profile</button><button type="button" onClick={()=>focusWorkflow("builder-crossings")} disabled={!selectedConfig}>Assign crossings</button><button type="button" onClick={()=>focusWorkflow("builder-links")} disabled={!selectedConfig}>Configure links</button><span>Links and geometry are configuration only; verify actual model placement.</span></li>
            <li><button type="button" disabled={!dirty || saving} onClick={()=>focusWorkflow("builder-validate")}>Review validation</button><span>{!dirty ? "No changes" : validationCurrent ? "Local checks passed; server validation required" : "Draft must be validated"}</span></li>
            <li><button type="button" disabled={!dirty || saving || !validationCurrent || staleDraft} onClick={()=>focusWorkflow("builder-apply")}>Review apply</button><span>{staleDraft ? "Conflict: reload applied configuration" : dirty ? "Explicit apply required" : "Applied configuration"}</span></li>
          </ol>
        </section>
        {staleDraft && <p className="warning-box" role="alert">The applied configuration changed externally. Your draft is retained; reload before applying or resetting.</p>}
        <p className="small-note">{dirty ? validationCurrent ? "Draft validated locally · awaiting server validation and apply" : "Draft changed · validate before applying" : "Applied configuration"}</p>
        <div className="junction-network-summary">
          <div><strong>{draft.intersections.length}</strong><span>Junctions</span></div>
          <div><strong>{draft.links.length}</strong><span>Links</span></div>
          <div><strong>{currentOverview ? `${summary.assigned_esp_camera_count}/${summary.saved_esp_camera_count}` : "—"}</strong><span>ESP assigned</span></div>
          <div><strong>{currentOverview ? summary.reachable_esp_camera_count : "—"}</strong><span>ESP reachable</span></div>
          <div><strong>{currentOverview ? summary.event_count : "—"}</strong><span>Events</span></div>
          <div><strong>{currentOverview ? summary.warning_junction_count : "—"}</strong><span>Warnings</span></div>
        </div>
        <div className="junction-network-status-row">
          <span className={cameraStatus?.simulation_enabled ? "status-pill status-implemented" : "status-pill muted"}>
            {cameraStatus?.simulation_enabled ? "Simulation active" : "Physical cameras"}
          </span>
          {showSimulationTools && <button type="button" disabled={changingMode || !cameraStatus}
            onClick={() => void onSimulationChange(!cameraStatus?.simulation_enabled)}>
            {cameraStatus?.simulation_enabled ? "Stop simulation" : "Start simulation"}
          </button>}
          <p className="small-note">{overview.scope_note}</p>
        </div>
        {notice && <p className="success-message">{notice}</p>}
        {error && <p className="error-message">{error}</p>}
      </section>

      <div className="junction-network-workspace">
        <section id="builder-map" tabIndex={-1} className="panel junction-map-panel">
          <NetworkMap nodes={draftMapNodes} links={draft.links} selected={selectedId} onSelect={setSelectedId}
            onMove={(id, position) => mutateJunction(id, junction => { junction.position = position; })} />
          <details><summary>Coordinate editor</summary>
          <div className="panel-header junction-map-header">
            <div>
              <h3>Installed junction topology</h3>
              <p className="placeholder-copy">Drag nodes to arrange the model. Arrows represent configured directed topology links.</p>
            </div>
            <div className="junction-legend">
              <span><i className="legend-swatch legend-clear" />light</span>
              <span><i className="legend-swatch legend-moderate" />moderate</span>
              <span><i className="legend-swatch legend-heavy" />heavy</span>
              <span><i className="legend-swatch legend-warning" />warning</span>
            </div>
          </div>
          <div
            ref={canvasRef}
            className="junction-map-canvas"
            onPointerMove={moveDrag}
            onPointerUp={endDrag}
            onPointerCancel={endDrag}
          >
            <svg className="junction-link-layer" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
              <defs>
                <marker id="junction-link-arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
                  <path d="M0,0 L6,3 L0,6 Z" />
                </marker>
              </defs>
              {draft.links.map((link) => {
                const source = configById.get(link.source_intersection_id);
                const destination = configById.get(link.destination_intersection_id);
                if (!source || !destination) return null;
                return (
                  <line
                    key={link.id}
                    className={`junction-link ${link.enabled ? "" : "junction-link-disabled"}`}
                    x1={source.position.x}
                    y1={source.position.y}
                    x2={destination.position.x}
                    y2={destination.position.y}
                    markerEnd="url(#junction-link-arrow)"
                  />
                );
              })}
            </svg>
            {draft.intersections.map((config) => (
              <JunctionNodeCard
                key={config.id}
                config={config}
                node={draftObservationNode(config, draft.active_intersection_id, overviewById.get(config.id))}
                active={config.id === draft.active_intersection_id}
                selected={config.id === selectedId}
                onSelect={setSelectedId}
                selectedEdge={config.id === selectedId ? selectedEdge : null}
                onSelectEdge={(id, edge) => { setSelectedId(id); setSelectedEdge(edge); }}
                onBeginDrag={beginDrag}
              />
            ))}
          </div>
          </details>
        </section>

        <aside className="panel junction-inspector">
          {!selectedConfig || !selectedOverview ? (
            <p className="placeholder-copy">Select a junction to inspect it.</p>
          ) : (
            <>
              <div className="panel-header">
                <div><h3>{selectedConfig.label}</h3><p className="placeholder-copy"><code>{selectedConfig.id}</code></p></div>
                <span className={selectedConfig.enabled ? "status-pill status-implemented" : "status-pill muted"}>{selectedConfig.enabled ? "enabled" : "disabled"}</span>
              </div>
              <div className="junction-form-grid">
                <div className="form-grid">
                  {(["x", "y"] as const).map(axis => <label key={axis}>Map {axis.toUpperCase()}
                    <input type="number" min={5} max={95} value={selectedConfig.position[axis]} onChange={event => {
                      const value = Number(event.target.value);
                      if (Number.isFinite(value)) mutateJunction(selectedConfig.id, junction => { junction.position[axis] = clampNumber(value, 5, 95); });
                    }} /></label>)}
                </div>
                <label>Junction label<input value={selectedConfig.label} maxLength={120} onChange={(event) => mutateJunction(selectedConfig.id, (junction) => { junction.label = event.target.value; })} /></label>
                <label className="junction-check-row"><input type="checkbox" checked={selectedConfig.enabled} onChange={(event) => mutateJunction(selectedConfig.id, (junction) => { junction.enabled = event.target.checked; })} />Enabled</label>
                <fieldset id="builder-geometry" tabIndex={-1} className="junction-form-grid"><legend>Schematic road geometry</legend>
                  <label>Road shape<select value={selectedConfig.geometry?.shape ?? "midblock"} onChange={event => mutateJunction(selectedConfig.id, junction => { junction.geometry = {...(junction.geometry ?? DEFAULT_JUNCTION_GEOMETRY), shape: event.target.value as "midblock" | "four_arm" | "t_junction"}; })}><option value="midblock">Single road / crossing</option><option value="four_arm">Four-arm intersection</option><option value="t_junction">T-junction</option></select></label>
                  {([["length", "Road length", 12, 36, 0.5], ["width", "Road width", 4, 12, 0.1], ["lanes", "Lane count", 1, 4, 1], ["rotation_deg", "Rotation (degrees)", 0, 359, 1]] as const).map(([key, label, min, max, step]) => <label key={key}>{label}<input type="number" min={min} max={max} step={step} value={(selectedConfig.geometry ?? DEFAULT_JUNCTION_GEOMETRY)[key]} onChange={event => { const value = event.target.valueAsNumber; if (Number.isFinite(value)) mutateJunction(selectedConfig.id, junction => { junction.geometry = { ...(junction.geometry ?? DEFAULT_JUNCTION_GEOMETRY), ...(key === "lanes" ? {lane_directions:Array.from({length:Math.round(clampNumber(value,min,max))},(_,i)=>junction.geometry?.lane_directions?.[i]??"unknown")} : {}), [key]: key === "lanes" ? Math.round(clampNumber(value, min, max)) : clampNumber(value, min, max) }; }); }} /></label>)}
                  {Array.from({length:selectedConfig.geometry?.lanes??2},(_,index)=><label key={index}>Lane {index+1} direction<select value={selectedConfig.geometry?.lane_directions?.[index]??"unknown"} onChange={event=>mutateJunction(selectedConfig.id,junction=>{const geometry=junction.geometry??DEFAULT_JUNCTION_GEOMETRY;junction.geometry={...geometry,lane_directions:Array.from({length:geometry.lanes},(_,i)=>i===index?event.target.value as "forward"|"reverse"|"unknown":geometry.lane_directions?.[i]??"unknown")};})}><option value="unknown">Unspecified</option><option value="forward">Along positive local road axis</option><option value="reverse">Along negative local road axis</option></select></label>)}
                  <button type="button" disabled={(selectedConfig.geometry?.sensors?.length??0)>=4} onClick={()=>mutateJunction(selectedConfig.id,junction=>{const geometry=junction.geometry??DEFAULT_JUNCTION_GEOMETRY;junction.geometry={...geometry,sensors:[...(geometry.sensors??[]),{x:4.7,z:-3.8,height:1.28,heading_deg:0}]};})}>Add schematic sensor</button>
                  {(selectedConfig.geometry?.sensors??[]).map((sensor,index)=><fieldset key={index}><legend>Sensor concept {index+1}</legend>{([["x",-9,9],["z",-6,6],["height",.5,5],["heading_deg",0,359]] as const).map(([key,min,max])=><label key={key}>{key}<input type="number" min={min} max={max} step={key==="heading_deg"?1:.1} value={sensor[key]} onChange={event=>{const value=event.target.valueAsNumber;if(Number.isFinite(value))mutateJunction(selectedConfig.id,junction=>{if(junction.geometry?.sensors)junction.geometry.sensors[index][key]=clampNumber(value,min,max);});}} /></label>)}<button type="button" onClick={()=>mutateJunction(selectedConfig.id,junction=>{if(junction.geometry?.sensors)junction.geometry.sensors.splice(index,1);})}>Remove sensor concept</button></fieldset>)}
                  <p className="small-note">Lane arrows and sensor direction are schematic configuration, not measured camera calibration or hardware placement.</p>
                  <button type="button" onClick={() => mutateJunction(selectedConfig.id, junction => { delete junction.geometry; })} disabled={!selectedConfig.geometry}>Restore default schematic</button>
                  <p className="small-note">Visual units only; not calibrated road dimensions. Custom geometry does not change signals, camera coordinates or simulator routes.</p>
                </fieldset>
                <label>Signal profile<select value={selectedConfig.signal_profile} disabled={!profileNames.length} onChange={(event) => mutateJunction(selectedConfig.id, (junction) => { junction.signal_profile = event.target.value; })}>{!profileNames.includes(selectedConfig.signal_profile)&&<option value={selectedConfig.signal_profile}>{selectedConfig.signal_profile} (unresolved)</option>}{profileNames.map(name=><option key={name} value={name}>{name}</option>)}</select></label>
                {profileError&&<p role="alert">Signal profiles unavailable: {profileError}</p>}
                <p className="small-note">After Apply, this profile binds the existing virtual controllers of crossings assigned to this junction. Disabled junctions and unresolved profiles withhold those runtimes. Unassigned crossings use the shared active profile. The legacy global preview retains its shared profile. No hardware signal binding or output is enabled.</p>
              </div>
              <div className="junction-inline-actions">
                <button type="button" onClick={() => mutateConfig((next) => { next.active_intersection_id = selectedConfig.id; })} disabled={draft.active_intersection_id === selectedConfig.id}>Set active junction</button>
                <button type="button" onClick={removeSelected} disabled={draft.intersections.length <= 1}>Remove junction</button>
              </div>

              <section className="junction-inspector-section">
                <div className="junction-section-title"><h4>Last reported observation</h4><span className="status-pill muted">{selectedOverview.live.available ? selectedOverview.live.observation_provenance : "Unavailable"}</span></div>
                {!selectedOverview.live.available && <p className="small-note">No verified observation for this junction. Counts and phase are unavailable, not zero.</p>}
                {selectedOverview.live.available && <div className="junction-live-grid">
                  <div><span>Vehicle load</span><strong className={junctionLoadClass(selectedOverview.live.vehicle.load)}>{JUNCTION_LOAD_LABELS[selectedOverview.live.vehicle.load]}</strong><small>{selectedOverview.live.vehicle.total} total · {selectedOverview.live.vehicle.waiting} waiting</small></div>
                  <div><span>Pedestrian load</span><strong className={junctionLoadClass(selectedOverview.live.pedestrian.load)}>{JUNCTION_LOAD_LABELS[selectedOverview.live.pedestrian.load]}</strong><small>{selectedOverview.live.pedestrian.total} total · {selectedOverview.live.pedestrian.waiting} waiting · {selectedOverview.live.pedestrian.crossing} crossing</small></div>
                  <div><span>Phase</span><strong>{junctionPhaseLabel(selectedOverview.live.phase)}</strong></div>
                  <div><span>Decision</span><strong>{selectedOverview.live.decision ?? "Unavailable"}</strong></div>
                </div>}
                {selectedOverview.live.available && selectedOverview.live.decision_reason && <p className="small-note junction-decision-reason">{selectedOverview.live.decision_reason}</p>}
              </section>

              <section className="junction-inspector-section">
                <div className="junction-section-title"><h4 id="builder-cameras" tabIndex={-1}>Registered cameras</h4><span className="status-pill muted">{selectedConfig.source_ids.length} assigned</span></div>
                <div className="junction-camera-list">
                  {availableCameras.length === 0 && <p className="small-note">No saved cameras. Add cameras in Devices → Cameras first.</p>}
                  {availableCameras.map((camera) => {
                    const owner = cameraOwner(camera.source_id);
                    const checked = selectedConfig.source_ids.includes(camera.source_id);
                    return (
                      <label key={camera.source_id} className="junction-camera-row">
                        <input type="checkbox" checked={checked} onChange={(event) => toggleCamera(camera.source_id, event.target.checked)} />
                        <span className={`junction-camera-state${currentOverview ? ` junction-camera-state-${camera.state}` : ""}`} />
                        <span className="junction-camera-copy"><strong>{camera.source_id}</strong><small>{camera.host ?? camera.kind}{owner && owner.id !== selectedConfig.id ? ` · ${owner.label}` : ""}</small></span>
                        <span className="junction-camera-fps">{currentOverview ? `${camera.measured_fps.toFixed(1)} FPS` : "Unavailable"}</span>
                      </label>
                    );
                  })}
                </div>
                {selectedConfig.source_ids.length > 0 && (
                  <label className="junction-primary-select">
                    Primary camera
                    <select value={selectedConfig.primary_source_id ?? ""} onChange={(event) => mutateJunction(selectedConfig.id, (junction) => { junction.primary_source_id = event.target.value || null; })}>
                      <option value="">None</option>
                      {selectedConfig.source_ids.map((sourceId) => <option key={sourceId} value={sourceId}>{sourceId}</option>)}
                    </select>
                  </label>
                )}
                {otherMappedSources.length > 0 && <div className="junction-other-sources"><span>Other mapped sources</span>{otherMappedSources.map((sourceId) => <code key={sourceId}>{sourceId}</code>)}</div>}
              </section>

              <section className="junction-inspector-section">
                <div className="junction-section-title">
                  <h4 id="builder-crossings" tabIndex={-1}>Crosswalks by edge</h4>
                  <button type="button" className="compact" onClick={() => void refreshCrosswalks()}>Refresh crossings</button>
                </div>
                <p className="small-note">Select numbered edges 1–4 on the junction card. Numbers identify connection points, not compass directions.</p>
                <div className="junction-crosswalk-edge-list">
                  {JUNCTION_EDGES.map((edge) => {
                    const id = selectedConfig.crosswalk_edges[edge];
                    const missing = Boolean(id && !crosswalkById.has(id));
                    return (
                      <button type="button" key={edge}
                        className={`junction-crosswalk-edge-choice${selectedEdge === edge ? " is-selected" : ""}`}
                        aria-pressed={selectedEdge === edge}
                        onClick={() => setSelectedEdge(edge)}>
                        <strong>{JUNCTION_EDGE_LABELS[edge]}</strong>
                        <span>{id ? crosswalkById.get(id)?.label ?? `Missing: ${id}` : "Unassigned"}</span>
                        {missing && <span className="junction-crosswalk-missing">Missing</span>}
                      </button>
                    );
                  })}
                </div>
                <label className="junction-primary-select">
                  Edge {JUNCTION_EDGE_LABELS[selectedEdge]} crosswalk
                  <select
                    value={selectedConfig.crosswalk_edges[selectedEdge] ?? ""}
                    onChange={(event) => mutateJunction(selectedConfig.id, (junction) => {
                      junction.crosswalk_edges[selectedEdge] = event.target.value || null;
                    })}
                  >
                    <option value="">No crosswalk</option>
                    {selectedConfig.crosswalk_edges[selectedEdge] && !crosswalkById.has(selectedConfig.crosswalk_edges[selectedEdge]!) && (
                      <option value={selectedConfig.crosswalk_edges[selectedEdge]!}>
                        Missing: {selectedConfig.crosswalk_edges[selectedEdge]}
                      </option>
                    )}
                    {crosswalks.filter((item) =>
                      !crosswalkOwnerById.has(item.id)
                      || crosswalkOwnerById.get(item.id) === selectedConfig.id + ":" + selectedEdge
                    ).map((item) => <option key={item.id} value={item.id}>{item.label} ({item.id})</option>)}
                  </select>
                </label>
                {crosswalkError && <p className="error-message">{crosswalkError}</p>}
                {crosswalks.length === 0 && !crosswalkError && <p className="small-note">No defined crosswalks. Create one under Network → Crosswalks first.</p>}
                {JUNCTION_EDGES.some((edge) => {
                  const id = selectedConfig.crosswalk_edges[edge];
                  return Boolean(id && !crosswalkById.has(id));
                }) && <p className="error-message">An assigned crosswalk no longer exists. Update or clear its edge mapping.</p>}
                <p className="small-note">Crosswalk edge links are configuration only and do not change signal control.</p>
              </section>

              <section className="junction-inspector-section">
                <div className="junction-section-title"><h4 id="builder-links" tabIndex={-1}>Topology links</h4></div>
                {linkTargets.length > 0 && (
                  <div className="junction-add-link-row">
                    <span>From edge {JUNCTION_EDGE_LABELS[selectedEdge]}</span>
                    <select value={linkTarget} onChange={(event) => setLinkTarget(event.target.value)}>{linkTargets.map((item) => <option key={item.id} value={item.id}>{item.label}</option>)}</select>
                    <label>To edge <select value={linkTargetEdge} onChange={(event) => setLinkTargetEdge(event.target.value as JunctionEdge)}>{JUNCTION_EDGES.map((edge) => <option key={edge} value={edge}>{JUNCTION_EDGE_LABELS[edge]}</option>)}</select></label>
                    <button type="button" onClick={addLink}>Connect edges</button>
                  </div>
                )}
                <div className="junction-link-list">
                  {relatedLinks.map((link) => {
                    const outgoing = link.source_intersection_id === selectedConfig.id;
                    const peer = outgoing ? link.destination_intersection_id : link.source_intersection_id;
                    return (
                      <div key={link.id} className="junction-link-row">
                        <div><strong>{outgoing ? "→" : "←"} {peer}</strong><small>{link.source_approach} → {link.destination_approach} · {link.id}</small></div>
                        <label><input type="number" min={0.1} max={300} step={0.1} value={link.travel_time_seconds} onChange={(event) => mutateLink(link.id, (item) => { item.travel_time_seconds = Number(event.target.value); })} />s</label>
                        <label className="junction-link-enabled"><input type="checkbox" checked={link.enabled} onChange={(event) => mutateLink(link.id, (item) => { item.enabled = event.target.checked; })} />on</label>
                        <button className="compact" type="button" onClick={() => mutateConfig((next) => { next.links = next.links.filter((item) => item.id !== link.id); })}>Remove</button>
                      </div>
                    );
                  })}
                </div>
              </section>

              <section className="junction-inspector-section">
                <div className="junction-section-title"><h4>Events & warnings</h4></div>
                <div className="junction-message-list">
                  {selectedOverview.events.map((item, index) => <div key={`${item.type}-${index}`} className={junctionEventClass(item.severity)}><strong>{item.label}</strong>{item.detail && <span>{item.detail}</span>}<small>{item.provenance ?? "prototype"}</small></div>)}
                  {selectedOverview.warnings.map((item, index) => <div key={`${item.code}-${index}`} className={junctionWarningClass(item.severity)}><strong>{item.code}</strong><span>{item.message}</span></div>)}
                  {selectedOverview.events.length === 0 && selectedOverview.warnings.length === 0 && <p className="small-note">{currentOverview && selectedOverview.live.available ? "No current event or warning for this junction." : "Current observation or warning status unavailable."}</p>}
                </div>
              </section>
            </>
          )}
        </aside>
      </div>
      </details>
    </div>
  );
}
