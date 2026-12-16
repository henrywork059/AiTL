// Rebuild the checked-in design geometry; never load HTML or evaluate code in the application.
// Only trusted, version-controlled design viewers are evaluated by this offline developer tool.
import {readFileSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
function generateVehicleAssets(readSource){
 const source=n=>{const html=readSource(n),src=html.split("<script>")[1]?.split("const canvas=document.querySelector")[0];if(!src)throw Error("Invalid viewer "+n);return src;};
 const open=(n,plain)=>{let src=source(n);if(plain){const matches=src.match(/rgb\((?:h|col)\)\.map\(v=>v\*f\)/g);if(!matches?.length)throw Error("Missing shading anchor "+n);src=src.replace(/rgb\((h|col)\)\.map\(v=>v\*f\)/g,"rgb($1)");}return new Function(src+"\nreturn "+(n==="FLEET_CONCEPTS.html"?"{specs,meshFor}":"{mesh}")+";")();};
 const hatch="LP-H01-R2.html",suv="LP-U01.html",fleet="FLEET_CONCEPTS.html",f=open(fleet,false),plain=open(fleet,true);
 const expected={"LP-H01-R2":796,"LP-U01":886,"LP-S01":708,"LP-V01-R1":896,"LP-LG01-R1":936,"LP-T01":1004,"LP-B01":766,"LP-DB01-R1":1494};
 const jobs=[{id:"LP-H01-R2",file:hatch,paint:"#3679b2",L:200,W:80,build:(c)=>open(hatch,false).mesh(c),raw:c=>open(hatch,true).mesh(c)},{id:"LP-U01",file:suv,paint:"#477b5d",L:232,W:92,build:c=>open(suv,false).mesh(c),raw:c=>open(suv,true).mesh(c)},...f.specs.filter(s=>s.id!=="LP-DB01").map(s=>({id:s.id+(s.revision?"-"+s.revision:""),file:fleet,paint:s.paint,L:s.L,W:s.W,roof:s.kind==="hk-minibus",build:c=>f.meshFor(s,c),raw:c=>plain.meshFor(plain.specs.find(x=>x.id===s.id),c)}))];
 function b64(bytes){const chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let str="";for(let i=0;i<bytes.length;i+=3){const n=(bytes[i]<<16)|((bytes[i+1]??0)<<8)|(bytes[i+2]??0);str+=chars[(n>>>18)&63]+chars[(n>>>12)&63]+(i+1<bytes.length?chars[(n>>>6)&63]:"=")+(i+2<bytes.length?chars[n&63]:"=");}return str;}
 const out={};
 for(const j of jobs){
  const original=j.build(j.paint),a=j.raw(j.roof?"#159766":"#ffffff"),b=j.raw(j.roof?"#b72e36":"#ff0000");
  const n=original.count,offset=26*18;if(n!==expected[j.id]||a.count!==n||b.count!==n||original.vertices.length!==(n+26)*18)throw Error("Unexpected topology "+j.id);
  const pos=new DataView(new ArrayBuffer(n*9*4)),faces=new Uint8Array(n*4),min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];let tintCount=0;
  for(let t=0;t<n;t++){const i=offset+t*18,changed=[3,4,5].some(k=>a.vertices[i+k]!==b.vertices[i+k]);if(changed)tintCount++;
   for(let v=0;v<3;v++)for(let k=0;k<3;k++){const p=i+v*6+k,x=original.vertices[p];if(!Number.isFinite(x)||x!==a.vertices[p]||x!==b.vertices[p])throw Error("Position changed "+j.id);pos.setFloat32((t*9+v*3+k)*4,x,true);min[k]=Math.min(min[k],x);max[k]=Math.max(max[k],x);}
   for(let k=0;k<3;k++){const c=a.vertices[i+3+k];if(!Number.isFinite(c)||c<0||c>1)throw Error("Invalid color "+j.id);for(let v=1;v<3;v++)if(a.vertices[i+3+k+v*6]!==c)throw Error("Nonuniform face "+j.id);faces[t*4+k]=changed?255:Math.round(c*255);}faces[t*4+3]=changed?1:0;
  }
  if(!tintCount||tintCount===n||Math.abs(min[1])>1e-8)throw Error("Unexpected material/ground "+j.id);
  out[j.id]={source:j.file,triangles:n,nominalLength:j.L,nominalWidth:j.W,min,max,tintCount,positions:b64(new Uint8Array(pos.buffer)),faces:b64(faces)};
 }
 // Frozen reviewed R1 reference; no runtime asset request.
 const name="LP-DB01-R1.json", m=JSON.parse(readSource(name)), n=expected["LP-DB01-R1"];
 if(m.id!=="LP-DB01-R1"||m.front!=="+X"||m.up!=="+Y"||m.left!=="+Z"||m.positions.length!==n*9||m.faceColors.length!==n)throw Error("Invalid double-decker source");
 const pos=new DataView(new ArrayBuffer(n*36)), faces=new Uint8Array(n*4), min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity],keys=new Set();let tintCount=0;
 for(let t=0;t<n;t++){
  const p=m.positions.slice(t*9,t*9+9);
  if(p.some(x=>!Number.isFinite(x)))throw Error("Nonfinite double-decker coordinate");
  const a=p.slice(0,3),b=p.slice(3,6),c=p.slice(6,9),u=b.map((x,i)=>x-a[i]),v=c.map((x,i)=>x-a[i]);
  if(Math.hypot(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])<2e-8)throw Error("Degenerate double-decker face");
  const key=[a,b,c].map(x=>x.join(",")).sort().join("|");if(keys.has(key))throw Error("Duplicate double-decker face");keys.add(key);
  for(let k=0;k<9;k++){const x=p[k];pos.setFloat32((t*9+k)*4,x,true);min[k%3]=Math.min(min[k%3],x);max[k%3]=Math.max(max[k%3],x);}
  const col=m.faceColors[t];if(!/^#[0-9a-f]{6}$/i.test(col))throw Error("Invalid double-decker colour");
  const tint=col.toLowerCase()==="#cc3038";if(tint)tintCount++;
  for(let k=0;k<3;k++)faces[t*4+k]=tint?255:parseInt(col.slice(1+k*2,3+k*2),16);
  faces[t*4+3]=tint?1:0;
 }
 if(min[1]!==0||max[1]!==220||tintCount!==392||Math.abs(min[0]+300.15)>1e-5||Math.abs(max[0]-300.12)>1e-5||min[2]!==-74||max[2]!==74)throw Error("Unexpected double-decker bounds/materials");
 out["LP-DB01-R1"]={source:name,triangles:n,nominalLength:600,nominalWidth:127.5,min,max,tintCount,positions:b64(new Uint8Array(pos.buffer)),faces:b64(faces)};
 return out;
}
const designs=new URL('../../../../docs/vehicle-design/',import.meta.url);
const target=fileURLToPath(new URL('../src/components/vehicleModelAssets.ts',import.meta.url));
const assets=generateVehicleAssets(n=>readFileSync(new URL(n,designs),'utf8'));
const content="// Generated from the standalone vehicle designs by trials/exportVehicleAssets.mjs. Do not hand-edit.\nexport const VEHICLE_MODEL_ASSETS = "+JSON.stringify(assets,null,2)+" as const;\n";
if(process.argv.includes('--check')){assert.equal(readFileSync(target,'utf8').replace(/\r\n/g,'\n'),content);console.log('[PASS] Eight checked-in vehicle assets match design generators');}else{writeFileSync(target,content);console.log('Exported eight vehicle assets');}
