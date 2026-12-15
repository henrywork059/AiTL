const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const THREE=require('three');
const root=path.resolve(__dirname,'..');
execFileSync(process.execPath,[path.join(root,'trials/exportVehicleAssets.mjs'),'--check'],{stdio:'inherit'});
// Keep module resolution inside the frontend so the installed real Three.js types and runtime are used.
const tmp=fs.mkdtempSync(path.join(root,'.vehicle-mesh-test-'));
try{
 for(const name of ['vehicleMeshes.ts','vehicleModelAssets.ts','vehicleMotion.ts'])fs.copyFileSync(path.join(root,'src/components',name),path.join(tmp,name));
 fs.writeFileSync(path.join(tmp,'package.json'),JSON.stringify({type:'commonjs'}));
 fs.writeFileSync(path.join(tmp,'tsconfig.json'),JSON.stringify({compilerOptions:{target:'ES2021',module:'NodeNext',moduleResolution:'NodeNext',lib:['ES2021','DOM'],strict:true,skipLibCheck:true,verbatimModuleSyntax:false,types:[],noEmitOnError:true,outDir:'dist'},include:['*.ts']}));
 execFileSync(process.execPath,[path.join(root,'node_modules/typescript/bin/tsc'),'--project',path.join(tmp,'tsconfig.json')],{stdio:'inherit'});
 const {VehicleGeometryPool,makeVehicleVisual,disposeVehicleVisual,selectVehicleModel,vehiclePaint,vehicleSignature}=require(path.join(tmp,'dist/vehicleMeshes.js'));
 const mapping={hatchback:['LP-H01-R2',796],suv:['LP-U01',886],sedan:['LP-S01',708],minibus:['LP-V01-R1',896],light_goods_vehicle:['LP-LG01-R1',936],truck:['LP-T01',1004],single_decker_bus:['LP-B01',766],double_decker_bus:['LP-DB01',1156]};
 const pool=new VehicleGeometryPool(),scene=new THREE.Scene(),near=(a,b)=>assert(Math.abs(a-b)<1e-4,a+' != '+b),base={id:'vehicle-1',x:0,y:0,width:145,direction:1,vehicle_type:'car',color:'#aabbcc'};
 let geometryDisposals=0,materialDisposals=0;
 for(const [type,[model,count]] of Object.entries(mapping)){
   const v={...base,vehicle_type:type};Object.freeze(v);
   const a=makeVehicleVisual(v,pool),b=makeVehicleVisual({...v,id:'vehicle-2',color:'#123456'},pool);
   assert.equal(a.modelId,model);assert.equal(a.group.children.length,1);
   const mesh=a.group.children[0],geometry=mesh.geometry;
   assert.equal(geometry,b.group.children[0].geometry);assert.notEqual(a.materials[0],b.materials[0]);
   assert.equal(geometry.attributes.position.count,count*3);
   assert.equal(geometry.groups.length,2);assert.equal(geometry.groups.reduce((sum,g)=>sum+g.count,0),count*3);
   for(const key of ['position','normal','color'])assert(Array.from(geometry.attributes[key].array).every(Number.isFinite));
   const bounds=new THREE.Box3().setFromObject(a.group),size=bounds.getSize(new THREE.Vector3());
   near(size.x,145);near(size.z,a.depth);near(bounds.min.y,0);
   a.group.scale.set(80/145,20/a.depth,20/a.depth);
   const nativeBounds=new THREE.Box3().setFromObject(a.group),nativeSize=nativeBounds.getSize(new THREE.Vector3());near(nativeSize.x,80);near(nativeSize.z,20);near(nativeBounds.min.y,0);
   assert.equal(a.signature,vehicleSignature(v));
   geometry.addEventListener('dispose',()=>geometryDisposals++);
   for(const visual of [a,b]){scene.add(visual.group);for(const m of visual.materials)m.addEventListener('dispose',()=>materialDisposals++);disposeVehicleVisual(visual);assert.equal(visual.group.parent,null);}
   assert.equal(geometryDisposals,0);
 }
 assert.equal(materialDisposals,32);
 for(const type of ['car','bus','van']){
   const choices=new Set(),paints=new Set();
   for(let i=0;i<40;i++){const v={...base,id:'slot-'+i,vehicle_type:type};choices.add(selectVehicleModel(v));paints.add(vehiclePaint(v,selectVehicleModel(v)));assert.equal(selectVehicleModel({...v,x:99,direction:-1}),selectVehicleModel(v));}
   assert.equal(choices.size,type==='van'?1:2);if(type==='van')assert.equal(paints.size,2);
 }
 assert.equal(selectVehicleModel({...base,vehicle_type:'unknown'}),'LP-H01-R2');
 pool.dispose();pool.dispose();assert.equal(geometryDisposals,8);assert.throws(()=>pool.get('LP-H01-R2'));
 const road=fs.readFileSync(path.join(root,'src/components/RoadRenderer.ts'),'utf8'),native=fs.readFileSync(path.join(root,'src/components/NativeRoadRenderer.ts'),'utf8');
 assert(road.includes('makeVehicleVisual(v,this.vehicleGeometry)')&&road.includes('this.vehicleGeometry.dispose()'));
 assert(native.includes('this.vehicleGeometry.dispose()')&&native.includes('},this.vehicleGeometry)'));
 console.log('[PASS] All eight exact triangle counts, geometry sharing, materials, stable variants, ground/footprint scaling, disposal and both renderer wiring guards');
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
