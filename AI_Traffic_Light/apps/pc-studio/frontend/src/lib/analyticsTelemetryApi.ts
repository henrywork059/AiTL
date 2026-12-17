import { API_BASE } from "../api";
import { requestJsonStrict } from "./apiClient";
import type { ControllerTelemetry, ControllerTelemetrySample } from "../types";

type ArchivedSession = { session: string; interval_ms: number; retained_samples: number;
  oldest_timestamp_ms: number; newest_timestamp_ms: number };
type ArchiveStatus = { available: boolean; capacity: number; sessions: ArchivedSession[];
  retained_samples?: number; retained_session_count?: number; session_list_limit?: number;
  write_failures_current_session?: number; last_write_failed?: boolean; reason?: string };
type HistoricalSample = ControllerTelemetrySample & { source_timestamp_ms?: number | null; source_frame_number?: number | null };
export type AnalyticsTelemetry = Omit<ControllerTelemetry, "interval_ms" | "persistent" | "samples"> & {
  interval_ms: number | null; persistent: boolean; samples: HistoricalSample[];
  current_session?: string; retained_samples?: number; archive?: ArchiveStatus;
};

export async function fetchAnalyticsTelemetry(session: string, signal?: AbortSignal): Promise<AnalyticsTelemetry> {
  const params = session ? "?" + new URLSearchParams({session}).toString() : "";
  const result = await requestJsonStrict<AnalyticsTelemetry>(API_BASE + "/api/traffic/controller-telemetry" + params, {signal,cache:"no-store"});
  if (!Array.isArray(result.samples) || typeof result.session !== "string" || (session && result.session !== session))
    throw new Error("Requested controller session was not returned.");
  return result;
}
