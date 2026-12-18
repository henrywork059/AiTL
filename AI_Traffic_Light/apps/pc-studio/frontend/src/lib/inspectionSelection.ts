export type InspectionSelection = { id: string; sourceIds: string[]; preferredSourceId: string | null };
export function chooseInspectionSource(ids: string[], preferred: string | null | undefined, primary?: string | null): string | null {
  return preferred && ids.includes(preferred) ? preferred : primary && ids.includes(primary) ? primary : ids[0] ?? null;
}
export function inspectionSelection(node: { id: string; source_ids: string[]; primary_source_id?: string | null }, prior: InspectionSelection | null): InspectionSelection {
  return { id: node.id, sourceIds: [...node.source_ids], preferredSourceId: chooseInspectionSource(node.source_ids, prior?.id === node.id ? prior.preferredSourceId : null, node.primary_source_id) };
}
export function sameInspection(a: InspectionSelection | null, b: InspectionSelection | null): boolean {
  return a === b || Boolean(a && b && a.id === b.id && a.preferredSourceId === b.preferredSourceId && JSON.stringify(a.sourceIds) === JSON.stringify(b.sourceIds));
}

/** A source change cannot introduce an unassigned source into shared inspection. */
export function selectInspectionSource(selection: InspectionSelection, sourceId: string): InspectionSelection {
  if (!selection.sourceIds.includes(sourceId) || selection.preferredSourceId === sourceId) return selection;
  return {...selection, preferredSourceId: sourceId};
}
