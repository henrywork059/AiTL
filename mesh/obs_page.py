"""Junction observations for the competition workspace."""

from nicegui import ui

from mesh.city_config import DEFAULT_CITY_LAYOUT
from mesh.controls import section_card, status_badge
from mesh.obs_provider import phase_label, presentation_provider, source_label


def render_observation_page() -> None:
    layout = DEFAULT_CITY_LAYOUT
    options = {j.junction_id: f"{j.junction_id} · {j.label}" for j in layout.junctions if j.operational}
    providers = {jid: presentation_provider(jid) for jid in options}
    requested = ui.context.client.request.query_params.get("junction")
    initial = requested if requested in options else next(iter(options))

    with section_card():
        with ui.row().classes("w-full items-center justify-between gap-3"):
            junction = ui.select(options, value=initial, label="Junction").classes("w-72 max-w-full")
            ui.button("View on map", icon="map", on_click=lambda: ui.navigate.to(
                f"/?junction={junction.value}"
            )).props("flat no-caps")
        with ui.row().classes("w-full items-center gap-2"):
            validity = status_badge("Waiting")
            source = status_badge("—", tone="info")
            phase = status_badge("—")
            occupancy = status_badge("—")
        with ui.row().classes("w-full gap-6 text-slate-800"):
            vehicles = ui.label()
            pedestrians = ui.label()
            tick = ui.label().classes("text-slate-500")
        with ui.expansion("J01 shared source", icon="settings").classes("w-full") as settings:
            ui.select(
                {"in_process": "Local simulator", "http": "Standalone HTTP"},
                value=providers["J01"].mode, label="Home, Observation and Control",
            ).bind_value(providers["J01"], "mode").classes("w-full")
        settings.set_visibility(initial == "J01")

    with section_card("Road users"):
        columns = [
            {"name": key, "label": title, "field": key, "align": "left"}
            for key, title in (("id", "ID"), ("kind", "Type"), ("lane", "Lane"), ("position", "Path distance (m)"))
        ]
        table = ui.table(columns=columns, rows=[], row_key="id").classes("w-full")

    def refresh() -> None:
        jid = junction.value
        provider = providers[jid]
        snap, summary = provider.read_summary(junction_id=jid)
        live = snap is not None and summary.validity == "valid"
        validity.set_text(summary.validity.capitalize())
        tone = {"valid": "positive", "stale": "warning"}.get(summary.validity, "negative")
        validity.props(f"color={tone}")
        source.set_text(source_label(provider, summary))
        source.props(f'aria-label="{jid} observation source"')
        phase.set_text(phase_label(summary.phase) if live else "Phase unknown")
        crossing = "Occupied" if summary.crossing_occupied else "Clear"
        occupancy.set_text(f"Crossing · {crossing}" if live else "Crossing unknown")
        vehicles.set_text(f"Vehicles  {summary.vehicles if live else '—'}")
        pedestrians.set_text(f"Pedestrians  {summary.pedestrians if live else '—'}")
        tick.set_text(f"{summary.source_id} · Tick {summary.tick} · {summary.age_s:.2f} s old" if live else "No current observation")
        table.rows = [
            {"id": ent.id, "kind": ent.kind.capitalize(), "lane": ent.lane, "position": f"{ent.position:.2f}"}
            for ent in snap.entities
        ] if live else []
        table.props('no-data-label="No road users"' if live else 'no-data-label="No current observation"')
        table.update()

    def select_junction() -> None:
        settings.set_visibility(junction.value == "J01")
        refresh()

    junction.on_value_change(select_junction)
    refresh()
    timer = ui.timer(layout.selected_interval_s, refresh)
    ui.context.client.on_disconnect(lambda: timer.cancel())
