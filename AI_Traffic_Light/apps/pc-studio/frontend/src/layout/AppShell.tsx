import { useState, type ReactNode } from "react";
import { APP_VERSION_LABEL, PAGE_DETAILS } from "../constants/appNavigation";
import { LAYERS, WORKSPACES, layerForWorkspace, type WorkspaceId } from "../constants/workspaces";
import type { ApiConnectionState, CameraStatus } from "../types";
import type { AppPageId } from "../types/app";
import { TooltipLayer } from "../components/Overlays";
import { Icon } from "../components/Icon";

type Props = {
  activePage: AppPageId;
  workspace: WorkspaceId;
  onPageChange: (page: AppPageId) => void;
  onWorkspaceChange: (workspace: WorkspaceId) => void;
  showSimulationTools: boolean;
  onSimulationToolsToggle: () => void;
  apiState: ApiConnectionState;
  cameraStatus: CameraStatus | null;
  children: ReactNode;
};

export function AppShell({ activePage, workspace, onPageChange, onWorkspaceChange, showSimulationTools,
  onSimulationToolsToggle, apiState, cameraStatus, children }: Props) {
  const [railOpen, setRailOpen] = useState(false);
  const layer = layerForWorkspace(workspace);
  const current = WORKSPACES.find(item => item.id === workspace)!;
  const section = LAYERS.find(item => item.id === layer)!;
  const tools = current.pages.filter(page => showSimulationTools || page !== "simulation_lab");
  const source = apiState.status !== "connected" || !cameraStatus ? "Source unknown" :
    cameraStatus.simulation_enabled ? (cameraStatus.simulation_paused ? "Simulation paused" : "Simulation") : "Receiver mode";

  return <div className={`mesh-app ${railOpen ? "mesh-rail-open" : ""}`}>
    <TooltipLayer />
    <a className="workspace-skip-link" href="#workspace-content">Skip to workspace</a>
    <header className="mesh-header">
      <div className="mesh-brand"><strong>M.E.S.H.</strong><span>PC Studio</span></div>
      <nav className="mesh-layers" aria-label="Application layers">
        {LAYERS.map(item => <button key={item.id} type="button" aria-current={layer === item.id ? "true" : undefined}
          onClick={() => { if (layer !== item.id) onWorkspaceChange(item.workspaces[0].id); }}>{item.label}</button>)}
      </nav>
      <div className="mesh-header-context">
        <span className="mesh-source">{source}</span>
        <button type="button" aria-pressed={showSimulationTools} onClick={onSimulationToolsToggle}
          title="Show or hide isolated simulation tools"><Icon name="simulation" /><span>Simulation tools</span></button>
      </div>
    </header>
    <aside className="mesh-rail" aria-label="Workspaces">
      <button type="button" className="mesh-rail-toggle" aria-label="Expand workspace navigation" aria-expanded={railOpen}
        onClick={() => setRailOpen(!railOpen)}><Icon name="menu" /><span>Workspaces</span></button>
      <div className="mesh-rail-heading">{section.label}</div>
      <nav aria-label={section.label + " workspaces"}>
        {section.workspaces.map(item => <button type="button" key={item.id} aria-label={item.label}
          title={item.label} aria-current={workspace === item.id ? "page" : undefined}
          onClick={() => { onWorkspaceChange(item.id); setRailOpen(false); }}>
          <Icon name={item.icon} /><span>{item.label}</span>
        </button>)}
      </nav>
      <div className="mesh-rail-version">{APP_VERSION_LABEL}</div>
    </aside>
    <main className="mesh-main" id="workspace-content" tabIndex={-1}>
      <header className="mesh-page-header"><h1>{current.label}</h1>
        {activePage !== current.first && <span>{PAGE_DETAILS[activePage].label}</span>}
      </header>
      {tools.length > 1 && (workspace !== "network" || activePage !== "network") &&
        <nav className="mesh-tool-nav" aria-label={current.label + " tools"}>
          {tools.map(page => <button key={page} type="button" aria-current={page === activePage ? "page" : undefined}
            onClick={() => onPageChange(page)}>{PAGE_DETAILS[page].label}</button>)}
        </nav>}
      <div className="workspace-page" data-workspace={activePage}>{children}</div>
    </main>
  </div>;
}
