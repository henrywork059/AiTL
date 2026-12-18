"""On-demand 3D simulation page and controls for M.E.S.H. Core."""

from __future__ import annotations

from typing import Any

from nicegui import ui

from mesh.controls import action_button, notify, page_header, section_card, status_badge
from mesh.sim_backend import get_simulation_service


def _lane_y(lane: int) -> float:
    if lane == 0:
        return -2.0
    if lane == 1:
        return 2.0
    return 0.0


def render_simulation_page() -> None:
    """Render the /simulation workspace with on-demand 3D scene and controls."""
    sim = get_simulation_service()

    page_header(
        "Simulation",
        "Headless virtual crossing with on-demand 3D rendering.",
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

    with section_card("3D Scene (On-Demand)"):
        with ui.scene(width=760, height=360).classes("w-full rounded border border-slate-200") as scene:
            scene.move_camera(x=0, y=-28, z=22, look_at_x=0, look_at_y=0, look_at_z=0)
            # Roadway and pedestrian crossing
            scene.box(width=62, height=8, depth=0.2).move(0, 0, -0.1).material("#334155")
            scene.box(width=10, height=8.2, depth=0.22).move(0, 0, -0.09).material("#cbd5e1")
            entity_nodes: dict[int, Any] = {}

    def _sync_scene() -> None:
        snap = sim.snapshot()
        run_badge.set_text("Running" if sim.is_running else "Paused")
        phase_badge.set_text(f"phase: {snap.phase}")
        tick_label.set_text(f"Tick: {snap.tick}")
        counts_label.set_text(f"V: {snap.vehicles} | P: {snap.pedestrians}")

        active_ids = {e.id for e in snap.entities}
        for stale_id in list(entity_nodes.keys()):
            if stale_id not in active_ids:
                entity_nodes[stale_id].delete()
                del entity_nodes[stale_id]

        for ent in snap.entities:
            x = ent.position - 30.0
            y = _lane_y(ent.lane)
            z = 0.6 if ent.kind == "vehicle" else 0.5
            node = entity_nodes.get(ent.id)
            if node is None:
                if ent.kind == "vehicle":
                    node = scene.box(width=2.2, height=1.2, depth=0.9).material("#0284c7")
                else:
                    node = scene.box(width=0.7, height=0.7, depth=1.0).material("#16a34a")
                entity_nodes[ent.id] = node
            node.move(x, y, z)

    ui.timer(0.1, _sync_scene)
