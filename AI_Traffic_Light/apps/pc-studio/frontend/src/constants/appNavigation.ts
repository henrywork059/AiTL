import type { AppPageId, AppPageSummary, AppSection } from "../types/app";
import { PROJECT_VERSION_LABEL } from "./projectVersion";

export const APP_VERSION_LABEL = PROJECT_VERSION_LABEL;

export const PAGE_DETAILS: Record<AppPageId, AppPageSummary> = {
  network: { id: "network", label: "Network", shortLabel: "Network", description: "Inspect the junction network.", status: "test-ready" },
  technology: { id: "technology", label: "Technology", shortLabel: "Technology", description: "Explore technology and capabilities.", status: "test-ready" },
  evidence: { id: "evidence", label: "Evidence", shortLabel: "Evidence", description: "Inspect available evidence.", status: "test-ready" },
  intelligence: { id: "intelligence", label: "Intelligence", shortLabel: "Intelligence", description: "Inspect perception and decisions.", status: "test-ready" },
  architecture: { id: "architecture", label: "Architecture", shortLabel: "Architecture", description: "Inspect system ownership and interfaces.", status: "test-ready" },
  research_lab: { id: "research_lab", label: "Research Lab", shortLabel: "Research Lab", description: "Open isolated experiments and development tools.", status: "test-ready" },
  diagnostics_safety: { id: "diagnostics_safety", label: "Diagnostics & Safety", shortLabel: "Diagnostics", description: "Inspect health and safety boundaries.", status: "test-ready" },
  settings: { id: "settings", label: "System settings", shortLabel: "Settings", description: "Configure runtime defaults.", status: "test-ready" },
  dashboard: { id: "dashboard", label: "Dashboard", shortLabel: "Overview", description: "Backend health, validation and system state.", status: "stable" },
  live_ai: { id: "live_ai", label: "Camera AI Preview", shortLabel: "AI Preview", description: "View live camera frames, model detections and per-class results.", status: "test-ready" },
  camera_sources: { id: "camera_sources", label: "Camera Sources (Legacy)", shortLabel: "Legacy Sources", description: "Legacy camera source screen; replaced by Camera Settings.", status: "legacy" },
  camera_settings: { id: "camera_settings", label: "Camera Settings", shortLabel: "Cameras", description: "Manage physical cameras and mirrored simulation pairs.", status: "stable" },
  camera_diagnostics: { id: "camera_diagnostics", label: "Camera Diagnostics", shortLabel: "Diagnostics", description: "Test ESP camera connections and streaming performance.", status: "test-ready" },
  crosswalks: { id: "crosswalks", label: "Crosswalks", shortLabel: "Crosswalks", description: "Configure crosswalks, regions, edge labels and paired cameras.", status: "stable" },
  junction_network: { id: "junction_network", label: "Network", shortLabel: "Network", description: "Monitor saved crossings and connect their numbered edges.", status: "test-ready" },
  zone_editor: { id: "zone_editor", label: "Region Editor (Legacy)", shortLabel: "Legacy Regions", description: "Legacy region editor, retained for compatibility.", status: "legacy" },
  signal_timing: { id: "signal_timing", label: "Traffic Light Settings", shortLabel: "Default Timing", description: "Configure protected default vehicle and pedestrian signal times.", status: "test-ready" },
  live_signal_adjustments: { id: "live_signal_adjustments", label: "Live Signal Adjustments", shortLabel: "Live Adjustments", description: "Configure protected AI-triggered signal adjustment scenarios.", status: "test-ready" },
  traffic_logic: { id: "traffic_logic", label: "Signal Control", shortLabel: "Signal Control", description: "Configure signal scenarios, timing and decision rules.", status: "test-ready" },
  traffic_analytics: { id: "traffic_analytics", label: "Traffic Analytics", shortLabel: "Analytics", description: "Review measured occupancy and tracked traffic flow.", status: "test-ready" },
  simulation_lab: { id: "simulation_lab", label: "Simulation Experiments", shortLabel: "Experiments", description: "Compare signal policies in repeatable simulations.", status: "test-ready" },
  dataset_capture: { id: "dataset_capture", label: "Dataset Capture", shortLabel: "Capture", description: "Capture images and associated metadata.", status: "test-ready" },
  dataset_review: { id: "dataset_review", label: "Dataset Review", shortLabel: "Review", description: "Review, label and organize captured data.", status: "test-ready" },
  train_export: { id: "train_export", label: "Model Training", shortLabel: "Training", description: "Train local models and review training metrics.", status: "test-ready" },
  model_registry: { id: "model_registry", label: "AI Models", shortLabel: "Models", description: "Select trained inference models and configure AI detection defaults.", status: "test-ready" },
  logs: { id: "logs", label: "System Logs", shortLabel: "Logs", description: "Inspect backend events, errors and request IDs.", status: "test-ready" },
};

export const APP_SECTIONS: AppSection[] = [
  { id: "operate", label: "Overview", pages: [PAGE_DETAILS.dashboard, PAGE_DETAILS.logs] },
  { id: "devices", label: "Devices", pages: [PAGE_DETAILS.camera_settings, PAGE_DETAILS.camera_diagnostics] },
  { id: "traffic", label: "Network", pages: [PAGE_DETAILS.crosswalks, PAGE_DETAILS.junction_network, PAGE_DETAILS.signal_timing, PAGE_DETAILS.live_signal_adjustments, PAGE_DETAILS.traffic_logic] },
  { id: "simulation", label: "Simulation", pages: [PAGE_DETAILS.simulation_lab] },
  { id: "ai", label: "AI Lab", pages: [PAGE_DETAILS.model_registry, PAGE_DETAILS.live_ai, PAGE_DETAILS.dataset_capture, PAGE_DETAILS.dataset_review, PAGE_DETAILS.train_export] },
  { id: "analytics", label: "Analytics", pages: [PAGE_DETAILS.traffic_analytics] },
];

export function visibleSections(showSimulationTools: boolean): AppSection[] {
  return APP_SECTIONS.map(section => ({
    ...section, pages: section.pages.filter(page => showSimulationTools || page.id !== "simulation_lab"),
  })).filter(section => section.pages.length > 0);
}
