import { apiErrorMessage } from "../lib/apiClient";
import { TrackingOverlay, TrackingDetails, type TrackingVisibility } from "../components/TrackingPresentation";
import { currentTracking } from "../lib/trackingPreviewState";
import type { ExperimentalTracking } from "../types/experimentalTracking";
import { usePresentation } from "../lib/PresentationContext";
import { confirmAction, notify, useNotifications } from "../components/Overlays";
import { useBooleanViewPreference } from "../lib/useViewPreference";
import { useEffect, useMemo, useRef, useState } from "react";
import { cameraPreviewUrl, fetchCameraInference, fetchInferenceStatusStrict, fetchCameraStatusStrict, fetchDatasetStatusStrict, captureLatestFrame, inferredFrameUrl, type CameraInferenceDiagnostics } from "../api";
import { CameraDetectionView } from "../components/CameraDetectionView";
import { SimulationCamera3D } from "../components/SimulationCamera3D";
import { DetectionTable } from "../components/DetectionTable";
import { visionSignalEvidence, type VisionOverview } from "../lib/networkObservation";
import { matchesSelectedCameraFrame } from "../lib/cameraPreviewState";
import { useWorkspaceVisible } from "../lib/WorkspaceVisibility";
import { chooseInspectionSource } from "../lib/inspectionSelection";
import { fetchJunctionNetworkOverview } from "../lib/junctionNetworkApi";
import { fetchCrosswalks } from "../lib/crosswalksApi";
import { cameraRegions, regionClassCounts } from "../lib/regionCounts";
import { fetchRemoteCameraStatus } from "../lib/remoteCameraApi";
import { useObservationFreshness } from "../lib/useObservationFreshness";
import { useSerialPolling } from "../lib/useSerialPolling";
import type { CameraStatus, DetectionFrame, InferenceStatus, Zone } from "../types";
import type { CrosswalkConfig } from "../types/crosswalks";
import type { RemoteCameraStatus } from "../lib/remoteCameraApi";
import "./liveInference.css";

type Props = {
  zones: Zone[]; // Kept for existing App composition; crossing regions are sourced independently.
  cameraStatus: CameraStatus | null;
  onRefresh?: () => void;
  refreshing?: boolean;
  onDetectionCountChange?: (count: number|null) => void;
  context?: { sourceIds: string[]; preferredSourceId: string | null; junctionId?: string };
  onSourceChange?: (id: string) => void;
  suppliedOverview?: VisionOverview | null;
};

const errorMessage = (error: unknown): string => apiErrorMessage(error, "Camera AI request failed.");

