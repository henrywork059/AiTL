import { useState } from "react";
import { usePresentation } from "../lib/PresentationContext";
import { FUNCTION_REGISTRY } from "../constants/functionRegistry";
import type { AppPageId } from "../types/app";

type Feature = { id: string; problem: string; approach: string; benefit: string; inspect: AppPageId };
const CURATED: Feature[] = [
  { id: "inference.run_frame", problem: "Road users can be missed by manual observation.", approach: "Detect objects in the current camera frame using the loaded model.", benefit: "Provides inspectable observations for the prototype.", inspect: "live_ai" },
  { id: "inference.track_objects", problem: "A frame alone cannot describe movement.", approach: "Associate detections across nearby frames with short-lived track IDs.", benefit: "Supports passage and dwell events when tracks persist.", inspect: "live_ai" },
  { id: "zones.edit", problem: "A count has little meaning without a defined location.", approach: "Align waiting, crossing and counting regions with the camera view.", benefit: "Makes the observation area explicit and editable.", inspect: "zone_editor" },
  { id: "traffic.adaptive_rules", problem: "Fixed timings cannot respond to changing demand.", approach: "Evaluate ranked scenarios against bounded timing rules and guards.", benefit: "Makes prototype timing decisions inspectable.", inspect: "traffic_logic" },
  { id: "traffic.signal_timing", problem: "Changing timings must preserve protected transitions.", approach: "Configure bounded timings for the existing simulated signal phases.", benefit: "Keeps timing constraints visible to operators.", inspect: "signal_timing" },
  { id: "traffic.junction_network", problem: "Multiple junctions need an explicit topology.", approach: "Configure junction positions and directed logical links.", benefit: "Makes relationships visible without assuming connected roads.", inspect: "junction_network" },
  { id: "traffic.junction_camera_assignment", problem: "A camera must be associated with the correct junction.", approach: "Assign saved camera sources and an optional primary source.", benefit: "Keeps source ownership explicit.", inspect: "junction_network" },
  { id: "traffic.counting_lines", problem: "Repeated detections can inflate traffic counts.", approach: "Record a tracked crossing of a configured counting line.", benefit: "Separates passage events from sampled occupancy.", inspect: "traffic_analytics" },
  { id: "traffic.region_events", problem: "Waiting time requires a start and an end.", approach: "Record region entry and completed exit dwell for tracked objects.", benefit: "Makes completed waiting visits available for review.", inspect: "traffic_analytics" },
  { id: "traffic.experiment_compare", problem: "A comparison needs consistent starting conditions.", approach: "Run isolated fixed and adaptive prototype simulations with shared settings.", benefit: "Provides a reproducible comparison within the simulator's limits.", inspect: "evidence" },
  { id: "traffic.crosswalk_configuration", problem: "Opposing approaches need distinct camera mappings.", approach: "Save crosswalks with independently assigned camera sources.", benefit: "Supports inspection of each configured side.", inspect: "crosswalks" },
  { id: "model.export", problem: "A model deployment package would need consistent metadata.", approach: "Export a completed local checkpoint with an integrity manifest and explicit runtime limitations.", benefit: "Supports reproducible checkpoint transfer; deployment is not validated.", inspect: "train_export" },
];
const FEATURES: Feature[] = [...CURATED, ...FUNCTION_REGISTRY.filter(item => !CURATED.some(feature => feature.id === item.id)).map(item => ({
  id: item.id, problem: "See the capability description for its scope.", approach: item.description,
  benefit: "Evidence for this capability must be reviewed separately.",
  inspect: item.area === "Dataset" ? "dataset_review" as const : item.area === "Training" ? "train_export" as const :
    item.area === "Model" || item.area === "AI inference" ? "model_registry" as const :
    item.area === "Debug" ? "diagnostics_safety" as const : "evidence" as const,
}))];
export function TechnologyWorkspace({ onOpen, onEvidence }: { onOpen: (page: AppPageId) => void; onEvidence?: (feature: string, kind: "single" | "network") => void }) {
  const { t } = usePresentation();
  const [selected, setSelected] = useState(FEATURES[0].id);
  const feature = FEATURES.find(item => item.id === selected)!;
  const registry = FUNCTION_REGISTRY.find(item => item.id === feature.id);
  const status = registry?.status === "later" || registry?.status === "planned" ? "Planned" :
    registry?.status === "placeholder" ? "Foundation" : feature.id.startsWith("traffic.experiment") || feature.id === "traffic.signal_timing" || feature.id === "traffic.adaptive_rules" ? "Simulation only" : registry?.status === "implemented" ? "Implemented" : "Unavailable";
  const evidenceKind = feature.id === "traffic.experiment_compare" || feature.id === "traffic.adaptive_rules" || feature.id === "traffic.signal_timing" ? "single" : feature.id === "traffic.junction_network" ? "network" : null;
  return <div className="page-stack">
    <section className="panel page-stack">
      <h2>{t("Technology gallery")}</h2>
      <p>{t("Explore the prototype's capabilities and their current limits.")}</p>
      <div className="mesh-feature-grid">{FEATURES.map(item => <button type="button" key={item.id} aria-pressed={selected === item.id} onClick={() => setSelected(item.id)}>
        <strong>{t(FUNCTION_REGISTRY.find(f => f.id === item.id)?.label ?? item.id)}</strong>
        <span>{FUNCTION_REGISTRY.find(f => f.id === item.id)?.area ?? "Unavailable"}</span>
      </button>)}</div>
    </section>
    <section className="panel page-stack">
      <span className="status-pill">{t("Capability status")}: {t(status)}</span>
      <p className="small-note"><strong>{t("Evidence classification")}: </strong>{t(evidenceKind ? "Related executed simulation records may be available; independent validation is not established." : "Capability description only; validation not established.")}</p>
      <h2>{t(registry?.label ?? feature.id)}</h2>
      <dl className="mesh-description"><dt>{t("Problem")}</dt><dd>{t(feature.problem)}</dd><dt>{t("Approach")}</dt><dd>{t(feature.approach)}</dd><dt>{t("Benefit")}</dt><dd>{t(feature.benefit)}</dd></dl>
      <p className="small-note">{t("Capability status comes from the existing function registry. Benefits describe the intended use and require evidence.")}</p>
      <div className="mesh-tool-nav">
        <button type="button" onClick={() => onOpen(feature.inspect)}>{t("Inspect capability")}</button>
        <button type="button" onClick={() => onOpen("network")}>{t("Open network")}</button>
        <button type="button" onClick={() => evidenceKind && onEvidence ? onEvidence(feature.id, evidenceKind) : onOpen("evidence")}>{evidenceKind ? t("Review related simulation records") : t("Review evidence")}</button>
        {!evidenceKind && <p className="small-note">{t("No feature-specific experiment linkage established.")}</p>}
      </div>
    </section>
  </div>;
}
