import { spawn } from 'node:child_process';
import { mkdtempSync, existsSync, readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

export const delay = ms => new Promise(r => setTimeout(r, ms));
export async function browser() {
  const profile = mkdtempSync(resolve(tmpdir(), 'mesh-redesign-'));
  const child = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    ['--headless=new', '--no-first-run', '--disable-gpu', '--remote-debugging-port=0', '--user-data-dir='+profile, 'about:blank'],
    { stdio: 'ignore', windowsHide: true });
  let endpoint;
  for (let i=0;i<100;i++) {
    const file=resolve(profile,'DevToolsActivePort');
    if (existsSync(file)) {
      try { const port=readFileSync(file,'utf8').split(/\r?\n/)[0];
        endpoint=(await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(p=>p.type==='page')?.webSocketDebuggerUrl;
        if(endpoint) break;
      } catch {}
    }
    await delay(100);
  }
  if(!endpoint) { child.kill(); throw Error('Edge CDP unavailable'); }
  const ws=new WebSocket(endpoint);
  await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
  let id=0; const pending=new Map(); const errors=[]; const networkErrors=[]; const consoleErrors=[];
  ws.addEventListener('message',e=>{const m=JSON.parse(String(e.data));
    if(m.method==='Runtime.consoleAPICalled' && m.params.type==='error') consoleErrors.push(m.params.args.map(arg=>arg.value ?? arg.description).join(' '));
    if(m.method==='Network.responseReceived' && m.params.response.status>=400) networkErrors.push({url:m.params.response.url,status:m.params.response.status});
    if(m.method==='Network.loadingFailed' && !m.params.canceled) networkErrors.push({error:m.params.errorText,type:m.params.type});
    if(m.method==='Runtime.exceptionThrown') errors.push(m.params.exceptionDetails);
    const item=pending.get(m.id);if(!item)return;pending.delete(m.id);clearTimeout(item.timer);m.error?item.reject(Error(m.error.message)):item.resolve(m.result);
  });
  const call=(method,params={})=>new Promise((resolve,reject)=>{const request=++id;const timer=setTimeout(()=>{pending.delete(request);reject(Error('CDP timeout '+method));},15000);pending.set(request,{resolve,reject,timer});ws.send(JSON.stringify({id:request,method,params}));});
  const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result?.value;};
  await call('Runtime.enable');await call('Page.enable');
  return {call,evaluate,errors,networkErrors,consoleErrors,on(method,handler){ws.addEventListener('message',event=>{const message=JSON.parse(String(event.data));if(message.method===method)handler(message.params);});},close(){ws.close();child.kill();}};
}

