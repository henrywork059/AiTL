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

    ui.add_css("""
        .mesh-settings-tabs .q-tabs__arrow--faded {display: none !important;}
        .mesh-settings-tabs .q-tabs__arrow {position: relative !important; flex: 0 0 28px; min-width: 28px; background: transparent;}
        .mesh-settings-tabs .q-tabs__content {min-width: 0;}
    """)
    with ui.tabs().classes("w-full mesh-settings-tabs").props("outside-arrows mobile-arrows align=left") as tabs:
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
            from pathlib import Path
            import json as _json
            from mesh.camera_intelligence import (
                CameraZone,
                MODEL_PROFILES,
                ZONE_TYPE_COLORS,
                ZONE_TYPE_LABELS,
            )

            _zone_js = Path(__file__).with_name("camera_zone_editor.js").read_text(encoding="utf-8")
            ui.run_javascript(_zone_js)

            _dir_presets: dict[str, tuple[float, float] | None] = {
                "none": None,
                "east": (1.0, 0.0),
                "west": (-1.0, 0.0),
                "south": (0.0, 1.0),
                "north": (0.0, -1.0),
            }

            with section_card("Physical Cameras (Observation-Only · CH01/CH02-R3 · Auto-saved)"):
                j_options = list(get_simulation_services().keys())
                with ui.row().classes("w-full items-end flex-wrap gap-2"):
                    cam_id_in = ui.input("Camera ID", placeholder="cam-j01-a").classes("w-28")
                    cam_jid_in = ui.select(j_options, value=j_options[0], label="Junction").classes("w-24")
                    cam_pos_in = ui.select(["MD-01 A", "MD-01 B"], value="MD-01 A", label="Position").classes("w-28")
                    cam_url_in = ui.input("IP or Stream URL", placeholder="192.168.1.50").classes("w-44")
                    cam_prof_in = ui.select(
                        {k: v["label"] for k, v in MODEL_PROFILES.items()},
                        value="M02",
                        label="Model Profile",
                    ).classes("w-48")
                    cam_wt_in = ui.input("Local Weights (optional)", placeholder="models/m01.pt").classes("w-48")
                    cam_tmp_in = ui.checkbox("Temporary weights", value=False)
                    cam_en_in = ui.checkbox("Enabled", value=True)

                    def _save_cam() -> None:
                        cid = str(cam_id_in.value or "").strip()
                        url = str(cam_url_in.value or "").strip()
                        if not cid or not url:
                            notify("Camera ID and IP/Stream URL are required", "warning")
                            return
                        existing = cam_mgr.get_camera(cid)
                        kept_zones = existing.config.zones if existing is not None else ()
                        cam_mgr.configure(
                            PhysicalCameraConfig(
                                camera_id=cid,
                                junction_id=str(cam_jid_in.value),
                                position=cam_pos_in.value,
                                stream_url=url,
                                enabled=bool(cam_en_in.value),
                                model_profile=str(cam_prof_in.value or "M02"),
                                model_weights_path=str(cam_wt_in.value or "").strip(),
                                model_is_temporary=bool(cam_tmp_in.value),
                                zones=kept_zones,
                            )
                        )
                        svc.save_persisted()
                        notify(f"Saved camera {cid}", "positive")
                        _refresh_cams()

                    action_button("Apply", on_click=_save_cam, icon="add_a_photo", color="primary")

                zone_dialog = ui.dialog()
                zone_state: dict[str, object] = {"cid": "", "zones": [], "active": -1}

                with zone_dialog, ui.card().classes("w-full max-w-3xl p-4 gap-3"):
                    z_title = ui.label("Camera Zones").classes("text-base font-semibold text-zinc-900")
                    ui.label("Click empty image area to add vertices, drag polygon or vertices to adjust, right-click vertex to remove.").classes("text-xs text-zinc-500")
                    z_stage = ui.element("div").classes("relative w-full bg-zinc-950 rounded-lg overflow-hidden").style("aspect-ratio:16/9;")
                    with z_stage:
                        z_img = ui.element("img").classes("w-full h-full object-contain pointer-events-none").props('alt="Camera zone editor"')
                        z_svg = ui.html(
                            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 562.5" data-zone-svg="1" '
                            'style="position:absolute;inset:0;width:100%;height:100%;"></svg>'
                        ).classes("absolute inset-0")

                    with ui.row().classes("w-full items-end gap-2 flex-wrap"):
                        z_name_in = ui.input("Zone name", value="Inbound 1").classes("w-36")
                        z_type_in = ui.select(ZONE_TYPE_LABELS, value="vehicle_inbound", label="Type").classes("w-48")
                        z_dir_in = ui.select(
                            {"none": "No direction", "east": "→ East (+X)", "west": "← West (-X)", "south": "↓ South (+Y)", "north": "↑ North (-Y)"},
                            value="east",
                            label="Expected dir",
                        ).classes("w-36")

                        def _add_zone() -> None:
                            zlist = list(zone_state["zones"])  # type: ignore[arg-type]
                            zid = f"z{len(zlist) + 1}"
                            zt = str(z_type_in.value or "vehicle_inbound")
                            nm = str(z_name_in.value or zid).strip() or zid
                            ed = _dir_presets.get(str(z_dir_in.value or "none"))
                            zlist.append({
                                "zone_id": zid,
                                "name": nm,
                                "zone_type": zt,
                                "points": [[0.2, 0.3], [0.45, 0.3], [0.45, 0.65], [0.2, 0.65]],
                                "expected_direction": list(ed) if ed else None,
                            })
                            zone_state["zones"] = zlist
                            zone_state["active"] = len(zlist) - 1
                            ui.run_javascript(f"window.meshZoneEditor?.sync({_json.dumps(zlist)}, {zone_state['active']})")

                        def _del_zone() -> None:
                            zlist = list(zone_state["zones"])  # type: ignore[arg-type]
                            idx = int(zone_state["active"])  # type: ignore[arg-type]
                            if 0 <= idx < len(zlist):
                                zlist.pop(idx)
                                zone_state["zones"] = zlist
                                zone_state["active"] = len(zlist) - 1
                                ui.run_javascript(f"window.meshZoneEditor?.sync({_json.dumps(zlist)}, {zone_state['active']})")

                        def _save_zones() -> None:
                            cid = str(zone_state["cid"])
                            parsed = []
                            for raw_z in list(zone_state["zones"]):  # type: ignore[arg-type]
                                obj = CameraZone.from_dict(raw_z)
                                if obj is not None:
                                    parsed.append(obj)
                            cam_mgr.update_zones(cid, tuple(parsed))
                            svc.save_persisted()
                            zone_dialog.close()
                            notify(f"Saved {len(parsed)} zones for {cid}", "positive")
                            _refresh_cams()

                        action_button("Add Zone", on_click=_add_zone, icon="add", color="primary").props("dense size=sm")
                        action_button("Delete Selected", on_click=_del_zone, icon="delete", color="negative").props("dense size=sm")
                        action_button("Save Zones", on_click=_save_zones, icon="save", color="positive").props("dense size=sm")
                        ui.button("Close", on_click=zone_dialog.close).props("flat dense size=sm")

                def _on_zones_change(e: object) -> None:
                    args = getattr(e, "args", None)
                    if isinstance(args, dict) and isinstance(args.get("zones"), list):
                        zone_state["zones"] = args["zones"]

                def _on_zone_select(e: object) -> None:
                    args = getattr(e, "args", None)
                    if isinstance(args, dict) and isinstance(args.get("index"), int):
                        zone_state["active"] = args["index"]

                z_stage.on("zones-change", _on_zones_change, js_handler="(e) => emit(e.detail)")
                z_stage.on("zone-select", _on_zone_select, js_handler="(e) => emit(e.detail)")

                def _open_zone_editor(cid: str) -> None:
                    worker = cam_mgr.get_camera(cid)
                    if worker is None:
                        return
                    zlist = [z.to_dict() for z in worker.config.zones]
                    zone_state["cid"] = cid
                    zone_state["zones"] = zlist
                    zone_state["active"] = 0 if zlist else -1
                    z_title.set_text(f"Camera Zones — {cid} ({worker.config.junction_id} {worker.config.position})")
                    z_stage.props(f'data-zone-editor="{cid}"')
                    pkt = worker.latest_frame()
                    z_img.props(f'src="/mesh-camera/{cid}.jpg?seq={pkt.seq}"' if pkt is not None else 'src=""')
                    zone_dialog.open()
                    ui.run_javascript(
                        "setTimeout(() => window.meshZoneEditor?.init("
                        + _json.dumps({"cameraId": cid, "zones": zlist, "colors": ZONE_TYPE_COLORS})
                        + "), 60)"
                    )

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
                            cam_h, ai_h = w.health_summary()
                            tone = (
                                "positive"
                                if st in ("AI LIVE", "CAMERA LIVE")
                                else ("warning" if st in ("DELAYED", "STALE") else "negative")
                            )
                            cid = w.config.camera_id
                            tmp_txt = " · TEMP WEIGHTS" if w.config.model_is_temporary else ""
                            with ui.row().classes(
                                "w-full items-center justify-between flex-wrap gap-2 border-b border-slate-100 pb-2"
                            ):
                                with ui.column().classes("gap-0"):
                                    ui.label(
                                        f"{cid} · {w.config.junction_id} {w.config.position} · "
                                        f"{w.config.model_profile}{tmp_txt} · {len(w.config.zones)} zones"
                                    ).classes("text-sm font-medium text-slate-800")
                                    ui.label(
                                        f"{w.config.stream_url} · Cam: {cam_h} · AI: {ai_h} · {detail}"
                                    ).classes("text-xs text-slate-500")
                                with ui.row().classes("items-center gap-1"):
                                    status_badge(st, tone=tone)
                                    action_button(
                                        "Zones",
                                        on_click=lambda c=cid: _open_zone_editor(c),
                                        icon="polyline",
                                        color="info",
                                    ).props("dense size=sm")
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
            with section_card("J01 Simulation Mode (TM01-R1 · J02–J07 unchanged)"):
                with ui.row().classes("w-full items-center gap-3 flex-wrap"):
                    j01_mode_sel = ui.select(
                        options={
                            "standard": "Standard Simulation",
                            "algorithm_testing": "Algorithm Testing (Simulated Camera Boxes)",
                        },
                        value=svc.j01_sim_mode,
                        label="J01 Mode",
                    ).classes("w-72")
                    j01_mode_badge = status_badge(
                        "Algorithm Testing" if svc.j01_sim_mode == "algorithm_testing" else "Standard",
                        tone="warning" if svc.j01_sim_mode == "algorithm_testing" else "positive",
                    )

                def _on_j01_mode(e) -> None:
                    chosen = svc.update_j01_sim_mode(str(e.value))
                    is_alg = chosen == "algorithm_testing"
                    j01_mode_badge.set_text("Algorithm Testing" if is_alg else "Standard")
                    j01_mode_badge.props(f'color="{"warning" if is_alg else "positive"}"')
                    notify(
                        "J01 switched to Algorithm Testing (anonymous camera boxes → shared tracker/zones)"
                        if is_alg
                        else "J01 switched to Standard Simulation",
                        "info",
                    )

                j01_mode_sel.on_value_change(_on_j01_mode)
                ui.label(
                    "Algorithm Testing feeds occlusion-filtered simulated camera bounding boxes (no privileged IDs/positions/speeds) "
                    "into the shared CH03–CH08 tracker and zone pipeline. Adaptive timing logic is unavailable; fixed-time V1 remains active (virtual only)."
                ).classes("text-xs text-zinc-500 pt-1")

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
