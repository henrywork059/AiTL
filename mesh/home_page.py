"""Homepage isometric miniature city overview with zoom-driven 3D transition (HP01–HP12)."""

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
    """Render the / immersive city overview workspace."""
    layout = DEFAULT_CITY_LAYOUT
    junction = layout.junctions[0]  # Single operational crossing (J01)
    obs = get_observation_provider()
    ctrl = get_controller_service()

    state: dict[str, Any] = {
        "zoom": 1.0,
        "pan_x": 0.0,
        "pan_y": 0.0,
        "selected": False,
        "expanded": False,
        "in_3d": False,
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
        "relative w-full h-[540px] overflow-hidden rounded-lg border border-slate-200 bg-slate-100"
    ):
        # Static isometric SVG city layer (HP01, HP08, HP11)
        svg_wrapper = ui.element("div").classes(
            "absolute inset-0 flex items-center justify-center transition-transform duration-150 ease-out origin-center"
        )
        with svg_wrapper:
            ui.html(build_city_svg(layout)).classes("w-full h-full")
        svg_wrapper.on("dblclick", lambda: _focus_junction())

        # On-demand 3D scene layer (HP02, HP08)
        scene_layer = ui.element("div").classes("absolute inset-0 bg-slate-200")
        scene_layer.set_visibility(False)
        scene_container = ui.column().classes("w-full h-full")

        # Compact top-left controls (HP05, HP06)
        with ui.row().classes(
            "absolute top-3 left-3 z-20 items-center gap-1.5 bg-white/90 backdrop-blur px-2.5 py-1.5 rounded-md border border-slate-200 shadow-sm"
        ):
            mode_badge = status_badge("City Overview", tone="info")
            zoom_label = ui.label("1.0x").classes("text-xs font-medium text-slate-700 px-1")
            action_button("+", on_click=lambda: _set_zoom(state["zoom"] + 0.4), color="secondary").props("dense size=sm")
            action_button("-", on_click=lambda: _set_zoom(state["zoom"] - 0.4), color="secondary").props("dense size=sm")
            action_button("Focus J01", on_click=lambda: _focus_junction(), color="primary").props("dense size=sm")
            action_button("Reset", on_click=lambda: _reset_view(), color="secondary").props("dense size=sm")

        # Compact pan pad (bottom-left) for fixed isometric camera navigation (HP06)
        with ui.row().classes(
            "absolute bottom-3 left-3 z-20 items-center gap-1 bg-white/90 backdrop-blur px-2 py-1 rounded-md border border-slate-200 shadow-sm"
        ):
            ui.button(icon="arrow_back", on_click=lambda: _pan(40, 0)).props("flat round dense size=sm color=dark")
            ui.button(icon="arrow_upward", on_click=lambda: _pan(0, 30)).props("flat round dense size=sm color=dark")
            ui.button(icon="arrow_downward", on_click=lambda: _pan(0, -30)).props("flat round dense size=sm color=dark")
            ui.button(icon="arrow_forward", on_click=lambda: _pan(-40, 0)).props("flat round dense size=sm color=dark")

        # Floating junction information card (HP04, HP07, HP12)
        with ui.card().classes(
            "absolute top-3 right-3 z-20 w-72 p-3 bg-white/95 backdrop-blur border border-slate-200 shadow-sm gap-2"
        ) as card:
            with ui.row().classes("w-full items-center justify-between"):
                with ui.column().classes("gap-0"):
                    ui.label(f"{junction.junction_id} — {junction.label}").classes("text-sm font-semibold text-slate-900")
                    source_badge = status_badge("SIMULATION", tone="info")
                health_badge = status_badge("Healthy", tone="positive")

            with ui.row().classes("w-full justify-between text-xs text-slate-700 pt-1"):
                vehicles_label = ui.label("Vehicles: -")
                peds_label = ui.label("Pedestrians: -")

            phase_label = ui.label("Effective phase: -").classes("text-xs font-medium text-slate-800")

            expand_btn = ui.button("Details", icon="expand_more").props("flat dense size=sm color=primary")

            details_box = ui.column().classes("w-full gap-1 pt-1 border-t border-slate-200 text-xs text-slate-600")
            details_box.set_visibility(False)
            with details_box:
                freshness_label = ui.label("Freshness: -")
                ctrl_label = ui.label("Controller: -")
                decision_label = ui.label("Decision: -")
                lease_label = ui.label("Lease: -")
                with ui.row().classes("w-full gap-2 pt-2 flex-wrap"):
                    ui.link("Observation", "/observation").classes("text-blue-700 underline text-xs")
                    ui.link("Control", "/control").classes("text-blue-700 underline text-xs")
                    ui.link("Settings", "/settings").classes("text-blue-700 underline text-xs")
                    ui.link("Simulation", "/simulation").classes("text-blue-700 underline text-xs")

        card.on("click", lambda: _select_junction())

    def _apply_transform() -> None:
        z = state["zoom"]
        px, py = state["pan_x"], state["pan_y"]
        svg_wrapper.style(f"transform: translate({px}px, {py}px) scale({z});")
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
        scene_container.clear()
        scene_layer.set_visibility(False)
        svg_wrapper.set_visibility(True)
        state["in_3d"] = False
        mode_badge.set_text("City Overview")

    def _sync_3d() -> None:
        scene = state["scene"]
        if scene is None:
            return
        snap = obs.read_snapshot()
        if snap is None:
            return
        sync_scene_entities(scene, snap, state["veh_lamps"], state["ped_lamps"], state["entity_nodes"])

    def _activate_3d() -> None:
        if state["in_3d"] or not junction.operational:
            return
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
        mode_badge.set_text("Live 3D (J01)")
        _sync_3d()
        state["render_timer"] = ui.timer(layout.scene_interval_s, _sync_3d)

    def _set_zoom(new_zoom: float) -> None:
        clamped = max(layout.zoom_min, min(layout.zoom_max, round(new_zoom, 2)))
        state["zoom"] = clamped
        _apply_transform()
        # Hysteresis-based automatic zoom transition (HP02)
        if not state["in_3d"] and clamped >= layout.zoom_in_threshold:
            _activate_3d()
        elif state["in_3d"] and clamped <= layout.zoom_out_threshold:
            _dispose_3d()

    def _pan(dx: float, dy: float) -> None:
        if state["in_3d"]:
            return
        state["pan_x"] = max(-260.0, min(260.0, state["pan_x"] + dx))
        state["pan_y"] = max(-180.0, min(180.0, state["pan_y"] + dy))
        _apply_transform()

    def _focus_junction() -> None:
        state["pan_x"] = 0.0
        state["pan_y"] = 0.0
        state["selected"] = True
        _set_zoom(layout.zoom_in_threshold + 0.1)

    def _reset_view() -> None:
        state["pan_x"] = 0.0
        state["pan_y"] = 0.0
        _set_zoom(1.0)

    def _select_junction() -> None:
        state["selected"] = True

    def _toggle_expand() -> None:
        state["selected"] = True
        state["expanded"] = not state["expanded"]
        details_box.set_visibility(state["expanded"])
        expand_btn.props(f'icon={"expand_less" if state["expanded"] else "expand_more"}')
        _refresh_card()

    expand_btn.on_click(_toggle_expand)

    def _refresh_card() -> None:
        snap, summary = obs.read_summary(max_age_s=2.0)
        h_label, h_tone = _health_from_validity(summary.validity, ctrl.last_command_status)
        health_badge.set_text(h_label)
        health_badge.props(f"color={h_tone}")

        if snap is None or summary.validity == "unavailable":
            source_badge.set_text("UNAVAILABLE")
            vehicles_label.set_text("Vehicles: N/A")
            peds_label.set_text("Pedestrians: N/A")
            phase_label.set_text("Effective phase: unavailable")
            freshness_label.set_text("Freshness: unavailable")
            warning_label.set_text("J01 observation source is unavailable. Counts and phase are not fabricated.")
            warning_bar.set_visibility(True)
        else:
            src_text = "SIMULATION" if summary.source == "simulation" else summary.source.upper()
            if summary.validity == "stale":
                src_text = f"{src_text} (STALE)"
                warning_label.set_text(f"J01 observation data is stale ({summary.age_s:.1f}s old).")
                warning_bar.set_visibility(True)
            else:
                warning_bar.set_visibility(False)
            source_badge.set_text(src_text)
            vehicles_label.set_text(f"Vehicles: {summary.vehicles}")
            peds_label.set_text(f"Pedestrians: {summary.pedestrians}")
            phase_label.set_text(f"Effective phase: {summary.phase}")
            age_txt = f"{summary.age_s:.2f}s" if summary.age_s is not None else "N/A"
            freshness_label.set_text(f"Freshness: {summary.validity} ({age_txt})")

        ctrl_state = "running" if ctrl.is_running else "stopped"
        ctrl_label.set_text(f"Controller: {ctrl_state} ({ctrl.last_command_status})")
        dec = ctrl.last_decision
        decision_label.set_text(f"Decision: {dec.requested_phase} — {dec.reason}" if dec else "Decision: none")
        lease = ctrl.active_lease
        lease_label.set_text(f"Lease: {lease.lease_id}" if lease else "Lease: none")

    # Selection-based update timers (HP10): 1 Hz overview, 5 Hz when selected
    overview_timer = ui.timer(layout.overview_interval_s, _refresh_card)
    selected_timer = ui.timer(
        layout.selected_interval_s,
        lambda: _refresh_card() if state["selected"] else None,
    )
    _apply_transform()
    _refresh_card()

    def _on_disconnect() -> None:
        overview_timer.cancel()
        selected_timer.cancel()
        _dispose_3d()

    ui.context.client.on_disconnect(_on_disconnect)
