import { API_BASE, fetchCameraStatusStrict } from "../api";
import { requestJsonStrict } from "./apiClient";
import type { CameraStatus } from "../types";

export type RemoteFrameSize = "QQVGA" | "HQVGA" | "QVGA" | "CIF" | "VGA" | "SVGA" | "XGA" | "SXGA" | "UXGA";

export type RemoteCameraSettings = {
  frame_size: RemoteFrameSize;
  jpeg_quality: number;
  brightness: number;
  contrast: number;
  saturation: number;
  special_effect: number;
  awb: boolean;
  awb_gain: boolean;
  wb_mode: number;
  aec: boolean;
  aec2: boolean;
  ae_level: number;
  aec_value: number;
  agc: boolean;
  agc_gain: number;
  gainceiling: number;
  bpc: boolean;
  wpc: boolean;
  raw_gma: boolean;
  lenc: boolean;
  hmirror: boolean;
  vflip: boolean;
  dcw: boolean;
  colorbar: boolean;
};

export const DEFAULT_REMOTE_CAMERA_SETTINGS: RemoteCameraSettings = {
  frame_size: "QVGA",
  jpeg_quality: 24,
  brightness: 0,
  contrast: 0,
  saturation: 0,
  special_effect: 0,
  awb: true,
  awb_gain: true,
  wb_mode: 0,
  aec: true,
  aec2: false,
  ae_level: 0,
  aec_value: 300,
  agc: true,
  agc_gain: 0,
  gainceiling: 0,
  bpc: false,
  wpc: true,
  raw_gma: true,
  lenc: true,
  hmirror: false,
  vflip: false,
  dcw: true,
  colorbar: false,
};


export type CameraDeviceCapability = {
  direction: "input" | "output";
  support: "implemented" | "simulation-only" | "unavailable";
  available: boolean;
};

export type CameraDeviceHealth = {
  state: "not_connected" | "unreachable" | "connected" | "reconnecting" |
    "waiting_for_frame" | "streaming" | "stale" | "paused" | "error" |
    "simulated" | "idle";
  control_connected: boolean | null;
  reachable: boolean | null;
  streaming: boolean;
  transport_connected: boolean;
  frame_fresh: boolean;
  frame_age_ms: number | null;
  last_error: string | null;
};

export type CameraDeviceContract = {
  schema_version: 1;
  source_id: string;
  device_type: "esp32_camera" | "simulation_camera";
  control_owner: "pc_studio";
  capabilities: {
    camera_input: CameraDeviceCapability;
    lighting_output: CameraDeviceCapability;
    speaker_output: CameraDeviceCapability;
  };
  health: CameraDeviceHealth;
  physical_output_allowed: false;
};

export type RemoteCameraProfile = {
  source_id: string;
  kind: "esp32" | "simulation";
  device_contract?: CameraDeviceContract;
  host: string;
  target_fps: number;
  settings: RemoteCameraSettings;
  last_used_ms: number;
  selected: boolean;
  connected: boolean;
  device_reachable: boolean;
  streaming: boolean;
  stream_connected: boolean;
  paused_for_simulation: boolean;
  measured_fps: number;
  last_success_at_ms: number | null;
  frame_age_ms?: number | null;
  frame_stale?: boolean;
  last_frame_interval_ms?: number | null;
  source_sequence_gaps?: number;
  repeated_source_frames?: number;
  source_sequence_resets?: number;
  stream_reconnects?: number;
  session_recoveries?: number;
  last_error: string | null;
};

export type RemoteCameraStatus = {
  active_source_id: string | null;
  device_contract?: CameraDeviceContract | null;
  camera_count: number;
  cameras: RemoteCameraProfile[];
  registry_warning: string | null;
  multi_camera: boolean;
  max_saved_cameras: number;
  configured: boolean;
  device_reachable: boolean;
  worker_running: boolean;
  streaming: boolean;
  stream_connected: boolean;
  paused_for_simulation: boolean;
  transport: "idle" | "tcp_jpeg";
  stream_protocol: "aitl-tcp-jpeg-v1" | null;
  host: string | null;
  source_id: string | null;
  status_url: string | null;
  capture_url: string | null;
  stream_url: string | null;
  target_fps: number;
  fetch_interval_ms: number;
  measured_fps: number;
  frame_age_ms?: number | null;
  frame_stale?: boolean;
  repeated_source_frames?: number;
  source_sequence_resets?: number;
  last_frame_interval_ms: number | null;
  stream_reconnects: number;
  session_recoveries: number;
  consecutive_failures: number;
  reconnect_backoff_ms: number;
  stream_bytes_received: number;
  dropped_stale_frames: number;
  source_sequence_gaps: number;
  last_remote_sequence: number | null;
  last_source_uptime_ms: number | null;
  connected_at_ms: number | null;
  stream_started_at_ms: number | null;
  last_stream_connected_at_ms: number | null;
  last_recovery_at_ms: number | null;
  last_probe_at_ms: number | null;
  last_attempt_at_ms: number | null;
  last_success_at_ms: number | null;
  last_http_status: number | null;
  last_frame_number: number | null;
  last_frame_bytes: number;
  successful_fetches: number;
  failed_fetches: number;
  last_error: string | null;
  settings: RemoteCameraSettings | null;
  device: Record<string, unknown>;
  control_sequence: string[];
  prototype_only: boolean;
};

