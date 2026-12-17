export type TrackingIdentity = {
  source_id: string; frame_number: number; received_at_ms: number; width: number; height: number;
  provenance: string; session_generation?: number | null; source_epoch?: number | null; mode_generation?: number | null;
};
export type ExperimentalTrack = {
  track_id: string; state: "observed" | "predicted" | "missing" | "expired";
  box: number[]; label: string; observed_at_ms: number; observation: TrackingIdentity;
};
export type MotionTrack = {
  track_id: string; trail_px: number[][]; speed_kmh: number | null; speed_uncertainty_kmh?: number | null; waiting_seconds: number | null;
  behavior: string; position_m: number[] | null; uncertainty_m: number | null;
  prediction_px: null | { state: "predicted"; points: number[][]; horizon_ms: number; expires_at_ms: number; uncertainty_m: number | null };
};
export type TrackingAnalytics = {
  state: string; reason?: string | null; calibration_version?: string | null; tracks: MotionTrack[];
  queue: { state: string; count: number | null; length_m: number | null; discharge_count: number | null; count_is_lower_bound?: boolean; observed_contact_span_m?: number | null; discharge_basis?: string; physical_length_state?: string };
  associations: { state: string; pairs: unknown[] }; conflicts: { state: string; advisories: unknown[] };
};
export type ExperimentalTracking = {
  enabled: boolean; experimental: true; authoritative: false; physical_output_allowed: false;
  state: "current" | "unavailable" | "expired" | "disabled"; algorithm: string;
  source_id?: string; model_id?: string; observation?: TrackingIdentity; frame_age_ms?: number;
  error?: string; tracks: ExperimentalTrack[]; analytics?: TrackingAnalytics;
};
