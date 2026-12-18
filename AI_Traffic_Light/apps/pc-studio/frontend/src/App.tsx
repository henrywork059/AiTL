import type { FeatureSnapshot } from "./lib/featureSnapshot";
import type { HistoricalDecisionTarget } from "./components/HistoricalDecisionEvidence";
import { WorkspaceBoundary } from "./components/WorkspaceBoundary";
import { apiErrorMessage } from "./lib/apiClient";
import { useObservationFreshness } from "./lib/useObservationFreshness";
import { MapViewProvider } from "./lib/MapViewContext";
import { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  fallbackRuntimeSettings,
  fetchActiveZonesStrict,
  fetchHealthStrict,
  fetchCameraStatusStrict,
  fetchRecentLogsStrict,
  fetchRuntimeSettingsStrict,
  fetchSmokeStatusStrict,
  setCameraSimulation,
} from "./api";
import { PresentationProvider } from "./lib/PresentationContext";
import { AppStatusBar } from "./components/AppStatusBar";
import { AppShell } from "./layout/AppShell";
import { inspectionPreference, readViewPreference, writeViewPreference } from "./lib/viewPreferences";
import { sameInspection, selectInspectionSource, type InspectionSelection } from "./lib/inspectionSelection";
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
  RecentLog,
  RuntimeSettings,
  SmokeStatus,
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
  return <PresentationProvider><MapViewProvider><StudioApp /></MapViewProvider></PresentationProvider>;
}

