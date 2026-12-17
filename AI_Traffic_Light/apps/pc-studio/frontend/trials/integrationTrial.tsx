import { createRoot } from "react-dom/client";
import { DashboardPage } from "../src/pages/DashboardPage";
import { AppStatusBar } from "../src/components/AppStatusBar";
import { AppShell } from "../src/layout/AppShell";
import { visibleSections } from "../src/constants/appNavigation";
import { LAYERS, WORKSPACES, workspaceForPage } from "../src/constants/workspaces";
import { flushSync } from "react-dom";
import { SimulationCamera3D } from "../src/components/SimulationCamera3D";
import { NativeProjectionView } from "../src/components/NativeProjectionView";
import { NativeSimulationWorkspace } from "../src/pages/NativeSimulationWorkspace";
import { fetchExactNativeFrame, type NativeEvaluationState, type SimulationScene } from "../src/lib/remoteCameraApi";
import type { Zone, Detection, CameraStatus } from "../src/types";
import {pointInRegion,regionClassCounts} from "../src/lib/regionCounts";

const host = document.getElementById("root")!;
const result = document.getElementById("result")!;
const root = createRoot(host);
const zones: Zone[] = [{ id: "z1", type: "crossing", label: "Crossing", polygon: [[520,179],[760,179],[760,625],[520,625]] }];
const sample: SimulationScene = {source_id:"simulation_camera",frame_number:1,received_at_ms:0,width:1280,height:720,simulation_time_seconds:0,paused:true,density:"normal",signal:{phase:"vehicle_green",vehicle_go:true,pedestrian_walk:false,seconds_remaining:12},vehicles:[{id:"v1",x:200,y:265,width:140,direction:1,vehicle_type:"car",color:"#e87842"}],pedestrians:[{id:"p1",x:620,y:126,direction:1,color:"#49a8ce"}]};
let generation = 1;
let nativeTick = 1;
let nativeStatus = "running";
let nativeCalls = 0;
let evalGeneration=0,evalTick=0,evalRunning=false,evalPaused=false,evalCalls=0,evalSeed=42;
let missingAppliedSignal=false;
let wrongFrameHeader=false, wrongControlIdentity=false;
let controlCalls=0;
let cameraOwner:string|null=null,releaseCalls=0;
const layoutId="b".repeat(64);
const legacyLayoutId="c".repeat(64);
let previewCalls=0;
const originalFetch = window.fetch;
window.fetch = async (input,init) => {
  const url = new URL(typeof input === "string" ? input : input instanceof URL ? input.href : input.url, location.href);
  if(url.pathname==="/api/camera/simulation/observation/frame"){
    const sid=url.searchParams.get("source_id");
    if(url.searchParams.get("engine")!=="native"||url.searchParams.get("layout_id")!==layoutId)throw Error("Unqualified native frame read");
    return new Response(Uint8Array.from([137,80,78,71,13,10,26,10]),{headers:{"Content-Type":"image/png","X-Camera-Source":`native_eval_g${evalGeneration}_${sid}`,
      "X-Frame-Number":String(wrongFrameHeader?evalTick-1:evalTick),"X-Received-At-Ms":"123","X-Observation-Origin":"synthetic_sumo_projection",
      "X-Simulation-Engine":"native","X-Layout-ID":layoutId,"X-Observation-Epoch":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","X-Observation-Generation":String(evalGeneration),"X-Detector-Input-Eligible":"false","X-Observation-Kind":"synthetic_ground_truth","X-Coordinate-Space":"native_projection_v1"}});
  }
  if(url.pathname.startsWith("/api/camera/simulation/native-evaluation")){
    evalCalls++;
    const command=url.pathname.split("/").pop();
    if(command==="detector-control"){
      check(evalRunning&&evalPaused&&!cameraOwner&&url.searchParams.get("epoch")==="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"&&
        Number(url.searchParams.get("generation"))===evalGeneration&&Number(url.searchParams.get("tick"))===evalTick,"Control request lost snapshot identity");
      controlCalls++;
      const views=Object.fromEntries(["simulation_camera","simulation_camera_b","simulation_camera_c","simulation_camera_d"].map(id=>[id,{
        score:{by_kind:{vehicle:{truth_count:0,prediction_count:0,matched:0,precision:null,recall:null},
          pedestrian:{truth_count:1,prediction_count:1,matched:1,precision:1,recall:1}}},palette_prediction_ms:2}]));
      return new Response(JSON.stringify({ok:true,data:{schema_version:1,method:"exact_palette_components_not_trained_model",
        epoch:"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",generation:evalGeneration,tick:evalTick+(wrongControlIdentity?1:0),layout_id:layoutId,
        provenance:"synthetic_sumo_projection",physical_output_allowed:false,formal_holdout_used:false,
        production_detector_validated:false,migration_authorized:false,iou_threshold:.5,evaluation_ms:10,views,limitations:"Synthetic fixture only"}}),
        {headers:{"Content-Type":"application/json"}});
    }
    if(init?.method==="POST"){
      const body=JSON.parse(String(init.body));
      if(command==="camera-release"){
        check(body.camera_owner===cameraOwner,"Wrong camera release owner");releaseCalls++;cameraOwner=null;evalRunning=false;evalGeneration++;
        return new Response(JSON.stringify({ok:true,data:{released:true}}),{headers:{"Content-Type":"application/json"}});
      }
      if(body.generation!==evalGeneration||body.epoch!=="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")throw Error("Wrong evaluation identity");
      if(cameraOwner&&["start","step","pause","stop","camera-heartbeat"].includes(command??"")&&body.camera_owner!==cameraOwner)throw Error("Wrong camera owner");
      if(command==="camera-heartbeat")return new Response(JSON.stringify({ok:true,data:{epoch:body.epoch,generation:evalGeneration,camera_owned:true}}),{headers:{"Content-Type":"application/json"}});
      if(command==="legacy-preview"){
        check(body.legacy_layout_id===legacyLayoutId&&body.layout_id===layoutId&&body.tick===evalTick,"Legacy preview identity mismatch");
        check(body.polygon.length===4,"Legacy rectangle missing");previewCalls++;
        const polygon=[[300,200],[400,200],[400,300],[300,300]];
        return new Response(JSON.stringify({ok:true,data:{mapping:{calibrated:false,persisted:false},production_coordinate_parity:false,evaluation:{counts:{vehicle:0,pedestrian:1},agent_ids:["p0"],epoch:body.epoch,generation:evalGeneration,tick:evalTick,source_id:body.source_id,layout_id:layoutId,persisted:false,views:{[body.source_id]:{polygon}}}}}),{headers:{"Content-Type":"application/json"}});
      }
      if(command==="region"||command==="views"){
        if(body.layout_id!==layoutId||body.coordinate_space!=="native_projection_v1"||body.tick!==evalTick||body.polygon.length!==4)throw Error("Wrong region identity");
        return new Response(JSON.stringify({ok:true,data:{counts:{vehicle:0,pedestrian:1},agent_ids:["p0"],epoch:body.epoch,generation:evalGeneration,tick:evalTick,source_id:body.source_id,layout_id:layoutId,persisted:false,views:{"simulation_camera":{},"simulation_camera_b":{},"simulation_camera_c":{},"simulation_camera_d":{}}}}),{headers:{"Content-Type":"application/json"}});
      }
      if(command==="start"){evalGeneration++;evalTick=0;evalRunning=true;evalPaused=false;evalSeed=body.seed;cameraOwner=body.camera_owner??null;}
      if(command==="step"){if(evalPaused||body.tick!==evalTick)throw Error("Wrong step");evalTick+=body.steps;}
      if(command==="pause"){evalPaused=body.paused;}
      if(command==="stop"){evalGeneration++;evalRunning=false;cameraOwner=null;}
    }
    return new Response(JSON.stringify({ok:true,data:{status:evalRunning?"running":"idle",provenance:"synthetic_sumo_projection",epoch:"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",generation:evalGeneration,mode:"fixed",density:"normal",geometry:"standard",profile:"default",max_ticks:2500,native_only:true,engine:evalRunning?"native":null,camera_owned:cameraOwner!==null,physical_output_allowed:false,
      snapshot:evalRunning?{schema_version:1,provenance:"synthetic_sumo_projection",generation:evalGeneration,seed:evalSeed,tick:evalTick,time_s:evalTick/5,width:1280,height:720,paused:evalPaused,signal:{phase:evalTick<25?"vehicle_green":"pedestrian_walk",vehicle_go:evalTick<25,pedestrian_walk:evalTick>=25,applied_permission:evalTick<25?"vehicle":"none",applied_vehicle_go:missingAppliedSignal?undefined:evalTick<25,applied_pedestrian_walk:false},pixels_per_m:3.2,coordinate_space:"native_projection_v1",layout_id:layoutId,legacy_editor_compatible:false,legacy_preview_layout_id:legacyLayoutId,legacy_preview_crossing:[[520,179],[760,179],[760,625],[520,625]],lanes:[{id:"eval-road",kind:"road",points:[[20,100],[1000,100]],width_px:12}],agents:[{id:"sumo:pedestrian:p0",kind:"pedestrian",x:100+evalTick,y:100,road_id:"WC",speed_m_s:.65}]}:null}}),{headers:{"Content-Type":"application/json"}});
  }
  if (url.pathname === "/api/camera/simulation/native-projection") {
    nativeCalls++;
    if (url.searchParams.get("format") !== "scene") throw new Error("Unexpected native format");
    return new Response(JSON.stringify({ok:true,data:{status:nativeStatus,provenance:"synthetic_sumo_projection",generation,
      snapshot:nativeStatus==="running"?{schema_version:1,provenance:"synthetic_sumo_projection",generation,tick:nativeTick,
        time_s:nativeTick/5,width:1280,height:720,lanes:[{id:"native-road",kind:"road",points:[[20,100],[1000,100]],width_px:12}],
        agents:[{id:"sumo:vehicle:v1",kind:"vehicle",x:100+nativeTick,y:100,road_id:"WC",speed_m_s:2}]}:null}}),
      {headers:{"Content-Type":"application/json"}});
  }
  if (url.pathname !== "/api/camera/simulation/scene") throw new Error("Unexpected trial request: " + url.pathname);
  return new Response(JSON.stringify({ok:true,data:{...sample,source_id:url.searchParams.get("source_id")}}),{headers:{"Content-Type":"application/json"}});
};
const check = (condition:unknown,message:string) => { if(!condition) throw new Error(message); };
const wait = async (predicate:()=>boolean,message:string) => {
  for(let i=0;i<100;i++){if(predicate())return;await new Promise(resolve=>setTimeout(resolve,20));}
  throw new Error(message);
};
const mode = () => host.querySelector("[data-renderer]")?.getAttribute("data-renderer");
const canvas = () => host.querySelector("canvas");
const button = (label:string) => Array.from(host.querySelectorAll("button")).find(b=>b.textContent===label);
const mount = (sourceId="simulation_camera",editing=false,overlay=false) =>
  flushSync(()=>root.render(<SimulationCamera3D sourceId={sourceId} editing={editing} zones={overlay?zones:[]} />));
async function run(){
  try{
    const all = visibleSections(true).flatMap(section => section.pages.map(page => page.id));
    check(visibleSections(true).length===6&&new Set(all).size===16&&all.length===16,"Workspace route coverage");
    check(!visibleSections(false).some(section=>section.pages.some(page=>page.id==="simulation_lab")),"Simulation gate lost");
    check(LAYERS.length===3 && LAYERS.every(layer=>layer.workspaces.length===4) && WORKSPACES.length===12 && WORKSPACES.every(w=>w.pages.includes(w.first)), "Three-layer workspace coverage");
    check(all.every(page=>WORKSPACES.some(w=>w.pages.includes(page))), "Legacy routes lost during migration");
    let selected = "";
    flushSync(()=>root.render(<AppShell activePage="dashboard" workspace="network" onWorkspaceChange={id=>{selected=WORKSPACES.find(w=>w.id===id)!.first;}} apiState={{status:"fallback",message:"fixture"}} cameraStatus={null} onPageChange={page=>{selected=page;}} showSimulationTools={false} onSimulationToolsToggle={()=>{}}><p>Workspace body</p></AppShell>));
    check(host.querySelector("main")?.id==="workspace-content"&&Boolean(host.querySelector("a[href=\"#workspace-content\"]")),"Workspace landmark missing");
    check(host.querySelector(".mesh-rail button[aria-current=page]")?.textContent==="Network" && host.querySelector(".mesh-tool-nav button[aria-current=page]")?.textContent==="Dashboard","Active workspace or page missing");
    check(host.textContent?.includes("Source unknown")&&!host.textContent?.includes("Simulation Experiments"),"Fallback or simulation navigation incorrect");
    host.querySelector<HTMLButtonElement>('.mesh-layers button:not([aria-current])')?.click();check(selected==="junction_network","Configuration layer navigation failed");
    flushSync(()=>root.render(<AppShell activePage="camera_settings" workspace={workspaceForPage("camera_settings").id} onWorkspaceChange={id=>{selected=WORKSPACES.find(w=>w.id===id)!.first;}} apiState={{status:"fallback",message:"fixture"}} cameraStatus={null} onPageChange={page=>{selected=page;}} showSimulationTools={false} onSimulationToolsToggle={()=>{}}><p>Workspace body</p></AppShell>));
    button("Camera Diagnostics")?.click();check(String(selected)==="camera_diagnostics","Secondary page navigation failed");
    const toggle=host.querySelector<HTMLButtonElement>('.mesh-rail .mesh-rail-toggle')!;flushSync(()=>toggle.click());check(toggle.getAttribute('aria-expanded')==='true',"Touch/keyboard navigation toggle failed");
    button("Engineering")?.click();check(String(selected)==="intelligence","Engineering layer navigation failed");
    flushSync(()=>root.render(<><DashboardPage cameraStatus={null} health={null} smokeStatus={null} apiState={{status:"fallback",message:"fixture"}} onNavigate={page=>{selected=page;}} onRefresh={()=>{}} refreshing={false}/><AppStatusBar apiState={{status:"connected",message:"fixture"}} detectionCount={3} preview={true}/></>));
    check(host.querySelector("[aria-label=\"Device overview\"]")?.textContent?.includes("Unavailable"),"Unknown camera must be unavailable");
    button("Diagnostics")?.click();check(String(selected)==="camera_diagnostics","Dashboard diagnostics shortcut failed");
    check(host.querySelector("footer")?.textContent?.includes("Preview detections: 3")&&!host.querySelector("footer")?.textContent?.includes("mock"),"Preview provenance label failed");
    const staleCamera = {simulation_enabled:false,frame_available:true,stale:true,simulation_fault:null} as CameraStatus;
    flushSync(()=>root.render(<AppStatusBar apiState={{status:"connected",message:"fixture"}} cameraStatus={staleCamera} detectionCount={0} preview={false}/>));
    check(host.textContent?.includes("Last frame: Stale"),"Stale snapshot presented as available");
    flushSync(()=>root.render(<AppStatusBar apiState={{status:"connected",message:"fixture"}} cameraStatus={{...staleCamera,simulation_fault:"Fixture simulation fault"}} detectionCount={0} preview={false}/>));
    check(host.querySelector('[role="alert"]')?.textContent?.includes("Fixture simulation fault")&&host.textContent?.includes("Last frame: Unavailable"),"Collapsed status hid simulation fault");
    flushSync(()=>root.render(<AppStatusBar apiState={{status:"fallback",message:"fixture"}} cameraStatus={staleCamera} detectionCount={4} preview={false}/>));
    check(host.textContent?.includes("Last source: Unavailable")&&host.textContent?.includes("Last frame: Unavailable"),"Disconnected status retained cached source availability");
    const regionFixture:Zone[]=[{id:"first",label:"first",type:"counting_region",polygon:[[520,179],[760,179],[760,625],[520,625]]},{id:"second",label:"second",type:"counting_region",polygon:[[0,0],[1279,0],[1279,719],[0,719]]}];
    check(pointInRegion([520,179],regionFixture[0].polygon)&&!pointInRegion([760,625],regionFixture[0].polygon),"Production boundary convention changed");
    const fixture=[{box_xyxy:[600,220,680,300],class_name:"person"},{box_xyxy:[600,600,680,650],class_name:"car"}] as Detection[];
    const assigned=regionClassCounts(regionFixture,fixture,1280,720);
    check(assigned.first.person===1&&assigned.second.car===1&&!assigned.second.person,"Production bottom-centre/first-match contract changed");
    mount();
    await wait(()=>mode()==="three"&&Boolean(canvas()),"Default camera must mount Three.js without a manual switch");
    check(!button("Legacy view")&&!button("Three.js preview"),"Manual legacy renderer selection must be absent");
    const first=canvas();
    button("Top")!.click();
    await wait(()=>Boolean(button("Perspective")),"Top view control failed");
    mount("simulation_camera_b");
    await wait(()=>mode()==="three"&&Boolean(canvas())&&canvas()!==first,"Camera switch did not replace renderer");
    mount("simulation_camera_b",true);
    check(mode()==="legacy"&&!canvas()&&Boolean(host.querySelector(".sim3d-world")),"Editor did not preserve legacy source plane");
    mount("simulation_camera_b",false,true);
    check(mode()==="legacy"&&!canvas()&&Boolean(host.querySelector(".sim3d-world-overlay polygon")),"Overlay fallback failed");
    mount("simulation_camera_b");
    await wait(()=>mode()==="three"&&Boolean(canvas()),"Three.js did not resume");
    canvas()!.dispatchEvent(new Event("webglcontextlost",{cancelable:true}));
    await wait(()=>mode()==="legacy"&&!canvas()&&Boolean(button("Retry Three.js")),"Context loss did not recover");
    button("Retry Three.js")!.click();
    await wait(()=>mode()==="three"&&Boolean(canvas()),"Retry did not restore canvas");
    check(!button("Legacy view")&&!button("Retry Three.js"),"Healthy camera must not offer legacy or retry");
    check(nativeCalls===0,"Native requested without opt-in");
    button("Native SUMO preview")!.click();
    const agent=()=>host.querySelector("[data-native-agent]");
    await wait(()=>mode()==="native"&&Boolean(host.querySelector("canvas[data-native-webgl]")),"Native camera must default to Three.js");
    button("Native 2D")!.click();
    await wait(()=>Boolean(agent()),"Explicit native 2D diagnostic view did not mount");
    const firstAgent=agent();
    nativeTick=2;
    await wait(()=>host.querySelector("[data-native-tick='2']")!==null,"Native tick did not update");
    check(agent()===firstAgent,"Native identity did not persist");
    nativeTick=1;
    const before=nativeCalls;
    await wait(()=>nativeCalls>before,"Native poll did not occur");
    await new Promise(resolve=>setTimeout(resolve,30));
    check(Boolean(host.querySelector("[data-native-tick='2']")),"Older tick replaced scene");
    generation=2; nativeTick=0;
    await wait(()=>Boolean(host.querySelector("[data-native-generation='2']")),"Generation reset failed");
    check(agent()!==firstAgent,"Generation retained old DOM agent");
    generation=1; nativeTick=99;
    const oldGenerationCall=nativeCalls;
    await wait(()=>nativeCalls>oldGenerationCall,"Old generation poll missing");
    await new Promise(resolve=>setTimeout(resolve,30));
    check(Boolean(host.querySelector("[data-native-generation='2']")),"Older generation replaced scene");
    generation=2; nativeTick=0;
    for(const [sid,transform] of [["simulation_camera",""],["simulation_camera_b","translate(0 719) scale(1 -1)"],["simulation_camera_c","translate(1279 0) scale(-1 1)"],["simulation_camera_d","translate(1279 719) scale(-1 -1)"]]){
      mount(sid);
      await wait(()=>Boolean(host.querySelector("canvas[data-native-webgl]")),"Native camera switch must default to 3D");
      button("Native 2D")!.click();
      await wait(()=>host.querySelector("[data-native-lane]")?.parentElement?.getAttribute("transform")===transform,"Native camera transform failed");
    }
    button("Native 3D")!.click();
    await wait(()=>Boolean(host.querySelector("canvas[data-native-webgl]")),"Native volumetric view did not mount");
    const nativeCanvas=host.querySelector("canvas[data-native-webgl]");
    nativeTick=1;
    const native3dCalls=nativeCalls;
    await wait(()=>nativeCalls>native3dCalls,"Native 3D poll did not occur");
    check(host.querySelector("canvas[data-native-webgl]")===nativeCanvas,"Native 3D canvas remounted within generation");
    nativeCanvas!.dispatchEvent(new Event("webglcontextlost",{cancelable:true}));
    await wait(()=>Boolean(agent())&&!host.querySelector("canvas[data-native-webgl]"),"Native WebGL loss did not fall back");
    nativeStatus="unavailable";
    await wait(()=>!agent()&&Boolean(host.querySelector("[data-native-status='unavailable']")),"Unavailable native retained agents");
    nativeStatus="disabled";
    await wait(()=>Boolean(host.textContent?.includes("MESH_SUMO_SHADOW=1")&&host.textContent?.includes("MESH_SUMO_PROJECTION=1")),"Disabled shadow lacks actionable startup guidance");
    button("Exit native preview")!.click();
    await wait(()=>mode()==="three"&&Boolean(canvas()),"Native exit did not restore detailed camera");
    const retiredCalls=nativeCalls;
    await new Promise(resolve=>setTimeout(resolve,650));
    check(nativeCalls===retiredCalls,"Native poll continued after exit");
    nativeStatus="running";
    button("Native SUMO preview")!.click();
    await wait(()=>Boolean(host.querySelector("canvas[data-native-webgl]")),"Native retry did not default to 3D");
    button("Standalone evaluation")!.click();
    await wait(()=>Boolean(button("Start evaluation")),"Standalone controls not loaded");
    button("Start evaluation")!.click();
    await wait(()=>Boolean(button("Advance 5 s")&&!button("Advance 5 s")!.disabled),"Standalone start failed");
    check(host.querySelector("[data-native-applied-config]")?.textContent?.includes("native / standard / normal / fixed")&&host.querySelector("[data-native-applied-config]")?.textContent?.includes("seed 42"),"Applied native scenario missing");
    const draftSeed=host.querySelector<HTMLInputElement>('input[aria-label="Native seed"]')!;
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value")!.set!.call(draftSeed,"");draftSeed.dispatchEvent(new Event("input",{bubbles:true}));
    await wait(()=>Boolean(button("Reset evaluation")?.disabled),"Empty native seed allowed reset");
    check(host.querySelector("[data-native-applied-config]")?.textContent?.includes("seed 42"),"Draft seed changed applied configuration");
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value")!.set!.call(draftSeed,"42");draftSeed.dispatchEvent(new Event("input",{bubbles:true}));
    await wait(()=>Boolean(button("Reset evaluation")&&!button("Reset evaluation")!.disabled),"Valid seed did not restore reset");
    button("Advance 5 s")!.click();
    await wait(()=>Boolean(host.querySelector("[data-native-tick='25']")),"Standalone step failed");
    await wait(()=>Boolean(button("Play evaluation")&&!button("Play evaluation")!.disabled),"Standalone playback unavailable");
    button("Play evaluation")!.click();
    await wait(()=>evalTick>=27,"Native playback did not advance");
    button("Stop playback")!.click();
    await wait(()=>Boolean(button("Play evaluation")),"Playback stop failed");
    await new Promise(resolve=>setTimeout(resolve,250));
    const stoppedTick=evalTick;
    await new Promise(resolve=>setTimeout(resolve,650));
    check(evalTick===stoppedTick,"Native playback continued after stop");
    await wait(()=>Boolean(button("Pause evaluation")&&!button("Pause evaluation")!.disabled),"Standalone pause unavailable");
    button("Pause evaluation")!.click();
    await wait(()=>Boolean(button("Resume evaluation")&&button("Advance 5 s")!.disabled),"Standalone pause failed");
    await wait(()=>Boolean(button("Evaluate palette control")&&!button("Evaluate palette control")!.disabled),"Synthetic control unavailable");
    wrongControlIdentity=true;button("Evaluate palette control")!.click();
    await wait(()=>Boolean(controlCalls===1&&host.textContent?.includes("Synthetic control report identity or metrics mismatch.")&&button("Evaluate palette control")),"Mismatched detector control response not rejected");
    check(!host.querySelector('a[download^="mesh-palette-"]'),"Mismatched control exported");
    wrongControlIdentity=false;button("Evaluate palette control")!.click();
    await wait(()=>Boolean(controlCalls===2&&host.textContent?.includes("Palette control (not trained AI)")&&host.textContent?.includes("vehicle: 0/0 matched, precision N/A, recall N/A")&&host.querySelector('a[download^="mesh-palette-"]')),"Qualified control results or undefined-denominator display missing");
    await wait(()=>Boolean(button("Draft region")&&!button("Draft region")!.disabled),"Native draft unavailable");
    button("Draft region")!.click();
    await wait(()=>Boolean(host.querySelector("[data-native-region-editor]")),"Native draft did not open");
    const editor=host.querySelector("[data-native-region-editor]") as SVGSVGElement;
    for(const [i,p] of [[100,100],[300,100],[300,300],[100,300]].entries()){
      const screen=new DOMPoint(p[0],p[1]).matrixTransform(editor.getScreenCTM()!);
      editor.dispatchEvent(new PointerEvent("pointerdown",{bubbles:true,clientX:screen.x,clientY:screen.y,pointerId:1}));
      await wait(()=>editor.querySelectorAll("circle").length===i+1,"Draft vertex not recorded");
    }
    button("Evaluate draft")!.click();
    await wait(()=>Boolean(host.textContent?.includes("Vehicles 0 · Pedestrians 1")&&host.textContent?.includes("4 matched views")),"Native multiview draft result missing");
    button("Preview legacy crossing")!.click();
    await wait(()=>previewCalls===1&&editor.querySelector("polygon")?.getAttribute("points")==="300,200 400,200 400,300 300,300","Qualified legacy preview missing");
    const frameState={status:"running",engine:"native",provenance:"synthetic_sumo_projection",epoch:"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",generation:evalGeneration,
      snapshot:{tick:evalTick,received_at_ms:123,layout_id:layoutId,coordinate_space:"native_projection_v1"}} as NativeEvaluationState;
    const signal=new AbortController().signal;
    check((await fetchExactNativeFrame(frameState,"simulation_camera_b",signal)).size===8,"Exact native frame refused");
    wrongFrameHeader=true;
    let rejected=false;try{await fetchExactNativeFrame(frameState,"simulation_camera_b",signal);}catch{rejected=true;}
    check(rejected,"Retired native image accepted");wrongFrameHeader=false;
    button("Close draft")!.click();
    await wait(()=>!host.querySelector("[data-native-region-editor]"),"Native draft retirement failed");
    await wait(()=>Boolean(button("Stop evaluation")&&!button("Stop evaluation")!.disabled),"Standalone stop unavailable");
    button("Stop evaluation")!.click();
    await wait(()=>!agent()&&Boolean(button("Start evaluation")),"Standalone stop failed");
    check(!host.querySelector('a[download^="mesh-palette-"]')&&!host.textContent?.includes("Palette control (not trained AI)"),"Retired detector control remained visible");
    button("Shadow preview")!.click();
    await wait(()=>Boolean(host.querySelector("canvas[data-native-webgl]")),"Shadow rollback must restore native Three.js");
    const evalRetired=evalCalls;
    mount("simulation_camera_d",true);
    check(mode()==="legacy"&&!canvas()&&!agent()&&Boolean(host.querySelector(".sim3d-world")),"Native editor fallback failed");
    const editorCalls=nativeCalls;
    await new Promise(resolve=>setTimeout(resolve,650));
    check(nativeCalls===editorCalls,"Native poll continued in editor");
    check(evalCalls===evalRetired,"Standalone poll continued after rollback");
    // Reopen and leave while actively playing; retire both command and poll scope.
    mount("simulation_camera");
    await wait(()=>Boolean(button("Native SUMO preview")&&!button("Native SUMO preview")!.disabled),"Native preview unavailable after editor");
    button("Native SUMO preview")!.click();
    await wait(()=>Boolean(button("Standalone evaluation")),"Standalone selector missing");
    button("Standalone evaluation")!.click();
    await wait(()=>Boolean(button("Start evaluation")),"Standalone restart missing");
    button("Start evaluation")!.click();
    await wait(()=>Boolean(button("Play evaluation")&&!button("Play evaluation")!.disabled),"Restart play unavailable");
    button("Play evaluation")!.click();
    await wait(()=>evalTick>=2,"Restart playback failed");
    mount("simulation_camera",true);
    await new Promise(resolve=>setTimeout(resolve,250));
    const retiredTick=evalTick,retiredEvalCalls=evalCalls;
    await new Promise(resolve=>setTimeout(resolve,650));
    check(evalTick===retiredTick&&evalCalls===retiredEvalCalls,"Playback or polling survived editor rollback");
    // Dedicated workspace view changes retain draft controls and stop client playback.
    evalRunning=false;evalGeneration++;
    flushSync(()=>root.render(<NativeSimulationWorkspace profile="default"/>));
    await wait(()=>Boolean(button("Start evaluation")&&!button("Start evaluation")!.disabled),"Workspace start unavailable");
    button("Start evaluation")!.click();
    await wait(()=>Boolean(host.querySelector('[aria-label="Observed signal timeline"] tbody tr')),"Signal observation unavailable");
    const timeline=()=>host.querySelector('[aria-label="Observed signal timeline"]');
    check(timeline()?.textContent?.includes("vehicle green")&&timeline()?.textContent?.includes("Vehicle"),"Initial requested/applied observation missing");
    const seedInput=host.querySelector<HTMLInputElement>('[aria-label="Native seed"]')!;
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value")!.set!.call(seedInput,"99");seedInput.dispatchEvent(new Event("input",{bubbles:true}));
    await wait(()=>seedInput.value==="99","Draft seed not retained");
    const viewSelect=host.querySelector<HTMLSelectElement>('[aria-label="Evaluation camera view"]')!;
    for(const sid of ["simulation_camera_b","simulation_camera_c","simulation_camera_d","simulation_camera"]){
      viewSelect.value=sid;viewSelect.dispatchEvent(new Event("change",{bubbles:true}));
      await wait(()=>host.querySelector("[data-native-lane]")?.parentElement?.getAttribute("transform")===({"simulation_camera_b":"translate(0 719) scale(1 -1)","simulation_camera_c":"translate(1279 0) scale(-1 1)","simulation_camera_d":"translate(1279 719) scale(-1 -1)","simulation_camera":""} as Record<string,string>)[sid],"Workspace view transform failed");
      check(host.querySelector<HTMLInputElement>('[aria-label="Native seed"]')?.value==="99","View switch discarded next-start seed");
    }
    const viewport=host.querySelector(".native-lab-canvas")!.getBoundingClientRect(),controls=host.querySelector(".native-lab-controls")!.getBoundingClientRect();
    check(controls.top>=viewport.bottom-1,"Workspace controls overlap canvas");
    button("Draft region")!.click();
    await wait(()=>Boolean(host.querySelector(".native-lab-region-toolbar .native-region-toolbar")&&host.querySelector("[data-native-region-editor]")),"Draft controls were not separated from canvas");
    check(host.querySelector(".native-lab-region-toolbar")!.getBoundingClientRect().top>=viewport.bottom-1,"Draft controls overlay the canvas");
    viewSelect.value="simulation_camera_b";viewSelect.dispatchEvent(new Event("change",{bubbles:true}));
    await wait(()=>!host.querySelector("[data-native-region-editor]")&&!host.querySelector(".native-region-toolbar"),"View switch retained draft editor");
    await wait(()=>Boolean(button("Advance 5 s")&&!button("Advance 5 s")!.disabled),"Workspace step unavailable");
    button("Advance 5 s")!.click();
    await wait(()=>Boolean(timeline()?.textContent?.includes("pedestrian walk")&&timeline()?.textContent?.includes("No new entry")),"Requested/applied phase distinction missing");
    check(timeline()?.querySelectorAll("tbody tr").length===2,"Timeline invented intermediate samples or duplicated a tick");
    missingAppliedSignal=true;
    await wait(()=>Boolean(timeline()?.textContent?.includes("Unknown")),"Missing applied permission was treated as known");
    check(timeline()?.querySelectorAll("tbody tr").length===2,"Repeated tick duplicated timeline row");
    missingAppliedSignal=false;
    await wait(()=>Boolean(timeline()?.textContent?.includes("No new entry")&&!timeline()?.textContent?.includes("Unknown")),"Same-tick permission refresh did not recover");
    await wait(()=>Boolean(button("Play evaluation")&&!button("Play evaluation")!.disabled),"Workspace playback unavailable");
    button("Play evaluation")!.click();
    await wait(()=>evalTick>=27,"Workspace playback did not advance");
    check(viewSelect.value==="simulation_camera_b","Playback retirement precondition: view B selected");
    viewSelect.value="simulation_camera_c";viewSelect.dispatchEvent(new Event("change",{bubbles:true}));
    await wait(()=>Boolean(button("Play evaluation")&&host.querySelector("[data-native-lane]")?.parentElement?.getAttribute("transform")==="translate(1279 0) scale(-1 1)"),"Actual B-to-C view switch did not stop client playback");
    await new Promise(resolve=>setTimeout(resolve,250));
    const workspaceStoppedTick=evalTick;
    await new Promise(resolve=>setTimeout(resolve,650));
    check(evalTick===workspaceStoppedTick,"View switch left client playback advancing");
    check(timeline()!.querySelectorAll("tbody tr").length<=8,"Timeline exceeded bounded history");
    await wait(()=>Boolean(button("Reset evaluation")&&!button("Reset evaluation")!.disabled),"Workspace reset unavailable");
    button("Reset evaluation")!.click();
    await wait(()=>Boolean(host.querySelector("[data-native-tick='0']")&&timeline()?.querySelectorAll("tbody tr").length===1&&!timeline()?.textContent?.includes("pedestrian walk")&&host.querySelector("[data-native-applied-config]")?.textContent?.includes("seed 99")),"Reset retained previous generation history or lost scenario seed");
    host.style.width="420px";
    const narrowCanvas=host.querySelector(".native-lab-canvas")!.getBoundingClientRect(),narrowControls=host.querySelector(".native-lab-controls")!.getBoundingClientRect();
    check(narrowCanvas.width<=421&&narrowControls.top>=narrowCanvas.bottom-1,"Narrow workspace overlaps or overflows canvas");
    host.style.width="";
    // Previous standalone is intentionally still running: camera workspace must not take it over.
    flushSync(()=>root.render(<NativeProjectionView sourceId="simulation_camera" standaloneOnly cameraWorkspace initialGeometry="midblock"/>));
    await wait(()=>Boolean(host.textContent?.includes("Another workspace owns playback")),"Camera ownership lock not displayed");
    for(const label of ["Reset evaluation","Play evaluation","Advance 5 s","Pause evaluation","Stop evaluation"]){
      check(button(label)?.disabled===true,`Camera workspace could mutate standalone: ${label}`);
    }
    check(!cameraOwner,"Read-only camera preview unexpectedly claimed ownership");
    // Retire standalone through the simulated owner before starting camera session.
    evalRunning=false;evalGeneration++;
    await wait(()=>Boolean(button("Start evaluation")&&!button("Start evaluation")!.disabled),"Camera workspace not ready");
    button("Start evaluation")!.click();
    await wait(()=>Boolean(cameraOwner&&button("Play evaluation")&&!button("Play evaluation")!.disabled),"Camera lease not acquired");
    await wait(()=>Boolean(host.querySelector("canvas[data-native-webgl]")&&button("Native 2D")),"Camera workspace did not default to native 3D");
    button("Native 2D")!.click(); // Exercise the existing exact SVG mirror and lease regressions.
    button("Advance 5 s")!.click();
    await wait(()=>evalTick===25&&Boolean(host.querySelector("[data-native-tick='25']")),"Camera-owned step failed");
    const cameraGeneration=evalGeneration, cameraToken=cameraOwner;
    const cameraSeed=host.querySelector<HTMLInputElement>('[aria-label="Native seed"]')!;
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value")!.set!.call(cameraSeed,"123");cameraSeed.dispatchEvent(new Event("input",{bubbles:true}));
    await wait(()=>cameraSeed.value==="123","Camera draft seed unavailable");
    for(const [sid,transform] of [["simulation_camera_b","translate(0 719) scale(1 -1)"],["simulation_camera_c","translate(1279 0) scale(-1 1)"],["simulation_camera_d","translate(1279 719) scale(-1 -1)"],["simulation_camera",""]]){
      flushSync(()=>root.render(<NativeProjectionView sourceId={sid} standaloneOnly cameraWorkspace initialGeometry="midblock"/>));
      await wait(()=>host.querySelector("[data-native-lane]")?.parentElement?.getAttribute("transform")===transform&&Boolean(button("Pause evaluation")&&!button("Pause evaluation")!.disabled),"Camera workspace view switch lost owned session");
      check(evalGeneration===cameraGeneration&&cameraOwner===cameraToken&&releaseCalls===0&&evalRunning&&evalTick===25,"View change released or reset camera lease");
      check(host.querySelector<HTMLInputElement>('[aria-label="Native seed"]')?.value==="123","Camera view discarded next-start seed");
    }
    button("Pause evaluation")!.click();
    await wait(()=>Boolean(button("Resume evaluation")&&!button("Resume evaluation")!.disabled),"Camera pause after view switch failed");
    check(evalPaused&&evalGeneration===cameraGeneration,"Camera pause changed session identity");
    button("Resume evaluation")!.click();
    await wait(()=>Boolean(button("Advance 5 s")&&!button("Advance 5 s")!.disabled),"Camera resume after view switch failed");
    button("Advance 5 s")!.click();
    await wait(()=>evalTick===50&&Boolean(host.querySelector("[data-native-tick='50']")),"Camera step after view switch failed");
    const captureLink=host.querySelector<HTMLAnchorElement>('[aria-label="Download evaluation four-view capture"]')!;
    check(new URL(captureLink.href).searchParams.get("generation")===String(cameraGeneration)&&new URL(captureLink.href).searchParams.get("tick")==="50","Camera capture lost current identity");
    flushSync(()=>root.unmount());
    await wait(()=>releaseCalls===1&&!evalRunning,"Camera session not released on exit");
    check(!canvas(),"Canvas leaked after unmount");
    result.textContent="MESH_INTEGRATION_PASS";
  } catch(error){result.textContent="MESH_INTEGRATION_FAIL: "+String(error);flushSync(()=>root.unmount());}
  finally {window.fetch=originalFetch;}
}
void run();
