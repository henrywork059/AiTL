// Compare configuration values independently of JSON object key order.
function ordered(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(ordered);
  if (value && typeof value === "object") {
    const object = value as Record<string, unknown>;
    return Object.fromEntries(Object.keys(object).sort().map(key => [key, ordered(object[key])]));
  }
  return value;
}
export function sameConfig(a: unknown, b: unknown): boolean { return JSON.stringify(ordered(a)) === JSON.stringify(ordered(b)); }
