"""Homepage isometric miniature city overview with J01/J02, interactive zoom/pan, and zoom-driven 3D."""

from __future__ import annotations

from typing import Any

from nicegui import ui

from mesh.city_config import DEFAULT_CITY_LAYOUT, build_city_svg
from mesh.controller import get_controller_service
from mesh.controls import action_button, status_badge
from mesh.obs_provider import get_observation_provider
from mesh.sim_page import _build_signals, _build_static_road, sync_scene_entities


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
    obs = get_observation_provider()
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
    ).props('id="mesh-city-viewport"') as viewport:
        # Static isometric SVG city layer (with built-in view-dependent occlusion)
        svg_wrapper = ui.element("div").classes(
            "absolute inset-0 flex items-center justify-center origin-center cursor-grab active:cursor-grabbing"
        ).props('id="mesh-svg-wrapper"')
        with svg_wrapper:
            ui.html(build_city_svg(layout)).classes("w-full h-full pointer-events-none")
        svg_wrapper.on("dblclick", lambda: _focus_junction(state["selected_id"]))

        # On-demand 3D scene layer
        scene_layer = ui.element("div").classes("absolute inset-0 bg-slate-200")
        scene_layer.set_visibility(False)
        scene_container = ui.column().classes("w-full h-full")

        # Compact top-left controls
        with ui.row().classes(
            "absolute top-3 left-3 z-20 items-center gap-1.5 bg-white/90 backdrop-blur px-2.5 py-1.5 rounded-md border border-slate-200 shadow-sm flex-wrap"
        ):
            mode_badge = status_badge("City Overview", tone="info")
            zoom_label = ui.label("1.0x").classes("text-xs font-medium text-slate-700 px-1")
            action_button("+", on_click=lambda: _set_zoom(state["zoom"] + 0.4), color="secondary").props("dense size=sm")
            action_button("-", on_click=lambda: _set_zoom(state["zoom"] - 0.4), color="secondary").props("dense size=sm")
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
                            ui.link("Observation", "/observation").classes("text-blue-700 underline text-xs")
                            ui.link("Control", "/control").classes("text-blue-700 underline text-xs")
                            ui.link("Settings", "/settings").classes("text-blue-700 underline text-xs")
                            ui.link("Simulation", "/simulation").classes("text-blue-700 underline text-xs")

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

    def _apply_transform() -> None:
        z = state["zoom"]
        px, py = state["pan_x"], state["pan_y"]
        svg_wrapper.style(f"transform: translate({px:.1f}px, {py:.1f}px) scale({z:.3f});")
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
        scene_layer.set_visibility(False)
        svg_wrapper.set_visibility(True)
        state["in_3d"] = False
        mode_badge.set_text("City Overview")

    def _sync_3d() -> None:
        scene = state["scene"]
        jid = state["active_3d_id"]
        if scene is None or jid is None:
            return
        snap = obs.read_snapshot(junction_id=jid)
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
                scene.move_camera(x=0, y=-26, z=20, look_at_x=0, look_at_y=0, look_at_z=0)
                _build_static_road(scene)
                veh_lamps, ped_lamps = _build_signals(scene)
        state["scene"] = scene
        state["veh_lamps"] = veh_lamps
        state["ped_lamps"] = ped_lamps
        state["in_3d"] = True
        state["active_3d_id"] = jid
        mode_badge.set_text(f"Live 3D ({jid})")
        _sync_3d()
        state["render_timer"] = ui.timer(layout.scene_interval_s, _sync_3d)

    def _check_lod() -> None:
        z = state["zoom"]
        if not state["in_3d"] and z >= layout.zoom_in_threshold:
            _activate_3d(state["selected_id"])
        elif state["in_3d"] and z <= layout.zoom_out_threshold:
            _dispose_3d()

    def _set_zoom(new_zoom: float, pan_x: float | None = None, pan_y: float | None = None) -> None:
        state["zoom"] = max(layout.zoom_min, min(layout.zoom_max, round(new_zoom, 3)))
        if pan_x is not None:
            state["pan_x"] = max(-360.0, min(360.0, pan_x))
        if pan_y is not None:
            state["pan_y"] = max(-240.0, min(240.0, pan_y))
        _apply_transform()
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
        snap, summary = obs.read_summary(max_age_s=2.0, junction_id=jid)
        h_label, h_tone = _health_from_validity(summary.validity, ctrl.last_command_status)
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
            src_text = "SIMULATION" if summary.source == "simulation" else summary.source.upper()
            if summary.validity == "stale":
                src_text = f"{src_text} (STALE)"
                warning = f"{jid} observation data is stale ({summary.age_s:.1f}s old)."
            refs["source_badge"].set_text(src_text)
            refs["vehicles_label"].set_text(f"Vehicles: {summary.vehicles}")
            refs["peds_label"].set_text(f"Pedestrians: {summary.pedestrians}")
            refs["phase_label"].set_text(f"Effective phase: {summary.phase}")
            age_txt = f"{summary.age_s:.2f}s" if summary.age_s is not None else "N/A"
            refs["freshness_label"].set_text(f"Freshness: {summary.validity} ({age_txt})")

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

    # Interactive cursor-centred wheel zoom, drag-to-pan, and touch pinch/pan
    def _on_view_event(e: Any) -> None:
        args = e.args if isinstance(e.args, dict) else {}
        if "zoom" in args:
            _set_zoom(float(args["zoom"]), args.get("pan_x"), args.get("pan_y"))

    viewport.on("mesh-view", _on_view_event)
    ui.add_body_html(
        """
<script>
(() => {
  const vp = document.getElementById('mesh-city-viewport');
  const wrap = document.getElementById('mesh-svg-wrapper');
  if (!vp || !wrap || vp.dataset.meshBound) return;
  vp.dataset.meshBound = '1';
  let zoom = 1.0, panX = 0, panY = 0;
  let dragging = false, sx = 0, sy = 0, pinchDist = null;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const emit = () => {
    wrap.style.transform = `translate(${panX.toFixed(1)}px, ${panY.toFixed(1)}px) scale(${zoom.toFixed(3)})`;
    vp.dispatchEvent(new CustomEvent('mesh-view', { detail: { zoom, pan_x: panX, pan_y: panY } }));
  };
  vp.addEventListener('wheel', (e) => {
    e.preventDefault();
    const rect = vp.getBoundingClientRect();
    const cx = e.clientX - rect.left - rect.width / 2;
    const cy = e.clientY - rect.top - rect.height / 2;
    const prev = zoom;
    zoom = clamp(zoom * (e.deltaY < 0 ? 1.15 : 0.87), 0.7, 3.5);
    const ratio = zoom / prev;
    panX = clamp(cx - (cx - panX) * ratio, -360, 360);
    panY = clamp(cy - (cy - panY) * ratio, -240, 240);
    emit();
  }, { passive: false });
  vp.addEventListener('pointerdown', (e) => {
    if (e.target.closest('.q-card, button, a')) return;
    dragging = true; sx = e.clientX - panX; sy = e.clientY - panY;
  });
  window.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    panX = clamp(e.clientX - sx, -360, 360);
    panY = clamp(e.clientY - sy, -240, 240);
    emit();
  });
  window.addEventListener('pointerup', () => { dragging = false; });
  vp.addEventListener('touchmove', (e) => {
    if (e.touches.length === 2) {
      e.preventDefault();
      const dx = e.touches[0].clientX - e.touches[1].clientX;
      const dy = e.touches[0].clientY - e.touches[1].clientY;
      const dist = Math.hypot(dx, dy);
      if (pinchDist) {
        zoom = clamp(zoom * (dist / pinchDist), 0.7, 3.5);
        emit();
      }
      pinchDist = dist;
    }
  }, { passive: false });
  vp.addEventListener('touchend', () => { pinchDist = null; });
})();
</script>
"""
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
