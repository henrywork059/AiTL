"""Independent operator /settings interface organized into UI04 tabs (UI02–UI07)."""

from __future__ import annotations

from nicegui import ui

from mesh.city_config import DEFAULT_CITY_LAYOUT
from mesh.controller import get_controller_service
from mesh.controls import action_button, confirm_dialog, notify, page_header, section_card, status_badge
from mesh.physical_camera import PhysicalCameraConfig, SUPPORTED_TRAFFIC_CLASSES, get_physical_camera_manager
from mesh.settings_service import get_settings_service
from mesh.sim_backend import SimulationService, get_simulation_services


def _simulation_controls(jid: str, sim: SimulationService) -> None:
    """Bind each row to its own local world, independent of the observation endpoint."""
    with ui.row().classes("w-full items-center gap-2 flex-wrap"):
        ui.label(jid).classes("font-semibold w-10")
        seed = ui.number("Seed", value=None, min=0, step=1, placeholder="Current").classes("w-24")

        def reset() -> None:
            sim.reset(seed=None if seed.value is None else int(seed.value))
            notify(f"{jid} simulation reset", "info")

        action_button("Start", on_click=sim.start, icon="play_arrow", color="positive").props("dense size=sm")
        action_button("Pause", on_click=sim.stop, icon="pause", color="secondary").props("dense size=sm")
        action_button("Step", on_click=sim.step_once, icon="skip_next", color="primary").props("dense size=sm")
        action_button("Reset", on_click=reset, icon="restart_alt", color="warning").props("dense size=sm")
        status = ui.label().classes("text-sm text-slate-700")

    def refresh() -> None:
        snap = sim.snapshot()
        run = "Running" if sim.is_running else "Paused"
        status.set_text(
            f"{run} · {snap.phase} · Tick {snap.tick} · "
            f"Vehicles {snap.vehicles} · Pedestrians {snap.pedestrians}"
        )

    refresh()
    timer = ui.timer(0.25, refresh)
    ui.context.client.on_disconnect(lambda: timer.cancel())


