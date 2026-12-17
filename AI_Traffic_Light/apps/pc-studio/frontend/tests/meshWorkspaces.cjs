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
  fs.copyFileSync(path.join(root, "src/types.ts"), path.join(temp, "types.ts"));
  fs.copyFileSync(path.join(root, "src/lib/junctionDraftValidation.ts"), path.join(temp, "lib/junctionDraftValidation.ts"));
  fs.copyFileSync(path.join(root, "src/lib/analyticsHistory.ts"), path.join(temp, "lib/analyticsHistory.ts"));
  fs.copyFileSync(path.join(root, "src/lib/networkMapModel.ts"), path.join(temp, "lib/networkMapModel.ts"));
  fs.copyFileSync(path.join(root, "src/lib/networkObservation.ts"), path.join(temp, "lib/networkObservation.ts"));
  fs.copyFileSync(path.join(root, "src/lib/cooperationContext.ts"), path.join(temp, "lib/cooperationContext.ts"));
  fs.copyFileSync(path.join(root, "src/lib/crossingEvidenceState.ts"), path.join(temp, "lib/crossingEvidenceState.ts"));
  for (const file of ["junctionNetworkView.ts", "regionCounts.ts", "inspectionSelection.ts", "configComparison.ts", "showcaseEvidence.ts", "viewPreferences.ts"]) fs.copyFileSync(path.join(root, "src/lib", file), path.join(temp, "lib", file));
  fs.copyFileSync(path.join(root, "src/types/crosswalks.ts"), path.join(temp, "types/crosswalks.ts"));
  fs.writeFileSync(path.join(temp, "package.json"), '{"type":"commonjs"}');
  fs.writeFileSync(path.join(temp, "tsconfig.json"), JSON.stringify({
    compilerOptions: { target: "ES2021", module: "CommonJS", types: [], strict: true, outDir: "dist" },
    include: ["constants/*.ts", "types/*.ts", "lib/*.ts", "types.ts"]
  }));
  execFileSync(process.execPath, [path.join(root, "node_modules/typescript/bin/tsc"), "-p", temp], { stdio: "inherit" });
  const { inspectionPreference, languagePreference, booleanPreference, readViewPreference } = require(path.join(temp,"dist/lib/viewPreferences.js"));
  assert.deepEqual(inspectionPreference({id:"j",preferredSourceId:"cam",sourceIds:["untrusted"],enabled:true}),{id:"j",preferredSourceId:"cam"});
  assert.equal(inspectionPreference({id:"../bad"}),null);
  assert.equal(inspectionPreference({id:"j",preferredSourceId:42}).preferredSourceId,null);
  assert.equal(languagePreference("zh-Hant"),"zh-Hant");assert.equal(languagePreference("invalid"),"en");
  assert.equal(booleanPreference("false",true),true);assert.equal(booleanPreference(false,true),false);
  assert.equal(readViewPreference("inspection"),null); // storage absent in Node
  const { chooseInspectionSource, inspectionSelection, sameInspection } = require(path.join(temp, "dist/lib/inspectionSelection.js"));
  assert.equal(chooseInspectionSource(["a","b"],"b","a"),"b");
  assert.equal(chooseInspectionSource(["a"],"b","b"),"a");
  assert.equal(chooseInspectionSource([],"b","a"),null);
  const selection=inspectionSelection({id:"j",source_ids:["a","b"],primary_source_id:"a"},null);
  assert.equal(selection.preferredSourceId,"a");
  assert.equal(inspectionSelection({id:"other",source_ids:["a","b"],primary_source_id:"b"},selection).preferredSourceId,"b");
  assert.ok(sameInspection(selection,{...selection,sourceIds:["a","b"]}));
  const { sameConfig } = require(path.join(temp,"dist/lib/configComparison.js"));
  assert.ok(sameConfig({b:1,a:{x:1,y:2}},{a:{y:2,x:1},b:1}));
  assert.ok(!sameConfig({ids:["a","b"]},{ids:["b","a"]}));
  assert.ok(!sameConfig({x:1},{x:2}));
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
  const rawNode = { id: "j", label: "J", position: { x: 50, y: 50 }, enabled: true,
    cameras: [], warning_count: 0, live: { available: true, source_mapping_matched: false, observation_provenance: "ai_detection", phase: "vehicle_green" } };
  const node = mapNode(rawNode);
  assert.equal(node.observed, false);
  assert.equal(node.phase, null);
  assert.equal(mapStructureKey([node], []), mapStructureKey([{ ...node, phase: "vehicle_green" }], []));
  const { currentNetworkObservation, networkMapNodes, networkEvents, currentMapSimulation } = require(path.join(temp, "dist/lib/networkObservation.js"));
  const liveNode = { ...rawNode, source_ids: ["cam"], live: { available: true, source_id: "cam",
    source_mapping_matched: true, observation_provenance: "ai_detection", source_timestamp_ms: 9000, phase: "vehicle_green" }, events: [] };
  const overview = { generated_at_ms: 10000, current_frame_source_id: "cam", observation_intersection_id: "j", junctions: [liveNode] };
  assert.equal(currentNetworkObservation(liveNode, overview, 0), true);
  const { showcaseEvidence } = require(path.join(temp,"dist/lib/showcaseEvidence.js"));
  const physical={...liveNode,cameras:[{source_id:"cam",kind:"esp32_cam",saved:true,stream_connected:true}],live:{...liveNode.live,pipeline_source_active:true}};
  const physicalOverview={...overview,simulation_enabled:false,observation_provenance:"ai_detection",junctions:[physical]};
  assert.equal(showcaseEvidence(physicalOverview,physical,"cam",true,0),"physical_camera");
  assert.equal(showcaseEvidence(physicalOverview,physical,"cam",true,4001),"unavailable");
  assert.equal(showcaseEvidence(physicalOverview,physical,"other",true,0),"unavailable");
  assert.equal(showcaseEvidence(physicalOverview,physical,"cam",false,0),"unavailable");
  assert.equal(showcaseEvidence({...physicalOverview,simulation_enabled:true},physical,"cam",true,0),"unavailable");
  assert.equal(showcaseEvidence(physicalOverview,{...physical,cameras:[]},"cam",true,0),"unavailable");
  const synthetic={...physical,cameras:[{source_id:"cam",kind:"simulation"}],live:{...physical.live,observation_provenance:"simulation"}};
  assert.equal(showcaseEvidence({...physicalOverview,simulation_enabled:true,observation_provenance:"simulation"},synthetic,"cam",true,0),"simulation");
  const manual={...physical,live:{...physical.live,observation_provenance:"manual_test"}};
  assert.equal(showcaseEvidence({...physicalOverview,observation_provenance:"manual_test"},manual,"cam",true,0),"manual_test");
  assert.equal(currentNetworkObservation(liveNode, overview, 4001), false);
  assert.equal(currentNetworkObservation(liveNode, { ...overview, current_frame_source_id: "other" }, 0), false);
  assert.equal(networkMapNodes(overview, 0, false)[0].phase, null);
  const { mapAlertNodes } = require(path.join(temp,"dist/lib/networkMapModel.js"));
  const warning={...node,id:"warning",warning:true,alerts:[{severity:"warning",message:"Warning"}]};
  const critical={...node,id:"critical",warning:true,alerts:[{severity:"critical",message:"Critical"}]};
  assert.deepEqual(mapAlertNodes([warning,node,critical]).map(n=>n.id),[critical.id,warning.id]);
  assert.deepEqual(networkMapNodes({...overview,junctions:[{...liveNode,warnings:[{severity:"critical",message:"Old"}],warning_count:1}]},0,false)[0].alerts,[]);
  assert.deepEqual(networkEvents(overview, 0), []);
  const {mergeNetworkEvents,visionSignalEvidence}=require(path.join(temp,"dist/lib/networkObservation.js"));
  const seenEvent={key:"a",junction:"j",source:"cam",label:"test",detail:null,provenance:"ai_detection",severity:"critical",firstSeenMs:100,lastSeenMs:100};
  assert.deepEqual(mergeNetworkEvents([seenEvent],[{...seenEvent,firstSeenMs:200,lastSeenMs:200}]),[{...seenEvent,lastSeenMs:200}]);
  assert.deepEqual(mergeNetworkEvents([seenEvent],[]),[seenEvent]);
  const secondSource={...seenEvent,key:"b",source:"other",firstSeenMs:300,lastSeenMs:300};
  assert.deepEqual(mergeNetworkEvents([seenEvent],[secondSource]).map(e=>e.source),["other","cam"]);
  const eventNode={...liveNode,events:[{type:"fixture",label:"event",detail:null,provenance:"ai_detection",severity:"critical"}]};
  assert.equal(networkEvents({...overview,junctions:[eventNode]},0).length,1);
  assert.equal(networkEvents({...overview,junctions:[eventNode]},4001).length,0);
  assert.equal(mergeNetworkEvents([seenEvent],Array.from({length:50},(_,i)=>({...seenEvent,key:String(i),lastSeenMs:200+i}))).length,40);
  assert.equal(visionSignalEvidence({data:overview,receivedAt:10000},"cam","j",10000).phase,"vehicle_green");
  assert.equal(visionSignalEvidence({data:overview,receivedAt:10000},"other","j",10000),null);
  assert.equal(visionSignalEvidence({data:overview,receivedAt:10000},"cam","other",10000),null);
  assert.equal(visionSignalEvidence({data:overview,receivedAt:10000},"cam","j",14001),null);
  const {mapDetailLevel}=require(path.join(temp,"dist/lib/networkMapModel.js"));
  assert.deepEqual([146,145,55,54].map(mapDetailLevel),["far","middle","middle","near"]);
  const scene = { source_id: "cam", width: 1280, height: 720,
    observation: { source_id: "cam", observation_kind: "synthetic_ground_truth", received_at_ms: 9000 } };
  assert.equal(currentMapSimulation(scene, overview, 0), null);
  assert.equal(currentMapSimulation(scene, { ...overview, simulation_enabled: true, observation_provenance: "simulation", source_mapping_matched: true }, 0).junctionId, "j");
  const { completedWaits, waitSummary, waitTrend, passageBuckets, scopeKey, sampleScope, csvText } = require(path.join(temp, "dist/lib/analyticsHistory.js"));
  const visits = [{ event_type: "region_exit", region_type: "pedestrian_waiting", class_name: "person", dwell_ms: 1000, timestamp_ms: 61000 },
    { event_type: "region_exit", region_type: "pedestrian_waiting", class_name: "person", dwell_ms: 3000, timestamp_ms: 62000 },
    { event_type: "region_entry", region_type: "pedestrian_waiting", class_name: "person", dwell_ms: 9000, timestamp_ms: 62000 },
    { event_type: "line_crossing", class_name: "car", timestamp_ms: 62000 }];
  assert.deepEqual(completedWaits(visits), [1000, 3000]);
  assert.equal(waitSummary(completedWaits(visits)).mean, 2000);
  assert.equal(waitSummary([]), null);
  assert.equal(waitTrend(visits)[0].count, 2);
  assert.equal(passageBuckets(visits)[0].vehicles, 1);
  assert.notEqual(scopeKey(sampleScope({ source_id: "a" })), scopeKey(sampleScope({ source_id: "b" })));
  assert.ok(csvText(["label"], [["=formula"]]).includes("'=formula"));
  const { validateJunctionDraft } = require(path.join(temp, "dist/lib/junctionDraftValidation.js"));
  const draft = { active_intersection_id: "a", intersections: [{ id: "a", label: "A", position: { x: 50, y: 50 }, source_ids: ["cam"], primary_source_id: "cam" }], links: [] };
  assert.deepEqual(validateJunctionDraft(draft), []);
  assert.ok(validateJunctionDraft({ ...draft, links: [{ id: "l", source_intersection_id: "a", destination_intersection_id: "missing", travel_time_seconds: 1 }] }).length);
  assert.ok(validateJunctionDraft({ ...draft, intersections: [{ ...draft.intersections[0], primary_source_id: "other" }] }).length);
  const { cameraRegions, regionClassCounts } = require(path.join(temp, "dist/lib/regionCounts.js"));
  const poly = [[0,0],[100,0],[100,100],[0,100]], farPoly = [[400,0],[500,0],[500,100],[400,100]];
  const zones = cameraRegions({crosswalks:[
    {id:"a",label:"A",camera_side_a_id:"cam",regions:[{id:"r",label:"R",vertices:poly}]},
    {id:"b",label:"B",camera_side_b_id:"cam",regions:[{id:"r",label:"R",vertices:poly,vertices_by_side:{b:farPoly}}]},
    {id:"c",label:"C",camera_side_a_id:"other",regions:[{id:"r",label:"R",vertices:poly}]}
  ]}, "cam");
  assert.equal(zones.length, 2); assert.notEqual(zones[0].id, zones[1].id);
  assert.deepEqual(zones[1].polygon, farPoly);
  assert.equal(regionClassCounts(zones,[{class_name:"car",box_xyxy:[210,0,240,25]}],640,360)[zones[1].id].car,1);
  const { stagePhysicalPrototypePair } = require(path.join(temp,"dist/lib/junctionNetworkView.js"));
  const pair = stagePhysicalPrototypePair(draft);
  assert.equal(pair.intersections.length,3); assert.equal(draft.intersections.length,1);
  assert.ok(pair.intersections.slice(1).every(n=>!n.enabled&&n.source_ids.length===0&&n.primary_source_id===null));
  assert.deepEqual(stagePhysicalPrototypePair(pair),pair);
  const geom = {length:24,width:8,lanes:3,rotation_deg:90};
  assert.notEqual(mapStructureKey([node],[]),mapStructureKey([{...node,geometry:geom}],[]));
  assert.notEqual(mapStructureKey([{...node,geometry:geom}],[]),mapStructureKey([{...node,geometry:{...geom,shape:"four_arm"}}],[]));
  assert.ok(validateJunctionDraft({...draft,intersections:[{...draft.intersections[0],geometry:{...geom,shape:"bad"}}]}).length);
  assert.deepEqual(validateJunctionDraft({...draft,intersections:[{...draft.intersections[0],geometry:geom}]}),[]);
  assert.ok(validateJunctionDraft({...draft,intersections:[{...draft.intersections[0],geometry:{...geom,lanes:2.5}}]}).length);
  const { decisionScope, directionalPassages } = require(path.join(temp, "dist/lib/analyticsHistory.js"));
  const attribution={source_id:"cam",intersection_id:"j",provenance:"simulation",session_generation:1,source_epoch:2,mode_generation:3};
  assert.equal(scopeKey(decisionScope({details:attribution})),scopeKey(sampleScope(attribution)));
  assert.notEqual(scopeKey(decisionScope({details:{...attribution,source_epoch:4}})),scopeKey(sampleScope(attribution)));
  assert.equal(decisionScope({details:{}}).session,null);
  assert.deepEqual(directionalPassages([{event_type:"line_crossing",line_id:"l",direction:"left_to_right",class_name:"car"},{event_type:"line_crossing",line_id:"l",class_name:"car"},{event_type:"region_entry",line_id:"l",class_name:"car"}]).map(x=>x.count),[1,1]);
  const { qualifiedDecisionContext } = require(path.join(temp, "dist/lib/networkObservation.js"));
  const explained = {...liveNode, live:{...liveNode.live, decision_context:{intersection_id:"j",source_id:"cam",source_mapping_matched:true,source_timestamp_ms:9000}}};
  assert.ok(qualifiedDecisionContext(explained,true,"cam"));
  assert.equal(qualifiedDecisionContext(explained,true,"other"),null);
  assert.equal(qualifiedDecisionContext(explained,false,"cam"),null);
  assert.equal(qualifiedDecisionContext({...explained,live:{...explained.live,source_timestamp_ms:9001}},true,"cam"),null);
  const {recordedCooperationContext: projectCooperation} = require(path.join(temp, "dist/lib/cooperationContext.js"));
  const neighbor = {link_id:"l",direction:"outbound",neighbor_intersection_id:"b",local_approach:"east",neighbor_approach:"west",travel_time_seconds:12,enabled:true};
  const attributed = {...explained,live:{...explained.live,decision_context:{...explained.live.decision_context,neighbor_context:[neighbor],cooperative_control_active:false}}};
  const qualified = qualifiedDecisionContext(attributed,true,"cam");
  assert.deepEqual(projectCooperation(qualified),{activeFlag:false,neighbors:[{linkId:"l",direction:"outbound",neighborId:"b",localApproach:"east",neighborApproach:"west",travelSeconds:12,enabled:true}]});
  assert.equal(projectCooperation(qualifiedDecisionContext(attributed,false,"cam")),null);
  assert.equal(projectCooperation(qualifiedDecisionContext(attributed,true,"other")),null);
  assert.deepEqual(projectCooperation({neighbor_context:[]}),{activeFlag:null,neighbors:[]});
  assert.equal(projectCooperation({cooperative_control_active:false}).neighbors,null);
  assert.equal(projectCooperation({...qualified,neighbor_context:[neighbor,neighbor]}).neighbors,null);
  for (const invalid of [null,{...neighbor,direction:"unknown"},{...neighbor,travel_time_seconds:NaN},{...neighbor,enabled:"false"},{...neighbor,neighbor_intersection_id:""}])
    assert.equal(projectCooperation({...qualified,neighbor_context:[neighbor,invalid]}).neighbors,null);
  assert.equal(projectCooperation({...qualified,cooperative_control_active:true}).activeFlag,true);
  assert.equal(projectCooperation({...qualified,neighbor_context:[{...neighbor,direction:"inbound",enabled:false}]}).neighbors[0].enabled,false);
  const {crossingVerification,currentPriorityRequest}=require(path.join(temp,"dist/lib/crossingEvidenceState.js"));
  const emergencySource={source_id:"a",distinct_positive_frames:2,span_ms:1000,valid_for_ms:500};
  const verification={state:"confirmed",model_id:"m",minimum_distinct_frames:2,minimum_span_ms:1000,max_age_ms:5000,sources:[emergencySource,{...emergencySource,source_id:"b",valid_for_ms:2000}]};
  assert.equal(crossingVerification(verification,0).state,"confirmed");
  assert.equal(crossingVerification(verification,500).state,"confirmed");
  assert.equal(crossingVerification(verification,500).sources[0].source_id,"b");
  assert.equal(crossingVerification(verification,2000).state,"unavailable");
  assert.equal(crossingVerification({...verification,sources:verification.sources.map(v=>({...v,distinct_positive_frames:1}))},0).state,"candidate");
  assert.equal(crossingVerification({...verification,state:"candidate"},0).state,"candidate");
  assert.equal(crossingVerification({...verification,sources:[emergencySource,emergencySource]},0).state,"unavailable");
  assert.equal(crossingVerification({...verification,model_id:null},0).state,"unavailable");
  assert.equal(currentPriorityRequest(1000,999),true);
  assert.equal(currentPriorityRequest(1000,1000),false);
  assert.equal(currentPriorityRequest(null,0),false);
  assert.equal(currentPriorityRequest(9000,5000),false);
  const { reliabilitySummary, matchingDecisionSample, uniqueEventRecords } = require(path.join(temp,"dist/lib/analyticsHistory.js"));
  const status=(t,category)=>({timestamp_ms:t,monotonic_ms:t,category,strategy:"adaptive",profile:"Normal"});
  const rel=reliabilitySummary([status(0,"fallback"),status(1000,"fallback"),status(2000,"adaptive_fresh"),status(3000,"adaptive_fresh"),status(9000,"adaptive_fresh")],1000,0,9000);
  assert.equal(rel.durations.fallback,1000);assert.equal(rel.durations.adaptive_fresh,1000);assert.equal(rel.unallocated,7000);assert.equal(rel.recoveryTransitions,1);
  const event={details:{...attribution,source_timestamp_ms:123,source_frame_number:7}};
  const sample={...attribution,source_timestamp_ms:123,source_frame_number:7};
  assert.equal(matchingDecisionSample(event,[{...sample,source_epoch:3},sample]),sample);
  assert.equal(matchingDecisionSample(event,[{...sample,source_frame_number:8}]),null);
  assert.equal(matchingDecisionSample({details:{...event.details,mode_generation:null}},[{...sample,mode_generation:null}]),null);
  assert.equal(reliabilitySummary([status(0,"fallback"),status(1000,"fallback")],1000,500,1000).durations.fallback,0);
  assert.equal(uniqueEventRecords([{event_id:"a"},{event_id:"a"},{},{}]).length,3);
  require("./fe05History.cjs")(require(path.join(temp,"dist/lib/analyticsHistory.js")));
  console.log("[PASS] M.E.S.H. workspace navigation, geometry, multi-crossing regions, qualified analytics and decision context");
} finally {
  fs.rmSync(temp, { recursive: true, force: true });
}
