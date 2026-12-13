import assert from 'node:assert/strict';
import { mkdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { browser, delay } from './redesignBrowser.mjs';

const b = await browser();
const output = resolve(process.env.MESH_EVIDENCE || '../../../../outputs/autonomous-update34'); mkdirSync(output, { recursive: true });
const url = process.env.MESH_NETWORK_FIXTURE_URL || (process.env.MESH_URL || 'http://127.0.0.1:5173') + '/trials/network-experiments.html';
const wait = async (expression, message) => { for (let i=0;i<100;i++) { try { if(await b.evaluate(`Boolean(${expression})`)) return; } catch(error) { if(!/navigated|Execution context|Cannot find context/.test(String(error)))throw error; } await delay(50); } throw Error(message); };
const click = async label => { await b.evaluate(`(()=>{const button=[...document.querySelectorAll('button')].find(b=>b.textContent===${JSON.stringify(label)});if(!button||button.disabled)throw Error('Unavailable: '+${JSON.stringify(label)});button.click();})()`); };
const select = async (label,value) => b.evaluate(`(()=>{const el=document.querySelector('select[aria-label='+${JSON.stringify(JSON.stringify(label))}+']');el.value=${JSON.stringify(value)};el.dispatchEvent(new Event('change',{bubbles:true}));})()`);
try {
  for(const [width,height] of [[1440,1000],[600,900],[420,900]]) {
    await b.call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
    await b.call('Page.navigate',{url});await delay(150);
    await wait(`document.querySelector('[data-network-result="netexp_a"]') && document.querySelector('.network-experiments').getAttribute('aria-busy')==='false'`,'Initial selected run unavailable');
    assert.equal(await b.evaluate(`document.querySelectorAll('[data-network-table-mode]').length`),7);
    assert.equal(await b.evaluate(`document.querySelector('[data-network-chart-mode="adaptive"] strong').textContent`),'0 vehicle·s');
    assert.equal(await b.evaluate(`document.querySelector('[data-network-table-mode="adaptive"] [data-network-metric="total_vehicle_wait_seconds"]').textContent`),'0');
    assert.equal(await b.evaluate(`document.querySelector('[data-network-table-mode="emergency_priority_cooperative"] [data-network-metric="corridor_travel_average"]').textContent`),'Unavailable');
    await b.evaluate(`(()=>{const el=document.querySelector('[aria-label="Network seed"]');Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(el,'99');el.dispatchEvent(new Event('input',{bubbles:true}));})()`);
    assert(await b.evaluate(`document.querySelector('[data-network-result]').textContent.includes('Stored seed 11')`));
    await b.evaluate(`window.networkFixture.failedId='netexp_b'`);await select('Stored network comparison','netexp_b');
    await wait(`document.querySelector('.network-experiments').getAttribute('aria-busy')==='false' && !document.querySelector('[data-network-result]')`,'Failed selection retained result');
    assert.equal(await b.evaluate(`document.querySelectorAll('.network-experiment-actions a').length`),0);
    await b.evaluate(`window.networkFixture.failedId='';window.networkFixture.mismatchId='netexp_b'`);await click('Refresh network runs');
    await wait(`document.querySelector('.network-experiments').getAttribute('aria-busy')==='false' && document.querySelector('.error-message')?.textContent.includes('identity')`,'Mismatched selection admitted');
    assert.equal(await b.evaluate(`document.querySelectorAll('[data-network-result]').length`),0);
    await b.evaluate(`window.networkFixture.mismatchId=''`);await click('Refresh network runs');await wait(`document.querySelector('[data-network-result="netexp_b"]')`,'Selection recovery failed');
    await click('Delete network run');await wait(`document.querySelector('dialog[open]')`,'Confirmation missing');
    await b.evaluate(`document.querySelector('dialog footer button').click()`);await delay(100);assert.equal(await b.evaluate(`window.networkFixture.deletes`),0);
    await click('Delete network run');await wait(`document.querySelector('dialog[open]')`,'Second confirmation missing');await b.evaluate(`document.querySelector('dialog footer .danger').click()`);
    await wait(`window.networkFixture.deletes===1 && !document.querySelector('[data-network-result]')`,'Confirmed deletion failed');
    await b.evaluate(`window.networkFixture.listFail=true;const runButton=[...document.querySelectorAll('button')].find(b=>b.textContent==='Run network comparison');runButton.click();runButton.click()`);
    await wait(`document.querySelector('[data-network-result="netexp_created"]') && document.querySelector('.network-experiments').getAttribute('aria-busy')==='false'`,'Created result lost after failed list refresh');
    assert.equal(await b.evaluate(`window.networkFixture.input.seed`),99);
    assert.equal(await b.evaluate(`window.networkFixture.creates`),1);
    assert.equal(await b.evaluate(`document.querySelectorAll('.network-experiment-actions a').length`),2);
    assert(await b.evaluate(`document.querySelector('.network-experiment-actions a').href.endsWith('/netexp_created/export.csv')`));
    await click('Combined evidence ZIP');await wait(`document.querySelector('a[download="mesh_master_evidence.zip"]')`,'Combined evidence download missing');
    assert.deepEqual(await b.evaluate(`window.networkFixture.exportInput`),{network_run_ids:['netexp_created']});
    assert.deepEqual(await b.evaluate(`(async()=>[...new Uint8Array(await (await fetch(document.querySelector('a[download="mesh_master_evidence.zip"]').href)).arrayBuffer())])()`),[80,75,3,4]);
    await b.evaluate(`window.networkFixture.exportFail=true`);await click('Combined evidence ZIP');
    await wait(`document.querySelector('.network-experiments').getAttribute('aria-busy')==='false' && !document.querySelector('a[download="mesh_master_evidence.zip"]')`,'Failed binary export retained stale download');
    await b.evaluate(`window.networkFixture.exportFail=false`);await click('Combined evidence ZIP');await wait(`document.querySelector('a[download="mesh_master_evidence.zip"]')`,'Combined evidence recovery failed');

    assert(await b.evaluate(`document.documentElement.scrollWidth<=innerWidth+1`),'Page horizontal overflow');
    await b.evaluate(`document.querySelectorAll('.toast button').forEach(button=>button.click())`);
    await b.evaluate(`document.querySelector('[data-network-result]').scrollIntoView({block:'start'})`);await delay(50);
    const screenshot=await b.call('Page.captureScreenshot',{format:'png'});writeFileSync(resolve(output,`network-comparisons-${width}.png`),Buffer.from(screenshot.data,'base64'));
    await b.evaluate(`window.networkFixture.listFail=false;window.networkFixture.denyDelete=true`);await click('Delete network run');await wait(`document.querySelector('dialog[open]')`,'Uncertain-delete confirmation missing');await b.evaluate(`document.querySelector('dialog footer .danger').click()`);
    await wait(`!document.querySelector('[data-network-result]') && document.querySelector('.network-experiments').getAttribute('aria-busy')==='false'`,'Uncertain deletion retained usable stale result');
    assert.equal(await b.evaluate(`document.querySelectorAll('.network-experiment-actions a').length`),0);
    await b.evaluate(`window.networkFixture.topologyFail=true`);await click('Refresh network runs');
    await wait(`document.querySelector('.network-experiments').getAttribute('aria-busy')==='false' && [...document.querySelectorAll('button')].find(b=>b.textContent==='Run network comparison').disabled`,'Unverified topology admitted new run');
    assert(await b.evaluate(`Boolean(document.querySelector('[data-network-result="netexp_created"]'))`),'Topology failure hid verified stored result');
    console.log('[PASS] network chart/table parity, zero/missing support, independent draft, read/identity failure recovery, cancelled/confirmed/uncertain deletion, saved-create/list failure, scoped exports and topology failure at '+width+'x'+height);
  }
  await b.call('Page.navigate',{url});await delay(150);await wait(`document.querySelector('[data-network-result="netexp_a"]')`,'Fresh lifecycle fixture failed');
  await b.evaluate(`window.networkFixture.holdId='netexp_b'`);await select('Stored network comparison','netexp_b');await wait(`typeof window.networkFixture.release==='function'`,'Delayed read did not start');
  await b.evaluate(`window.networkFixture.holdId='';window.networkFixture.remount()`);await wait(`document.querySelector('[data-network-result="netexp_a"]')`,'Remount did not restore current result');
  await b.evaluate(`window.networkFixture.release()`);await delay(100);
  assert.equal(await b.evaluate(`document.querySelector('[data-network-result]').getAttribute('data-network-result')`),'netexp_a','Retired delayed response overwrote remounted workspace');
  console.log('[PASS] retired in-flight selected-run response cannot overwrite remounted workspace');
  await click('Delete network run');await wait(`document.querySelector('dialog[open]')`,'Lifecycle confirmation missing');
  await b.evaluate(`window.networkFixture.remount()`);await wait(`document.querySelector('[data-network-result="netexp_a"]')`,'Confirmation remount failed');
  await b.evaluate(`document.querySelector('dialog footer .danger').click()`);await delay(100);
  assert.equal(await b.evaluate(`window.networkFixture.deletes`),0,'Retired confirmation mutated the stored run');
  console.log('[PASS] confirmation from retired workspace cannot delete a stored run');
  await b.evaluate(`window.networkFixture.holdExport=true`);await click('Combined evidence ZIP');await wait(`typeof window.networkFixture.releaseExport==='function'`,'Delayed combined export did not start');
  await b.evaluate(`window.networkFixture.holdExport=false;window.networkFixture.remount()`);await wait(`document.querySelector('[data-network-result="netexp_a"]')`,'Export remount failed');
  await b.evaluate(`window.networkFixture.releaseExport()`);await delay(100);
  assert.equal(await b.evaluate(`document.querySelectorAll('a[download="mesh_master_evidence.zip"]').length`),0,'Retired export published a download in the new workspace');
  console.log('[PASS] combined evidence selected-run payload, binary download, failure/recovery and retired export guard');


  assert.equal(b.errors.length,0,JSON.stringify(b.errors));
} finally { b.close(); }
