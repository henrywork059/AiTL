import type { AppPageId } from "../types/app";

export type LayerId = "operation" | "configuration" | "engineering";
export type WorkspaceId = "network" | "analytics" | "technology" | "evidence" |
  "builder" | "devices" | "control" | "settings" | "intelligence" | "architecture" | "research" | "diagnostics";
export type Workspace = { id: WorkspaceId; label: string; icon: string; first: AppPageId; pages: AppPageId[] };
export const LAYERS: { id: LayerId; label: string; workspaces: Workspace[] }[] = [
  { id: "operation", label: "Operation", workspaces: [
    { id: "network", label: "Network", icon: "traffic", first: "network", pages: ["network", "live_ai", "dashboard"] },
    { id: "analytics", label: "Analytics", icon: "analytics", first: "traffic_analytics", pages: ["traffic_analytics"] },
    { id: "technology", label: "Technology", icon: "ai", first: "technology", pages: ["technology"] },
    { id: "evidence", label: "Evidence", icon: "page", first: "evidence", pages: ["evidence"] },
  ] },
  { id: "configuration", label: "Configuration", workspaces: [
    { id: "builder", label: "Network builder", icon: "traffic", first: "junction_network", pages: ["junction_network", "crosswalks"] },
    { id: "devices", label: "Devices", icon: "devices", first: "camera_settings", pages: ["camera_settings", "camera_sources", "camera_diagnostics"] },
    { id: "control", label: "Control setup", icon: "operate", first: "traffic_logic", pages: ["traffic_logic", "signal_timing", "live_signal_adjustments", "zone_editor", "crosswalks"] },
    { id: "settings", label: "System settings", icon: "menu", first: "settings", pages: ["settings"] },
  ] },
  { id: "engineering", label: "Engineering", workspaces: [
    { id: "intelligence", label: "Intelligence", icon: "ai", first: "intelligence", pages: ["intelligence", "live_ai", "model_registry"] },
    { id: "architecture", label: "Architecture", icon: "operate", first: "architecture", pages: ["architecture"] },
    { id: "research", label: "Research Lab", icon: "simulation", first: "research_lab", pages: ["research_lab", "simulation_lab", "dataset_capture", "dataset_review", "train_export", "model_registry"] },
    { id: "diagnostics", label: "Diagnostics & Safety", icon: "status", first: "diagnostics_safety", pages: ["diagnostics_safety", "camera_diagnostics", "logs", "dashboard"] },
  ] },
];
export const WORKSPACES = LAYERS.flatMap(layer => layer.workspaces);
export function workspaceForPage(page: AppPageId, preferred?: WorkspaceId): Workspace {
  return WORKSPACES.find(item => item.id === preferred && item.pages.includes(page)) ??
    WORKSPACES.find(item => item.pages.includes(page)) ?? WORKSPACES[0];
}
export function layerForWorkspace(id: WorkspaceId): LayerId {
  return LAYERS.find(layer => layer.workspaces.some(item => item.id === id))?.id ?? "operation";
}