def render_settings_page() -> None:
    """Render the independent /settings operator window (UI02, UI04, UI06, UI07)."""
    svc = get_settings_service()
    cam_mgr = get_physical_camera_manager()
    ctrl = get_controller_service()
    ep = svc.get_endpoint()

    page_header(
        "Settings",
        "Local operator configuration. Operational changes require Apply and auto-save; display toggles apply immediately.",
    )

    with ui.tabs().classes("w-full") as tabs:
        t_general = ui.tab("General")
        t_intersections = ui.tab("Intersections")
        t_cameras = ui.tab("Cameras")
        t_ai = ui.tab("AI & Tracking")
        t_controllers = ui.tab("Controllers")
        t_sim = ui.tab("Simulation")
        t_display = ui.tab("Display")
        t_timing = ui.tab("Signal Timing")
        t_diag = ui.tab("Diagnostics")

    with ui.tab_panels(tabs, value=t_general).classes("w-full bg-transparent p-0"):
        # --- General ---
        with ui.tab_panel(t_general).classes("p-0 pt-2"):
            with section_card("J01 Connection & Observation Source (Requires Apply · Auto-saved)"):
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
                    def _apply_general() -> None:
                        svc.update_connection(
                            host=str(host_input.value or "127.0.0.1"),
                            port=int(port_input.value or 8765),
                            timeout_s=float(timeout_input.value or 1.0),
                            mode=mode_select.value,
                            persist=True,
                        )
                        notify("Applied and saved J01 connection settings", "positive")

                    def _cancel_general() -> None:
                        cur = svc.get_endpoint()
                        mode_select.set_value(svc.get_provider_mode())
                        host_input.set_value(cur.host)
                        port_input.set_value(cur.port)
                        timeout_input.set_value(cur.timeout_s)
                        notify("Reverted unsaved connection changes", "info")

                    def _test() -> None:
                        _apply_general()
                        ok, msg = svc.test_http_connection()
                        notify(msg, "positive" if ok else "warning")

                    action_button("Apply", on_click=_apply_general, icon="check", color="primary")
                    action_button("Cancel", on_click=_cancel_general, icon="undo", color="secondary")
                    action_button("Test HTTP Connection", on_click=_test, icon="network_check", color="info")

                ui.label("Access: Local PC only (remote access deferred per UI-D05).").classes("text-xs text-slate-500 pt-2")

        # --- Intersections ---
        with ui.tab_panel(t_intersections).classes("p-0 pt-2"):
            with section_card("Operational Intersections (Read-Only Scope)"):
                for j in DEFAULT_CITY_LAYOUT.junctions:
                    if not j.operational:
                        continue
                    scope = "Configurable source & J01 controller" if j.junction_id == "J01" else "Independent local simulation"
                    with ui.row().classes("w-full items-center justify-between border-b border-slate-100 py-1.5"):
                        ui.label(f"{j.junction_id} — {j.label}").classes("text-sm font-medium text-slate-800")
                        ui.label(scope).classes("text-xs text-slate-600")

        # --- Cameras ---
        with ui.tab_panel(t_cameras).classes("p-0 pt-2"):
            with section_card("Physical Cameras (Observation-Only · Auto-saved)"):
                j_options = list(get_simulation_services().keys())
                with ui.row().classes("w-full items-end flex-wrap gap-2"):
                    cam_id_in = ui.input("Camera ID", placeholder="cam-j01-a").classes("w-32")
                    cam_jid_in = ui.select(j_options, value=j_options[0], label="Junction").classes("w-24")
                    cam_pos_in = ui.select(["MD-01 A", "MD-01 B"], value="MD-01 A", label="Position").classes("w-28")
                    cam_url_in = ui.input("IP or Stream URL", placeholder="192.168.1.50").classes("w-52")
                    cam_en_in = ui.checkbox("Enabled", value=True)

                    def _save_cam() -> None:
                        cid = str(cam_id_in.value or "").strip()
                        url = str(cam_url_in.value or "").strip()
                        if not cid or not url:
                            notify("Camera ID and IP/Stream URL are required", "warning")
                            return
                        cam_mgr.configure(
                            PhysicalCameraConfig(
                                camera_id=cid,
                                junction_id=str(cam_jid_in.value),
                                position=cam_pos_in.value,
                                stream_url=url,
                                enabled=bool(cam_en_in.value),
                            )
                        )
                        svc.save_persisted()
                        notify(f"Saved camera {cid}", "positive")
                        _refresh_cams()

                    action_button("Apply", on_click=_save_cam, icon="add_a_photo", color="primary")

                cam_list = ui.column().classes("w-full gap-2 pt-2")

                def _refresh_cams() -> None:
                    cam_list.clear()
                    workers = cam_mgr.list_cameras()
                    with cam_list:
                        if not workers:
                            ui.label("No physical cameras configured.").classes("text-xs text-slate-500")
                            return
                        for w in workers:
                            st, detail = w.feed_state()
                            tone = (
                                "positive"
                                if st in ("AI LIVE", "CAMERA LIVE")
                                else ("warning" if st == "STALE" else "negative")
                            )
                            cid = w.config.camera_id
                            with ui.row().classes(
                                "w-full items-center justify-between flex-wrap gap-2 border-b border-slate-100 pb-2"
                            ):
                                with ui.column().classes("gap-0"):
                                    ui.label(f"{cid} · {w.config.junction_id} {w.config.position}").classes(
                                        "text-sm font-medium text-slate-800"
                                    )
                                    ui.label(f"{w.config.stream_url} · {detail}").classes("text-xs text-slate-500")
                                with ui.row().classes("items-center gap-1"):
                                    status_badge(st, tone=tone)
                                    action_button(
                                        "Connect",
                                        on_click=lambda c=cid: (cam_mgr.connect(c), _refresh_cams()),
                                        icon="link",
                                        color="positive",
                                    ).props("dense size=sm")
                                    action_button(
                                        "Disconnect",
                                        on_click=lambda c=cid: (cam_mgr.disconnect(c), _refresh_cams()),
                                        icon="link_off",
                                        color="secondary",
                                    ).props("dense size=sm")
                                    action_button(
                                        "Remove",
                                        on_click=lambda c=cid: (cam_mgr.remove(c), svc.save_persisted(), _refresh_cams()),
                                        icon="delete",
                                        color="negative",
                                    ).props("dense size=sm")

                _refresh_cams()
                cam_timer = ui.timer(1.0, _refresh_cams)
                ui.context.client.on_disconnect(lambda: cam_timer.cancel())

        # --- AI & Tracking ---
        with ui.tab_panel(t_ai).classes("p-0 pt-2"):
            with section_card("Optional Local AI Detector & Tracking (Restart-required for MESH_YOLO_WEIGHTS)"):
                ui.label(f"Detector status: {cam_mgr.detector.status_reason}").classes("text-sm text-slate-800")
                ui.label(
                    "Supported COCO classes: " + ", ".join(sorted(set(SUPPORTED_TRAFFIC_CLASSES.values())))
                ).classes("text-xs text-slate-600")
                ui.label(
                    "AI inference applies exclusively to physical camera images; never runs on simulated feeds."
                ).classes("text-xs text-slate-500")

        # --- Controllers ---
        with ui.tab_panel(t_controllers).classes("p-0 pt-2"):
            with section_card("Controller Scope (Virtual-Only)"):
                ui.label(
                    f"J01 controller: {'running' if ctrl.is_running else 'stopped'} ({ctrl.last_command_status})"
                ).classes("text-sm text-slate-800")
                ui.label("Multi-junction adaptive/cooperative control (U04–U06) is deferred.").classes(
                    "text-xs text-slate-600"
                )
                ui.link("Open Control page", "/control").classes("text-sm text-sky-800 underline")

        # --- Simulation ---
        with ui.tab_panel(t_sim).classes("p-0 pt-2"):
            with section_card("Local Simulations (J01–J07)"):
                for jid, sim in get_simulation_services().items():
                    _simulation_controls(jid, sim)
                ui.link("View traffic on Home", "/").classes("text-sm text-sky-800 underline")

        # --- Display ---
        with ui.tab_panel(t_display).classes("p-0 pt-2"):
            with section_card("Presentation Display (Immediate · Auto-saved)"):
                ui.switch(
                    "Show overview cards on Home",
                    value=svc.display_settings["show_overview_cards"],
                    on_change=lambda e: svc.update_display("show_overview_cards", bool(e.value)),
                )
                ui.switch(
                    "Show MD-01 camera card in focused 3D",
                    value=svc.display_settings["show_camera_card"],
                    on_change=lambda e: svc.update_display("show_camera_card", bool(e.value)),
                )

        # --- Signal Timing (NT-I05-R1) ---
        with ui.tab_panel(t_timing).classes("p-0 pt-2"):
            from mesh.signal_timing_page import render_signal_timing_tab

            render_signal_timing_tab()

        # --- Diagnostics ---
        with ui.tab_panel(t_diag).classes("p-0 pt-2"):
            with section_card("System Health"):
                health_container = ui.column().classes("w-full gap-2")

                def _refresh_health() -> None:
                    health_container.clear()
                    with health_container:
                        for status in svc.collect_health():
                            with ui.row().classes(
                                "w-full items-center justify-between border-b border-slate-100 pb-2"
                            ):
                                ui.label(status.module.capitalize()).classes("text-sm font-medium text-slate-800")
                                with ui.row().classes("items-center gap-3"):
                                    ui.label(status.message).classes("text-xs text-slate-600")
                                    tone = "positive" if status.state == "running" else "info"
                                    status_badge(status.state, tone=tone)

                _refresh_health()
                health_timer = ui.timer(1.0, _refresh_health)
                ui.context.client.on_disconnect(lambda: health_timer.cancel())

            with section_card("Warnings & Recovery"):
                ui.label(
                    "Safe recovery stops the controller, releases any active lease, and pauses local J01 only."
                ).classes("text-sm text-slate-600")
                recover_dialog = confirm_dialog(
                    "Confirm Safe Recovery",
                    "Stop controller, release lease, and pause local J01 only?",
                    on_confirm=lambda: (svc.recover_safe_state(), notify("Safe recovery executed", "warning")),
                    confirm_label="Recover",
                )
                action_button("Safe Recovery", on_click=recover_dialog.open, icon="health_and_safety", color="warning")
