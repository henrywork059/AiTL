import {useState} from 'react';
import {createRoot} from 'react-dom/client';
import {LiveAiPage} from '../src/pages/LiveAiPage';
import {TrafficAnalyticsPage} from '../src/pages/TrafficAnalyticsPage';
import '../src/styles.css';

const fixture={mode:'normal',defer:false,release:null as null | (()=>void)};
Object.assign(window,{trackingFixture:fixture});
const camera=(id:string)=>({source_id:id,kind:'esp32',stream_connected:true,streaming:true,frame_stale:false,frame_age_ms:0,label:id});
function sample(source:string){
  const stamp=Date.now()-(fixture.mode==='stale'?6000:0);
  const observation={source_id:source,frame_number:1,received_at_ms:stamp,width:1280,height:720,provenance:'esp32_stream',session_generation:2,source_epoch:1,mode_generation:0};
  const id=source+'-car:1';
  const frame={source_id:source,source_frame_number:1,timestamp_ms:stamp,image_width:1280,image_height:720,detections:[{id:'raw',class_name:'car',confidence:.9,box_xyxy:[300,300,400,400]}]};
  return {source_id:source,model_id:'fixture',frame,error:null,diagnostics:{fresh:true,frame_age_ms:0},...(fixture.mode==='disabled'?{}:{experimental_tracking:{enabled:true,experimental:true,authoritative:false,physical_output_allowed:false,state:'current',algorithm:'ByteTrack',source_id:source,model_id:fixture.mode==='wrong-model'?'retired':'fixture',observation,tracks:[{track_id:id,state:'observed',box:[300,300,400,400],label:'car',observed_at_ms:stamp,observation}],analytics:{state:'estimated',tracks:[{track_id:id,trail_px:[[300,350],[320,350],[350,350]],speed_kmh:null,waiting_seconds:null,behavior:'unknown',prediction_px:{state:'predicted',points:[[350,350],[400,350]],horizon_ms:500,expires_at_ms:stamp+2000,uncertainty_m:null}}],queue:{state:'unavailable',count:null,length_m:null,discharge_count:null},associations:{state:'unavailable',pairs:[]},conflicts:{state:'unavailable',advisories:[]}}}})};
}
window.fetch=async(input)=>{
 const path=new URL(typeof input==='string'?input:input instanceof URL?input.href:input.url,location.href).pathname;
 let data:unknown={};
 if(path==='/api/camera/remote/status')data={cameras:[camera('camera_a'),camera('camera_b')],active_source_id:'camera_a'};
 else if(path==='/api/inference/status')data={model_loaded:true,active_model_id:'fixture',backend_available:true,last_latency_ms:null};
 else if(path==='/api/traffic/network/overview')data={generated_at_ms:Date.now(),junctions:[],observation_intersection_id:null};
 else if(path==='/api/crosswalks')data={schema_version:1,crosswalks:[]};
 else if(path.startsWith('/api/inference/cameras/')){const source=path.split('/').pop()!;if(fixture.defer&&source==='camera_a'){fixture.defer=false;await new Promise<void>(resolve=>fixture.release=resolve);}data=sample(source);}
 else if(path==='/api/traffic/history')data={recording:false,sample_interval_ms:1000,max_samples:10000,stored_samples:0,history_path:'synthetic-fixture',oldest_recorded_at_ms:null,newest_recorded_at_ms:null,scope:{region_id:null,label:'Whole frame',type:'whole_frame'},minutes:15,points:[],regions:[],summary:{sample_count:0,average_pedestrians:0,average_vehicles:0,peak_pedestrians:{count:0,recorded_at_ms:null},peak_vehicles:{count:0,recorded_at_ms:null},phase_change_count:0,latest_phase_change:null,busiest_region:null}};
 return new Response(JSON.stringify({ok:true,data,meta:{request_id:'synthetic-tracking-ui'}}),{headers:{'Content-Type':'application/json'}});
};
const image='data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720"><rect width="1280" height="720" fill="#262626"/><path d="M0 350h1280" stroke="#f4f4f4" stroke-width="8"/><text x="30" y="70" fill="#ffab63" font-size="30">Synthetic tracking UI fixture</text></svg>');
new MutationObserver(()=>document.querySelectorAll<HTMLImageElement>('.live-camera-image').forEach(element=>{if(element.src!==image)element.src=image;})).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['src']});
function Trial(){const[page,setPage]=useState('preview');return <main style={{padding:16}}><nav className="button-row"><button onClick={()=>setPage('preview')}>Preview fixture</button><button onClick={()=>setPage('analytics')}>Analytics fixture</button></nav>{page==='preview'?<LiveAiPage zones={[]} cameraStatus={null} onRefresh={()=>{}} refreshing={false} onDetectionCountChange={()=>{}}/>:<TrafficAnalyticsPage/>}</main>;}
createRoot(document.getElementById('root')!).render(<Trial/>);
