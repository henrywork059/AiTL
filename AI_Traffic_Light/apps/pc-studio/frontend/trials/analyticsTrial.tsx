import { createRoot } from "react-dom/client";
import { AnalyticsWorkspace } from "../src/pages/AnalyticsWorkspace";

// Independent synthetic API fixture. No backend, camera, saved data or actuation.
const now = Date.now() - 120000;
const identity = {source_id:"cam-a",intersection_id:"j-a",provenance:"esp32_stream",session_generation:2,source_epoch:3,mode_generation:4};
const stamp = (i:number) => now+i*1000;
const flowEvent = (i:number, fields:Record<string,unknown> = {}) => ({...identity,event_id:"e"+i,timestamp_ms:stamp(i),source_timestamp_ms:stamp(i),source_frame_number:i,track_id:"t"+i,class_name:"car",class_id:1,xy:[0,0],x:0,y:0,strategy:"adaptive",signal_profile:"normal",event_type:"line_crossing",line_id:"line-a",direction:"left_to_right",...fields});
const flow = Array.from({length:105},(_,i)=>flowEvent(i));
flow.push(flowEvent(105,{class_name:"person",event_type:"region_exit",line_id:undefined,region_id:"wait",region_type:"pedestrian_waiting",visit_id:"v1",visit_quality:"observed_entry_exit",qualified_dwell_ms:2000,dwell_ms:2000}),
  flowEvent(106,{class_name:"person",event_type:"region_exit",line_id:undefined,region_id:"wait",region_type:"pedestrian_waiting",visit_id:"v2",visit_quality:"tracking_gap",dwell_ms:9000}),
  flowEvent(107,{source_id:"cam-b",intersection_id:"j-b",event_id:"other-source"}),
  flowEvent(108,{strategy:"fixed",event_id:"fixed-event"}));
