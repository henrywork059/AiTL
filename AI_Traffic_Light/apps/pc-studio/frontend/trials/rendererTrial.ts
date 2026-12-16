import {RoadRenderer} from './RoadRenderer';
import * as THREE from 'three';
import type {PedestrianVisual} from '../src/components/pedestrianMeshes';
import {makeVehicleVisual,disposeVehicleVisual,vehicleSignature,VehicleGeometryPool,selectVehicleModel} from '../src/components/vehicleMeshes';
import type {SimulationScene} from '../src/lib/remoteCameraApi';
const host=document.getElementById('scene')!;
const result=document.getElementById('result')!;
function check(condition:unknown,message:string) {if(!condition)throw new Error(message);}
function verifyPixels(gl: WebGLRenderingContext | WebGL2RenderingContext) {
  const colors = new Set<string>();
  const pixel = new Uint8Array(4);
  for (let y = 1; y <= 9; y++) {
    for (let x = 1; x <= 9; x++) {
      gl.readPixels(Math.floor(gl.drawingBufferWidth * x / 10),
        Math.floor(gl.drawingBufferHeight * y / 10), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
      colors.add([pixel[0], pixel[1], pixel[2]].map(value => Math.floor(value / 8)).join(','));
    }
  }
  check(gl.getError() === gl.NO_ERROR, 'WebGL error during pixel sampling');
  check(colors.size >= 4, 'Rendered road lacks visible color variation: ' + colors.size);
}
const snapshot:SimulationScene={source_id:'simulation_camera',frame_number:1,received_at_ms:0,width:1280,height:720,simulation_time_seconds:0,paused:true,density:'normal',signal:{phase:'vehicle_green',vehicle_go:true,pedestrian_walk:false,seconds_remaining:12},vehicles:[{id:'v1',x:200,y:265,width:140,direction:1,vehicle_type:'car',color:'#e87842'}],pedestrians:[{id:'p1',x:620,y:126,direction:1,color:'#49a8ce'}]};
try {
  const geometry=new VehicleGeometryPool();
  const styles=['hatchback','suv','sedan','minibus','light_goods_vehicle','truck','single_decker_bus','double_decker_bus'];
  const counts=[796,886,708,896,936,1004,766,1494];
  const observations=styles.map((vehicle_type,i)=>({...snapshot.vehicles[0],vehicle_type,id:'mesh'+i,width:140+i*10}));
  const visuals=observations.map(v=>makeVehicleVisual(v,geometry));
  try {
    check(new Set(visuals.map(v=>v.modelId)).size===8,'Missing vehicle variants');
    visuals.forEach((v,i)=>{const mesh=v.group.children[0] as THREE.Mesh;check(mesh.geometry.attributes.position.count===counts[i]*3,'Wrong reference triangle count');check(v.signature===vehicleSignature(observations[i]),'Stable signature mismatch');check(v.modelId===selectVehicleModel(observations[i]),'Variant mismatch');});
  } finally {for(const visual of visuals)disposeVehicleVisual(visual);geometry.dispose();}
  for(let i=0;i<2;i++) {
    let losses=0;
    const r=new RoadRenderer(host,'simulation_camera',()=>{losses++;});
    try {
      r.update(snapshot,0);
      r.render(-25,48,.85,0);
      const registry=(r as unknown as {pedestrians:Map<string,PedestrianVisual>}).pedestrians;
      const person=registry.get('p1')!;
      check(person.group.children.length>=8&&person.arms.length===2&&person.legs.length===2,'Volumetric figure/limbs missing');
      r.update({...snapshot,paused:false,simulation_time_seconds:.1},100);
      r.update({...snapshot,paused:false,simulation_time_seconds:.5,pedestrians:[{...snapshot.pedestrians[0],y:166}]},500);
      r.render(-25,48,.85,700);
      check(registry.get('p1')===person,'Pedestrian mesh identity lost');
      check(Math.abs(person.group.position.z-(146-360))<.01,'Pedestrian interpolation not rendered');
      check(person.legs[0].rotation.z!==0,'Gait not applied');
      r.update({...snapshot,paused:true,simulation_time_seconds:.5,pedestrians:[{...snapshot.pedestrians[0],y:166}]},700);
      r.render(-25,48,.85,700);
      check(person.legs[0].rotation.z===0&&!r.isAnimating(700),'Paused gait did not stop');
      r.update({...snapshot,pedestrians:[]},800);
      check(!registry.has('p1')&&person.group.parent===null,'Pedestrian removal leaked group');
      r.update(snapshot,900);
      r.render(-25,48,.85,900);
      const gl=r.renderer.getContext();
      check(gl.drawingBufferWidth>0&&gl.drawingBufferHeight>0,'No drawing buffer');
      check(r.renderer.info.render.calls>10,'Road meshes not rendered');
      verifyPixels(gl);
      r.render(0,0,1);
      check(r.renderer.info.render.calls>10,'Top view empty');
      verifyPixels(gl);
      r.update({...snapshot,source_id:'simulation_camera_b'});
      r.render(45,48,1);
      r.renderer.domElement.dispatchEvent(new Event('webglcontextlost',{cancelable:true}));
      check(losses===1,'Context loss callback not invoked');
    } finally {r.dispose();r.dispose();}
    check(host.querySelectorAll('canvas').length===0,'Leaked canvas');
  }
  const r=new RoadRenderer(host,'simulation_camera',()=>{});
  r.update({...snapshot,pedestrians:[{...snapshot.pedestrians[0],id:'wait',x:570,y:126},{...snapshot.pedestrians[0],id:'cross',x:635,y:365,color:'#e5a35d'},{...snapshot.pedestrians[0],id:'south',x:700,y:674,direction:-1,color:'#9dc98b'}],vehicles:styles.map((vehicle_type,i)=>({...snapshot.vehicles[0],id:'demo'+i,vehicle_type,x:45+(i%4)*300,y:i<4?265:455,width:140+i*10,direction:i<4?1:-1}))});
  r.render(-25,48,.85);
  r.render(0,0,.5);
  check(r.renderer.info.render.triangles>=counts.reduce((a,b)=>a+b,0),'Full fleet draw missing');
  verifyPixels(r.renderer.getContext());
  r.render(-25,48,.85);
  result.textContent='MESH_RENDERER_PASS';
  window.addEventListener('pagehide',()=>r.dispose(),{once:true});
} catch(error) {result.textContent='MESH_RENDERER_FAIL: '+String(error);}
