// CH01 interactive normalized polygon zone editor on live camera image (no manual calibration).
window.meshZoneEditor = {
  _state: null,
  init(cfg) {
    const root = document.querySelector(`[data-zone-editor="${cfg.cameraId}"]`);
    if (!root) return;
    const svg = root.querySelector('svg[data-zone-svg="1"]');
    if (!svg) return;
    const colors = cfg.colors || {};
    const zones = JSON.parse(JSON.stringify(cfg.zones || []));
    const st = {
      root, svg, colors, zones,
      activeIdx: zones.length ? 0 : -1,
      drag: null,
      emit: (name, detail) => root.dispatchEvent(new CustomEvent(name, { detail, bubbles: true })),
    };
    this._state = st;

    const ptFromEvent = (e) => {
      const r = svg.getBoundingClientRect();
      const x = Math.max(0, Math.min(1, (e.clientX - r.left) / Math.max(1, r.width)));
      const y = Math.max(0, Math.min(1, (e.clientY - r.top) / Math.max(1, r.height)));
      return [Number(x.toFixed(4)), Number(y.toFixed(4))];
    };

    const render = () => {
      const W = 1000, H = 562.5;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      st.zones.forEach((z, zi) => {
        const col = st.colors[z.zone_type] || '#ea580c';
        const isAct = zi === st.activeIdx;
        const ptsStr = (z.points || []).map(p => `${(p[0] * W).toFixed(1)},${(p[1] * H).toFixed(1)}`).join(' ');
        const poly = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
        poly.setAttribute('points', ptsStr);
        poly.setAttribute('fill', col);
        poly.setAttribute('fill-opacity', isAct ? '0.26' : '0.14');
        poly.setAttribute('stroke', col);
        poly.setAttribute('stroke-width', isAct ? '3' : '2');
        poly.style.cursor = 'move';
        poly.addEventListener('pointerdown', (e) => {
          e.stopPropagation();
          st.activeIdx = zi;
          const [sx, sy] = ptFromEvent(e);
          st.drag = { type: 'poly', zi, sx, sy, orig: z.points.map(p => [p[0], p[1]]) };
          render();
          st.emit('zone-select', { index: zi });
        });
        svg.appendChild(poly);

        if (isAct) {
          (z.points || []).forEach((p, pi) => {
            const c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
            c.setAttribute('cx', (p[0] * W).toFixed(1));
            c.setAttribute('cy', (p[1] * H).toFixed(1));
            c.setAttribute('r', '9');
            c.setAttribute('fill', '#ffffff');
            c.setAttribute('stroke', col);
            c.setAttribute('stroke-width', '3');
            c.style.cursor = 'grab';
            c.addEventListener('pointerdown', (e) => {
              e.stopPropagation();
              st.drag = { type: 'vertex', zi, pi };
            });
            c.addEventListener('contextmenu', (e) => {
              e.preventDefault();
              e.stopPropagation();
              if (z.points.length > 3) {
                z.points.splice(pi, 1);
                render();
                st.emit('zones-change', { zones: st.zones });
              }
            });
            svg.appendChild(c);
          });
        }

        if ((z.points || []).length > 0) {
          const cx = (z.points.reduce((a, p) => a + p[0], 0) / z.points.length) * W;
          const cy = (z.points.reduce((a, p) => a + p[1], 0) / z.points.length) * H;
          const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
          t.setAttribute('x', cx.toFixed(1));
          t.setAttribute('y', cy.toFixed(1));
          t.setAttribute('text-anchor', 'middle');
          t.setAttribute('fill', '#ffffff');
          t.setAttribute('font-size', '20');
          t.setAttribute('font-weight', '700');
          t.setAttribute('paint-order', 'stroke');
          t.setAttribute('stroke', '#18181b');
          t.setAttribute('stroke-width', '4');
          t.setAttribute('pointer-events', 'none');
          t.textContent = z.name || z.zone_id;
          svg.appendChild(t);
        }
      });
    };

    svg.onpointerdown = (e) => {
      if (st.activeIdx < 0 || st.activeIdx >= st.zones.length) return;
      const p = ptFromEvent(e);
      st.zones[st.activeIdx].points.push(p);
      render();
      st.emit('zones-change', { zones: st.zones });
    };
    window.onpointermove = (e) => {
      if (!st.drag) return;
      const [x, y] = ptFromEvent(e);
      if (st.drag.type === 'vertex') {
        st.zones[st.drag.zi].points[st.drag.pi] = [x, y];
      } else if (st.drag.type === 'poly') {
        const dx = x - st.drag.sx;
        const dy = y - st.drag.sy;
        st.zones[st.drag.zi].points = st.drag.orig.map(p => [
          Number(Math.max(0, Math.min(1, p[0] + dx)).toFixed(4)),
          Number(Math.max(0, Math.min(1, p[1] + dy)).toFixed(4)),
        ]);
      }
      render();
    };
    window.onpointerup = () => {
      if (st.drag) {
        st.drag = null;
        st.emit('zones-change', { zones: st.zones });
      }
    };
    render();
    st.render = render;
  },
  sync(zones, activeIdx) {
    if (!this._state) return;
    this._state.zones = JSON.parse(JSON.stringify(zones || []));
    this._state.activeIdx = activeIdx;
    this._state.render();
  },
};
