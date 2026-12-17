import { useState, useEffect } from "react";
import { booleanPreference, readViewPreference, writeViewPreference, VIEW_PREFERENCE_PREFIX } from "./viewPreferences";

export function useBooleanViewPreference(key: string, fallback: boolean) {
  const [value, setValue] = useState(() => booleanPreference(readViewPreference(key), fallback));
  useEffect(() => {
    const read = () => setValue(booleanPreference(readViewPreference(key), fallback));
    const storage = (event: StorageEvent) => { if (event.key === VIEW_PREFERENCE_PREFIX + key || event.key === null) read(); };
    window.addEventListener("storage", storage);
    window.addEventListener("mesh-view-preference", read);
    return () => { window.removeEventListener("storage", storage); window.removeEventListener("mesh-view-preference", read); };
  }, [key, fallback]);
  return [value, (next: boolean) => { writeViewPreference(key,next); window.dispatchEvent(new Event("mesh-view-preference")); setValue(next); }] as const;
}
