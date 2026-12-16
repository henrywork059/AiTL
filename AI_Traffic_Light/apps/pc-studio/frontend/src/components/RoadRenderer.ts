/** Read-only Three.js road presentation: no polling, controller, or simulation mutation. */
import * as THREE from 'three';
import { ROAD, roadSurfaces, worldPoint, cameraPose } from './roadGeometry';
import type { SimulationScene } from '../lib/remoteCameraApi';
import { VehicleMotion, mirroredYaw } from './vehicleMotion';
import { makeVehicleVisual, disposeVehicleVisual, vehicleSignature, VehicleGeometryPool, type VehicleVisual } from './vehicleMeshes';
import { PedestrianMotion } from './pedestrianMotion';
import { makeSignalVisual, type SignalVisual } from './signalMeshes';
import { makePedestrianVisual, setPedestrianGait, disposePedestrianVisual, type PedestrianVisual } from './pedestrianMeshes';

export class RoadRenderer {
  readonly renderer: THREE.WebGLRenderer;
  private readonly scene = new THREE.Scene();
  private readonly camera = new THREE.PerspectiveCamera(50, 1, 1, 6000);
  private readonly materials = new Set<THREE.Material>();
  private readonly geometry = new THREE.BoxGeometry(1,1,1);
  private readonly vehicleGeometry = new VehicleGeometryPool();
  private readonly pedestrianGeometry = new THREE.SphereGeometry(1,10,8);
  private readonly pedestrians = new Map<string,PedestrianVisual>();
  private readonly pedestrianMotion = new PedestrianMotion();
  private readonly vehicles = new Map<string,VehicleVisual>();
  private readonly motion = new VehicleMotion();
  private observationScope:string|null=null;
  private viewportWidth=0;
  private viewportHeight=0;
  private vehicleSignal?: SignalVisual;
  private pedestrianSignal?: SignalVisual;
  private closed = false;
  private failed = false;
  private readonly lost = (event: Event) => {
    event.preventDefault();
    this.failed = true;
    this.onFailure();
  };

