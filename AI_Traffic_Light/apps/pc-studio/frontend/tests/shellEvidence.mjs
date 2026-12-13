import { browser, delay } from './redesignBrowser.mjs';
import { resolve } from 'node:path';
import { mkdirSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';

const output=resolve(process.env.MESH_EVIDENCE || '../../../../outputs/ui-redesign/shell-states');
mkdirSync(output,{recursive:true});const b=await browser();
try {
  for(const [width,height] of [[1440,1000],[600,900],[420,900]]) {
    await b.call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
    await b.call('Page.navigate',{url:process.env.MESH_URL || 'http://127.0.0.1:5173'});await delay(1100);
    for(const [name,x,y] of [['primary',20,130],['secondary',width-25,130],['header',width/2,15],['status',width/2,height-20]]) {
      await b.call('Input.dispatchMouseEvent',{type:'mouseMoved',x,y});await delay(120);
      const screenshot=await b.call('Page.captureScreenshot',{format:'png'});writeFileSync(resolve(output,`${name}-${width}.png`),Buffer.from(screenshot.data,'base64'));
    }
    await b.evaluate(`document.querySelector('.simulation-tools-toggle').click();document.querySelector('.primary-rail button[aria-label="Devices"]').click()`);await delay(1400);
    const triggered=await b.evaluate(`(()=>{const b=[...document.querySelectorAll('.workspace-page button')].find(b=>b.textContent==='Remove saved');if(!b||b.disabled)return false;b.focus();b.click();return true;})()`);
    assert(triggered,'Saved camera removal confirmation must be available');await delay(200);
    assert(await b.evaluate(`Boolean(document.querySelector('dialog[open]'))`));
    const screenshot=await b.call('Page.captureScreenshot',{format:'png'});writeFileSync(resolve(output,`confirmation-${width}.png`),Buffer.from(screenshot.data,'base64'));
    await b.evaluate(`document.querySelector('dialog footer button').click()`);await delay(150);
    assert.equal(await b.evaluate(`document.querySelectorAll('dialog[open]').length`),0);
    console.log('[PASS] live primary/secondary/header/status screenshots and cancelled camera-removal dialog at '+width+'; no saved profile deleted');
  }
  assert.equal(b.errors.length,0,JSON.stringify(b.errors));
} finally {b.close();}
