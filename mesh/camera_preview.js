(() => {
  // HP18 / HP18-F01 bounded shared-scene optical camera preview adapter.
  // Resolves THREE from NiceGUI's registered "nicegui-scene" ESM module (three ^0.187.0)
  // and reuses the active ui.scene WebGLRenderer/Scene without duplicate contexts.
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
    tmpViewport: null,
    tmpScissor: null,
    tmpColor: null,
    renderer: null,
    scene: null,
    failed: false,
  };

  function setBadge(index, text, tone) {
    const el = document.querySelector(`[data-md01-status="${index}"]`);
    if (!el) return;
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
    active.tmpViewport = null;
    active.tmpScissor = null;
    active.tmpColor = null;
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

    // Re-check element after async import to avoid binding to a disposed/replaced scene.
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
        setBadge(i, active.live ? 'Starting…' : 'Waiting', active.live ? 'info' : 'neutral');
      }

      active.raf = requestAnimationFrame((ts) => tick(gen, ts));
    } catch (err) {
      console.warn('MD-01 preview init failed:', err);
      stop(cfg.sceneId);
      setAllBadges(count, 'Preview init failed', 'negative');
    }
  }

  function setLive(sceneId, live, statusText) {
    if (String(active.sceneId) !== String(sceneId)) return;
    active.live = Boolean(live);
    if (!active.live) {
      for (let i = 0; i < active.contexts.length; i += 1) {
        const c = active.canvases[i];
        if (c) clearCanvas(active.contexts[i], c.width, c.height);
        setBadge(i, statusText || 'Unavailable', 'warning');
      }
    }
  }

  window.meshCameraPreviews = { start, setLive, stop };
})();
