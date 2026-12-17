import { API_BASE } from "../api";
import type { JunctionNetworkConfig, JunctionNetworkOverview } from "../types/junctionNetwork";
import { requestJsonStrict } from "./apiClient";

export async function fetchJunctionNetworkOverview(signal?: AbortSignal): Promise<JunctionNetworkOverview> {
  return requestJsonStrict<JunctionNetworkOverview>(`${API_BASE}/api/traffic/network/overview`, { signal });
}

export async function saveJunctionNetwork(config: JunctionNetworkConfig, expectedConfig?: JunctionNetworkConfig): Promise<JunctionNetworkConfig> {
  return requestJsonStrict<JunctionNetworkConfig>(`${API_BASE}/api/traffic/network`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ config, expected_config: expectedConfig }),
  });
}

export async function resetJunctionNetwork(expectedConfig?: JunctionNetworkConfig): Promise<JunctionNetworkConfig> {
  return requestJsonStrict<JunctionNetworkConfig>(`${API_BASE}/api/traffic/network/reset`, { method: "POST", ...(expectedConfig ? { headers: { "Content-Type": "application/json" }, body: JSON.stringify({ expected_config: expectedConfig }) } : {}) });
}
