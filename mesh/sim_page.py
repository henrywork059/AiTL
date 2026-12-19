"""On-demand 3D simulation page synchronized with shared metric road geometry (RM01–RM07).

Asset note (RM05/RM06): No external 3D asset files (TL-01-R1, vehicle, or human meshes)
are present in this repository branch; procedural NiceGUI scene primitives are used as
disclosed fallback models oriented and scaled to the authoritative RoadGeometry.
"""

from __future__ import annotations

from typing import Any

from nicegui import ui

from core.geometry import DEFAULT_GEOMETRY
from mesh.controls import action_button, notify, page_header, section_card, status_badge
from mesh.sim_backend import get_simulation_service

_OFF = "#1e293b"
_RED = "#ef4444"
_AMBER = "#f59e0b"
_GREEN = "#22c55e"


def _build_static_road(scene: ui.scene) -> None:
    """Render road surface, centre line, crossing, stop lines, pavements, kerbs, and tactile paving."""
    g = DEFAULT_GEOMETRY
    ch = g.carriageway_half
    xh = g.crossing_half

    # Ground / road surface (80 m x 7 m)
    scene.box(width=g.road_length, height=g.carriageway_width, depth=0.1).move(0, 0, -0.05).material("#334155")

    # Dashed centre line along y = 0 (skipping crossing box)
    x = -g.road_half + 2.0
    while x < g.road_half - 1.0:
        if abs(x) > xh + 1.0:
            scene.box(width=2.0, height=0.12, depth=0.02).move(x, 0, 0.01).material("#f8fafc")
        x += 4.0

    # Zebra crossing stripes across carriageway
    stripe_y = -ch + 0.5
    while stripe_y <= ch - 0.4:
        scene.box(width=g.crossing_width, height=0.45, depth=0.02).move(0, stripe_y, 0.015).material("#e2e8f0")
        stripe_y += 0.9

    # Direction-specific stop lines (left-hand traffic: eastbound +y at -4 m, westbound -y at +4 m)
    stop_offset = xh + g.stop_line_setback
    scene.box(width=0.35, height=g.lane_width - 0.2, depth=0.02).move(-stop_offset, g.lane_width / 2.0, 0.015).material("#f8fafc")
    scene.box(width=0.35, height=g.lane_width - 0.2, depth=0.02).move(stop_offset, -g.lane_width / 2.0, 0.015).material("#f8fafc")

    # Pavements (north +y, south -y)
    pav_y = ch + g.pavement_width / 2.0
    scene.box(width=g.road_length, height=g.pavement_width, depth=0.16).move(0, pav_y, 0.03).material("#cbd5e1")
    scene.box(width=g.road_length, height=g.pavement_width, depth=0.16).move(0, -pav_y, 0.03).material("#cbd5e1")

    # Kerbs split around dropped kerb opening at x in [-xh, +xh]
    seg_len = g.road_half - xh
    seg_cx = xh + seg_len / 2.0
    for side in (-1.0, 1.0):
        ky = side * (ch + 0.09)
        scene.box(width=seg_len, height=0.18, depth=0.18).move(-seg_cx, ky, 0.04).material("#94a3b8")
        scene.box(width=seg_len, height=0.18, depth=0.18).move(seg_cx, ky, 0.04).material("#94a3b8")
        # Dropped kerb ramp inside crossing width
        scene.box(width=g.crossing_width, height=0.22, depth=0.04).move(0, ky, 0.0).material("#94a3b8")
        # Tactile paving strip behind dropped kerb
        scene.box(width=g.crossing_width, height=0.6, depth=0.02).move(0, side * (ch + 0.55), 0.12).material("#eab308")


