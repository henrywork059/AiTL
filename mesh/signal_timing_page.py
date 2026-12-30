"""NT-I05-R1 Interactive Signal Timing editor (9th Settings tab).

Isolated Preview mode reuses core.signals.FixedTimeStateMachine without sending
commands to any live simulation world. Live mode reflects the selected junction's
authoritative signal_state. Validated edits queue atomically for the next cycle
boundary and persist only after activation.
"""

from __future__ import annotations

from typing import Any

from nicegui import ui

from core.signals import (
    DEFAULT_TIMING,
    FixedTimeStateMachine,
    PED_FLASH_HZ,
    STAGE_SPECS,
    STARTUP_CLEARANCE_S,
    SignalTimingConfig,
    signal_aspects,
    validate_timing_config,
)
from mesh.controls import action_button, notify, section_card, status_badge
from mesh.obs_provider import phase_label
from mesh.sim_backend import get_simulation_services


def _crossing_svg(phase: str, elapsed_in_stage_s: float) -> str:
    """Lightweight animated SVG crossing synced to shared signal_aspects()."""
    asp = signal_aspects(phase, elapsed_in_stage_s=elapsed_in_stage_s, live=True)
    vr = "#ef4444" if asp["vehicle_red"] else "#3f3f46"
    va = "#f59e0b" if asp["vehicle_amber"] else "#3f3f46"
    vg = "#22c55e" if asp["vehicle_green"] else "#3f3f46"
    pr = "#ef4444" if asp["ped_red"] else "#3f3f46"
    pg = "#22c55e" if asp["ped_green"] else "#3f3f46"

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 150" '
        'style="width:100%;max-width:460px;height:auto;display:block;border-radius:10px;background:#f4f4f5;border:1px solid #e4e4e7;">'
        # Roadway & zebra crossing
        '<rect x="0" y="42" width="360" height="66" fill="#3f3f46"/>'
        '<line x1="0" y1="75" x2="145" y2="75" stroke="#fafafa" stroke-width="2" stroke-dasharray="12 10"/>'
        '<line x1="215" y1="75" x2="360" y2="75" stroke="#fafafa" stroke-width="2" stroke-dasharray="12 10"/>'
        '<rect x="155" y="46" width="50" height="6" fill="#e4e4e7"/>'
        '<rect x="155" y="58" width="50" height="6" fill="#e4e4e7"/>'
        '<rect x="155" y="70" width="50" height="6" fill="#e4e4e7"/>'
        '<rect x="155" y="82" width="50" height="6" fill="#e4e4e7"/>'
        '<rect x="155" y="94" width="50" height="6" fill="#e4e4e7"/>'
        # Stop lines
        '<rect x="136" y="44" width="4" height="29" fill="#fafafa"/>'
        '<rect x="220" y="77" width="4" height="29" fill="#fafafa"/>'
        # Synchronized Vehicle Signals (V01)
        '<g transform="translate(22,12)">'
        '<rect x="0" y="0" width="66" height="24" rx="5" fill="#18181b"/>'
        f'<circle cx="14" cy="12" r="6" fill="{vr}"/>'
        f'<circle cx="33" cy="12" r="6" fill="{va}"/>'
        f'<circle cx="52" cy="12" r="6" fill="{vg}"/>'
        '<text x="74" y="16" font-size="10" font-weight="600" fill="#27272a">V01</text>'
        '</g>'
        '<g transform="translate(252,114)">'
        '<rect x="0" y="0" width="66" height="24" rx="5" fill="#18181b"/>'
        f'<circle cx="14" cy="12" r="6" fill="{vr}"/>'
        f'<circle cx="33" cy="12" r="6" fill="{va}"/>'
        f'<circle cx="52" cy="12" r="6" fill="{vg}"/>'
        '<text x="74" y="16" font-size="10" font-weight="600" fill="#27272a">V01</text>'
        '</g>'
        # Synchronized Pedestrian Signals (P01)
        '<g transform="translate(154,12)">'
        '<rect x="0" y="0" width="52" height="24" rx="5" fill="#18181b"/>'
        f'<circle cx="16" cy="12" r="6" fill="{pr}"/>'
        f'<circle cx="36" cy="12" r="6" fill="{pg}"/>'
        '<text x="58" y="16" font-size="10" font-weight="600" fill="#27272a">P01</text>'
        '</g>'
        '<g transform="translate(154,114)">'
        '<rect x="0" y="0" width="52" height="24" rx="5" fill="#18181b"/>'
        f'<circle cx="16" cy="12" r="6" fill="{pr}"/>'
        f'<circle cx="36" cy="12" r="6" fill="{pg}"/>'
        '<text x="58" y="16" font-size="10" font-weight="600" fill="#27272a">P01</text>'
        '</g>'
        '</svg>'
    )


