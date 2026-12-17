import {MapViewProvider} from "../src/lib/MapViewContext";
import {useEffect,useState} from "react";
import type {CameraStatus, CaptureRecord} from "../src/types";
import {SimulationLabPage} from "../src/pages/SimulationLabPage";
import {NativeSimulationWorkspace} from "../src/pages/NativeSimulationWorkspace";
import type {SimulationExperiment, ExperimentModeResult} from "../src/types/experiments";
import {createRoot} from "react-dom/client";
import {flushSync} from "react-dom";
import {AppShell} from "../src/layout/AppShell";
import {PresentationProvider} from "../src/lib/PresentationContext";
import {WorkspaceVisibility} from "../src/lib/WorkspaceVisibility";
import {NetworkPage} from "../src/pages/NetworkPage";
import {LiveAiPage} from "../src/pages/LiveAiPage";
import {TechnologyWorkspace} from "../src/pages/TechnologyWorkspace";
import {EvidenceWorkspace} from "../src/pages/EvidenceWorkspace";
import {IntelligenceWorkspace} from "../src/pages/IntelligenceWorkspace";
import type {ExperimentalTracking} from "../src/types/experimentalTracking";
import {FEATURES} from "../src/lib/technologyFeatures";
import {FUNCTION_REGISTRY} from "../src/constants/functionRegistry";
import {validDetectionFrame,engineeringMotion} from "../src/lib/engineeringEvidence";
import {ArchitectureWorkspace,ResearchWorkspace} from "../src/pages/EngineeringWorkspaces";
import {NetworkMap} from "../src/components/network/NetworkMap";
import {mapNode} from "../src/lib/networkMapModel";
import {WORKSPACES,workspaceForPage} from "../src/constants/workspaces";
import {DashboardPage} from "../src/pages/DashboardPage";
import {CameraSettingsPage} from "../src/pages/CameraSourcesPage";
import {DEFAULT_REMOTE_CAMERA_SETTINGS} from "../src/lib/remoteCameraApi";
import {CameraDiagnosticsPage} from "../src/pages/CameraDiagnosticsPage";
import {CrosswalkNetworkPanel} from "../src/components/CrosswalkNetworkPanel";
import {DatasetReviewPage} from "../src/pages/DatasetReviewPage";
import {DatasetCapturePage} from "../src/pages/DatasetCapturePage";
import {TrainExportPage} from "../src/pages/TrainExportPage";
import {CrosswalksPage} from "../src/pages/CrosswalksPage";
import {JunctionNetworkPage} from "../src/pages/JunctionNetworkPage";
import {fallbackJunctionNode} from "../src/lib/junctionNetworkView";
import type {JunctionNetworkConfig,JunctionNetworkOverview,JunctionCameraView} from "../src/types/junctionNetwork";
import {ModelRegistryPage} from "../src/pages/ModelRegistryPage";
import {fetchCrosswalks} from "../src/lib/crosswalksApi";
import {fallbackRuntimeSettings,setCameraSimulation} from "../src/api";
import type {AppPageId} from "../src/types/app";
import type {CrosswalkConfig} from "../src/types/crosswalks";
import "../src/styles.css";

const page=new URLSearchParams(location.search).get("page")??"dashboard";
const presentationPage=page.startsWith("presentation-");
const nativeWorkspacePage=page==="simulation-desktop"||page==="simulation-narrow";
const routes:Record<string,AppPageId>={technology:"technology",intelligence:"intelligence","vision-capture":"live_ai",research:"research_lab",architecture:"architecture","presentation-desktop":"network","presentation-narrow":"network",dashboard:"dashboard",cameras:"camera_settings",diagnostics:"camera_diagnostics",network:"junction_network",junctions:"junction_network",crosswalks:"crosswalks",models:"model_registry",review:"dataset_review",capture:"dataset_capture",training:"train_export",experiments:"simulation_lab","simulation-desktop":"simulation_lab","simulation-narrow":"simulation_lab"};
const fixture:CrosswalkConfig={schema_version:1,crosswalks:["North crossing","South crossing"].map((label,i)=>({id:"crossing_"+i,label,location:"Synthetic fixture",camera_side_a_id:i===0?"fixture_a":null,camera_side_b_id:null,regions:[]}))};
const model={model_id:"fixture_model",model_path:"outputs/training/fixture_model/weights/best.pt",modified_at_ms:0,size_bytes:1048576,is_active:false,is_default:true,is_latest:true};
const classes=[{id:0,name:"vehicle"}];
const captureList=["cap_a","cap_b"].map(id=>({capture_id:id,session_id:id,quality_tag:"good",origin:"synthetic",width:1280,height:720,labeled:false,label_count:0}));
const labelDocs=Object.fromEntries(captureList.map(c=>[c.capture_id,{capture_id:c.capture_id,session_id:c.session_id,image_path:"fixture",width:c.width,height:c.height,reviewed:false,updated_at_ms:null,labels:c.capture_id==="cap_a"?[{class_id:0,class_name:"vehicle",box_xyxy:[10,10,20,20]}]:[]} ]));
let labelFailure=true, imageFailure=true, labelSaves=0, imageVariant:"valid"|"wrong-size"|"invalid"="valid";
let captureBImageRequests=0, datasetBuilt=false, datasetStale=false, datasetBuilds=0, captureDeletes=0;
let capturePostCount=0, captureSavedCount=0, receiverSource="camera_b", trainingStatusFailure=false, trainingStartCount=0, trainingPollCount=0;
let trainerState="idle";
let captureStatusFailure=false, datasetOnlyFailure=false;
let savedCapture:CaptureRecord|null=null;
if(page==="training"){datasetBuilt=true;datasetStale=true;captureList.forEach(c=>{c.labeled=true;c.label_count=1;});}
const datasetStatus=()=>{const reviewed=captureList.filter(c=>c.labeled);return {ready:datasetBuilt&&!datasetStale,stale:datasetStale,eligible_frame_count:reviewed.length,labeled_frame_count:reviewed.length,label_box_count:reviewed.reduce((sum,c)=>sum+c.label_count,0),train_count:datasetBuilt?1:0,val_count:datasetBuilt?1:0,message:"Synthetic fixture",classes};};
// Encode once synchronously: canvas.toBlob callbacks can be delayed by headless virtual time.
const fixtureImage=(width=1280,height=720)=>{const canvas=document.createElement("canvas");canvas.width=width;canvas.height=height;const ctx=canvas.getContext("2d")!;ctx.fillStyle="#dae4e8";ctx.fillRect(0,0,width,height);ctx.fillStyle="#59636c";ctx.fillRect(0,250,width,220);ctx.fillStyle="#ffffff";ctx.font="32px sans-serif";ctx.fillText("Synthetic empty road fixture",40,100);const bytes=Uint8Array.from(atob(canvas.toDataURL("image/png").split(",")[1]),char=>char.charCodeAt(0));return new Blob([bytes],{type:"image/png"});};
const validFixtureImage=fixtureImage(), wrongSizeFixtureImage=fixtureImage(640,360), invalidFixtureImage=new Blob(["not an image"],{type:"image/png"});
let engineeringPredictionExpiry=0;
let engineeringNeighborInvalid=false;
let engineeringEmergencyExpired=false;
let engineeringWrites=0;
let activeModel=false, modelFailure=false, failModelRefreshAfterLoad=false, savedNetwork=fixture;
let modelRegistryReads=0;
let diagnosticSelectionAvailable=false, diagnosticRuns=0;
let savedCount=0, readCount=0, selectedCamera="camera_a", failProbe=true, failRegionSave=false, failCameraStatus=false;
let simulationEnabled=false, failModeChange=false, modeRequests=0;
const profiles=["camera_a","camera_b"].map((source_id,i)=>({source_id,host:"192.168.1."+(80+i),kind:"esp32",selected:i===0,connected:false,streaming:false,device_reachable:false,target_fps:15,settings:DEFAULT_REMOTE_CAMERA_SETTINGS,last_error:null as string|null,stream_connected:false,measured_fps:0,paused_for_simulation:false}));
if(page==="crosswalks")Object.assign(profiles[0],{connected:true,streaming:true,device_reachable:true,stream_connected:true});
let junctionFailure=false, junctionSaves=0;
let junctionConfig:JunctionNetworkConfig={schema_version:1,active_intersection_id:"j_a",intersections:["a","b"].map((id,i)=>({id:"j_"+id,label:"Junction "+id.toUpperCase(),enabled:true,source_ids:["camera_"+id],primary_source_id:"camera_"+id,zone_ids:[],crosswalk_edges:{north:null,east:null,south:null,west:null},signal_profile:"Normal",position:{x:30+40*i,y:45}})),links:[]};
const junctionCameras:JunctionCameraView[]=profiles.map(p=>({source_id:p.source_id,kind:"esp32_cam",saved:true,host:p.host,selected:p.selected,connected:true,device_reachable:true,streaming:true,stream_connected:true,measured_fps:12,last_success_at_ms:Date.now(),last_error:null,state:"streaming"}));
if(page==="intelligence"){junctionConfig.links=[{id:"fixture-link",enabled:true,source_intersection_id:"j_a",destination_intersection_id:"j_b",source_approach:"east",destination_approach:"west",travel_time_seconds:12}];junctionConfig.intersections[0].crosswalk_edges.north="engineering-crossing";}
let junctionObservationAge=0;
let technologyFrameStamp=0;
let technologyCameraStale=false, technologyCameraSimulation=false, technologyModelMismatch=false;
let technologyFrameMismatch=false;
let technologyWrongSource=false;
let fixtureMapAlerts=false;
const junctionOverview=():JunctionNetworkOverview=>{const now=Date.now();if(page==="technology")technologyFrameStamp=now-junctionObservationAge;const nodes=junctionConfig.intersections.map(c=>{const node=fallbackJunctionNode(c,junctionConfig.active_intersection_id);if(presentationPage)node.cameras=junctionCameras.filter(cam=>c.source_ids.includes(cam.source_id));if(fixtureMapAlerts&&c.id==="j_b"){node.warnings=[{code:"fixture_critical",message:"Fixture critical alert",severity:"critical",source_id:null}];node.warning_count=1;}if(c.id==="j_a"){node.live={...node.live,available:true,pipeline_source_active:true,source_id:"camera_a",source_mapping_matched:true,source_timestamp_ms:now-junctionObservationAge,evaluated_at_ms:now,observation_provenance:"ai_detection",phase:"vehicle_green",...((page==="intelligence"||page==="technology")?{decision_context:{decision_id:"fixture-decision",intersection_id:"j_a",source_id:"camera_a",source_mapping_matched:true,source_timestamp_ms:now-junctionObservationAge,source_frame_number:17,cooperative_control_active:false,neighbor_context:[{link_id:"fixture-link",direction:"outbound",neighbor_intersection_id:"j_b",local_approach:"east",neighbor_approach:"west",travel_time_seconds:engineeringNeighborInvalid?-1:12,enabled:true}]}}:{}),vehicle:{total:9,waiting:4,load:"moderate"},pedestrian:{total:2,waiting:2,crossing:0,load:"light"}};}return node;});return {schema_version:1,generated_at_ms:now,network:junctionConfig,available_cameras:junctionCameras,active_source_id:"camera_a",current_frame_source_id:"camera_a",observation_intersection_id:"j_a",observation_provenance:"ai_detection",source_mapping_matched:true,simulation_enabled:false,junctions:nodes,links:junctionConfig.links,warnings:[],summary:{junction_count:2,enabled_junction_count:2,link_count:junctionConfig.links.length,saved_esp_camera_count:2,assigned_esp_camera_count:2,reachable_esp_camera_count:2,streaming_esp_camera_count:2,warning_junction_count:0,event_count:0,heavy_vehicle_junction_count:0,heavy_pedestrian_junction_count:0},multi_camera_assignment:true,simultaneous_multi_junction_inference:false,prototype_only:true,scope_note:"Synthetic fixture; no physical authority."};};
if(page==="junctions")savedNetwork={...fixture,crosswalks:fixture.crosswalks.map((c,i)=>({...c,camera_side_a_id:i===0?"camera_a":null}))};
const remoteState=()=>({cameras:profiles.map(p=>({...p,selected:p.source_id===selectedCamera,...(p.kind==="simulation"?{connected:simulationEnabled,streaming:simulationEnabled,stream_connected:simulationEnabled}:{})})),active_source_id:selectedCamera,camera_count:profiles.length,max_saved_cameras:12,source_id:selectedCamera,host:profiles.find(p=>p.source_id===selectedCamera)?.host});
const waitMetrics=(seconds:number)=>({count:1,average_seconds:seconds,median_seconds:seconds,p95_seconds:seconds,max_seconds:seconds,total_seconds:seconds});
const queueMetrics={sample_count:1,average:1,p95:1,max:1,queue_seconds:1,occupied_seconds:1,occupied_share_percent:100};
function experimentMode(mode:"fixed"|"adaptive"):ExperimentModeResult{return {mode,metrics:{
  waiting:{vehicle:waitMetrics(mode==="fixed"?4:2),pedestrian:waitMetrics(mode==="fixed"?4:6)},
  queues:{vehicle:queueMetrics,pedestrian:queueMetrics,simultaneous_queue_seconds:0,simultaneous_queue_share_percent:0},
  throughput:{vehicle_passages:mode==="fixed"?2:3,pedestrian_crossings:mode==="fixed"?0:1,vehicle_per_minute:mode==="fixed"?2:3,pedestrian_per_minute:mode==="fixed"?0:1,combined_services:mode==="fixed"?2:4,combined_services_per_minute:mode==="fixed"?2:4,vehicle_passages_per_green_minute:mode==="fixed"?2:3},
  signal:{phase_time_seconds:{vehicle_green:60},phase_share_percent:{vehicle_green:100},phase_transitions:0,cycles_completed:0,clearance_time_seconds:0,clearance_share_percent:0,rule_application_count:0,rule_applications:{},extension_seconds:0,reduction_seconds:0},
  diagnostics:{protected_overlap_seconds:0,protected_overlap_detected:false,note:"Synthetic fixture"}},
  final_signal:null,timeline:[]};}
