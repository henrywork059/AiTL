import { useState } from "react";
import { APP_VERSION_LABEL } from "../constants/appNavigation";
import { Icon } from "./Icon";
import type { ApiConnectionState, CameraStatus, RecentLog } from "../types";

type Props = { apiState: ApiConnectionState; detectionCount: number; preview: boolean; cameraStatus?: CameraStatus | null; recentLogs?: RecentLog[] };

export function AppStatusBar({ apiState, detectionCount, preview, cameraStatus, recentLogs }: Props) {
  const [open, setOpen] = useState(false);
  const available = apiState.status === "connected";
  return <footer className={`status-bar ${open ? "is-open" : ""}`} aria-label="System status">
    <button type="button" className="edge-toggle" aria-label="Expand system status" aria-expanded={open} onClick={() => setOpen(!open)}><Icon name="status" /></button>
    <span className="critical-status">Simulation only · Physical outputs unavailable</span>
    {!available && <span className="status-pill warning" role="status">API: {apiState.status}</span>}
    <div className="status-details">
      <span>{APP_VERSION_LABEL}</span><span>API: {apiState.status}</span>
      <span>Source: {available && cameraStatus ? (cameraStatus.simulation_enabled ? "Simulation" : "Receiver") : "Unavailable"}</span>
      <span>Device frames: {available && cameraStatus ? (cameraStatus.frame_available ? "Available" : "Unavailable") : "Unavailable"}</span>
      <span>{preview ? "Preview detections" : "Mock detections"}: {available ? detectionCount : "Unavailable"}</span>
      <span>AI model: Unavailable</span><span>Recent errors: {available && recentLogs ? recentLogs.filter(log => log.level === "error").length : "Unavailable"}</span>
      <span>CPU / RAM: Unavailable</span>
    </div>
  </footer>;
}
