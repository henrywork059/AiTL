// Only view preferences: never persist assignments, credentials, frames or control state.
export const VIEW_PREFERENCE_PREFIX = "mesh.view.v1.";
export function preferenceId(value: unknown): string | null {
  return typeof value === "string" && /^[A-Za-z0-9_.:-]{1,128}$/.test(value) ? value : null;
}
export function inspectionPreference(value: unknown): {id: string; preferredSourceId: string | null} | null {
  if (!value || typeof value !== "object") return null;
  const item = value as Record<string, unknown>;
  const id = preferenceId(item.id);
  return id ? {id, preferredSourceId: preferenceId(item.preferredSourceId)} : null;
}
export function languagePreference(value: unknown): "en" | "zh-Hant" { return value === "zh-Hant" ? "zh-Hant" : "en"; }
export function booleanPreference(value: unknown, fallback: boolean): boolean { return typeof value === "boolean" ? value : fallback; }
export function readViewPreference(key: string): unknown {
  try { const raw = localStorage.getItem(VIEW_PREFERENCE_PREFIX + key); return raw && raw.length <= 1024 ? JSON.parse(raw) : null; } catch { return null; }
}
export function writeViewPreference(key: string, value: unknown): void {
  try { localStorage.setItem(VIEW_PREFERENCE_PREFIX + key, JSON.stringify(value)); } catch { /* Preferences are optional. */ }
}
