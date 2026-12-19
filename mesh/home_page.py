"""Homepage isometric miniature city overview with J01/J02, interactive zoom/pan, and zoom-driven 3D."""

from __future__ import annotations

import math
from typing import Any

from nicegui import ui

from mesh.city_config import DEFAULT_CITY_LAYOUT, build_city_svg
from mesh.controller import get_controller_service
from mesh.controls import action_button, status_badge
from mesh.obs_provider import ObservationProvider, get_observation_provider
from mesh.sim_page import DEFAULT_CAMERA_POSITION, _build_signals, _build_static_road, reset_scene_camera, sync_scene_entities


def _health_from_validity(validity: str, ctrl_status: str) -> tuple[str, str]:
    """Return (label, tone) for junction health using colors distinct from signal phase."""
    if validity == "unavailable":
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
    # The standalone endpoint and virtual controller currently serve J01 only.
    providers = {jid: get_observation_provider() if jid == "J01" else ObservationProvider()
                 for jid in junctions}
    ctrl = get_controller_service()

    state: dict[str, Any] = {
        "zoom": 1.0,
        "pan_x": 0.0,
        "pan_y": 0.0,
        "selected_id": "J01",
        "expanded_id": None,
        "in_3d": False,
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
        "relative w-full h-[540px] overflow-hidden rounded-lg border border-slate-200 bg-slate-100 touch-none"
    ).props('data-mesh-city-viewport="1"') as viewport:
        # Static isometric SVG city layer (with built-in view-dependent occlusion)
        svg_wrapper = ui.element("div").classes(
            "absolute inset-0 flex items-center justify-center origin-center cursor-grab active:cursor-grabbing"
        ).props('data-mesh-svg-wrapper="1"')
        with svg_wrapper:
            ui.html(build_city_svg(layout)).classes("w-full h-full pointer-events-none")
        svg_wrapper.on("dblclick", lambda: _focus_junction(state["selected_id"]))

        # On-demand 3D scene layer
        scene_layer = ui.element("div").classes("absolute inset-0 bg-slate-200").props('data-mesh-live-scene="1"')
        scene_layer.set_visibility(False)
        with scene_layer:
            scene_container = ui.column().classes("w-full h-full")

        # Compact top-left controls
        with ui.row().classes(
            "absolute top-3 left-3 z-20 items-center gap-1.5 bg-white/90 backdrop-blur px-2.5 py-1.5 rounded-md border border-slate-200 shadow-sm flex-wrap"
        ):
            mode_badge = status_badge("City Overview", tone="info")
            zoom_label = ui.label("1.0x").classes("text-xs font-medium text-slate-700 px-1")
            zoom_in_btn = action_button("+", on_click=lambda: _set_zoom(state["zoom"] + 0.4), color="secondary").props("dense size=sm")
            zoom_out_btn = action_button("-", on_click=lambda: _set_zoom(state["zoom"] - 0.4), color="secondary").props("dense size=sm")
            reset_camera_btn = action_button("Reset camera", on_click=lambda: reset_scene_camera(state["scene"])
                                             if state["scene"] is not None else None, color="secondary")
            reset_camera_btn.set_visibility(False)
            ui.label("Wheel: zoom · Right drag: pan").classes("text-xs text-slate-600")
            for jid in junctions:
                action_button(f"Focus {jid}", on_click=lambda j=jid: _focus_junction(j), color="primary").props("dense size=sm")
            action_button("Reset", on_click=lambda: _reset_view(), color="secondary").props("dense size=sm")

        # Floating junction information cards (right stack)
        card_refs: dict[str, dict[str, Any]] = {}
        with ui.column().classes("absolute top-3 right-3 z-20 gap-2 w-72"):
            for jid, jspec in junctions.items():
                with ui.card().classes(
                    "w-full p-3 bg-white/95 backdrop-blur border border-slate-200 shadow-sm gap-1.5 cursor-pointer"
                ) as card:
                    with ui.row().classes("w-full items-center justify-between"):
                        with ui.column().classes("gap-0"):
                            ui.label(f"{jid} — {jspec.label}").classes("text-sm font-semibold text-slate-900")
                            src_badge = status_badge("SIMULATION", tone="info")
                        h_badge = status_badge("Healthy", tone="positive")

                    with ui.row().classes("w-full justify-between text-xs text-slate-700"):
                        v_label = ui.label("Vehicles: -")
                        p_label = ui.label("Pedestrians: -")

                    ph_label = ui.label("Effective phase: -").classes("text-xs font-medium text-slate-800")
                    exp_btn = ui.button("Details", icon="expand_more").props("flat dense size=sm color=primary")

                    details_box = ui.column().classes("w-full gap-1 pt-1 border-t border-slate-200 text-xs text-slate-600")
                    details_box.set_visibility(False)
                    with details_box:
                        fresh_label = ui.label("Freshness: -")
                        c_label = ui.label("Controller: -")
                        d_label = ui.label("Decision: -")
                        l_label = ui.label("Lease: -")
                        with ui.row().classes("w-full gap-2 pt-1 flex-wrap"):
                            if jid == "J01":
                                ui.link("Observation", "/observation").classes("text-blue-700 underline text-xs")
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

    def _apply_transform(update_svg: bool = True) -> None:
        z = state["zoom"]
        px, py = state["pan_x"], state["pan_y"]
        if update_svg:
            transform = f"translate({px:.1f}px, {py:.1f}px) scale({z:.3f})"
            svg_wrapper.style(f"transform: {transform};")
            # A button/reset must also replace any client-local gesture transform.
            ui.run_javascript(f"const wrap = document.querySelector('[data-mesh-svg-wrapper]'); if (wrap) wrap.style.transform = {transform!r}")
        zoom_label.set_text(f"{z:.1f}x")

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
        scene_layer.set_visibility(False)
        svg_wrapper.set_visibility(True)
        for element in (zoom_label, zoom_in_btn, zoom_out_btn):
            element.set_visibility(True)
        state["in_3d"] = False
        reset_camera_btn.set_visibility(False)
        mode_badge.set_text("City Overview")

    def _sync_3d() -> None:
        scene = state["scene"]
        jid = state["active_3d_id"]
        if scene is None or jid is None:
            return
        snap = providers[jid].read_snapshot(junction_id=jid)
        if snap is None:
            return
        sync_scene_entities(scene, snap, state["veh_lamps"], state["ped_lamps"], state["entity_nodes"])

    def _activate_3d(jid: str) -> None:
        if state["in_3d"] and state["active_3d_id"] == jid:
            return
        if jid not in junctions:
            return
        _dispose_3d()
        svg_wrapper.set_visibility(False)
        scene_layer.set_visibility(True)
        with scene_container:
            with ui.scene(width=920, height=540).classes("w-full h-full") as scene:
                reset_scene_camera(scene)
                _build_static_road(scene)
                veh_lamps, ped_lamps = _build_signals(scene)
        scene_layer.props(f'data-scene-id="{scene.id}"')
        for element in (zoom_label, zoom_in_btn, zoom_out_btn):
            element.set_visibility(False)
        state["scene"] = scene
        state["veh_lamps"] = veh_lamps
        state["ped_lamps"] = ped_lamps
        state["in_3d"] = True
        state["active_3d_id"] = jid
        reset_camera_btn.set_visibility(True)
        mode_badge.set_text(f"Live 3D ({jid})")
        _sync_3d()
        state["render_timer"] = ui.timer(layout.scene_interval_s, _sync_3d)

    def _check_lod() -> None:
        z = state["zoom"]
        if not state["in_3d"] and z >= layout.zoom_in_threshold:
            _activate_3d(state["selected_id"])
        elif state["in_3d"] and z <= layout.zoom_out_threshold:
            _dispose_3d()

    def _set_zoom(new_zoom: float, pan_x: float | None = None, pan_y: float | None = None, *, from_map: bool = False) -> None:
        state["zoom"] = max(layout.zoom_min, min(layout.zoom_max, round(new_zoom, 3)))
        if pan_x is not None:
            state["pan_x"] = max(-360.0, min(360.0, pan_x))
        if pan_y is not None:
            state["pan_y"] = max(-240.0, min(240.0, pan_y))
        _apply_transform(update_svg=not from_map)
        _check_lod()

    def _focus_junction(jid: str) -> None:
        state["selected_id"] = jid
        _set_zoom(layout.zoom_in_threshold + 0.1, pan_x=0.0, pan_y=0.0)
        if state["in_3d"] and state["active_3d_id"] != jid:
            _activate_3d(jid)

    def _reset_view() -> None:
        _set_zoom(1.0, pan_x=0.0, pan_y=0.0)

    def _select_junction(jid: str) -> None:
        state["selected_id"] = jid
        if state["in_3d"] and state["active_3d_id"] != jid:
            _activate_3d(jid)

    def _toggle_expand(jid: str) -> None:
        state["selected_id"] = jid
        state["expanded_id"] = None if state["expanded_id"] == jid else jid
        for key, refs in card_refs.items():
            is_open = key == state["expanded_id"]
            refs["details_box"].set_visibility(is_open)
            refs["expand_btn"].props(f'icon={"expand_less" if is_open else "expand_more"}')
        _refresh_card(jid)

    def _refresh_card(jid: str) -> str | None:
        refs = card_refs[jid]
        snap, summary = providers[jid].read_summary(max_age_s=2.0, junction_id=jid)
        h_label, h_tone = _health_from_validity(summary.validity, ctrl.last_command_status if jid == 'J01' else '')
        refs["health_badge"].set_text(h_label)
        refs["health_badge"].props(f"color={h_tone}")

        warning: str | None = None
        if snap is None or summary.validity == "unavailable":
            refs["source_badge"].set_text("UNAVAILABLE")
            refs["vehicles_label"].set_text("Vehicles: N/A")
            refs["peds_label"].set_text("Pedestrians: N/A")
            refs["phase_label"].set_text("Effective phase: unavailable")
            refs["freshness_label"].set_text("Freshness: unavailable")
            warning = f"{jid} observation source is unavailable."
        else:
            src_text = summary.source.upper()
            if summary.source == "simulation":
                src_text += " · HTTP" if providers[jid].mode == "http" else " · LOCAL"
            if summary.validity == "stale":
                src_text = f"{src_text} (STALE)"
                warning = f"{jid} observation data is stale ({summary.age_s:.1f}s old)."
            refs["source_badge"].set_text(src_text)
            refs["vehicles_label"].set_text(f"Vehicles: {summary.vehicles}")
            refs["peds_label"].set_text(f"Pedestrians: {summary.pedestrians}")
            refs["phase_label"].set_text(f"Effective phase: {summary.phase}")
            age_txt = f"{summary.age_s:.2f}s" if summary.age_s is not None else "N/A"
            refs["freshness_label"].set_text(f"Freshness: {summary.validity} ({age_txt})")

        if jid != "J01":
            refs["ctrl_label"].set_text("Controller: local fixed-time cycle")
            refs["decision_label"].set_text("Decision: no external controller")
            refs["lease_label"].set_text("Lease: none")
            return warning

        ctrl_state = "running" if ctrl.is_running else "stopped"
        refs["ctrl_label"].set_text(f"Controller: {ctrl_state} ({ctrl.last_command_status})")
        dec = ctrl.last_decision
        refs["decision_label"].set_text(f"Decision: {dec.requested_phase} — {dec.reason}" if dec else "Decision: none")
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
        if args.get("overview") and state["in_3d"]:
            _set_zoom(layout.zoom_out_threshold)
        elif "zoom" in args and not state["in_3d"]:
            _set_zoom(float(args["zoom"]), args.get("pan_x"), args.get("pan_y"), from_map=True)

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
  const view = () => {
    const transform = getComputedStyle(wrap).transform;
    const m = transform === 'none' ? new DOMMatrixReadOnly() : new DOMMatrixReadOnly(transform);
    return { zoom: m.a, pan_x: m.e, pan_y: m.f };
  };
  const emit = (detail) => vp.dispatchEvent(new CustomEvent('mesh-view', { detail }));
  const update = (zoom, x, y) => {
    const pan_x = clamp(x, -360, 360), pan_y = clamp(y, -240, 240);
    wrap.style.transform = `translate(${pan_x}px, ${pan_y}px) scale(${zoom})`;
    emit({ zoom, pan_x, pan_y });
  };
  const zoomAt = (factor, fromX, fromY, toX = fromX, toY = fromY) => {
    const r = vp.getBoundingClientRect(), v = view();
    const oldX = fromX - r.left - r.width / 2, oldY = fromY - r.top - r.height / 2;
    const newX = toX - r.left - r.width / 2, newY = toY - r.top - r.height / 2;
    const z = clamp(v.zoom * factor, ZOOM_MIN, ZOOM_MAX), ratio = z / v.zoom;
    update(z, newX - (oldX - v.pan_x) * ratio, newY - (oldY - v.pan_y) * ratio);
  };
  let exiting = null;
  const check3dExit = () => {
    const id = live.dataset.sceneId;
    if (!id || exiting === id) return;
    requestAnimationFrame(() => {
      if (live.dataset.sceneId !== id || exiting === id) return;
      // Read the native orbit camera after it processes the wheel/pinch.
      const scene = typeof getElement === "function" ? getElement(Number(id)) : null;
      const position = scene?.camera?.position, target = scene?.controls?.target;
      if (position && target && position.distanceTo(target) >= EXIT_DISTANCE) {
        exiting = id;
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
    zoomAt(Math.pow(1.15, -Math.sign(e.deltaY)), e.clientX, e.clientY);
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
    const old = [...pointers.values()];
    const previous = pointers.get(e.pointerId);
    pointers.set(e.pointerId, [e.clientX, e.clientY]);
    const current = [...pointers.values()];
    if (current.length === 2) {
      const distance = p => Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]);
      const center = p => [(p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2];
      if (distance(old) > 0) zoomAt(distance(current) / distance(old), ...center(old), ...center(current));
    } else {
      const v = view();
      update(v.zoom, v.pan_x + e.clientX - previous[0], v.pan_y + e.clientY - previous[1]);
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
""".replace("ZOOM_MIN", str(layout.zoom_min)).replace("ZOOM_MAX", str(layout.zoom_max)).replace("EXIT_DISTANCE", str(exit_distance))
    )

    overview_timer = ui.timer(layout.overview_interval_s, _refresh_all)
    selected_timer = ui.timer(layout.selected_interval_s, lambda: _refresh_card(state["selected_id"]))
    _apply_transform()
    _refresh_all()

    def _on_disconnect() -> None:
        overview_timer.cancel()
        selected_timer.cancel()
        _dispose_3d()

    ui.context.client.on_disconnect(_on_disconnect)