def _timeline_svg(config: SignalTimingConfig, active_stage: int, selected_stage: int) -> str:
    """Dual vehicle/pedestrian 7-stage proportional timeline SVG."""
    total = max(1.0, config.cycle_duration)
    w = 560.0
    x = 0.0
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 72" '
        'style="width:100%;height:auto;display:block;">'
        '<text x="0" y="12" font-size="10" fill="#52525b">Vehicle</text>'
        '<text x="0" y="48" font-size="10" fill="#52525b">Pedestrian</text>'
    ]
    veh_colors = {
        "red_amber": "#f97316",
        "green": "#16a34a",
        "amber": "#f59e0b",
        "red": "#dc2626",
    }
    ped_colors = {
        "green": "#16a34a",
        "flashing_green": "#22c55e",
        "red": "#dc2626",
    }
    for spec, dur in zip(STAGE_SPECS, config.durations):
        seg_w = max(8.0, (dur / total) * w)
        stroke = "#ea580c" if spec.index == selected_stage else ("#18181b" if spec.index == active_stage else "#ffffff")
        sw = 2.0 if spec.index in (selected_stage, active_stage) else 1.0
        parts.append(
            f'<rect x="{x:.1f}" y="16" width="{seg_w:.1f}" height="18" rx="2" '
            f'fill="{veh_colors[spec.vehicle_aspect]}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        dash = ' stroke-dasharray="3 2"' if spec.ped_aspect == "flashing_green" else ""
        parts.append(
            f'<rect x="{x:.1f}" y="52" width="{seg_w:.1f}" height="18" rx="2" '
            f'fill="{ped_colors[spec.ped_aspect]}" stroke="{stroke}" stroke-width="{sw}"{dash}/>'
        )
        if seg_w >= 26:
            parts.append(
                f'<text x="{x + seg_w / 2:.1f}" y="29" text-anchor="middle" font-size="9" '
                f'font-weight="600" fill="#fff">S{spec.index}</text>'
            )
        x += seg_w
    parts.append("</svg>")
    return "".join(parts)


def render_signal_timing_tab() -> None:
    """Render the NT-I05-R1 Signal Timing tab inside /settings."""
    services = get_simulation_services()
    j_ids = list(services.keys())

    state: dict[str, Any] = {
        "jid": j_ids[0],
        "mode": "live",  # "live" | "preview"
        "selected_stage": 1,
        "draft": SignalTimingConfig.from_dict(services[j_ids[0]].signal_state()["active_timing"]),
        "preview_playing": False,
        "preview_speed": 1.0,
        "last_key": None,
        "last_svg_key": None,
        "last_tl_key": None,
    }
    g0 = services[j_ids[0]].geometry
    preview_sm = FixedTimeStateMachine(
        timing=state["draft"],
        crossing_distance_m=g0.carriageway_width,
        walking_speed_mps=g0.pedestrian_speed_mps,
    )

    def _active_service():
        return services[state["jid"]]

    def _geom_limits():
        g = _active_service().geometry
        return g.carriageway_width, g.pedestrian_speed_mps

    def _load_junction_draft(jid: str) -> None:
        state["jid"] = jid
        sig = services[jid].signal_state()
        active_cfg = SignalTimingConfig.from_dict(sig["active_timing"])
        state["draft"] = active_cfg
        dist, spd = _geom_limits()
        preview_sm.manual_reset(active_cfg, crossing_distance_m=dist, walking_speed_mps=spd)
        state["last_key"] = state["last_svg_key"] = state["last_tl_key"] = None
        _sync_stage_input()
        _refresh(force=True)

    with section_card("Signal Timing Editor (Fixed-Time V1 · NT01–NT12)"):
        with ui.row().classes("w-full items-center justify-between flex-wrap gap-2"):
            with ui.row().classes("items-center gap-3 flex-wrap"):
                j_select = ui.select(j_ids, value=state["jid"], label="Intersection").classes("w-28")
                mode_toggle = ui.toggle(
                    {"live": "Live", "preview": "Preview (Isolated)"},
                    value=state["mode"],
                )
            status_chip = status_badge("Active", tone="positive")

        svg_view = ui.html(_crossing_svg("startup_all_red", 0.0)).classes("w-full py-1")
        phase_line = ui.label("—").classes("text-sm font-semibold text-zinc-900 tabular-nums")
        progress_bar = ui.linear_progress(value=0.0, show_value=False).classes("w-full")

        # Isolated preview controls (NT-I05.07)
        with ui.row().classes("w-full items-center gap-2 flex-wrap pt-1") as preview_controls:
            def _toggle_play() -> None:
                state["preview_playing"] = not state["preview_playing"]
                play_btn.set_text("Pause" if state["preview_playing"] else "Play")

            def _reset_preview() -> None:
                dist, spd = _geom_limits()
                preview_sm.manual_reset(state["draft"], crossing_distance_m=dist, walking_speed_mps=spd)
                state["last_svg_key"] = None
                _refresh(force=True)

            play_btn = action_button("Play", on_click=_toggle_play, icon="play_arrow", color="primary").props("dense size=sm")
            action_button("Reset Preview", on_click=_reset_preview, icon="restart_alt", color="secondary").props("dense size=sm")
            speed_sel = ui.select({1.0: "1×", 2.0: "2×", 4.0: "4×"}, value=1.0, label="Speed").classes("w-24")
            speed_sel.on_value_change(lambda e: state.__setitem__("preview_speed", float(e.value or 1.0)))
        preview_controls.set_visibility(False)

    with section_card("7-Stage Timeline & Editor"):
        tl_view = ui.html("").classes("w-full")
        with ui.row().classes("w-full gap-1 flex-wrap pt-1"):
            stage_btns: dict[int, Any] = {}
            for spec in STAGE_SPECS:
                btn = ui.button(
                    f"S{spec.index}",
                    on_click=lambda s=spec.index: _select_stage(s),
                ).props("dense size=sm flat")
                stage_btns[spec.index] = btn

        stage_desc = ui.label("").classes("text-xs text-zinc-600 pt-1")
        with ui.row().classes("w-full items-end gap-3 flex-wrap"):
            dur_input = ui.number("Stage duration (s)", value=2.0, step=1.0).classes("w-40")
            range_lbl = ui.label("").classes("text-xs text-zinc-500 pb-2")
        fixed_lbl = ui.label(
            f"Fixed constants: Startup all-red clearance = {STARTUP_CLEARANCE_S:.0f} s · "
            f"Pedestrian flashing = {PED_FLASH_HZ:.0f} Hz (50% duty)."
        ).classes("text-xs text-zinc-500")
        _ = fixed_lbl

        summary_lbl = ui.label("").classes("text-xs text-zinc-700 tabular-nums pt-1")
        pending_lbl = ui.label("").classes("text-xs text-amber-700 font-medium")
        error_box = ui.label("").classes("text-xs text-red-700")

        with ui.row().classes("w-full items-center gap-2 pt-2 flex-wrap"):
            action_button("Apply", on_click=lambda: _apply_draft(), icon="check", color="primary")
            action_button("Cancel", on_click=lambda: _cancel_draft(), icon="undo", color="secondary")
            action_button("Restore defaults", on_click=lambda: _restore_defaults(), icon="settings_backup_restore", color="warning")

    def _select_stage(idx: int) -> None:
        state["selected_stage"] = idx
        _sync_stage_input()
        state["last_tl_key"] = None
        _refresh(force=True)

    def _sync_stage_input() -> None:
        idx = state["selected_stage"]
        spec = STAGE_SPECS[idx - 1]
        dur_input.set_value(state["draft"].durations[idx - 1])
        stage_desc.set_text(f"Stage {spec.index} — {spec.label}: {spec.description}")
        range_lbl.set_text(f"Allowed range: {spec.min_s:.0f}–{spec.max_s:.0f} s")

    def _on_dur_change(e: Any) -> None:
        try:
            val = float(e.value)
        except (TypeError, ValueError):
            return
        state["draft"] = state["draft"].with_stage(state["selected_stage"], val)
        state["last_tl_key"] = None
        _validate_and_summarize()

    dur_input.on_value_change(_on_dur_change)

    def _validate_and_summarize() -> tuple[bool, list[str]]:
        dist, spd = _geom_limits()
        draft: SignalTimingConfig = state["draft"]
        ok, errs = validate_timing_config(draft, crossing_distance_m=dist, walking_speed_mps=spd)
        sig = _active_service().signal_state()
        active_cfg = SignalTimingConfig.from_dict(sig["active_timing"])
        summary_lbl.set_text(
            f"Active cycle: {active_cfg.cycle_duration:.1f} s  |  "
            f"Draft cycle: {draft.cycle_duration:.1f} s "
            f"(Veh green {draft.vehicle_green_ratio * 100:.0f}%, Ped walk {draft.ped_green_ratio * 100:.0f}%)"
        )
        if errs:
            error_box.set_text(" · ".join(errs))
            error_box.set_visibility(True)
        else:
            error_box.set_text("")
            error_box.set_visibility(False)
        if sig.get("has_pending") and isinstance(sig.get("pending_timing"), dict):
            pend = SignalTimingConfig.from_dict(sig["pending_timing"])
            cyc_rem = max(0.0, float(sig.get("cycle_duration_s", 0.0)) - float(sig.get("cycle_elapsed_s", 0.0)))
            pending_lbl.set_text(f"Pending ({pend.cycle_duration:.1f} s cycle) activates in ~{cyc_rem:.1f} s at next cycle boundary.")
            pending_lbl.set_visibility(True)
        else:
            pending_lbl.set_text("")
            pending_lbl.set_visibility(False)
        return ok, errs

    def _apply_draft() -> None:
        ok, errs = _validate_and_summarize()
        if not ok:
            notify("Cannot apply invalid timing configuration", "negative")
            return
        queued, q_errs = _active_service().queue_timing(state["draft"])
        if not queued:
            error_box.set_text(" · ".join(q_errs))
            error_box.set_visibility(True)
            notify("Timing rejected by controller validation", "negative")
            return
        notify(f"Queued timing for {state['jid']} (activates at next cycle boundary)", "positive")
        _refresh(force=True)

    def _cancel_draft() -> None:
        sig = _active_service().signal_state()
        state["draft"] = SignalTimingConfig.from_dict(sig["active_timing"])
        _sync_stage_input()
        state["last_tl_key"] = None
        _refresh(force=True)
        notify("Discarded unapplied draft changes", "info")

    def _restore_defaults() -> None:
        state["draft"] = DEFAULT_TIMING
        _sync_stage_input()
        state["last_tl_key"] = None
        _refresh(force=True)
        notify("Loaded default 30 s timings into draft (click Apply to queue)", "info")

    def _on_mode_change(e: Any) -> None:
        state["mode"] = str(e.value)
        is_preview = state["mode"] == "preview"
        preview_controls.set_visibility(is_preview)
        if not is_preview:
            state["preview_playing"] = False
            play_btn.set_text("Play")
        state["last_svg_key"] = state["last_tl_key"] = None
        _refresh(force=True)

    mode_toggle.on_value_change(_on_mode_change)
    j_select.on_value_change(lambda e: _load_junction_draft(str(e.value)))

    def _refresh(force: bool = False) -> None:
        is_preview = state["mode"] == "preview"
        if is_preview and state["preview_playing"]:
            preview_sm.advance(0.2 * state["preview_speed"])

        if is_preview:
            sig = preview_sm.state_dict()
            phase = str(sig["phase"])
            status_chip.set_text("Preview")
            status_chip.props("color=info")
            tl_cfg = state["draft"]
        else:
            sig = _active_service().signal_state()
            phase = str(sig.get("effective_phase", sig["phase"]))
            if sig.get("fault_lockout"):
                status_chip.set_text("Fault Lockout")
                status_chip.props("color=negative")
            elif sig.get("has_pending"):
                status_chip.set_text("Pending")
                status_chip.props("color=warning")
            else:
                status_chip.set_text("Live")
                status_chip.props("color=positive")
            tl_cfg = SignalTimingConfig.from_dict(sig["active_timing"])

        elapsed = float(sig.get("stage_elapsed_s", 0.0))
        asp = sig.get("aspects", {})
        svg_key = (phase, bool(asp.get("ped_lit", False)))
        if force or state["last_svg_key"] != svg_key:
            svg_view.set_content(_crossing_svg(phase, elapsed))
            state["last_svg_key"] = svg_key

        stage_idx = int(sig.get("stage_index", 0))
        rem = float(sig.get("remaining_s", 0.0))
        prog = float(sig.get("cycle_progress", 0.0))
        cyc = float(sig.get("cycle_duration_s", tl_cfg.cycle_duration))
        phase_line.set_text(f"{state['jid']} · {phase_label(phase)} · Stage {stage_idx}/7 · {rem:.1f} s remaining · Cycle {cyc:.1f} s")
        progress_bar.set_value(prog)

        tl_key = (tl_cfg.durations, stage_idx, state["selected_stage"])
        if force or state["last_tl_key"] != tl_key:
            tl_view.set_content(_timeline_svg(tl_cfg, stage_idx, state["selected_stage"]))
            state["last_tl_key"] = tl_key

        _validate_and_summarize()

    _sync_stage_input()
    _refresh(force=True)
    timer = ui.timer(0.2, _refresh)
    ui.context.client.on_disconnect(lambda: timer.cancel())
