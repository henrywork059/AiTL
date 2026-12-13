import { createRoot } from "react-dom/client";
import { NetworkExperimentsPage } from "../src/pages/NetworkExperimentsPage";
import { NETWORK_MODES, type NetworkExperiment } from "../src/types/networkExperiments";
import "../src/styles.css";

const link = { id: "fixture_link", enabled: true, source_intersection_id: "A", destination_intersection_id: "B", source_approach: "east", destination_approach: "west", travel_time_seconds: 8 };
function run(id: string, seed: number): NetworkExperiment {
  return {
    run_id: id, created_at_ms: 1, label: id, prototype_only: true, scope_note: "Synthetic browser fixture only",
    scenario: { kind: "two_intersection_network", duration_seconds: 60, density: "normal", seed, sample_interval_seconds: 1, transfer_share_percent: 70, profile_override: null, link, source_intersection: { id: "A" }, destination_intersection: { id: "B" }, comparison: [...NETWORK_MODES] },
    ...Object.fromEntries(NETWORK_MODES.map((mode, index) => [mode, { mode, timeline: [], network_metrics: {
      total_vehicle_wait_seconds: index === 1 ? 0 : 10 + index,
      total_pedestrian_wait_seconds: 20 + index, total_vehicle_queue_average: index,
      total_pedestrian_queue_average: index + 1, corridor_completed_per_minute: 3 + index,
      corridor_travel_time: { count: index === 6 ? 0 : 2, average_seconds: index === 6 ? 0 : 5 + index },
    } }])),
    decision_evidence: { record_count: 2, applied_count: 1 },
  } as NetworkExperiment;
}

const state = { runs: [run("netexp_a", 11), run("netexp_b", 22)], listFail: false, failedId: "", mismatchId: "", deletes: 0, creates: 0, input: null as unknown, denyDelete: false, exports: 0, exportInput: null as unknown, exportFail: false, holdExport: false, releaseExport: null as (() => void) | null, topologyFail: false, holdId: "", release: null as (() => void) | null, remount: () => {} };
declare global { interface Window { networkFixture: typeof state } }
window.networkFixture = state;
const nativeFetch = window.fetch.bind(window);
window.fetch = async (input, init) => {
  const url = String(input);
  if (url.startsWith("blob:")) return nativeFetch(input, init);
  const method = init?.method ?? "GET";
  const response = (data: unknown, code = 200) => new Response(JSON.stringify(code === 200 ? { ok: true, data, meta: { request_id: "req_network_fixture" } } : { ok: false, error: { code: "FIXTURE", message: "Network fixture failure" }, meta: { request_id: "req_network_fixture" } }), { status: code, headers: { "Content-Type": "application/json" } });
  if (url.endsWith("/api/evidence/exports") && method === "POST") {
    state.exports++; state.exportInput = JSON.parse(String(init?.body));
    if (state.holdExport) await new Promise<void>(resolve => { state.releaseExport = resolve; });
    return state.exportFail ? response({}, 503) : new Response(new Uint8Array([80, 75, 3, 4]), {headers:{"Content-Type":"application/zip","X-Request-ID":"req_network_export"}});
  }
  if (url.endsWith("/api/traffic/network/overview")) return state.topologyFail ? response({}, 503) : response({ network: { intersections: [{ id: "A", enabled: true }, { id: "B", enabled: true }], links: [link] } });
  if (url.includes("/api/traffic/network-experiments?")) return state.listFail ? response({}, 503) : response({ experiments: state.runs.map(({ run_id, created_at_ms, label, scenario }) => ({ run_id, created_at_ms, label, scenario })), total: state.runs.length, prototype_only: true });
  if (url.endsWith("/api/traffic/network-experiments") && method === "POST") {
    state.creates++; state.input = JSON.parse(String(init?.body));
    const next = run("netexp_created", (state.input as { seed: number }).seed); state.runs.unshift(next); return response(next);
  }
  const id = url.split("/").pop()!;
  if (method === "DELETE") {
    state.deletes++;
    if (state.denyDelete) return response({ deleted: true, run_id: "netexp_wrong" });
    state.runs = state.runs.filter(item => item.run_id !== id); return response({ deleted: true, run_id: id });
  }
  if (id === state.holdId) await new Promise<void>(resolve => { state.release = resolve; });
  if (id === state.failedId) return response({}, 503);
  const found = state.runs.find(item => item.run_id === id);
  return found ? response(id === state.mismatchId ? { ...found, run_id: "netexp_wrong" } : found) : response({}, 404);
};
let root = createRoot(document.getElementById("root")!);
function mount() { root.render(<main style={{ padding: "2vw" }}><NetworkExperimentsPage /></main>); }
state.remount = () => { root.unmount(); root = createRoot(document.getElementById("root")!); mount(); };
mount();
