import assert from 'node:assert/strict';

import * as THREE from 'three';
import {makePedestrianVisual,setPedestrianGait,disposePedestrianVisual} from '../src/components/pedestrianMeshes.ts';
import {makeSignalVisual} from '../src/components/signalMeshes.ts';
const box=new THREE.BoxGeometry(),round=new THREE.SphereGeometry();
const p={id:'p',x:620,y:126,direction:1,color:'#49a8ce'};
const near=(a,b)=>assert(Math.abs(a-b)<1e-4,a+' != '+b);
const a=makePedestrianVisual(p,box,round),b=makePedestrianVisual({...p,id:'q',color:'#cccccc'},box,round);
const meshes=v=>{const m=[];v.group.traverse(o=>{if(o.isMesh)m.push(o);});return m;};
assert.equal(meshes(a).length,26);
assert.equal(meshes(a).reduce((n,m)=>n+m.geometry.attributes.position.count/3,0),1560);
assert.equal(a.nodes.size,16);assert.equal(meshes(a)[0].geometry,meshes(b)[0].geometry);
assert.notEqual(meshes(a)[0].material,meshes(b)[0].material);
for(let i=-20;i<=20;i++){
  setPedestrianGait(a,i/20);
  const bound=new THREE.Box3().setFromObject(a.group,true);
  assert(Math.abs(bound.min.y)<.0001,'ground anchor '+i+': '+bound.min.y);
  assert(Number.isFinite(bound.max.y));
}
setPedestrianGait(a,0);near(new THREE.Box3().setFromObject(a.group,true).max.y,54);
let disposed=0;meshes(a)[0].geometry.addEventListener('dispose',()=>disposed++);
disposePedestrianVisual(a);assert.equal(disposed,0);disposePedestrianVisual(a);disposePedestrianVisual(b);assert.equal(disposed,1);
box.dispose();round.dispose();
for(const kind of ['vehicle','pedestrian']){
  const v=makeSignalVisual(kind);
  for(const state of kind==='vehicle'?['red','amber','green']:['red','green']){
    v.setAspect(state);
    let lit=new Set();v.group.traverse(o=>{if(o.isMesh&&o.material.emissive.getHex()!==0)lit.add(o.material);});
    assert.equal(lit.size,1);
    const aspect=v.group.getObjectByName(kind==='vehicle'?'aspect_'+state:'aspect_'+state+'_head');
    assert(aspect.material.emissive.getHex()!==0);
  }
  v.dispose();v.dispose();
}
console.log('[PASS] HU-01 geometry, ground alignment, shared geometry ownership, TL-01-R1 aspect isolation');