export function liveCameraMjpegUrl(): string {
  return `${API_BASE}/api/camera/live.mjpeg`;
}

export type SimulationObservation = {epoch:string;generation:number;tick:number;source_id:string;view_id:string;frame_number:number;received_at_ms:number;coordinate_space:string;layout_id:string;width:number;height:number;provenance:string;tick_kind:string;observation_kind:"synthetic_ground_truth";detector_observation:false;authoritative:false;detector_input_eligible:boolean;physical_output_allowed:false};

export type SimulationScene = {
  simulation_engine?: "legacy" | "protected";
  observation?: SimulationObservation;
  view_agents?: Array<{id:string;kind:"vehicle"|"pedestrian";x:number;y:number}>;
  source_id: string;
  frame_number: number;
  received_at_ms: number;
  width: number;
  height: number;
  simulation_time_seconds: number;
  paused: boolean;
  density: "light" | "normal" | "busy";
  signal: {
    phase: string;
    vehicle_go: boolean;
    pedestrian_walk: boolean;
    seconds_remaining: number;
    applied_phase?: string;
  };
  vehicles: Array<{
    id: string;
    visit?: number;
    x: number;
    y: number;
    width: number;
    direction: number;
    vehicle_type: string;
    color: string;
  }>;
  pedestrians: Array<{
    id: string;
    visit?: number;
    x: number;
    y: number;
    direction: number;
    color: string;
  }>;
};

export async function fetchSimulationScene(sourceId: string, signal?: AbortSignal): Promise<SimulationScene> {
  return requestJsonStrict<SimulationScene>(`${API_BASE}/api/camera/simulation/scene?source_id=${encodeURIComponent(sourceId)}`, { signal });
}

export async function fetchRemoteCameraStatus(signal?: AbortSignal): Promise<RemoteCameraStatus> {
  return requestJsonStrict<RemoteCameraStatus>(`${API_BASE}/api/camera/remote/status`,{signal});
}

export async function saveRemoteCamera(input: {
  host: string;
  source_id: string;
  target_fps: number;
  settings: RemoteCameraSettings;
}): Promise<RemoteCameraStatus> {
  return requestJsonStrict<RemoteCameraStatus>(`${API_BASE}/api/camera/remote/cameras`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
}

export async function saveSimulationCamera(pair: 1 | 2 = 1): Promise<RemoteCameraStatus> {
  return requestJsonStrict<RemoteCameraStatus>(`${API_BASE}/api/camera/remote/simulation?pair=${pair}`, { method: "POST" });
}

export async function selectRemoteCamera(source_id: string): Promise<RemoteCameraStatus> {
  return requestJsonStrict<RemoteCameraStatus>(`${API_BASE}/api/camera/remote/select`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source_id }),
  });
}

export async function deleteRemoteCamera(source_id: string): Promise<RemoteCameraStatus> {
  return requestJsonStrict<RemoteCameraStatus>(`${API_BASE}/api/camera/remote/cameras/${encodeURIComponent(source_id)}`, {
    method: "DELETE",
  });
}

