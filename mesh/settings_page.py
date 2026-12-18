"""Settings interface, health monitoring, warnings, and recovery."""

from __future__ import annotations

from nicegui import ui

from mesh.controls import action_button, confirm_dialog, notify, page_header, section_card, status_badge
from mesh.settings_service import get_settings_service


def render_settings_page() -> None:
    """Render the /settings workspace."""
    svc = get_settings_service()
    ep = svc.get_endpoint()

    page_header(
        "Settings",
        "Connection management, module health, and safe recovery.",
    )

    with section_card("Connection & Observation Source"):
        with ui.row().classes("w-full items-end flex-wrap gap-3"):
            mode_select = ui.select(
                options={"in_process": "In-Process Simulator", "http": "Standalone HTTP"},
                value=svc.get_provider_mode(),
                label="Source Mode",
            ).classes("w-48")
            host_input = ui.input("HTTP Host", value=ep.host).classes("w-40")
            port_input = ui.number("HTTP Port", value=ep.port, min=1, max=65535, step=1).classes("w-28")
            timeout_input = ui.number("Timeout (s)", value=ep.timeout_s, min=0.2, step=0.5).classes("w-28")

        with ui.row().classes("items-center gap-2 pt-3"):
            def _save() -> None:
                svc.update_connection(
                    host=str(host_input.value or "127.0.0.1"),
                    port=int(port_input.value or 8765),
                    timeout_s=float(timeout_input.value or 1.0),
                    mode=mode_select.value,
                )
                notify("Connection settings updated", "positive")

            def _test() -> None:
                _save()
                ok, msg = svc.test_http_connection()
                notify(msg, "positive" if ok else "warning")

            action_button("Save Settings", on_click=_save, icon="save", color="primary")
            action_button("Test HTTP Connection", on_click=_test, icon="network_check", color="secondary")

    with section_card("System Health"):
        health_container = ui.column().classes("w-full gap-2")

        def _refresh_health() -> None:
            health_container.clear()
            with health_container:
                for status in svc.collect_health():
                    with ui.row().classes("w-full items-center justify-between border-b border-slate-100 pb-2"):
                        ui.label(status.module.capitalize()).classes("text-sm font-medium text-slate-800")
                        with ui.row().classes("items-center gap-3"):
                            ui.label(status.message).classes("text-xs text-slate-600")
                            tone = "positive" if status.state == "running" else "info"
                            status_badge(status.state, tone=tone)

        _refresh_health()
        ui.timer(1.0, _refresh_health)

    with section_card("Warnings & Recovery"):
        ui.label("Safe recovery stops the controller, releases any active lease, and pauses simulation.").classes(
            "text-sm text-slate-600"
        )
        recover_dialog = confirm_dialog(
            "Confirm Safe Recovery",
            "Stop controller, release lease, and pause in-process simulation?",
            on_confirm=lambda: (svc.recover_safe_state(), notify("Safe recovery executed", "warning")),
            confirm_label="Recover",
        )
        action_button("Safe Recovery", on_click=recover_dialog.open, icon="health_and_safety", color="warning")
