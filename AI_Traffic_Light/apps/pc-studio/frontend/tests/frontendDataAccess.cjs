const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { execFileSync } = require('node:child_process');

// Use the locked compiler's CLI, not its version-dependent JavaScript API.
// Copy only the actual tested modules into an isolated CommonJS project.
function loadModules() {
  const frontend = path.resolve(__dirname, '..');
  const temporary = fs.mkdtempSync(path.join(os.tmpdir(), 'aitl-data-access-'));
  try {
    const source = path.join(temporary, 'src');
    fs.mkdirSync(source);
    const files = ['pollingScope.ts', 'apiClient.ts', 'errorCodes.ts', 'logger.ts', 'cameraPreviewState.ts', 'experimentRunState.ts'];
    for (const file of files) {
      fs.copyFileSync(path.join(frontend, 'src', 'lib', file), path.join(source, file));
    }
    fs.writeFileSync(path.join(temporary, 'package.json'), JSON.stringify({ type: 'commonjs' }));
    const config = path.join(temporary, 'tsconfig.json');
    fs.writeFileSync(config, JSON.stringify({
      compilerOptions: {
        target: 'ES2021', module: 'NodeNext', moduleResolution: 'NodeNext',
        lib: ['ES2021', 'DOM'], types: [], strict: true, skipLibCheck: true,
        verbatimModuleSyntax: false, noEmitOnError: true, rootDir: 'src', outDir: 'dist',
      },
      include: ['src/*.ts'],
    }));
    const compiler = path.join(frontend, 'node_modules', 'typescript', 'bin', 'tsc');
    execFileSync(process.execPath, [compiler, '--project', config], { stdio: 'inherit' });
    return {
      ...require(path.join(temporary, 'dist', 'pollingScope.js')),
      ...require(path.join(temporary, 'dist', 'apiClient.js')),
      ...require(path.join(temporary, 'dist', 'cameraPreviewState.js')),
      ...require(path.join(temporary, 'dist', 'experimentRunState.js')),
    };
  } finally {
    fs.rmSync(temporary, { recursive: true, force: true });
  }
}

const { createPollingScope, runScopedSerialTask, requestJson, requestJsonStrict, requestBlobStrict, ApiRequestError, apiErrorMessage, matchesSelectedCameraFrame, createExperimentOperationGate, chooseStoredRunId, verifiedExperimentResult } = loadModules();

