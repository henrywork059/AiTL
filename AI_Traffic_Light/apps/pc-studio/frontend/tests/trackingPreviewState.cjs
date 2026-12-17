const assert = require('node:assert/strict');
const fs = require('node:fs'); const path = require('node:path'); const os = require('node:os');
const { execFileSync } = require('node:child_process');
const temporary = fs.mkdtempSync(path.join(os.tmpdir(), 'mesh-tracking-preview-'));
try {
  for (const name of ['lib/trackingPreviewState.ts', 'types/experimentalTracking.ts']) {
    const target = path.join(temporary, 'src', name); fs.mkdirSync(path.dirname(target), {recursive:true}); fs.copyFileSync(path.join(__dirname,'../src',name),target);
  }
  fs.writeFileSync(path.join(temporary,'package.json'),JSON.stringify({type:'commonjs'}));
  fs.writeFileSync(path.join(temporary,'tsconfig.json'),JSON.stringify({compilerOptions:{target:'ES2021',module:'NodeNext',moduleResolution:'NodeNext',strict:true,verbatimModuleSyntax:false,types:[],skipLibCheck:true,rootDir:'src',outDir:'dist'},include:['src/**/*.ts']}));
  execFileSync(process.execPath,[path.join(__dirname,'../node_modules/typescript/bin/tsc'),'--project',path.join(temporary,'tsconfig.json')],{stdio:'inherit'});
  const {currentTracking,validTrail,trackingNumber,qualifiedAssociationPairs}=require(path.join(temporary,'dist/lib/trackingPreviewState.js'));
  const observation={source_id:'a',frame_number:7,received_at_ms:1000,width:640,height:480,provenance:'esp32_stream',session_generation:3,source_epoch:2,mode_generation:0};
  const frame={source_id:'a',source_frame_number:7,timestamp_ms:1000,image_width:640,image_height:480};
  const value={enabled:true,experimental:true,authoritative:false,physical_output_allowed:false,state:'current',algorithm:'ByteTrack',source_id:'a',model_id:'m',observation,tracks:[{track_id:'car:1',state:'observed',box:[10,10,40,40],label:'car',observed_at_ms:1000,observation}]};
  assert(currentTracking(value,frame,'a','m',1100));
  for(const changed of [{source_id:'b'},{model_id:'old'},{state:'expired'},{authoritative:true},{physical_output_allowed:true},{enabled:false}])assert.equal(currentTracking({...value,...changed},frame,'a','m',1100),null);
  for(const changed of [{source_frame_number:6},{timestamp_ms:999},{image_width:1280},{image_height:720},{source_id:'b'}])assert.equal(currentTracking(value,{...frame,...changed},'a','m',1100),null);
  assert.equal(currentTracking(value,frame,'a','m',6001),null);assert.equal(currentTracking(value,frame,'a','m',999),null);
  for(const changed of [{source_epoch:1},{session_generation:2},{mode_generation:1},{provenance:'simulation'}])assert.equal(currentTracking({...value,tracks:[{...value.tracks[0],observation:{...observation,...changed}}]},frame,'a','m',1100),null);
  for(const box of [[NaN,1,2,3],[-1,1,2,3],[1,1,641,3],[4,4,1,1]])assert.equal(currentTracking({...value,tracks:[{...value.tracks[0],box}]},frame,'a','m',1100),null);
  assert.equal(currentTracking({...value,tracks:[value.tracks[0],value.tracks[0]]},frame,'a','m',1100),null);
  assert.equal(validTrail([[1,1],[640,480]],640,480).length,2);assert.deepEqual(validTrail([[1,1],[641,480]],640,480),[]);assert.deepEqual(validTrail(Array(65).fill([1,1]),640,480),[]);
  assert.equal(trackingNumber(null,'km/h'),'Unavailable');assert.equal(trackingNumber(NaN,'km/h'),'Unavailable');assert.equal(trackingNumber(0,'km/h'),'0.0 km/h');
  const pair={source_id:'a',track_id:'car:1',other_source_id:'b',other_track_id:'car:2',intersection_id:'j',state:'geometry_time_gated',identity_persistent:false,distance_m:0.4,uncertainty_m:0.2};
  const assoc=pairs=>({...value,analytics:{associations:{state:'available',pairs}}});
  assert.deepEqual(qualifiedAssociationPairs(assoc([pair]),'j'),[{trackId:'car:1',otherSource:'b',otherTrack:'car:2',junction:'j',distance:0.4,uncertainty:0.2}]);
  for(const change of [{source_id:'b'},{track_id:'unknown'},{other_source_id:'a'},{intersection_id:'other'},{identity_persistent:true},{state:'candidate'},{distance_m:NaN},{uncertainty_m:-1}])assert.deepEqual(qualifiedAssociationPairs(assoc([{...pair,...change}]),'j'),[]);
  assert.deepEqual(qualifiedAssociationPairs(null,'j'),[]);
  console.log('[PASS] source/model/frame/geometry/generation/expiry admission, bounded trails, honest unavailable values and association evidence');
} finally {
  if(!temporary.startsWith(path.join(os.tmpdir(),'mesh-tracking-preview-')))throw Error('Unexpected temporary path');
  fs.rmSync(temporary,{recursive:true,force:true});
}
