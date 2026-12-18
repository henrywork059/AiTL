"""Live observation interface for M.E.S.H. Core."""

from __future__ import annotations

from nicegui import ui

from mesh.controls import page_header, section_card, status_badge
from mesh.obs_provider import get_observation_provider


def render_observation_page() -> None:
    """Render the /observation workspace with live direct-simulation updates."""
    provider = get_observation_provider()

    page_header(
        "Observation",
        "Direct simulation observations and normalized summaries (no AI inference).",
    )

    with section_card("Source & Status"):
        with ui.row().classes("w-full items-center justify-between flex-wrap gap-3"):
            source_select = ui.select(
                options={"in_process": "In-Process Simulator", "http": "Standalone HTTP (127.0.0.1:8765)"},
                value=provider.mode,
                label="Observation Source",
                on_change=lambda e: setattr(provider, "mode", e.value),
            ).classes("w-64")
            _ = source_select

            with ui.row().classes("items-center gap-2 flex-wrap"):
                validity_badge = status_badge("valid", tone="positive")
                source_badge = status_badge("source: -", tone="info")
                phase_badge = status_badge("phase: -", tone="neutral")
                occ_badge = status_badge("crossing: clear", tone="neutral")

        with ui.row().classes("w-full gap-6 pt-2 text-sm text-slate-700"):
            tick_label = ui.label("Tick: 0")
            vehicles_label = ui.label("Vehicles: 0")
            pedestrians_label = ui.label("Pedestrians: 0")

    with section_card("Entities"):
        columns = [
            {"name": "id", "label": "ID", "field": "id", "align": "left"},
            {"name": "kind", "label": "Kind", "field": "kind", "align": "left"},
            {"name": "lane", "label": "Lane", "field": "lane", "align": "left"},
            {"name": "position", "label": "Position (m)", "field": "position", "align": "right"},
        ]
        table = ui.table(columns=columns, rows=[], row_key="id").classes("w-full")

    def _refresh() -> None:
        snap, summary = provider.read_summary()
        validity_badge.set_text(summary.validity)
        source_badge.set_text(f"source: {summary.source_id}")
        phase_badge.set_text(f"phase: {summary.phase}")
        occ_badge.set_text("crossing: occupied" if summary.crossing_occupied else "crossing: clear")
        tick_label.set_text(f"Tick: {summary.tick}")
        vehicles_label.set_text(f"Vehicles: {summary.vehicles}")
        pedestrians_label.set_text(f"Pedestrians: {summary.pedestrians}")

        if snap is None:
            table.rows = []
        else:
            table.rows = [
                {
                    "id": ent.id,
                    "kind": ent.kind,
                    "lane": ent.lane,
                    "position": f"{ent.position:.2f}",
                }
                for ent in snap.entities
            ]
        table.update()

    ui.timer(0.2, _refresh)
