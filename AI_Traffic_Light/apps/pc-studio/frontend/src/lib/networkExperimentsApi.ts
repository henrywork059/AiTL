import { API_BASE } from "../api";
import { requestBlobStrict, requestJsonStrict } from "./apiClient";
import { isNetworkExperiment, type NetworkExperimentInput, type NetworkExperimentList } from "../types/networkExperiments";

const endpoint = `${API_BASE}/api/traffic/network-experiments`;
export async function fetchNetworkExperiments(signal?: AbortSignal): Promise<NetworkExperimentList> {
  return requestJsonStrict<NetworkExperimentList>(`${endpoint}?limit=50`, { signal });
}
export async function fetchNetworkExperiment(runId: string, signal?: AbortSignal) {
  const value = await requestJsonStrict<unknown>(`${endpoint}/${encodeURIComponent(runId)}`, { signal });
  if (!isNetworkExperiment(value, runId)) throw new Error("Stored network experiment identity or synthetic scope did not match the selected run.");
  return value;
}
export async function runNetworkExperiment(input: NetworkExperimentInput, signal?: AbortSignal) {
  const value = await requestJsonStrict<unknown>(endpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(input), signal });
  if (!isNetworkExperiment(value)) throw new Error("Network experiment creation did not return a verified stored synthetic run.");
  return value;
}
export async function deleteNetworkExperiment(runId: string, signal?: AbortSignal) {
  return requestJsonStrict<{ deleted: boolean; run_id: string }>(`${endpoint}/${encodeURIComponent(runId)}`, { method: "DELETE", signal });
}
export function networkExperimentExportUrl(runId: string, evidence = false) {
  return `${endpoint}/${encodeURIComponent(runId)}/${evidence ? "evidence.csv" : "export.csv"}`;
}
export function exportCombinedNetworkEvidence(runId: string, signal?: AbortSignal) {
  return requestBlobStrict(`${API_BASE}/api/evidence/exports`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ network_run_ids: [runId] }), signal });
}
