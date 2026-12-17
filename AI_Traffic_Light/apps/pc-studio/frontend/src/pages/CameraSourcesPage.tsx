import { useDraftExitGuard } from "../lib/useDraftExitGuard";
import { sameConfig } from "../lib/configComparison";
import { apiErrorMessage } from "../lib/apiClient";
import { confirmAction } from "../components/Overlays";
import { useRef, useState } from "react";
import { API_BASE } from "../api";
import { FunctionChecklist } from "../components/FunctionChecklist";
import { SimulationControls } from "../components/SimulationControls";
import { SimulationCamera3D } from "../components/SimulationCamera3D";
import { NativeProjectionView } from "../components/NativeProjectionView";
import {
  connectRemoteCamera,
  DEFAULT_REMOTE_CAMERA_SETTINGS,
  deleteRemoteCamera,
  disconnectRemoteCamera,
  fetchRemoteCameraStatus,
  liveCameraMjpegUrl,
  refreshCameraAfterRemoteChange,
  saveRemoteCamera,
  saveSimulationCamera,
  selectRemoteCamera,
  startRemoteCamera,
  stopRemoteCamera,
  type RemoteCameraProfile,
  type RemoteCameraSettings,
  type RemoteCameraStatus,
  type RemoteFrameSize,
} from "../lib/remoteCameraApi";
import { useSerialPolling } from "../lib/useSerialPolling";
import { matchesSelectedCameraFrame } from "../lib/cameraPreviewState";
import type { CameraStatus } from "../types";

type Props = {
  status: CameraStatus | null;
  showSimulationTools: boolean;
  onSimulationChange: (enabled: boolean) => void;
  onStatusChange: (status: CameraStatus | null) => void;
  changingMode: boolean;
  view?: "sources" | "settings";
};

const FRAME_SIZES: RemoteFrameSize[] = ["QQVGA", "HQVGA", "QVGA", "CIF", "VGA", "SVGA", "XGA", "SXGA", "UXGA"];
const FRAME_SIZE_DIMENSIONS: Record<RemoteFrameSize, string> = {
  QQVGA: "160 × 120",
  HQVGA: "240 × 176",
  QVGA: "320 × 240",
  CIF: "400 × 296",
  VGA: "640 × 480",
  SVGA: "800 × 600",
  XGA: "1024 × 768",
  SXGA: "1280 × 1024",
  UXGA: "1600 × 1200",
};
const NEW_CAMERA = "__new_camera__";

function formatAge(ageMs: number | null): string {
  if (ageMs === null) return "No frame received";
  if (ageMs < 1000) return `${ageMs} ms ago`;
  return `${(ageMs / 1000).toFixed(1)} s ago`;
}

function numberValue(value: string): number {
  return value.trim() === "" ? Number.NaN : Number(value);
}

function validateSetup(host: string, sourceId: string, targetFps: number, settings: RemoteCameraSettings, cameras: RemoteCameraProfile[], editingId: string | null): string | null {
  const address = host.trim();
  const id = sourceId.trim();
  const octets = address.split(".");
  if (octets.length !== 4 || octets.some((part) => !/^(0|[1-9][0-9]{0,2})$/.test(part) || Number(part) > 255)) {
    return "Enter a literal private IPv4 address, for example 192.168.1.87.";
  }
  const [a, b] = octets.map(Number);
  if (!(a === 10 || (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168))) {
    return "Use a private LAN IP address (10/8, 172.16/12 or 192.168/16).";
  }
  if (!/^[A-Za-z0-9._-]{1,64}$/.test(id) || id === NEW_CAMERA ||
      ["simulation_camera", "simulation_camera_b", "simulation_camera_c", "simulation_camera_d"].includes(id)) {
    return "Use a unique source ID (1–64 letters, digits, dots, dashes or underscores).";
  }
  if (cameras.some((camera) => camera.source_id !== editingId && camera.source_id === id)) {
    return "That source ID is already saved. Select its existing profile instead.";
  }
  if (cameras.some((camera) => camera.source_id !== editingId && camera.host === address)) {
    return "That IP address is already assigned to another saved camera.";
  }
  if (!FRAME_SIZES.includes(settings.frame_size)) return "Select a supported frame size.";
  const ranges: Array<[string, number, number, number]> = [
    ["Target FPS", targetFps, 1, 30], ["JPEG quality", settings.jpeg_quality, 4, 63],
    ["Brightness", settings.brightness, -2, 2], ["Contrast", settings.contrast, -2, 2],
    ["Saturation", settings.saturation, -2, 2], ["Special effect", settings.special_effect, 0, 6],
    ["White balance mode", settings.wb_mode, 0, 4], ["AE level", settings.ae_level, -2, 2],
    ["AEC value", settings.aec_value, 0, 1200], ["AGC gain", settings.agc_gain, 0, 30],
    ["Gain ceiling", settings.gainceiling, 0, 6],
  ];
  for (const [label, value, min, max] of ranges) {
    if (!Number.isInteger(value) || value < min || value > max) return `${label} must be an integer from ${min} to ${max}.`;
  }
  return null;
}

function cameraIndicator(camera: RemoteCameraProfile): { label: string; tone: string } {
  if (camera.kind === "simulation") return camera.streaming ? { label: "Simulating", tone: "status-implemented" } : { label: "Saved", tone: "muted" };
  const health = camera.device_contract?.health.state;
  if (health === "stale") return { label: "Stale", tone: "status-error" };
  if (health === "waiting_for_frame") return { label: "Waiting for frame", tone: "status-planned" };
  if (health === "error") return { label: "Error", tone: "status-error" };
  if (camera.streaming) {
    if (camera.paused_for_simulation) return { label: "Paused", tone: "status-planned" };
    return camera.stream_connected
      ? { label: "Streaming", tone: "status-implemented" }
      : { label: "Reconnecting", tone: "status-planned" };
  }
  if (camera.connected) {
    return camera.device_reachable
      ? { label: "Connected", tone: "status-info" }
      : { label: "Unreachable", tone: "status-error" };
  }
  return camera.last_error
    ? { label: "Error", tone: "status-error" }
    : { label: "Saved", tone: "muted" };
}

