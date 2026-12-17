const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync } = require("node:child_process");

const root = path.resolve(__dirname, "..");
const temp = fs.mkdtempSync(path.join(os.tmpdir(), "mesh-workspaces-"));
try {
  fs.mkdirSync(path.join(temp, "constants"));
  fs.mkdirSync(path.join(temp, "types"));
  fs.mkdirSync(path.join(temp, "lib"));
  fs.copyFileSync(path.join(root, "src/constants/workspaces.ts"), path.join(temp, "constants/workspaces.ts"));
  fs.copyFileSync(path.join(root, "src/types/app.ts"), path.join(temp, "types/app.ts"));
  fs.copyFileSync(path.join(root, "src/types/junctionNetwork.ts"), path.join(temp, "types/junctionNetwork.ts"));
  fs.copyFileSync(path.join(root, "src/lib/networkMapModel.ts"), path.join(temp, "lib/networkMapModel.ts"));
  fs.writeFileSync(path.join(temp, "package.json"), '{"type":"commonjs"}');
  fs.writeFileSync(path.join(temp, "tsconfig.json"), JSON.stringify({
    compilerOptions: { target: "ES2021", module: "CommonJS", types: [], strict: true, outDir: "dist" },
    include: ["constants/*.ts", "types/*.ts", "lib/*.ts"]
  }));
  execFileSync(process.execPath, [path.join(root, "node_modules/typescript/bin/tsc"), "-p", temp], { stdio: "inherit" });
  const { LAYERS, WORKSPACES, workspaceForPage, layerForWorkspace } = require(path.join(temp, "dist/constants/workspaces.js"));
  assert.deepEqual(LAYERS.map(layer => layer.id), ["operation", "configuration", "engineering"]);
  assert.ok(LAYERS.every(layer => layer.workspaces.length === 4));
  assert.equal(new Set(WORKSPACES.map(item => item.id)).size, 12);
  assert.equal(WORKSPACES[0].first, "network");
  for (const layer of LAYERS) for (const item of layer.workspaces) {
    assert.ok(item.pages.includes(item.first));
    assert.equal(layerForWorkspace(item.id), layer.id);
    for (const page of item.pages) assert.equal(workspaceForPage(page, item.id).id, item.id);
  }
  assert.equal(workspaceForPage("live_ai", "intelligence").id, "intelligence");
  assert.equal(workspaceForPage("live_ai", "network").id, "network");
  const { sourceKind, phaseAspects, mapPosition, mapStructureKey, mapNode } = require(path.join(temp, "dist/lib/networkMapModel.js"));
  assert.equal(sourceKind(["esp32_cam", "simulation"]), "mixed");
  assert.equal(sourceKind(["other_source"]), "unknown");
  assert.deepEqual(phaseAspects("unknown"), { vehicle: null, pedestrian: null });
  assert.deepEqual(phaseAspects("pedestrian_green"), { vehicle: "red", pedestrian: "green" });
  assert.deepEqual(mapPosition({ x: 50, y: 50 }), { x: 0, z: 0 });
  const node = mapNode({ id: "j", label: "J", position: { x: 50, y: 50 }, enabled: true,
    cameras: [], warning_count: 0, live: { available: true, source_mapping_matched: false, observation_provenance: "ai_detection", phase: "vehicle_green" } });
  assert.equal(node.observed, false);
  assert.equal(node.phase, null);
  assert.equal(mapStructureKey([node], []), mapStructureKey([{ ...node, phase: "vehicle_green" }], []));
  console.log("[PASS] M.E.S.H. workspace navigation contracts");
} finally {
  fs.rmSync(temp, { recursive: true, force: true });
}
