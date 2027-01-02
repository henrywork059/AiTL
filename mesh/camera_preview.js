(() => {
  // HP18 / HP18-F01 / HP19 bounded shared-scene optical camera preview + detection overlay adapter.
  // Resolves THREE from NiceGUI's registered "nicegui-scene" ESM module (three ^0.187.0)
  // and reuses the active ui.scene WebGLRenderer/Scene without duplicate contexts.
  //
  // HP19.03 occlusion note: inter-object occlusion uses a bounded front-to-back 9-point
  // sample test against strictly closer entities' projected boxes (O(N^2) over <=60 entities,
  // zero extra render passes). Static mesh silhouettes/cutouts are not per-pixel segmented.
  if (window.meshCameraPreviews) return;

  let cachedThree = null;
  let pendingThree = null;

  function loadThree() {
    if (cachedThree) return Promise.resolve(cachedThree);
    if (!pendingThree) {
      pendingThree = import('nicegui-scene')
        .then((mod) => {
          const ns = mod && mod.THREE ? mod.THREE : null;
          if (ns) cachedThree = ns;
          return ns;
        })
        .catch((err) => {
          pendingThree = null;
          throw err;
        });
    }
    return pendingThree;
  }

  // Oriented 3D box edge index pairs (8 corners: x sign bit 0, y sign bit 1, z sign bit 2).
  const BOX_EDGES = [
    [0, 1], [2, 3], [4, 5], [6, 7],
    [0, 2], [1, 3], [4, 6], [5, 7],
    [0, 4], [1, 5], [2, 6], [3, 7],
  ];
  const SAMPLE_UV = [
    [0.5, 0.5],
    [0.2, 0.2], [0.8, 0.2], [0.2, 0.8], [0.8, 0.8],
    [0.5, 0.2], [0.5, 0.8], [0.2, 0.5], [0.8, 0.5],
  ];

  const active = {
    sceneId: null,
    generation: 0,
    raf: null,
    live: false,
    targets: [],
    cameras: [],
    buffers: [],
    imageDatas: [],
    canvases: [],
    contexts: [],
    specs: [],
    lastFrameMs: [],
    slotEnabled: [],
    tmpViewport: null,
    tmpScissor: null,
    tmpColor: null,
    // Preallocated scratch buffers for HP19 projection (zero per-frame unbounded allocation).
    cornersX: new Float64Array(8),
    cornersY: new Float64Array(8),
    cornersZ: new Float64Array(8),
    projectedPool: [],
    detectionSource: 'sim_tracking',
    detections: [],
    emitBoxes: false,
    lastEmitMs: 0,
    renderer: null,
    scene: null,
    failed: false,
  };

  function setBadge(index, text, tone) {
    const el = document.querySelector(`[data-md01-status="${index}"]`);
    if (!el || el.dataset.physOwner === '1') return;
    el.textContent = text;
    el.dataset.tone = tone || 'neutral';
    el.style.background =
      tone === 'positive' ? '#15803d' : tone === 'warning' ? '#b45309' : tone === 'negative' ? '#b91c1c' : '#475569';
  }

  function setAllBadges(count, text, tone) {
    for (let i = 0; i < count; i += 1) {
      setBadge(i, text, tone);
    }
  }

  function clearCanvas(ctx, w, h) {
    if (!ctx) return;
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(0, 0, w, h);
  }

  function stop(sceneId) {
    if (sceneId != null && active.sceneId != null && String(active.sceneId) !== String(sceneId)) {
      return;
    }
    active.generation += 1;
    if (active.raf != null) {
      cancelAnimationFrame(active.raf);
      active.raf = null;
    }
    for (const rt of active.targets) {
      try { rt && rt.dispose && rt.dispose(); } catch (_) {}
    }
    for (let i = 0; i < active.contexts.length; i += 1) {
      const c = active.canvases[i];
      if (c) clearCanvas(active.contexts[i], c.width, c.height);
    }
    active.targets = [];
    active.cameras = [];
    active.buffers = [];
    active.imageDatas = [];
    active.canvases = [];
    active.contexts = [];
    active.specs = [];
    active.lastFrameMs = [];
    active.slotEnabled = [];
    active.tmpViewport = null;
    active.tmpScissor = null;
    active.tmpColor = null;
    active.detections = [];
    active.projectedPool.length = 0;
    active.renderer = null;
    active.scene = null;
    active.sceneId = null;
    active.live = false;
    active.failed = false;
  }

  function resolveSceneElement(sceneId) {
    if (typeof window.getElement === 'function') {
      const el = window.getElement(sceneId);
      if (el) return el;
    }
    const dom = document.getElementById(`c${sceneId}`);
    return dom && dom.__vueParentComponent ? dom.__vueParentComponent.proxy : null;
  }

  function checkCapabilities(THREE, renderer, mainCamera) {
    if (!THREE) return 'Missing THREE export';
    for (const ctor of ['WebGLRenderTarget', 'Vector4', 'Color']) {
      if (typeof THREE[ctor] !== 'function') return `Missing THREE.${ctor}`;
    }
    if (!renderer) return 'Missing renderer';
    for (const fn of [
      'getRenderTarget',
      'setRenderTarget',
      'readRenderTargetPixels',
      'getViewport',
      'setViewport',
      'getScissor',
      'setScissor',
      'getScissorTest',
      'setScissorTest',
      'getClearColor',
      'getClearAlpha',
      'setClearColor',
      'clear',
      'render',
    ]) {
      if (typeof renderer[fn] !== 'function') return `Missing renderer.${fn}`;
    }
    if (!mainCamera || typeof mainCamera.clone !== 'function') return 'Missing camera.clone';
    return null;
  }

  // Project a view-space point (vx, vy, vz <= -near) into pixel coordinates using projMatrix elements.
  function projectViewPoint(vx, vy, vz, p, w, h, out) {
    const cx = p[0] * vx + p[4] * vy + p[8] * vz + p[12];
    const cy = p[1] * vx + p[5] * vy + p[9] * vz + p[13];
    const cw = p[3] * vx + p[7] * vy + p[11] * vz + p[15];
    if (cw <= 1e-6) return false;
    const nx = cx / cw;
    const ny = cy / cw;
    const px = (nx * 0.5 + 0.5) * w;
    const py = (0.5 - ny * 0.5) * h;
    if (px < out.minX) out.minX = px;
    if (px > out.maxX) out.maxX = px;
    if (py < out.minY) out.minY = py;
    if (py > out.maxY) out.maxY = py;
    return true;
  }

  // HP19.01–HP19.04: project oriented 3D boxes, clip near plane & viewport, filter occluded entities, draw labels.
  function drawOverlay(i) {
    const cam = active.cameras[i];
    const ctx = active.contexts[i];
    const spec = active.specs[i];
    const items = active.detections;
    if (!cam || !ctx || !spec || !items || items.length === 0) return;

    const w = spec.width;
    const h = spec.height;
    const source = active.detectionSource;

    // Modular boundary (HP19.07): future physical AI 2D detections can render directly without 3D projection.
    if (source === 'ai_camera') {
      drawBoxList(ctx, items, w, h);
      return;
    }

    cam.updateMatrixWorld();
    const vm = cam.matrixWorldInverse.elements;
    const pm = cam.projectionMatrix.elements;
    const near = cam.near || 0.05;
    const cxArr = active.cornersX;
    const cyArr = active.cornersY;
    const czArr = active.cornersZ;

    const boxes = active.projectedPool;
    let count = 0;

    for (let idx = 0; idx < items.length; idx += 1) {
      const it = items[idx];
      const hl = (it.length || 1) * 0.5;
      const hw = (it.width || 1) * 0.5;
      const hh = (it.height || 1) * 0.5;
      const cosH = Math.cos(it.heading || 0);
      const sinH = Math.sin(it.heading || 0);

      let anyInFront = false;
      let depthSum = 0;
      for (let c = 0; c < 8; c += 1) {
        const lx = (c & 1) ? hl : -hl;
        const ly = (c & 2) ? hw : -hw;
        const lz = (c & 4) ? hh : -hh;
        const wx = it.x + lx * cosH - ly * sinH;
        const wy = it.y + lx * sinH + ly * cosH;
        const wz = it.z + lz;
        const vx = vm[0] * wx + vm[4] * wy + vm[8] * wz + vm[12];
        const vy = vm[1] * wx + vm[5] * wy + vm[9] * wz + vm[13];
        const vz = vm[2] * wx + vm[6] * wy + vm[10] * wz + vm[14];
        cxArr[c] = vx;
        cyArr[c] = vy;
        czArr[c] = vz;
        if (vz <= -near) anyInFront = true;
        depthSum += -vz;
      }
      if (!anyInFront) continue;

      let rec = boxes[count];
      if (!rec) {
        rec = { minX: 0, minY: 0, maxX: 0, maxY: 0, depth: 0, label: '', color: '', textColor: '' };
        boxes[count] = rec;
      }
      rec.minX = Infinity;
      rec.minY = Infinity;
      rec.maxX = -Infinity;
      rec.maxY = -Infinity;

      let anyProjected = false;
      // Project corners in front of the near plane.
      for (let c = 0; c < 8; c += 1) {
        if (czArr[c] <= -near) {
          if (projectViewPoint(cxArr[c], cyArr[c], czArr[c], pm, w, h, rec)) anyProjected = true;
        }
      }
      // Clip any edge intersecting the near plane vz = -near.
      for (let e = 0; e < 12; e += 1) {
        const a = BOX_EDGES[e][0];
        const b = BOX_EDGES[e][1];
        const za = czArr[a];
        const zb = czArr[b];
        const inA = za <= -near;
        const inB = zb <= -near;
        if (inA === inB) continue;
        const t = (-near - za) / (zb - za);
        const vx = cxArr[a] + (cxArr[b] - cxArr[a]) * t;
        const vy = cyArr[a] + (cyArr[b] - cyArr[a]) * t;
        if (projectViewPoint(vx, vy, -near, pm, w, h, rec)) anyProjected = true;
      }
      if (!anyProjected) continue;

      // Clip to preview image boundaries.
      const x1 = Math.max(0, rec.minX);
      const y1 = Math.max(0, rec.minY);
      const x2 = Math.min(w, rec.maxX);
      const y2 = Math.min(h, rec.maxY);
      if (x2 - x1 < 3 || y2 - y1 < 3) continue;

      rec.minX = x1;
      rec.minY = y1;
      rec.maxX = x2;
      rec.maxY = y2;
      rec.depth = depthSum * 0.125;
      rec.cls = it.cls || 'Car';
      rec.label = it.label;
      rec.color = it.color;
      rec.textColor = it.textColor || '#ffffff';
      count += 1;
    }

    if (count === 0) return;

    // Trim slice view and sort front-to-back by average view-space depth for occlusion check.
    const visible = boxes.slice(0, count);
    visible.sort((a, b) => a.depth - b.depth);

    const drawList = [];
    for (let a = 0; a < visible.length; a += 1) {
      const box = visible[a];
      const bw = box.maxX - box.minX;
      const bh = box.maxY - box.minY;
      let occluded = true;
      for (let s = 0; s < SAMPLE_UV.length; s += 1) {
        const px = box.minX + bw * SAMPLE_UV[s][0];
        const py = box.minY + bh * SAMPLE_UV[s][1];
        let covered = false;
        for (let b = 0; b < a; b += 1) {
          const occ = visible[b];
          if (px >= occ.minX && px <= occ.maxX && py >= occ.minY && py <= occ.maxY) {
            covered = true;
            break;
          }
        }
        if (!covered) {
          occluded = false;
          break;
        }
      }
      if (!occluded) drawList.push(box);
    }

    // TM01-R1: emit strictly anonymous occlusion-filtered 2D boxes (no IDs/positions/speeds).
    if (active.emitBoxes && i === 0) {
      const nowMs = performance.now();
      if (nowMs - active.lastEmitMs >= 200) {
        active.lastEmitMs = nowMs;
        const vp = document.querySelector('[data-mesh-city-viewport]');
        if (vp) {
          const anon = drawList.map((b) => ({
            cls: b.cls,
            x1: Number(b.minX.toFixed(1)),
            y1: Number(b.minY.toFixed(1)),
            x2: Number(b.maxX.toFixed(1)),
            y2: Number(b.maxY.toFixed(1)),
          }));
          vp.dispatchEvent(new CustomEvent('mesh-alg-boxes', { detail: { w, h, boxes: anon } }));
        }
      }
    }

    // Draw farthest-to-nearest so closer labels sit cleanly on top.
    drawList.reverse();
    drawBoxList(ctx, drawList, w, h);
  }

  function drawBoxList(ctx, list, w, h) {
    ctx.save();
    ctx.font = '600 10px system-ui, -apple-system, sans-serif';
    ctx.textBaseline = 'middle';
    const labelH = 14;
    const padX = 4;

    for (let i = 0; i < list.length; i += 1) {
      const b = list[i];
      const x = Math.round(b.minX) + 0.5;
      const y = Math.round(b.minY) + 0.5;
      const bw = Math.max(1, Math.round(b.maxX - b.minX));
      const bh = Math.max(1, Math.round(b.maxY - b.minY));

      ctx.strokeStyle = b.color;
      ctx.lineWidth = 1.5;
      ctx.strokeRect(x, y, bw, bh);

      if (!b.label) continue;
      const textW = Math.ceil(ctx.measureText(b.label).width);
      const tagW = Math.min(w, textW + padX * 2);
      const tagX = Math.max(0, Math.min(w - tagW, Math.floor(b.minX)));
      // Place label above box when space permits; otherwise tuck inside top edge.
      const tagY = b.minY >= labelH + 1 ? Math.floor(b.minY - labelH - 1) : Math.max(0, Math.min(h - labelH, Math.floor(b.minY)));

      ctx.fillStyle = b.color;
      ctx.fillRect(tagX, tagY, tagW, labelH);
      ctx.fillStyle = b.textColor || '#ffffff';
      ctx.fillText(b.label, tagX + padX, tagY + labelH * 0.5 + 0.5, tagW - padX * 2);
    }
    ctx.restore();
  }

  function renderOne(i) {
    const renderer = active.renderer;
    const scene = active.scene;
    const cam = active.cameras[i];
    const rt = active.targets[i];
    const ctx = active.contexts[i];
    const spec = active.specs[i];
    const img = active.imageDatas[i];
    if (!renderer || !scene || !cam || !rt || !ctx || !spec || !img) {
      return { ok: false, reason: 'Preview state incomplete' };
    }

    const w = spec.width;
    const h = spec.height;
    let prevTarget = null;
    let prevAutoClear = true;
    let prevScissorTest = false;
    let prevAlpha = 1;
    let capturedTarget = false;
    let capturedAutoClear = false;
    let capturedScissorTest = false;
    let capturedViewport = false;
    let capturedScissor = false;
    let capturedClear = false;

    try {
      prevTarget = renderer.getRenderTarget();
      capturedTarget = true;
      prevAutoClear = renderer.autoClear;
      capturedAutoClear = true;
      prevScissorTest = renderer.getScissorTest();
      capturedScissorTest = true;
      renderer.getViewport(active.tmpViewport);
      capturedViewport = true;
      renderer.getScissor(active.tmpScissor);
      capturedScissor = true;
      renderer.getClearColor(active.tmpColor);
      prevAlpha = renderer.getClearAlpha();
      capturedClear = true;

      renderer.autoClear = true;
      renderer.setScissorTest(false);
      renderer.setRenderTarget(rt);
      renderer.setViewport(0, 0, w, h);
      renderer.setClearColor(0xdbe7ee, 1);
      renderer.clear(true, true, true);
      renderer.render(scene, cam);
      renderer.readRenderTargetPixels(rt, 0, 0, w, h, active.buffers[i]);

      // Flip Y into reusable ImageData buffer.
      const src = active.buffers[i];
      const dst = img.data;
      const rowBytes = w * 4;
      for (let y = 0; y < h; y += 1) {
        const srcOff = (h - 1 - y) * rowBytes;
        const dstOff = y * rowBytes;
        dst.set(src.subarray(srcOff, srcOff + rowBytes), dstOff);
      }
      ctx.putImageData(img, 0, 0);

      // Isolate overlay errors so preview image & main 3D stay intact (HP19.06).
      try {
        drawOverlay(i);
      } catch (ovErr) {
        console.warn('MD-01 overlay draw failed:', ovErr);
      }
      return { ok: true, reason: null };
    } catch (err) {
      console.warn('MD-01 preview render failed:', err);
      return { ok: false, reason: 'Render pass failed' };
    } finally {
      if (capturedTarget) {
        try { renderer.setRenderTarget(prevTarget); } catch (_) {}
      }
      if (capturedViewport) {
        try { renderer.setViewport(active.tmpViewport); } catch (_) {}
      }
      if (capturedScissor) {
        try { renderer.setScissor(active.tmpScissor); } catch (_) {}
      }
      if (capturedScissorTest) {
        try { renderer.setScissorTest(prevScissorTest); } catch (_) {}
      }
      if (capturedClear) {
        try { renderer.setClearColor(active.tmpColor, prevAlpha); } catch (_) {}
      }
      if (capturedAutoClear) {
        try { renderer.autoClear = prevAutoClear; } catch (_) {}
      }
    }
  }

  function tick(gen, ts) {
    if (gen !== active.generation || active.failed) return;
    if (active.live && !document.hidden) {
      for (let i = 0; i < active.specs.length; i += 1) {
        if (active.slotEnabled[i] === false) continue;
        const minDt = 1000 / Math.max(1, active.specs[i].maxFps || 15);
        if (ts - (active.lastFrameMs[i] || 0) >= minDt) {
          active.lastFrameMs[i] = ts;
          const res = renderOne(i);
          if (res.ok) {
            setBadge(i, 'SIM LIVE', 'positive');
          } else {
            active.failed = true;
            setBadge(i, res.reason || 'Preview unavailable', 'negative');
            return;
          }
        }
      }
    }
    active.raf = requestAnimationFrame((nextTs) => tick(gen, nextTs));
  }

  async function start(cfg, attempt = 0) {
    if (attempt === 0) stop();
    if (!cfg || !cfg.sceneId || !Array.isArray(cfg.specs)) return;
    const gen = active.generation;
    const count = cfg.specs.length;

    const comp = resolveSceneElement(cfg.sceneId);
    const scene = comp && comp.scene;
    const mainCamera = comp && comp.camera;
    const renderer = comp && comp.renderer;

    if (!scene || !mainCamera || !renderer) {
      if (attempt < 20) {
        setTimeout(() => {
          if (gen === active.generation) start(cfg, attempt + 1);
        }, 100);
        return;
      }
      const missing = !comp
        ? 'Missing scene element'
        : !scene
          ? 'Missing scene'
          : !mainCamera
            ? 'Missing camera'
            : 'Missing renderer';
      setAllBadges(count, missing, 'warning');
      return;
    }

    let THREE;
    try {
      THREE = await loadThree();
    } catch (err) {
      if (gen !== active.generation) return;
      console.warn('Failed to import nicegui-scene:', err);
      setAllBadges(count, 'THREE import failed', 'warning');
      return;
    }
    if (gen !== active.generation) return;

    const liveComp = resolveSceneElement(cfg.sceneId);
    if (!liveComp || liveComp.scene !== scene || liveComp.renderer !== renderer) {
      return;
    }

    const capError = checkCapabilities(THREE, renderer, mainCamera);
    if (capError) {
      setAllBadges(count, capError, 'warning');
      return;
    }

    try {
      active.sceneId = cfg.sceneId;
      active.renderer = renderer;
      active.scene = scene;
      active.specs = cfg.specs;
      active.live = Boolean(cfg.live);
      active.detectionSource = cfg.detectionSource || 'sim_tracking';
      active.detections = Array.isArray(cfg.detections) ? cfg.detections : [];
      active.tmpViewport = new THREE.Vector4();
      active.tmpScissor = new THREE.Vector4();
      active.tmpColor = new THREE.Color();

      for (let i = 0; i < count; i += 1) {
        const s = cfg.specs[i];
        const canvas = document.querySelector(`[data-md01-canvas="${i}"]`);
        const ctx = canvas ? canvas.getContext('2d') : null;
        if (canvas) {
          canvas.width = s.width;
          canvas.height = s.height;
        }
        const cam = mainCamera.clone();
        cam.fov = s.vfovDeg;
        cam.aspect = s.width / s.height;
        cam.near = 0.05;
        cam.far = 200;
        cam.up.set(0, 0, 1);
        cam.position.set(s.pos[0], s.pos[1], s.pos[2]);
        cam.lookAt(s.target[0], s.target[1], s.target[2]);
        cam.updateProjectionMatrix();

        const rt = new THREE.WebGLRenderTarget(s.width, s.height);
        active.targets.push(rt);
        const buf = new Uint8Array(s.width * s.height * 4);
        const img = ctx ? ctx.createImageData(s.width, s.height) : null;

        active.canvases.push(canvas);
        active.contexts.push(ctx);
        active.cameras.push(cam);
        active.buffers.push(buf);
        active.imageDatas.push(img);
        active.lastFrameMs.push(0);
        active.slotEnabled.push(true);
        setBadge(i, active.live ? 'Starting…' : 'Waiting', active.live ? 'info' : 'neutral');
      }

      active.raf = requestAnimationFrame((ts) => tick(gen, ts));
    } catch (err) {
      console.warn('MD-01 preview init failed:', err);
      stop(cfg.sceneId);
      setAllBadges(count, 'Preview init failed', 'negative');
    }
  }

  function setDetections(sceneId, source, items) {
    if (String(active.sceneId) !== String(sceneId)) return;
    active.detectionSource = source || 'sim_tracking';
    active.detections = Array.isArray(items) ? items : [];
  }

  function setEmitBoxes(sceneId, enabled) {
    if (String(active.sceneId) !== String(sceneId)) return;
    active.emitBoxes = Boolean(enabled);
    active.lastEmitMs = 0;
  }

  function setSlotEnabled(sceneId, index, enabled) {
    if (String(active.sceneId) !== String(sceneId)) return;
    if (index < 0 || index >= active.specs.length) return;
    const next = Boolean(enabled);
    if (active.slotEnabled[index] === next) return;
    active.slotEnabled[index] = next;
    if (next) {
      active.lastFrameMs[index] = 0;
    } else {
      const c = active.canvases[index];
      if (c) clearCanvas(active.contexts[index], c.width, c.height);
    }
  }

  function setLive(sceneId, live, statusText) {
    if (String(active.sceneId) !== String(sceneId)) return;
    active.live = Boolean(live);
    if (!active.live) {
      active.detections = [];
      for (let i = 0; i < active.contexts.length; i += 1) {
        const c = active.canvases[i];
        if (c) clearCanvas(active.contexts[i], c.width, c.height);
        setBadge(i, statusText || 'Unavailable', 'warning');
      }
    }
  }

  window.meshCameraPreviews = { start, setDetections, setEmitBoxes, setSlotEnabled, setLive, stop };
})();
