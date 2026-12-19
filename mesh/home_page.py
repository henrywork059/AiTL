"""Homepage isometric miniature city overview with J01/J02, interactive zoom/pan, and zoom-driven 3D."""

from __future__ import annotations

import json
import math
from typing import Any

from nicegui import ui

from mesh.city_config import DEFAULT_CITY_LAYOUT, build_city_svg, build_traffic_svg
from mesh.controller import get_controller_service
from mesh.controls import status_badge
from mesh.contracts import is_fresh
from mesh.obs_provider import phase_label, presentation_provider, source_label
from mesh.sim_page import DEFAULT_CAMERA_POSITION, _build_signals, _build_static_road, reset_scene_camera, sync_scene_entities


def _health_from_validity(validity: str, ctrl_status: str) -> tuple[str, str]:
    """Return (label, tone) for junction health using colors distinct from signal phase."""
    if validity in ("unavailable", "invalid"):
        return ("Offline", "negative")
    if validity == "stale":
        return ("Stale", "warning")
    if ctrl_status.startswith("fallback") or ctrl_status.startswith("rejected"):
        return ("Degraded", "warning")
    return ("Healthy", "positive")


def render_home_page() -> None:
    """Render the / immersive city overview workspace for J01 and J02."""
    layout = DEFAULT_CITY_LAYOUT
    junctions = {j.junction_id: j for j in layout.junctions if j.operational}
    providers = {jid: presentation_provider(jid) for jid in junctions}
    requested = ui.context.client.request.query_params.get("junction")
    ctrl = get_controller_service()

    state: dict[str, Any] = {
        "selected_id": requested if requested in junctions else next(iter(junctions)),
        "expanded_id": None,
        "active_3d_id": None,
        "scene": None,
        "veh_lamps": [],
        "ped_lamps": [],
        "entity_nodes": {},
        "render_timer": None,
    }

    # Critical warning banner (always accessible irrespective of selection)
    warning_bar = ui.row().classes(
        "w-full items-center gap-2 px-3 py-2 rounded border border-amber-300 bg-amber-50 text-amber-900 text-sm"
    )
    warning_bar.set_visibility(False)
    with warning_bar:
        ui.icon("warning").classes("text-amber-700")
        warning_label = ui.label("")

    # Immersive city viewport container
    with ui.element("div").classes(
        "relative w-full overflow-hidden rounded-2xl border border-slate-200"
    ).style("height: max(550px, calc(100dvh - 110px)); background: radial-gradient(ellipse at 40% 45%, #fff, #dbe7ee)").props('data-mesh-city-viewport="1"') as viewport:
        # Static isometric SVG city layer (with built-in view-dependent occlusion)
        svg_wrapper = ui.element("div").classes(
            "absolute inset-0 flex items-center justify-center origin-center touch-none cursor-grab active:cursor-grabbing"
        ).props('data-mesh-svg-wrapper="1"')
        ui.add_css("""
            [data-mesh-svg-wrapper] {padding-right: 19rem;}
            .mesh-cards {top: 1rem; right: 1rem; width: 17.5rem; max-height: calc(100% - 2rem);}
            @media (max-width: 850px) {
                [data-mesh-svg-wrapper] {padding: 2rem 0 13rem;}
                .mesh-cards {top: auto; bottom: .5rem; right: .5rem; left: .5rem;
                             width: auto; max-height: 14rem; flex-wrap: nowrap;}
            }
        """)
        with svg_wrapper:
            ui.html(build_city_svg(layout)).classes("w-full h-full pointer-events-none")

        # On-demand 3D scene layer
        scene_layer = ui.element("div").classes("absolute inset-0 bg-slate-200 touch-none").props('data-mesh-live-scene="1"')
        scene_layer.set_visibility(False)
        with scene_layer:
            scene_container = ui.column().classes("w-full h-full")

        with ui.row().classes(
            "absolute top-3 left-3 z-20 items-center gap-1 bg-white/95 p-1 rounded-md shadow-sm"
        ):
            def tool(icon: str, label: str, command: str):
                button = ui.button(icon=icon).props(
                    f'flat dense round aria-label="{label}" data-map-action="{command}"'
                )
                button.tooltip(label)
                return button

            zoom_in = tool("add", "Zoom in", "in")
            zoom_out = tool("remove", "Zoom out", "out")
            camera = ui.button(icon="center_focus_strong", on_click=lambda: reset_scene_camera(state["scene"])
                               if state["scene"] is not None else None).props('flat dense round aria-label="Reset camera"')
            camera.tooltip("Reset camera")
            camera.set_visibility(False)
            tool("map", "Reset city view", "reset")
            mode_badge = status_badge("", tone="info")
            mode_badge.set_visibility(False)

        # Floating junction information cards (right stack)
        card_refs: dict[str, dict[str, Any]] = {}
        with ui.column().classes("mesh-cards absolute z-20 gap-3 overflow-y-auto p-1 touch-pan-y"):
            for jid, jspec in junctions.items():
                with ui.card().classes(
                    "w-full shrink-0 p-4 bg-white/95 backdrop-blur border border-slate-200 shadow-md rounded-xl gap-2 cursor-pointer"
                ) as card:
                    with ui.row().classes("w-full items-center justify-between gap-1"):
                        ui.button(jid, on_click=lambda j=jid: _focus_junction(j)).props(
                            "dense flat no-caps icon-right=zoom_in"
                        ).tooltip(jspec.label)
                        h_badge = status_badge("Waiting")
                    src_badge = status_badge("Waiting", tone="info")
                    with ui.row().classes("w-full items-center gap-4 text-2xl font-semibold text-slate-900"):
                        with ui.row().classes("items-center gap-1"):
                            ui.icon("directions_car").classes("text-sky-700").tooltip("Vehicles")
                            v_label = ui.label("—").props('aria-label="Vehicles"')
                        with ui.row().classes("items-center gap-1"):
                            ui.icon("directions_walk").classes("text-teal-700").tooltip("Pedestrians")
                            p_label = ui.label("—").props('aria-label="Pedestrians"')

                    ph_label = ui.label("—").classes("text-sm font-semibold text-slate-800")
                    crossing_label = ui.label("—").classes("text-xs text-slate-600")
                    with ui.row().classes("w-full items-center justify-between"):
                        ui.link("Observation", f"/observation?junction={jid}").classes("text-sm text-sky-800")
                        exp_btn = ui.button("Details", icon="expand_more").props("flat dense no-caps size=sm color=primary")

                    details_box = ui.column().classes("w-full gap-1 pt-1 border-t border-slate-200 text-xs text-slate-600")
                    details_box.set_visibility(False)
                    with details_box:
                        fresh_label = ui.label("Freshness: -")
                        c_label = ui.label("Controller: -")
                        d_label = ui.label("Decision: -")
                        l_label = ui.label("Lease: -")
                        with ui.row().classes("w-full gap-2 pt-1 flex-wrap"):
                            if jid == "J01":
                                ui.link("Control", "/control").classes("text-blue-700 underline text-xs")
                            ui.link("Settings", "/settings").classes("text-blue-700 underline text-xs")

                card.on("click", lambda j=jid: _select_junction(j))
                exp_btn.on("click", lambda j=jid: _toggle_expand(j))
                card_refs[jid] = {
                    "card": card,
                    "source_badge": src_badge,
                    "health_badge": h_badge,
                    "vehicles_label": v_label,
                    "peds_label": p_label,
                    "phase_label": ph_label,
                    "expand_btn": exp_btn,
                    "details_box": details_box,
                    "freshness_label": fresh_label,
                    "ctrl_label": c_label,
                    "decision_label": d_label,
                    "lease_label": l_label,
                }

    def _show_scene(visible: bool) -> None:
        for element in (scene_layer, camera, mode_badge):
            element.set_visibility(visible)
        for element in (svg_wrapper, zoom_in, zoom_out):
            element.set_visibility(not visible)

    def _dispose_3d() -> None:
        timer = state["render_timer"]
        if timer is not None:
            timer.cancel()
            state["render_timer"] = None
        state["entity_nodes"].clear()
        state["veh_lamps"] = []
        state["ped_lamps"] = []
        state["scene"] = None
        state["active_3d_id"] = None
        scene_container.clear()
        scene_layer.props(remove="data-scene-id")
        _show_scene(False)

    def _sync_3d() -> None:
        scene = state["scene"]
        jid = state["active_3d_id"]
        if scene is None or jid is None:
            return
        snap = providers[jid].read_snapshot(junction_id=jid)
        fresh = snap is not None and is_fresh(snap.observed_at_monotonic, 2.0)
        scene_container.set_visibility(fresh)
        if not fresh:
            mode_badge.set_text(f"{jid} · No current data")
            return
        mode_badge.set_text(f"{jid} · 3D")
        sync_scene_entities(scene, snap, state["veh_lamps"], state["ped_lamps"], state["entity_nodes"])

    def _activate_3d(jid: str) -> None:
        if state["active_3d_id"] == jid or jid not in junctions:
            return
        if state["scene"] is not None:
            _dispose_3d()
        _show_scene(True)
        with scene_container:
            with ui.scene(width=920, height=540).classes("w-full h-full") as scene:
                reset_scene_camera(scene)
                _build_static_road(scene)
                veh_lamps, ped_lamps = _build_signals(scene)
        scene_layer.props(f'data-scene-id="{scene.id}"')
        state["scene"] = scene
        state["veh_lamps"] = veh_lamps
        state["ped_lamps"] = ped_lamps
        state["active_3d_id"] = jid
        mode_badge.set_text(f"{jid} · 3D")
        _sync_3d()
        state["render_timer"] = ui.timer(layout.scene_interval_s, _sync_3d)

    def _focus_junction(jid: str) -> None:
        if jid in junctions:
            _select_junction(jid)
            if state["scene"] is None:
                _activate_3d(jid)

    def _select_junction(jid: str) -> None:
        state["selected_id"] = jid
        for key, refs in card_refs.items():
            colour = "#0284c7" if key == jid else "transparent"
            refs["card"].style(f"border-left: 4px solid {colour}")
        if state["scene"] is not None:
            _activate_3d(jid)

    def _toggle_expand(jid: str) -> None:
        _select_junction(jid)
        state["expanded_id"] = None if state["expanded_id"] == jid else jid
        for key, refs in card_refs.items():
            is_open = key == state["expanded_id"]
            refs["details_box"].set_visibility(is_open)
            refs["expand_btn"].props(f'icon={"expand_less" if is_open else "expand_more"}')
        _refresh_card(jid)

    def _refresh_card(jid: str) -> str | None:
        refs = card_refs[jid]
        snap, summary = providers[jid].read_summary(max_age_s=2.0, junction_id=jid)
        if state["scene"] is None:
            content = (build_traffic_svg(layout, junctions[jid], snap)
                       if snap is not None and summary.validity == "valid" else "")
            phase = summary.phase if summary.validity == "valid" else "unknown"
            lamp = {"vehicle_green": "#4ade80", "vehicle_amber": "#fbbf24"}.get(phase)
            if lamp is None:
                lamp = "#94a3b8" if phase_label(phase) == "Phase unknown" else "#f87171"
            ui.run_javascript(
                "(() => { const [jid, content, lamp] = " + json.dumps([jid, content, lamp]) + ";"
                "const map = document.querySelector('[data-mesh-svg-wrapper]');"
                "if (!map) return;"
                "for (const group of map.querySelectorAll('[data-vehicle-junction]'))"
                " if (group.dataset.vehicleJunction === jid) group.innerHTML = content;"
                "for (const light of map.querySelectorAll('[data-signal]'))"
                " if (light.dataset.signal === jid) light.setAttribute('fill', lamp); })()"
            )
        h_label, h_tone = _health_from_validity(summary.validity, ctrl.last_command_status if jid == 'J01' else '')
        refs["health_badge"].set_text(h_label)
        refs["health_badge"].props(f"color={h_tone}")

        live = snap is not None and summary.validity == "valid"
        refs["source_badge"].set_text(source_label(providers[jid], summary))
        refs["vehicles_label"].set_text(str(summary.vehicles) if live else "—")
        refs["peds_label"].set_text(str(summary.pedestrians) if live else "—")
        refs["phase_label"].set_text(phase_label(summary.phase) if live else "Phase unknown")
        occupancy = "Occupied" if summary.crossing_occupied else "Clear"
        refs["crossing"].set_text(f"Crossing · {occupancy}" if live else "Crossing unknown")
        age = f" · {summary.age_s:.2f} s old" if summary.age_s is not None else ""
        refs["freshness_label"].set_text(f"{summary.validity.capitalize()}{age}")
        warning = None if live else f"{jid} · Observation {summary.validity}{age}"

        if jid != "J01":
            refs["ctrl_label"].set_text("Controller: local fixed-time cycle")
            refs["decision_label"].set_text("Decision: no external controller")
            refs["lease_label"].set_text("Lease: none")
            return warning

        ctrl_state = "running" if ctrl.is_running else "stopped"
        refs["ctrl_label"].set_text(f"Controller: {ctrl_state} ({ctrl.last_command_status})")
        dec = ctrl.last_decision
        refs["decision_label"].set_text(f"Last decision: {phase_label(dec.requested_phase)} — {dec.reason}" if dec else "Decision: none")
        lease = ctrl.active_lease
        refs["lease_label"].set_text(f"Lease: {lease.lease_id}" if lease else "Lease: none")
        return warning

    def _refresh_all() -> None:
        warnings = [w for w in (_refresh_card(jid) for jid in junctions) if w]
        if warnings:
            warning_label.set_text(" | ".join(warnings))
            warning_bar.set_visibility(True)
        else:
            warning_bar.set_visibility(False)

    # The city owns map gestures; a live canvas owns its native camera gestures.
    def _on_view_event(e: Any) -> None:
        args = e.args if isinstance(e.args, dict) else {}
        if args.get("overview"):
            if state["scene"] is not None:
                _dispose_3d()
                _refresh_all()
        elif args.get("focus") is True:
            _focus_junction(state["selected_id"])
        elif isinstance(args.get("jid"), str):
            _focus_junction(args["jid"])

    viewport.on("mesh-view", _on_view_event, js_handler="(event) => emit(event.detail)")
    exit_distance = math.hypot(*DEFAULT_CAMERA_POSITION) * layout.zoom_in_threshold / layout.zoom_out_threshold
    ui.run_javascript(
        """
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
    if (!action) return;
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
""".replace("MAP_CONFIG", json.dumps({
            "min": layout.zoom_min, "max": layout.zoom_max,
            "enterZoom": layout.zoom_in_threshold, "exitZoom": layout.zoom_out_threshold,
            "exitDistance": exit_distance,
        }))
    )

    _select_junction(state["selected_id"])
    overview_timer = ui.timer(layout.overview_interval_s, _refresh_all)
    selected_timer = ui.timer(layout.selected_interval_s, lambda: _refresh_card(state["selected_id"]))
    _refresh_all()

    def _on_disconnect() -> None:
        overview_timer.cancel()
        selected_timer.cancel()
        _dispose_3d()

    ui.context.client.on_disconnect(_on_disconnect)
