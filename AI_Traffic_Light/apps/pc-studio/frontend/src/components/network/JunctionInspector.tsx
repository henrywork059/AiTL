import { useState } from "react";
import { DecisionEvidenceDetails } from "../DecisionEvidenceDetails";
import { phaseAspects } from "../../lib/networkMapModel";
import { qualifiedDecisionContext } from "../../lib/networkObservation";
import { usePresentation } from "../../lib/PresentationContext";
import type { JunctionOverviewNode, JunctionLink } from "../../types/junctionNetwork";

export function JunctionInspector({ node, current, statusAvailable, links, onVision, onConfigure, onAnalytics }: {
  node: JunctionOverviewNode | undefined; current: boolean; statusAvailable: boolean; links: JunctionLink[];
  onVision: () => void; onConfigure: () => void; onAnalytics: () => void;
}) {
  const { t } = usePresentation();
  const [collapsed, setCollapsed] = useState(false);
  if (collapsed) return <aside className="panel mesh-inspector"><button type="button" aria-expanded={false} aria-label="Expand junction inspector" onClick={() => setCollapsed(false)}>{node?.label ?? t("Junction inspection")} · {t("Expand")}</button><p className="small-note">{statusAvailable ? (current ? t("Source") + ": " + (node?.live.source_id ?? t("Unavailable")) : t("Observation unavailable")) : t("Unavailable")}</p>{!statusAvailable ? <p className="warning-box" role="status">{t("Camera and warning status unavailable or stale.")}</p> : node?.warnings.map(warning => <p key={warning.code + (warning.source_id ?? "")} className="warning-box">{warning.message}</p>)}</aside>;
  if (!node) return <aside className="panel mesh-inspector"><h2>{t("Junction inspection")}</h2><p>{t("Select a junction on the map.")}</p></aside>;
  const live = node.live;
  const aspects = phaseAspects(current ? live.phase : null);
  const kinds = [...new Set(node.cameras.map(camera => camera.kind))];
  const related = links.filter(link => link.source_intersection_id === node.id || link.destination_intersection_id === node.id);
  return <aside className="panel mesh-inspector">
    <div className="panel-header"><div><h2>{node.label}</h2><p className="small-note"><code>{node.id}</code></p></div><button type="button" aria-expanded={true} aria-label="Collapse junction inspector" onClick={() => setCollapsed(true)}>{t("Collapse")}</button></div>
    <p className="status-pill muted">{current ? t(live.observation_provenance.replaceAll("_", " ")) : t("Observation unavailable")}</p>
    <dl className="mesh-facts">
      <div><dt>{t("Source")}</dt><dd>{current ? live.source_id : t("Unavailable")}</dd></div>
      <div><dt>{t(live.decision_context?.output_kind === "recommendation_only" ? "Recommended phase" : "Prototype phase")}</dt><dd>{current ? t(live.phase?.replaceAll("_", " ") ?? "Unavailable") : t("Unavailable")}</dd></div>
      <div><dt>{t("Prototype vehicle lamp")}</dt><dd>{t(aspects.vehicle ?? "Unavailable")}</dd></div>
      <div><dt>{t("Prototype pedestrian lamp")}</dt><dd>{t(current && live.phase === "pedestrian_flashing" ? "Flashing clearance" : aspects.pedestrian ?? "Unavailable")}</dd></div>
      <div><dt>{t("Vehicle demand")}</dt><dd>{current ? `${live.vehicle.total} observed · ${live.vehicle.waiting} waiting` : t("Unavailable")}</dd></div>
      <div><dt>{t("Pedestrian demand")}</dt><dd>{current ? `${live.pedestrian.total} observed · ${live.pedestrian.waiting} waiting · ${live.pedestrian.crossing} crossing` : t("Unavailable")}</dd></div>
      <div><dt>{t("Decision")}</dt><dd>{current ? live.decision?.replaceAll("_", " ") ?? t("Unavailable") : t("Unavailable")}</dd></div>
    </dl>
    {current && live.decision_reason && <p className="mesh-decision-reason">{live.decision_reason}</p>}
    <DecisionEvidenceDetails context={qualifiedDecisionContext(node, current)} />
    <p className="small-note">{t("Phase is a prototype controller display. Physical signal feedback is unavailable.")}</p>
    <dl className="mesh-facts"><div><dt>{t("Configured signal profile")}</dt><dd>{node.signal_profile}</dd></div><div><dt>{t("Primary assigned source")}</dt><dd>{node.primary_source_id ?? t("Unavailable")}</dd></div><div><dt>{t("Physical command")}</dt><dd>{t("Disabled")}</dd></div><div><dt>{t("Physical confirmation")}</dt><dd>{t("Unavailable")}</dd></div></dl>
    <h3>{t("Observed classes")}</h3>
    {current && live.class_counts != null ? <ul className="mesh-source-list">{Object.entries(live.class_counts).sort(([a],[b])=>a.localeCompare(b)).map(([name,count])=><li key={name}><strong>{name}</strong><span>{count}</span></li>)}{!Object.keys(live.class_counts).length && <li>No objects observed.</li>}</ul> : <p className="small-note">{t("Unavailable")}</p>}
    <p className="small-note">Single-source detections, excluding ignore zones; not unique passages.</p>
    <h3>Queue-region candidates</h3>
    {current && live.queue ? <div className="table-scroll"><table className="data-table"><thead><tr><th>Region</th><th>Present</th><th>Stationary candidates</th></tr></thead><tbody>{Object.entries(live.queue).map(([id,q])=><tr key={id}><td>{id}</td><td>{q.sampled_presence}</td><td>{q.stationary_candidates}</td></tr>)}</tbody></table></div> : <p className="small-note">{t("Unavailable")}</p>}
    <p className="small-note">Stationarity is image-plane evidence, not calibrated speed or confirmed waiting.</p>
    <h3>{t("Assigned sources")}</h3>
    <p className="small-note">{kinds.length > 1 ? "Mixed source assignments" : kinds[0]?.replaceAll("_"," ") ?? "No assigned source"} · configured, not simultaneous inference.</p>
    {node.cameras.length ? <ul className="mesh-source-list">{node.cameras.map(camera => <li key={camera.source_id}>
      <strong>{camera.source_id}</strong><span>{camera.kind.replaceAll("_", " ")} · {statusAvailable ? camera.state : "Status unavailable"}</span>
    </li>)}</ul> : <p className="small-note">{t("No sources assigned.")}</p>}
    <h3>{t("Logical links")}</h3>
    <p className="small-note">{related.length ? related.map(link => `${link.source_intersection_id} (${link.source_approach}) → ${link.destination_intersection_id} (${link.destination_approach}) · ${link.travel_time_seconds}s configured${link.enabled ? "" : " (disabled)"}`).join(" · ") : "No configured links."} {t("Configured links do not establish live cooperation.")}</p>
    {!statusAvailable && <p className="warning-box" role="status">{t("Camera and warning status unavailable or stale.")}</p>}
    {statusAvailable && node.warnings.map(warning => <p key={warning.code + (warning.source_id ?? "")} className="warning-box">{warning.message}</p>)}
    <div className="button-row wrap-row">
      <button type="button" onClick={onVision} disabled={!node.source_ids.length}>{t("Vision")}</button>
      <button type="button" onClick={onAnalytics}>{t("Analytics")}</button>
      <button type="button" onClick={onConfigure}>{t("Configure")}</button>
    </div>
  </aside>;
}
