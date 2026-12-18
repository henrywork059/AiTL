import assert from 'node:assert/strict';
import {mkdirSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {browser,delay} from './redesignBrowser.mjs';
const b=await browser();
const syntheticFrame=Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720"><rect width="1280" height="720" fill="#262626"/></svg>').toString('base64');
const imageErrors=[];
b.on('Fetch.requestPaused', params => {
  void b.call('Fetch.fulfillRequest',{requestId:params.requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:'image/svg+xml'},{name:'Cache-Control',value:'no-store'}],body:syntheticFrame}).catch(error=>imageErrors.push(String(error)));
});
await b.call('Fetch.enable',{patterns:[{urlPattern:'*/api/inference/frame?*',resourceType:'Image'},{urlPattern:'*/api/camera/preview/*',resourceType:'Image'}]});
const url=process.env.MESH_TRACKING_FIXTURE_URL || (process.env.MESH_URL || 'http://127.0.0.1:5173')+'/trials/tracking.html';
const output=resolve(process.env.MESH_EVIDENCE || '../../../../outputs/tracking-ui');mkdirSync(output,{recursive:true});
const wait=async(expression,message)=>{for(let i=0;i<150;i++){if(await b.evaluate(`Boolean(${expression})`))return;await delay(100);}throw Error(message);};
const click=async label=>{for(let i=0;i<150;i++){const clicked=await b.evaluate(`(()=>{const e=[...document.querySelectorAll('button')].find(e=>e.textContent.trim()===${JSON.stringify(label)}&&!e.disabled);if(!e)return false;e.click();return true;})()`);if(clicked)return;await delay(100);}throw Error('Unavailable button: '+label);};
const select=(selector,value)=>b.evaluate(`(()=>{const e=document.querySelector(${JSON.stringify(selector)});e.value=${JSON.stringify(value)};e.dispatchEvent(new Event('change',{bubbles:true}));})()`);
const shot=async name=>{const value=await b.call('Page.captureScreenshot',{format:'png'});writeFileSync(resolve(output,name+'.png'),Buffer.from(value.data,'base64'));};
try {
 for(const [width,height] of [[1440,1000],[600,900],[420,900]]){
  await b.call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await b.call('Page.navigate',{url});
  await wait(`document.querySelector('[data-observed-trail]') && document.querySelector('[data-predicted-path]')`,'Initial tracking overlay unavailable');
  assert(await b.evaluate(`(()=>{const i=document.querySelector('.live-camera-image');return i && i.naturalWidth===1280 && i.currentSrc===i.src;})()`),'Requested fixture image must be decoded without URL replacement');
  assert.equal(await b.evaluate(`document.querySelector('[data-predicted-path]').getAttribute('stroke-dasharray')`),'8 6');
  assert(await b.evaluate(`document.querySelector('.experimental-tracking-panel').textContent.includes('Unavailable')`));
  await b.evaluate(`(()=>{const l=[...document.querySelectorAll('label')].find(l=>l.textContent.trim()==='Predicted paths');l.querySelector('input').click();})()`);
  assert.equal(await b.evaluate(`document.querySelectorAll('[data-predicted-path]').length`),0);
  await click('Raw image');await wait(`!document.querySelector('.tracking-image-overlay')`,'Raw image retained tracking overlay');
  assert.equal(await b.evaluate(`document.querySelectorAll('[data-observed-trail]').length`),0);
  await click('Overlay view');await wait(`document.querySelector('[data-observed-trail]')`,'Overlay view did not restore saved display options');
  assert.equal(await b.evaluate(`document.querySelectorAll('[data-predicted-path]').length`),0);
  await shot('preview-'+width);
  await b.evaluate(`window.trackingFixture.defer=true`);
  await wait(`window.trackingFixture.release`,'Deferred source read not issued');
  await select('.live-panel select','camera_b');
  assert.equal(await b.evaluate(`document.querySelectorAll('.experimental-tracking-panel tbody tr').length`),0);
  await b.evaluate(`window.trackingFixture.release()`);
  await wait(`document.querySelector('.experimental-tracking-panel')?.textContent.includes('camera_b-car:1')`,'Source switch did not publish B');
  assert(!(await b.evaluate(`document.querySelector('.experimental-tracking-panel').textContent.includes('camera_a-car:1')`)));
  for(const mode of ['wrong-model','stale']){
   await b.evaluate(`window.trackingFixture.mode=${JSON.stringify(mode)}`);
   await wait(`!document.querySelector('.tracking-image-overlay')`,'Retired '+mode+' overlay remained');
   assert.equal(await b.evaluate(`document.querySelectorAll('.experimental-tracking-panel tbody tr').length`),0);
   await b.evaluate(`window.trackingFixture.mode='normal'`);
   await wait(`document.querySelector('.tracking-image-overlay')`,'Tracking did not recover');
  }
  await b.evaluate(`window.trackingFixture.mode='disabled'`);
  await wait(`!document.querySelector('.experimental-tracking-panel')`,'Disabled tracking remained visible');
  assert(await b.evaluate(`Boolean(document.querySelector('.bottom-panel tbody tr'))`),'Legacy detection table lost');
  await b.evaluate(`window.trackingFixture.mode='normal'`);
  await click('Analytics fixture');await click('Experimental tracking');
  await wait(`document.querySelector('.experimental-tracking-panel')?.textContent.includes('camera_a-car:1')`,'Analytics tracking snapshot unavailable');
  await select('select[aria-label="Tracking camera"]','camera_b');
  await wait(`document.querySelector('.experimental-tracking-panel')?.textContent.includes('camera_b-car:1')`,'Analytics source admission failed');
  assert(await b.evaluate(`document.documentElement.scrollWidth<=innerWidth+1`),'Tracking page overflow');
  await shot('analytics-'+width);
  console.log('[PASS] tracking preview/analytics '+width+'; dashed prediction toggle, retired response, stale/model rejection, disabled legacy parity, source/geometry isolation');
 }
 assert.equal(imageErrors.length,0,JSON.stringify(imageErrors));
 assert.equal(b.errors.length,0,JSON.stringify(b.errors));
}finally{b.close();}