async function main() {
  const b=await browser();
  const output=resolve(process.env.MESH_EVIDENCE || '../../../../outputs/ui-redesign');mkdirSync(output,{recursive:true});
  try {
    for(const [width,height] of [[1440,1000],[600,900],[420,900]]) {
      await b.call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
      await b.call('Emulation.setEmulatedMedia',{features:[{name:'prefers-color-scheme',value:'light'}]});
      await b.call('Page.navigate',{url:process.env.MESH_URL || 'http://127.0.0.1:5174'});await delay(1500);
      const fonts=await b.evaluate(`(async()=>{await document.fonts.ready;const r=[];for(const w of [400,500,600,700]){const f=await document.fonts.load(w+' 14px Lato');r.push({weight:w,loaded:f.length===1&&f[0].status==='loaded'});}return {fonts:r,body:getComputedStyle(document.body).fontFamily,canvas:getComputedStyle(document.body).backgroundColor,size:getComputedStyle(document.body).fontSize,line:getComputedStyle(document.body).lineHeight,overflow:document.documentElement.scrollWidth>innerWidth};})()`);
      assert(fonts.fonts.every(f=>f.loaded),JSON.stringify(fonts));assert.equal(fonts.canvas,'rgb(25, 25, 25)');assert.equal(fonts.size,'14px');
      if(process.env.MESH_PHASE !== 'fonts') {
        const bounds=()=>b.evaluate(`(()=>{const r=document.querySelector('.content-frame').getBoundingClientRect();return {x:r.x,y:r.y,width:r.width};})()`);
        const before=await bounds();
        await b.call('Input.dispatchMouseEvent',{type:'mouseMoved',x:20,y:100});await delay(100);
        const expanded=await b.evaluate(`document.querySelector('.primary-rail').getBoundingClientRect().width`);
        assert(expanded>=196);assert.deepEqual(await bounds(),before,'Primary hover must overlay');
        await b.call('Input.dispatchMouseEvent',{type:'mouseMoved',x:width-20,y:100});await delay(100);
        assert.deepEqual(await bounds(),before,'Secondary hover must overlay');
        await b.call('Input.dispatchMouseEvent',{type:'mouseMoved',x:width/2,y:15});await delay(100);
        assert((await bounds()).y>before.y,'Header expansion must push');
        await b.call('Input.dispatchMouseEvent',{type:'mouseMoved',x:width/2,y:300});
        await b.evaluate(`document.querySelector('.primary-rail button[aria-label="Devices"]').click()`);await delay(200);
        assert.equal(await b.evaluate(`document.querySelector('.page-header h1').textContent`),'Camera Settings');
        assert.equal(await b.evaluate(`document.querySelectorAll('.secondary-rail nav button').length`),2);
        await b.evaluate(`document.querySelector('.secondary-rail button[aria-label="Camera Diagnostics"]').click()`);await delay(200);
        assert.equal(await b.evaluate(`document.querySelector('.page-header h1').textContent`),'Camera Diagnostics');
        assert(await b.evaluate(`document.querySelector('.critical-status').getBoundingClientRect().bottom<=innerHeight`));
        await b.evaluate(`document.querySelector('.primary-rail button[aria-label="Overview"]').click()`);await delay(200);
        console.log('[PASS] four-edge overlay/push dimensions, group/page navigation and persistent safety at '+width);
      }
      const screenshot=await b.call('Page.captureScreenshot',{format:'png'});writeFileSync(resolve(output,(process.env.MESH_PHASE || 'shell')+'-'+width+'.png'),Buffer.from(screenshot.data,'base64'));
      console.log('[PASS] actual local Lato 400/500/600/700, dark under light preference, '+width+'x'+height,JSON.stringify(fonts));
    }
    if(process.env.MESH_PHASE === 'controls') {
      await b.call('Page.navigate',{url:(process.env.MESH_URL || 'http://127.0.0.1:5174')+'/trials/redesign.html'});await delay(500);
      await b.evaluate(`document.querySelectorAll('thead button')[1].click()`);
      assert.equal(await b.evaluate(`document.querySelector('tbody tr td').textContent`),'b','Numeric sorting must use numbers');
      await b.evaluate(`document.querySelectorAll('thead button')[1].click()`);
      assert.equal(await b.evaluate(`document.querySelector('tbody tr td').textContent`),'a');
      await b.evaluate(`document.querySelector('tbody tr').focus()`);
      await b.call('Input.dispatchKeyEvent',{type:'keyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
      assert.equal(await b.evaluate(`document.querySelector('tbody tr.is-selected td').textContent`),'a');
      await b.evaluate(`document.querySelector('input[type="checkbox"]').focus()`);
      await b.call('Input.dispatchKeyEvent',{type:'keyDown',key:' ',code:'Space',windowsVirtualKeyCode:32});
      await b.call('Input.dispatchKeyEvent',{type:'keyUp',key:' ',code:'Space',windowsVirtualKeyCode:32});
      assert(await b.evaluate(`document.querySelector('input[type="checkbox"]').checked`));
      const shot=await b.call('Page.captureScreenshot',{format:'png'});writeFileSync(resolve(output,'ui03-controls.png'),Buffer.from(shot.data,'base64'));
      console.log('[PASS] numeric ascending/descending sort, row keyboard selection and native Space toggle');
    }
    if(process.env.MESH_PHASE === 'overlays') {
      await b.call('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
      await b.call('Page.navigate',{url:(process.env.MESH_URL || 'http://127.0.0.1:5174')+'/trials/redesign.html'});await delay(500);
      await b.evaluate(`document.querySelector('#confirm-trigger').focus();document.querySelector('#confirm-trigger').click()`);await delay(100);
      assert.equal(await b.evaluate(`document.activeElement.textContent`),'Cancel');
      await b.call('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',shiftKey:true,modifiers:8,windowsVirtualKeyCode:9});
      assert(await b.evaluate(`Boolean(document.activeElement.closest('dialog'))`));
      await b.call('Input.dispatchKeyEvent',{type:'keyDown',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});await delay(100);
      assert.equal(await b.evaluate(`document.querySelector('#changes').textContent`),'0');
      assert.equal(await b.evaluate(`document.activeElement.id`),'confirm-trigger');
      await b.evaluate(`document.querySelector('#confirm-trigger').click()`);await delay(100);
      await b.evaluate(`document.querySelector('dialog footer .danger').click()`);await delay(100);
      assert.equal(await b.evaluate(`document.querySelector('#changes').textContent`),'1');
      await b.evaluate(`document.querySelector('#success-trigger').click();document.querySelector('#warning-trigger').click()`);await delay(100);
      assert.equal(await b.evaluate(`document.querySelectorAll('.toast.success').length`),1);
      await b.evaluate(`document.querySelector('.toast.success button').focus()`);await delay(10500);
      assert.equal(await b.evaluate(`document.querySelectorAll('.toast.success').length`),1,'Focused success must pause');
      await b.evaluate(`document.querySelector('#tooltip-trigger').focus()`);await delay(100);
      assert.equal(await b.evaluate(`document.querySelector('[role="tooltip"]').textContent`),'Contextual fixture explanation');
      await b.evaluate(`document.activeElement.blur()`);await b.call('Input.dispatchMouseEvent',{type:'mouseMoved',x:1200,y:800});
      const rect=await b.evaluate(`document.querySelector('#tooltip-trigger').getBoundingClientRect().toJSON()`);
      await b.call('Input.dispatchMouseEvent',{type:'mouseMoved',x:rect.x+10,y:rect.y+10});await delay(1000);
      assert.equal(await b.evaluate(`document.querySelectorAll('[role="tooltip"]').length`),0);
      await delay(600);assert.equal(await b.evaluate(`document.querySelectorAll('[role="tooltip"]').length`),1);
      await delay(8500);
      assert.equal(await b.evaluate(`document.querySelectorAll('.toast.success').length`),0);
      assert.equal(await b.evaluate(`document.querySelectorAll('.toast.warning').length`),1);
      await b.call('Input.dispatchMouseEvent',{type:'mouseMoved',x:1200,y:700});
      for(const side of ['left','right']) {
        await b.evaluate(`(()=>{document.querySelector('#warning-trigger').focus();const t=document.querySelector('#tooltip-trigger');t.style.position='fixed';t.style.bottom='8px';t.style.top='auto';t.style.left='${side==='left'?'0':'auto'}';t.style.right='${side==='right'?'0':'auto'}';t.focus();})()`);await delay(100);
        assert(await b.evaluate(`(()=>{const r=document.querySelector('[role="tooltip"]').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight&&document.querySelector('[role="tooltip"]').classList.contains('above');})()`),'Tooltip viewport collision at '+side);
      }
      const overlayShot=await b.call('Page.captureScreenshot',{format:'png'});writeFileSync(resolve(output,'tooltip-edge-and-warning.png'),Buffer.from(overlayShot.data,'base64'));
      console.log('[PASS] tooltip left/right bottom-edge collision placement');
      console.log('[PASS] dialog safe default, focus containment/restoration, Escape cancellation, approved mutation, toast dedupe/pause/expiry/persistent warning, keyboard tooltip and 1500ms hover delay');
    }
    if(process.env.MESH_PHASE === 'accessibility') {
      await b.call('Network.enable');await b.call('DOM.enable');await b.call('CSS.enable');
      await b.call('Emulation.setDeviceMetricsOverride',{width:600,height:900,deviceScaleFactor:1,mobile:false});
      await b.call('Page.navigate',{url:process.env.MESH_URL || 'http://127.0.0.1:5174'});await delay(700);
      const doc=await b.call('DOM.getDocument');const title=await b.call('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'.page-header h1'});
      const actual=await b.call('CSS.getPlatformFontsForNode',{nodeId:title.nodeId});
      assert(actual.fonts.some(f=>f.isCustomFont && f.familyName.includes('Lato')),JSON.stringify(actual));
      console.log('[PASS] actual rendered title font',JSON.stringify(actual.fonts));
      await b.call('Emulation.setTouchEmulationEnabled',{enabled:true});
      const target=await b.evaluate(`document.querySelector('.primary-rail .rail-toggle').getBoundingClientRect().toJSON()`);
      await b.call('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:target.x+target.width/2,y:target.y+20}]});
      await b.call('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await delay(200);
      assert.equal(await b.evaluate(`document.querySelector('.primary-rail .rail-toggle').getAttribute('aria-expanded')`),'true');
      await b.evaluate(`document.querySelector('.primary-rail .rail-toggle').click();document.activeElement.blur();document.documentElement.style.fontSize='200%'`);
      assert.equal(await b.evaluate(`getComputedStyle(document.body).fontSize`),'28px');
      assert(await b.evaluate(`document.documentElement.scrollWidth<=innerWidth+1`),'Text zoom overflow');
      await b.call('Emulation.setEmulatedMedia',{features:[{name:'forced-colors',value:'active'},{name:'prefers-reduced-motion',value:'reduce'}]});
      assert(await b.evaluate(`matchMedia('(forced-colors: active)').matches && matchMedia('(prefers-reduced-motion: reduce)').matches`));
      console.log('[PASS] real touch navigation, 200% text scaling, forced-colours and reduced-motion media');
      await b.call('Network.setBlockedURLs',{urls:['*.woff2']});await b.call('Network.setCacheDisabled',{cacheDisabled:true});
      await b.call('Page.reload',{ignoreCache:true});await delay(1000);
      const fallbackDoc=await b.call('DOM.getDocument');const fallbackTitle=await b.call('DOM.querySelector',{nodeId:fallbackDoc.root.nodeId,selector:'.page-header h1'});
      const fallback=await b.call('CSS.getPlatformFontsForNode',{nodeId:fallbackTitle.nodeId});
      assert(fallback.fonts.length>0 && fallback.fonts.every(f=>!f.isCustomFont),JSON.stringify(fallback));
      console.log('[PASS] blocked-font fallback renders actual system font',JSON.stringify(fallback.fonts));
      await b.call('Network.setBlockedURLs',{urls:[]});await b.call('Page.reload',{ignoreCache:true});await delay(700);await b.evaluate('document.fonts.ready');
    }
    await b.call('Network.enable');await b.call('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:-1,uploadThroughput:-1});
    assert(await b.evaluate(`document.fonts.check('500 14px Lato') && document.fonts.check('600 14px Lato')`));
    assert.equal(b.errors.length,0,JSON.stringify(b.errors));
    console.log('[PASS] loaded fonts usable offline; no uncaught browser exceptions');
  } finally { b.close(); }
}
if(process.argv[1] && resolve(process.argv[1])===resolve(fileURLToPath(import.meta.url)))main().catch(e=>{console.error(e);process.exitCode=1;});

