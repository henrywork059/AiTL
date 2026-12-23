(() => {
  // HP18 bounded shared-scene optical camera preview adapter.
  // Reuses the active NiceGUI ui.scene WebGLRenderer/Scene without duplicate contexts.
  if (window.meshCameraPreviews) return;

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

  function renderOne(i) {
    const renderer = active.renderer;
    const scene = active.scene;
    const cam = active.cameras[i];
    const rt = active.targets[i];
    const ctx = active.contexts[i];
    const spec = active.specs[i];
    if (!renderer || !scene || !cam || !rt || !ctx || !spec) return false;

    const w = spec.width;
    const h = spec.height;
    const prevTarget = renderer.getRenderTarget();
    const prevAutoClear = renderer.autoClear;
    const prevScissorTest = renderer.getScissorTest();
    const prevViewport = renderer.getViewport ? renderer.getViewport(cam._tmpVp || (cam._tmpVp = { x: 0, y: 0, z: 0, w: 0 })) : null;
    const prevScissor = renderer.getScissor ? renderer.getScissor(cam._tmpSc || (cam._tmpSc = { x: 0, y: 0, z: 0, w: 0 })) : null;
    const prevAlpha = renderer.getClearAlpha ? renderer.getClearAlpha() : 1;
    let prevColor = null;
    if (renderer.getClearColor && cam._tmpCol) {
      prevColor = renderer.getClearColor(cam._tmpCol);
    } else if (renderer.getClearColor && window.THREE && window.THREE.Color) {
      cam._tmpCol = new window.THREE.Color();
      prevColor = renderer.getClearColor(cam._tmpCol);
    }

    try {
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
      const dst = active.imageDatas[i].data;
      const rowBytes = w * 4;
      for (let y = 0; y < h; y += 1) {
        const srcOff = (h - 1 - y) * rowBytes;
        const dstOff = y * rowBytes;
        dst.set(src.subarray(srcOff, srcOff + rowBytes), dstOff);
      }
      ctx.putImageData(active.imageDatas[i], 0, 0);
      return true;
    } catch (err) {
      console.warn('MD-01 preview render failed:', err);
      return false;
    } finally {
      renderer.setRenderTarget(prevTarget);
      if (prevViewport && renderer.setViewport) {
        renderer.setViewport(prevViewport.x, prevViewport.y, prevViewport.z, prevViewport.w);
      }
      if (prevScissor && renderer.setScissor) {
        renderer.setScissor(prevScissor.x, prevScissor.y, prevScissor.z, prevScissor.w);
      }
      renderer.setScissorTest(prevScissorTest);
      if (prevColor && renderer.setClearColor) {
        renderer.setClearColor(prevColor, prevAlpha);
      }
      renderer.autoClear = prevAutoClear;
    }
  }

  function tick(gen, ts) {
    if (gen !== active.generation || active.failed) return;
    if (active.live && !document.hidden) {
      for (let i = 0; i < active.specs.length; i += 1) {
        const minDt = 1000 / Math.max(1, active.specs[i].maxFps || 15);
        if (ts - (active.lastFrameMs[i] || 0) >= minDt) {
          active.lastFrameMs[i] = ts;
          const ok = renderOne(i);
          if (ok) {
            setBadge(i, 'SIM LIVE', 'positive');
          } else {
            active.failed = true;
            setBadge(i, 'Preview unavailable', 'negative');
            return;
          }
        }
      }
    }
    active.raf = requestAnimationFrame((nextTs) => tick(gen, nextTs));
  }

  function start(cfg, attempt = 0) {
    stop();
    if (!cfg || !cfg.sceneId || !Array.isArray(cfg.specs)) return;
    const gen = active.generation;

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
      for (let i = 0; i < cfg.specs.length; i += 1) {
        setBadge(i, 'Renderer unavailable', 'warning');
      }
      return;
    }

    const THREE_REF = window.THREE;
    const hasApis =
      typeof renderer.getRenderTarget === 'function' &&
      typeof renderer.setRenderTarget === 'function' &&
      typeof renderer.readRenderTargetPixels === 'function' &&
      typeof renderer.setViewport === 'function' &&
      typeof renderer.getScissorTest === 'function' &&
      typeof renderer.setScissorTest === 'function' &&
      typeof mainCamera.clone === 'function' &&
      THREE_REF &&
      typeof THREE_REF.WebGLRenderTarget === 'function';

    if (!hasApis) {
      for (let i = 0; i < cfg.specs.length; i += 1) {
        setBadge(i, 'Unsupported renderer', 'warning');
      }
      return;
    }

    active.sceneId = cfg.sceneId;
    active.renderer = renderer;
    active.scene = scene;
    active.specs = cfg.specs;
    active.live = Boolean(cfg.live);

    for (let i = 0; i < cfg.specs.length; i += 1) {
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

      const rt = new THREE_REF.WebGLRenderTarget(s.width, s.height);
      const buf = new Uint8Array(s.width * s.height * 4);
      const img = ctx ? ctx.createImageData(s.width, s.height) : null;

      active.canvases.push(canvas);
      active.contexts.push(ctx);
      active.cameras.push(cam);
      active.targets.push(rt);
      active.buffers.push(buf);
      active.imageDatas.push(img);
      active.lastFrameMs.push(0);
      setBadge(i, active.live ? 'Starting…' : 'Waiting', active.live ? 'info' : 'neutral');
    }

    active.raf = requestAnimationFrame((ts) => tick(gen, ts));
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
