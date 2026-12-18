import { useState } from "react";
import { APP_VERSION_LABEL } from "../constants/appNavigation";
import { usePresentation } from "../lib/PresentationContext";
import { Icon } from "./Icon";
import type { ApiConnectionState, CameraStatus, RecentLog } from "../types";

type Props = { apiState: ApiConnectionState; detectionCount: number|null; preview: boolean; cameraStatus?: CameraStatus | null; recentLogs?: RecentLog[] };

export function AppStatusBar({ apiState, detectionCount, preview, cameraStatus, recentLogs }: Props) {
  const [open, setOpen] = useState(false);
  const { t } = usePresentation();
  const available = apiState.status === "connected";
  const frameState = !available || !cameraStatus || cameraStatus.simulation_fault || !cameraStatus.frame_available ? "Unavailable" : cameraStatus.stale ? "Stale" : "Available";
  return <footer className={`status-bar ${open ? "is-open" : ""}`} aria-label="System status">
    <button type="button" className="edge-toggle" aria-label={open ? "Collapse system status" : "Expand system status"} aria-controls="system-status-details" aria-expanded={open} onClick={() => setOpen(!open)}><Icon name="status" /></button>
    <span className="critical-status">{t("Simulation only · Physical outputs unavailable")}</span>
    {!available && <span className="status-pill warning" role="status">API: {apiState.status}</span>}
    {available && cameraStatus?.simulation_fault && <span className="status-pill status-error" role="alert">Simulation fault: {cameraStatus.simulation_fault}</span>}
    <span className="critical-status" role="status">{t("Source")}: {available && cameraStatus ? t(cameraStatus.simulation_enabled ? (cameraStatus.simulation_paused ? "Simulation paused" : "Simulation") : "Receiver mode") : t("Unavailable")}</span>
    <span className="critical-status" role="status">{t("Frame")}: {t(frameState)}</span>
    <div id="system-status-details" className="status-details">
      <span>{APP_VERSION_LABEL}</span><span>API: {apiState.status}</span>
      <span>Last source: {available && cameraStatus ? (cameraStatus.simulation_enabled ? "Simulation" : "Receiver") : "Unavailable"}</span>
      <span>Last frame: {available && cameraStatus && !cameraStatus.simulation_fault ? (cameraStatus.frame_available ? (cameraStatus.stale ? "Stale" : "Available") : "Unavailable") : "Unavailable"}</span>
      <span>Preview detections: {available && preview && detectionCount!==null ? detectionCount : "Unavailable"}</span>
      <span>AI model: Unavailable</span><span>Recent errors: {available && recentLogs ? recentLogs.filter(log => log.level === "error").length : "Unavailable"}</span>
      <span>CPU / RAM: Unavailable</span>
    </div>
  </footer>;
}