def _build_signals(scene: ui.scene) -> tuple[list[tuple[Any, Any, Any]], list[tuple[Any, Any]]]:
    """Build procedural vehicle and pedestrian signal poles and return their lamp handles."""
    g = DEFAULT_GEOMETRY
    ch = g.carriageway_half
    stop_offset = g.crossing_half + g.stop_line_setback

    veh_lamps: list[tuple[Any, Any, Any]] = []
    for sx, sy in ((-stop_offset - 0.5, ch + 0.4), (stop_offset + 0.5, -(ch + 0.4))):
        scene.cylinder(0.08, 0.08, 3.8).move(sx, sy, 1.9).rotate(1.5708, 0, 0).material("#475569")
        scene.box(width=0.35, height=0.42, depth=1.1).move(sx, sy, 3.4).material("#1e293b")
        r_lamp = scene.sphere(0.14).move(sx, sy, 3.72).material(_RED)
        a_lamp = scene.sphere(0.14).move(sx, sy, 3.40).material(_OFF)
        g_lamp = scene.sphere(0.14).move(sx, sy, 3.08).material(_OFF)
        veh_lamps.append((r_lamp, a_lamp, g_lamp))

    ped_lamps: list[tuple[Any, Any]] = []
    for sx, sy in ((g.crossing_half + 0.35, ch + 0.45), (-(g.crossing_half + 0.35), -(ch + 0.45))):
        scene.cylinder(0.06, 0.06, 2.8).move(sx, sy, 1.4).rotate(1.5708, 0, 0).material("#475569")
        scene.box(width=0.3, height=0.35, depth=0.65).move(sx, sy, 2.4).material("#1e293b")
        pr_lamp = scene.sphere(0.11).move(sx, sy, 2.55).material(_RED)
        pg_lamp = scene.sphere(0.11).move(sx, sy, 2.25).material(_OFF)
        ped_lamps.append((pr_lamp, pg_lamp))

    return veh_lamps, ped_lamps


def _update_signal_colors(
    phase: str,
    veh_lamps: list[tuple[Any, Any, Any]],
    ped_lamps: list[tuple[Any, Any]],
) -> None:
    vr = _RED if phase not in ("vehicle_green", "vehicle_amber") else _OFF
    va = _AMBER if phase == "vehicle_amber" else _OFF
    vg = _GREEN if phase == "vehicle_green" else _OFF
    for r_lamp, a_lamp, g_lamp in veh_lamps:
        r_lamp.material(vr)
        a_lamp.material(va)
        g_lamp.material(vg)

    pr = _RED if phase not in ("walk", "pedestrian_clearance") else _OFF
    pg = _GREEN if phase == "walk" else (_AMBER if phase == "pedestrian_clearance" else _OFF)
    for pr_lamp, pg_lamp in ped_lamps:
        pr_lamp.material(pr)
        pg_lamp.material(pg)


def sync_scene_entities(
    scene: ui.scene,
    snap: Any,
    veh_lamps: list[tuple[Any, Any, Any]],
    ped_lamps: list[tuple[Any, Any]],
    entity_nodes: dict[int, Any],
) -> None:
    """Synchronize existing 3D scene signals and entity meshes with an ObservationSnapshot."""
    _update_signal_colors(snap.phase, veh_lamps, ped_lamps)

    active_ids = {e.id for e in snap.entities}
    for stale_id in list(entity_nodes.keys()):
        if stale_id not in active_ids:
            entity_nodes[stale_id].delete()
            del entity_nodes[stale_id]

    g = DEFAULT_GEOMETRY
    for ent in snap.entities:
        x = ent.x if ent.x is not None else ent.position - g.road_half
        y = ent.y if ent.y is not None else 0.0
        heading = ent.heading if ent.heading is not None else 0.0
        length = ent.length if ent.length is not None else (g.ped_length if ent.kind == "pedestrian" else g.vehicle_length)
        width = ent.width if ent.width is not None else (g.ped_width if ent.kind == "pedestrian" else g.vehicle_width)
        height = ent.height if ent.height is not None else (g.ped_height if ent.kind == "pedestrian" else g.vehicle_height)
        z = height / 2.0

        node = entity_nodes.get(ent.id)
        if node is None:
            color = "#0284c7" if ent.kind == "vehicle" else "#16a34a"
            node = scene.box(width=length, height=width, depth=height).material(color)
            entity_nodes[ent.id] = node
        node.move(x, y, z)
        node.rotate(0, 0, heading)


