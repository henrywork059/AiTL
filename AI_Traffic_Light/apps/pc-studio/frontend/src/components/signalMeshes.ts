/** TL-01-R1 procedural presentation only. +Z forward, Y up, metres. */
import * as THREE from "three";
export type SignalAspect="red"|"amber"|"green";
export type SignalVisual={group:THREE.Group;setAspect:(state:SignalAspect|null)=>void;dispose:()=>void};
const PALETTE={pole:0x777e80,base:0x626a6d,housing:0x252a2c,border:0xc8c9c3,board:0x191d20,rim:0x101416,yellow:0xe5b62c,button:0x454b4b};
const ON={red:0xff373f,amber:0xffb326,green:0x28ed83},OFF={red:0x421d22,amber:0x4c3519,green:0x163d2e};
export function makeSignalVisual(kind:"vehicle"|"pedestrian"):SignalVisual{
  const group=new THREE.Group();group.name="TL-01-R1-"+kind;
  const geometries:THREE.BufferGeometry[]=[],materials:THREE.MeshStandardMaterial[]=[];
  const material=(color:number)=>{const m=new THREE.MeshStandardMaterial({color,roughness:.72,flatShading:true});materials.push(m);return m;};
  const mats=Object.fromEntries(Object.entries(PALETTE).map(([k,c])=>[k,material(c)])) as Record<keyof typeof PALETTE,THREE.MeshStandardMaterial>;
  const lamps=new Map<SignalAspect,THREE.MeshStandardMaterial>();
  const part=(name:string,g:THREE.BufferGeometry,m:THREE.Material,x:number,y:number,z:number)=>{geometries.push(g);const mesh=new THREE.Mesh(g,m);mesh.name=name;mesh.position.set(x,y,z);group.add(mesh);return mesh;};
  const box=(n:string,x:number,y:number,z:number,w:number,h:number,d:number,m:THREE.Material)=>part(n,new THREE.BoxGeometry(w,h,d),m,x,y,z);
  const cyl=(n:string,x:number,y:number,z:number,r:number,h:number,m:THREE.Material,axis=new THREE.Vector3(0,1,0),segments=16)=>{
    const mesh=part(n,new THREE.CylinderGeometry(r,r,h,segments),m,x,y,z);mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),axis);return mesh;
  };
  const forward=new THREE.Vector3(0,0,1);
  const hood=(n:string,y:number,z:number,r:number,d:number)=>{
    const v:number[]=[],f:number[]=[];
    for(const [rad,front] of [[r,0],[r+.018,0],[r,1],[r+.018,1]])for(let i=0;i<=12;i++){
      const q=-Math.PI/12+(Math.PI+Math.PI/6)*i/12;v.push(rad*Math.cos(q),y+rad*Math.sin(q),z+front*d*(.58+.42*Math.max(0,Math.sin(q))));
    }
    const quad=(a:number,b:number,c:number,d:number)=>f.push(a,b,c,a,c,d);
    for(let i=0;i<12;i++)for(const [a,b] of [[0,2],[1,3],[0,1],[2,3]])quad(a*13+i,a*13+i+1,b*13+i+1,b*13+i);
    for(const i of [0,12])quad(i,13+i,39+i,26+i);
    const g=new THREE.BufferGeometry();g.setAttribute("position",new THREE.Float32BufferAttribute(v,3));g.setIndex(f);g.computeVertexNormals();
    // Closed visor surfaces use two-sided rendering, as in the approved R1 preview.
    mats.housing.side=THREE.DoubleSide;part(n,g,mats.housing,0,0,0);
  };
  const h=kind==="vehicle"?3.45:2.80;
  cyl("pole",0,h/2,0,.065,h,mats.pole);cyl("base",0,.075,0,.09,.15,mats.base);cyl("cap",0,h+.015,0,.067,.03,mats.pole);
  if(kind==="vehicle"){
    const y=2.94;
    box("upper_mount",0,3.31,.135,.13,.10,.22,mats.base);box("lower_mount",0,2.56,.135,.13,.10,.22,mats.base);
    box("backboard_border",0,y,.226,.46,1.12,.035,mats.border);box("backboard",0,y,.25,.425,1.085,.035,mats.board);box("housing",0,y,.34,.31,.99,.155,mats.housing);
    for(const [n,dy] of [["red",.315],["amber",0],["green",-.315]] as const){const cy=y+dy,m=material(OFF[n]);lamps.set(n,m);cyl(n+"_bezel",0,cy,.427,.127,.035,mats.rim,forward);cyl("aspect_"+n,0,cy,.449,.103,.018,m,forward);hood(n+"_visor",cy,.445,.121,.15);}
  }else{
    const y=2.39;
    box("upper_mount",0,2.69,.128,.13,.09,.20,mats.base);box("lower_mount",0,2.10,.128,.13,.09,.20,mats.base);box("housing",0,y,.275,.37,.74,.19,mats.housing);
    for(const [n,dy] of [["red",.181],["green",-.181]] as const){
      const cy=y+dy,m=material(OFF[n]);lamps.set(n,m);cyl(n+"_bezel",0,cy,.378,.165,.025,mats.rim,forward);cyl(n+"_lens",0,cy,.395,.145,.014,material(OFF[n]),forward);
      cyl("aspect_"+n+"_head",0,cy+.089,.409,.024,.009,m,forward,12);
      const strokes=n==="green"?[[.012,.052,-.012,-.023],[.008,.038,-.05,.002],[.008,.038,.059,.012],[-.012,-.023,.041,-.095],[-.012,-.023,-.069,-.076]]:[[0,.051,0,-.025],[0,.04,-.048,-.004],[0,.04,.048,-.004],[0,-.019,-.029,-.092],[0,-.019,.029,-.092]];
      strokes.forEach(([x1,y1,x2,y2],i)=>{const d=new THREE.Vector3(x2-x1,y2-y1,0);cyl("aspect_"+n+"_stroke_"+i,(x1+x2)/2,cy+(y1+y2)/2,.409,.012,d.length(),m,d.normalize(),8);});
      hood(n+"_visor",cy,.394,.163,.145);
    }
    box("tactile_case",0,1.08,.102,.145,.22,.13,mats.yellow);box("tactile_face",0,1.10,.173,.107,.12,.018,mats.button);cyl("request_button",0,1.07,.188,.031,.012,mats.yellow,forward);
  }
  let disposed=false;
  const setAspect=(state:SignalAspect|null)=>{for(const [aspect,m] of lamps){const active=aspect===state;m.color.set(active?ON[aspect]:OFF[aspect]);m.emissive.set(active?ON[aspect]:0);m.emissiveIntensity=active?.7:0;}};
  setAspect(null);
  return {group,setAspect,dispose(){if(disposed)return;disposed=true;group.removeFromParent();for(const g of geometries)g.dispose();for(const m of materials)m.dispose();}};
}