function experimentFixture(id:string,seed:number):SimulationExperiment{return {run_id:id,created_at_ms:123456,label:id,scenario:{density:"normal",duration_seconds:60,seed,sample_interval_seconds:id==="run_b"?5:1,profile:"fixture",comparison:["fixed","adaptive"],...(id==="run_b"?{demand_model:"protected_slots" as const,movement_step_seconds:0.05,geometry:"legacy_camera_pixels_v1" as const,native_demand_matched:false as const,demand_digest:"a".repeat(64)}:{})},
  fixed:experimentMode("fixed"),adaptive:experimentMode("adaptive"),
  comparison:{
    vehicle_wait_average:{fixed:4,adaptive:2,difference:-2,percent_change:-50,adaptive_direction:"better",lower_is_better:true},
    pedestrian_wait_average:{fixed:4,adaptive:6,difference:2,percent_change:50,adaptive_direction:"worse",lower_is_better:true},
    vehicle_throughput:{fixed:2,adaptive:3,difference:1,percent_change:50,adaptive_direction:"better",lower_is_better:false},
    pedestrian_throughput:{fixed:0,adaptive:1,difference:1,percent_change:null,adaptive_direction:"better",lower_is_better:false},
    ...(id==="run_b"?{}:{combined_throughput:{fixed:2,adaptive:4,difference:2,percent_change:100,adaptive_direction:"better",lower_is_better:false}}),
    simultaneous_queue_time:{fixed:0,adaptive:0,difference:0,percent_change:null,adaptive_direction:"same",lower_is_better:true}
  },
  prototype_only:true,scope_note:"Synthetic browser fixture, not measured results"};}
