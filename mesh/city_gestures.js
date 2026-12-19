(() => {
  const vp = document.querySelector('[data-mesh-city-viewport]');
  const wrap = document.querySelector('[data-mesh-svg-wrapper]');
  const live = document.querySelector('[data-mesh-live-scene]');
  if (!vp || !wrap || !live || vp.dataset.meshBound) return;
  vp.dataset.meshBound = '1';
  const pointers = new Map();
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const active = () => Boolean(live.dataset.sceneId);
  const overMap = (e) => !active() && (e.target === vp || wrap.contains(e.target));
  const {min, max, enterZoom, exitZoom, exitDistance} = MAP_CONFIG;
  const emit = detail => vp.dispatchEvent(new CustomEvent('mesh-view', { detail }));
  let zoom = 1, x = 0, y = 0;
  function draw() {
    x = clamp(x, -vp.clientWidth * zoom / 2, vp.clientWidth * zoom / 2);
    y = clamp(y, -vp.clientHeight * zoom / 2, vp.clientHeight * zoom / 2);
    wrap.style.transform = `translate(${x}px, ${y}px) scale(${zoom})`;
  }
  function focus(px, py) {
    let best = Infinity, jid;
    wrap.querySelectorAll('svg [data-junction-id]').forEach(marker => {
      const r = marker.getBoundingClientRect();
      const d = Math.hypot(px - r.left - r.width / 2, py - r.top - r.height / 2);
      if (d < best) { best = d; jid = marker.dataset.junctionId; }
    });
    emit(jid ? {jid} : {focus: true});
  }
  function zoomAt(factor, px, py, tx = px, ty = py, selected = false) {
    const r = vp.getBoundingClientRect();
    const z = clamp(zoom * factor, min, max);
    const scale = z / zoom;
    x += tx - px + (px - r.left - r.width / 2 - x) * (1 - scale);
    y += ty - py + (py - r.top - r.height / 2 - y) * (1 - scale);
    const enter = zoom < enterZoom && z >= enterZoom;
    zoom = z;
    draw();
    if (enter) {
      if (selected) emit({focus: true});
      else focus(tx, ty);
    }
  }
  vp.addEventListener('click', e => {
    const action = e.target.closest('[data-map-action]')?.dataset.mapAction;
    if (!action) {
      if (!overMap(e)) return;
      for (const marker of wrap.querySelectorAll('[data-junction-id]')) {
        const r = marker.getBoundingClientRect();
        if (e.clientX >= r.left && e.clientX <= r.right &&
            e.clientY >= r.top && e.clientY <= r.bottom) {
          emit({select: marker.dataset.junctionId});
          break;
        }
      }
      return;
    }
    if (action === 'reset') {
      zoom = 1; x = y = 0; draw();
      emit({overview: true});
    } else if (!active()) {
      const r = vp.getBoundingClientRect();
      const pad = getComputedStyle(wrap);
      const cx = r.left + (r.width - parseFloat(pad.paddingRight)) / 2;
      const cy = r.top + (r.height + parseFloat(pad.paddingTop) - parseFloat(pad.paddingBottom)) / 2;
      zoomAt(action === 'in' ? 1.25 : 0.8, cx, cy, cx, cy, true);
    }
  });
  vp.addEventListener('dblclick', e => {
    if (overMap(e)) focus(e.clientX, e.clientY);
  });
  let exiting = null;
  const check3dExit = () => {
    const id = live.dataset.sceneId;
    if (!id || exiting === id) return;
    requestAnimationFrame(() => {
      if (live.dataset.sceneId !== id || exiting === id) return;
      // Read the native orbit camera after it processes the wheel/pinch.
      const scene = typeof getElement === "function" ? getElement(Number(id)) : null;
      const position = scene?.camera?.position, target = scene?.controls?.target;
      if (position && target && position.distanceTo(target) >= exitDistance) {
        exiting = id;
        const ratio = exitZoom / zoom;
        zoom = exitZoom; x *= ratio; y *= ratio; draw();
        emit({ overview: true });
      }
    });
  };
  vp.addEventListener('wheel', (e) => {
    if (live.contains(e.target)) {
      if (e.deltaY > 0) check3dExit();
      return; // native scene zoom, never apply a second city transform
    }
    if (!overMap(e)) return;
    e.preventDefault();
    const pixels = e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? vp.clientHeight : 1);
    zoomAt(Math.exp(-clamp(pixels, -120, 120) * 0.0015), e.clientX, e.clientY);
  }, { passive: false, capture: true });

  vp.addEventListener('contextmenu', (e) => {
    if (overMap(e)) e.preventDefault();
  });
  vp.addEventListener('pointerdown', (e) => {
    if (!overMap(e) || (e.pointerType === 'mouse' && e.button !== 2)) return;
    if (pointers.size >= 2) return;
    pointers.set(e.pointerId, [e.clientX, e.clientY]);
    vp.setPointerCapture(e.pointerId);
  });
  vp.addEventListener('pointermove', (e) => {
    if (!pointers.has(e.pointerId)) return;
    if (active()) {
      pointers.delete(e.pointerId);
      if (vp.hasPointerCapture(e.pointerId)) vp.releasePointerCapture(e.pointerId);
      return;
    }
    const old = pointers.size === 2 ? [...pointers.values()] : null;
    const previous = pointers.get(e.pointerId);
    pointers.set(e.pointerId, [e.clientX, e.clientY]);
    if (old) {
      const current = [...pointers.values()];
      const distance = p => Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]);
      const center = p => [(p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2];
      if (distance(old) > 0) zoomAt(distance(current) / distance(old), ...center(old), ...center(current));
    } else {
      x += e.clientX - previous[0]; y += e.clientY - previous[1]; draw();
    }
  });
  const release = (e) => {
    pointers.delete(e.pointerId);
    if (e.pointerType === 'touch' && live.contains(e.target)) check3dExit();
  };
  vp.addEventListener('pointerup', release, true);
  vp.addEventListener('pointercancel', release);
  vp.addEventListener('lostpointercapture', release);
})();
