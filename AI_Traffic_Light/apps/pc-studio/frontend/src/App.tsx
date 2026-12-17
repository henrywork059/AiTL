import { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  fallbackRuntimeSettings,
  fetchActiveZones,
  fetchHealthStrict,
  fetchCameraStatusStrict,
  fetchMockFrame,
  fetchRecentLogs,
  fetchRuntimeSettingsStrict,
  fetchSmokeStatus,
  fetchTrafficState,
  setCameraSimulation,
} from "./api";
import { PresentationProvider } from "./lib/PresentationContext";
import { AppStatusBar } from "./components/AppStatusBar";
import { AppShell } from "./layout/AppShell";
import { inspectionPreference, readViewPreference, writeViewPreference } from "./lib/viewPreferences";
import { sameInspection, type InspectionSelection } from "./lib/inspectionSelection";
import { WorkspaceVisibility } from "./lib/WorkspaceVisibility";
import { WORKSPACES, workspaceForPage, type WorkspaceId } from "./constants/workspaces";
import { useSerialPolling } from "./lib/useSerialPolling";
import type { PollingContext } from "./lib/pollingScope";
import { DashboardPage } from "./pages/DashboardPage";
import { LogsPage } from "./pages/LogsPage";
import type { AppPageId } from "./types/app";
import type {
  ApiConnectionState,
  BackendHealth,
  CameraStatus,
  DetectionFrame,
  RecentLog,
  RuntimeSettings,
  SmokeStatus,
  TrafficState,
  Zone,
} from "./types";

const CameraDiagnosticsPage = lazy(() => import("./pages/CameraDiagnosticsPage").then(module => ({ default: module.CameraDiagnosticsPage })));
const CameraSettingsPage = lazy(() => import("./pages/CameraSourcesPage").then(module => ({ default: module.CameraSettingsPage })));
const CameraSourcesPage = lazy(() => import("./pages/CameraSourcesPage").then(module => ({ default: module.CameraSourcesPage })));
const CrosswalksPage = lazy(() => import("./pages/CrosswalksPage").then(module => ({ default: module.CrosswalksPage })));
const DatasetCapturePage = lazy(() => import("./pages/DatasetCapturePage").then(module => ({ default: module.DatasetCapturePage })));
const DatasetReviewPage = lazy(() => import("./pages/DatasetReviewPage").then(module => ({ default: module.DatasetReviewPage })));
const JunctionNetworkPage = lazy(() => import("./pages/JunctionNetworkPage").then(module => ({ default: module.JunctionNetworkPage })));
const LiveAiPage = lazy(() => import("./pages/LiveAiPage").then(module => ({ default: module.LiveAiPage })));
const ModelRegistryPage = lazy(() => import("./pages/ModelRegistryPage").then(module => ({ default: module.ModelRegistryPage })));
const SimulationLabPage = lazy(() => import("./pages/SimulationLabPage").then(module => ({ default: module.SimulationLabPage })));
const AnalyticsWorkspace = lazy(() => import("./pages/AnalyticsWorkspace").then(module => ({ default: module.AnalyticsWorkspace })));
const SignalTimingPage = lazy(() => import("./pages/SignalTimingPage").then(module => ({ default: module.SignalTimingPage })));
const LiveSignalAdjustmentsPage = lazy(() => import("./pages/LiveSignalAdjustmentsPage").then(module => ({ default: module.LiveSignalAdjustmentsPage })));
const TrafficLogicPage = lazy(() => import("./pages/TrafficLogicPage").then(module => ({ default: module.TrafficLogicPage })));
const TrainExportPage = lazy(() => import("./pages/TrainExportPage").then(module => ({ default: module.TrainExportPage })));
const ZoneEditorPage = lazy(() => import("./pages/ZoneEditorPage").then(module => ({ default: module.ZoneEditorPage })));
const SettingsPage = lazy(() => import("./pages/SettingsPage").then(module => ({ default: module.SettingsPage })));
const ArchitectureWorkspace = lazy(() => import("./pages/EngineeringWorkspaces").then(module => ({ default: module.ArchitectureWorkspace })));
const ResearchWorkspace = lazy(() => import("./pages/EngineeringWorkspaces").then(module => ({ default: module.ResearchWorkspace })));
const DiagnosticsWorkspace = lazy(() => import("./pages/EngineeringWorkspaces").then(module => ({ default: module.DiagnosticsWorkspace })));
const IntelligenceWorkspace = lazy(() => import("./pages/IntelligenceWorkspace").then(module => ({ default: module.IntelligenceWorkspace })));
const TechnologyWorkspace = lazy(() => import("./pages/TechnologyWorkspace").then(module => ({ default: module.TechnologyWorkspace })));
const EvidenceWorkspace = lazy(() => import("./pages/EvidenceWorkspace").then(module => ({ default: module.EvidenceWorkspace })));
const NetworkPage = lazy(() => import("./pages/NetworkPage").then(module => ({ default: module.NetworkPage })));


