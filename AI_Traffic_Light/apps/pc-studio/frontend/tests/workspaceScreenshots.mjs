import { browser, delay } from './redesignBrowser.mjs';
import { mkdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';

const pages = [
  ['Overview','Dashboard','dashboard'], ['Overview','System Logs','logs'],
  ['Devices','Camera Settings','camera_settings'], ['Devices','Camera Diagnostics','camera_diagnostics'],
  ['Network','Crosswalks','crosswalks'], ['Network','Network','junction_network'],
  ['Network','Traffic Light Settings','signal_timing'], ['Network','Live Signal Adjustments','live_signal_adjustments'], ['Network','Signal Control','traffic_logic'],
  ['AI Lab','AI Models','model_registry'], ['AI Lab','Camera AI Preview','live_ai'],
  ['AI Lab','Dataset Capture','dataset_capture'], ['AI Lab','Dataset Review','dataset_review'], ['AI Lab','Model Training','train_export'],
  ['Simulation','Simulation Experiments','simulation_lab'], ['Analytics','Traffic Analytics','traffic_analytics'],
];
const output = resolve(process.env.MESH_EVIDENCE || '../../../../outputs/ui-redesign/live-workspaces');
mkdirSync(output,{recursive:true});
const b = await browser();
const failures=[]; const results=[]; const network=[];
try {
  await b.call('Network.enable');
  const url=process.env.MESH_URL || 'http://127.0.0.1:4173';
  for (const [width,height] of [[1440,1000],[600,900],[420,900]]) {
    await b.call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
    await b.call('Page.navigate',{url}); await delay(1800);
    assert.equal(await b.evaluate(`document.title`),'AI Traffic Light PC Studio');
    await b.evaluate(`document.querySelector('.simulation-tools-toggle').click()`);
    for (const [group,label,id] of pages) {
      await b.evaluate(`document.querySelector('.primary-rail button[aria-label='+${JSON.stringify(JSON.stringify(group))}+' ]').click()`);
      await delay(100);
      await b.evaluate(`document.querySelector('.secondary-rail button[aria-label='+${JSON.stringify(JSON.stringify(label))}+' ]').click()`);
      for(let i=0;i<50;i++) {
        if(await b.evaluate(`document.querySelector('[data-workspace="${id}"]') && !document.querySelector('[data-workspace="${id}"] [role="status"]')?.textContent?.includes('Loading workspace')`))break;
        await delay(100);
      }
      await delay(1100);
      await b.evaluate(`document.activeElement?.blur();window.scrollTo(0,0)`);
      await b.call('Input.dispatchMouseEvent',{type:'mouseMoved',x:width/2,y:250});await delay(100);
      const info=await b.evaluate(`({page:document.querySelector('.page-header h1')?.textContent,overflow:document.documentElement.scrollWidth>innerWidth+1,width:innerWidth,bodyWidth:document.documentElement.scrollWidth,fonts:document.fonts.check('400 14px Lato'),panels:document.querySelectorAll('.workspace-page .panel').length,alerts:[...document.querySelectorAll('.workspace-page [role="alert"]')].map(e=>e.textContent)})`);
      assert.equal(info.page,label);
      if(info.overflow)failures.push({id,width,info});
      const screenshot=await b.call('Page.captureScreenshot',{format:'png'});
      const filename=id+'-'+width+'.png';writeFileSync(resolve(output,filename),Buffer.from(screenshot.data,'base64'));
      results.push({id,label,width,height,filename,...info});
      console.log((info.overflow?'[FAIL]':'[PASS]')+' actual backend '+id+' '+width+'x'+height+'; '+info.panels+' panels'+(info.alerts.length?'; '+info.alerts.join(' | '):''));
    }
  }
  writeFileSync(resolve(output,'results.json'),JSON.stringify({results,failures,exceptions:b.errors,consoleErrors:b.consoleErrors,network:b.networkErrors},null,2));
  writeFileSync(resolve(output,'index.html'),`<!doctype html><html><meta charset="UTF-8"><title>M.E.S.H. actual local workspace screenshots</title><style>body{font:16px system-ui;background:#191919;color:#f4f4f4;padding:24px}section{display:inline-block;width:min(100%,650px);vertical-align:top;margin:12px}img{width:100%}a{color:#ffab63}</style><h1>Actual local PC Studio · 12 December 2026</h1><p>Live backend states, including unavailable hardware/model states. No synthetic telemetry. Each screenshot is an actual Edge viewport.</p>${results.map(r=>`<section><h2>${r.label} · ${r.width} × ${r.height}</h2><a href="${r.filename}"><img src="${r.filename}" loading="lazy" alt="${r.label} at ${r.width} pixels"></a></section>`).join('')}</html>`);
  assert.equal(b.errors.length,0,JSON.stringify(b.errors));assert.equal(b.consoleErrors.length,0,JSON.stringify(b.consoleErrors));
  console.log("Network observations:",JSON.stringify(b.networkErrors));assert.equal(failures.length,0,JSON.stringify(failures));
} finally { b.close(); }
