import { API_BASE } from "../api";
import { requestJsonStrict } from "./apiClient";
import type { CrosswalkConfig } from "../types/crosswalks";

export function fetchCrosswalks(signal?: AbortSignal): Promise<CrosswalkConfig> {
  return requestJsonStrict<CrosswalkConfig>(API_BASE + "/api/crosswalks",{signal});
}

export function saveCrosswalks(config: CrosswalkConfig, expectedConfig?:CrosswalkConfig|null): Promise<CrosswalkConfig> {
  return requestJsonStrict<CrosswalkConfig>(API_BASE + "/api/crosswalks", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ config, expected_config:expectedConfig }),
  });
}