export async function connectRemoteCamera(input: {
  host: string;
  source_id: string;
}): Promise<RemoteCameraStatus> {
  return requestJsonStrict<RemoteCameraStatus>(`${API_BASE}/api/camera/remote/connect`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
}

export async function startRemoteCamera(input: {
  target_fps: number;
  settings: RemoteCameraSettings;
}): Promise<RemoteCameraStatus> {
  return requestJsonStrict<RemoteCameraStatus>(`${API_BASE}/api/camera/remote/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
}

export async function stopRemoteCamera(): Promise<RemoteCameraStatus> {
  return requestJsonStrict<RemoteCameraStatus>(`${API_BASE}/api/camera/remote/stop`, { method: "POST" });
}

export async function disconnectRemoteCamera(): Promise<RemoteCameraStatus> {
  return requestJsonStrict<RemoteCameraStatus>(`${API_BASE}/api/camera/remote/disconnect`, { method: "POST" });
}

export async function refreshCameraAfterRemoteChange(): Promise<CameraStatus> {
  return fetchCameraStatusStrict();
}

export type NativeProjectionScene = {
  schema_version: 1;
  provenance: "synthetic_sumo_projection" | "synthetic_finite_reference_projection";
  generation: number;
  seed: number;
  tick: number;
  time_s: number;
  pixels_per_m?: number;
  coordinate_space?: "native_projection_v1";
  layout_id?: string;
  legacy_editor_compatible?: false;
  paused?: boolean;
  received_at_ms?: number;
  signal?: {phase:string;vehicle_go:boolean;pedestrian_walk:boolean;applied_permission:string;applied_vehicle_go?:boolean;applied_pedestrian_walk?:boolean}|null;
  width: 1280;
  height: 720;
  legacy_preview_layout_id?:string;
  legacy_preview_crossing?:[number,number][];
  lanes: Array<{id: string; kind: "road" | "walk" | "crossing"; points: [number, number][]; width_px: number;surface?:"polygon"}>;
  agents: Array<{id: string; kind: "vehicle" | "pedestrian"; x: number; y: number; road_id: string; speed_m_s: number;
    slot_id?:string;visit?:number;vehicle_type?:"car"|"suv"|"van"|"bus";length_m?:number;width_m?:number;eastbound?:boolean}>;
};
export type NativeProjectionResponse = {
  status: "disabled" | "idle" | "starting" | "running" | "busy" | "unavailable";
  provenance: "synthetic_sumo_projection" | "synthetic_finite_reference_projection";
  generation?: number;
  reason?: string | null;
  snapshot: NativeProjectionScene | null;
};
export function fetchNativeProjection(signal: AbortSignal): Promise<NativeProjectionResponse> {
  return requestJsonStrict<NativeProjectionResponse>(
    `${API_BASE}/api/camera/simulation/native-projection?format=scene`, { signal, cache: "no-store" },
  );
}

export type NativeEvaluationState = NativeProjectionResponse & {epoch:string;generation:number;mode:"fixed"|"adaptive"|null;density:"light"|"normal"|"busy"|null;max_ticks:number;geometry?:"standard"|"compact"|"elongated"|"midblock"|"midblock_compact"|"midblock_wide"|null;native_only:boolean;profile?:string|null;engine?:"native"|"reference"|null;evaluation_only?:true;camera_owned?:boolean;available_engines?:Array<"native"|"reference">;physical_output_allowed:false};
const nativeEvaluationBase = `${API_BASE}/api/camera/simulation/native-evaluation`;
export function fetchNativeEvaluation(signal:AbortSignal):Promise<NativeEvaluationState>{
  return requestJsonStrict<NativeEvaluationState>(nativeEvaluationBase,{signal,cache:"no-store"});
}
export function nativeEvaluationCommand(action:"start"|"step"|"pause"|"stop",body:Record<string,unknown>,signal:AbortSignal):Promise<NativeEvaluationState>{
  return requestJsonStrict<NativeEvaluationState>(`${nativeEvaluationBase}/${action}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body),signal});
}
export function renewNativeCamera(state:NativeEvaluationState,camera_owner:string,signal:AbortSignal){
  return requestJsonStrict<{epoch:string;generation:number;camera_owned:true}>(`${nativeEvaluationBase}/camera-heartbeat`,{
    method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({epoch:state.epoch,generation:state.generation,camera_owner}),signal});
}
export function releaseNativeCamera(epoch:string,generation:number,camera_owner:string){
  // Best-effort cleanup on navigation. Server lease expiry also handles
  // closed tabs, lost connections and a start whose response never arrived.
  return fetch(`${nativeEvaluationBase}/camera-release`,{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({epoch,generation,camera_owner}),keepalive:true}).catch(()=>undefined);
}
export function nativeEvaluationCaptureUrl(state:NativeEvaluationState){
  return `${nativeEvaluationBase}/capture?${new URLSearchParams({epoch:state.epoch,generation:String(state.generation),tick:String(state.snapshot?.tick??-1)})}`;
}