let demoRequests=0, demoFailure=true;
let storedExperiments=[experimentFixture("run_a",11),experimentFixture("run_b",22)];
let experimentDetailFailure=true,experimentProfileFailure=false,experimentListFailure=false,experimentDeletes=0,experimentCreates=0;
let evaluationGeneration=0,evaluationTick=0,evaluationRunning=false,evaluationPaused=false,evaluationFailure=false;
let evaluationSeed=42,evaluationDensity="normal",evaluationGeometry="standard",evaluationMode="fixed";
const evaluationEpoch="d".repeat(32),evaluationLayout="e".repeat(64);
function evaluationState(){
  return {status:evaluationRunning?"running":"idle",epoch:evaluationEpoch,generation:evaluationGeneration,engine:evaluationRunning?"native":null,provenance:"synthetic_sumo_projection",native_only:true,physical_output_allowed:false,max_ticks:2500,mode:evaluationMode,density:evaluationDensity,geometry:evaluationGeometry,profile:"default",camera_owned:false,
    snapshot:evaluationRunning?{schema_version:1,provenance:"synthetic_sumo_projection",generation:evaluationGeneration,tick:evaluationTick,time_s:evaluationTick/5,seed:evaluationSeed,width:1280,height:720,paused:evaluationPaused,pixels_per_m:3.2,coordinate_space:"native_projection_v1",layout_id:evaluationLayout,received_at_ms:123456,signal:{phase:evaluationTick<25?"vehicle_green":"pedestrian_walk",vehicle_go:evaluationTick<25,pedestrian_walk:evaluationTick>=25,applied_permission:evaluationTick<25?"vehicle":"none",applied_vehicle_go:evaluationTick<25,applied_pedestrian_walk:false},lanes:[{id:"road",kind:"road",points:[[120,360],[1160,360]],width_px:240},{id:"crossing",kind:"crossing",points:[[640,200],[640,520]],width_px:64},{id:"walk",kind:"walk",points:[[120,195],[1160,195]],width_px:50}],agents:[{id:"v1",kind:"vehicle",x:400+evaluationTick,y:310,road_id:"road",speed_m_s:2,length_m:4.4,width_m:1.8,eastbound:true,vehicle_type:"car"},{id:"p1",kind:"pedestrian",x:640,y:190,road_id:"walk",speed_m_s:0}]}:null};
}
const fixtureError=(message:string)=>new Response(JSON.stringify({ok:false,error:{code:"FIXTURE",message}}),{status:503,headers:{"Content-Type":"application/json"}});
window.fetch=async (input,init)=>{
  const path=new URL(typeof input==="string"?input:input instanceof URL?input.href:input.url,location.href).pathname;
  let data:unknown;
  if((page==="intelligence"||page==="technology")&&init?.method&&init.method!=="GET")engineeringWrites++;
  if(nativeWorkspacePage&&path.startsWith("/api/camera/simulation/native-evaluation")){
    if(evaluationFailure)return fixtureError("Isolated evaluation unavailable");
    if(init?.method==="POST"){
      const body=JSON.parse(String(init.body)),action=path.split("/").pop();
      check(body.epoch===evaluationEpoch&&body.generation===evaluationGeneration,"Wrong evaluation identity");
      if(action==="start"){check(body.engine==="native","Unexpected engine");evaluationGeneration++;evaluationRunning=true;evaluationPaused=false;evaluationTick=0;evaluationSeed=body.seed;evaluationDensity=body.density;evaluationGeometry=body.geometry;evaluationMode=body.mode;}
      else if(action==="step"){check(evaluationRunning&&!evaluationPaused&&body.tick===evaluationTick,"Invalid evaluation step");evaluationTick+=body.steps;}
      else if(action==="pause"){check(evaluationRunning&&body.tick===evaluationTick,"Invalid evaluation pause");evaluationPaused=body.paused;}
      else if(action==="stop"){evaluationRunning=false;evaluationGeneration++;}
      else throw Error("Unexpected evaluation command "+action);
    }
    data=evaluationState();
  }
  else if(path==="/api/camera/remote/status"&&page==="vision-capture")data={...remoteState(),cameras:profiles.map(profile=>({...profile,stream_connected:true,streaming:true,frame_stale:false,frame_age_ms:0}))};
  else if(path==="/api/camera/remote/status"){if(failCameraStatus)return fixtureError("Fixture camera status unavailable");data=page==="dashboard"?{...remoteState(),cameras:profiles.map((profile,index)=>({...profile,connected:index===0,device_reachable:index===0,device_contract:{health:{frame_fresh:index===0}}}))}:page==="cameras"||page==="crosswalks"||(page==="diagnostics"&&diagnosticSelectionAvailable)?remoteState(): {cameras:[],active_source_id:null};}
  else if(path==="/api/camera/diagnostics/run"){diagnosticRuns++;data={source_id:"camera_a",host:profiles[0].host};}
  else if(path==="/api/camera/diagnostics/progress")data={status:"running",engine:"standard",stage:"Fixture",elapsed_ms:0};
  else if(path==="/api/camera/remote/select"){selectedCamera=JSON.parse(String(init?.body)).source_id;const target=profiles.find(p=>p.source_id===selectedCamera);check(target,"Wrong camera identity");simulationEnabled=target?.kind==="simulation";data=remoteState();}
  else if(path==="/api/camera/remote/simulation"){check(!profiles.some(p=>p.kind==="simulation"),"Simulation pair already saved");for(const id of ["simulation_camera","simulation_camera_b"])profiles.push({...profiles[0],source_id:id,host:"",kind:"simulation",connected:true,streaming:true,device_reachable:true,stream_connected:true});selectedCamera="simulation_camera";simulationEnabled=true;data=remoteState();}
  else if(path==="/api/camera/simulation/start"||path==="/api/camera/simulation/stop"){modeRequests++;if(failModeChange)return fixtureError("Simulation mode unavailable");simulationEnabled=path.endsWith("/start");data={simulation_enabled:simulationEnabled,simulation_paused:false,active_source_id:simulationEnabled?selectedCamera:null,frame_available:false,stale:true,simulation_density:"normal"};}
  else if(path==="/api/camera/remote/cameras"){const body=JSON.parse(String(init?.body));check(body.source_id===selectedCamera&&body.host===profiles.find(p=>p.source_id===selectedCamera)?.host,"Camera profile mismatch");data=remoteState();}
  else if(path==="/api/camera/remote/connect"){const body=JSON.parse(String(init?.body));check(body.source_id===selectedCamera,"Wrong connection target");const p=profiles.find(p=>p.source_id===selectedCamera)!;if(failProbe){p.last_error="Fixture ESP unreachable";return fixtureError(p.last_error);}p.last_error=null;p.connected=true;p.device_reachable=true;data=remoteState();}
  else if(path==="/api/camera/remote/start"||path==="/api/camera/remote/stop"){const p=profiles.find(p=>p.source_id===selectedCamera)!;check(p.connected,"Stream requested without connection");p.streaming=path.endsWith("/start");p.stream_connected=p.streaming;data=remoteState();}
  else if(path==="/api/camera/remote/disconnect"){const profile=profiles.find(p=>p.source_id===selectedCamera)!;check(profile.connected,"Disconnect requested without connection");Object.assign(profile,{connected:false,streaming:false,device_reachable:false,stream_connected:false});data=remoteState();}
  else if(path.startsWith("/api/camera/remote/cameras/")&&init?.method==="DELETE"){const id=decodeURIComponent(path.split("/").pop()!);const index=profiles.findIndex(p=>p.source_id===id);check(index>=0,"Wrong removal target");profiles.splice(index,1);if(selectedCamera===id)selectedCamera=profiles[0]?.source_id??"";data=remoteState();}
  else if(path==="/api/camera/frame")return new Response(validFixtureImage,{headers:{"Content-Type":"image/png"}});
  else if(path==="/api/camera/status"&&page==="technology")data={mode:technologyCameraSimulation?"simulation":"receiver",simulation_enabled:technologyCameraSimulation,simulation_paused:true,simulation_density:"busy",frame_available:true,stale:technologyCameraStale,active_source_id:"camera_a",received_at_ms:Date.now(),age_ms:technologyCameraStale?6000:0,frame_number:17,origin:technologyCameraSimulation?"simulation":"upload"};
  else if(path==="/api/camera/status"&&page==="vision-capture")data={mode:"receiver",simulation_enabled:false,simulation_paused:false,simulation_density:"normal",frame_available:true,streaming:true,active_source_id:receiverSource,resolution:{width:1280,height:720},content_type:"image/png",received_at_ms:Date.now(),age_ms:0,frame_number:7,size_bytes:500,origin:"upload",stale:false,frame_url:null,upload_endpoint:""};
  else if(path==="/api/camera/status")data={mode:simulationEnabled?"simulation":"receiver",simulation_enabled:simulationEnabled,simulation_paused:false,simulation_density:"normal",frame_available:false,stale:true,streaming:profiles.find(p=>p.source_id===selectedCamera)?.streaming??false,active_source_id:!simulationEnabled&&selectedCamera.startsWith("simulation_camera")?null:selectedCamera,resolution:null,age_ms:null,frame_url:null};
  else if(path==="/api/dataset/status"){if(captureStatusFailure)return fixtureError("Dataset storage status unavailable");data={active_dataset_id:"captures",session_count:captureSavedCount>0?1:0,frame_count:captureSavedCount,metadata_count:captureSavedCount,capture_enabled:true,status:"ready",dataset_path:"datasets/captures",last_capture:savedCapture};}
  else if(path==="/api/dataset/captures"&&init?.method==="POST"){capturePostCount++;const body=JSON.parse(String(init.body));check(body.expected_source_id==="camera_a"&&body.expected_origin==="upload"&&body.session_id==="default","Capture identity preflight missing");if(body.expected_source_id!==receiverSource)return fixtureError("Camera source changed before capture");captureSavedCount++;savedCapture={capture_id:"saved_capture_1",session_id:"default",source_id:receiverSource,origin:"upload",image_path:"captures/default/saved_capture_1.png",metadata_path:"captures/default/saved_capture_1.json",content_type:"image/png",width:1280,height:720,source_frame_number:7,source_received_at_ms:123456,captured_at_ms:123457,size_bytes:500,quality_tag:"unreviewed",note:""};data=savedCapture;captureStatusFailure=true;}
  else if(path==="/api/dataset/captures/saved_capture_1"&&init?.method==="DELETE"){check(savedCapture!==null,"Wrong capture deletion target");savedCapture=null;captureSavedCount=0;captureStatusFailure=true;data={capture_id:"saved_capture_1",session_id:"default",deleted:true,cleanup_pending:false,deleted_paths:[],training_dataset:datasetStatus()};}
  else if(path==="/api/dataset/captures")data={captures:captureList,total:captureList.length,classes};
  else if(path.startsWith("/api/dataset/captures/")&&path.endsWith("/image")){const id=path.split("/")[4];if(id==="cap_b"){captureBImageRequests++;if(imageFailure)return fixtureError("Fixture image unavailable");}const blob=id!=="cap_b"||imageVariant==="valid"?validFixtureImage:imageVariant==="wrong-size"?wrongSizeFixtureImage:invalidFixtureImage;return new Response(blob,{headers:{"Content-Type":"image/png"}});}
  else if(path==="/api/dataset/training-dataset/status"){if(trainingStatusFailure||datasetOnlyFailure)return fixtureError("Managed dataset status unavailable");data=datasetStatus();}
  else if(path==="/api/settings/runtime")data=fallbackRuntimeSettings;
  else if(path==="/api/traffic/signal-rules"&&page==="experiments"){if(experimentProfileFailure)return fixtureError("Signal profile unavailable");data={profiles:{fixture:{}},active_profile:"fixture"};}
  else if(path==="/api/traffic/fake-junction-demo"&&page==="experiments"){
    const body=JSON.parse(String(init?.body));demoRequests++;
    if(demoFailure)return fixtureError("Synthetic demonstration unavailable");
    check(body.scenario==="missing_ack"&&body.authorized===true,"Fake demo request lost authorization or scenario");
    const off={connected:false,armed:false,active:false,reason:"disconnected",physical_output_allowed:false};
    const checks=Object.fromEntries(["authorization_matches","activation_matches_scenario","denied_never_active","acknowledgments_match","expected_stop","final_disconnected","physical_and_audio_unavailable"].map(key=>[key,true]));
    data={schema_version:1,scenario:body.scenario,authorization_requested:body.authorized,provenance:"illustrative/synthetic",time_basis:"virtual_ms",lease_ms:1000,prototype_only:true,physical_output_allowed:false,audio_playback:false,
      trace:[{time_ms:0,event:"fault_stop",lighting:off,speaker:off,ack:null},{time_ms:0,event:"final_disconnected",lighting:off,speaker:off,ack:null}],checks};
  }
  else if(path==="/api/traffic/experiments"&&init?.method==="POST"&&page==="experiments"){
    const body=JSON.parse(String(init.body));check(body.profile==="fixture","Wrong experiment profile");experimentCreates++;
    const created=experimentFixture("run_c",body.seed);storedExperiments=[created,...storedExperiments];experimentListFailure=true;data=created;
  }
  else if(path==="/api/traffic/experiments"&&(page==="experiments"||page==="technology")){
    if(experimentListFailure)return fixtureError("Stored experiment list unavailable");
    data={experiments:storedExperiments.map(run=>({run_id:run.run_id,created_at_ms:run.created_at_ms,label:run.label,scenario:run.scenario,headline:run.comparison})),total:storedExperiments.length,storage_path:"fixture",prototype_only:true};
  }
  else if(path.startsWith("/api/traffic/experiments/")&&(page==="experiments"||page==="technology")){
    const id=decodeURIComponent(path.split("/").pop()!);
    if(init?.method==="DELETE"){check(id==="run_c"&&storedExperiments.some(run=>run.run_id===id),"Wrong stored experiment deletion");experimentDeletes++;storedExperiments=storedExperiments.filter(run=>run.run_id!==id);data={deleted:true,run_id:id};}
    else {if(id==="run_b"){await new Promise(resolve=>setTimeout(resolve,350));if(experimentDetailFailure)return fixtureError("Stored experiment unavailable");}const found=storedExperiments.find(run=>run.run_id===id);if(!found)return fixtureError("Unknown experiment");data=found;}
  }
  else if(path==="/api/traffic/network-experiments"&&page==="technology")data={experiments:[],total:0,prototype_only:true};
  else if(path==="/api/training/status"){trainingPollCount++;if(trainingStatusFailure)return fixtureError("Training status unavailable");data={training_available:true,status:trainerState,progress:trainerState==="running"?2:0,completed_epochs:0,active_run_id:trainerState==="running"?"fixture_run":null,dataset_integrity_sha256:trainerState==="running"?"a".repeat(64):null,message:"Synthetic training fixture",config:null,output_path:null,best_model_path:null,error:null,history:[],early_stopping:null};}
  else if(path==="/api/training/start"){const body=JSON.parse(String(init?.body));check(body.dataset_yaml==="yolo/data.yaml"&&datasetStatus().ready&&!datasetStatus().stale,"Training started with stale managed dataset");trainingStartCount++;trainerState="running";data={training_available:true,status:"running",progress:0,completed_epochs:0,active_run_id:"fixture_run",dataset_integrity_sha256:"a".repeat(64),message:"Synthetic run initiated",config:body,output_path:null,best_model_path:null,error:null,history:[],early_stopping:null};}
  else if(path==="/api/dataset/training-dataset"&&init?.method==="POST"){check(JSON.parse(String(init.body)).validation_fraction===0.2&&datasetStatus().eligible_frame_count>=2,"Invalid dataset build");datasetBuilds++;datasetBuilt=true;datasetStale=false;data=datasetStatus();}
  else if(path.startsWith("/api/dataset/captures/")&&init?.method==="DELETE"){const id=path.split("/")[4];check(id==="cap_b"&&captureList.some(c=>c.capture_id===id),"Wrong delete capture");captureList.splice(captureList.findIndex(c=>c.capture_id===id),1);delete labelDocs[id];captureDeletes++;datasetStale=datasetBuilt;data={capture_id:id,session_id:id,deleted:true,cleanup_pending:false,deleted_paths:[],training_dataset:datasetStatus()};}
  else if(path.startsWith("/api/dataset/captures/")&&path.endsWith("/labels")){const id=path.split("/")[4];if(init?.method==="PUT"){check(id===(labelSaves===0?"cap_b":"cap_a"),"Wrong capture label save");const body=JSON.parse(String(init.body));check(Array.isArray(body.labels),"Invalid labels");if(id==="cap_b")check(body.labels.length===0,"Old capture labels leaked");else{check(body.labels.length===2,"New annotation not saved");const box=body.labels[1].box_xyxy;check([160,200,400,360].every((value,i)=>Math.abs(box[i]-value)<3),"Annotation coordinates mismatch: "+box);}labelSaves++;if(datasetBuilt)datasetStale=true;labelDocs[id]={...labelDocs[id],reviewed:true,labels:body.labels};const cap=captureList.find(x=>x.capture_id===id)!;cap.labeled=true;cap.label_count=body.labels.length;}else if(id==="cap_b"&&labelFailure){await new Promise(r=>setTimeout(r,150));return fixtureError("Fixture labels unavailable");}data=labelDocs[id];}
  else if(path==="/api/models"){modelRegistryReads++;await new Promise(r=>setTimeout(r,200));if(modelFailure)return new Response(JSON.stringify({ok:false,error:{code:"FIXTURE",message:"Model registry unavailable"}}),{status:503,headers:{"Content-Type":"application/json"}});data={total:1,models:[{...model,is_active:activeModel}],default_model_id:model.model_id,active_model_id:activeModel?model.model_id:null};}
  else if(path==="/api/inference/load"){check(JSON.parse(String(init?.body)).model_id===model.model_id,"Wrong load model");activeModel=true;if(failModelRefreshAfterLoad)modelFailure=true;data={model_loaded:true,backend_available:true,active_model_id:model.model_id};}
  else if(path==="/api/crosswalks"){if(init?.method==="PUT"){const next=JSON.parse(String(init.body)).config;if(page==="crosswalks"&&next.crosswalks[0]?.regions.length){await new Promise(r=>setTimeout(r,350));if(failRegionSave)return fixtureError("Fixture region save rejected");}savedNetwork=next;savedCount++;}else{readCount++;}data=savedNetwork;}
  else if(path.startsWith("/api/inference/cameras/")&&(page==="intelligence"||page==="technology")){
    const source=path.split("/").pop()!;const stamp=page==="technology"?technologyFrameStamp+(technologyFrameMismatch?1:0):Date.now();const observation={source_id:source,frame_number:17,received_at_ms:stamp,width:100,height:100,provenance:"ai_detection"};
    const tracking:ExperimentalTracking={enabled:true,experimental:true,authoritative:false,physical_output_allowed:false,state:"current",algorithm:"fixture",source_id:source,model_id:model.model_id,observation,tracks:[{track_id:"t1",state:"observed",box:[1,2,30,40],label:"car",observed_at_ms:stamp,observation}],analytics:{state:"current",calibration_version:"fixture-calibration",tracks:[{track_id:"t1",trail_px:[[1,2],[3,4]],speed_kmh:3,speed_uncertainty_kmh:.5,waiting_seconds:null,behavior:"unknown",position_m:null,uncertainty_m:null,prediction_px:{state:"predicted",points:[[3,4],[5,6]],horizon_ms:1000,expires_at_ms:engineeringPredictionExpiry,uncertainty_m:null}}],queue:{state:"partial",count:2,count_is_lower_bound:true,length_m:null,observed_contact_span_m:3,discharge_count:1,discharge_basis:"observed_queued_track_region_departure"},associations:{state:"available",pairs:[{source_id:source,track_id:"t1",other_source_id:"fixture_other",other_track_id:"t2",intersection_id:"j_a",state:"geometry_time_gated",identity_persistent:false,distance_m:.4,uncertainty_m:.2}]},conflicts:{state:"unavailable",advisories:[]}}};
    data={source_id:source,model_id:model.model_id,frame:{frame_id:"eng-17",source_id:page==="technology"&&technologyWrongSource?"other":source==="camera_b"?"camera_a":source,source_frame_number:17,timestamp_ms:stamp,image_width:100,image_height:100,detections:[{id:"a",class_id:1,class_name:"car",confidence:.9,box_xyxy:[1,2,30,40]}]},diagnostics:{fresh:true,frame_age_ms:0,inference_latency_ms:12},experimental_tracking:tracking,error:null};
  }
  else if(path.startsWith("/api/inference/cameras/")&&page==="vision-capture")data={source_id:path.split("/").pop(),model_id:null,frame:null,error:null,diagnostics:{fresh:false,frame_age_ms:null}};
  else if(path==="/api/inference/status")data={model_loaded:activeModel,backend_available:true,active_model_id:activeModel?(page==="technology"&&technologyModelMismatch?"other":model.model_id):null,loaded_at_ms:100,error:null};
  else if(path==="/api/traffic/network/overview"){if(junctionFailure)return fixtureError("Fixture junction observation unavailable");data=junctionOverview();}
  else if(path==="/api/traffic/network"&&init?.method==="PUT"){const payload=JSON.parse(String(init.body));check(JSON.stringify(payload.expected_config)===JSON.stringify(junctionConfig),"Apply omitted current expected configuration");const next:JunctionNetworkConfig=payload.config;check(next.intersections[0].source_ids.join(",")==="camera_a,camera_b"&&next.intersections[1].source_ids.length===0&&next.intersections[1].primary_source_id===null,"Camera ownership transfer invalid");junctionConfig=next;junctionSaves++;data=junctionConfig;}
  else if(path==="/api/traffic/crosswalk-signals")data={simulation_only:true,simulation_enabled:false,hardware_actuation_enabled:false,crosswalks:page==="intelligence"?{"engineering-crossing":{crosswalk_id:"engineering-crossing",controller_id:"engineering-crossing",status:"virtual",camera_coverage:"complete",neighbors:[],observation_provenance:"ai_detection",signal:{phase:"vehicle_green",emergency_priority_active:true,emergency_priority_source:"source-crossing"},emergency_verification:{state:"confirmed",model_id:"emergency-fixture-model",minimum_distinct_frames:2,minimum_span_ms:1000,max_age_ms:5000,sources:[{source_id:"camera_a",distinct_positive_frames:2,span_ms:1100,valid_for_ms:engineeringEmergencyExpired?0:4000}]},emergency_priority:{source_crosswalk_id:"source-crossing",reason:"Fixture bounded request",expires_at:30},emergency_priority_remaining_ms:engineeringEmergencyExpired?0:4000,coordination_status:"held",coordination_reason:"Fixture interlock"}}:{}};
  else throw Error("Unexpected fixture request "+path);
  return new Response(JSON.stringify({ok:true,data}),{headers:{"Content-Type":"application/json"}});
};
const root=createRoot(document.getElementById("root")!);
const result=document.getElementById("result")!;
const apiState={status:"connected" as const,message:"Synthetic browser fixture"};
let selected="";
const check=(ok:unknown,reason:string)=>{if(!ok)throw Error(reason);};
const pause=()=>new Promise(resolve=>setTimeout(resolve,50));
function NetworkFixture(){
  const [config,setConfig]=useState(fixture);
  return <CrosswalkNetworkPanel config={config} overview={null} onSaved={setConfig} onRefresh={async()=>{setConfig(await fetchCrosswalks());}} simulationEnabled={false}/>;
}
function CameraFixture(){
  const [status,setStatus]=useState<CameraStatus|null>(null);
  const [tools,setTools]=useState(false);
  const [changing,setChanging]=useState(false);
  const [modeError,setModeError]=useState("");
  async function changeMode(enabled:boolean){
    if(changing)return;
    setChanging(true);setStatus(null);setModeError("");
    try{setStatus(await setCameraSimulation(enabled));}catch(error){setModeError(String(error));}
    finally{setChanging(false);}
  }
  return <><button type="button" onClick={()=>setTools(value=>!value)}>Fixture simulation tools</button>{modeError&&<p role="alert">{modeError}</p>}<CameraSettingsPage status={status} showSimulationTools={tools} onSimulationChange={changeMode} onStatusChange={setStatus} changingMode={changing}/></>;
}
const waitFor=async (predicate:()=>unknown,reason:string)=>{for(let i=0;i<(presentationPage||page==="architecture"||page==="vision-capture"||page==="research"||page==="intelligence"?220:["review","crosswalks","junctions","capture","training","cameras","experiments","models","diagnostics","dashboard","simulation-desktop","simulation-narrow"].includes(page)?120:30);i++){if(predicate())return;await pause();}throw Error(reason+(page==="review"?"; image requests="+captureBImageRequests+"; state="+document.querySelector(".label-empty-state")?.textContent:""));};
const findButton=(label:string)=>[...document.querySelectorAll("button")].find(b=>b.textContent===label);
let dragSerial=0;
async function dragImagePoint(selector:string,start:[number,number],end:[number,number],done:()=>unknown){const svg=document.querySelector<SVGSVGElement>(selector)!;svg.scrollIntoView({block:"center"});await pause();const matrix=svg.getScreenCTM()!;const toScreen=(point:[number,number])=>{const p=new DOMPoint(...point).matrixTransform(matrix);return [p.x,p.y];};const id=++dragSerial;result.dataset.drag=JSON.stringify({id,from:toScreen(start),to:toScreen(end),target:selector===".crosswalk-region-overlay"?".crosswalk-region-vertex":".label-canvas",svgSelector:selector,logicalFrom:start,logicalTo:end});await waitFor(()=>result.dataset.dragDone===String(id)&&done(),"Real pointer drag not committed: "+selector+"; released="+result.dataset.dragDone+"; vertices="+[...svg.querySelectorAll("circle")].map(c=>c.getAttribute("cx")+","+c.getAttribute("cy")).join(";"));delete result.dataset.drag;}
const vertexNear=(x:number,y:number)=>{const c=document.querySelector(".crosswalk-region-vertex");return Boolean(c&&Math.abs(Number(c.getAttribute("cx"))-x)<=1&&Math.abs(Number(c.getAttribute("cy"))-y)<=1);};
function CaptureFixture(){const [status,setStatus]=useState<CameraStatus>({mode:"receiver",simulation_enabled:false,simulation_paused:false,simulation_density:"normal",frame_available:true,streaming:true,active_source_id:"camera_a",resolution:{width:1280,height:720},content_type:"image/png",received_at_ms:123456,age_ms:50,frame_number:7,size_bytes:500,origin:"upload",stale:false,frame_url:null,upload_endpoint:""});useEffect(()=>{const image=document.querySelector<HTMLImageElement>(".camera-preview-panel img");if(image)image.src=location.origin+"/api/camera/frame";},[status.stale]);return <><button id="fixture-source-stale" type="button" onClick={()=>setStatus(current=>({...current,stale:!current.stale}))}>Toggle fixture stale</button><DatasetCapturePage cameraStatus={status}/></>;}
function CrosswalkFixture(){const [status,setStatus]=useState<CameraStatus>({mode:"receiver",simulation_enabled:false,simulation_paused:false,simulation_density:"normal",frame_available:false,streaming:true,active_source_id:"camera_a",resolution:null,content_type:null,received_at_ms:null,age_ms:null,frame_number:0,size_bytes:0,origin:null,stale:false,frame_url:null,upload_endpoint:""});return <CrosswalksPage cameraStatus={status} showSimulationTools={false} changingMode={false} onSimulationChange={async()=>{}} onCameraStatusChange={setStatus}/>;}
async function main(){
  if(page==="intelligence"){
    activeModel=true;engineeringPredictionExpiry=Date.now()+7000;
    flushSync(()=>root.render(<IntelligenceWorkspace onOpen={id=>{selected=id;}}/>));
    await waitFor(()=>document.querySelector('svg[aria-label="Recorded detection box coordinates, not camera imagery"] rect'),"Qualified geometry unavailable");
    check(document.body.textContent?.includes("90.0%")&&document.body.textContent?.includes("eng-17"),"Frame identity or confidence missing");
    flushSync(()=>findButton("Tracking")!.click());
    await waitFor(()=>document.querySelector("[data-engineering-observed]")&&document.querySelector("[data-engineering-prediction]"),"Observed/predicted motion missing");
    check(document.body.textContent?.includes("At least 2 / Unavailable")&&document.body.textContent?.includes("fixture-calibration")&&document.body.textContent?.includes("fixture_other / t2")&&document.body.textContent?.includes("0.5 km/h"),"Qualified tracking measurements or limitations missing");
    engineeringPredictionExpiry=Date.now()+500; // next poll returns short expiry; no new prediction after it.
    await waitFor(()=>!document.querySelector("[data-engineering-prediction]")&&document.querySelector("[data-engineering-observed]"),"Prediction did not expire independently");
    flushSync(()=>findButton("Cooperation")!.click());
    await waitFor(()=>document.body.textContent?.includes("fixture-decision")&&document.body.textContent?.includes("Reported inactive")&&document.body.textContent?.includes("fixture-link"),"Qualified cooperation evidence absent");
    check(document.body.textContent?.includes("Live message delivery, observed transfer and cooperative execution evidence are unavailable"),"Topology falsely implies cooperation");
    await waitFor(()=>document.body.textContent?.includes("emergency-fixture-model")&&document.body.textContent?.includes("Requested from source-crossing")&&document.body.textContent?.includes("Fixture bounded request")&&document.body.textContent?.includes("Meets recorded threshold"),"Emergency verification or request lifecycle missing");
    engineeringEmergencyExpired=true;
    await waitFor(()=>document.body.textContent?.includes("No current verified request displayed")&&!document.body.textContent?.includes("emergency-fixture-model"),"Expired emergency evidence remained");
    check(document.body.textContent?.includes("Reported active")&&document.body.textContent?.includes("Observed physical execution"),"Separate controller status or physical boundary missing");
    engineeringNeighborInvalid=true;
    await waitFor(()=>document.body.textContent?.includes("Recorded neighbour metadata unavailable or invalid."),"Malformed neighbour not withdrawn");
    engineeringNeighborInvalid=false;
    junctionObservationAge=6000;
    await waitFor(()=>document.body.textContent?.includes("No fresh source-qualified decision neighbour context."),"Stale cooperation remained");
    junctionObservationAge=0;
    await waitFor(()=>document.body.textContent?.includes("fixture-decision")&&!document.body.textContent?.includes("Recorded neighbour metadata unavailable or invalid."),"Cooperation recovery missing");
    const junction=document.querySelector<HTMLSelectElement>(".mesh-filter-row select")!;junction.value="j_b";flushSync(()=>junction.dispatchEvent(new Event("change",{bubbles:true})));
    await waitFor(()=>document.body.textContent?.includes("No fresh source-qualified decision neighbour context.")&&!document.body.textContent?.includes("fixture-decision"),"Wrong-junction cooperation remained");
    flushSync(()=>findButton("Perception")!.click());
    await waitFor(()=>!document.querySelector('svg[aria-label="Recorded detection box coordinates, not camera imagery"]')&&document.body.textContent?.includes("camera_b"),"Wrong-source frame remained visible");
    check(engineeringWrites===0,"Read-only engineering inspection issued write");
    check(document.body.textContent?.includes("Physical feedback — unavailable"),"Evidence stages imply physical confirmation");
    result.textContent="MESH_WORKSPACE_PASS · synthetic API fixture";return;
  }
  if(page==="technology"){
    check(FEATURES.length===FUNCTION_REGISTRY.length&&new Set(FEATURES.map(f=>f.id)).size===FEATURES.length&&FUNCTION_REGISTRY.every(r=>FEATURES.some(f=>f.id===r.id&&f.problem&&f.approach&&f.benefit)),"Feature coverage mismatch");
    const frame={frame_id:"f",source_id:"camera_a",source_frame_number:1,timestamp_ms:100,image_width:100,image_height:100,detections:[{id:"a",class_id:1,class_name:"car",confidence:.9,box_xyxy:[1,2,30,40] as [number,number,number,number]}]};
    check(validDetectionFrame(frame,"camera_a")&&!validDetectionFrame(frame,"camera_b"),"Frame identity qualification failed");
    check(!validDetectionFrame({...frame,detections:[{...frame.detections[0],box_xyxy:[1,2,101,40]}]},"camera_a"),"Out-of-plane geometry accepted");
    check(engineeringMotion(null,100).length===0,"Missing tracking produced movement");
    let evidenceTarget:{feature:string;kind:"single"|"network";runId?:string}|null=null;
    let qualifiedSource:string|null=null;
    activeModel=true;
    flushSync(()=>root.render(<TechnologyWorkspace onOpen={id=>{selected=id;}} onInspection={value=>{qualifiedSource=value.preferredSourceId;}} onEvidence={(feature,kind,runId)=>{evidenceTarget={feature,kind,runId};}}/>));
    const buttons=Array.from(document.querySelectorAll<HTMLButtonElement>(".mesh-feature-grid button"));
    check(buttons.length===FEATURES.length,"Rendered gallery coverage mismatch");
    for(let i=0;i<buttons.length;i++){flushSync(()=>buttons[i].click());check(document.body.textContent?.includes(FEATURES[i].problem)&&document.body.textContent?.includes(FEATURES[i].benefit),"Feature description missing "+FEATURES[i].id);flushSync(()=>findButton("Inspect capability")!.click());check(selected===FEATURES[i].inspect,"Feature navigation mismatch");}
    const featureCheck=async()=>{await waitFor(()=>{const button=findButton("Check feature evidence");if(!button||button.disabled)return false;flushSync(()=>button.click());return true;},"Runtime evidence check unavailable");};
    const checkFeature=async(id:string,expected:string)=>{flushSync(()=>buttons[FEATURES.findIndex(f=>f.id===id)].click());await featureCheck();await waitFor(()=>document.body.textContent?.includes(expected),"Missing feature evidence "+id+": "+expected);};
    await checkFeature("camera.receive_frame","Current receiver frame recorded");
    technologyCameraStale=true;await featureCheck();
    await waitFor(()=>document.body.textContent?.includes("No matching fresh camera frame or simulation state.")&&!document.body.textContent?.includes("Current receiver frame recorded"),"Stale camera frame retained");
    technologyCameraStale=false;
    await checkFeature("camera.preview_stream","Current preview source frame recorded; rendering not verified");
    technologyCameraSimulation=true;
    await checkFeature("camera.simulation","Current synthetic camera frame recorded");
    await checkFeature("camera.simulation_density","Reported simulation density: busy");
    await checkFeature("camera.simulation_pause","Reported simulation state: paused");
    technologyCameraSimulation=false;
    await checkFeature("inference.load_model","Matching loaded model reported");
    technologyModelMismatch=true;await featureCheck();
    await waitFor(()=>document.body.textContent?.includes("Model registry or loaded model evidence unavailable or inconsistent.")&&!document.body.textContent?.includes("Matching loaded model reported"),"Model mismatch retained readiness");
    technologyModelMismatch=false;
    await checkFeature("inference.manage_models","Model registry available: 1 checkpoint(s)");
    await checkFeature("settings.runtime","Applied runtime settings returned");
    await checkFeature("traffic.junction_network","Stored junction topology returned");
    await checkFeature("traffic.junction_camera_assignment","Stored camera assignments returned");
    await checkFeature("traffic.junction_crosswalk_edges","Stored crossing edge assignments returned");
    flushSync(()=>buttons[FEATURES.findIndex(f=>f.id==="inference.run_frame")].click());
    await featureCheck();
    await waitFor(()=>document.body.textContent?.includes("Current detection frame available")&&findButton("Inspect qualified source"),"Qualified detection readiness missing");
    flushSync(()=>findButton("Inspect qualified source")!.click());
    check(qualifiedSource==="camera_a","Qualified source not forwarded");
    technologyFrameMismatch=true;
    await featureCheck();
    await waitFor(()=>document.body.textContent?.includes("No matching current inference frame.")&&!findButton("Inspect qualified source"),"Mismatched detection retained readiness");
    technologyFrameMismatch=false;technologyWrongSource=true;
    await featureCheck();
    await waitFor(()=>document.body.textContent?.includes("No matching current inference frame.")&&!findButton("Inspect qualified source"),"Wrong-source detection retained readiness");
    technologyWrongSource=false;
    flushSync(()=>buttons[FEATURES.findIndex(f=>f.id==="inference.track_objects")].click());
    await featureCheck();
    await waitFor(()=>document.body.textContent?.includes("Current experimental tracking record available"),"Qualified tracking readiness missing");
    flushSync(()=>buttons[FEATURES.findIndex(f=>f.id==="traffic.decide")].click());
    await featureCheck();
    await waitFor(()=>document.body.textContent?.includes("fixture-decision")&&document.body.textContent?.includes("Current attributed decision explanation available"),"Qualified decision identity missing");
    junctionObservationAge=6000;
    await featureCheck();
    await waitFor(()=>document.body.textContent?.includes("No current source-qualified junction observation.")&&!findButton("Inspect qualified source"),"Stale decision retained readiness");
    junctionObservationAge=0;
    flushSync(()=>buttons[FEATURES.findIndex(f=>f.id==="traffic.experiment_compare")].click());
    experimentDetailFailure=false;
    await waitFor(()=>{const button=findButton("Check feature evidence");if(!button||button.disabled)return false;flushSync(()=>button.click());return true;},"Runtime evidence check unavailable");
    await waitFor(()=>document.body.textContent?.includes("Stored fixed/adaptive run verified")&&findButton("Open exact stored run"),"Stored run qualification missing");
    flushSync(()=>findButton("Open exact stored run")!.click());
    const exact=evidenceTarget as {feature:string;kind:"single"|"network";runId?:string}|null;
    check(exact?.runId==="run_a"&&exact.feature==="traffic.experiment_compare","Exact stored run navigation missing");
    flushSync(()=>root.render(<EvidenceWorkspace onOpen={()=>{}} simulationTools={false} target={exact}/>));
    await waitFor(()=>document.body.textContent?.includes("Exact requested run: run_a")&&document.body.textContent?.includes("Recorded waiting distributions"),"Exact run inspection failed");
    flushSync(()=>root.render(<EvidenceWorkspace onOpen={()=>{}} simulationTools={false} target={{feature:"traffic.experiment_compare",kind:"single",runId:"missing-run"}}/>));
    await waitFor(()=>document.body.textContent?.includes("No substitute selected.")&&!document.body.textContent?.includes("Recorded waiting distributions"),"Missing exact run substituted another result");
    check(engineeringWrites===0,"Feature evidence inspection issued write");
    result.textContent="MESH_WORKSPACE_PASS · synthetic API fixture";return;
  }
  if(page==="vision-capture"){
    const status:CameraStatus={mode:"receiver",simulation_enabled:false,simulation_paused:false,simulation_density:"normal",frame_available:true,streaming:true,active_source_id:"camera_a",resolution:{width:1280,height:720},content_type:"image/png",received_at_ms:Date.now(),age_ms:0,frame_number:7,size_bytes:500,origin:"upload",stale:false,frame_url:null,upload_endpoint:""};
    flushSync(()=>root.render(<LiveAiPage zones={[]} cameraStatus={status} context={{sourceIds:["camera_a"],preferredSourceId:"camera_a"}}/>));
    const clickCapture=async()=>waitFor(()=>{const button=findButton("Capture latest receiver frame");if(!button||button.disabled)return false;flushSync(()=>button.click());return true;},"Capture control unavailable");
    confirmationChoice=null;
    const answerDialog=async (approve:boolean)=>waitFor(()=>{const dialog=document.querySelector<HTMLDialogElement>(".mesh-dialog[open]");const button=dialog?.querySelectorAll<HTMLButtonElement>("footer button")[approve?1:0];if(!button)return false;flushSync(()=>button.click());return true;},"Capture confirmation dialog unavailable");
    await clickCapture();await answerDialog(false);
    await waitFor(()=>!document.querySelector(".mesh-dialog[open]")&&Boolean(findButton("Capture latest receiver frame")&&!findButton("Capture latest receiver frame")!.disabled),"Cancelled capture did not settle");
    check(capturePostCount===0,"Cancelled capture wrote data");
    receiverSource="camera_b";await clickCapture();await answerDialog(true);
    await waitFor(()=>document.body.textContent?.includes("Capture unavailable: source changed"),"Mismatched receiver was not rejected");
    check(capturePostCount===0,"Mismatched receiver sent a capture request");
    receiverSource="camera_a";await clickCapture();await answerDialog(true);
    await waitFor(()=>capturePostCount===1&&captureSavedCount===1&&document.body.textContent?.includes("Saved saved_capture_1"),"Confirmed capture not acknowledged");
    check(savedCapture?.source_id==="camera_a","Wrong source captured");
    result.textContent="MESH_WORKSPACE_PASS · synthetic API fixture";return;
  }
  if(page==="research"){
    function ResearchFixture(){
      const [enabled,setEnabled]=useState(false);
      const [route,setRoute]=useState<AppPageId>("research_lab");
      const open=(id:AppPageId)=>{selected=id;setRoute(id);};
      return <AppShell activePage={route} workspace="research" onWorkspaceChange={id=>open(WORKSPACES.find(w=>w.id===id)!.first)} onPageChange={open} showSimulationTools={enabled} onSimulationToolsToggle={()=>{setEnabled(v=>!v);if(route==="simulation_lab")open("research_lab");}} apiState={apiState} cameraStatus={null}><ResearchWorkspace onOpen={open} simulationTools={enabled}/></AppShell>;
    }
    flushSync(()=>root.render(<ResearchFixture/>));
    const tool=(name:string)=>Array.from(document.querySelectorAll<HTMLButtonElement>(".workspace-page button")).find(b=>b.textContent===name);
    check(!tool("Simulation tools"),"Research exposes disabled simulation");
    for(const [label,id] of [["Capture","dataset_capture"],["Review and annotate","dataset_review"],["Train and export","train_export"],["Model registry","model_registry"],["Stored evidence","evidence"]]){flushSync(()=>tool(label)!.click());check(selected===id,"Wrong research route: "+id);}
    const toggle=document.querySelector<HTMLButtonElement>("button[aria-label='Simulation tools']")!;
    flushSync(()=>toggle.click());check(Boolean(tool("Simulation tools")),"Gated research entry missing");flushSync(()=>tool("Simulation tools")!.click());check(selected==="simulation_lab","Wrong simulation owner");
    flushSync(()=>toggle.click());check(!tool("Simulation tools")&&String(selected)==="research_lab","Gate did not retire simulation navigation");
    check(modeRequests===0&&demoRequests===0&&trainingStartCount===0,"Navigation triggered execution");
    result.textContent="MESH_WORKSPACE_PASS · synthetic API fixture";return;
  }
  if(page==="architecture"){
    flushSync(()=>root.render(<ArchitectureWorkspace onOpen={id=>{selected=id;}}/>));
    await waitFor(()=>document.body.textContent?.includes("2 streaming / 2 assigned ESP32 cameras"),"Architecture did not expose actual overview counts");
    check(document.body.textContent?.includes("live cooperation not established"),"Configured topology presented as live cooperation");
    junctionFailure=true;flushSync(()=>findButton("Refresh component status")!.click());
    await waitFor(()=>document.body.textContent?.includes("Fixture junction observation unavailable")&&!document.body.textContent?.includes("2 streaming / 2 assigned ESP32 cameras"),"Failed overview retained camera status");
    junctionFailure=false;flushSync(()=>findButton("Refresh component status")!.click());
    await waitFor(()=>document.body.textContent?.includes("2 streaming / 2 assigned ESP32 cameras"),"Architecture did not recover");
    result.textContent="MESH_WORKSPACE_PASS · synthetic API fixture";return;
  }
  if(presentationPage){
    localStorage.removeItem("mesh.view.v1.language");
    // Fullscreen is optional; explicitly exercise the fallback presentation layout.
    Object.defineProperty(document.documentElement,"requestFullscreen",{value:()=>Promise.reject(new Error("Fixture fullscreen unavailable")),configurable:true});
    function PresentationFixture(){
      const [visible,setVisible]=useState(true);
      return <PresentationProvider><MapViewProvider><AppShell activePage="network" workspace="network" onWorkspaceChange={id=>{selected=WORKSPACES.find(w=>w.id===id)!.first;}} onPageChange={id=>{selected=id;}} apiState={apiState} cameraStatus={null} showSimulationTools={false} onSimulationToolsToggle={()=>{throw Error("Presentation changed simulation tools");}}><button id="fixture-map-visibility" onClick={()=>setVisible(v=>!v)}>Toggle fixture map visibility</button><WorkspaceVisibility active={visible}><NetworkPage cameraStatus={null} onOpen={id=>{selected=id;}} onConfigure={()=>{throw Error("Unexpected configuration mutation");}} onAnalytics={()=>{selected="traffic_analytics";}} /></WorkspaceVisibility><WorkspaceVisibility active={!visible}><div id="fixture-builder-map"><NetworkMap nodes={junctionOverview().junctions.map(mapNode)} links={[]} selected="j_a" onSelect={()=>{}}/></div></WorkspaceVisibility></AppShell></MapViewProvider></PresentationProvider>;
    }
    flushSync(()=>root.render(<PresentationFixture/>));
    await waitFor(()=>findButton("Presentation View"),"Presentation entry unavailable");
    flushSync(()=>findButton("Presentation View")!.click());
    const badge=()=>document.querySelector(".mesh-showcase [data-evidence]");
    await waitFor(()=>badge()?.getAttribute("data-evidence")==="physical_camera","Qualified camera fixture not displayed");
    check(document.querySelector(".mesh-showcase")?.textContent?.includes("Vehicles observed: 9"),"Audience counts absent");
    check(document.querySelector(".mesh-showcase")?.textContent?.includes("public-road actuation is disabled"),"Safety boundary missing");
    // Pin the existing Vision component, then expand/return without replacing its DOM owner.
    flushSync(()=>findButton("Inspect assigned camera")!.click());
    await waitFor(()=>document.querySelector(".mesh-vision-panel"),"Pinned Vision unavailable");
    const visionOwner=document.querySelector(".mesh-vision-panel")!;
    await waitFor(()=>visionOwner.querySelector("[data-vision-signal=qualified]")?.textContent?.includes("camera_a"),"Vision did not expose qualified signal");
    junctionObservationAge=6000;await waitFor(()=>visionOwner.querySelector("[data-vision-signal=unavailable]"),"Vision retained stale signal");
    junctionObservationAge=0;await waitFor(()=>visionOwner.querySelector("[data-vision-signal=qualified]"),"Vision signal did not recover");
    check(Array.from(visionOwner.querySelectorAll("button")).find(b=>b.textContent==="Capture latest receiver frame")?.disabled,"Capture without active receiver was enabled");
    const mapOwner=document.querySelector(".mesh-map-primary")!;
    if(innerWidth>=1100)check(visionOwner.getBoundingClientRect().left>=mapOwner.getBoundingClientRect().right-1,"Wide pinned Vision is not alongside map");
    else check(visionOwner.getBoundingClientRect().top>=mapOwner.getBoundingClientRect().bottom-1,"Narrow pinned Vision does not stack");
    flushSync(()=>findButton("Expand")!.click());
    check(visionOwner.classList.contains("is-expanded"),"Vision expansion failed");
    flushSync(()=>findButton("Pin to map")!.click());
    check(document.querySelector(".mesh-vision-panel")===visionOwner&&!visionOwner.classList.contains("is-expanded"),"Vision owner changed on return");
    flushSync(()=>Array.from(visionOwner.querySelectorAll("button")).find(b=>b.textContent==="Close")!.click());
    fixtureMapAlerts=true;await waitFor(()=>document.querySelector(".network-map-alerts")?.textContent?.includes("Critical: Fixture critical alert"),"Critical alert is not independently discoverable");
    const search=document.querySelector<HTMLInputElement>(".network-map-picker input")!;
    search.value="no-match";flushSync(()=>search.dispatchEvent(new Event("input",{bubbles:true})));
    check(document.querySelector(".network-map-alerts")?.textContent?.includes("Fixture critical alert"),"Search hid critical alert");
    check(document.querySelector(".network-map-selection")?.textContent?.includes("Selected:"),"Selected node lost outside map");
    fixtureMapAlerts=false;
    const language=document.querySelector<HTMLSelectElement>(".mesh-language select")!;
    language.value="zh-Hant";flushSync(()=>language.dispatchEvent(new Event("change",{bubbles:true})));
    await waitFor(()=>badge()?.textContent==="實體相機即時觀測","Traditional Chinese evidence label unavailable");
    check(document.documentElement.lang==="zh-Hant","Document language not set");
    check(document.documentElement.scrollWidth<=innerWidth+1,"Presentation page overflow");
    const showcase=document.querySelector(".mesh-showcase")!;check(showcase.getBoundingClientRect().right<=innerWidth+1,"Showcase extends beyond viewport");
    const guide=[...document.querySelectorAll<HTMLButtonElement>(".mesh-presentation-guide button")];flushSync(()=>guide[1].click());check(selected==="live_ai","Vision shortcut did not navigate to Vision");
    junctionObservationAge=6000;await waitFor(()=>badge()?.getAttribute("data-evidence")==="unavailable","Expired observation still presented as live");
    check(!showcase.textContent?.includes("觀測車輛: 9"),"Stale physical count remains");
    junctionObservationAge=0;await waitFor(()=>badge()?.getAttribute("data-evidence")==="physical_camera","Fresh evidence did not recover");
    junctionFailure=true;await waitFor(()=>badge()?.getAttribute("data-evidence")==="unavailable","Failed API retained live evidence");
    junctionFailure=false;await waitFor(()=>badge()?.getAttribute("data-evidence")==="physical_camera","Failed API did not recover");
    await waitFor(()=>document.querySelector(".network-map-surface canvas"),"Map canvas unavailable");
    const canvas=document.querySelector(".network-map-surface canvas");
    const chosen=document.querySelector<HTMLSelectElement>(".network-map-picker select")?.value;
    flushSync(()=>document.getElementById("fixture-map-visibility")!.click());
    await waitFor(()=>document.querySelector("#fixture-builder-map canvas")===canvas&&document.querySelectorAll(".network-map-surface canvas").length===1&&Boolean(canvas?.isConnected),"Builder did not acquire the shared renderer canvas");
    flushSync(()=>document.getElementById("fixture-map-visibility")!.click());
    await waitFor(()=>document.querySelector(".network-map-surface canvas")===canvas&&document.querySelectorAll(".network-map-surface canvas").length===1&&!document.querySelector("#fixture-builder-map canvas"),"Visual navigation restarted the shared renderer");
    check(document.querySelector<HTMLSelectElement>(".network-map-picker select")?.value===chosen,"Map selection lost across visibility change");
    const currentCanvas=document.querySelector(".network-map-surface canvas")!;
    currentCanvas.dispatchEvent(new Event("webglcontextlost",{bubbles:true,cancelable:true}));
    await waitFor(()=>document.querySelector(".network-map-fallback")&&!document.querySelector(".network-map-surface canvas"),"Lost map context did not retire renderer");
    flushSync(()=>findButton("Retry 3D map")!.click());
    await waitFor(()=>document.querySelectorAll(".network-map-surface canvas").length===1,"Retry did not recreate exactly one map");
    check(junctionSaves===0&&demoRequests===0,"Read-only demonstration issued a write");
    flushSync(()=>root.render(<PresentationFixture key="remount"/>));
    await waitFor(()=>findButton("Presentation View"),"Remount unexpectedly restored active presentation");
    flushSync(()=>findButton("Presentation View")!.click());
    await waitFor(()=>document.querySelector<HTMLSelectElement>(".mesh-language select")?.value==="zh-Hant","Presentation preference did not survive remount");
    check(document.documentElement.lang==="zh-Hant","Restored language not applied");
    result.textContent="MESH_WORKSPACE_PASS · synthetic API fixture";return;
  }
  const content=nativeWorkspacePage?<div className="experiment-page native-lab-page"><NativeSimulationWorkspace profile="fixture"/></div>:page==="cameras"?<CameraFixture/>:page==="diagnostics"?<CameraDiagnosticsPage/>:page==="network"?<NetworkFixture/>:page==="junctions"?<JunctionNetworkPage cameraStatus={null} showSimulationTools={false} changingMode={false} onSimulationChange={async()=>{}}/>:page==="crosswalks"?<CrosswalkFixture/>:page==="review"?<DatasetReviewPage/>:page==="capture"?<CaptureFixture/>:page==="training"?<TrainExportPage/>:page==="experiments"?<SimulationLabPage/>:page==="models"?<ModelRegistryPage runtimeSettings={fallbackRuntimeSettings} onSettingsChange={()=>{}}/>:<DashboardPage health={null} smokeStatus={null} cameraStatus={null} apiState={apiState} onRefresh={()=>{}} refreshing={false} onNavigate={id=>{selected=id;}}/>;
  flushSync(()=>root.render(<AppShell activePage={routes[page]} workspace={workspaceForPage(routes[page]).id} onWorkspaceChange={id=>{selected=WORKSPACES.find(w=>w.id===id)!.first;}} apiState={apiState} cameraStatus={null} onPageChange={id=>{selected=id;}} showSimulationTools={page==="experiments"||nativeWorkspacePage} onSimulationToolsToggle={()=>{}}>{content}</AppShell>));
  for(let i=0;i<20;i++){if((page!=="models"||document.querySelector(".workspace-page")?.textContent?.includes("fixture_model"))&&(page!=="cameras"||document.querySelector(".workspace-page")?.textContent?.includes("camera_b")))break;await pause();}
  await pause();
  const mobile=innerWidth<=760;
  check(Boolean(document.querySelector(".mesh-rail .mesh-rail-toggle")) && Boolean(document.querySelector(".mesh-layers")),"Accessible responsive navigation toggles missing");
  check(document.documentElement.scrollWidth<=innerWidth+1,"Page-level horizontal overflow");
  if(nativeWorkspacePage){
    const enabled=(label:string)=>Boolean(findButton(label)&&!findButton(label)!.disabled);
    const click=async(label:string)=>{await waitFor(()=>enabled(label),"Unavailable control: "+label);flushSync(()=>findButton(label)!.click());};
    const timeline=()=>document.querySelector('[aria-label="Observed signal timeline"]');
    const select=(label:string,value:string)=>{const el=document.querySelector<HTMLSelectElement>('select[aria-label="'+label+'"]')!;el.value=value;flushSync(()=>el.dispatchEvent(new Event("change",{bubbles:true})));};
    const layout=()=>{
      const canvas=document.querySelector(".native-lab-canvas")!.getBoundingClientRect(),controls=document.querySelector(".native-lab-controls")!.getBoundingClientRect();
      check(canvas.width>0&&canvas.height>0&&controls.top>=canvas.bottom-1,"Canvas and controls overlap");
      check(document.documentElement.scrollWidth<=innerWidth+1,"Evaluation horizontal overflow");
      const panel=document.querySelector(".native-lab-content")!.getBoundingClientRect();
      check(canvas.left>=panel.left-1&&canvas.right<=panel.right+1,"Canvas outside workspace");
    };
    await waitFor(()=>enabled("Start evaluation"),"Evaluation status unavailable");
    select("Native density","busy");select("Native geometry","compact");select("Native policy","adaptive");
    const seed=document.querySelector<HTMLInputElement>('[aria-label="Native seed"]')!;
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value")!.set!.call(seed,"99");seed.dispatchEvent(new Event("input",{bubbles:true}));
    await click("Start evaluation");
    await waitFor(()=>document.querySelector("[data-native-applied-config]")?.textContent?.includes("native / compact / busy / adaptive")&&document.querySelector("[data-native-applied-config]")?.textContent?.includes("seed 99"),"Applied settings mismatch");
    layout();
    await click("Advance 5 s");
    await waitFor(()=>timeline()?.textContent?.includes("pedestrian walk")&&timeline()?.textContent?.includes("No new entry"),"Applied signal history unavailable");
    await click("Pause evaluation");
    await waitFor(()=>enabled("Resume evaluation")&&findButton("Advance 5 s")?.disabled,"Pause failed");
    const view=document.querySelector<HTMLSelectElement>('[aria-label="Evaluation camera view"]')!;
    view.focus();check(document.activeElement===view,"Camera selector cannot receive keyboard focus");
    select("Evaluation camera view","simulation_camera_d");
    await waitFor(()=>document.querySelector("[data-native-lane]")?.parentElement?.getAttribute("transform")==="translate(1279 719) scale(-1 -1)","Mirrored view failed");
    check(seed.value==="99"&&evaluationGeneration===1&&evaluationPaused,"View switch reset session or draft");
    await click("Draft region");
    await waitFor(()=>Boolean(document.querySelector("[data-native-region-editor]")&&document.querySelector(".native-lab-region-toolbar .native-region-toolbar")),"Draft toolbar missing");
    layout();
    check(document.querySelector(".native-lab-region-toolbar")!.getBoundingClientRect().top>=document.querySelector(".native-lab-canvas")!.getBoundingClientRect().bottom-1,"Draft toolbar overlaps canvas");
    await click("Close draft");
    evaluationFailure=true;
    await waitFor(()=>document.querySelector('[data-native-status="unavailable"]')&&!document.querySelector("[data-native-agent]")&&!findButton("Resume evaluation"),"Failed poll retained actionable evaluation");
    evaluationFailure=false;
    await waitFor(()=>enabled("Resume evaluation")&&document.querySelector("[data-native-agent]"),"Evaluation recovery failed");
    check(evaluationGeneration===1&&evaluationTick===25&&evaluationPaused,"Recovery mutated server session");
    layout();
    // Keep the qualified paused scene and signal timeline visible in the retained screenshot.
    document.querySelector(".native-lab-workspace")?.scrollIntoView({block:"start"});
  }
  if(page==="dashboard"){
    check(document.querySelector(".workspace-page")?.textContent?.includes("No verified checks"),"Missing validation must not appear as zero");
    const counts=()=>Array.from(document.querySelectorAll('[aria-label="Saved ESP camera health"] strong')).map(el=>el.textContent).join(",");
    await waitFor(()=>counts()==="2,1,1","Dashboard saved camera health unavailable");
    failCameraStatus=true;
    await waitFor(()=>counts()==="—,—,—"&&document.querySelector(".workspace-page")?.textContent?.includes("Saved camera status unavailable"),"Dashboard retained stale device counts");
    failCameraStatus=false;
    await waitFor(()=>counts()==="2,1,1"&&!document.querySelector(".workspace-page")?.textContent?.includes("Saved camera status unavailable"),"Dashboard camera health recovery failed");
    findButton("Open cameras")!.click();check(selected==="camera_settings","Dashboard action");
  }
  if(page==="cameras"){
    check(document.querySelectorAll(".camera-status-entry").length===2,"Two saved cameras missing");
    check(findButton("Start Stream")?.disabled,"Disconnected camera start must be disabled");
    check(document.querySelector<HTMLDetailsElement>(".camera-fold")?.open,"Device setup collapsed");
    check(getComputedStyle(document.querySelector(".camera-empty-state strong")!).color==="rgb(255, 255, 255)","Media empty-state text contrast");
    [...document.querySelectorAll<HTMLButtonElement>(".camera-status-entry")].find(b=>b.textContent?.includes("camera_b"))!.click();
    await waitFor(()=>document.querySelector(".camera-status-entry.is-selected")?.textContent?.includes("camera_b")&&Boolean(findButton("Connect")&&!findButton("Connect")!.disabled),"Camera selection failed");
    findButton("Connect")!.click();
    await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Saved profile retained"),"Failed probe did not retain profile");
    check(findButton("Start Stream")?.disabled,"Failed connection enabled stream");
    failProbe=false;
    await waitFor(()=>Boolean(findButton("Retry connection")&&!findButton("Retry connection")!.disabled),"Retry unavailable");
    findButton("Retry connection")!.click();
    await waitFor(()=>Boolean(findButton("Start Stream")&&!findButton("Start Stream")!.disabled),"Connected camera cannot start");
    findButton("Start Stream")!.click();
    await waitFor(()=>Boolean(findButton("Stop Stream")&&!findButton("Stop Stream")!.disabled),"Start did not enable stop");
    check(!document.querySelector("img.camera-frame"),"Unverified stream shown as fresh");
    check(document.querySelector(".camera-status-entry.is-selected")?.textContent?.includes("Streaming"),"Fixture streaming status missing");
    failCameraStatus=true;
    await waitFor(()=>document.querySelector(".camera-status-strip")?.textContent?.includes("status unavailable"),"Failed camera poll not shown");
    check(document.querySelectorAll(".camera-status-entry").length===2&&!document.querySelector(".camera-status-entry.is-selected")&&[...document.querySelectorAll(".camera-status-entry .status-pill")].every(el=>el.textContent==="Unavailable"),"Cached profiles or stale status after failed poll");
    check(findButton("Stop Stream")?.disabled&&!document.querySelector("img.camera-frame"),"Unverified selected command or frame remained available");
    failCameraStatus=false;
    await waitFor(()=>document.querySelector(".camera-status-entry.is-selected")?.textContent?.includes("camera_b")&&!findButton("Stop Stream")?.disabled,"Camera poll recovery did not restore active state");
    findButton("Stop Stream")!.click();
    await waitFor(()=>Boolean(findButton("Start Stream")&&!findButton("Start Stream")!.disabled),"Stop did not restore start");
    check(!profiles[0].connected&&!profiles[0].streaming&&profiles[1].connected&&!profiles[1].streaming,"Other camera state changed");
    findButton("Disconnect")!.click();
    await waitFor(()=>Boolean(findButton("Connect")&&!findButton("Connect")!.disabled)&&findButton("Disconnect")?.disabled,"Disconnect did not recover saved idle profile");
    check(profiles.length===2&&!profiles[1].connected&&profiles[1].host==="192.168.1.81","Disconnect removed saved configuration");
    confirmationChoice=false;findButton("Remove saved")!.click();await pause();
    check(profiles.length===2,"Cancelled removal changed saved profiles");
    failCameraStatus=true;
    await waitFor(()=>findButton("Remove saved")?.disabled,"Unverified registry allowed removal");
    failCameraStatus=false;
    await waitFor(()=>Boolean(findButton("Remove saved")&&!findButton("Remove saved")!.disabled),"Removal did not recover");
    confirmationChoice=true;findButton("Remove saved")!.click();
    await waitFor(()=>document.querySelectorAll(".camera-status-entry").length===1&&document.querySelector(".camera-status-entry.is-selected")?.textContent?.includes("camera_a"),"Removal failed to restore remaining source");
    check(profiles.length===1&&profiles[0].host==="192.168.1.80","Removal corrupted other camera");
    findButton("Fixture simulation tools")!.click();
    await waitFor(()=>Boolean(findButton("New camera")&&!findButton("New camera")!.disabled),"New camera unavailable");
    findButton("New camera")!.click();
    await waitFor(()=>Boolean(document.querySelector('select option[value="simulation"]')),"Simulation camera type unavailable");
    const typeSelect=document.querySelector<HTMLOptionElement>('select option[value="simulation"]')!.parentElement as HTMLSelectElement;
    typeSelect.value="simulation";typeSelect.dispatchEvent(new Event("change",{bubbles:true}));
    await waitFor(()=>Boolean(findButton("Add simulation pair")&&!findButton("Add simulation pair")!.disabled),"Simulation pair creation unavailable");
    findButton("Add simulation pair")!.click();
    await waitFor(()=>document.querySelector(".camera-status-entry.is-selected")?.textContent?.includes("simulation_camera")&&Boolean(findButton("Stop Simulation")&&!findButton("Stop Simulation")!.disabled),"Simulation pair did not activate");
    check(profiles.length===3&&simulationEnabled&&!document.querySelector("img.camera-frame"),"Synthetic pair creation altered physical profile or displayed unverified frame");
    failCameraStatus=true;
    await waitFor(()=>findButton("Stop Simulation")?.disabled,"Unverified registry permitted mode mutation");
    failCameraStatus=false;
    await waitFor(()=>Boolean(findButton("Stop Simulation")&&!findButton("Stop Simulation")!.disabled),"Simulation status recovery failed");
    findButton("Stop Simulation")!.click();
    await waitFor(()=>modeRequests===1&&!simulationEnabled&&Boolean(findButton("Start Simulation")&&!findButton("Start Simulation")!.disabled),"Stop simulation not confirmed");
    failModeChange=true;findButton("Start Simulation")!.click();
    await waitFor(()=>modeRequests===2&&document.querySelector(".workspace-page")?.textContent?.includes("Simulation mode unavailable")&&findButton("Start Simulation")?.disabled,"Failed mode change displayed confirmed mode");
    failModeChange=false;
    const selectSource=(id:string)=>[...document.querySelectorAll<HTMLButtonElement>(".camera-status-entry")].find(button=>button.querySelector("strong")?.textContent===id);
    selectSource("simulation_camera_b")!.click();
    await waitFor(()=>document.querySelector(".camera-status-entry.is-selected strong")?.textContent==="simulation_camera_b"&&Boolean(findButton("Stop Simulation")&&!findButton("Stop Simulation")!.disabled),"Mirrored simulation selection did not recover");
    selectSource("camera_a")!.click();
    await waitFor(()=>document.querySelector(".camera-status-entry.is-selected strong")?.textContent==="camera_a"&&!simulationEnabled&&!findButton("Stop Simulation"),"Physical receiver selection did not restore");
    check(profiles[0].host==="192.168.1.80"&&!profiles[0].connected,"Simulation transition changed saved physical camera");
  }
  if(page==="diagnostics"){
    const enabled=()=>Boolean(findButton("Diagnose camera")&&!findButton("Diagnose camera")!.disabled);
    check(findButton("Diagnose camera")?.disabled,"No camera must prevent diagnostics");
    diagnosticSelectionAvailable=true;
    await waitFor(()=>enabled()&&document.querySelector(".workspace-page")?.textContent?.includes("camera_a"),"Diagnostic selection not loaded");
    failCameraStatus=true;
    await waitFor(()=>findButton("Diagnose camera")?.disabled&&document.querySelector(".workspace-page")?.textContent?.includes("Camera status unavailable"),"Diagnostic registry failure retained permission");
    check(!document.querySelector(".settings-list")?.textContent?.includes("camera_a"),"Stale diagnostic source retained");
    selectedCamera="camera_b";failCameraStatus=false;
    await waitFor(()=>enabled()&&document.querySelector(".settings-list")?.textContent?.includes("camera_b"),"Diagnostic selection did not recover");
    // Fixture returns the wrong source; no diagnostic metrics may be published.
    findButton("Diagnose camera")!.click();
    await waitFor(()=>diagnosticRuns===1&&enabled()&&document.querySelector(".workspace-page")?.textContent?.includes("Diagnostic report belongs to a different camera"),"Mismatched diagnostic report not rejected");
    check(!document.querySelector(".workspace-page")?.textContent?.includes("Completed report for"),"Wrong diagnostic report displayed");
  }
  if(page==="network"){const s=document.querySelector<HTMLSelectElement>(".workspace-network-controls select")!;s.value="crossing_1";s.dispatchEvent(new Event("change",{bubbles:true}));await pause();check(document.querySelector(".crossing-network-node.is-selected")?.textContent?.includes("South crossing"),"Crossing selection");const scroll=document.querySelector<HTMLElement>(".crossing-network-scroll")!;if(scroll.scrollWidth>scroll.clientWidth)check(scroll.scrollLeft>0,"Selected crossing not revealed");for(const [id,edge] of [["crossing_0","2"],["crossing_1","4"]]){document.querySelector(`[data-crosswalk-id="${id}"][data-crosswalk-edge="${edge}"]`)!.dispatchEvent(new KeyboardEvent("keydown",{key:"Enter",bubbles:true}));await pause();}const save=[...document.querySelectorAll("button")].find(b=>b.textContent==="Save network")!;check(!save.disabled,"Keyboard link did not mark draft dirty");save.click();for(let i=0;i<20&&savedCount===0;i++)await pause();check(savedCount===1&&savedNetwork.network?.links.length===1&&savedNetwork.network.links[0].source_edge==="2"&&savedNetwork.crosswalks.length===2,"Network save contract");await waitFor(()=>document.querySelectorAll(".crossing-network-link-row").length===1&&document.querySelectorAll(".crossing-network-links line").length===1&&save.disabled,"Saved link vanished from parent-rendered UI");const readsBeforeReload=readCount;findButton("Reload")!.click();await waitFor(()=>readCount>readsBeforeReload&&document.querySelectorAll(".crossing-network-link-row").length===1,"Reload did not retain connection");check(savedNetwork.network?.links[0].destination_edge==="4","Destination edge lost");
    const conflict=document.querySelector<HTMLInputElement>(".crossing-movement-conflicts input")!;
    conflict.click();
    await waitFor(()=>!save.disabled,"Conflict edit not dirty");
    const route=document.querySelector<HTMLSelectElement>(".crossing-emergency-route select")!;
    route.value="source_to_destination";route.dispatchEvent(new Event("change",{bubbles:true}));
    await pause();save.click();
    await waitFor(()=>savedCount===2&&save.disabled,"Link edit save failed");
    check(savedNetwork.network?.links[0].movement_conflicts?.includes("vehicle_vehicle"),"Conflict edit lost");
    check(savedNetwork.network?.links[0].emergency_route==="source_to_destination","Route edit lost");
    check(savedNetwork.crosswalks[0].camera_side_a_id==="fixture_a","Saved camera assignment overwritten");
    document.querySelector<HTMLButtonElement>(".crossing-network-link-row button")!.click();
    await waitFor(()=>!save.disabled,"Remove link not dirty");save.click();
    await waitFor(()=>savedCount===3&&save.disabled&&!document.querySelector(".crossing-network-link-row"),"Link removal not retained");
    check(savedNetwork.network?.links.length===0&&savedNetwork.crosswalks.length===2,"Link removal changed crossings");
    for(const [id,edge] of [["crossing_0","2"],["crossing_1","4"]]){document.querySelector(`[data-crosswalk-id="${id}"][data-crosswalk-edge="${edge}"]`)!.dispatchEvent(new KeyboardEvent("keydown",{key:"Enter",bubbles:true}));await pause();}
    save.click();await waitFor(()=>savedCount===4&&save.disabled&&document.querySelectorAll(".crossing-network-link-row").length===1,"Recreation after removal failed");
  }
  if(page==="junctions"){
    await waitFor(()=>document.querySelector<HTMLDetailsElement>(".junction-advanced-config"),"Junction config not loaded");document.querySelector<HTMLDetailsElement>(".junction-advanced-config")!.open=true;
    await waitFor(()=>document.querySelector(".junction-live-grid")?.textContent?.includes("9 total")&&document.querySelectorAll(".junction-camera-row input").length===2,"Live fixture observation missing");
    check(document.querySelectorAll(".junction-workflow li").length===6,"Guided workflow is incomplete");
    for(const [label,id] of [["Create or select","builder-create"],["Assign cameras","builder-cameras"],["Position on map","builder-map"],["Configure geometry and profile","builder-geometry"],["Assign crossings","builder-crossings"],["Configure links","builder-links"]]){flushSync(()=>findButton(label)!.click());check(document.activeElement?.id===id,"Workflow shortcut did not focus "+id);}
    check(findButton("Review apply")?.disabled&&junctionSaves===0,"Guide applied an unchanged draft");
    junctionObservationAge=6000;await waitFor(()=>!document.querySelector(".junction-live-grid"),"Expired observation retained in coordinate editor");
    check(document.querySelector(".workspace-page")?.textContent?.includes("Not currently observed"),"Expired crosswalk observation retained");
    junctionObservationAge=0;await waitFor(()=>document.querySelector(".junction-live-grid")?.textContent?.includes("9 total"),"Fresh observation did not recover");
    const other=()=>document.querySelectorAll<HTMLInputElement>(".junction-camera-row input")[1];confirmationChoice=false;other().click();await pause();check(!other().checked,"Cancelled camera transfer changed draft");
    confirmationChoice=true;other().click();await waitFor(()=>other().checked&&!findButton("Validate draft")?.disabled,"Camera transfer draft missing");
    check(findButton("Apply junction configuration")?.disabled,"Unvalidated draft could be applied");
    check(!document.querySelector(".junction-live-grid"),"Draft source change inherited applied observation");
    confirmationChoice=false;findButton("Discard draft")!.click();await pause();check(other().checked,"Cancelled discard erased draft");
    confirmationChoice=true;findButton("Discard draft")!.click();await waitFor(()=>!other().checked,"Confirmed discard did not restore applied configuration");
    other().click();await waitFor(()=>other().checked,"Reassignment after discard failed");
    flushSync(()=>findButton("Review validation")!.click());check(document.activeElement?.id==="builder-validate","Guide did not focus validation");
    findButton("Validate draft")!.click();await waitFor(()=>!findButton("Apply junction configuration")?.disabled,"Validated draft cannot apply");
    flushSync(()=>findButton("Review apply")!.click());check(document.activeElement?.id==="builder-apply"&&junctionSaves===0,"Guide bypassed explicit apply");
    junctionFailure=true;await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Live junction status unavailable")&&!document.querySelector(".junction-live-grid"),"Old observation remained current after poll failure");
    check(other().checked&&!findButton("Apply junction configuration")!.disabled&&document.querySelector(".junction-camera-fps")?.textContent==="Unavailable","Failed poll erased draft or retained live camera status");
    check(document.querySelector(".workspace-page")?.textContent?.includes("Not currently observed"),"Crosswalk retained failed observation");
    junctionFailure=false;await waitFor(()=>!document.querySelector(".workspace-page")?.textContent?.includes("Live junction status unavailable"),"Junction transport status did not recover");
    check(other().checked,"Recovered poll erased draft");findButton("Apply junction configuration")!.click();await waitFor(()=>junctionSaves===1&&findButton("Apply junction configuration")?.disabled,"Junction assignment save failed");
    junctionFailure=true;await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Live junction status unavailable")&&!document.querySelector(".junction-live-grid"),"Post-save stale observation remained");
    check(junctionConfig.intersections[0].source_ids.length===2&&junctionConfig.intersections[1].primary_source_id===null,"Saved source ownership lost");
  }
  if(page==="crosswalks"){
    await waitFor(()=>document.querySelectorAll(".crosswalk-camera-select select").length===2&&document.querySelector(".crosswalk-camera-select select option[value=camera_a]"),"Saved camera choices unavailable");
    const choose=(index:number,value:string)=>{const select=document.querySelectorAll<HTMLSelectElement>(".crosswalk-camera-select select")[index];select.value=value;select.dispatchEvent(new Event("change",{bubbles:true}));};
    choose(0,"camera_a");await pause();choose(1,"camera_b");await pause();findButton("Save changes")!.click();
    await waitFor(()=>savedCount===1&&findButton("Save changes")?.disabled,"Camera assignment save failed");
    check(savedNetwork.crosswalks[0].camera_side_a_id==="camera_a"&&savedNetwork.crosswalks[0].camera_side_b_id==="camera_b","Wrong side assignment");
    findButton("Reload saved")!.click();await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Saved crosswalks reloaded."),"Camera assignment reload failed");
    check([...document.querySelectorAll<HTMLSelectElement>(".crosswalk-camera-select select")].map(s=>s.value).join(",")==="camera_a,camera_b","Camera side assignments lost");
    findButton("Edit regions (0)")!.click();await waitFor(()=>document.querySelector(".crosswalk-region-overlay"),"Region editor missing");
    check(document.querySelector(".workspace-page")?.textContent?.includes("Preview unavailable")&&!document.querySelector("img.crosswalk-region-camera"),"No verified frame shown as live");
    findButton("Add region")!.click();await waitFor(()=>document.querySelectorAll(".crosswalk-region-vertex").length===4,"New region missing");
    await dragImagePoint(".crosswalk-region-overlay",[390,220],[320,180],()=>vertexNear(320,180));
    findButton("Side B")!.click();await waitFor(()=>vertexNear(390,220),"Side A geometry leaked into Side B");
    await waitFor(()=>{
      const svg=document.querySelector<SVGSVGElement>(".crosswalk-region-overlay");
      const circle=[...document.querySelectorAll<SVGCircleElement>(".crosswalk-region-vertex")].find(el=>Number(el.getAttribute("cx"))===390&&Number(el.getAttribute("cy"))===220);
      const matrix=svg?.getScreenCTM();
      if(!circle||!matrix)return false;
      const expected=new DOMPoint(390,220).matrixTransform(matrix);
      const rect=circle.getBoundingClientRect();
      return Math.abs(rect.x+rect.width/2-expected.x)<3&&Math.abs(rect.y+rect.height/2-expected.y)<3;
    },"Side B vertex DOM attributes changed without repainting pointer hit geometry");
    await dragImagePoint(".crosswalk-region-overlay",[390,220],[450,180],()=>vertexNear(450,180));
    failRegionSave=true;findButton("Save regions")!.click();await waitFor(()=>findButton("Saving…")&&findButton("Add region")?.disabled&&findButton("Back to crosswalks")?.disabled,"Region edits not locked during save");
    await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Fixture region save rejected"),"Editor save error not visible");
    check(savedNetwork.crosswalks[0].regions.length===0&&vertexNear(450,180),"Failed save lost draft or changed saved data");
    failRegionSave=false;findButton("Save regions")!.click();await waitFor(()=>savedCount===2&&findButton("Save regions")?.disabled,"Region save retry failed");
    const saved=savedNetwork.crosswalks[0].regions[0];check(saved.vertices_by_side?.a&&saved.vertices_by_side?.b&&[320,180].every((value,i)=>Math.abs(saved.vertices_by_side!.a![0][i]-value)<=1)&&[450,180].every((value,i)=>Math.abs(saved.vertices_by_side!.b![0][i]-value)<=1),"Independent side geometry not persisted");
    findButton("Back to crosswalks")!.click();await waitFor(()=>findButton("Reload saved")&&!findButton("Reload saved")!.disabled,"Crosswalk page did not return");findButton("Reload saved")!.click();await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Saved crosswalks reloaded.")&&findButton("Edit regions (1)")&&!findButton("Edit regions (1)")!.disabled,"Region reload failed");
    findButton("Edit regions (1)")!.click();await waitFor(()=>vertexNear(320,180),"Side A reload failed");
    findButton("Side B")!.click();await waitFor(()=>vertexNear(450,180),"Side B reload failed");
  }
  if(page==="review"){
    const activeCapture=()=>document.querySelector(".capture-browser-item.active strong")?.textContent;
    const clickReady=async(label:string,ready:()=>unknown=()=>true)=>waitFor(()=>{const button=findButton(label);if(!button||button.disabled||!ready())return false;button.click();return true;},"Button not ready: "+label);
    const clickCapture=async(id:string)=>waitFor(()=>{const button=[...document.querySelectorAll<HTMLButtonElement>(".capture-browser-item")].find(b=>b.querySelector("strong")?.textContent===id);if(!button||button.disabled)return false;button.click();return true;},"Capture not selectable: "+id);
    const imageFor=(id:string,count:number)=>activeCapture()===id&&Boolean(document.querySelector(".label-canvas"))&&document.querySelectorAll(".manual-label-box:not(.draft)").length===count;
    await waitFor(()=>imageFor("cap_a",1),"Initial capture labels missing");
    await clickCapture("cap_b");
    await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Fixture labels unavailable"),"Capture failure missing");
    check(!findButton("Save review")&&!document.querySelector(".label-canvas"),"Previous labels editable after capture switch failure");
    check(captureBImageRequests===0,"Image requested before matching labels");
    const retry=()=>clickReady("Refresh list",()=>activeCapture()==="cap_b");
    labelFailure=false;await retry();
    await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Captured image unavailable."),"Missing image failure state");
    check(findButton("Save review")?.disabled&&!document.querySelector(".label-canvas"),"Unreadable capture can be marked negative");
    imageFailure=false;imageVariant="wrong-size";await retry();
    await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Captured image dimensions differ from labels."),"Wrong-size image was not rejected");
    check(findButton("Save review")?.disabled&&!document.querySelector(".label-canvas"),"Wrong-size image enabled save");
    imageVariant="invalid";await retry();
    await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Captured image could not be decoded."),"Invalid PNG was not rejected");
    check(findButton("Save review")?.disabled&&!document.querySelector(".label-canvas"),"Invalid PNG enabled save");
    imageVariant="valid";await retry();
    try { await waitFor(()=>Boolean(findButton("Save review")&&!findButton("Save review")!.disabled),"Image and label retry failed"); }
    catch (reason) { throw Error(String(reason)+"; image requests="+captureBImageRequests+"; "+document.querySelector(".label-empty-state")?.textContent); }
    check(captureBImageRequests===4,"Refresh issued duplicate or missing image requests");
    check(document.querySelectorAll(".manual-label-box").length===0,"Old labels survived retry");
    await clickReady("Save review",()=>imageFor("cap_b",0));
    await waitFor(()=>labelSaves===1&&document.querySelector(".workspace-page")?.textContent?.includes("reviewed negative example"),"Negative review save failed");
    await waitFor(()=>document.querySelector(".capture-browser-item.active")?.textContent?.includes("0 boxes · reviewed")&&document.querySelector(".managed-dataset-metrics strong")?.textContent==="1","Saved review list or summary inconsistent");
    await clickCapture("cap_a");await waitFor(()=>imageFor("cap_a",1)&&findButton("Save review")&&!findButton("Save review")!.disabled,"Positive review unavailable");
    await dragImagePoint(".label-canvas",[160,200],[400,360],()=>document.querySelectorAll(".manual-label-box:not(.draft)").length===2);
    check(findButton("Refresh list")?.disabled&&findButton("Build managed dataset")?.disabled,"Unsaved annotations did not block refresh/build");
    await clickReady("Save review",()=>imageFor("cap_a",2));await waitFor(()=>labelSaves===2&&document.querySelector(".capture-browser-item.active")?.textContent?.includes("2 boxes · reviewed")&&document.querySelector(".managed-dataset-metrics strong")?.textContent==="2","Positive review save/summary failed");
    await clickReady("Build managed dataset",()=>activeCapture()==="cap_a");
    await waitFor(()=>datasetBuilds===1&&document.querySelector(".workspace-page")?.textContent?.includes("Managed dataset ready: 1 train / 1 validation frames."),"Managed export build failed");
    await clickCapture("cap_b");
    // Await the new decoded image and matching identity, not the still-mounted previous toolbar.
    confirmationChoice=false;await clickReady("Delete capture",()=>imageFor("cap_b",0));await pause();check(captureDeletes===0&&captureList.length===2,"Cancelled deletion changed data");
    confirmationChoice=true;await clickReady("Delete capture",()=>imageFor("cap_b",0));await waitFor(()=>captureDeletes===1&&document.querySelectorAll(".capture-browser-item").length===1&&document.querySelector(".workspace-page")?.textContent?.includes("rebuild required"),"Delete did not invalidate managed dataset");
    await waitFor(()=>imageFor("cap_a",2)&&findButton("Save review")&&!findButton("Save review")!.disabled,"Remaining positive capture did not reload");
    check(findButton("Build managed dataset")?.disabled&&captureList[0].capture_id==="cap_a"&&labelDocs.cap_a.labels.length===2,"Deletion corrupted remaining capture or rebuild gate");
  }

  if(page==="capture"){
    await waitFor(()=>findButton("Capture frame")&&!findButton("Capture frame")!.disabled,"Available selected frame did not unlock capture");
    await waitFor(()=>{const image=document.querySelector<HTMLImageElement>(".camera-preview-panel img");return image?.complete&&image.naturalWidth===1280;},"Synthetic HTTP capture preview was not decoded");
    document.querySelector<HTMLButtonElement>("#fixture-source-stale")!.click();
    await waitFor(()=>findButton("Capture frame")?.disabled,"Stale frame did not prevent capture");
    check(capturePostCount===0,"Stale frame was captured");
    document.querySelector<HTMLButtonElement>("#fixture-source-stale")!.click();
    await waitFor(()=>findButton("Capture frame")&&!findButton("Capture frame")!.disabled,"Fresh frame did not recover");
    findButton("Capture frame")!.click();
    await waitFor(()=>capturePostCount===1&&document.querySelector(".workspace-page")?.textContent?.includes("Camera source changed before capture"),"Cross-source capture was not rejected");
    check(captureSavedCount===0,"Cross-source capture wrote a frame");
    receiverSource="camera_a";
    await waitFor(()=>!findButton("Capture frame")!.disabled,"Capture recovery unavailable");
    findButton("Capture frame")!.click();
    await waitFor(()=>capturePostCount===2&&captureSavedCount===1&&document.querySelector(".workspace-page")?.textContent?.includes("Captured captures/default/saved_capture_1.png")&&document.querySelector(".workspace-page")?.textContent?.includes("Dataset storage status unavailable"),"Capture acknowledgement was lost on refresh failure");
    check(!findButton("Delete last capture"),"Unverified capture status allowed deletion");
    captureStatusFailure=false;
    await waitFor(()=>findButton("Delete last capture")&&!findButton("Delete last capture")!.disabled,"Capture storage did not recover");
    confirmationChoice=true;
    findButton("Delete last capture")!.click();
    await waitFor(()=>captureSavedCount===0&&document.querySelector(".workspace-page")?.textContent?.includes("Deleted saved_capture_1.")&&document.querySelector(".workspace-page")?.textContent?.includes("Dataset storage status unavailable"),"Confirmed deletion was lost on refresh failure");
    check(!findButton("Delete last capture"),"Deleted capture stayed actionable");
    captureStatusFailure=false;
    await waitFor(()=>findButton("Capture frame")&&!findButton("Capture frame")!.disabled,"Capture status did not recover after deletion");
  }
  if(page==="training"){
    await waitFor(()=>trainingPollCount>0&&findButton("Start training")?.disabled&&document.querySelector(".workspace-page")?.textContent?.includes("rebuild required"),"Stale dataset did not block training");
    check(trainingStartCount===0,"Stale training started");
    datasetStale=false;
    await waitFor(()=>findButton("Start training")&&!findButton("Start training")!.disabled,"Ready dataset did not unblock training");
    trainingStatusFailure=true;
    await waitFor(()=>findButton("Start training")?.disabled&&document.querySelector(".workspace-page")?.textContent?.includes("Training status unavailable"),"Failed training poll retained ready permission");
    check(trainingStartCount===0,"Unavailable status allowed training");
    trainingStatusFailure=false;
    await waitFor(()=>findButton("Start training")&&!findButton("Start training")!.disabled,"Training polling did not recover");
    findButton("Start training")!.click();
    await waitFor(()=>trainingStartCount===1&&document.querySelector(".workspace-page")?.textContent?.includes("Training in progress"),"Training fresh readiness preflight or launch failed");
    check(document.querySelector(".workspace-page")?.textContent?.includes("fixture_run"),"Training run identity not displayed");
    check(document.querySelector(".workspace-page")?.textContent?.includes("aaaaaaaaaaaa")&&document.querySelector(".workspace-page")?.textContent?.includes("Verified dataset"),"Training dataset digest not displayed");
    datasetOnlyFailure=true;
    await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Managed dataset status unavailable"),"Dataset-only failure not displayed");
    check(document.querySelector(".workspace-page")?.textContent?.includes("fixture_run")&&findButton("Training in progress...")?.disabled,"Dataset-only failure withdrew verified running trainer");
    datasetOnlyFailure=false;
    await waitFor(()=>!document.querySelector(".workspace-page")?.textContent?.includes("Managed dataset status unavailable"),"Dataset status recovery failed");
  }
  if(page==="experiments"){
    const select=()=>document.querySelector<HTMLSelectElement>(".experiment-saved-row select")!;
    const enabled=(label:string)=>Boolean(findButton(label)&&!findButton(label)!.disabled);
    await waitFor(()=>enabled("Export samples CSV")&&select().value==="run_a","Initial stored experiment not verified");
    const provenance=()=>document.querySelector('[aria-label="Stored run provenance"]');
    const provenanceText=()=>provenance()?.textContent??"";
    check(provenanceText().includes("Seed 11")&&provenanceText().includes("Sample interval 1 s")&&provenanceText().includes("Demand: Not recorded")&&provenanceText().includes("Synthetic browser fixture, not measured results"),"Historical stored provenance mismatch");
    const card=(key:string)=>document.querySelector<HTMLElement>(`[data-experiment-metric="${key}"]`);
    const bar=(key:string,mode:string)=>card(key)?.querySelector<HTMLElement>(`[data-mode="${mode}"] .experiment-bar-fill`)?.style.width;
    const value=(key:string,mode:string)=>card(key)?.querySelector(`[data-mode="${mode}"] strong`)?.textContent;
    check(value("vehicle_wait_average","fixed")==="4 s"&&value("vehicle_wait_average","adaptive")==="2 s"&&bar("vehicle_wait_average","fixed")==="100%"&&bar("vehicle_wait_average","adaptive")==="50%"&&card("vehicle_wait_average")?.textContent?.includes("-50.0%")&&card("vehicle_wait_average")?.textContent?.includes("Better"),"Wait comparison chart mismatch");
    check(card("pedestrian_wait_average")?.textContent?.includes("Worse")&&value("pedestrian_wait_average","adaptive")==="6 s"&&bar("pedestrian_wait_average","adaptive")==="100%","Regression direction or scale mismatch");
    check(value("pedestrian_throughput","fixed")==="0 /min"&&bar("pedestrian_throughput","fixed")==="0%"&&bar("pedestrian_throughput","adaptive")==="100%"&&card("pedestrian_throughput")?.textContent?.includes("Δ +1 /min")&&card("pedestrian_throughput")?.textContent?.includes("Percentage unavailable"),"Zero baseline fabricated percentage");
    check(bar("simultaneous_queue_time","fixed")==="0%"&&bar("simultaneous_queue_time","adaptive")==="0%"&&card("simultaneous_queue_time")?.textContent?.includes("No change"),"Zero pair fabricated bars");
    document.querySelector<HTMLButtonElement>("#experiment-tab-waiting")!.click();
    const tableRow=(name:string)=>Array.from(document.querySelectorAll("#experiment-tab-panel tbody tr")).find(row=>row.querySelector("th")?.textContent===name);
    await waitFor(()=>tableRow("Vehicle average")?.querySelectorAll("td")[0]?.textContent==="4 s"&&tableRow("Vehicle average")?.querySelectorAll("td")[1]?.textContent==="2 s","Wait chart/table values diverged");
    document.querySelector<HTMLButtonElement>("#experiment-tab-throughput")!.click();
    await waitFor(()=>tableRow("Pedestrian crossings / min")?.querySelectorAll("td")[0]?.textContent==="0"&&tableRow("Pedestrian crossings / min")?.querySelectorAll("td")[1]?.textContent==="1","Throughput chart/table values diverged");
    document.querySelector<HTMLButtonElement>("#experiment-tab-samples")!.click();
    await waitFor(()=>document.querySelector("#experiment-tab-samples")?.getAttribute("aria-selected")==="true"&&provenanceText().includes("Seed 11"),"Provenance missing from raw samples tab");
    select().value="run_b";select().dispatchEvent(new Event("change",{bubbles:true}));
    await waitFor(()=>select().value==="run_b"&&findButton("Export samples CSV")?.disabled&&findButton("Export evidence ZIP")?.disabled&&findButton("Delete run")?.disabled,"Stale result remained actionable during selection");
    await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("Stored experiment unavailable")&&enabled("Refresh stored runs"),"Selection failure not displayed");
    check(!provenance()&&!card("vehicle_wait_average"),"Failed selection retained another run's provenance or chart");
    check(findButton("Export samples CSV")?.disabled&&findButton("Delete run")?.disabled,"Failed selection restored stale actions");
    experimentDetailFailure=false;experimentProfileFailure=true;findButton("Refresh stored runs")!.click();
    await waitFor(()=>enabled("Export samples CSV")&&select().value==="run_b"&&document.querySelector(".workspace-page")?.textContent?.includes("Signal profile unavailable"),"Stored result recovery blocked by missing profile");
    check(findButton("Run comparison")?.disabled,"Unverified profile allowed a new comparison");
    check(provenanceText().includes("Seed 22")&&provenanceText().includes("Sample interval 5 s")&&provenanceText().includes("Demand: Protected crosswalk slots")&&!provenanceText().includes("Seed 11"),"Protected run provenance was not bound to selected run");
    const details=provenance()!.querySelector("details")!;
    details.querySelector("summary")!.click();
    check(details.open&&details.textContent?.includes("0.05 s")&&details.textContent?.includes("legacy_camera_pixels_v1")&&details.textContent?.includes("Native demand matchedNo")&&details.textContent?.includes("a".repeat(64)),"Stored demand details mismatch");
    details.querySelector("summary")!.click();
    document.querySelector<HTMLButtonElement>("#experiment-tab-summary")!.click();
    await waitFor(()=>card("combined_throughput")?.textContent?.includes("Comparison unavailable")&&!card("combined_throughput")?.querySelector(".experiment-bar-fill"),"Missing comparison fabricated chart values");
    experimentProfileFailure=false;findButton("Refresh stored runs")!.click();
    await waitFor(()=>enabled("Run comparison"),"Profile recovery unavailable");
    const seedInput=document.querySelector<HTMLInputElement>('input[aria-label="Experiment seed"]')!;
    const seedSetter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value")!.set!;
    seedSetter.call(seedInput,"");seedInput.dispatchEvent(new Event("input",{bubbles:true}));
    await waitFor(()=>findButton("Run comparison")?.disabled,"Blank experiment seed allowed comparison");
    seedSetter.call(seedInput,"25025");seedInput.dispatchEvent(new Event("input",{bubbles:true}));
    await waitFor(()=>enabled("Run comparison"),"Valid seed did not recover");
    check(provenanceText().includes("Seed 22")&&!provenanceText().includes("Seed 25025"),"Next-run draft overwrote stored provenance");
    findButton("Run comparison")!.click();
    await waitFor(()=>experimentCreates===1&&select().value==="run_c"&&enabled("Export samples CSV")&&document.querySelector(".workspace-page")?.textContent?.includes("Experiment saved; the stored-run list could not be refreshed."),"Acknowledged experiment creation lost after list failure");
    confirmationChoice=true;findButton("Delete run")!.click();
    await waitFor(()=>experimentDeletes===1&&select().value===""&&document.querySelector(".workspace-page")?.textContent?.includes("Experiment deleted; the stored-run list could not be refreshed."),"Acknowledged experiment deletion lost");
    check(findButton("Delete run")?.disabled&&findButton("Export samples CSV")?.disabled&&findButton("Export evidence ZIP")?.disabled&&!provenance(),"Deleted experiment remained actionable or visible");
    experimentListFailure=false;findButton("Refresh stored runs")!.click();
    await waitFor(()=>enabled("Export samples CSV")&&select().value==="run_a","Stored experiment list recovery failed");
    findButton("Simulated demonstration")!.click();
    await waitFor(()=>enabled("Run synthetic demo"),"Demo workspace missing");
    findButton("Run synthetic demo")!.click();
    await waitFor(()=>demoRequests===1&&document.querySelector(".workspace-page")?.textContent?.includes("Synthetic demonstration unavailable"),"Demo failure not surfaced");
    check(!document.querySelector('a[download^="mesh-fake-demo"]'),"Failed demo exposed export");
    const demoSelect=document.querySelector<HTMLSelectElement>('select[aria-label="Demo scenario"]')!;
    demoSelect.value="missing_ack";demoSelect.dispatchEvent(new Event("change",{bubbles:true}));
    document.querySelector<HTMLInputElement>('input[aria-label="Authorize fake leases"]')!.click();
    await pause();
    demoFailure=false;findButton("Run synthetic demo")!.click();
    await waitFor(()=>demoRequests===2&&document.querySelector(".workspace-page")?.textContent?.includes("7/7 synthetic checks passed")&&document.querySelector(".workspace-page")?.textContent?.includes("fault stop"),"Demo result missing");
    const link=document.querySelector<HTMLAnchorElement>('a[download="mesh-fake-demo-missing_ack.json"]');
    check(link?.href.startsWith("blob:"),"Demo JSON export missing");
    check(!document.querySelector<HTMLInputElement>('input[aria-label="Authorize fake leases"]')!.checked,"Fake authorization was retained after the request");
    findButton("Back to legacy experiments")!.click();
    await waitFor(()=>enabled("Export samples CSV")&&select().value==="run_a","Demo changed stored experiment state");
    document.querySelector<HTMLButtonElement>("#experiment-tab-summary")!.click();
    await waitFor(()=>document.querySelector("#experiment-tab-summary")?.getAttribute("aria-selected")==="true"&&provenanceText().includes("Seed 11"),"Stored provenance did not recover");
    check(document.documentElement.scrollWidth<=innerWidth+1,"Experiment provenance caused page overflow");
    check(value("vehicle_wait_average","adaptive")==="2 s"&&bar("vehicle_wait_average","adaptive")==="50%"&&value("combined_throughput","adaptive")==="4 /min","Stored comparison chart did not recover");
  }
  if(page==="models"){
    const ready=()=>{const button=findButton("Refresh");return Boolean(button&&!button.disabled);};
    await waitFor(()=>ready()&&document.querySelector(".model-list-grid")?.textContent?.includes("fixture_model"),"Initial registry not ready");
    const search=document.querySelector<HTMLInputElement>("input[type=search]")!;
    const setter=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value")!.set!;
    setter.call(search,"not_present");search.dispatchEvent(new Event("input",{bubbles:true}));
    await waitFor(()=>document.querySelector(".workspace-page")?.textContent?.includes("No matching models."),"Model filtering");
    setter.call(search,"");search.dispatchEvent(new Event("input",{bubbles:true}));
    await waitFor(()=>document.querySelector(".model-list-grid")?.textContent?.includes("fixture_model"),"Filter restoration");
    const beforeLoad=modelRegistryReads;
    failModelRefreshAfterLoad=true;
    await waitFor(()=>{const button=findButton("Load model");if(!button||button.disabled)return false;flushSync(()=>button.click());return true;},"Load model button not actionable");
    await waitFor(()=>modelRegistryReads>beforeLoad&&ready()&&activeModel&&document.querySelector(".workspace-page")?.textContent?.includes("Loaded model fixture_model.")&&
      document.querySelector(".workspace-page")?.textContent?.includes("Model registry unavailable or loading."),"Model activation acknowledgment lost during registry failure");
    check(document.querySelector(".inference-status-list")?.textContent?.includes("fixture_model"),"Independent active inference status withdrawn");
    const beforeFailedRefresh=modelRegistryReads;
    modelFailure=true;
    await waitFor(()=>{const button=findButton("Refresh");if(!button||button.disabled)return false;flushSync(()=>button.click());return true;},"Failed refresh button not actionable");
    await waitFor(()=>modelRegistryReads>beforeFailedRefresh&&ready()&&document.querySelector(".error-message")?.textContent?.includes("Model registry unavailable"),"New failed registry refresh did not finish");
    check(document.querySelector(".workspace-page")?.textContent?.includes("Model registry unavailable or loading.")&&!document.querySelector(".workspace-page")?.textContent?.includes("No trained models were found"),"Registry error rendered as empty");
    const beforeRecovery=modelRegistryReads;
    modelFailure=false;
    await waitFor(()=>{const button=findButton("Refresh");if(!button||button.disabled)return false;flushSync(()=>button.click());return true;},"Recovery refresh button not actionable");
    await waitFor(()=>modelRegistryReads>beforeRecovery&&ready()&&document.querySelector(".model-list-grid")?.textContent?.includes("fixture_model")&&
      document.querySelector(".model-list-grid")?.textContent?.includes("active"),"Model recovery");
  }
  result.textContent="MESH_WORKSPACE_PASS · synthetic API fixture";
}
void main().catch(error=>{result.textContent="MESH_WORKSPACE_FAIL: "+String(error);});

// Exercise the production asynchronous dialog instead of stubbing window.confirm.
let confirmationChoice: boolean | null = null;
new MutationObserver(() => {
  const dialog = document.querySelector<HTMLDialogElement>('.mesh-dialog[open]');
  if (dialog && confirmationChoice !== null) dialog.querySelectorAll<HTMLButtonElement>('footer button')[confirmationChoice ? 1 : 0]?.click();
}).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['open'] });
