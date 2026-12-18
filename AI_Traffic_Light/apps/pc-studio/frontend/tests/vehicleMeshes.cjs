const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const THREE=require('three');
const root=path.resolve(__dirname,'..');
execFileSync(process.execPath,[path.join(root,'trials/exportVehicleAssets.mjs'),'--check'],{stdio:'inherit'});
// Keep module resolution inside the frontend so the installed real Three.js types and runtime are used.
const tmp=fs.mkdtempSync(path.join(root,'.vehicle-mesh-test-'));
try{
 for(const name of ['vehicleMeshes.ts','vehicleModelAssets.ts','vehicleMotion.ts','signalMeshes.ts','pedestrianMeshes.ts','pedestrianMotion.ts'])fs.copyFileSync(path.join(root,'src/components',name),path.join(tmp,name));
 fs.writeFileSync(path.join(tmp,'package.json'),JSON.stringify({type:'commonjs'}));
 fs.writeFileSync(path.join(tmp,'tsconfig.json'),JSON.stringify({compilerOptions:{target:'ES2021',module:'NodeNext',moduleResolution:'NodeNext',lib:['ES2021','DOM'],strict:true,skipLibCheck:true,verbatimModuleSyntax:false,types:[],noEmitOnError:true,outDir:'dist'},include:['*.ts']}));
 execFileSync(process.execPath,[path.join(root,'node_modules/typescript/bin/tsc'),'--project',path.join(tmp,'tsconfig.json')],{stdio:'inherit'});
 const {VehicleGeometryPool,makeVehicleVisual,disposeVehicleVisual,selectVehicleModel,vehiclePaint,vehicleSignature}=require(path.join(tmp,'dist/vehicleMeshes.js'));
 const {makeSignalVisual}=require(path.join(tmp,'dist/signalMeshes.js'));
 const {makePedestrianVisual,setPedestrianGait,disposePedestrianVisual}=require(path.join(tmp,'dist/pedestrianMeshes.js'));
 const mapping={hatchback:['LP-H01-R2',796],suv:['LP-U01',886],sedan:['LP-S01',708],minibus:['LP-V01-R1',896],light_goods_vehicle:['LP-LG01-R1',936],double_decker_bus:['LP-DB01-R1',1494]};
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
 assert.equal(materialDisposals,24);
 for(const type of ['car','bus','van']){
   const choices=new Set(),paints=new Set();
   for(let i=0;i<40;i++){const v={...base,id:'slot-'+i,vehicle_type:type};choices.add(selectVehicleModel(v));paints.add(vehiclePaint(v,selectVehicleModel(v)));assert.equal(selectVehicleModel({...v,x:99,direction:-1}),selectVehicleModel(v));}
   assert.equal(choices.size,type==='car'?2:1);if(type==='van')assert.equal(paints.size,2);
 }
 assert.equal(selectVehicleModel({...base,vehicle_type:'double_decker_bus'}),'LP-DB01-R1');
 const busModels=new Set(Array.from({length:40},(_,i)=>selectVehicleModel({...base,id:'bus-'+i,vehicle_type:'bus'})));
 assert.deepEqual([...busModels],['LP-DB01-R1']);
 for(const type of ['truck','heavy_goods_vehicle','hgv'])assert.equal(selectVehicleModel({...base,vehicle_type:type}),'LP-LG01-R1');
 for(const type of ['bus','single_decker_bus','double_decker_bus'])assert.equal(selectVehicleModel({...base,vehicle_type:type}),'LP-DB01-R1');
 const assets=require(path.join(tmp,'dist/vehicleModelAssets.js')).VEHICLE_MODEL_ASSETS;
 assert.deepEqual(Object.keys(assets).sort(),Object.values(mapping).map(([id])=>id).sort());
 assert.equal(Object.values(assets).reduce((n,a)=>n+a.triangles,0),5716);
 assert.equal(selectVehicleModel({...base,vehicle_type:'unknown'}),'LP-H01-R2');
 pool.dispose();pool.dispose();assert.equal(geometryDisposals,6);assert.throws(()=>pool.get('LP-H01-R2'));
 const road=fs.readFileSync(path.join(root,'src/components/RoadRenderer.ts'),'utf8'),native=fs.readFileSync(path.join(root,'src/components/NativeRoadRenderer.ts'),'utf8');
 // The actual MD-01 binary is a metre-scale concept with one optical aperture;
 // inspect its glTF structure without substituting a procedural box asset.
 const device=fs.readFileSync(path.join(root,'public/models/MD-01.glb'));
 assert.equal(device.toString('ascii',0,4),'glTF');assert.equal(device.readUInt32LE(4),2);
 assert.equal(device.readUInt32LE(8),device.length);
 const document=JSON.parse(device.toString('utf8',20,20+device.readUInt32LE(12)).trim());
 const deviceNames=new Set(document.nodes.map(n=>n.name));
 for(const name of ['front_cover','rear_shell','camera_glass','expansion_blank','pole_adapter_plate'])assert(deviceNames.has(name));
 assert.equal((document.textures||[]).length,0);
 const map=fs.readFileSync(path.join(root,'src/components/network/NetworkMapRenderer.ts'),'utf8');
 assert(map.includes('models/MD-01.glb')&&map.includes('this.deviceAsset.clone(true)')&&map.includes('this.disposeDeviceAsset(this.deviceAsset)'));
 assert(road.includes('makeVehicleVisual(v,this.vehicleGeometry)')&&road.includes('this.vehicleGeometry.dispose()'));
 assert(native.includes('this.vehicleGeometry.dispose()')&&native.includes('},this.vehicleGeometry)'));
 const pedestrianBox=new THREE.BoxGeometry(1,1,1),pedestrianSphere=new THREE.SphereGeometry(1,10,8);
 const person=makePedestrianVisual({id:'person',x:0,y:0,direction:1,color:'#778899'},pedestrianBox,pedestrianSphere);
 scene.add(person.group);assert.equal(person.arms.length,2);assert.equal(person.legs.length,2);
 setPedestrianGait(person,1);assert.notEqual(person.legs[0].rotation.z,person.legs[1].rotation.z);
 let personMaterialsDisposed=0;for(const m of person.materials)m.addEventListener('dispose',()=>personMaterialsDisposed++);
 disposePedestrianVisual(person);assert.equal(person.group.parent,null);assert.equal(personMaterialsDisposed,person.materials.length);
 pedestrianBox.dispose();pedestrianSphere.dispose();
 for(const kind of ['vehicle','pedestrian']){
   const visual=makeSignalVisual(kind),meshList=[];
   scene.add(visual.group);
   visual.group.traverse(o=>{if(o.isMesh)meshList.push(o);});
   assert(meshList.length>10);
   const bounds=new THREE.Box3().setFromObject(visual.group);
   near(bounds.min.y,0);assert(Number.isFinite(bounds.max.y));near(bounds.max.y,kind==='vehicle'?3.50:2.83);
   for(const state of [null,...(kind==='vehicle'?['red','amber','green']:['red','green'])]){
     visual.setAspect(state);
     const lit=new Set(meshList.filter(m=>m.material.emissive.getHex()!==0).map(m=>m.material));
     assert.equal(lit.size,state===null?0:1);
     if(state!==null)assert(visual.group.getObjectByName('aspect_'+state+(kind==='pedestrian'?'_head':'')).material.emissive.getHex()!==0);
   }
   for(const m of meshList)assert(Array.from(m.geometry.attributes.position.array).every(Number.isFinite));
   const geometries=new Set(meshList.map(m=>m.geometry)),materials=new Set(meshList.map(m=>m.material));
   let gd=0,md=0;for(const g of geometries)g.addEventListener('dispose',()=>gd++);for(const m of materials)m.addEventListener('dispose',()=>md++);
   visual.dispose();visual.dispose();assert.equal(gd,geometries.size);assert.equal(md,materials.size);assert.equal(visual.group.parent,null);
 }
 assert(road.includes('makeSignalVisual(kind)')&&road.includes('this.vehicleSignal?.setAspect')&&road.includes('this.pedestrianSignal?.dispose()'));
 console.log('[PASS] TL-01-R1 ground alignment, finite geometry, isolated aspects, dark unavailable state and disposal');
 console.log('[PASS] All six exact triangle counts, geometry sharing, materials, stable variants, ground/footprint scaling, disposal and both renderer wiring guards');
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