export function CameraSourcesPage({ status, showSimulationTools, onSimulationChange, onStatusChange, changingMode, view = "sources" }: Props) {
  const cameraSettingsView = view === "settings";
  // Simulation tools open the isolated SUMO workspace first; camera settings keep their source.
  const [nativePreview,setNativePreview]=useState(true);
  const [nativeSource,setNativeSource]=useState("simulation_camera");
  const isolatedNative=showSimulationTools&&!cameraSettingsView&&nativePreview;
  const [remote, setRemote] = useState<RemoteCameraStatus | null>(null);
  const [selectedId, setSelectedId] = useState(NEW_CAMERA);
  const [host, setHost] = useState("");
  const [newCameraType, setNewCameraType] = useState<"esp32" | "simulation">("esp32");
  const [sourceId, setSourceId] = useState("esp32_cam_01");
  const [targetFps, setTargetFps] = useState(15);
  const [settings, setSettings] = useState<RemoteCameraSettings>({ ...DEFAULT_REMOTE_CAMERA_SETTINGS });
  const [busy, setBusy] = useState(false);
  const [remoteMessage, setRemoteMessage] = useState<string | null>(null);
  const [remoteError, setRemoteError] = useState<string | null>(null);
  const initializedRef = useRef(false);
  const busyRef = useRef(false);
  const actionEpochRef = useRef(0);
  const [pollError, setPollError] = useState<string | null>(null);

  function loadSelectedProfile(next: RemoteCameraStatus) {
    setPollError(null);
    setRemote(next);
    const profile = next.cameras.find((camera) => camera.source_id === next.active_source_id);
    if (!profile) {
      setSelectedId(NEW_CAMERA);
      return;
    }
    setSelectedId(profile.source_id);
    setNewCameraType(profile.kind);
    setHost(profile.host);
    setSourceId(profile.source_id);
    setTargetFps(profile.target_fps);
    setSettings(profile.settings);
  }

  function resetNewCamera(nextNumber?: number) {
    let suffix = Math.max(1, nextNumber ?? 1);
    const usedIds = new Set(remote?.cameras.map((camera) => camera.source_id) ?? []);
    while (usedIds.has(`esp32_cam_${String(suffix).padStart(2, "0")}`)) suffix += 1;
    setSelectedId(NEW_CAMERA);
    setNewCameraType("esp32");
    setHost("");
    setSourceId(`esp32_cam_${String(suffix).padStart(2, "0")}`);
    setTargetFps(15);
    setSettings({ ...DEFAULT_REMOTE_CAMERA_SETTINGS });
    setRemoteError(null);
    setRemoteMessage("Choose ESP32-CAM or a mirrored simulation pair.");
  }

  useSerialPolling(
    async (context) => {
      if (busyRef.current || changingMode) return;
      const epoch = actionEpochRef.current;
      try {
        const next = await fetchRemoteCameraStatus(context.signal);
        if (!context.isCurrent() || busyRef.current || epoch !== actionEpochRef.current) return;
        setPollError(null);
        if (!initializedRef.current) {
          loadSelectedProfile(next);
          initializedRef.current = true;
        } else {
          setRemote(next);
        }
      } catch (error) {
        if (context.isCurrent() && !busyRef.current && epoch === actionEpochRef.current) {
          setPollError(apiErrorMessage(error, "Camera status unavailable."));
        }
      }
    },
    1000,
    { enabled: !busy && !changingMode, onError: () => undefined },
  );

  const selectedSaved = selectedId !== NEW_CAMERA;
  const selectedProfile = selectedSaved
    ? remote?.cameras.find((camera) => camera.source_id === selectedId) ?? null
    : null;
  const setupDirty=Boolean(selectedProfile ? selectedProfile.kind!=="simulation" && (selectedProfile.host!==host || selectedProfile.target_fps!==targetFps || !sameConfig(selectedProfile.settings,settings)) : host.trim());
  useDraftExitGuard(setupDirty || busy);
  const selectedSimulation = selectedProfile?.kind === "simulation";
  const visibleCameras = remote?.cameras.filter((camera) => showSimulationTools || camera.kind !== "simulation") ?? [];
  const effectiveCameraType = showSimulationTools ? newCameraType : "esp32";
  const firstSimulationPairSaved = remote?.cameras.some((camera) => camera.source_id === "simulation_camera_b") ?? false;
  const secondSimulationPairSaved = remote?.cameras.some((camera) => camera.source_id === "simulation_camera_d") ?? false;
  const nextSimulationPair: 1 | 2 = firstSimulationPairSaved ? 2 : 1;
  const selectedStreaming = Boolean(selectedProfile?.streaming);
  const registryCurrent = Boolean(remote && !pollError && !busy && !changingMode);
  const selectedActive = Boolean(registryCurrent && selectedProfile && remote?.active_source_id === selectedId);
  const statusMatchesSelected = matchesSelectedCameraFrame(status, selectedId, selectedSimulation ? "simulation" : "esp32");
  const setupError = effectiveCameraType === "esp32" && !selectedSimulation
    ? validateSetup(host, sourceId, targetFps, settings, remote?.cameras ?? [], selectedSaved ? selectedId : null)
    : null;
  const addressChanged = Boolean(selectedProfile && host.trim() !== selectedProfile.host);
  const readyToStart = Boolean(selectedActive && selectedProfile?.connected && selectedProfile.device_reachable
    && !selectedStreaming && !setupError && !addressChanged);
  const health = selectedProfile?.device_contract?.health;
  const selectedIndicator = selectedProfile ? cameraIndicator(selectedProfile) : null;
  const connectionHint = selectedSimulation ? null : !selectedSaved
    ? "Save or connect a valid private-LAN camera profile."
    : !selectedActive
      ? "Select this saved camera again to make it the active source."
      : health?.state === "error" || health?.state === "unreachable"
        ? selectedStreaming
          ? "Automatic transport recovery is active. Stop Stream before retrying the control connection."
          : "Check ESP power, its current IP and the PC's Wi-Fi/LAN, then Retry connection."
        : health?.state === "stale" || health?.state === "reconnecting" || health?.state === "waiting_for_frame"
          ? "No fresh frames yet. Check the ESP stream and network; stop the stream before reconnecting."
          : health?.state === "paused"
            ? "Physical image transfer is paused during simulation."
            : addressChanged ? "Save or connect the changed IP before starting a stream."
            : health?.state === "connected" ? "Control connected. Start Stream to receive images."
            : health?.state === "not_connected" ? "Connect to the saved ESP first." : null;
  const backgroundStreams = registryCurrent ? remote?.cameras.filter((camera) => camera.kind === "esp32" && camera.streaming && !camera.paused_for_simulation && camera.source_id !== remote.active_source_id).length ?? 0 : 0;
  const deviceEffectiveQuality = typeof remote?.device?.effective_jpeg_quality === "number" ? remote.device.effective_jpeg_quality : null;
  const deviceConfiguredQuality = typeof remote?.device?.configured_jpeg_quality === "number" ? remote.device.configured_jpeg_quality : null;
  const deviceSendEwma = typeof remote?.device?.send_ewma_ms === "number" ? remote.device.send_ewma_ms : null;
  const deviceQualityPreserving = remote?.device?.quality_preserving_transport === true;
  const deviceEffectiveFrameSize = typeof remote?.device?.effective_frame_size === "string" ? remote.device.effective_frame_size : null;
  const deviceConfiguredFrameSize = typeof remote?.device?.configured_frame_size === "string" ? remote.device.configured_frame_size : null;
  const deviceWifiRssi = typeof remote?.device?.rssi === "number" ? remote.device.rssi : null;
  const deviceWifiBssid = typeof remote?.device?.wifi_bssid === "string" ? remote.device.wifi_bssid : null;
  const deviceWifiChannel = typeof remote?.device?.wifi_channel === "number" ? remote.device.wifi_channel : null;
  const deviceWifiDisconnects = typeof remote?.device?.wifi_disconnects === "number" ? remote.device.wifi_disconnects : null;
  const deviceWifiReconnects = typeof remote?.device?.wifi_reconnects === "number" ? remote.device.wifi_reconnects : null;
  const deviceTransportSlowFrames = typeof remote?.device?.transport_slow_frames === "number" ? remote.device.transport_slow_frames : null;
  const selectedFrameAvailable = Boolean(
    status?.frame_available && !status.stale && !status.simulation_fault && !busy && !changingMode
      && (cameraSettingsView ? selectedActive && statusMatchesSelected : status.simulation_enabled || !remote?.active_source_id || status.active_source_id === remote.active_source_id),
  );
  // The Settings preview must never display a simulation or stale frame as the selected ESP.
  const imageUrl = busy || changingMode || status?.simulation_fault || (selectedSimulation && !showSimulationTools) ? null : cameraSettingsView
    ? selectedSimulation && status?.simulation_enabled && selectedActive && statusMatchesSelected
      ? liveCameraMjpegUrl()
      : selectedSaved && !selectedSimulation && selectedStreaming && !status?.simulation_enabled && selectedActive && statusMatchesSelected
        && !selectedProfile?.paused_for_simulation && selectedProfile?.device_contract?.health.frame_fresh === true
        ? liveCameraMjpegUrl()
        : null
    : status?.simulation_enabled
      ? liveCameraMjpegUrl()
      : !pollError && selectedFrameAvailable
        ? `${API_BASE}/api/camera/frame?v=${status?.frame_number ?? 0}`
        : null;

  const use3dPreview = Boolean(showSimulationTools && status?.simulation_enabled && !status.simulation_fault && !busy && !changingMode && (cameraSettingsView ? selectedSimulation && selectedActive && statusMatchesSelected : true));
  const sceneSourceId = cameraSettingsView ? selectedId : status?.active_source_id ?? "simulation_camera";

  const statusLabel = cameraSettingsView
    ? busy || changingMode ? "changing source" : pollError ? "status unavailable" : !selectedSaved ? "new camera draft" : !selectedActive ? "select saved camera" : selectedIndicator?.label ?? "checking"
    : !status
    ? "checking"
    : status.simulation_enabled
      ? status.simulation_paused ? "simulation paused" : "simulation running"
      : !selectedSaved
        ? "new camera draft"
        : pollError ? "status unavailable" : remote?.streaming
          ? remote.paused_for_simulation
            ? "ESP paused for simulation"
            : remote.stream_connected
              ? "ESP streaming"
              : "ESP reconnecting"
          : remote?.configured
            ? remote.device_reachable ? "ESP ready" : "ESP unreachable"
            : selectedProfile
              ? "ESP saved"
              : "waiting for device";

  function beginAction(): boolean {
    if (busyRef.current || changingMode) return false;
    busyRef.current = true;
    actionEpochRef.current += 1;
    setBusy(true);
    return true;
  }

  function endAction() {
    busyRef.current = false;
    setBusy(false);
  }

  // The action API is authoritative. A later pipeline-status refresh failure
  // must not make a successful save/connect/start appear to have failed.
  async function refreshPipelineStatus() {
    try {
      onStatusChange(await refreshCameraAfterRemoteChange());
    } catch (error) {
      onStatusChange(null);
      setRemoteError(`Camera action completed, but preview status refresh failed: ${apiErrorMessage(error, "backend unavailable")}`);
    }
  }

  function setSetting<K extends keyof RemoteCameraSettings>(key: K, value: RemoteCameraSettings[K]) {
    setSettings((current) => ({ ...current, [key]: value }));
  }

  function requireSelectedCamera(next: RemoteCameraStatus, sourceId: string, host?: string) {
    const profile = next.cameras.find(camera => camera.source_id === sourceId);
    if (next.active_source_id !== sourceId || !profile || (host !== undefined && profile.host !== host)) {
      throw new Error("Camera action response did not confirm the requested source.");
    }
    return profile;
  }

  function withdrawUnverifiedAction(error: unknown, fallback: string) {
    setPollError("Camera action state needs verification.");
    onStatusChange(null);
    setRemoteError(error instanceof Error ? error.message : fallback);
  }

  async function chooseSavedCamera(nextSourceId: string) {
    if(setupDirty && nextSourceId!==selectedId && !await confirmAction("Discard unsaved camera setup changes and select another source?"))return;
    if (nextSourceId === NEW_CAMERA) {
      resetNewCamera();
      return;
    }
    if (!beginAction()) return;
    setRemoteError(null);
    setRemoteMessage(null);
    try {
      const next = await selectRemoteCamera(nextSourceId);
      requireSelectedCamera(next, nextSourceId);
      loadSelectedProfile(next);
      await refreshPipelineStatus();
      const selected = next.cameras.find((camera) => camera.source_id === nextSourceId);
      setRemoteMessage(
        selected?.kind === "simulation"
          ? "Simulation camera selected and started."
          : selected?.streaming
          ? `Switched active view to ${nextSourceId}. Its existing stream remains live.`
          : `Selected ${nextSourceId}. Saved IP and camera settings restored.`,
      );
    } catch (error) {
      withdrawUnverifiedAction(error, "ESP32-CAM selection failed.");
    } finally {
      endAction();
    }
  }

  async function saveEspProfile() {
    if (setupError) { setRemoteError(setupError); return; }
    if (!beginAction()) return;
    setRemoteError(null);
    setRemoteMessage(null);
    try {
      const next = effectiveCameraType === "simulation" && !selectedSaved
        ? await saveSimulationCamera(nextSimulationPair)
        : await saveRemoteCamera({
        host: host.trim(),
        source_id: sourceId.trim() || "esp32_cam_01",
        target_fps: targetFps,
        settings,
      });
      if (effectiveCameraType === "simulation" && !selectedSaved) {
        const pair = nextSimulationPair === 1 ? ["simulation_camera", "simulation_camera_b"] : ["simulation_camera_c", "simulation_camera_d"];
        if (!pair.includes(next.active_source_id ?? "") || !pair.every(id => next.cameras.some(camera => camera.source_id === id && camera.kind === "simulation"))) {
          throw new Error("Simulation camera pair save was not confirmed.");
        }
      } else {
        requireSelectedCamera(next, sourceId.trim() || "esp32_cam_01", host.trim());
      }
      loadSelectedProfile(next);
      await refreshPipelineStatus();
      setRemoteMessage(effectiveCameraType === "simulation" && !selectedSaved ? `Simulation camera pair ${nextSimulationPair} saved and started.` : `Saved ${next.source_id} at ${next.host}. These values will be restored after PC Studio restarts.`);
    } catch (error) {
      withdrawUnverifiedAction(error, "Camera profile could not be saved.");
    } finally {
      endAction();
    }
  }

  async function connectEsp() {
    if (setupError) { setRemoteError(setupError); return; }
    if (!beginAction()) return;
    setRemoteError(null);
    setRemoteMessage(null);
    let saved = false;
    try {
      const savedStatus = await saveRemoteCamera({
        host: host.trim(),
        source_id: sourceId.trim() || "esp32_cam_01",
        target_fps: targetFps,
        settings,
      });
      // Keep the saved profile visible even if the subsequent ESP probe fails.
      requireSelectedCamera(savedStatus, sourceId.trim() || "esp32_cam_01", host.trim());
      saved = true;
      loadSelectedProfile(savedStatus);
      initializedRef.current = true;
      const next = await connectRemoteCamera({
        host: host.trim(),
        source_id: sourceId.trim() || "esp32_cam_01",
      });
      const connected = requireSelectedCamera(next, sourceId.trim() || "esp32_cam_01", host.trim());
      if (!connected.connected || !connected.device_reachable) throw new Error("Camera connection was not confirmed.");
      loadSelectedProfile(next);
      await refreshPipelineStatus();
      setRemoteMessage(`ESP32-CAM ${next.host} is ready. Other ESP streams can remain connected while this camera is selected.`);
    } catch (error) {
      const reason = apiErrorMessage(error, "ESP32-CAM connection failed.");
      withdrawUnverifiedAction(saved ? new Error(`${reason} Saved profile retained; check power, IP and LAN, then retry connection.`) : error, reason);
    } finally {
      endAction();
    }
  }

  async function startEsp() {
    if (!readyToStart) return;
    if (!beginAction()) return;
    setRemoteError(null);
    setRemoteMessage(null);
    try {
      const next = await startRemoteCamera({
        target_fps: targetFps,
        settings,
      });
      const confirmed = requireSelectedCamera(next, selectedId, selectedProfile?.host);
      if (!confirmed.streaming) throw new Error("Stream start was not confirmed.");
      loadSelectedProfile(next);
      await refreshPipelineStatus();
      setRemoteMessage("Settings saved and stream requested. Waiting for fresh TCP JPEG frames.");
    } catch (error) {
      withdrawUnverifiedAction(error, "ESP32-CAM stream could not start.");
    } finally {
      endAction();
    }
  }

  async function stopEsp() {
    if (!selectedActive || !selectedStreaming) return;
    if (!beginAction()) return;
    setRemoteError(null);
    setRemoteMessage(null);
    try {
      const next = await stopRemoteCamera();
      const confirmed = requireSelectedCamera(next, selectedId, selectedProfile?.host);
      if (confirmed.streaming) throw new Error("Stream stop was not confirmed.");
      loadSelectedProfile(next);
      await refreshPipelineStatus();
      setRemoteMessage("Selected ESP stream stopped. Other ESP streams are unchanged.");
    } catch (error) {
      withdrawUnverifiedAction(error, "ESP32-CAM stream could not stop.");
    } finally {
      endAction();
    }
  }

  async function disconnectEsp() {
    if (!selectedActive || !selectedProfile?.connected) return;
    if (!beginAction()) return;
    setRemoteError(null);
    setRemoteMessage(null);
    try {
      const next = await disconnectRemoteCamera();
      const confirmed = requireSelectedCamera(next, selectedId, selectedProfile?.host);
      if (confirmed.connected || confirmed.streaming) throw new Error("Camera disconnection was not confirmed.");
      loadSelectedProfile(next);
      await refreshPipelineStatus();
      setRemoteMessage("Selected ESP disconnected. Its saved IP and settings were kept.");
    } catch (error) {
      withdrawUnverifiedAction(error, "ESP32-CAM could not be disconnected.");
    } finally {
      endAction();
    }
  }

  async function deleteEspProfile() {
    if (!registryCurrent || !selectedProfile) return;
    const label = selectedSimulation ? "the saved simulation camera pair" : `saved camera ${selectedId}`;
    if (!(await confirmAction(`Remove ${label}? The saved profile will be removed.`))) return;
    if (!beginAction()) return;
    setRemoteError(null);
    setRemoteMessage(null);
    try {
      const deletedId = selectedId;
      const next = await deleteRemoteCamera(deletedId);
      if (next.cameras.some(camera => camera.source_id === deletedId)) throw new Error("Camera removal was not confirmed.");
      setRemote(next);
      setPollError(null);
      const profile = next.cameras.find((camera) => camera.source_id === next.active_source_id);
      if (profile) {
        loadSelectedProfile(next);
      } else {
        resetNewCamera(1);
      }
      await refreshPipelineStatus();
      setRemoteMessage(`Removed saved camera ${deletedId}.`);
    } catch (error) {
      withdrawUnverifiedAction(error, "Saved ESP camera could not be removed.");
    } finally {
      endAction();
    }
  }

  return (
    <div className="page-stack">
      {cameraSettingsView && (
        <section className="panel compact-panel camera-status-strip" aria-label="Saved camera connection status">
          <div className="camera-status-strip-header">
            <strong>Saved cameras</strong>
            <span>{remote ? visibleCameras.length : "—"} shown · {!registryCurrent ? pollError ? "status unavailable" : "checking" : `${visibleCameras.filter((camera) => camera.device_contract?.health.frame_fresh === true).length} live`}</span>
          </div>
          <div className="camera-status-strip-items" role="list">
            {visibleCameras.map((camera) => {
              const indicator = registryCurrent ? cameraIndicator(camera) : { label: pollError ? "Unavailable" : "Checking", tone: "muted" };
              return (
                <div role="listitem" key={camera.source_id}>
                  <button
                    type="button"
                    className={`camera-status-entry${registryCurrent && camera.selected ? " is-selected" : ""}`}
                    aria-pressed={registryCurrent && camera.selected}
                    disabled={busy || changingMode}
                    onClick={() => void chooseSavedCamera(camera.source_id)}
                  >
                    <span className="camera-status-entry-name">
                      <strong title={camera.source_id}>{camera.source_id}</strong>
                      {registryCurrent && camera.selected && <small>Active preview</small>}
                    </span>
                    <small title={camera.host || "PC simulation"}>{camera.kind === "simulation" ? "PC simulation" : camera.host}</small>
                    <span className={`status-pill ${indicator.tone}`}>{indicator.label}</span>
                  </button>
                </div>
              );
            })}
            {!remote && <span className="small-note">Loading saved cameras…</span>}
            {remote && visibleCameras.length === 0 && <span className="small-note">No cameras saved. Add one using the manager below.</span>}
          </div>
        </section>
      )}
      <div className={cameraSettingsView ? "camera-layout" : "page-stack"}>
        <section className="panel camera-preview-panel">
          <div className="panel-header">
            <div>
              <h2>{cameraSettingsView ? "Selected camera live preview" : showSimulationTools ? "Camera input and simulation" : "Camera input"}</h2>
              {!cameraSettingsView && (
                <p className="placeholder-copy">Preview the current frame input or run the built-in traffic simulation.</p>
              )}
            </div>
            <span className={`status-pill ${cameraSettingsView ? (selectedActive ? selectedIndicator?.tone ?? "muted" : "muted") : status?.stale ? "status-planned" : selectedFrameAvailable ? "status-implemented" : ""}`}>
              {isolatedNative?"Isolated native evaluation":statusLabel}
            </span>
          </div>

          {!cameraSettingsView&&showSimulationTools&&<div className="button-row">
            <button type="button" aria-pressed={isolatedNative} onClick={()=>setNativePreview(v=>!v)}>{isolatedNative?"Return to selected camera":"Native evaluation camera"}</button>
            {isolatedNative&&<label>Evaluation view <select value={nativeSource} onChange={e=>setNativeSource(e.target.value)}>{["simulation_camera","simulation_camera_b","simulation_camera_c","simulation_camera_d"].map((sid,i)=><option key={sid} value={sid}>{["A","B","C","D"][i]}</option>)}</select></label>}
          </div>}
          <div className="camera-frame-wrapper">
            {isolatedNative ? (
              <div className="sim3d-viewport" style={{position:"relative",width:"100%",height:"100%"}} data-native-camera-workspace="true"><NativeProjectionView sourceId={nativeSource} standaloneOnly initialGeometry="midblock" cameraWorkspace/></div>
            ) : use3dPreview ? (
              <SimulationCamera3D key={sceneSourceId} sourceId={sceneSourceId} />
            ) : imageUrl ? (
              <img
                key={cameraSettingsView ? remote?.active_source_id ?? "none" : status?.simulation_enabled ? "simulation" : status?.active_source_id ?? "input"}
                className="camera-frame"
                src={imageUrl}
                alt={`Live frame from ${cameraSettingsView ? selectedId : status?.active_source_id ?? "camera"}`}
              />
            ) : (
              <div className="camera-empty-state">
                <strong>{!cameraSettingsView && pollError && !status?.simulation_enabled ? "Camera status unavailable" : selectedSimulation && !showSimulationTools ? "Simulated preview hidden" : cameraSettingsView ? selectedSimulation ? "Simulation stopped" : "No live camera preview" : "No camera frame available"}</strong>
                <p>{selectedSimulation && !showSimulationTools ? "Enable simulation tools to inspect the active simulated source." : cameraSettingsView
                  ? selectedSimulation
                    ? "Start simulation to preview the synthetic traffic scene."
                    : status?.simulation_enabled
                    ? "Simulation is active. Select a saved physical ESP to preview its stream."
                    : "Select a saved ESP, connect it and start its stream. Other ESP streams may continue in the background."
                  : "Start simulation, select an ESP in Camera Settings, or upload a device frame."}</p>
              </div>
            )}
          </div>

          {isolatedNative&&<p className="small-note">Default SUMO simulation preview (isolated). Start evaluation, then Play evaluation. If SUMO is unavailable, return to the selected camera for the Python simulator. The selected camera and AI source are unchanged. Camera-owned sessions release on exit or expire after 30 seconds without renewal.</p>}
          {!isolatedNative && !cameraSettingsView && showSimulationTools && (
            <>
          <div className="button-row">
            <button
              className="primary"
              onClick={() => onSimulationChange(!status?.simulation_enabled)}
              disabled={busy || changingMode || !status}
            >
              {changingMode ? "Changing source..." : status?.simulation_enabled ? "Stop simulation" : "Start simulation"}
            </button>
          </div>

          {(remote?.cameras.some((camera) => camera.streaming) ?? false) && status?.simulation_enabled && (
            <p className="small-note">
              Physical ESP image sockets pause while simulation is active and resume automatically after simulation stops.
            </p>
          )}

          <SimulationControls status={status} onStatusChange={onStatusChange} />
            </>
          )}
          {cameraSettingsView && (
            <div className="camera-status-list" aria-label="Selected camera status">
              <div><span>Preview camera</span><strong>{selectedSaved ? selectedId : "Select a saved camera"}</strong></div>
              <div><span>IP address</span><strong>{selectedSimulation ? "Not required" : selectedSaved ? selectedProfile?.host ?? "—" : "—"}</strong></div>
              <div><span>Live connection</span><strong>{selectedActive ? selectedIndicator?.label ?? "—" : "Not active"}</strong></div>
              <div><span>Measured stream FPS</span><strong>{selectedActive && health?.frame_fresh && selectedProfile?.measured_fps ? selectedProfile.measured_fps.toFixed(1) : "—"}</strong></div>
              <div><span>Frame age</span><strong>{selectedActive ? formatAge(health?.frame_age_ms ?? null) : "No active frame"}</strong></div>
            </div>
          )}
        </section>

        {cameraSettingsView && (
        <aside className="side-column workspace-device-controls">
          <section className="panel compact-panel training-form">
            <div className="panel-header">
              <div>
                <h2>Device setup</h2>
              </div>
              <span className="status-pill muted">{remote?.camera_count ?? 0} / {remote?.max_saved_cameras ?? 12} saved</span>
            </div>

            <div className="form-grid">
              <label>
                Saved camera
                <select value={selectedId} onChange={(event) => void chooseSavedCamera(event.target.value)} disabled={busy || changingMode}>
                  <option value={NEW_CAMERA}>+ New camera</option>
                  {selectedSimulation && !showSimulationTools && <option value={selectedId}>Active simulated source</option>}
                  {visibleCameras.map((camera) => (
                    <option key={camera.source_id} value={camera.source_id}>
                      {camera.source_id} — {camera.kind === "simulation" ? "PC simulation" : camera.host}{registryCurrent ? camera.streaming ? " • streaming" : camera.connected ? " • connected" : "" : ""}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            {!selectedSaved && showSimulationTools && <label>New camera type
              <select value={newCameraType} onChange={(event) => setNewCameraType(event.target.value as "esp32" | "simulation")} disabled={busy}>
                <option value="esp32">ESP32-CAM (IP)</option>
                <option value="simulation">Simulation pair (2 mirrored cameras)</option>
              </select>
            </label>}
            {!selectedSaved && showSimulationTools && effectiveCameraType === "simulation" && <div className="button-row">
              <button className="primary" type="button" onClick={() => void saveEspProfile()}
                disabled={busy || (firstSimulationPairSaved && secondSimulationPairSaved) || (remote?.camera_count ?? 0) + 2 > (remote?.max_saved_cameras ?? 12)}>
                {firstSimulationPairSaved ? "Add second simulation pair" : "Add simulation pair"}
              </button>
            </div>}
            {!selectedSimulation && effectiveCameraType === "esp32" && <details className="camera-fold" open>
              <summary>Manage IP addresses and connections</summary>
              <div className="form-grid">
              {effectiveCameraType === "esp32" && <label>
                ESP IPv4 address
                <input value={host} onChange={(event) => setHost(event.target.value)} placeholder="192.168.1.87" disabled={busy || selectedStreaming} />
              </label>}
              {effectiveCameraType === "esp32" && <label>
                Source ID
                <input value={sourceId} onChange={(event) => setSourceId(event.target.value)} placeholder="esp32_cam_01" disabled={busy || selectedSaved} />
              </label>}
            </div>

            <div className="button-row">
              <button type="button" onClick={async () => {if(!setupDirty||await confirmAction("Discard unsaved camera setup and start a new camera draft?"))resetNewCamera();}} disabled={busy}>New camera</button>
              <button type="button" onClick={() => void saveEspProfile()} disabled={busy || changingMode || !host.trim() || !sourceId.trim() || selectedStreaming || Boolean(setupError)}>Save</button>
              <button className="primary" type="button" onClick={() => void connectEsp()} disabled={busy || changingMode || !host.trim() || !sourceId.trim() || selectedStreaming || Boolean(setupError)}>
                {busy ? "Working..." : health?.state === "error" || health?.state === "unreachable" || remoteError ? "Retry connection" : selectedProfile?.connected ? "Reconnect" : "Connect"}
              </button>
              <button type="button" onClick={() => void disconnectEsp()} disabled={busy || !selectedActive || !selectedProfile?.connected}>
                Disconnect
              </button>
              <button type="button" onClick={() => void deleteEspProfile()} disabled={!registryCurrent || !selectedProfile}>
                Remove saved
              </button>
            </div>
            </details>}

            {!selectedSimulation && <div className="button-row">
              <button className="primary" type="button" onClick={() => void startEsp()} disabled={busy || !readyToStart}>
                Start Stream
              </button>
              <button type="button" onClick={() => void stopEsp()} disabled={busy || !selectedActive || !selectedStreaming}>
                Stop Stream
              </button>
            </div>}
            {showSimulationTools && selectedSimulation && <div className="button-row">
              <button className="primary" type="button" onClick={() => onSimulationChange(!status?.simulation_enabled)} disabled={!selectedActive || !status}>{status?.simulation_enabled ? "Stop Simulation" : "Start Simulation"}</button>
              <button type="button" onClick={() => void deleteEspProfile()} disabled={!registryCurrent || !selectedProfile}>Remove saved</button>
            </div>}
            {showSimulationTools && selectedSimulation && <SimulationControls status={status} onStatusChange={onStatusChange} />}

            {setupError && <p className="small-note" role="status">{setupError}</p>}
            {connectionHint && <p className="small-note">{connectionHint}</p>}
            {pollError && <p className="error-message" role="alert">Camera status unavailable. Check PC Studio backend. {pollError}</p>}
            {remoteMessage && <p className="success-message">{remoteMessage}</p>}
            {remoteError && <p className="error-message" role="alert">{remoteError}</p>}
            {selectedProfile?.last_error && <p className="small-note">Last selected-ESP error: {selectedProfile.last_error}</p>}

            {backgroundStreams > 0 && (
              <p className="small-note">{backgroundStreams} other ESP stream{backgroundStreams === 1 ? " is" : "s are"} active or reconnecting in the background.</p>
            )}
            {remote?.registry_warning && <p className="error-message">{remote.registry_warning}</p>}
          </section>

          {!selectedSimulation && <details className="panel compact-panel training-form camera-fold">
            <summary>
              <span>Camera settings</span>
              <span className="status-pill muted">{selectedStreaming ? "Locked while streaming" : "Image & FPS"}</span>
            </summary>

            <div className="form-grid">
              <label>
                Resolution
                <select value={settings.frame_size} onChange={(event) => setSetting("frame_size", event.target.value as RemoteFrameSize)} disabled={busy || selectedStreaming}>
                  {FRAME_SIZES.map((size) => <option key={size} value={size}>{FRAME_SIZE_DIMENSIONS[size]}</option>)}
                </select>
              </label>
              <label>
                JPEG quality (4 best – 63 smallest)
                <input type="number" min={4} max={63} value={Number.isNaN(settings.jpeg_quality) ? "" : settings.jpeg_quality} onChange={(event) => setSetting("jpeg_quality", numberValue(event.target.value))} disabled={busy || selectedStreaming} />
              </label>
              <label>
                Target stream FPS
                <input type="number" min={1} max={30} step={1} value={Number.isNaN(targetFps) ? "" : targetFps} onChange={(event) => setTargetFps(numberValue(event.target.value))} disabled={busy || selectedStreaming} />
              </label>
              <label>
                Brightness (-2 to 2)
                <input type="number" min={-2} max={2} value={Number.isNaN(settings.brightness) ? "" : settings.brightness} onChange={(event) => setSetting("brightness", numberValue(event.target.value))} disabled={busy || selectedStreaming} />
              </label>
              <label>
                Contrast (-2 to 2)
                <input type="number" min={-2} max={2} value={Number.isNaN(settings.contrast) ? "" : settings.contrast} onChange={(event) => setSetting("contrast", numberValue(event.target.value))} disabled={busy || selectedStreaming} />
              </label>
              <label>
                Saturation (-2 to 2)
                <input type="number" min={-2} max={2} value={Number.isNaN(settings.saturation) ? "" : settings.saturation} onChange={(event) => setSetting("saturation", numberValue(event.target.value))} disabled={busy || selectedStreaming} />
              </label>
            </div>

            <details>
              <summary>Advanced OV2640 settings</summary>
              <div className="form-grid">
                <label>Special effect (0–6)<input type="number" min={0} max={6} value={Number.isNaN(settings.special_effect) ? "" : settings.special_effect} onChange={(event) => setSetting("special_effect", numberValue(event.target.value))} disabled={busy || selectedStreaming} /></label>
                <label>White balance mode (0–4)<input type="number" min={0} max={4} value={Number.isNaN(settings.wb_mode) ? "" : settings.wb_mode} onChange={(event) => setSetting("wb_mode", numberValue(event.target.value))} disabled={busy || selectedStreaming} /></label>
                <label>AE level (-2 to 2)<input type="number" min={-2} max={2} value={Number.isNaN(settings.ae_level) ? "" : settings.ae_level} onChange={(event) => setSetting("ae_level", numberValue(event.target.value))} disabled={busy || selectedStreaming} /></label>
                <label>AEC value (0–1200)<input type="number" min={0} max={1200} value={Number.isNaN(settings.aec_value) ? "" : settings.aec_value} onChange={(event) => setSetting("aec_value", numberValue(event.target.value))} disabled={busy || selectedStreaming} /></label>
                <label>AGC gain (0–30)<input type="number" min={0} max={30} value={Number.isNaN(settings.agc_gain) ? "" : settings.agc_gain} onChange={(event) => setSetting("agc_gain", numberValue(event.target.value))} disabled={busy || selectedStreaming} /></label>
                <label>Gain ceiling (0–6)<input type="number" min={0} max={6} value={Number.isNaN(settings.gainceiling) ? "" : settings.gainceiling} onChange={(event) => setSetting("gainceiling", numberValue(event.target.value))} disabled={busy || selectedStreaming} /></label>
              </div>

              <div className="checklist">
                {([
                  ["awb", "Auto white balance"], ["awb_gain", "Auto white-balance gain"],
                  ["aec", "Auto exposure"], ["aec2", "AEC2 DSP"], ["agc", "Auto gain"],
                  ["bpc", "Black-pixel correction"], ["wpc", "White-pixel correction"],
                  ["raw_gma", "Raw gamma"], ["lenc", "Lens correction"],
                  ["hmirror", "Horizontal mirror"], ["vflip", "Vertical flip"],
                  ["dcw", "Downsize/crop"], ["colorbar", "Color test bar"],
                ] as const).map(([key, label]) => (
                  <label key={key}>
                    <input
                      type="checkbox"
                      checked={settings[key]}
                      onChange={(event) => setSetting(key, event.target.checked)}
                      disabled={busy || selectedStreaming}
                    />
                    {label}
                  </label>
                ))}
              </div>
            </details>

          </details>}

          {!selectedSimulation && <details className="panel compact-panel camera-fold">
            <summary>Detailed camera & stream status</summary>
            {!selectedActive ? <p className="small-note">Select the saved ESP to see current diagnostics.</p> : (
            <div className="camera-status-list">
              <div><span>Saved cameras</span><strong>{remote?.camera_count ?? 0}</strong></div>
              <div><span>Selected ESP</span><strong>{remote?.active_source_id ?? "none"}</strong></div>
              <div><span>ESP address</span><strong>{selectedSaved ? remote?.host ?? host : host || "none"}</strong></div>
              <div><span>Device</span><strong>{remote?.device_reachable ? "reachable" : remote?.configured ? "unreachable" : selectedSaved ? "not connected" : "new draft"}</strong></div>
              <div><span>ESP session</span><strong>{remote?.streaming ? "active" : "idle"}</strong></div>
              <div><span>Transport</span><strong>{remote?.paused_for_simulation ? "TCP JPEG paused" : remote?.stream_connected ? "TCP JPEG connected" : remote?.streaming ? "reconnecting" : "idle"}</strong></div>
              <div><span>Target FPS</span><strong>{remote?.target_fps ?? targetFps}</strong></div>
              <div><span>Measured FPS</span><strong>{remote?.measured_fps && !remote.frame_stale ? remote.measured_fps.toFixed(1) : "—"}</strong></div>
              <div><span>Receive interval</span><strong>{remote?.stream_connected && !remote.frame_stale && remote.last_frame_interval_ms != null ? `${remote.last_frame_interval_ms.toFixed(1)} ms` : "—"}</strong></div>
              <div><span>Last ESP frame age</span><strong>{remote?.frame_age_ms != null ? `${remote.frame_age_ms} ms${remote.frame_stale ? " (stale/disconnected)" : ""}` : "No received frame"}</strong></div>
              <div><span>JPEG quality</span><strong>{deviceEffectiveQuality !== null ? `${deviceEffectiveQuality} effective / ${deviceConfiguredQuality ?? settings.jpeg_quality} saved` : settings.jpeg_quality}</strong></div>
              <div><span>Image policy</span><strong>{deviceQualityPreserving ? "fixed saved quality / resolution" : "legacy adaptive firmware"}</strong></div>
              <div><span>ESP effective size</span><strong>{deviceEffectiveFrameSize ? `${deviceEffectiveFrameSize} effective / ${deviceConfiguredFrameSize ?? settings.frame_size} saved` : FRAME_SIZE_DIMENSIONS[settings.frame_size]}</strong></div>
              <div><span>ESP send EWMA</span><strong>{deviceSendEwma !== null ? `${deviceSendEwma.toFixed(0)} ms` : "—"}</strong></div>
              <div><span>Slow-send frames</span><strong>{deviceTransportSlowFrames ?? 0}</strong></div>
              <div><span>Wi-Fi RSSI</span><strong>{deviceWifiRssi !== null ? `${deviceWifiRssi} dBm` : "—"}</strong></div>
              <div><span>Wi-Fi BSSID</span><strong>{deviceWifiBssid ?? "—"}</strong></div>
              <div><span>Wi-Fi channel</span><strong>{deviceWifiChannel ?? "—"}</strong></div>
              <div><span>ESP Wi-Fi recovery</span><strong>{`${deviceWifiDisconnects ?? 0} lost / ${deviceWifiReconnects ?? 0} reconnected`}</strong></div>
              <div><span>Stream reconnects</span><strong>{remote?.stream_reconnects ?? 0}</strong></div>
              <div><span>Session recoveries</span><strong>{remote?.session_recoveries ?? 0}</strong></div>
              <div><span>Failure streak</span><strong>{remote?.consecutive_failures ?? 0}</strong></div>
              <div><span>Reconnect backoff</span><strong>{remote?.reconnect_backoff_ms ? `${remote.reconnect_backoff_ms} ms` : "—"}</strong></div>
              <div><span>Source sequence gaps</span><strong>{remote?.source_sequence_gaps ?? 0}</strong></div>
              <div><span>Repeated source frames</span><strong>{remote?.repeated_source_frames ?? 0}</strong></div>
              <div><span>Sequence resets</span><strong>{remote?.source_sequence_resets ?? 0}</strong></div>
              <div><span>Last transport error</span><strong>{remote?.last_error ?? "—"}</strong></div>
              <div><span>Pipeline source</span><strong>{status?.active_source_id ?? "none"}</strong></div>
              <div><span>Resolution</span><strong>{selectedFrameAvailable && status?.resolution ? `${status.resolution.width} × ${status.resolution.height}` : FRAME_SIZE_DIMENSIONS[settings.frame_size]}</strong></div>
              <div><span>Frame age</span><strong>{selectedFrameAvailable ? formatAge(status?.age_ms ?? null) : "No selected frame"}</strong></div>
              <div><span>Frames received</span><strong>{remote?.successful_fetches ?? 0}</strong></div>
            </div>)}
          </details>}
        </aside>
        )}
      </div>
      {!cameraSettingsView && <FunctionChecklist area="Camera" />}
    </div>
  );
}

// The dedicated Settings route reuses the existing camera session and form owner.
export function CameraSettingsPage(props: Omit<Props, "view">) {
  return <CameraSourcesPage {...props} view="settings" />;
}
