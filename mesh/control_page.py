"""Virtual control interface, status, and decision explanations."""

from __future__ import annotations

from nicegui import ui

from mesh.controller import get_controller_service
from mesh.controls import action_button, notify, page_header, section_card, status_badge


def render_control_page() -> None:
    """Render the /control workspace for virtual-only fixed-time control."""
    ctrl = get_controller_service()

    page_header(
        "Control",
        "Virtual-only fixed-time controller with lease validation and occupancy interlocks.",
    )

    with section_card("Controller & Lease"):
        with ui.row().classes("w-full items-center justify-between flex-wrap gap-3"):
            with ui.row().classes("items-center gap-2 flex-wrap"):
                def _start() -> None:
                    ctrl.start()
                    notify("Controller started", "positive")

                def _stop() -> None:
                    ctrl.stop()
                    notify("Controller stopped (safe fallback)", "info")

                def _acquire() -> None:
                    lease = ctrl.acquire_lease()
                    notify(f"Lease acquired: {lease.lease_id}", "positive")

                def _release() -> None:
                    ctrl.release_lease()
                    notify("Lease released", "warning")

                def _step() -> None:
                    ctrl.evaluate_and_issue()

                action_button("Start", on_click=_start, icon="play_arrow", color="positive")
                action_button("Stop", on_click=_stop, icon="stop", color="secondary")
                action_button("Acquire Lease", on_click=_acquire, icon="key", color="primary")
                action_button("Release Lease", on_click=_release, icon="key_off", color="warning")
                action_button("Step Decision", on_click=_step, icon="skip_next", color="primary")

            with ui.row().classes("items-center gap-2 flex-wrap"):
                run_badge = status_badge("Stopped", tone="neutral")
                lease_badge = status_badge("Lease: None", tone="warning")
                cmd_badge = status_badge("Cmd: idle", tone="info")

    with section_card("Decision Explanation"):
        phase_label = ui.label("Requested Phase: -").classes("text-base font-medium text-slate-800")
        reason_label = ui.label("Reason: -").classes("text-sm text-slate-600")
        id_label = ui.label("Decision ID: -").classes("text-xs text-slate-500")
        ui.label("Safety: Virtual control only; physical actuation disabled.").classes("text-xs text-slate-500 pt-2")

    def _refresh() -> None:
        run_badge.set_text("Running" if ctrl.is_running else "Stopped")
        run_badge.props(f'color="{"positive" if ctrl.is_running else "grey-7"}"')
        lease = ctrl.active_lease
        lease_badge.set_text(f"Lease: {lease.lease_id}" if lease else "Lease: None")
        lease_badge.props(f'color="{"positive" if lease else "warning"}"')
        cmd_badge.set_text(f"Cmd: {ctrl.last_command_status}")

        dec = ctrl.last_decision
        if dec is not None:
            phase_label.set_text(f"Requested Phase: {dec.requested_phase}")
            reason_label.set_text(f"Reason: {dec.reason}")
            id_label.set_text(f"Decision ID: {dec.decision_id} (TTL {dec.ttl_s:.1f}s)")

    _refresh()
    timer = ui.timer(0.5, _refresh)
    ui.context.client.on_disconnect(lambda: timer.cancel())