function StudioApp() {
  const [zones, setZones] = useState<Zone[]>([]);
  const [health, setHealth] = useState<BackendHealth | null>(null);
  const [smokeStatus, setSmokeStatus] = useState<SmokeStatus | null>(null);
  const [smokeReceived,setSmokeReceived]=useState<number|null>(null);
  const smokeFresh=useObservationFreshness(smokeReceived,0,60000);
  const [logsReceived,setLogsReceived]=useState<number|null>(null);
  const logsFresh=useObservationFreshness(logsReceived,0,60000);
  const [logsAvailable,setLogsAvailable]=useState(false);
  const [recentLogs, setRecentLogs] = useState<RecentLog[]>([]);
  const [cameraStatus, setCameraStatus] = useState<CameraStatus | null>(null);
  const [cameraReceived,setCameraReceived]=useState<number|null>(null);
  const [healthReceived,setHealthReceived]=useState<number|null>(null);
  const cameraRecent=useObservationFreshness(cameraReceived,0);
  const healthRecent=useObservationFreshness(healthReceived,0,10000);
  const currentCameraStatus=cameraRecent?cameraStatus:null;
  const currentHealth=healthRecent?health:null;
  const publishCameraStatus=useCallback((next:CameraStatus|null,received=Date.now())=>{setCameraStatus(next);setCameraReceived(next?received:null);},[]);
  const [runtimeSettings, setRuntimeSettings] = useState<RuntimeSettings>(fallbackRuntimeSettings);
  const [liveDetectionCount, setLiveDetectionCount] = useState<number|null>(null);
  const [activePage, setPage] = useState<AppPageId>("network");
  const [workspace, setWorkspace] = useState<WorkspaceId>("network");
  const [visitedPages, setVisitedPages] = useState<AppPageId[]>(["network"]);
  const setActivePage = useCallback((page: AppPageId) => {
    if (page === "junction_network") setBuilderTarget(null);
    if (page === "intelligence") setHistoricalDecision(null);
    if (page === "dataset_review" || page === "model_registry") setRecordTarget(null);
    setPage(page);
    setWorkspace(current => workspaceForPage(page, current).id);
    setVisitedPages(current => current.includes(page) ? current : [...current, page]);
  }, []);
  const openWorkspace = useCallback((id: WorkspaceId) => {
    const destination = WORKSPACES.find(item => item.id === id);
    if (!destination) return;
    if (destination.first === "junction_network") setBuilderTarget(null);
    if (destination.first === "intelligence") setHistoricalDecision(null);
    if (destination.first === "dataset_review" || destination.first === "model_registry") setRecordTarget(null);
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
  const [recordTarget,setRecordTarget]=useState<{kind:"model"|"capture";id:string}|null>(null);
  const [featureSnapshot,setFeatureSnapshot]=useState<FeatureSnapshot|null>(null);
  const [historicalDecision,setHistoricalDecision]=useState<HistoricalDecisionTarget|null>(null);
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
  const settingsGenerationRef = useRef(0);
  const refreshInFlightRef = useRef<Promise<void> | null>(null);
  const cameraModeGenerationRef = useRef(0);

  const refreshAllOnce = useCallback(async () => {
    const started=Date.now();
    const cameraModeGeneration = cameraModeGenerationRef.current;
    const settingsGeneration = settingsGenerationRef.current;
    setRefreshing(true);
    setApiState({ status: "checking", message: "Refreshing API data..." });

    try {
      const [nextHealth, nextSmoke, nextZoneStatus, nextLogs, nextCameraStatus, nextSettings] = await Promise.all([
        fetchHealthStrict().catch(() => null),
        fetchSmokeStatusStrict().catch(()=>null),
        fetchActiveZonesStrict().catch(()=>null),
        fetchRecentLogsStrict().catch(()=>null),
        fetchCameraStatusStrict().catch(() => null),
        fetchRuntimeSettingsStrict().catch(() => null),
      ]);

      setHealth(nextHealth);setHealthReceived(nextHealth?started:null);
      setSmokeStatus(nextSmoke);setSmokeReceived(nextSmoke?started:null);
      setZones(nextZoneStatus?.zones??[]);
      setRecentLogs(nextLogs??[]);setLogsAvailable(nextLogs!==null);setLogsReceived(nextLogs?started:null);
      if (cameraModeGeneration === cameraModeGenerationRef.current) {
        publishCameraStatus(nextCameraStatus,started);
      }
      if (nextSettings && settingsGeneration === settingsGenerationRef.current) {
        setRuntimeSettings(nextSettings);
      }

      const fallbackMode = !nextHealth || nextHealth.status !== "ok" || nextHealth.mode.includes("fallback") || Boolean(nextSmoke?.mode.includes("fallback"));
      setApiState({
        status: fallbackMode ? "fallback" : "connected",
        message: fallbackMode
          ? "Backend health not confirmed. Current workspace evidence is unavailable until qualified separately."
          : "Backend health confirmed; workspace evidence is qualified separately.",
        checkedAt: new Date().toLocaleTimeString(),
      });
    } catch (error) {
      setApiState({
        status: "failed",
        message: apiErrorMessage(error,"Unknown refresh failure."),
        checkedAt: new Date().toLocaleTimeString(),
      });
    } finally {
      setRefreshing(false);
    }
  }, [publishCameraStatus]);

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
    const started=Date.now();
    const generation = cameraModeGenerationRef.current;
    let status: CameraStatus | null;
    try {
      status = await fetchCameraStatusStrict(context.signal);
    } catch {
      status = null;
    }
    if (context.isCurrent() && generation === cameraModeGenerationRef.current) publishCameraStatus(status,started);
  }, [publishCameraStatus]);


  useSerialPolling(async context => {
    const started=Date.now();
    try {
      const next = await fetchHealthStrict(context.signal);
      if (!context.isCurrent()) return;
      setHealth(next);setHealthReceived(started);
      setApiState({status:next.status === "ok" && !next.mode.includes("fallback") ? "connected" : "failed", message:next.status === "ok" ? "Backend health confirmed; workspace evidence is qualified separately." : "Backend health not confirmed.", checkedAt:new Date().toLocaleTimeString()});
    } catch (reason) {
      if (context.isCurrent()) { setHealth(null);setHealthReceived(null); setApiState({status:"failed",message:apiErrorMessage(reason,"Backend unavailable."),checkedAt:new Date().toLocaleTimeString()}); }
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
      publishCameraStatus(await setCameraSimulation(enabled));
    } catch (error) {
      // The request might have reached the server. Never infer the resulting mode.
      setCameraStatus(null);
      setCameraModeError(apiErrorMessage(error,"Camera mode change could not be confirmed."));
    } finally {
      // Discard any bulk refresh that began before or during the transition.
      cameraModeGenerationRef.current += 1;
      changingCameraModeRef.current = false;
      setChangingCameraMode(false);
    }
  }, [waitForCameraStatusIdle,publishCameraStatus]);

  const applyRuntimeSettings = useCallback((settings: RuntimeSettings) => {
    settingsGenerationRef.current += 1;
    setRuntimeSettings(settings);
  }, []);

  function renderPage(page: AppPageId) {
    switch (page) {
      case "network":
        return <NetworkPage onOpen={setActivePage} cameraStatus={currentCameraStatus} inspection={inspection} onInspection={updateInspection} onAnalytics={() => setActivePage("traffic_analytics")}
          onConfigure={id => { setActivePage("junction_network"); setBuilderTarget({ id }); }} />;
      case "technology":
        return <TechnologyWorkspace onSnapshot={snapshot=>{setEvidenceTarget(null);setFeatureSnapshot(snapshot);setActivePage("evidence");}} onRecord={(kind,id)=>{setActivePage(kind==="model"?"model_registry":"dataset_review");setRecordTarget({kind,id});}} inspection={inspection} onInspection={updateInspection} onOpen={page => { setEvidenceTarget(null); setActivePage(page); }} onEvidence={(feature, kind, runId) => { setFeatureSnapshot(null);setEvidenceTarget({feature,kind,runId}); setActivePage("evidence"); }} />;
      case "evidence":
        return <EvidenceWorkspace featureSnapshot={featureSnapshot} onCloseFeatureSnapshot={()=>setFeatureSnapshot(null)} onCapture={id=>{setActivePage("dataset_review");setRecordTarget({kind:"capture",id});}} onOpen={setActivePage} simulationTools={showSimulationTools} target={evidenceTarget} />;
      case "intelligence":
        return <IntelligenceWorkspace onOpen={setActivePage} inspection={inspection} onInspection={updateInspection} historicalDecision={historicalDecision} onCloseHistorical={()=>setHistoricalDecision(null)} />;
      case "architecture":
        return <ArchitectureWorkspace onOpen={setActivePage} />;
      case "research_lab":
        return <ResearchWorkspace onOpen={setActivePage} simulationTools={showSimulationTools} />;
      case "diagnostics_safety":
        return <DiagnosticsWorkspace onOpen={setActivePage} />;
      case "settings":
        return <SettingsPage apiState={currentApiState} health={currentHealth} settings={runtimeSettings} onSettingsChange={applyRuntimeSettings} />;
      case "dashboard":
        return (
          <DashboardPage
            cameraStatus={currentCameraStatus}
            onNavigate={setActivePage}
            health={currentHealth}
            smokeStatus={smokeFresh?smokeStatus:null}
            apiState={currentApiState}
            onRefresh={refreshAll}
            refreshing={refreshing}
          />
        );
      case "live_ai":
        return (
          <LiveAiPage
            context={inspection ? {sourceIds: inspection.sourceIds, preferredSourceId: inspection.preferredSourceId, junctionId: inspection.id} : undefined}
            onSourceChange={id => setInspection(current => current ? selectInspectionSource(current, id) : current)}
            zones={zones}
            cameraStatus={currentCameraStatus}
            onRefresh={refreshAll}
            refreshing={refreshing}
            onDetectionCountChange={setLiveDetectionCount}
          />
        );
      case "camera_sources":
        return (
          <CameraSourcesPage
            showSimulationTools={showSimulationTools}
            status={currentCameraStatus}
            onSimulationChange={changeCameraSimulation}
            onStatusChange={publishCameraStatus}
            changingMode={changingCameraMode}
          />
        );
      case "camera_settings":
        return (
          <CameraSettingsPage
            showSimulationTools={showSimulationTools}
            status={currentCameraStatus}
            onSimulationChange={changeCameraSimulation}
            onStatusChange={publishCameraStatus}
            changingMode={changingCameraMode}
          />
        );
      case "camera_diagnostics":
        return <CameraDiagnosticsPage />;
      case "junction_network":
        return (
          <JunctionNetworkPage
            target={builderTarget ?? analyticsTarget}
            onOpenDevices={()=>setActivePage("camera_settings")}
            showSimulationTools={showSimulationTools}
            cameraStatus={currentCameraStatus}
            changingMode={changingCameraMode}
            onSimulationChange={changeCameraSimulation}
          />
        );
      case "crosswalks":
        return (
          <CrosswalksPage
            showSimulationTools={showSimulationTools}
            cameraStatus={currentCameraStatus}
            changingMode={changingCameraMode}
            onSimulationChange={changeCameraSimulation}
            onCameraStatusChange={publishCameraStatus}
          />
        );
      case "zone_editor":
        return <ZoneEditorPage cameraStatus={currentCameraStatus} />;
      case "traffic_logic":
        return <TrafficLogicPage />;
      case "signal_timing":
        return <SignalTimingPage />;
      case "live_signal_adjustments":
        return <LiveSignalAdjustmentsPage />;
      case "traffic_analytics":
        return <AnalyticsWorkspace target={analyticsTarget} onDecision={record=>{setActivePage("intelligence");setHistoricalDecision(record);}} />;
      case "simulation_lab":
        return <SimulationLabPage />;
      case "dataset_capture":
        return <DatasetCapturePage cameraStatus={currentCameraStatus} />;
      case "dataset_review":
        return <DatasetReviewPage targetCaptureId={recordTarget?.kind==="capture"?recordTarget.id:null} onClearTarget={()=>setRecordTarget(null)} />;
      case "train_export":
        return <TrainExportPage onOpenModels={() => setActivePage("model_registry")} onOpenReview={() => setActivePage("dataset_review")} />;
      case "model_registry":
        return <ModelRegistryPage targetModelId={recordTarget?.kind==="model"?recordTarget.id:null} onClearTarget={()=>setRecordTarget(null)} runtimeSettings={runtimeSettings} onSettingsChange={applyRuntimeSettings} />;
      case "logs":
        return <LogsPage logs={recentLogs} apiState={currentApiState} onLogsChange={next=>{setRecentLogs(next);setLogsAvailable(true);setLogsReceived(Date.now());}} />;
      default:
        return <DashboardPage cameraStatus={currentCameraStatus} onNavigate={setActivePage} health={currentHealth} smokeStatus={smokeFresh?smokeStatus:null} apiState={currentApiState} onRefresh={refreshAll} refreshing={refreshing} />;
    }
  }

  const toggleSimulationTools = () => {
    if (showSimulationTools && activePage === "simulation_lab") setActivePage("dashboard");
    setShowSimulationTools((current) => !current);
  };

  const currentApiState:ApiConnectionState=apiState.status==="connected"&&!healthRecent?{status:"failed",message:"Backend health snapshot expired; refresh required.",checkedAt:apiState.checkedAt}:apiState;
  const statusBarDetectionCount = activePage === "live_ai" ? liveDetectionCount : null;

  return (
    <>
      <AppShell apiState={currentApiState} cameraStatus={currentCameraStatus} activePage={activePage} workspace={workspace} onPageChange={setActivePage} onWorkspaceChange={openWorkspace} showSimulationTools={showSimulationTools} onSimulationToolsToggle={toggleSimulationTools}>
        {cameraModeError && <p className="error-message" role="alert">Camera mode: {cameraModeError} <button type="button" onClick={() => setCameraModeError(null)}>Dismiss</button></p>}
        {visitedPages.map(page => <WorkspaceVisibility key={page} active={page === activePage && (page !== "simulation_lab" || showSimulationTools)}>
          <WorkspaceBoundary workspace={page} onNetwork={()=>setActivePage("network")}><Suspense fallback={<section className="panel" role="status">Loading workspace…</section>}>{renderPage(page)}</Suspense></WorkspaceBoundary>
        </WorkspaceVisibility>)}
      </AppShell>
      <AppStatusBar cameraModeError={cameraModeError} cameraStatus={currentCameraStatus} recentLogs={logsAvailable&&logsFresh?recentLogs:undefined} apiState={currentApiState} detectionCount={statusBarDetectionCount} preview={activePage === "live_ai"} />
    </>
  );
}