const points = [0,1,4].map(i=>({...identity,recorded_at_ms:stamp(i),source_timestamp_ms:stamp(i),source_frame_number:i,vehicles:i+1,pedestrians:1,phase:"vehicle_green",decision:"hold",strategy:i===1?"fixed":"adaptive",signal_profile:"normal"}));
const decision={event_id:"d1",timestamp_ms:stamp(4),event_type:"adaptive_applied",details:{...identity,source_frame_number:4,source_timestamp_ms:stamp(4),strategy:"adaptive",signal_profile:"normal",outcome:"prototype_only"}};
const telemetry={session:"a".repeat(32),current_session:"a".repeat(32),interval_ms:1000,capacity:10,retained_samples:2,samples:[0,1].map(i=>({...identity,timestamp_ms:stamp(i),monotonic_ms:i*1000,category:"fallback",strategy:"adaptive",profile:"normal",observation_available:true})),archive:{available:true,capacity:10,retained_samples:2,retained_session_count:1,sessions:[]}};
const failed = new Set<string>();
let emptyFlow = false;
const envelope=(data:unknown)=>new Response(JSON.stringify({ok:true,data,meta:{request_id:"fixture"}}),{headers:{"Content-Type":"application/json"}});
window.fetch=async input=>{
  const path=new URL(typeof input==="string"?input:input instanceof URL?input.href:input.url,location.href).pathname;
  if(failed.has(path))return new Response(JSON.stringify({ok:false,error:{code:"FIXTURE",message:"Synthetic endpoint failure"}}),{status:503,headers:{"Content-Type":"application/json"}});
  if(path==="/api/traffic/history")return envelope({points,stored_samples:6,max_samples:10000,sample_interval_ms:1000,source_scope:{retained_count:6,matched_before_limit:5,returned_count:points.length}});
  if(path==="/api/traffic/flow"){const events=emptyFlow?[]:flow;return envelope({events,stored_events:events.length+7,max_events:50000,source_scope:{retained_count:events.length+7,matched_before_limit:events.length+2,returned_count:events.length}});}
  if(path==="/api/traffic/signal-rules/history")return envelope({events:[decision],count:1});
  if(path==="/api/traffic/controller-telemetry")return envelope(telemetry);
  throw new Error("Unexpected fixture request "+path);
};
const downloads=new Map<string,Blob>();
const blobs=new Map<string,Blob>();
const makeUrl=URL.createObjectURL.bind(URL);
URL.createObjectURL=(blob:Blob|MediaSource)=>{const url=makeUrl(blob);if(blob instanceof Blob)blobs.set(url,blob);return url;};
HTMLAnchorElement.prototype.click=function(){const blob=blobs.get(this.href);if(this.download&&blob)downloads.set(this.download,blob);};
const root=createRoot(document.getElementById("root")!);
root.render(<AnalyticsWorkspace/>);
const result=document.getElementById("result")!;
const check=(ok:unknown,message:string)=>{if(!ok)throw new Error(message);};
const sleep=(ms=30)=>new Promise<void>(resolve=>setTimeout(resolve,ms));
async function until(fn:()=>unknown,message:string){for(let i=0;i<200;i++){if(fn())return;await sleep();}throw new Error(message);}
const body=()=>document.body.innerText;
const button=(label:string)=>[...document.querySelectorAll("button")].find(b=>b.textContent?.trim()===label)!;
const select=(label:string)=>[...document.querySelectorAll("label")].find(l=>l.firstChild?.textContent===label)?.querySelector("select")!;
const change=async(label:string,value:string)=>{const input=select(label);check(input,"Missing select "+label);input.value=value;input.dispatchEvent(new Event("change",{bubbles:true}));await sleep();};
const table=(header:string)=>[...document.querySelectorAll("table")].find(t=>[...t.querySelectorAll("th")].some(h=>h.textContent===header))!;
const ids=(header:string)=>[...table(header).querySelectorAll("tbody tr")].map(tr=>tr.children[1].textContent);
const csvRows=async(name:string)=>{await until(()=>downloads.has(name),"No CSV "+name);return (await downloads.get(name)!.text()).split("\r\n");};
const metric=(label:string)=>[...document.querySelectorAll(".metric-card")].find(el=>el.querySelector("span")?.textContent===label)?.querySelector("strong")?.textContent;
const chart=(label:string)=>document.querySelector('svg[aria-label="'+label+'"]');
(async()=>{
  try{
    await until(()=>body().includes("query truncated: 2 matching records omitted"),"Missing exact truncation notice");
    await change("Junction / source / provenance",JSON.stringify(["j-a","cam-a","esp32_stream",JSON.stringify([2,3,4])]));
    await change("Strategy",JSON.stringify("adaptive"));
    await change("Event class","car");
    await change("Track feature",JSON.stringify(["line","line-a"]));
    await until(()=>metric("Vehicle line crossings")==="105","Filtered vehicle total incorrect");
    check(chart("Recorded vehicle and pedestrian track-line events per minute")?.querySelectorAll("polyline").length===2,"Missing production line chart");
    check(body().includes("105 matching records"),"Pagination denominator incorrect");
    const first=ids("Event ID");
    check(first.length===100&&first[0]==="e104"&&first[99]==="e5","First flow page incorrect");
    const next=[...document.querySelectorAll("button")].filter(b=>b.textContent==="Next").find(b=>!b.disabled)!;
    next.click();await until(()=>ids("Event ID").length===5,"Second page incorrect");
    const expected=[...first,...ids("Event ID")];
    button("Export filtered CSV").click();
    const rows=await csvRows("mesh-traffic-events.csv");
    check(rows.length===106,"Filtered flow CSV count incorrect");
    check(rows.slice(1).every((row,i)=>row.split(",")[11]==='"'+expected[i]+'"'),"Flow CSV order/identity mismatch");
    check(!rows.join("").includes("other-source")&&!rows.join("").includes("fixed-event"),"Cross-source/policy export");
    button("Export occupancy CSV").click();
    const occupancy=await csvRows("mesh-occupancy-samples.csv");
    check(occupancy.length===3,"Occupancy policy filter/export mismatch");
    check(chart("Vehicle and pedestrian occupancy over time")?.querySelector("polyline")?.getAttribute("points")?.split(" ").length===2,"Occupancy chart count mismatch");
    check(body().includes("3 distinct exactly attributed frames"),"Coverage incorrectly policy-filtered");
    button("Efficiency").click();
    await change("Event class","person");await change("Track feature",JSON.stringify(["region","wait"]));
    await until(()=>metric("Qualified prototype visits")==="1","Qualified waiting visit count mismatch");
    check(metric("Mean")==="2.00 s","Wait metric includes censored record");
    check(chart("Mean completed pedestrian wait per minute in seconds")?.querySelectorAll("circle").length===1,"Wait chart mismatch");
    check(ids("Event ID").length===1&&ids("Event ID")[0]==="e105","Wait record table mismatch");
    button("Export filtered CSV").click();const waits=await csvRows("mesh-wait-visits.csv");
    check(waits.length===2&&waits[1].includes('"e105"')&&!waits[1].includes('"e106"'),"Wait export mismatch");
    button("Intelligence").click();await until(()=>body().includes("adaptive applied"),"Decision missing");
    button("Export filtered CSV").click();const decisions=await csvRows("mesh-controller-events.csv");
    check(decisions.length===2&&decisions[1].includes('"d1"'),"Decision CSV mismatch");
    button("Reliability").click();await until(()=>body().includes("same qualified observation scope"),"Reliability attribution missing");
    check(body().includes("cam-a")&&body().includes("j-a"),"Reliability source presentation missing");
    button("Export controller samples CSV").click();const controller=await csvRows("mesh-controller-telemetry.csv");
    check(controller.length===3&&controller[1].includes('"cam-a"'),"Controller CSV mismatch");
    failed.add("/api/traffic/flow");failed.add("/api/traffic/history");failed.add("/api/traffic/signal-rules/history");
    button("Traffic").click();button("Refresh").click();
    await until(()=>body().includes("Flow endpoint unavailable — no line-event chart."),"Missing flow treated as empty");
    check(button("Export filtered CSV").disabled&&button("Export occupancy CSV").disabled,"Missing endpoint export enabled");
    check(!chart("Recorded vehicle and pedestrian track-line events per minute")&&!chart("Vehicle and pedestrian occupancy over time"),"Unavailable chart rendered");
    button("Intelligence").click();await until(()=>body().includes("Controller history endpoint unavailable."),"Missing decision treated as empty");
    check(button("Export filtered CSV").disabled,"Missing decision export enabled");
    failed.clear();emptyFlow=true;button("Traffic").click();button("Refresh").click();
    await until(()=>body().includes("No tracked line-crossing events in this time window yet."),"Successful empty response not distinguished");
    check(!button("Export filtered CSV").disabled,"Valid empty export disabled");
    result.textContent="FE05_BROWSER_PASS";document.body.dataset.result="pass";
  }catch(error){result.textContent="FE05_BROWSER_FAIL "+String(error);document.body.dataset.result="fail";}
  finally{root.unmount();}
})();