async function main() {
  const diagnostic = new ApiRequestError("Conflict", "ATL-SETTINGS", "request-123", {section:"runtime"});
  assert.equal(apiErrorMessage(diagnostic), "Conflict · ATL-SETTINGS · Request request-123");
  assert.deepEqual(diagnostic.details, {section:"runtime"});
  assert.equal(apiErrorMessage(new Error("offline")), "offline");

  const experimentGate = createExperimentOperationGate();
  const initial = experimentGate.begin();
  assert.ok(initial);
  assert.equal(experimentGate.begin(), null);
  experimentGate.retire();
  const current = experimentGate.begin();
  assert.equal(initial.isCurrent(), false);
  initial.finish();
  assert.equal(current.isCurrent(), true);
  assert.equal(experimentGate.begin(), null);
  current.finish();
  assert.equal(current.isCurrent(), false);
  assert.ok(experimentGate.begin());
  const storedRuns = [{run_id:'a'}, {run_id:'b'}];
  assert.equal(chooseStoredRunId(storedRuns), 'a');
  assert.equal(chooseStoredRunId(storedRuns,'b'), 'b');
  assert.equal(chooseStoredRunId(storedRuns,'missing'), '');
  assert.equal(chooseStoredRunId(storedRuns,''), '');
  assert.equal(chooseStoredRunId([]), '');
  assert.equal(verifiedExperimentResult('b',storedRuns[0]), null);
  assert.equal(verifiedExperimentResult('',storedRuns[0]), null);
  assert.equal(verifiedExperimentResult('a',null), null);
  assert.equal(verifiedExperimentResult('a',storedRuns[0]), storedRuns[0]);
  console.log('[PASS] 16 experiment operation/selection assertions');

  const physical = {active_source_id:'camera_a',simulation_enabled:false,frame_available:true,stale:false,origin:'upload'};
  const synthetic = {...physical,active_source_id:'simulation_camera_b',simulation_enabled:true,origin:'simulation'};
  assert.equal(matchesSelectedCameraFrame(physical,'camera_a','esp32'),true);
  assert.equal(matchesSelectedCameraFrame(synthetic,'simulation_camera_b','simulation'),true);
  assert.equal(matchesSelectedCameraFrame(null,'camera_a','esp32'),false);
  for (const patch of [{active_source_id:'camera_b'},{active_source_id:null},{frame_available:false},{stale:true},{simulation_enabled:true},{origin:null},{origin:'simulation'},{simulation_fault:'fault'}]) assert.equal(matchesSelectedCameraFrame({...physical,...patch},'camera_a','esp32'),false);
  assert.equal(matchesSelectedCameraFrame(synthetic,'simulation_camera','simulation'),false);
  assert.equal(matchesSelectedCameraFrame({...synthetic,origin:'upload'},'simulation_camera_b','simulation'),false);
  assert.equal(matchesSelectedCameraFrame({...synthetic,simulation_fault:'fault'},'simulation_camera_b','simulation'),false);
  assert.equal(matchesSelectedCameraFrame(synthetic,'simulation_camera_b','esp32'),false);
  console.log('[PASS] 15 selected camera source/frame admission cases');
  const inFlight = { current: null };
  const old = createPollingScope();
  const latest = createPollingScope();
  let release;
  const gate = new Promise(resolve => { release = resolve; });
  const published = [];
  const errors = [];
  let starts = 0;
  const slow = runScopedSerialTask(inFlight, old, async context => {
    starts++;
    await gate;
    if (context.isCurrent()) published.push('old');
    throw new Error('retired failure');
  }, error => errors.push(error));
  await Promise.resolve();
  assert.equal(starts, 1);
  old.retire();
  assert.equal(old.signal.aborted, true);
  assert.equal(runScopedSerialTask(inFlight, latest, async () => { starts++; }, () => {}), slow);
  release();
  await slow;
  assert.deepEqual(published, []);
  assert.deepEqual(errors, []);
  await runScopedSerialTask(inFlight, latest, async context => {
    starts++;
    if (context.isCurrent()) published.push('latest');
  }, error => errors.push(error));
  assert.equal(starts, 2);
  assert.deepEqual(published, ['latest']);
  assert.equal(inFlight.current, null);
  await runScopedSerialTask(inFlight, latest, async () => { throw new Error('current'); }, error => errors.push(error.message));
  assert.deepEqual(errors, ['current']);
  const unmounted = createPollingScope();
  unmounted.retire();
  await runScopedSerialTask(inFlight, unmounted, async () => { throw new Error('must not start'); }, error => errors.push(error));
  assert.deepEqual(errors, ['current']);

  const originalFetch = global.fetch;
  const originalError = console.error;
  const originalInfo = console.info;
  const logs = [];
  console.error = (...args) => logs.push(args);
  console.info = () => {};
  try {
    global.fetch = async () => new Response(JSON.stringify({ ok: true, data: { value: 7 }, meta: { request_id: 'r1' } }));
    assert.deepEqual(await requestJsonStrict('/success'), { value: 7 });
    global.fetch = async () => new Response(JSON.stringify({ ok: false, error: { code: 'X', message: 'failed' }, meta: { request_id: 'r2' } }), { status: 409 });
    await assert.rejects(requestJsonStrict('/error'), error => error instanceof ApiRequestError && error.code === 'X' && error.requestId === 'r2');
    assert.equal(await requestJson('/fallback', 99), 99);
    global.fetch = async () => new Response('not json', { status: 502 });
    await assert.rejects(requestJsonStrict('/invalid'), /without a JSON response/);
    const nativeSetTimeout=global.setTimeout,nativeClearTimeout=global.clearTimeout;
    let expireRead;
    try {
      global.setTimeout=(callback,delay)=>{assert.equal(delay,15000);expireRead=callback;return 123;};
      global.clearTimeout=()=>{};
      global.fetch=(_url,options)=>new Promise((_resolve,reject)=>options.signal.addEventListener('abort',()=>reject(options.signal.reason),{once:true}));
      const timed=requestJsonStrict('/read-deadline');
      expireRead();
      await assert.rejects(timed,error=>error instanceof ApiRequestError&&error.code==='ATL-FE-API-003');
    } finally {global.setTimeout=nativeSetTimeout;global.clearTimeout=nativeClearTimeout;}
    const baselineLogs = logs.length;
    const controller = new AbortController();
    let bodyStarted;
    const bodyGate = new Promise(resolve => { bodyStarted = resolve; });
    global.fetch = async (_url, options) => {
      assert.notEqual(options.signal, controller.signal);
      assert.equal(options.signal.aborted, false); // Combined read deadline must still forward parent cancellation.
      return { ok: true, status: 200, json: () => new Promise((_resolve, reject) => {
        options.signal.addEventListener('abort', () => reject(options.signal.reason), { once: true });
        bodyStarted();
      }) };
    };
    const pending = requestJson('/abort-body', 99, { signal: controller.signal });
    await bodyGate;
    controller.abort();
    await assert.rejects(pending, { name: 'AbortError' });
    await assert.rejects(requestJson('/pre-aborted', 99, { signal: controller.signal }), { name: 'AbortError' });
    assert.equal(logs.length, baselineLogs);
    const late = new AbortController();
    global.fetch = async () => ({ ok: true, status: 200, json: async () => { late.abort(); return { ok: true, data: 3 }; } });
    await assert.rejects(requestJsonStrict('/late', { signal: late.signal }), { name: 'AbortError' });
    assert.equal(logs.length, baselineLogs);
    const binaryBytes = new Uint8Array([80, 75, 3, 4, 1, 2]);
    global.fetch = async () => new Response(binaryBytes, { headers: { 'Content-Type': 'application/zip', 'X-Request-ID': 'binary-success' } });
    assert.deepEqual(new Uint8Array(await (await requestBlobStrict('/binary')).arrayBuffer()), binaryBytes);
    global.fetch = async () => new Response(JSON.stringify({ok:false,error:{code:'EXPORT_REJECTED',message:'Invalid stored run'},meta:{request_id:'binary-error'}}), {status:409,headers:{'Content-Type':'application/json'}});
    await assert.rejects(requestBlobStrict('/binary-error'), error => error instanceof ApiRequestError && error.code === 'EXPORT_REJECTED' && error.requestId === 'binary-error');
    global.fetch = async () => new Response(JSON.stringify({ok:false,error:{code:'EXPORT_REJECTED',message:'Header identity'}}), {status:409,headers:{'Content-Type':'application/json','X-Request-ID':'binary-fallback'}});
    await assert.rejects(requestBlobStrict('/binary-header-fallback'), error => error instanceof ApiRequestError && error.code === 'EXPORT_REJECTED' && error.requestId === 'binary-fallback');
    global.fetch = async () => new Response('bad gateway', {status:502,headers:{'Content-Type':'text/plain','X-Request-ID':'binary-header'}});
    await assert.rejects(requestBlobStrict('/binary-invalid'), error => error instanceof ApiRequestError && error.requestId === 'binary-header');
    global.fetch = async () => new Response('{}', {headers:{'Content-Type':'application/json'}});
    await assert.rejects(requestBlobStrict('/binary-wrong-type'), /Expected application\/zip/);
    const binaryLogs = logs.length;
    const binaryAbort = new AbortController(); let beginBinaryBody;
    const binaryBodyGate = new Promise(resolve=>{beginBinaryBody=resolve;});
    global.fetch = async (_url,options) => ({ok:true,status:200,headers:new Headers({'Content-Type':'application/zip'}),blob:()=>new Promise((_resolve,reject)=>{options.signal.addEventListener('abort',()=>reject(options.signal.reason),{once:true});beginBinaryBody();})});
    const binaryPending=requestBlobStrict('/binary-body-abort',{signal:binaryAbort.signal});await binaryBodyGate;binaryAbort.abort();await assert.rejects(binaryPending,{name:'AbortError'});

    await assert.rejects(requestBlobStrict('/binary-pre-abort', {signal:controller.signal}), {name:'AbortError'});
    const binaryLate = new AbortController();
    global.fetch = async () => ({ok:true,status:200,headers:new Headers({'Content-Type':'application/zip'}),blob:async()=>{binaryLate.abort();return new Blob([binaryBytes]);}});
    await assert.rejects(requestBlobStrict('/binary-late-abort',{signal:binaryLate.signal}),{name:'AbortError'});
    const binaryErrorAbort = new AbortController();
    global.fetch = async () => ({ok:false,status:409,headers:new Headers({'Content-Type':'application/json'}),json:async()=>{binaryErrorAbort.abort();return {ok:false,error:{code:'EXPORT_REJECTED',message:'Retired error'}};}});
    await assert.rejects(requestBlobStrict('/binary-error-abort',{signal:binaryErrorAbort.signal}),{name:'AbortError'});
    assert.equal(logs.length,binaryLogs);
    console.log('[PASS] binary export bytes, envelope/header request IDs, wrong media type and abort semantics');
  } finally {
    global.fetch = originalFetch;
    console.error = originalError;
    console.info = originalInfo;
  }
  console.log('[PASS] scoped single-flight, retirement, stale errors, API envelopes, fallback and abort semantics');
}
main().catch(error => { console.error(error); process.exitCode = 1; });
