import * as THREE from "three";
import type {PedestrianObservation} from "./pedestrianMotion";
import {HU01_HEIGHT,HU01_BONES,HU01_PARTS,HU01_COLORS} from "./pedestrianHU01";
type Pool={geometry:THREE.BufferGeometry[];users:number};
const pools=new WeakMap<THREE.BufferGeometry,Pool>();
export type PedestrianVisual={group:THREE.Group;materials:THREE.Material[];arms:THREE.Group[];legs:THREE.Group[];color:string;rig:THREE.Group;nodes:Map<string,THREE.Group>;pool:Pool;key:THREE.BufferGeometry;disposed:boolean};
function makeRing(p:typeof HU01_PARTS[number]){
  const v:number[]=[],f:number[]=[];
  for(const [y,xr,zr,zc] of p.rings)for(let i=0;i<p.n;i++){
    const t=i*2*Math.PI/p.n;v.push(p.xyz[0]+xr*Math.cos(t),p.xyz[1]+y,p.xyz[2]+zc+zr*Math.sin(t));
  }
  for(let j=0;j<p.rings.length-1;j++)for(let i=0;i<p.n;i++){
    const a=j*p.n+i,b=j*p.n+(i+1)%p.n,c=b+p.n,d=a+p.n;f.push(a,c,b,a,d,c);
  }
  const o=(p.rings.length-1)*p.n;
  for(let i=1;i<p.n-1;i++)f.push(0,i,i+1,o,o+i+1,o+i);
  const indexed=new THREE.BufferGeometry();indexed.setAttribute("position",new THREE.Float32BufferAttribute(v,3));indexed.setIndex(f);
  const g=indexed.toNonIndexed();indexed.dispose();g.computeVertexNormals();g.computeBoundingBox();return g;
}
/** Retain the existing 54 reference-pixel height and +X forward contract. Geometry is shared per renderer. */
export function makePedestrianVisual(p:PedestrianObservation,box:THREE.BoxGeometry,_round:THREE.SphereGeometry):PedestrianVisual {
  let pool=pools.get(box);
  if(!pool){pool={geometry:HU01_PARTS.map(makeRing),users:0};pools.set(box,pool);}
  pool.users++;
  const group=new THREE.Group();group.name=p.id;
  const rig=new THREE.Group();rig.name="HU-01";rig.rotation.y=Math.PI/2;rig.scale.setScalar(54/HU01_HEIGHT);group.add(rig);
  const nodes=new Map<string,THREE.Group>();
  for(const b of HU01_BONES){const g=new THREE.Group();g.name=b.name;g.position.set(...b.xyz);(b.parent?nodes.get(b.parent)!:rig).add(g);nodes.set(b.name,g);}
  const colors={...HU01_COLORS,shirt:p.color};
  const mats=Object.fromEntries(Object.entries(colors).map(([k,color])=>[k,new THREE.MeshStandardMaterial({color,roughness:.86,flatShading:true})]));
  HU01_PARTS.forEach((part,i)=>{const m=new THREE.Mesh(pool!.geometry[i],mats[part.mat]);m.name=part.name;nodes.get(part.bone)!.add(m);});
  const visual:PedestrianVisual={group,rig,nodes,materials:Object.values(mats),arms:["L","R"].map(k=>nodes.get("upper_arm_"+k)!),legs:["L","R"].map(k=>nodes.get("thigh_"+k)!),color:p.color,pool,key:box,disposed:false};
  setPedestrianGait(visual,0);return visual;
}
/** Existing observation-derived swing only; no time-driven locomotion or position mutation. */
export function setPedestrianGait(v:PedestrianVisual,swing:number){
  const s=Number.isFinite(swing)?Math.max(-1,Math.min(1,swing)):0;
  let lowest=Infinity;
  for(const [k,dir] of [["L",-1],["R",1]] as const){
    const x=s*dir,a=-.48*x,b=.75*Math.max(0,x),c=-.20*Math.max(0,x);
    v.nodes.get("thigh_"+k)!.rotation.x=a;v.nodes.get("shin_"+k)!.rotation.x=b;v.nodes.get("foot_"+k)!.rotation.x=c;
    v.nodes.get("upper_arm_"+k)!.rotation.x=.36*x;
    v.nodes.get("forearm_"+k)!.rotation.x=-.17*Math.abs(s)-.16*Math.max(0,x);
    // Compute the exact minimum of the approved shoe/sole vertices in rig coordinates.
    const y0=.875-.415*Math.cos(a)-.365*Math.cos(a+b),t=a+b+c;
    for(const p of HU01_PARTS)if(p.bone==="foot_"+k)for(const [y,,zr,zc] of p.rings)for(let i=0;i<p.n;i++){
      const z=zc+zr*Math.sin(i*2*Math.PI/p.n);
      lowest=Math.min(lowest,y0+y*Math.cos(t)-z*Math.sin(t));
    }
  }
  v.nodes.get("pelvis")!.position.y=.91-lowest;
}
export function disposePedestrianVisual(v:PedestrianVisual){
  if(v.disposed)return;v.disposed=true;v.group.removeFromParent();
  for(const m of v.materials)m.dispose();
  if(--v.pool.users===0){for(const g of v.pool.geometry)g.dispose();pools.delete(v.key);}
}
