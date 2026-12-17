import { usePresentation } from "../lib/PresentationContext";
const record = (value: unknown): Record<string, unknown> => value && typeof value === "object" && !Array.isArray(value) ? value as Record<string, unknown> : {};
const display = (value: unknown) => typeof value === "boolean" ? (value ? "Yes" : "No") : typeof value === "number" && Number.isFinite(value) ? String(value) : typeof value === "string" && value ? value.replaceAll("_", " ") : "Unavailable";
export function DecisionEvidenceDetails({ context, expanded = false }: { context: Record<string, unknown> | null; expanded?: boolean }) {
  const { t } = usePresentation();
  if (!context) return <p className="small-note">{t("Source-qualified decision explanation unavailable.")}</p>;
  const constraints = record(context.constraints), timing = record(context.timing), scenario = record(context.scenario), emergency = record(context.emergency_context), pedestrians=record(context.pedestrian_context), vehicles=record(context.vehicle_context);
  const fields = [
    ["Recommended phase", context.recommended_phase], ["Output kind", context.output_kind], ["Physical confirmation", context.physical_confirmation], ["Prototype phase", context.phase],
    ["Ranked scenario ID", scenario.id], ["Ranked scenario", scenario.label], ["Recorded waiting pedestrians", pedestrians.waiting], ["Recorded crossing pedestrians", pedestrians.crossing], ["Recorded waiting vehicles", vehicles.waiting], ["Recorded vehicle total", vehicles.total], ["Manual accessibility test", pedestrians.manual_accessibility_test], ["Manual test input active", context.manual_test_input_active], ["Active service request", context.requested_service],
    ["Controller mode", constraints.mode], ["Active controller profile", constraints.active_profile],
    ["Dry run", constraints.dry_run], ["Data fresh", constraints.data_fresh],
    ["Incident hold", constraints.incident_hold], ["Prototype emergency priority", emergency.active], ["Prototype emergency source", emergency.source], ["Pedestrian clearance", constraints.pedestrian_clear],
    ["Vehicle permission", constraints.vehicle_go], ["Pedestrian permission", constraints.pedestrian_walk],
    ["Next phase", constraints.next_phase], ["Minimum phase (s)", constraints.phase_min_seconds],
    ["Maximum phase (s)", constraints.phase_max_seconds], ["Cycle phase cap (s)", constraints.cycle_phase_cap_seconds], ["Maximum cycle (s)", constraints.max_cycle_seconds],
    ["Base duration (s)", timing.base_duration_seconds], ["Effective duration (s)", timing.effective_duration_seconds],
    ["Remaining (s)", timing.seconds_remaining], ["Fallback reason", constraints.fallback_reason]
  ] as const;
  return <details open={expanded || undefined}><summary>{t("Decision and safety constraints")}</summary>
    <dl className="mesh-description">{fields.map(([label,value]) => <div key={label}><dt>{t(label)}</dt><dd>{t(display(value))}</dd></div>)}</dl>
    {Array.isArray(scenario.conditions) && scenario.conditions.length > 0 && <details><summary>{t("Recorded winning conditions")}</summary><pre>{JSON.stringify(scenario.conditions,null,2)}</pre></details>}
    {Array.isArray(context.arbitration) && <details><summary>Recorded candidate arbitration</summary><p className="small-note">Producer-reported eligibility, rank, conditions and suppression. This snapshot does not establish causal physical execution.</p><pre>{JSON.stringify(context.arbitration,null,2)}</pre></details>}
    <p className="small-note">{t("Reported prototype policy; permissions do not confirm physical output.")}</p>
  </details>;
}
