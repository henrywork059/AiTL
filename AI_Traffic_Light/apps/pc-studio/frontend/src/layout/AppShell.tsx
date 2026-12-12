import { useState, type ReactNode } from "react";
import { APP_VERSION_LABEL, PAGE_DETAILS, visibleSections } from "../constants/appNavigation";
import type { ApiConnectionState, CameraStatus } from "../types";
import { TooltipLayer } from "../components/Overlays";
import { Icon } from "../components/Icon";
import type { AppPageId } from "../types/app";

type Props = {
  activePage: AppPageId;
  onPageChange: (page: AppPageId) => void;
  showSimulationTools: boolean;
  onSimulationToolsToggle: () => void;
  apiState: ApiConnectionState;
  cameraStatus: CameraStatus | null;
  children: ReactNode;
};

export function AppShell({ activePage, onPageChange, showSimulationTools, onSimulationToolsToggle, apiState, cameraStatus, children }: Props) {
  const page = PAGE_DETAILS[activePage];
  const sections = visibleSections(showSimulationTools);
  const mode = apiState.status !== "connected" || !cameraStatus ? "Source unknown" : cameraStatus.simulation_enabled ? (cameraStatus.simulation_paused ? "Simulation paused" : "Simulation") : "Receiver mode";

  const [primaryOpen, setPrimaryOpen] = useState(false);
  const [secondaryOpen, setSecondaryOpen] = useState(false);
  const [headerOpen, setHeaderOpen] = useState(false);
  const activeSection = sections.find(section => section.pages.some(item => item.id === activePage));

  return (
    <div className="app-frame">
      <TooltipLayer />
      <a className="workspace-skip-link" href="#workspace-content">Skip to workspace</a>
      <header className={`application-header ${headerOpen ? "is-open" : ""}`}>
        <button type="button" className="edge-toggle" aria-label="Application header" aria-expanded={headerOpen} onClick={() => setHeaderOpen(!headerOpen)}><Icon name="menu" /></button>
        <div className="brand-block"><h1>M.E.S.H.</h1><button type="button" className="simulation-tools-toggle" aria-pressed={showSimulationTools} onClick={onSimulationToolsToggle}>Simulation tools</button></div>
        <div className="workspace-context" aria-label="Last reported system context"><span>API: {apiState.status}</span><span>{mode}</span><span>{APP_VERSION_LABEL}</span></div>
      </header>
      <aside className={`sidebar primary-rail ${primaryOpen ? "is-open" : ""}`} aria-label="Primary navigation">
        <button type="button" className="rail-toggle" aria-label="Expand primary navigation" aria-expanded={primaryOpen} onClick={() => setPrimaryOpen(!primaryOpen)}><Icon name="menu" /><span className="rail-label">Workspaces</span></button>
        <nav className="side-nav" aria-label="PC Studio groups">
          {sections.map(section => <button key={section.id} type="button" className={`nav-button ${section.id === activeSection?.id ? "active" : ""}`} data-tooltip={`Open ${section.label} workspaces`} aria-label={section.label} aria-current={section.id === activeSection?.id ? "true" : undefined} onClick={() => { onPageChange(section.pages[0].id); setPrimaryOpen(false); }}><Icon name={section.id} /><span className="rail-label">{section.label}</span></button>)}
        </nav>
        <span className="rail-monogram" aria-hidden="true">M.</span>
      </aside>
      <aside className={`secondary-rail ${secondaryOpen ? "is-open" : ""}`} aria-label="Secondary navigation">
        <button type="button" className="rail-toggle" aria-label="Expand secondary navigation" aria-expanded={secondaryOpen} onClick={() => setSecondaryOpen(!secondaryOpen)}><Icon name="chevron" /><span className="rail-label">{activeSection?.label || "Workspace"}</span></button>
        <nav aria-label="PC Studio pages">{activeSection?.pages.map(navPage => <button key={navPage.id} type="button" className={`nav-button ${activePage === navPage.id ? "active" : ""}`} data-tooltip={navPage.description} aria-label={navPage.label} aria-current={activePage === navPage.id ? "page" : undefined} onClick={() => { onPageChange(navPage.id); setSecondaryOpen(false); }}><Icon name="page" /><span className="rail-label">{navPage.shortLabel}</span></button>)}</nav>
      </aside>
      {(primaryOpen || secondaryOpen) && <button type="button" className="rail-backdrop" aria-label="Close navigation" onClick={() => { setPrimaryOpen(false); setSecondaryOpen(false); }} />}
      <main className="content-frame" id="workspace-content" tabIndex={-1}>
        <header className="page-header"><h1>{page.label}</h1></header>
        <div className="workspace-page" data-workspace={activePage}>{children}</div>
      </main>
    </div>
  );
}