function evaluationQuery(state:NativeEvaluationState){
  return new URLSearchParams({epoch:state.epoch,generation:String(state.generation),tick:String(state.snapshot?.tick??-1)});
}
export function nativeEvaluationFrameUrl(state:NativeEvaluationState,sourceId:string){
  const params=evaluationQuery(state);params.set("source_id",sourceId);
  // New shared exact publication path; no implicit selection or fallback to legacy.
  if(state.snapshot?.layout_id){
    params.set("engine",state.engine??"native");params.set("layout_id",state.snapshot.layout_id);
    return `${API_BASE}/api/camera/simulation/observation/frame?${params}`;
  }
  return `${nativeEvaluationBase}/frame?${params}`;
}
export async function fetchExactNativeFrame(state:NativeEvaluationState,sourceId:string,signal:AbortSignal):Promise<Blob>{
  const snapshot=state.snapshot;
  if(!snapshot?.layout_id||snapshot.coordinate_space!=="native_projection_v1"||state.status!=="running"||!Number.isSafeInteger(snapshot.received_at_ms))
    throw new Error("Native frame coordinate contract unavailable");
  const engine=state.engine??"native";
  const response=await fetch(nativeEvaluationFrameUrl(state,sourceId),{signal,cache:"no-store"});
  const expected:Record<string,string>={
    "X-Camera-Source":`${engine==="reference"?"reference_eval":"native_eval"}_g${state.generation}_${sourceId}`,
    "X-Frame-Number":String(snapshot.tick),
    "X-Received-At-Ms":String(snapshot.received_at_ms),
    "X-Observation-Origin":state.provenance,
    "X-Simulation-Engine":engine,
    "X-Layout-ID":snapshot.layout_id,
    "X-Observation-Epoch":state.epoch,
    "X-Observation-Generation":String(state.generation),
    "X-Detector-Input-Eligible":"false",
    "X-Observation-Kind":"synthetic_ground_truth",
    "X-Coordinate-Space":"native_projection_v1"
  };
  if(!response.ok||!response.headers.get("content-type")?.startsWith("image/png")||
      Object.entries(expected).some(([name,value])=>response.headers.get(name)!==value))
    throw new Error("Retired or inconsistent native camera frame");
  const blob=await response.blob();
  if(!blob.size)throw new Error("Empty native camera frame");
  return blob;
}

export function nativeEvaluationExportUrl(state:NativeEvaluationState){
  return `${nativeEvaluationBase}/export?${evaluationQuery(state)}`;
}
export async function runNativeComparison(state:NativeEvaluationState,density:string,signal:AbortSignal,seed=42,duration=500,profile?:string,geometry="standard",engine:"native"|"reference"="native"):Promise<Blob>{
  const response=await fetch(`${API_BASE}/api/traffic/native-experiments`,{
    method:"POST",headers:{"Content-Type":"application/json"},signal,
    body:JSON.stringify({epoch:state.epoch,generation:state.generation,density,seed,duration_seconds:duration,profile:profile||null,geometry,engine}),
  });
  if(!response.ok||!response.headers.get("content-type")?.includes("application/zip"))
    throw new Error("Native comparison rejected or unavailable");
  return response.blob();
}