  constructor(private readonly host: HTMLElement, private readonly sourceId: string, private readonly onFailure: () => void) {
    this.renderer = new THREE.WebGLRenderer({antialias: true, alpha: false});
    try {
      this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      this.renderer.domElement.addEventListener('webglcontextlost', this.lost);
      this.renderer.domElement.style.width = '100%';
      this.renderer.domElement.style.height = '100%';
      this.renderer.domElement.style.display = 'block';
      this.host.appendChild(this.renderer.domElement);
      this.scene.background = new THREE.Color(0x23313c);
      this.scene.add(new THREE.HemisphereLight(0xe8f3ff,0x545c50,2));
      const sun = new THREE.DirectionalLight(0xfff5e6,2.1);
      sun.position.set(-500,900,350);
      this.scene.add(sun);
      for (const s of roadSurfaces()) {
        const p=worldPoint(s.x+s.width/2,s.y+s.height/2,this.sourceId);
        const h=s.kind==='pavement'?6:1;
        this.box(this.scene,p.x,s.elevation-h/2,p.z,s.width,h,s.height,this.material(s.color));
      }
      this.vehicleSignal=this.signal(ROAD.width*.36,ROAD.height*.26,"vehicle");
      this.pedestrianSignal=this.signal(ROAD.width*.61,ROAD.height*.88,"pedestrian");
    } catch (error) {
      this.dispose();
      throw error;
    }
  }
  private material(color:number|string) {
    const mat=new THREE.MeshStandardMaterial({color,roughness:.85});
    this.materials.add(mat);
    return mat;
  }
  private box(parent:THREE.Object3D,x:number,y:number,z:number,w:number,h:number,d:number,material:THREE.Material) {
    const mesh=new THREE.Mesh(this.geometry,material);
    mesh.position.set(x,y,z);
    mesh.scale.set(w,h,d);
    parent.add(mesh);
    return mesh;
  }
  private signal(x:number,y:number,kind:"vehicle"|"pedestrian") {
    const p=worldPoint(x,y,this.sourceId),visual=makeSignalVisual(kind);
    visual.group.scale.setScalar(54/1.753);
    visual.group.position.set(p.x,y<ROAD.top||y>=ROAD.bottom?6:0,p.z);
    visual.group.rotation.y=mirroredYaw(kind==="vehicle"?Math.PI:-Math.PI/2,this.sourceId)-Math.PI/2;
    this.scene.add(visual.group);return visual;
  }
  private clearPedestrians() {
    for(const visual of this.pedestrians.values())disposePedestrianVisual(visual);
    this.pedestrians.clear();this.pedestrianMotion.clear();
  }
  private clearVehicles() {
    for(const visual of this.vehicles.values())disposeVehicleVisual(visual);
    this.vehicles.clear();
    this.motion.clear();
  }
  isAnimating(now=performance.now()) {return !this.closed&&!this.failed&&(this.motion.isAnimating(now)||this.pedestrianMotion.isAnimating(now));}
  update(snapshot: SimulationScene | null, now=performance.now()) {
    if(this.closed||this.failed)return;
    const s=snapshot?.source_id===this.sourceId?snapshot:null;
    // Display existing observed indications only; absent/conflicting observations are dark.
    const signal=s?.signal;
    const valid=signal&&typeof signal.vehicle_go==="boolean"&&typeof signal.pedestrian_walk==="boolean"&&!(signal.vehicle_go&&signal.pedestrian_walk);
    this.vehicleSignal?.setAspect(!valid?null:signal.vehicle_go?"green":signal.phase==="vehicle_yellow"?"amber":"red");
    this.pedestrianSignal?.setAspect(!valid?null:signal.pedestrian_walk?"green":"red");
    if(!s){this.observationScope=null;this.clearVehicles();this.clearPedestrians();return;}
    const scope=s.observation?`${s.observation.epoch}:${s.observation.generation}`:'';
    if(this.observationScope!==scope){this.clearVehicles();this.clearPedestrians();this.observationScope=scope;}
    this.motion.update(s,now);
    const live=new Set<string>();
    for(const v of s.vehicles) {
      if(!this.motion.pose(v.id,now))continue;
      live.add(v.id);
      let visual=this.vehicles.get(v.id);
      if(visual&&visual.signature!==vehicleSignature(v)){disposeVehicleVisual(visual);this.vehicles.delete(v.id);visual=undefined;}
      if(!visual){visual=makeVehicleVisual(v,this.vehicleGeometry);this.vehicles.set(v.id,visual);this.scene.add(visual.group);}
    }
    for(const [id,visual] of this.vehicles)if(!live.has(id)){disposeVehicleVisual(visual);this.vehicles.delete(id);}
    this.pedestrianMotion.update(s,now);
    const people=new Set<string>();
    for(const person of s.pedestrians){
      if(!this.pedestrianMotion.pose(person.id,now))continue;
      people.add(person.id);
      let visual=this.pedestrians.get(person.id);
      if(visual&&visual.color!==person.color){disposePedestrianVisual(visual);this.pedestrians.delete(person.id);visual=undefined;}
      if(!visual){visual=makePedestrianVisual(person,this.geometry,this.pedestrianGeometry);this.pedestrians.set(person.id,visual);this.scene.add(visual.group);}
    }
    for(const [id,visual] of this.pedestrians)if(!people.has(id)){disposePedestrianVisual(visual);this.pedestrians.delete(id);}
  }
  render(orbit:number,pitch:number,zoom:number,now=performance.now()) {
    if(this.closed||this.failed)return;
    const w=Math.max(1,this.host.clientWidth),h=Math.max(1,this.host.clientHeight);
    if(w!==this.viewportWidth||h!==this.viewportHeight){this.renderer.setSize(w,h,false);this.viewportWidth=w;this.viewportHeight=h;}
    for(const [id,visual] of this.vehicles){const pose=this.motion.pose(id,now);if(pose){const p=worldPoint(pose.x,pose.y,this.sourceId);visual.group.position.set(p.x,0,p.z);visual.group.rotation.y=mirroredYaw(pose.heading,this.sourceId);}}
    for(const [id,visual] of this.pedestrians){
      const pose=this.pedestrianMotion.pose(id,now);
      if(pose){
        const p=worldPoint(pose.x,pose.y,this.sourceId);
        visual.group.position.set(p.x,pose.y<ROAD.top||pose.y>=ROAD.bottom?6:0,p.z);
        visual.group.rotation.y=mirroredYaw(pose.direction*Math.PI/2,this.sourceId);
        setPedestrianGait(visual,pose.swing);
      }
    }
    this.camera.aspect=w/h;
    const p=cameraPose(orbit,pitch,zoom);
    this.camera.position.set(p.x,p.y,p.z);
    this.camera.up.set(p.upX,0,p.upZ);
    this.camera.lookAt(0,0,0);
    this.camera.updateProjectionMatrix();
    this.renderer.render(this.scene,this.camera);
  }
  dispose() {
    if(this.closed)return;
    this.closed=true;
    this.renderer.domElement.removeEventListener('webglcontextlost',this.lost);
    this.clearPedestrians();
    this.clearVehicles();
    this.vehicleSignal?.dispose();this.pedestrianSignal?.dispose();
    this.scene.clear();
    this.vehicleGeometry.dispose();
    this.geometry.dispose();
    this.pedestrianGeometry.dispose();
    for(const mat of this.materials)mat.dispose();
    this.materials.clear();
    this.renderer.dispose();
    this.renderer.forceContextLoss();
    this.renderer.domElement.remove();
  }
}
