/** Preserve existing accessible descriptions when adding the shared tooltip. */
export function tooltipDescription(existing: string | null): string {
  return [...new Set([...(existing ?? "").split(/\s+/).filter(Boolean), "mesh-tooltip"])].join(" ");
}
export function notificationPaused(hovered: boolean, focused: boolean): boolean {
  return hovered || focused;
}
