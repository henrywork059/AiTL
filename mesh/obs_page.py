"""Junction observations for the competition workspace."""

from nicegui import ui

from mesh.city_config import DEFAULT_CITY_LAYOUT
from mesh.controls import DisplayUpdates, section_card, status_badge
from mesh.obs_provider import presentation_provider, read_presentation_snapshot, source_label, summarize_observation


def render_observation_page() -> None:
    layout = DEFAULT_CITY_LAYOUT
    display = DisplayUpdates()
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
        snap = read_presentation_snapshot(provider, jid)
        summary = summarize_observation(snap)
        live = summary.live
        display.text(validity, summary.validity.capitalize())
        tone = {"valid": "positive", "stale": "warning"}.get(summary.validity, "negative")
        display.prop(validity, "color", tone)
        display.text(source, source_label(provider, summary))
        display.prop(source, "aria-label", f"{jid} observation source")
        display.text(phase, summary.phase_text)
        display.text(occupancy, summary.crossing_text)
        display.text(vehicles, f"Vehicles  {summary.vehicle_text}")
        display.text(pedestrians, f"Pedestrians  {summary.pedestrian_text}")
        if live:
            tick_text = f"{summary.source_id} · Tick {summary.tick} · {summary.freshness_text}"
        elif summary.validity == "stale":
            tick_text = f"{summary.source_id} · {summary.freshness_text}"
        else:
            tick_text = "No current observation"
        display.text(tick, tick_text)
        rows = [
            {"id": ent.id, "kind": ent.kind.capitalize(), "lane": ent.lane, "position": f"{ent.position:.2f}"}
            for ent in snap.entities
        ] if live and snap is not None else []
        display.prop(table, "no-data-label", "No road users" if live else "No current observation")
        if table.rows != rows:
            table.rows = rows
            table.update()

    def select_junction() -> None:
        settings.set_visibility(junction.value == "J01")
        refresh()

    junction.on_value_change(select_junction)
    refresh()
    timer = ui.timer(layout.selected_interval_s, refresh)
    ui.context.client.on_disconnect(lambda: timer.cancel())
