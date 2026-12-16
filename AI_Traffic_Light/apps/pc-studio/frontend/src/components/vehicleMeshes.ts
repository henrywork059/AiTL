import * as THREE from "three";
import type { VehicleObservation } from "./vehicleMotion";
import { VEHICLE_MODEL_ASSETS } from "./vehicleModelAssets";

export type VehicleModelId = keyof typeof VEHICLE_MODEL_ASSETS;
export type VehicleVisual = { group: THREE.Group; materials: THREE.Material[]; signature: string; modelId: VehicleModelId; depth: number };
const DEPTH = {car:58,suv:64,van:70,bus:78,goods:78,truck:78} as const;
const hash = (id:string) => { let h=2166136261; for(let i=0;i<id.length;i++)h=Math.imul(h^id.charCodeAt(i),16777619);h=Math.imul(h^(h>>>16),0x85ebca6b);return (h^(h>>>13))>>>0; };
/** Presentation variants only; never change the observation's type or its motion/priority. */
export function selectVehicleModel(v: Pick<VehicleObservation,"id"|"vehicle_type">): VehicleModelId {
  switch(v.vehicle_type.toLowerCase()){
    case "car": return hash(v.id)%2 ? "LP-S01" : "LP-H01-R2";
    case "hatchback": return "LP-H01-R2";
    case "sedan": return "LP-S01";
    case "suv": return "LP-U01";
    case "van": case "minibus": case "public_light_bus": return "LP-V01-R1";
    case "light_goods_vehicle": case "lgv": return "LP-LG01-R1";
    case "truck": case "heavy_goods_vehicle": case "hgv": return "LP-T01";
    case "bus": return hash(v.id)%2 ? "LP-DB01-R1" : "LP-B01";
    case "single_decker_bus": return "LP-B01";
    case "double_decker_bus": return "LP-DB01-R1";
    default:return "LP-H01-R2";
  }
}
export function vehicleVisualDepth(model:VehicleModelId):number{
  switch(model){
    case "LP-U01":return DEPTH.suv;
    case "LP-V01-R1":return DEPTH.van;
    case "LP-LG01-R1":return DEPTH.goods;
    case "LP-T01":return DEPTH.truck;
    case "LP-B01":case "LP-DB01-R1":return DEPTH.bus;
    default:return DEPTH.car;
  }
}
export const vehicleSignature=(v:VehicleObservation)=>JSON.stringify([selectVehicleModel(v),v.vehicle_type,v.width,v.color]);
export function vehiclePaint(v:VehicleObservation,model:VehicleModelId):string {
  if(model==="LP-V01-R1")return hash(v.id)%2 ? "#b72e36" : "#159766";
  return /^#[0-9a-f]{6}$/i.test(v.color)?v.color:"#3679b2";
}
const bytes=(s:string)=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));

/** Renderer-owned cache. Only eight possible geometries, independent of colors or agent IDs. */
export class VehicleGeometryPool {
  private geometries=new Map<VehicleModelId,THREE.BufferGeometry>();
  private disposed=false;
  get(id:VehicleModelId):THREE.BufferGeometry {
    if(this.disposed)throw new Error("Vehicle geometry pool already disposed");
    const cached=this.geometries.get(id);if(cached)return cached;
    const a=VEHICLE_MODEL_ASSETS[id],p=bytes(a.positions),f=bytes(a.faces);
    if(p.byteLength!==a.triangles*36||f.byteLength!==a.triangles*4)throw new Error("Invalid vehicle asset "+id);
    const view=new DataView(p.buffer,p.byteOffset,p.byteLength);
    const positions=new Float32Array(a.triangles*9),colors=new Float32Array(a.triangles*9);
    const mid=(a.min[0]+a.max[0])/2, length=a.max[0]-a.min[0], width=a.max[2]-a.min[2];
    // Normalize full visible bounds, including mirrors, to the existing nominal road footprint.
    // Height follows lateral scale; no new world-unit or detector-box calibration.
    const zmid=(a.min[2]+a.max[2])/2, col=new THREE.Color();
    let j=0;const counts=[0,0];
    // Group fixed and tintable faces contiguously: at most two draw calls per vehicle.
    for(const role of [0,1])for(let t=0;t<a.triangles;t++){
      if(f[t*4+3]!==role)continue;
      col.setRGB(f[t*4]/255,f[t*4+1]/255,f[t*4+2]/255,THREE.SRGBColorSpace);
      for(let k=0;k<3;k++){
        const o=(t*9+k*3)*4;
        positions[j]=(view.getFloat32(o,true)-mid)/length;
        positions[j+1]=(view.getFloat32(o+4,true)-a.min[1])/width;
        positions[j+2]=(view.getFloat32(o+8,true)-zmid)/width;
        colors[j]=col.r;colors[j+1]=col.g;colors[j+2]=col.b;j+=3;
      }
      counts[role]+=3;
    }
    if(j!==positions.length||positions.some(x=>!Number.isFinite(x)))throw new Error("Invalid vehicle coordinates "+id);
    const g=new THREE.BufferGeometry();
    try {
      g.setAttribute("position",new THREE.BufferAttribute(positions,3));
      g.setAttribute("color",new THREE.BufferAttribute(colors,3));g.computeVertexNormals();
      g.addGroup(0,counts[0],0);g.addGroup(counts[0],counts[1],1);
      g.computeBoundingBox();g.computeBoundingSphere();g.name=id;
      this.geometries.set(id,g);return g;
    }catch(error){g.dispose();throw error;}
  }
  dispose(){if(this.disposed)return;this.disposed=true;for(const g of this.geometries.values())g.dispose();this.geometries.clear();}
}
/** Ground y=0, front +X. Each vehicle owns materials; renderer owns geometry. */
export function makeVehicleVisual(v:VehicleObservation,pool:VehicleGeometryPool):VehicleVisual{
  const modelId=selectVehicleModel(v),geometry=pool.get(modelId),depth=vehicleVisualDepth(modelId);
  const group=new THREE.Group();group.name=v.id;
  const materials:THREE.Material[]=[];
  // DoubleSide matches the reference software viewer's treatment of open/detail surfaces.
  // The models are neutral-pose visual assets, not certified solid collision meshes.
  const material=(color:string|number)=>{const m=new THREE.MeshStandardMaterial({color,vertexColors:true,roughness:1,metalness:0,flatShading:true,side:THREE.DoubleSide});materials.push(m);return m;};
  try{
    const mesh=new THREE.Mesh(geometry,[material(0xffffff),material(vehiclePaint(v,modelId))]);
    mesh.name=modelId;mesh.scale.set(v.width,depth,depth);group.add(mesh);
    return {group,materials,signature:vehicleSignature(v),modelId,depth};
  }catch(error){for(const m of materials)m.dispose();throw error;}
}
export function disposeVehicleVisual(visual:VehicleVisual){
  visual.group.removeFromParent();for(const m of visual.materials)m.dispose();
}
