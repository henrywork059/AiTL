export type AppPageId =
  | "network"
  | "technology"
  | "evidence"
  | "intelligence"
  | "architecture"
  | "research_lab"
  | "diagnostics_safety"
  | "settings"
  | "dashboard"
  | "live_ai"
  | "camera_sources"
  | "camera_settings"
  | "camera_diagnostics"
  | "junction_network"
  | "crosswalks"
  | "zone_editor"
  | "traffic_logic"
  | "signal_timing"
  | "live_signal_adjustments"
  | "traffic_analytics"
  | "simulation_lab"
  | "dataset_capture"
  | "dataset_review"
  | "train_export"
  | "model_registry"
  | "logs";

export type AppSection = {
  id: string;
  label: string;
  pages: AppPageSummary[];
};

export type AppPageSummary = {
  id: AppPageId;
  label: string;
  shortLabel: string;
  description: string;
  status: "template" | "mock" | "planned" | "test-ready" | "stable" | "legacy";
};

export type FunctionStatus = "implemented" | "placeholder" | "planned" | "later";

export type FunctionItem = {
  id: string;
  area: string;
  label: string;
  description: string;
  status: FunctionStatus;
};
