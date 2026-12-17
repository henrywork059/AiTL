import { usePresentation } from "../lib/PresentationContext";
import { showcaseEvidence, showcaseDecision } from "../lib/showcaseEvidence";
import type { JunctionNetworkOverview, JunctionOverviewNode } from "../types/junctionNetwork";

const labels = {physical_camera:"Live physical-camera observation", simulation:"Simulation observation", manual_test:"Manual test observation", unavailable:"Qualified observation unavailable"} as const;
const textValue = (value: unknown) => typeof value === "string" && value.length ? value : null;
export function PhysicalShowcase({ overview, node, source, statusAvailable, elapsedMs, onVision, onTechnology, onEvidence }: {
  overview: JunctionNetworkOverview | undefined; node: JunctionOverviewNode | undefined; source: string | null;
  statusAvailable: boolean; elapsedMs: number; onVision: () => void; onTechnology: () => void; onEvidence: () => void;
}) {
  const { t } = usePresentation();
  const evidence = showcaseEvidence(overview, node, source, statusAvailable, elapsedMs);
  const decision = showcaseDecision(node, evidence, source);
  const live = evidence !== "unavailable" ? node : undefined;
  const age = live && overview && live.live.source_timestamp_ms !== null ? Math.max(0, overview.generated_at_ms - live.live.source_timestamp_ms + elapsedMs) : null;
  const phase = live?.live.phase ?? null;
  return <section className="panel mesh-showcase" aria-label={t("Physical model demonstration")}>
    <header><div><h2>{t("Physical model demonstration")}</h2><p>{t("Use the physical model first. Simulations are supplementary evidence.")}</p></div>
      <strong className="status-pill" data-evidence={evidence} role="status">{t(labels[evidence])}</strong></header>
    <p className="warning-box">{t("Prototype display only. Physical signal feedback is unavailable; public-road actuation is disabled.")}</p>
    {!statusAvailable && <p className="warning-box" role="status">{t("Camera and warning status unavailable or stale.")}</p>}
    {statusAvailable && node?.warnings.map(warning => <p className="warning-box" key={warning.code + (warning.source_id ?? "")}>{warning.message}</p>)}
    {evidence !== "physical_camera" && <p className="small-note">{t("Physical-camera evidence is not established for this selection. Do not present synthetic or missing data as a live physical demonstration.")}</p>}
    <dl className="mesh-showcase-facts"><div><dt>{t("Junction")}</dt><dd>{node?.label ?? t("Unavailable")}</dd></div>
      <div><dt>{t("Selected source")}</dt><dd>{source ?? t("Unavailable")}</dd></div>
      <div><dt>{t("Observation age")}</dt><dd>{age !== null ? (age/1000).toFixed(1)+" s" : t("Unavailable")}</dd></div>
      <div><dt>{t("Physical confirmation")}</dt><dd>{t("Unavailable")}</dd></div></dl>
    <div className="mesh-showcase-story">
      <section><h3>{t("What happened?")}</h3><p>{live ? <>{t("Vehicles observed")}: {live.live.vehicle.total} · {t("Pedestrians observed")}: {live.live.pedestrian.total}</> : t("Observation unavailable")}</p></section>
      <section><h3>{t("Why?")}</h3><p>{decision ? t(textValue(decision.category)?.replaceAll("_"," ") ?? "Unavailable") : t("Source-qualified decision explanation unavailable.")}</p>{decision && textValue(decision.explanation) && <details><summary>{t("Original controller explanation")}</summary><p>{textValue(decision.explanation)}</p></details>}</section>
      <section><h3>{t("Prototype response")}</h3><p>{phase ? t(phase.replaceAll("_"," ")) : t("Unavailable")}</p><p>{decision && textValue(decision.requested_service) ? t("Active service request")+": "+t(String(decision.requested_service)) : t("No qualified request displayed")}</p></section>
      <section><h3>{t("Technology and intended benefit")}</h3><p>{t("Camera observations and protected timing make prototype decisions inspectable. Benefits are not measured by this display.")}</p></section>
    </div>
    <div className="button-row wrap-row"><button type="button" disabled={!statusAvailable || !node?.source_ids.length} onClick={onVision}>{t("Inspect assigned camera")}</button>
      <button type="button" onClick={onTechnology}>{t("Explore technology")}</button><button type="button" onClick={onEvidence}>{t("Review stored simulation evidence")}</button></div>
  </section>;
}
