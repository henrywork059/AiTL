import type { FeatureSnapshot } from "../lib/featureSnapshot";
import { useState } from "react";
import { usePresentation } from "../lib/PresentationContext";
import { FUNCTION_REGISTRY } from "../constants/functionRegistry";
import type { AppPageId } from "../types/app";

import { FEATURES } from "../lib/technologyFeatures";
import { FeatureEvidence } from "../components/FeatureEvidence";
import type { InspectionSelection } from "../lib/inspectionSelection";

export function TechnologyWorkspace({ onOpen, onEvidence, inspection, onInspection, onRecord, onSnapshot }: { onSnapshot?:(snapshot:FeatureSnapshot)=>void; onRecord?:(kind:"model"|"capture",id:string)=>void; onOpen: (page: AppPageId) => void; onEvidence?: (feature: string, kind: "single" | "network", runId?:string) => void; inspection?:InspectionSelection|null; onInspection?:(value:InspectionSelection)=>void }) {
  const { t } = usePresentation();
  const [selected, setSelected] = useState(FEATURES[0].id);
  const feature = FEATURES.find(item => item.id === selected)!;
  const registry = FUNCTION_REGISTRY.find(item => item.id === feature.id);
  const status = registry?.status === "later" || registry?.status === "planned" ? "Planned" :
    registry?.status === "placeholder" ? "Foundation" : feature.id.startsWith("traffic.experiment") || feature.id.startsWith("camera.simulation") || ["traffic.signal_timing","traffic.adaptive_rules","traffic.rule_test","traffic.decide","traffic.live_signal"].includes(feature.id) ? "Simulation only" : registry?.status === "implemented" ? "Implemented" : "Unavailable";
  const evidenceKind = feature.id.startsWith("traffic.experiment") || feature.id === "traffic.adaptive_rules" || feature.id === "traffic.signal_timing" ? "single" : feature.id === "traffic.junction_network" ? "network" : null;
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
      <p className="small-note">Registry ID: {feature.id} · Source status: {registry?.status ?? "Unavailable"}</p>
      <FeatureEvidence key={JSON.stringify([feature.id,inspection?.id,inspection?.preferredSourceId,inspection?.sourceIds])} feature={feature.id} onSnapshot={onSnapshot} onRecord={onRecord} inspection={inspection} onInspection={onInspection?value=>{onInspection(value);onOpen(feature.inspect);}:undefined} onExactRun={onEvidence?id=>onEvidence(feature.id,"single",id):undefined} />
      <h2>{t(registry?.label ?? feature.id)}</h2>
      <dl className="mesh-description"><dt>{t("Problem")}</dt><dd>{t(feature.problem)}</dd><dt>{t("Approach")}</dt><dd>{t(feature.approach)}</dd><dt>{t("Benefit")}</dt><dd>{t(feature.benefit)}</dd></dl>
      <p className="small-note">{t("Capability status comes from the existing function registry. Benefits describe the intended use and require evidence.")} Runtime availability must be checked in the owning workspace; implementation status is not validation.</p>
      <div className="mesh-tool-nav">
        <button type="button" onClick={() => onOpen(feature.inspect)}>{t("Inspect capability")}</button>
        <button type="button" onClick={() => onOpen("network")}>{t("Open network")}</button>
        <button type="button" onClick={() => evidenceKind && onEvidence ? onEvidence(feature.id, evidenceKind) : onOpen("evidence")}>{evidenceKind ? t("Review related simulation records") : t("Review evidence")}</button>
        {!evidenceKind && <p className="small-note">{t("No feature-specific experiment linkage established.")}</p>}
      </div>
    </section>
  </div>;
}