export default function App() {
  return <PresentationProvider><StudioApp /></PresentationProvider>;
}

function StudioApp() {
  const [frame, setFrame] = useState<DetectionFrame | null>(null);
  const [zones, setZones] = useState<Zone[]>([]);
  const [traffic, setTraffic] = useState<TrafficState | null>(null);
  const [health, setHealth] = useState<BackendHealth | null>(null);
  const [smokeStatus, setSmokeStatus] = useState<SmokeStatus | null>(null);
  const [recentLogs, setRecentLogs] = useState<RecentLog[]>([]);
  const [cameraStatus, setCameraStatus] = useState<CameraStatus | null>(null);
  const [runtimeSettings, setRuntimeSettings] = useState<RuntimeSettings>(fallbackRuntimeSettings);
  const [confidenceThreshold, setConfidenceThreshold] = useState(fallbackRuntimeSettings.default_confidence);
  const [liveDetectionCount, setLiveDetectionCount] = useState(0);
  const [activePage, setPage] = useState<AppPageId>("network");
  const [workspace, setWorkspace] = useState<WorkspaceId>("network");
  const [visitedPages, setVisitedPages] = useState<AppPageId[]>(["network"]);
  const setActivePage = useCallback((page: AppPageId) => {
    setPage(page);
    setWorkspace(current => workspaceForPage(page, current).id);
    setVisitedPages(current => current.includes(page) ? current : [...current, page]);
  }, []);
  const openWorkspace = useCallback((id: WorkspaceId) => {
    const destination = WORKSPACES.find(item => item.id === id);
    if (!destination) return;
    setWorkspace(id);
    setPage(destination.first);
    setVisitedPages(current => current.includes(destination.first) ? current : [...current, destination.first]);
  }, []);
  const [inspection, setInspection] = useState<InspectionSelection | null>(() => {
    const saved = inspectionPreference(readViewPreference("inspection"));
    return saved ? {...saved, sourceIds: []} : null;
  });
  const updateInspection = useCallback((next: InspectionSelection) => setInspection(current => sameInspection(current, next) ? current : next), []);
  useEffect(() => { if (inspection) writeViewPreference("inspection", {id:inspection.id, preferredSourceId:inspection.preferredSourceId}); }, [inspection]);
  const analyticsTarget = useMemo(() => inspection ? {id: inspection.id, sourceId: inspection.preferredSourceId} : null, [inspection]);
  const [evidenceTarget, setEvidenceTarget] = useState<{ feature: string; kind: "single" | "network"; runId?:string } | null>(null);
  const [builderTarget, setBuilderTarget] = useState<{ id: string } | null>(null);
  const [showSimulationTools, setShowSimulationTools] = useState(false);
  const [apiState, setApiState] = useState<ApiConnectionState>({
    status: "checking",
    message: "Checking backend connection...",
  });
  const [refreshing, setRefreshing] = useState(false);
  const [changingCameraMode, setChangingCameraMode] = useState(false);
  const [cameraModeError, setCameraModeError] = useState<string | null>(null);
  const changingCameraModeRef = useRef(false);
  const runtimeInitialized = useRef(false);
  const settingsGenerationRef = useRef(0);
  const refreshInFlightRef = useRef<Promise<void> | null>(null);
  const cameraModeGenerationRef = useRef(0);

  const refreshAllOnce = useCallback(async () => {
    const cameraModeGeneration = cameraModeGenerationRef.current;
    const settingsGeneration = settingsGenerationRef.current;
    setRefreshing(true);
    setApiState({ status: "checking", message: "Refreshing API data..." });

    try {
      const [nextHealth, nextSmoke, nextFrame, nextZoneStatus, nextTraffic, nextLogs, nextCameraStatus, nextSettings] = await Promise.all([
        fetchHealthStrict().catch(() => null),
        fetchSmokeStatus(),
        fetchMockFrame(),
        fetchActiveZones(),
        fetchTrafficState(),
        fetchRecentLogs(),
        fetchCameraStatusStrict().catch(() => null),
        fetchRuntimeSettingsStrict().catch(() => null),
      ]);

      setHealth(nextHealth);
      setSmokeStatus(nextSmoke);
      setFrame(nextFrame);
      setZones(nextZoneStatus.zones);
      setTraffic(nextTraffic);
      setRecentLogs(nextLogs);
      if (cameraModeGeneration === cameraModeGenerationRef.current) {
        setCameraStatus(nextCameraStatus);
      }
      if (nextSettings && settingsGeneration === settingsGenerationRef.current) {
        setRuntimeSettings(nextSettings);
        if (!runtimeInitialized.current) { runtimeInitialized.current = true; setConfidenceThreshold(nextSettings.default_confidence); }
      }

      const fallbackMode = !nextHealth || nextHealth.status !== "ok" || nextHealth.mode.includes("fallback") || nextSmoke.mode.includes("fallback");
      setApiState({
        status: fallbackMode ? "fallback" : "connected",
        message: fallbackMode
          ? "Backend not connected. Frontend fallback data is active."
          : "Backend health confirmed; workspace evidence is qualified separately.",
        checkedAt: new Date().toLocaleTimeString(),
      });
    } catch (error) {
      setApiState({
        status: "failed",
        message: error instanceof Error ? error.message : "Unknown refresh failure.",
        checkedAt: new Date().toLocaleTimeString(),
      });
    } finally {
      setRefreshing(false);
    }
  }, []);

  // Keep one manual/startup refresh in flight across repeated clicks and StrictMode effects.
  const refreshAll = useCallback((): Promise<void> => {
    if (refreshInFlightRef.current) return refreshInFlightRef.current;
    const pending = refreshAllOnce().finally(() => {
      if (refreshInFlightRef.current === pending) refreshInFlightRef.current = null;
    });
    refreshInFlightRef.current = pending;
    return pending;
  }, [refreshAllOnce]);

  useEffect(() => {
    void refreshAll();
  }, [refreshAll]);

  // One strict camera-status owner, independent of navigation.
  const pollCameraStatus = useCallback(async (context: PollingContext) => {
    const generation = cameraModeGenerationRef.current;
    let status: CameraStatus | null;
    try {
      status = await fetchCameraStatusStrict(context.signal);
    } catch {
      status = null;
    }
    if (context.isCurrent() && generation === cameraModeGenerationRef.current) setCameraStatus(status);
  }, []);


  useSerialPolling(async context => {
    try {
      const next = await fetchHealthStrict(context.signal);
      if (!context.isCurrent()) return;
      setHealth(next);
      setApiState({status:next.status === "ok" && !next.mode.includes("fallback") ? "connected" : "failed", message:next.status === "ok" ? "Backend health confirmed; workspace evidence is qualified separately." : "Backend health not confirmed.", checkedAt:new Date().toLocaleTimeString()});
    } catch (reason) {
      if (context.isCurrent()) { setHealth(null); setApiState({status:"failed",message:reason instanceof Error ? reason.message : "Backend unavailable.",checkedAt:new Date().toLocaleTimeString()}); }
    }
  }, 5000, {enabled:!refreshing});
  const { waitForIdle: waitForCameraStatusIdle } = useSerialPolling(
    pollCameraStatus,
    activePage === "live_ai" ? runtimeSettings.live_poll_interval_ms : 1000,
    { enabled: !changingCameraMode && !refreshing, immediate: true },
  );



  const changeCameraSimulation = useCallback(async (enabled: boolean) => {
    if (changingCameraModeRef.current) return;
    changingCameraModeRef.current = true;
    cameraModeGenerationRef.current += 1;
    setChangingCameraMode(true);
    setCameraModeError(null);
    setCameraStatus(null);
    try {
      await waitForCameraStatusIdle();
      setCameraStatus(await setCameraSimulation(enabled));
    } catch (error) {
      // The request might have reached the server. Never infer the resulting mode.
      setCameraStatus(null);
      setCameraModeError(error instanceof Error ? error.message : "Camera mode change could not be confirmed.");
    } finally {
      // Discard any bulk refresh that began before or during the transition.
      cameraModeGenerationRef.current += 1;
      changingCameraModeRef.current = false;
      setChangingCameraMode(false);
    }
  }, [waitForCameraStatusIdle]);

  const applyRuntimeSettings = useCallback((settings: RuntimeSettings) => {
    settingsGenerationRef.current += 1;
    runtimeInitialized.current = true;
    setRuntimeSettings(settings);
    setConfidenceThreshold(settings.default_confidence);
  }, []);

  const filteredDetections = useMemo(() => {
    if (!frame) return [];
    return frame.detections.filter((detection) => detection.confidence >= confidenceThreshold);
  }, [frame, confidenceThreshold]);

  function renderPage(page: AppPageId) {
    switch (page) {
      case "network":
        return <NetworkPage onOpen={setActivePage} cameraStatus={cameraStatus} inspection={inspection} onInspection={updateInspection} onAnalytics={() => setActivePage("traffic_analytics")}
          onConfigure={id => { setBuilderTarget({ id }); setActivePage("junction_network"); }} />;
      case "technology":
        return <TechnologyWorkspace inspection={inspection} onInspection={updateInspection} onOpen={page => { setEvidenceTarget(null); setActivePage(page); }} onEvidence={(feature, kind, runId) => { setEvidenceTarget({feature,kind,runId}); setActivePage("evidence"); }} />;
      case "evidence":
        return <EvidenceWorkspace onOpen={setActivePage} simulationTools={showSimulationTools} target={evidenceTarget} />;
      case "intelligence":
        return <IntelligenceWorkspace onOpen={setActivePage} inspection={inspection} onInspection={updateInspection} />;
      case "architecture":
        return <ArchitectureWorkspace onOpen={setActivePage} />;
      case "research_lab":
        return <ResearchWorkspace onOpen={setActivePage} simulationTools={showSimulationTools} />;
      case "diagnostics_safety":
        return <DiagnosticsWorkspace onOpen={setActivePage} />;
      case "settings":
        return <SettingsPage apiState={apiState} health={health} settings={runtimeSettings} onSettingsChange={applyRuntimeSettings} />;
      case "dashboard":
        return (
          <DashboardPage
            cameraStatus={cameraStatus}
            onNavigate={setActivePage}
            health={health}
            smokeStatus={smokeStatus}
            apiState={apiState}
            onRefresh={refreshAll}
            refreshing={refreshing}
          />
        );
      case "live_ai":
        return (
          <LiveAiPage key={inspection?.id ?? "all"}
            context={inspection ? {sourceIds: inspection.sourceIds, preferredSourceId: inspection.preferredSourceId, junctionId: inspection.id} : undefined}
            onSourceChange={id => { if (inspection) updateInspection({...inspection, preferredSourceId:id}); }}
            zones={zones}
            cameraStatus={cameraStatus}
            onRefresh={refreshAll}
            refreshing={refreshing}
            onDetectionCountChange={setLiveDetectionCount}
          />
        );
      case "camera_sources":
        return (
          <CameraSourcesPage
            showSimulationTools={showSimulationTools}
            status={cameraStatus}
            onSimulationChange={changeCameraSimulation}
            onStatusChange={setCameraStatus}
            changingMode={changingCameraMode}
          />
        );
      case "camera_settings":
        return (
          <CameraSettingsPage
            showSimulationTools={showSimulationTools}
            status={cameraStatus}
            onSimulationChange={changeCameraSimulation}
            onStatusChange={setCameraStatus}
            changingMode={changingCameraMode}
          />
        );
      case "camera_diagnostics":
        return <CameraDiagnosticsPage />;
      case "junction_network":
        return (
          <JunctionNetworkPage
            target={analyticsTarget ?? builderTarget}
            onOpenDevices={()=>setActivePage("camera_settings")}
            showSimulationTools={showSimulationTools}
            cameraStatus={cameraStatus}
            changingMode={changingCameraMode}
            onSimulationChange={changeCameraSimulation}
          />
        );
      case "crosswalks":
        return (
          <CrosswalksPage
            showSimulationTools={showSimulationTools}
            cameraStatus={cameraStatus}
            changingMode={changingCameraMode}
            onSimulationChange={changeCameraSimulation}
            onCameraStatusChange={setCameraStatus}
          />
        );
      case "zone_editor":
        return <ZoneEditorPage cameraStatus={cameraStatus} />;
      case "traffic_logic":
        return <TrafficLogicPage />;
      case "signal_timing":
        return <SignalTimingPage />;
      case "live_signal_adjustments":
        return <LiveSignalAdjustmentsPage />;
      case "traffic_analytics":
        return <AnalyticsWorkspace target={analyticsTarget} />;
      case "simulation_lab":
        return showSimulationTools ? <SimulationLabPage /> : null;
      case "dataset_capture":
        return <DatasetCapturePage cameraStatus={cameraStatus} />;
      case "dataset_review":
        return <DatasetReviewPage />;
      case "train_export":
        return <TrainExportPage onOpenModels={() => setActivePage("model_registry")} onOpenReview={() => setActivePage("dataset_review")} />;
      case "model_registry":
        return <ModelRegistryPage runtimeSettings={runtimeSettings} onSettingsChange={applyRuntimeSettings} />;
      case "logs":
        return <LogsPage logs={recentLogs} apiState={apiState} onLogsChange={setRecentLogs} />;
      default:
        return <DashboardPage cameraStatus={cameraStatus} onNavigate={setActivePage} health={health} smokeStatus={smokeStatus} apiState={apiState} onRefresh={refreshAll} refreshing={refreshing} />;
    }
  }

  const toggleSimulationTools = () => {
    if (showSimulationTools && activePage === "simulation_lab") setActivePage("dashboard");
    setShowSimulationTools((current) => !current);
  };

  const statusBarDetectionCount = activePage === "live_ai" ? liveDetectionCount : filteredDetections.length;

  return (
    <>
      <AppShell apiState={apiState} cameraStatus={cameraStatus} activePage={activePage} workspace={workspace} onPageChange={setActivePage} onWorkspaceChange={openWorkspace} showSimulationTools={showSimulationTools} onSimulationToolsToggle={toggleSimulationTools}>
        {cameraModeError && <p className="error-message" role="alert">Camera mode: {cameraModeError} <button type="button" onClick={() => setCameraModeError(null)}>Dismiss</button></p>}
        {visitedPages.map(page => <WorkspaceVisibility key={page} active={page === activePage}>
          <Suspense fallback={<section className="panel" role="status">Loading workspace…</section>}>{renderPage(page)}</Suspense>
        </WorkspaceVisibility>)}
      </AppShell>
      <AppStatusBar cameraStatus={cameraStatus} recentLogs={recentLogs} apiState={apiState} detectionCount={statusBarDetectionCount} preview={activePage === "live_ai"} />
    </>
  );
}