def render_simulation_page() -> None:
    """Render the /simulation workspace with on-demand 3D scene and controls."""
    sim = get_simulation_service()

    page_header(
        "Simulation",
        "Single HK-style midblock crossing (left-hand traffic) with on-demand 3D rendering.",
    )

    with section_card("Controls"):
        with ui.row().classes("w-full items-center justify-between flex-wrap gap-3"):
            with ui.row().classes("items-center gap-2 flex-wrap"):
                def _start() -> None:
                    sim.start()
                    notify("Simulation started", "positive")

                def _pause() -> None:
                    sim.stop()
                    notify("Simulation paused", "info")

                def _step() -> None:
                    sim.step_once()

                seed_input = ui.number("Seed", value=1, min=0, step=1).classes("w-24")

                def _reset() -> None:
                    sim.reset(seed=int(seed_input.value or 1))
                    notify("Simulation reset", "info")

                action_button("Start", on_click=_start, icon="play_arrow", color="positive")
                action_button("Pause", on_click=_pause, icon="pause", color="secondary")
                action_button("Step", on_click=_step, icon="skip_next", color="primary")
                action_button("Reset", on_click=_reset, icon="restart_alt", color="warning")

            with ui.row().classes("items-center gap-2"):
                run_badge = status_badge("Paused", tone="neutral")
                phase_badge = status_badge("phase: -", tone="info")
                tick_label = ui.label("Tick: 0").classes("text-sm text-slate-700")
                counts_label = ui.label("V: 0 | P: 0").classes("text-sm text-slate-700")

    with section_card("3D Scene (On-Demand — Procedural Fallback Models)"):
        state: dict[str, Any] = {
            "visible": False,
            "scene": None,
            "veh_lamps": [],
            "ped_lamps": [],
            "entity_nodes": {},
            "render_timer": None,
        }

        with ui.row().classes("w-full items-center justify-between flex-wrap gap-2"):
            toggle_btn = action_button("Show 3D", icon="view_in_ar", color="primary")
            render_badge = status_badge("3D: Off", tone="neutral")

        scene_container = ui.column().classes("w-full")

        def _sync_status() -> None:
            snap = sim.snapshot()
            run_badge.set_text("Running" if sim.is_running else "Paused")
            phase_badge.set_text(f"phase: {snap.phase}")
            tick_label.set_text(f"Tick: {snap.tick}")
            counts_label.set_text(f"V: {snap.vehicles} | P: {snap.pedestrians}")

        def _sync_scene() -> None:
            scene = state["scene"]
            if scene is None:
                return
            snap = sim.snapshot()
            _update_signal_colors(snap.phase, state["veh_lamps"], state["ped_lamps"])

            entity_nodes: dict[int, Any] = state["entity_nodes"]
            active_ids = {e.id for e in snap.entities}
            for stale_id in list(entity_nodes.keys()):
                if stale_id not in active_ids:
                    entity_nodes[stale_id].delete()
                    del entity_nodes[stale_id]

            g = DEFAULT_GEOMETRY
            for ent in snap.entities:
                x = ent.x if ent.x is not None else ent.position - g.road_half
                y = ent.y if ent.y is not None else 0.0
                heading = ent.heading if ent.heading is not None else 0.0
                length = ent.length if ent.length is not None else (g.ped_length if ent.kind == "pedestrian" else g.vehicle_length)
                width = ent.width if ent.width is not None else (g.ped_width if ent.kind == "pedestrian" else g.vehicle_width)
                height = ent.height if ent.height is not None else (g.ped_height if ent.kind == "pedestrian" else g.vehicle_height)
                z = height / 2.0

                node = entity_nodes.get(ent.id)
                if node is None:
                    color = "#0284c7" if ent.kind == "vehicle" else "#16a34a"
                    node = scene.box(width=length, height=width, depth=height).material(color)
                    entity_nodes[ent.id] = node
                node.move(x, y, z)
                node.rotate(0, 0, heading)

        def _dispose_scene() -> None:
            timer = state["render_timer"]
            if timer is not None:
                timer.cancel()
                state["render_timer"] = None
            state["entity_nodes"].clear()
            state["veh_lamps"] = []
            state["ped_lamps"] = []
            state["scene"] = None
            scene_container.clear()
            state["visible"] = False
            toggle_btn.set_text("Show 3D")
            render_badge.set_text("3D: Off")

        def _create_scene() -> None:
            _dispose_scene()
            with scene_container:
                with ui.scene(width=780, height=400).classes("w-full rounded border border-slate-200") as scene:
                    scene.move_camera(x=0, y=-26, z=20, look_at_x=0, look_at_y=0, look_at_z=0)
                    _build_static_road(scene)
                    veh_lamps, ped_lamps = _build_signals(scene)
            state["scene"] = scene
            state["veh_lamps"] = veh_lamps
            state["ped_lamps"] = ped_lamps
            state["visible"] = True
            toggle_btn.set_text("Hide 3D")
            render_badge.set_text("3D: On")
            _sync_scene()
            state["render_timer"] = ui.timer(0.1, _sync_scene)

        def _toggle_3d() -> None:
            if state["visible"]:
                _dispose_scene()
            else:
                _create_scene()

        toggle_btn.on_click(_toggle_3d)

    status_timer = ui.timer(0.25, _sync_status)
    _sync_status()

    def _on_disconnect() -> None:
        status_timer.cancel()
        _dispose_scene()

    ui.context.client.on_disconnect(_on_disconnect)
