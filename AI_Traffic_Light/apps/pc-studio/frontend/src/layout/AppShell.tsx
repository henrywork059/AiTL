import { useEffect, useRef, useState, type ReactNode } from "react";
import { APP_VERSION_LABEL, PAGE_DETAILS } from "../constants/appNavigation";
import { LAYERS, WORKSPACES, layerForWorkspace, type WorkspaceId } from "../constants/workspaces";
import type { ApiConnectionState, CameraStatus } from "../types";
import type { AppPageId } from "../types/app";
import { TooltipLayer } from "../components/Overlays";
import { usePresentation, type AudienceLanguage } from "../lib/PresentationContext";
import { PresentationGuide } from "../components/PresentationGuide";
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
  const [headerOpen,setHeaderOpen]=useState(true);
  const [railOpen, setRailOpen] = useState(false);
  const railToggle = useRef<HTMLButtonElement>(null);
  const mainRef = useRef<HTMLElement>(null);
  const headerToggle = useRef<HTMLButtonElement>(null);
  useEffect(() => { if (!railOpen) return; const close = (event: KeyboardEvent) => { if (event.key === "Escape") { setRailOpen(false); railToggle.current?.focus(); } }; document.addEventListener("keydown",close); return () => document.removeEventListener("keydown",close); }, [railOpen]);
  const { active, language, setLanguage, toggle, notice, t } = usePresentation();
  const layer = layerForWorkspace(workspace);
  const current = WORKSPACES.find(item => item.id === workspace)!;
  const section = LAYERS.find(item => item.id === layer)!;
  const tools = current.pages.filter(page => showSimulationTools || page !== "simulation_lab");
  const source = apiState.status !== "connected" || !cameraStatus ? "Source unknown" :
    cameraStatus.simulation_enabled ? (cameraStatus.simulation_paused ? "Simulation paused" : "Simulation") : "Receiver mode";

  return <div className={`mesh-app ${headerOpen ? "" : "mesh-header-collapsed"} ${railOpen ? "mesh-rail-open" : ""}`}>
    <TooltipLayer />
    <a className="workspace-skip-link" href="#workspace-content" onClick={event=>{event.preventDefault();mainRef.current?.focus();}}>{t("Skip to workspace")}</a>
    <header className="mesh-header" onDoubleClick={event=>{if(!(event.target as HTMLElement).closest("button,input,select,a")){if(headerOpen)headerToggle.current?.focus();setHeaderOpen(current=>!current);}}}>
      <div className="mesh-brand"><strong>M.E.S.H.</strong><span>PC Studio</span></div>
      <button ref={headerToggle} type="button" aria-expanded={headerOpen} aria-controls="mesh-header-layers mesh-header-tools" onClick={()=>setHeaderOpen(current=>!current)}>{headerOpen?"Collapse header":"Expand header"}</button>
      <nav id="mesh-header-layers" hidden={!headerOpen} className="mesh-layers" aria-label="Application layers">
        {LAYERS.map(item => <button key={item.id} type="button" aria-current={layer === item.id ? "true" : undefined}
          onClick={() => { if (layer !== item.id) onWorkspaceChange(item.workspaces[0].id); }}>{t(item.label)}</button>)}
      </nav>
      <div hidden={!headerOpen} id="mesh-header-tools" className="mesh-header-context">
        <span className="mesh-source">{t(source)}</span>
        <button type="button" aria-pressed={showSimulationTools} onClick={onSimulationToolsToggle}
          aria-label={t("Simulation tools")} title="Show or hide isolated simulation tools"><Icon name="simulation" /><span>{t("Simulation tools")}</span></button>
        <button type="button" aria-pressed={active} onClick={() => { if (!active) onPageChange("network"); toggle(); }}>{t(active ? "Exit presentation" : "Presentation View")}</button>
        {active && <label className="mesh-language">{t("Language")} <select value={language} onChange={e => setLanguage(e.target.value as AudienceLanguage)}>
          <option value="en">English</option><option value="zh-Hant">繁體中文</option>
        </select></label>}
      </div>
    </header>
    <aside className="mesh-rail" aria-label="Workspaces">
      <button ref={railToggle} type="button" className="mesh-rail-toggle" aria-label={railOpen ? "Collapse workspace navigation" : "Expand workspace navigation"} aria-controls="mesh-workspace-navigation" aria-expanded={railOpen}
        onClick={() => setRailOpen(!railOpen)}><Icon name="menu" /><span>Workspaces</span></button>
      <div className="mesh-rail-heading">{t(section.label)}</div>
      <nav id="mesh-workspace-navigation" aria-label={section.label + " workspaces"}>
        {section.workspaces.map(item => <button type="button" key={item.id} aria-label={t(item.label)}
          title={t(item.label)} aria-current={workspace === item.id ? "page" : undefined}
          onClick={() => { onWorkspaceChange(item.id); setRailOpen(false); railToggle.current?.focus(); }}>
          <Icon name={item.icon} /><span>{t(item.label)}</span>
        </button>)}
      </nav>
      <div className="mesh-rail-version">{APP_VERSION_LABEL}</div>
    </aside>
    <main ref={mainRef} className="mesh-main" id="workspace-content" tabIndex={-1}>
      <header className="mesh-page-header"><h1>{t(current.label)}</h1>
        {activePage !== current.first && <span>{t(PAGE_DETAILS[activePage].label)}</span>}
      </header>
      {tools.length > 1 && (workspace !== "network" || activePage !== "network") &&
        <nav className="mesh-tool-nav" aria-label={current.label + " tools"}>
          {tools.map(page => <button key={page} type="button" aria-current={page === activePage ? "page" : undefined}
            onClick={() => onPageChange(page)}>{t(PAGE_DETAILS[page].label)}</button>)}
        </nav>}
      {notice && active && <p role="status" className="warning-box">{t(notice)}</p>}
      <PresentationGuide onOpen={onPageChange} />
      <div className="workspace-page" data-workspace={activePage}>{children}</div>
    </main>
  </div>;
}
