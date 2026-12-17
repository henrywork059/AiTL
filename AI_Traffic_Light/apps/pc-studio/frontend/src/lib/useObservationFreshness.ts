import { useEffect, useState } from "react";

/** Expire a displayed observation even if the next network request stalls. No polling. */
export function useObservationFreshness(receivedAt: number | null, ageAtReceipt: number | null, limit = 5000): boolean {
  const [, update] = useState(0);
  useEffect(() => {
    if (receivedAt === null || ageAtReceipt === null || !Number.isFinite(ageAtReceipt)) return;
    const remaining = limit - ageAtReceipt - (Date.now() - receivedAt);
    if (remaining < 0) return;
    const timer = window.setTimeout(() => update(n => n + 1), remaining + 1);
    return () => window.clearTimeout(timer);
  }, [receivedAt, ageAtReceipt, limit]);
  if (receivedAt === null || ageAtReceipt === null || !Number.isFinite(ageAtReceipt) || ageAtReceipt < 0) return false;
  const age = ageAtReceipt + Date.now() - receivedAt;
  return age >= 0 && age <= limit;
}
