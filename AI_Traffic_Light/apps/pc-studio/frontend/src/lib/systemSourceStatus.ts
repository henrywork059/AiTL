import type { ApiConnectionState, CameraStatus } from "../types";

export function systemSourceStatus(api: ApiConnectionState, camera: Pick<CameraStatus, "simulation_enabled" | "simulation_paused" | "simulation_fault" | "frame_available" | "stale"> | null | undefined) {
  if (api.status !== "connected" || !camera) return { source: "Unavailable", frame: "Unavailable" };
  return {
    source: camera.simulation_enabled ? (camera.simulation_paused ? "Simulation paused" : "Simulation") : "Receiver mode",
    frame: camera.simulation_fault || !camera.frame_available ? "Unavailable" : camera.stale ? "Stale" : "Available",
  };
}