export type NativeRegionProfile={schema_version:1;coordinate_space:"native_projection_v1";layout_id:string;canonical_polygon:[number,number][];count_basis:"observed_agent_anchor";detector_input_eligible:false};
export type NativeRegionResult={counts:{vehicle:number;pedestrian:number};agent_ids:string[];epoch:string;generation:number;tick:number;source_id:string;layout_id:string;persisted:false;views?:Record<string,{polygon:[number,number][];counts:{vehicle:number;pedestrian:number};agent_ids:string[]}>;canonical_polygon?:[number,number][];count_basis?:string;region_profile?:NativeRegionProfile};
export function evaluateNativeRegion(state:NativeEvaluationState,sourceId:string,polygon:[number,number][],signal:AbortSignal,allViews=false):Promise<NativeRegionResult>{
  const snapshot=state.snapshot;
  if(snapshot?.coordinate_space!=="native_projection_v1"||!snapshot.layout_id)return Promise.reject(new Error("Native coordinate contract unavailable"));
  return requestJsonStrict<NativeRegionResult>(`${nativeEvaluationBase}/region${allViews?"/views":""}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({epoch:state.epoch,generation:state.generation,tick:snapshot.tick,source_id:sourceId,coordinate_space:snapshot.coordinate_space,layout_id:snapshot.layout_id,polygon}),signal});
}

export function evaluateNativeRegionProfile(state:NativeEvaluationState,sourceId:string,profile:unknown,signal:AbortSignal):Promise<NativeRegionResult>{
  const snapshot=state.snapshot;
  if(!snapshot?.layout_id)return Promise.reject(new Error("Native coordinate contract unavailable"));
  return requestJsonStrict<NativeRegionResult>(`${nativeEvaluationBase}/region/profile`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({epoch:state.epoch,generation:state.generation,tick:snapshot.tick,source_id:sourceId,profile}),signal});
}


export function previewLegacyCrossing(state:NativeEvaluationState,sourceId:string,signal:AbortSignal){
  const snapshot=state.snapshot;
  if(!snapshot?.layout_id||!snapshot.legacy_preview_layout_id||snapshot.legacy_preview_crossing?.length!==4)
    return Promise.reject(new Error("Qualified legacy crossing preview unavailable"));
  const polygon=snapshot.legacy_preview_crossing.map(([x,y])=>[
    sourceId==="simulation_camera_c"||sourceId==="simulation_camera_d"?1279-x:x,
    sourceId==="simulation_camera_b"||sourceId==="simulation_camera_d"?719-y:y
  ]);
  return requestJsonStrict<{mapping:{calibrated:false;persisted:false};evaluation:NativeRegionResult;production_coordinate_parity:false}>(
    `${nativeEvaluationBase}/region/legacy-preview`,{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({epoch:state.epoch,generation:state.generation,tick:snapshot.tick,source_id:sourceId,
        legacy_layout_id:snapshot.legacy_preview_layout_id,layout_id:snapshot.layout_id,polygon}),signal});
}

export type NativeControlScore = { truth_count: number; prediction_count: number; matched: number; precision: number | null; recall: number | null };
export type NativeControlReport = {
  schema_version: 1; method: "exact_palette_components_not_trained_model";
  epoch: string; generation: number; tick: number; layout_id: string; provenance: string;
  physical_output_allowed: false; formal_holdout_used: false; production_detector_validated: false;
  migration_authorized: false; iou_threshold: number; evaluation_ms: number;
  views: Record<string, {score: {by_kind: Record<"vehicle"|"pedestrian", NativeControlScore>}; palette_prediction_ms: number}>;
  limitations: string;
};
export async function evaluateNativeControl(state: NativeEvaluationState, signal: AbortSignal): Promise<NativeControlReport> {
  const snapshot=state.snapshot;
  if (!snapshot || state.status!=="running" || !snapshot.layout_id || snapshot.coordinate_space!=="native_projection_v1") throw new Error("Exact synthetic snapshot unavailable.");
  const report=await requestJsonStrict<NativeControlReport>(`${nativeEvaluationBase}/detector-control?${evaluationQuery(state)}`,{signal,cache:"no-store"});
  if (!report || report.schema_version!==1 || report.method!=="exact_palette_components_not_trained_model" ||
      report.epoch!==state.epoch || report.generation!==state.generation || report.tick!==snapshot.tick || report.layout_id!==snapshot.layout_id ||
      report.provenance!==snapshot.provenance || report.physical_output_allowed!==false || report.formal_holdout_used!==false ||
      report.production_detector_validated!==false || report.migration_authorized!==false || report.iou_threshold!==.5 ||
      !Number.isFinite(report.evaluation_ms) || report.evaluation_ms<0 ||
      Object.keys(report.views??{}).length!==4 ||
      ["simulation_camera","simulation_camera_b","simulation_camera_c","simulation_camera_d"].some(id=>{
        const view=report.views?.[id];
        return !view || !Number.isFinite(view.palette_prediction_ms) || view.palette_prediction_ms<0 ||
          (["vehicle","pedestrian"] as const).some(kind=>{
            const score=view.score?.by_kind?.[kind];
            if(!score || ![score.truth_count,score.prediction_count,score.matched].every(n=>Number.isSafeInteger(n)&&n>=0) ||
              score.matched>Math.min(score.truth_count,score.prediction_count))return true;
            return (score.prediction_count ? typeof score.precision!=="number" || !Number.isFinite(score.precision) || Math.abs(score.precision-score.matched/score.prediction_count)>1e-6 : score.precision!==null) ||
              (score.truth_count ? typeof score.recall!=="number" || !Number.isFinite(score.recall) || Math.abs(score.recall-score.matched/score.truth_count)>1e-6 : score.recall!==null);
          });
      })) throw new Error("Synthetic control report identity or metrics mismatch.");
  return report;
}