export function LiveAiPage({ cameraStatus, onRefresh, refreshing, onDetectionCountChange, context, onSourceChange, suppliedOverview }: Props) {
  const { t } = usePresentation();
  const [cameras, setCameras] = useState<RemoteCameraStatus | null>(null);
  const [crosswalks, setCrosswalks] = useState<CrosswalkConfig | null>(null);
  const [model, setModel] = useState<InferenceStatus | null>(null);
  const [localSource, setSourceId] = useState(context?.preferredSourceId ?? context?.sourceIds[0] ?? "");
  const [localOverview,setLocalOverview] = useState<VisionOverview | null>(null);
  const overview = suppliedOverview === undefined ? localOverview : suppliedOverview;
  const mappingFresh = useObservationFreshness(overview?.receivedAt ?? null,0);
  const mappedNode = overview?.data.junctions?.find(node=>node.id===context?.junctionId);
  const allowed = context?.junctionId ? mappingFresh ? mappedNode?.source_ids ?? [] : [] : context?.sourceIds;
  const [contextReceived,setContextReceived] = useState<number|null>(null);
  const contextFresh = useObservationFreshness(contextReceived,0);
  const visible = useWorkspaceVisible();
  const sourceId = allowed ? chooseInspectionSource(allowed, context?.preferredSourceId ?? localSource, localSource) ?? "" : localSource;
  const [imagePlane, setImagePlane] = useBooleanViewPreference("vision.imagePlane", false);
  const [rawOnly, setRawOnly] = useBooleanViewPreference("vision.rawOnly", false);
  const [frame, setFrame] = useState<DetectionFrame | null>(null);
  const [tracking, setTracking] = useState<ExperimentalTracking | null>(null);
  const [trackingVisibility, setTrackingVisibility] = useState<TrackingVisibility>({trails:true,predictions:true,id:true,className:true,speed:false,waiting:false});
  const [diagnostics, setDiagnostics] = useState<CameraInferenceDiagnostics | null>(null);
  const [error, setError] = useState<string | null>(null);
  useNotifications(error, null);
  const [showTracking, setShowTracking] = useBooleanViewPreference("vision.showTracking", true);
  const [showBoxes, setShowBoxes] = useBooleanViewPreference("vision.showBoxes", true);
  const [showLabels, setShowLabels] = useBooleanViewPreference("vision.showLabels", true);
  const [showRegions, setShowRegions] = useBooleanViewPreference("vision.showRegions", true);
  const [hiddenClasses, setHiddenClasses] = useState<string[]>([]);
  const [imageTick, setImageTick] = useState(0);

  useSerialPolling(async (poll) => {
    const started = Date.now();
    const [nextCameras, nextModel, nextCrosswalks, network] = await Promise.all([
      fetchRemoteCameraStatus(poll.signal), fetchInferenceStatusStrict(poll.signal), fetchCrosswalks(poll.signal),
      suppliedOverview === undefined ? fetchJunctionNetworkOverview(poll.signal).catch(() => null) : Promise.resolve(null),
    ]);
    if (!poll.isCurrent()) return;
    if (suppliedOverview === undefined) setLocalOverview(network ? {data:network,receivedAt:started} : null);
    setContextReceived(started);
    setCameras(nextCameras);
    setModel(nextModel);
    setCrosswalks(nextCrosswalks);
    setSourceId((current) => context ? (context.junctionId ? chooseInspectionSource((suppliedOverview === undefined ? network : suppliedOverview?.data)?.junctions?.find(node => node.id === context.junctionId)?.source_ids ?? [], context.preferredSourceId, current) ?? "" : chooseInspectionSource(context.sourceIds, context.preferredSourceId, current) ?? "") :
      nextCameras.cameras.some((camera) => camera.source_id === current) ? current :
      nextCameras.active_source_id ?? nextCameras.cameras[0]?.source_id ?? "");
  }, 2000, { restartKey: context ? JSON.stringify([context.sourceIds, context.preferredSourceId, context.junctionId]) : null, onError: (reason) => { setLocalOverview(null); setContextReceived(null); setCameras(null); setModel(null); setCrosswalks(null); setError(errorMessage(reason)); } });

  useEffect(() => {
    setFrame(null);
    setDiagnostics(null);
    setTracking(null);
    setImageTick(0);
    setError(null);
  }, [sourceId, model?.active_model_id]);

  useSerialPolling(async (context) => {
    if (!sourceId) return;
    const started = Date.now();
    const next = await fetchCameraInference(sourceId, context.signal);
    if (!context.isCurrent() || next.source_id !== sourceId) return;
    setFrame(next.model_id && next.model_id !== model?.active_model_id ? null : next.frame);
    setDiagnostics(next.diagnostics ?? null);
    setTracking(next.experimental_tracking ?? null);
    setError(next.error);
    setImageTick(started);
  }, 500, { enabled: sourceId.length > 0 && (!allowed || allowed.includes(sourceId)), restartKey: JSON.stringify([sourceId, model?.active_model_id ?? null]),
    onError: (reason) => { setFrame(null); setDiagnostics(null); setTracking(null); setError(errorMessage(reason)); } });

  const camera = contextFresh ? cameras?.cameras.find((item) => item.source_id === sourceId) : undefined;
  const simulated = camera?.kind === "simulation" || Boolean(cameraStatus?.simulation_enabled && cameraStatus.active_source_id === sourceId);
  const feedFresh = useObservationFreshness(contextReceived,camera?.frame_age_ms ?? (camera?.frame_stale === false ? 0 : null));
  const hasFeed = contextFresh && (!allowed || allowed.includes(sourceId)) && Boolean(camera?.stream_connected && !camera.frame_stale && feedFresh);
  const controllerAge = mappedNode?.live.source_timestamp_ms ?? overview?.data.junctions?.find(n=>n.id===overview.data.observation_intersection_id)?.live.source_timestamp_ms;
  const controllerFresh = useObservationFreshness(overview?.receivedAt ?? null,overview && controllerAge != null ? overview.data.generated_at_ms-controllerAge : null);
  const signalEvidence = controllerFresh && mappingFresh ? visionSignalEvidence(overview,sourceId,context?.junctionId,Date.now()) : null;
  const observationFresh = useObservationFreshness(imageTick || null, diagnostics?.frame_age_ms ?? null);
  const displayedFrame = contextFresh && observationFresh && model?.model_loaded && frame?.source_id === sourceId && hasFeed && diagnostics?.fresh ? frame : null;
  const visibleTracking = currentTracking(tracking, displayedFrame, sourceId, model?.active_model_id ?? null);
  const trackingOverlay = !rawOnly && showTracking && visibleTracking ? <TrackingOverlay data={visibleTracking} visibility={trackingVisibility} /> : null;
  const detections = useMemo(() => displayedFrame?.detections ?? [], [displayedFrame]);
  const regions = useMemo(() => cameraRegions(contextFresh ? crosswalks : null, sourceId), [crosswalks, sourceId,contextFresh]);
  const counts = useMemo(() => displayedFrame
    ? regionClassCounts(regions, detections, displayedFrame.image_width, displayedFrame.image_height)
    : regionClassCounts(regions, [], 1280, 720), [regions, detections, displayedFrame]);
  const visibleDetections = useMemo(() => detections.filter(item => !hiddenClasses.includes(item.class_name)), [detections,hiddenClasses]);
  const labels = useMemo(() => Array.from(new Set(detections.map((item) => item.class_name))).sort(), [detections]);

  useEffect(() => { if (onDetectionCountChange) onDetectionCountChange(displayedFrame?detections.length:null); }, [displayedFrame,detections.length, onDetectionCountChange]);

  const imageUrl = displayedFrame?.source_frame_number
    ? inferredFrameUrl(sourceId, displayedFrame.source_frame_number, displayedFrame.timestamp_ms)
    : cameraPreviewUrl(sourceId, imageTick);

  const [capturing,setCapturing] = useState(false);
  const [captureMessage,setCaptureMessage] = useState<string|null>(null);
  const captureBusy = useRef(false);
  const captureScope = useRef({sourceId,visible,hasFeed}); captureScope.current = {sourceId,visible,hasFeed};
  useEffect(()=>()=>{captureScope.current={sourceId:"",visible:false,hasFeed:false};},[]);
  const captureEligible = Boolean(hasFeed && camera && cameraStatus && matchesSelectedCameraFrame(cameraStatus,sourceId,camera.kind));
  async function capturePreview() {
    if (!visible || !captureEligible || captureBusy.current || !camera) return;
    const expected = sourceId, kind = camera.kind;
    captureBusy.current=true;setCapturing(true);setCaptureMessage(null);
    try {
      if (!(await confirmAction("Save the latest active receiver image for "+expected+" to the local dataset? This is not necessarily the displayed inference frame."))) return;
      if (!captureScope.current.visible || captureScope.current.sourceId!==expected) return;
      const [status,dataset]=await Promise.all([fetchCameraStatusStrict(),fetchDatasetStatusStrict()]);
      if (!captureScope.current.visible || !captureScope.current.hasFeed || captureScope.current.sourceId!==expected || !matchesSelectedCameraFrame(status,expected,kind) || !status.origin || !dataset.capture_enabled) throw new Error("Capture unavailable: source changed, frame stale or dataset disabled.");
      const record=await captureLatestFrame({session_id:"default",quality_tag:"unreviewed",note:"",expected_source_id:expected,expected_origin:status.origin});
      if(record.source_id!==expected || record.origin!==status.origin || !record.capture_id) throw new Error("Capture identity not confirmed; inspect the dataset before retrying.");
      const message="Saved "+record.capture_id+" · receiver frame "+record.source_frame_number;
      setCaptureMessage(message);notify(message,"success");
    } catch(reason) {const message=errorMessage(reason);setCaptureMessage(message);notify(message,"error");}
    finally {captureBusy.current=false;setCapturing(false);}
  }
  return (
    <div className="live-layout">
      <section className="panel live-panel">
        <div className="panel-header">
          <div>
            <h2>{t("Camera AI Preview")}</h2>
            <p className="placeholder-copy">{t("Monitor any saved camera without changing global inference or camera selection.")}</p>
          </div>
          {onRefresh && <button className="primary" onClick={onRefresh} disabled={refreshing}>{t(refreshing ? "Refreshing..." : "Refresh context")}</button>}
        </div>
        <div className="form-grid">
          <label>{t("Preview camera")}
            <select value={sourceId} onChange={(event) => {
              setFrame(null); setDiagnostics(null); setTracking(null); setSourceId(event.target.value); onSourceChange?.(event.target.value);
            }}>
              {allowed ? (allowed.length ? allowed.map(id => <option key={id} value={id}>{id}</option>) : <option value="">{t("No assigned cameras")}</option>) :
                cameras?.cameras.length ? cameras.cameras.map((item) => (
                <option key={item.source_id} value={item.source_id}>{item.source_id} ({item.kind})</option>
              )) : <option value="">{t("No registered cameras")}</option>}
            </select>
          </label>
        </div>
        <div className="live-canvas-shell">
          {sourceId && hasFeed ? simulated && cameraStatus?.simulation_enabled && !imagePlane && !rawOnly ? (
            <div className="live-camera-stage" style={{ aspectRatio: "16 / 9" }}>
              <SimulationCamera3D key={sourceId} sourceId={sourceId}
                detections={visibleDetections} zones={regions}
                frameWidth={displayedFrame?.image_width ?? 1280}
                frameHeight={displayedFrame?.image_height ?? 720}
                showBoxes={!rawOnly && showBoxes} showLabels={!rawOnly && showLabels} showRegions={!rawOnly && showRegions} />
            </div>
          ) : (
            <CameraDetectionView
              cameraStatus={cameraStatus}
              frame={displayedFrame}
              detections={visibleDetections}
              zones={regions}
              showBoxes={!rawOnly && showBoxes}
              showLabels={!rawOnly && showLabels}
              showZones={!rawOnly && showRegions}
              imageUrlOverride={imageUrl}
              isAvailable={true}
            >{trackingOverlay}</CameraDetectionView>
          ) : (
            <div className="live-camera-empty">
              <strong>{t("No current camera feed")}</strong>
              <span>{t("Connect or start the selected camera in Camera Settings.")}</span>
            </div>
          )}
        </div>
        {!rawOnly && !imagePlane && showTracking && visibleTracking && simulated && cameraStatus?.simulation_enabled && <div className="tracking-plane"><p className="small-note">{t("Tracking image plane (original coordinates; separate from the 3D view)")}</p><CameraDetectionView cameraStatus={cameraStatus} frame={displayedFrame} detections={visibleDetections} zones={regions} showBoxes={!rawOnly && showBoxes} showLabels={!rawOnly && showLabels} showZones={!rawOnly && showRegions} imageUrlOverride={imageUrl} isAvailable={hasFeed}>{trackingOverlay}</CameraDetectionView></div>}
        {simulated && cameraStatus?.simulation_enabled && !imagePlane && !rawOnly && <p className="small-note">{t("3D projection shows live simulated positions; detector boxes and regions are mapped from the camera image plane, not independently measured in 3D.")}</p>}
        <div className="live-inference-meta wrap-row">
          <span>{t("Camera")} <strong>{sourceId || t("Unavailable")}</strong></span>
          <span>{t("Registered source type")} <strong>{camera?.kind === "simulation" ? t("Simulation") : camera?.kind === "esp32" ? "ESP32" : camera?.kind ? t("Other source") : t("Unavailable")}</strong></span>
          <span>{t("Feed status")} <strong>{t(hasFeed ? "Connected" : "Unavailable")}</strong></span>
          <span>{t("Model")} <strong>{contextFresh ? model?.active_model_id ?? t("Not loaded") : t("Unavailable")}</strong></span>
          <span>{t("Frame")} <strong>{displayedFrame?.source_frame_number ?? "—"}</strong></span>
          <span>{t("Objects")} <strong>{displayedFrame ? detections.length : t("Unavailable")}</strong></span>
          <span>{t("Frame age")} <strong>{displayedFrame && diagnostics?.frame_age_ms != null ? `${Math.max(0,diagnostics.frame_age_ms+Date.now()-imageTick)} ms` : "n/a"}</strong></span>
          <span>{t("Camera inference")} <strong>{displayedFrame && diagnostics?.inference_latency_ms != null ? `${diagnostics.inference_latency_ms.toFixed(1)} ms` : "n/a"}</strong></span>
          <span>{t("AI observation")} <strong>{t(displayedFrame ? "Fresh" : "Unavailable")}</strong></span>
        </div>
        <section className="live-evidence-strip" aria-label="Selected source signal and capture">
          <p><strong>{t("Signal observation")}: </strong><span data-vision-signal={signalEvidence?"qualified":"unavailable"}>{signalEvidence ? `${signalEvidence.junction} · ${signalEvidence.source} · ${signalEvidence.provenance} · ${signalEvidence.phase ?? "Phase unavailable"} · ${Math.round(signalEvidence.ageMs)} ms` : t("Unavailable")}</span></p>
          <p className="small-note">{signalEvidence?.outputKind ?? "No matching current controller observation."} · Physical signal confirmation unavailable.</p>
          <div className="button-row wrap-row"><button type="button" disabled={!captureEligible || capturing} onClick={()=>void capturePreview()}>{capturing?"Capturing…":"Capture latest receiver frame"}</button><span className="small-note">Active matching source only; local dataset, explicit confirmation.</span></div>
          {captureMessage && <p role="status">{captureMessage}</p>}
        </section>
        <div className="live-visibility-tools">
          <div className="button-row wrap-row" role="group" aria-label={t("Vision display mode")}><button type="button" aria-pressed={rawOnly} onClick={() => setRawOnly(true)}>{t("Raw image")}</button><button type="button" aria-pressed={!rawOnly} onClick={() => setRawOnly(false)}>{t("Overlay view")}</button>{simulated && <label className="inline-toggle"><input type="checkbox" checked={imagePlane || rawOnly} disabled={rawOnly} onChange={e => setImagePlane(e.target.checked)} /> {t("Image plane instead of 3D")}</label>}</div>
          <div className="button-row wrap-row">
            <label className="inline-toggle"><input type="checkbox" checked={showTracking} disabled={rawOnly} onChange={event => setShowTracking(event.target.checked)} /> {t("Tracking overlay")}</label>
            <label className="inline-toggle"><input type="checkbox" checked={showBoxes} disabled={rawOnly} onChange={(event) => setShowBoxes(event.target.checked)} /> {t("Boxes")}</label>
            <label className="inline-toggle"><input type="checkbox" checked={showLabels} disabled={rawOnly} onChange={(event) => setShowLabels(event.target.checked)} /> {t("Labels")}</label>
            <label className="inline-toggle"><input type="checkbox" checked={showRegions} disabled={rawOnly} onChange={(event) => setShowRegions(event.target.checked)} /> {t("Regions")}</label>
          </div>
        </div>
        <fieldset className="tracking-visibility"><legend>Visible detection classes</legend><p className="small-note">Display filter only; region counts and controller observations retain all classes.</p>{labels.map(label=><label key={label} className="inline-toggle"><input type="checkbox" checked={!hiddenClasses.includes(label)} onChange={e=>setHiddenClasses(current=>e.target.checked?current.filter(item=>item!==label):[...current,label])} />{label}</label>)}</fieldset>
        {tracking?.enabled && <fieldset className="tracking-visibility"><legend>{t("Experimental tracking display")}</legend>{([['trails','Observed trails'],['predictions','Predicted paths'],['id','Track ID'],['className','Track class'],['speed','Speed'],['waiting','Waiting time']] as const).map(([key,label]) => <label key={key} className="inline-toggle"><input type="checkbox" checked={trackingVisibility[key]} onChange={event => setTrackingVisibility(current => ({...current,[key]:event.target.checked}))} />{t(label)}</label>)}</fieldset>}
        {error && <p className="error-message" role="alert">{error}</p>}
      </section>
      <aside className="side-column">
        <section className="panel compact-panel inference-panel">
          <div className="panel-header"><h2>{t("AI status")}</h2></div>
          <div className="camera-status-list inference-status-list">
            <div><span>{t("Running model")}</span><strong>{contextFresh ? model?.active_model_id ?? "None" : t("Unavailable")}</strong></div>
            <div><span>{t("Inference")}</span><strong>{t(contextFresh && model?.backend_available ? "Available" : "Unavailable")}</strong></div>
            <div><span>{t("Last latency")}</span><strong>{contextFresh && model?.last_latency_ms != null ? `${model.last_latency_ms.toFixed(1)} ms` : "n/a"}</strong></div>
          </div>
          <p className="small-note">{t("Model selection, detection confidence and inference interval are configured only in AI Models.")}</p>
        </section>
        <section className="panel compact-panel inference-panel">
          <div className="panel-header"><h2>{t("Region object counts")}</h2></div>
          <p className="small-note">{t("Current objects per class in this camera's regions, using each detection box's bottom-center. Overlapping regions count each object once.")}</p>
          <div className="table-scroll">
            <table className="data-table">
              <thead><tr><th>{t("Region")}</th>{labels.map((label) => <th key={label}>{label}</th>)}</tr></thead>
              <tbody>{regions.map((region) => (
                <tr key={region.id}><td>{region.label}</td>
                  {labels.map((label) => <td key={label}>{counts[region.id]?.[label] ?? 0}</td>)}
                </tr>
              ))}</tbody>
            </table>
          </div>
          {regions.length === 0 && <p className="small-note">{t("No regions assigned to this camera.")}</p>}
          {regions.length > 0 && labels.length === 0 && <p className="small-note">{t(displayedFrame ? "No current detections." : "Current detection counts unavailable.")}</p>}
        </section>
      </aside>
      {tracking?.enabled && <div className="full-span"><TrackingDetails data={tracking} available={visibleTracking} /></div>}
      <section className="panel bottom-panel full-span">
        <div className="panel-header"><h2>{t("Detected objects")}</h2></div>
        {displayedFrame ? <DetectionTable detections={visibleDetections} /> : <p className="small-note">{t("Current detected objects unavailable.")}</p>}
      </section>
    </div>
  );
}
