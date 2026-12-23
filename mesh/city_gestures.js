(() => {
  const vp = document.querySelector('[data-mesh-city-viewport]');
  const wrap = document.querySelector('[data-mesh-svg-wrapper]');
  const live = document.querySelector('[data-mesh-live-scene]');
  if (!vp || !wrap || !live || vp.dataset.meshBound) return;
  vp.dataset.meshBound = '1';
  // All city volumes share one SVG layer. For overlapping projections, a
  // disjoint footprint on either horizontal axis determines which is behind.
  const projectedBounds = new WeakMap();
  function sortDepth(layer) {
    const items = Array.from(layer.children, node => {
      const raw = node.dataset.cityBounds;
      let bounds = projectedBounds.get(node);
      if (!bounds || bounds.raw !== raw) {
        const [x1, x2, y1, y2, h] = raw.split(' ').map(Number);
        bounds = {
          raw, x1, x2, y1, y2, depth: x1 + x2 + y1 + y2,
          u1: x1 - y2 - .4, u2: x2 - y1 + .4,
          v1: x1 + y1 - 2 * h - .5, v2: x2 + y2 + .5,
        };
        projectedBounds.set(node, bounds);
      }
      return { ...bounds, node, hidden: node.dataset.occluded === 'true', incoming: 0, after: [] };
    }).sort((a, b) => a.depth - b.depth);
    const behind = (a, b) => a.x2 <= b.x1 || a.y2 <= b.y1;
    const sweep = items.filter(item => !item.hidden).sort((a, b) => a.u1 - b.u1);
    for (let i = 0; i < sweep.length; i++) {
      const a = sweep[i];
      for (let j = i + 1; j < sweep.length; j++) {
        const b = sweep[j];
        if (a.u2 < b.u1) break;
        if (a.v2 < b.v1 || b.v2 < a.v1) continue;
        const ab = behind(a, b), ba = behind(b, a);
        if (ab === ba) continue;
        const [back, front] = ab ? [a, b] : [b, a];
        back.after.push(front);
        front.incoming++;
      }
    }
    // Stable back-to-front order; center depth breaks ambiguous/cyclic cases.
    // Min-heap of ready indices preserves the original stable depth priority.
    const ready = [], done = new Set();
    items.forEach((item, i) => { item.rank = i; });
    function push(rank) {
      let i = ready.length;
      ready.push(rank);
      while (i > 0) {
        const parent = (i - 1) >> 1;
        if (ready[parent] <= rank) break;
        ready[i] = ready[parent];
        i = parent;
      }
      ready[i] = rank;
    }
    function pop() {
      const first = ready[0], last = ready.pop();
      if (ready.length) {
        let i = 0;
        while (2 * i + 1 < ready.length) {
          let child = 2 * i + 1;
          if (child + 1 < ready.length && ready[child + 1] < ready[child]) child++;
          if (ready[child] >= last) break;
          ready[i] = ready[child];
          i = child;
        }
        ready[i] = last;
      }
      return first;
    }
    for (const item of items) if (!item.incoming) push(item.rank);
    let fallback = 0;
    for (let i = 0; i < items.length; i++) {
      while (ready.length && done.has(ready[0])) pop();
      while (done.has(fallback)) fallback++;
      const rank = ready.length ? pop() : fallback;
      const item = items[rank];
      done.add(rank);
      for (const front of item.after) {
        if (--front.incoming === 0 && !done.has(front.rank)) push(front.rank);
      }
      if (layer.children[i] !== item.node) {
        layer.insertBefore(item.node, layer.children[i] || null);
      }
    }
  }

  // Batch all junction updates arriving in the same animation frame.
  const queuedLayers = new WeakSet();
  function queueDepthSort(layer) {
    if (!layer || queuedLayers.has(layer)) return;
    queuedLayers.add(layer);
    requestAnimationFrame(() => {
      queuedLayers.delete(layer);
      if (layer.isConnected) sortDepth(layer);
    });
  }
  wrap.meshUpdateTraffic = updates => {
    const layer = wrap.querySelector('[data-city-depth-layer]');
    if (!layer) return;
    const nodes = new Map();
    for (const node of layer.querySelectorAll('[data-traffic-junction]')) {
      const jid = node.dataset.trafficJunction;
      if (!nodes.has(jid)) nodes.set(jid, new Map());
      nodes.get(jid).set(node.dataset.entityKey, node);
    }
    const lamps = new Map();
    let dirty = false;
    // Parse only changed entities; retain existing SVG nodes and their children.
    const staging = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    for (const [jid, changes, lamp, reset] of updates) {
      lamps.set(jid, lamp);
      const existing = nodes.get(jid) || new Map();
      if (reset) {
        for (const node of existing.values()) node.remove();
        dirty ||= existing.size > 0;
        existing.clear();
      }
      for (const [key, markup] of Object.entries(changes || {})) {
        const node = existing.get(key);
        if (markup === null) {
          if (node) { node.remove(); dirty = true; }
          continue;
        }
        staging.innerHTML = markup;
        const next = staging.firstElementChild;
        if (!next) continue;
        if (!node) {
          layer.appendChild(next);
          dirty = true;
          continue;
        }
        if (node.dataset.cityBounds !== next.dataset.cityBounds) {
          node.dataset.cityBounds = next.dataset.cityBounds;
          dirty = true;
        }
        if (node.children.length !== next.children.length ||
            Array.from(node.children).some((child, i) => child.localName !== next.children[i].localName)) {
          node.replaceChildren(...Array.from(next.children));
        } else {
          Array.from(node.children).forEach((child, i) => {
            const fresh = next.children[i];
            for (const attr of Array.from(child.attributes)) {
              if (!fresh.hasAttribute(attr.name)) child.removeAttribute(attr.name);
            }
            for (const attr of fresh.attributes) {
              if (child.getAttribute(attr.name) !== attr.value) child.setAttribute(attr.name, attr.value);
            }
          });
        }
      }
    }
    if (dirty) queueDepthSort(layer);
    for (const light of layer.querySelectorAll('[data-signal]')) {
      const lamp = lamps.get(light.dataset.signal);
      if (lamp && light.getAttribute('fill') !== lamp) light.setAttribute('fill', lamp);
    }
  };
  queueDepthSort(wrap.querySelector('[data-city-depth-layer]'));

  const pointers = new Map();
  let dragged = false;
  // Three.js MOUSE: ROTATE=0, DOLLY=1, PAN=2.
  const configureOrbit = () => {
    const id = live.dataset.sceneId;
    const controls = id && typeof getElement === 'function' ? getElement(Number(id))?.controls : null;
    if (controls?.mouseButtons) {
      controls.mouseButtons.LEFT = 2;
      controls.mouseButtons.RIGHT = 0;
    }
  };
  live.addEventListener('pointerdown', configureOrbit, true);
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const active = () => Boolean(live.dataset.sceneId);
  const overMap = (e) => !active() && (e.target === vp || wrap.contains(e.target));
  const {min, max, enterZoom, exitZoom, exitDistance} = MAP_CONFIG;
  const emit = detail => vp.dispatchEvent(new CustomEvent('mesh-view', { detail }));
  // Visibility belongs to this browser client, not the shared simulation.
  const visibility = () => {
    if (!vp.isConnected) {
      document.removeEventListener('visibilitychange', visibility);
      return;
    }
    emit({visible: !document.hidden});
  };
  document.addEventListener('visibilitychange', visibility);
  visibility();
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
      if (!overMap(e) || dragged) return;
      for (const marker of wrap.querySelectorAll('[data-junction-id], [data-junction-label]')) {
        const r = marker.getBoundingClientRect();
        if (e.clientX >= r.left && e.clientX <= r.right &&
            e.clientY >= r.top && e.clientY <= r.bottom) {
          emit({select: marker.dataset.junctionId || marker.dataset.junctionLabel});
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
    if (overMap(e) && !dragged) focus(e.clientX, e.clientY);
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
    if (!overMap(e) || (e.pointerType === 'mouse' && e.button !== 0)) return;
    if (pointers.size >= 2) return;
    dragged = pointers.size > 0;
    pointers.set(e.pointerId, [e.clientX, e.clientY]);
    vp.setPointerCapture(e.pointerId);
    if (e.pointerType === 'mouse') vp.style.cursor = 'grabbing';
  });
  vp.addEventListener('pointermove', (e) => {
    if (!pointers.has(e.pointerId)) return;
    if (active()) {
      release(e);
      if (vp.hasPointerCapture(e.pointerId)) vp.releasePointerCapture(e.pointerId);
      return;
    }
    const previous = pointers.get(e.pointerId);
    if (!dragged && Math.hypot(e.clientX - previous[0], e.clientY - previous[1]) <= 4) return;
    dragged = true;
    const old = pointers.size === 2 ? [...pointers.values()] : null;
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
    if (pointers.delete(e.pointerId) && e.pointerType === 'mouse') vp.style.removeProperty('cursor');
    if (e.pointerType === 'touch' && live.contains(e.target)) check3dExit();
  };
  vp.addEventListener('pointerup', release, true);
  vp.addEventListener('pointercancel', release);
  vp.addEventListener('lostpointercapture', release);
})();
