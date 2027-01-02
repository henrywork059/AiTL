"""Homepage isometric miniature city overview with J01–J07, interactive zoom/pan, 3D, and JM01–JM04-R1 dashboard."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from nicegui import ui

from core.signals import DEFAULT_TIMING, SignalTimingConfig, signal_aspects, upcoming_stages
from mesh.city_config import DEFAULT_CITY_LAYOUT, build_city_svg, build_traffic_items
from mesh.controller import get_controller_service
from mesh.controls import DisplayUpdates, status_badge
from mesh.contracts import EntityState, ObservationSnapshot, is_fresh, monotonic_now
from mesh.obs_provider import ObservationSummary, phase_label, presentation_provider, read_presentation_snapshot, source_label, summarize_observation
from mesh.signal_timing_page import compact_timeline_svg, timeline_svg
from mesh.sim_page import DEFAULT_CAMERA_POSITION, _build_signals, _build_static_road, build_detection_items, md01_camera_specs, reset_scene_camera, sync_scene_entities


_MAP_GESTURES = Path(__file__).with_name("city_gestures.js").read_text(encoding="utf-8")
_CAMERA_PREVIEW_JS = Path(__file__).with_name("camera_preview.js").read_text(encoding="utf-8")


def _mini_signal_svg(phase: str, live: bool, *, elapsed_in_stage_s: float = 0.0) -> str:
    """Ultra-compact horizontal V01 (R/A/G) + P01 (R/G) signal pill for JM03-R2 rows."""
    off_r, off_a, off_g = "#421d22", "#4c3519", "#163d2e"
    asp = signal_aspects(phase, elapsed_in_stage_s=elapsed_in_stage_s, live=live)
    vr = "#ef4444" if (live and asp["vehicle_red"]) else off_r
    va = "#f59e0b" if (live and asp["vehicle_amber"]) else off_a
    vg = "#22c55e" if (live and asp["vehicle_green"]) else off_g
    pr = "#ef4444" if (live and asp["ped_red"]) else off_r
    pg = "#22c55e" if (live and asp["ped_green"]) else off_g
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="56" height="14" viewBox="0 0 56 14" style="display:block;flex-shrink:0;" aria-label="Vehicle and pedestrian signals">'
        '<rect x="0.5" y="1" width="32" height="12" rx="3" fill="#18181b"/>'
        f'<circle cx="7" cy="7" r="3.4" fill="{vr}"/>'
        f'<circle cx="16.5" cy="7" r="3.4" fill="{va}"/>'
        f'<circle cx="26" cy="7" r="3.4" fill="{vg}"/>'
        '<rect x="35.5" y="1" width="20" height="12" rx="3" fill="#18181b"/>'
        f'<circle cx="41.5" cy="7" r="3.4" fill="{pr}"/>'
        f'<circle cx="49.5" cy="7" r="3.4" fill="{pg}"/>'
        '</svg>'
    )


def _decision_and_safety(
    summary: ObservationSummary,
    sig: dict[str, object],
) -> tuple[str, str, str, str]:
    """Return (short_decision, basis_text, safety_label, safety_tone) from authoritative state."""
    if not summary.live:
        return ("No live data", f"Observation {summary.validity}; live timing unavailable", "Unavailable", "negative" if summary.validity in ("unavailable", "invalid") else "warning")
    phase = str(sig.get("effective_phase", summary.phase))
    stage_idx = int(sig.get("stage_index", 0)) if isinstance(sig.get("stage_index"), (int, float)) else 0
    if sig.get("fault_lockout"):
        reason = str(sig.get("fault_reason") or "all-red hold")
        return ("Fault lockout", f"Critical fault: {reason}. Manual reset required.", "Lockout", "negative")
    if sig.get("startup_active") or phase == "startup_all_red":
        return ("Startup clear", "Mandatory 3.0 s startup all-red clearance before Stage 1.", "Startup hold", "warning")
    if phase == "all_red_occupancy":
        return ("Safety hold", "Occupancy interlock active — crossing occupied.", "Occupancy hold", "warning")
    if phase == "pedestrian_flashing_green":
        return ("Ped flashing", f"Fixed-time Stage {stage_idx}/7 · 2 Hz clearance, no new ped entry.", "Normal", "positive")
    if phase == "vehicle_red_amber":
        return ("Red + Amber", f"Fixed-time Stage {stage_idx}/7 · prepare only, no vehicle entry.", "Normal", "positive")
    return (phase_label(phase), f"Fixed-time Stage {stage_idx}/7 (V01/P01 synchronized).", "Normal", "positive")


def _parse_timing(raw: object) -> SignalTimingConfig:
    if isinstance(raw, dict):
        try:
            return SignalTimingConfig.from_dict(raw)
        except Exception:
            return DEFAULT_TIMING
    return DEFAULT_TIMING


def _health_from_validity(validity: str, ctrl_status: str) -> tuple[str, str]:
    """Return (label, tone) for junction health using colors distinct from signal phase."""
    if validity in ("unavailable", "invalid"):
        return ("Offline", "negative")
    if validity == "stale":
        return ("Stale", "warning")
    if ctrl_status.startswith("fallback") or ctrl_status.startswith("rejected"):
        return ("Degraded", "warning")
    return ("Healthy", "positive")


def _signal_svg(phase: str, live: bool, *, elapsed_in_stage_s: float = 0.0) -> str:
    """Compact side-by-side vehicle (R/A/G) and pedestrian (stand/walk) SVG signals.

    Reuses core.signals.signal_aspects() so Home cards match 3D and Timing preview
    for red+amber and 2 Hz flashing green. Non-live observations dim all lenses.
    """
    from core.signals import signal_aspects

    off_r, off_a, off_g = "#421d22", "#4c3519", "#163d2e"
    asp = signal_aspects(phase, elapsed_in_stage_s=elapsed_in_stage_s, live=live)
    if live:
        vr = "#ef4444" if asp["vehicle_red"] else off_r
        va = "#f59e0b" if asp["vehicle_amber"] else off_a
        vg = "#22c55e" if asp["vehicle_green"] else off_g
        pr = "#ef4444" if asp["ped_red"] else off_r
        pg = "#22c55e" if asp["ped_green"] else off_g
        if phase == "vehicle_green":
            v_txt = "GO"
        elif phase == "vehicle_red_amber":
            v_txt = "READY"
        elif phase == "vehicle_amber":
            v_txt = "WAIT"
        else:
            v_txt = "STOP"
        if phase == "walk":
            p_txt = "WALK"
        elif phase in ("pedestrian_flashing_green", "pedestrian_clearance"):
            p_txt = "CLEAR"
        else:
            p_txt = "STOP"
    else:
        vr, va, vg, pr, pg = off_r, off_a, off_g, off_r, off_g
        v_txt, p_txt = "—", "—"

    return (
        '<div style="display:flex;align-items:center;gap:10px;padding:4px 0;">'
        '<div style="display:flex;align-items:center;gap:6px;" aria-label="Vehicle signal">'
        '<svg width="26" height="58" viewBox="0 0 26 58" style="flex-shrink:0;">'
        '<rect x="1" y="1" width="24" height="56" rx="5" fill="#1e293b" stroke="#334155" stroke-width="1"/>'
        f'<circle cx="13" cy="12" r="6.5" fill="{vr}"/>'
        f'<circle cx="13" cy="29" r="6.5" fill="{va}"/>'
        f'<circle cx="13" cy="46" r="6.5" fill="{vg}"/>'
        '</svg>'
        f'<span style="font-size:11px;font-weight:600;color:#334155;">Veh<br/>{v_txt}</span>'
        '</div>'
        '<div style="display:flex;align-items:center;gap:6px;" aria-label="Pedestrian signal">'
        '<svg width="26" height="44" viewBox="0 0 26 44" style="flex-shrink:0;">'
        '<rect x="1" y="1" width="24" height="42" rx="5" fill="#1e293b" stroke="#334155" stroke-width="1"/>'
        # Standing figure (red)
        f'<circle cx="13" cy="8.5" r="2.1" fill="{pr}"/>'
        f'<path d="M13 11 L13 16.5 M10 13.5 L16 13.5 M13 16.5 L10.5 21 M13 16.5 L15.5 21" stroke="{pr}" stroke-width="1.6" stroke-linecap="round" fill="none"/>'
        # Walking figure (green/amber)
        f'<circle cx="13" cy="27.5" r="2.1" fill="{pg}"/>'
        f'<path d="M13 30 L12 35 M10 32.5 L16 32 M12 35 L9.5 39.5 M12 35 L15.5 39" stroke="{pg}" stroke-width="1.6" stroke-linecap="round" fill="none"/>'
        '</svg>'
        f'<span style="font-size:11px;font-weight:600;color:#334155;">Ped<br/>{p_txt}</span>'
        '</div>'
        '</div>'
    )


def render_home_page() -> None:
    """Render the / immersive city overview workspace for all operational junctions."""
    layout = DEFAULT_CITY_LAYOUT
    junctions = {j.junction_id: j for j in layout.junctions if j.operational}
    providers = {jid: presentation_provider(jid) for jid in junctions}
    requested = ui.context.client.request.query_params.get("junction")
    ctrl = get_controller_service()
    display = DisplayUpdates()

    state: dict[str, Any] = {
        "page_visible": True,
        "selected_id": requested if requested in junctions else next(iter(junctions)),
        "expanded_id": None,
        "active_3d_id": None,
        "scene": None,
        "veh_lamps": [],
        "ped_lamps": [],
        "entity_nodes": {},
        "render_timer": None,
        "scene_frame": None,
        "scene_source": None,
    }

    # Cache only UI reads, never controller observations. Source changes invalidate cached frames.
    frames: dict[str, tuple[Any, float, ObservationSnapshot | None]] = {}
    map_frames: dict[str, tuple[tuple[EntityState, ...] | None, str]] = {}
    map_items: dict[str, dict[str, str]] = {}
    map_sources: dict[str, tuple[Any, ...] | None] = {}
    map_updates: list[tuple[str, dict[str, str | None] | None, str, bool]] = []

    def _flush_map() -> None:
        if map_updates:
            ui.run_javascript(
                "document.querySelector('[data-mesh-svg-wrapper]')?.meshUpdateTraffic?.("
                + json.dumps(map_updates) + ")"
            )
            map_updates.clear()

    def _read_frame(jid: str, interval: float) -> ObservationSnapshot | None:
        provider = providers[jid]
        key = (provider.mode, provider.endpoint)
        now = monotonic_now()
        cached = frames.get(jid)
        if cached is not None and cached[0] == key and now - cached[1] < interval:
            return cached[2]
        snap = read_presentation_snapshot(provider, jid)
        frames[jid] = (key, monotonic_now(), snap)
        return snap

    # Critical warning banner (always accessible irrespective of selection)
    warning_bar = ui.row().classes(
        "w-full items-center gap-2 px-3 py-2 rounded border border-amber-300 bg-amber-50 text-amber-900 text-sm"
    )
    warning_bar.set_visibility(False)
    with warning_bar:
        ui.icon("warning").classes("text-amber-700")
        warning_label = ui.label("")

    # Immersive city viewport container
    with ui.element("div").classes(
        "relative w-full overflow-hidden rounded-2xl border border-slate-200"
    ).style("height: max(550px, calc(100dvh - 110px)); background: radial-gradient(ellipse at 40% 45%, #fff, #dbe7ee)").props('data-mesh-city-viewport="1"') as viewport:
        # Static isometric SVG city layer (with built-in view-dependent occlusion)
        svg_wrapper = ui.element("div").classes(
            "absolute inset-0 flex items-center justify-center origin-center touch-none cursor-grab active:cursor-grabbing"
        ).props('data-mesh-svg-wrapper="1"')
        ui.add_css("""
            [data-mesh-svg-wrapper] {padding-right: 22.75rem;}
            .mesh-cards {top: .75rem; right: .75rem; width: 21.5rem; max-height: calc(100% - 1.5rem);
                         display: flex; flex-direction: column; gap: .25rem; overflow-y: auto;}
            .mesh-row-card {flex: 0 0 auto; padding: .36rem .52rem; gap: .18rem; justify-content: flex-start;
                            border-radius: .375rem !important; box-shadow: none !important;}
            .mesh-row-card.mesh-card-focused {padding: .6rem .7rem; gap: .38rem;}
            .mesh-cam-card {top: 3.75rem; left: .75rem; width: 16rem; max-height: calc(100% - 4.75rem);
                            border-radius: .375rem !important; box-shadow: none !important;}
            .mesh-cam-slot {cursor: pointer; border-radius: .25rem; overflow: hidden;}
            .mesh-cam-canvas {width: 100%; aspect-ratio: 16 / 9; display: block; border-radius: .25rem; background: #0f172a;}
            .mesh-cam-close {display: none;}
            .mesh-cam-card.mesh-cam-card-expanded {
                position: fixed !important; inset: 0 !important; width: 100vw !important; height: 100vh !important;
                max-height: none !important; z-index: 9500 !important; border-radius: 0 !important;
                border: none !important; background: rgba(9, 9, 11, 0.90) !important;
                backdrop-filter: none !important; -webkit-backdrop-filter: none !important;
                display: flex !important; align-items: center; justify-content: center; padding: 2.5rem 2rem;
                overflow: hidden !important;
            }
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-header,
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-footer,
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-slot-col:not(.mesh-cam-slot-active) {
                display: none !important;
            }
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-slot-active {
                width: min(92vw, 1120px) !important; max-width: 1120px; gap: .5rem;
            }
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-slot-active .mesh-cam-label,
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-slot-active .mesh-cam-header-row {
                color: #f4f4f5 !important;
            }
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-slot-active .mesh-cam-slot {
                cursor: default; box-shadow: 0 24px 60px rgba(0, 0, 0, .65); border-radius: .5rem;
            }
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-slot-active .mesh-cam-inner {
                width: 100%; aspect-ratio: 16 / 9; max-height: 82vh; background: #0f172a;
            }
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-slot-active .mesh-cam-canvas {
                width: 100%; height: 100%; object-fit: contain;
            }
            .mesh-cam-card.mesh-cam-card-expanded .mesh-cam-slot-active .mesh-cam-close {
                display: inline-flex !important;
            }
            @media (max-width: 850px) {
                [data-mesh-svg-wrapper] {padding: 2rem 0 13rem;}
                .mesh-cards {top: auto; bottom: .5rem; right: .5rem; left: .5rem;
                             width: auto; max-height: 14rem; overflow-y: auto; flex-wrap: nowrap;}
                .mesh-row-card {flex: 0 0 auto; padding: .35rem .5rem;}
                .mesh-cam-card {top: 3.5rem; left: .5rem; width: 11.5rem; max-height: calc(100% - 18.5rem);}
            }
        """)
        with svg_wrapper:
            ui.html(build_city_svg(layout)).classes("w-full h-full pointer-events-none")

        # On-demand 3D scene layer
        scene_layer = ui.element("div").classes("absolute inset-0 bg-slate-200 touch-none").props('data-mesh-live-scene="1"')
        scene_layer.set_visibility(False)
        with scene_layer:
            scene_container = ui.column().classes("w-full h-full")

        with ui.row().classes(
            "absolute top-3 left-3 z-20 items-center gap-1 bg-white/95 backdrop-blur border border-zinc-200 p-1 rounded-lg shadow-sm"
        ):
            def tool(icon: str, label: str, command: str):
                button = ui.button(icon=icon).props(
                    f'flat dense round aria-label="{label}" data-map-action="{command}"'
                )
                button.tooltip(label)
                return button

            zoom_in = tool("add", "Zoom in", "in")
            zoom_out = tool("remove", "Zoom out", "out")
            camera = ui.button(icon="center_focus_strong", on_click=lambda: reset_scene_camera(state["scene"])
                               if state["scene"] is not None else None).props('flat dense round aria-label="Reset camera"')
            camera.tooltip("Reset camera")
            camera.set_visibility(False)
            tool("map", "Reset city view", "reset")
            mode_badge = status_badge("", tone="info")
            mode_badge.set_visibility(False)

        # Left floating card: MD-01 A/B optical camera previews (HP18, DU03 expandable)
        cam_specs = md01_camera_specs()
        cam_card = ui.card().classes(
            "mesh-cam-card absolute z-20 p-2.5 bg-white/95 backdrop-blur border border-slate-200 shadow-md rounded-xl gap-2 overflow-y-auto"
        ).props('data-mesh-cam-card="1"')
        cam_card.set_visibility(False)
        cam_labels: list[Any] = []
        cam_sim_canvases: list[Any] = []
        cam_phys_views: list[Any] = []
        cam_phys_overlays: list[Any] = []
        cam_phys_badges: list[Any] = []
        cam_slot_cols: list[Any] = []
        cam_footer = None

        def _collapse_cameras() -> None:
            ui.run_javascript("window.meshCamExpand?.close()")

        with cam_card:
            ui.label("Cameras · click to expand").classes(
                "mesh-cam-header text-[10px] font-semibold uppercase tracking-wide text-slate-600"
            )
            for idx, spec in enumerate(cam_specs):
                slot_col = ui.column().classes("mesh-cam-slot-col w-full gap-1").props(f'data-cam-col="{idx}"')
                cam_slot_cols.append(slot_col)
                with slot_col:
                    with ui.row().classes("mesh-cam-header-row w-full items-center justify-between gap-1"):
                        lbl = ui.label(spec["label"]).classes("mesh-cam-label text-xs font-semibold text-slate-800")
                        cam_labels.append(lbl)
                        with ui.row().classes("items-center gap-1.5"):
                            p_badge = ui.html(
                                f'<span data-md01-status="{idx}" style="font-size:10px;font-weight:600;color:#fff;'
                                'background:#475569;padding:1px 6px;border-radius:999px;">Waiting</span>'
                            )
                            cam_phys_badges.append(p_badge)
                            ui.button(icon="close").props(
                                f'round dense flat size=sm color="white" aria-label="Close enlarged preview" data-cam-close="{idx}"'
                            ).classes("mesh-cam-close bg-zinc-700/80 hover:bg-zinc-600")
                    slot = ui.element("div").classes("mesh-cam-slot relative w-full").props(f'data-cam-slot="{idx}"')
                    with slot:
                        with ui.element("div").classes("mesh-cam-inner relative w-full"):
                            sim_c = ui.html(
                                f'<canvas data-md01-canvas="{idx}" class="mesh-cam-canvas" aria-label="{spec["label"]} preview"></canvas>'
                            ).classes("w-full h-full")
                            cam_sim_canvases.append(sim_c)
                            phys_img = ui.element("img").classes(
                                "mesh-cam-canvas object-contain bg-slate-950"
                            ).props(f'alt="{spec["label"]} physical feed" data-phys-cam="{idx}"')
                            phys_img.set_visibility(False)
                            cam_phys_views.append(phys_img)
                            phys_ov = ui.html("").classes("absolute inset-0 pointer-events-none")
                            phys_ov.set_visibility(False)
                            cam_phys_overlays.append(phys_ov)
            cam_footer = ui.label("SIM TRACKING · simulated imagery, not AI inference").classes(
                "mesh-cam-footer text-[10px] text-slate-500"
            )
            # TM02.05-B: Zone overlay controls (hidden by default)
            zone_ui: dict[str, Any] = {"show": False, "filter": "all", "opacity": 0.18}
            with ui.row().classes("mesh-cam-footer w-full items-center gap-1.5 flex-wrap pt-1 border-t border-zinc-200"):
                zone_toggle = ui.switch("Zones", value=False).props("dense size=sm").classes("text-[10px]")
                zone_filter_sel = ui.select({"all": "All"}, value="all").props("dense borderless").classes("text-[10px] w-20")
                zone_op_slider = ui.slider(min=0.0, max=0.5, step=0.05, value=0.18).props("dense").classes("w-16")
                zone_toggle.on_value_change(lambda e: zone_ui.__setitem__("show", bool(e.value)))
                zone_filter_sel.on_value_change(lambda e: zone_ui.__setitem__("filter", str(e.value or "all")))
                zone_op_slider.on_value_change(lambda e: zone_ui.__setitem__("opacity", float(e.value or 0.18)))

            # TM02.04-R1: Minimal collapsible Object Debug inspector (collapsed by default, flat V07–V09)
            dbg_state: dict[str, Any] = {"selected": None, "tracks": {}}
            with ui.expansion("Object Debug", value=False).props("dense header-class='px-0 text-[11px] font-medium text-zinc-600'").classes(
                "mesh-cam-footer w-full border-t border-zinc-200 bg-transparent"
            ):
                dbg_select = ui.select({"none": "— None —"}, value="none", label="Track").props("dense borderless").classes("w-full text-[11px]")
                dbg_select.on_value_change(lambda e: dbg_state.__setitem__("selected", None if e.value in (None, "none") else int(e.value)))
                dbg_id_lbl = ui.label("ID / Class: —").classes("text-[10.5px] font-normal text-zinc-700 tabular-nums")
                dbg_mot_lbl = ui.label("Motion: —").classes("text-[10.5px] font-normal text-zinc-700")
                dbg_spd_lbl = ui.label("Rel. speed: —").classes("text-[10.5px] font-normal text-zinc-700 tabular-nums")
                dbg_acc_lbl = ui.label("Rel. accel: —").classes("text-[10.5px] font-normal text-zinc-700")
                dbg_wait_lbl = ui.label("Waiting: —").classes("text-[10.5px] font-normal text-zinc-700 tabular-nums")
                dbg_zone_lbl = ui.label("Zone: —").classes("text-[10.5px] font-normal text-zinc-700")
                dbg_trk_lbl = ui.label("Track state: —").classes("text-[10.5px] font-normal text-zinc-700")

        ui.add_body_html(
            "<script>"
            "window.meshCamExpand={"
            "open(idx){"
            "const card=document.querySelector('[data-mesh-cam-card]');if(!card)return;"
            "card.querySelectorAll('.mesh-cam-slot-col').forEach((c,i)=>c.classList.toggle('mesh-cam-slot-active',i===idx));"
            "card.classList.add('mesh-cam-card-expanded');"
            "},"
            "close(){"
            "const card=document.querySelector('[data-mesh-cam-card]');if(!card)return;"
            "card.classList.remove('mesh-cam-card-expanded');"
            "card.querySelectorAll('.mesh-cam-slot-col').forEach(c=>c.classList.remove('mesh-cam-slot-active'));"
            "}"
            "};"
            "if(!window._meshCamExpandBound){window._meshCamExpandBound=1;"
            "document.addEventListener('click',function(e){"
            "const closeBtn=e.target.closest('[data-cam-close]');"
            "if(closeBtn){e.stopPropagation();e.preventDefault();window.meshCamExpand.close();return;}"
            "const card=document.querySelector('[data-mesh-cam-card]');"
            "if(card&&card.classList.contains('mesh-cam-card-expanded')){"
            "if(e.target===card){window.meshCamExpand.close();}"
            "return;"
            "}"
            "const slot=e.target.closest('[data-cam-slot]');"
            "if(slot){const idx=Number(slot.getAttribute('data-cam-slot'));if(!Number.isNaN(idx))window.meshCamExpand.open(idx);}"
            "});"
            "document.addEventListener('keydown',function(e){"
            "if(e.key==='Escape')window.meshCamExpand.close();"
            "});}"
            "</script>"
        )

        # Floating junction dashboard (right stack: DU01-R2 / JM01–JM04-R1)
        card_refs: dict[str, dict[str, Any]] = {}
        with ui.column().classes("mesh-cards absolute z-20 p-0 touch-pan-y") as cards_stack:
            for jid, jspec in junctions.items():
                with ui.card().classes(
                    "mesh-row-card w-full bg-white/95 backdrop-blur border border-zinc-200 shadow-sm rounded-lg cursor-pointer overflow-hidden"
                ) as card:
                    # Row 1: ID + synchronized V01/P01 signal indicator + health badge + alloc/remaining
                    with ui.row().classes("w-full items-center justify-between gap-1.5 no-wrap"):
                        with ui.row().classes("items-center gap-1.5 min-w-0 no-wrap"):
                            ui.button(jid, on_click=lambda j=jid: _focus_junction(j)).props(
                                "dense flat no-caps size=sm"
                            ).classes("font-semibold text-zinc-900 px-1 min-w-0").tooltip(f"Focus {jspec.label}")
                            mini_sig = ui.html(_mini_signal_svg("unknown", False)).classes("shrink-0")
                            h_badge = status_badge("—")
                        timing_num = ui.label("— / —").classes(
                            "text-[11px] font-semibold text-zinc-800 tabular-nums whitespace-nowrap shrink-0"
                        ).tooltip("Allocated / Remaining")

                    # Row 2 (consolidated): decision + tag inline with proportional 7-stage timing bar
                    with ui.row().classes("w-full items-center gap-1.5 no-wrap") as compact_meta:
                        compact_decision = ui.label("—").classes(
                            "text-[10px] font-medium text-zinc-700 truncate shrink-0 max-w-[4.75rem]"
                        )
                        compact_bar = ui.html(
                            compact_timeline_svg(DEFAULT_TIMING, live=False, scope=jid.lower())
                        ).classes("flex-1 min-w-0")
                        compact_tag = ui.label("").classes(
                            "text-[10px] font-medium text-zinc-500 whitespace-nowrap shrink-0"
                        )

                    # Focused JM04-R1 expanded dashboard (hidden in overview mode)
                    details_box = ui.column().classes("w-full gap-2 pt-2 border-t border-zinc-200 text-xs text-zinc-600")
                    details_box.set_visibility(False)
                    with details_box:
                        with ui.row().classes("w-full items-center justify-between gap-1 flex-wrap"):
                            ui.label(jspec.label).classes("text-xs font-medium text-zinc-500")
                            src_badge = status_badge("Waiting", tone="info")
                        signal_view = ui.html(_signal_svg("unknown", False)).classes("w-full")
                        ph_label = ui.label("—").classes("text-sm font-semibold text-zinc-900 tabular-nums")
                        detail_tl = ui.html(
                            timeline_svg(DEFAULT_TIMING, 0, show_durations=True, live=False, scope=f"det-{jid.lower()}")
                        ).classes("w-full")
                        with ui.row().classes("w-full items-center justify-between gap-2"):
                            ui.label("Safety").classes("text-[11px] font-semibold uppercase tracking-wide text-zinc-500")
                            safety_badge = status_badge("Unknown", tone="neutral")
                        basis_label = ui.label("Basis: —").classes("text-xs text-zinc-700")
                        pending_label = ui.label("").classes("text-[11px] font-medium text-amber-700")
                        pending_label.set_visibility(False)
                        with ui.column().classes("w-full gap-0.5 pt-1 border-t border-zinc-100"):
                            ui.label("Next 3 transitions").classes(
                                "text-[11px] font-semibold uppercase tracking-wide text-zinc-500"
                            )
                            next_labels = [
                                ui.label("—").classes("text-[11px] text-zinc-700 tabular-nums")
                                for _ in range(3)
                            ]
                        with ui.row().classes("w-full items-center justify-between gap-2 pt-1 border-t border-zinc-100 text-sm font-medium text-zinc-900 tabular-nums"):
                            with ui.row().classes("items-center gap-3"):
                                with ui.row().classes("items-center gap-1"):
                                    ui.icon("directions_car").classes("text-zinc-500 text-base").tooltip("Vehicles")
                                    v_label = ui.label("—").props('aria-label="Vehicles"')
                                with ui.row().classes("items-center gap-1"):
                                    ui.icon("directions_walk").classes("text-zinc-500 text-base").tooltip("Pedestrians")
                                    p_label = ui.label("—").props('aria-label="Pedestrians"')
                            crossing_label = ui.label("—").classes("text-[11px] font-normal text-zinc-500")
                        fresh_label = ui.label("Freshness: -").classes("text-[11px] font-normal text-zinc-500")
                        c_label = ui.label("Controller: -").classes("text-[11px] font-normal text-zinc-600")
                        d_label = ui.label("Decision: -").classes("text-[11px] font-normal text-zinc-600")
                        l_label = ui.label("Lease: -").classes("text-[11px] font-normal text-zinc-600")
                        with ui.row().classes("w-full gap-3 pt-1 border-t border-zinc-100 flex-wrap"):
                            ui.link("Observation", f"/observation?junction={jid}").classes("text-[11px] text-zinc-700 hover:text-orange-700 underline")
                            if jid == "J01":
                                ui.link("Control", "/control").classes("text-[11px] text-zinc-700 hover:text-orange-700 underline")
                            ui.link("Settings", "/settings").classes("text-[11px] text-zinc-700 hover:text-orange-700 underline")

                card.on("click", lambda j=jid: _select_junction(j))
                card_refs[jid] = {
                    "card": card,
                    "mini_sig": mini_sig,
                    "mini_sig_key": None,
                    "timing_num": timing_num,
                    "compact_meta": compact_meta,
                    "compact_decision": compact_decision,
                    "compact_tag": compact_tag,
                    "compact_bar": compact_bar,
                    "compact_bar_key": None,
                    "source_badge": src_badge,
                    "health_badge": h_badge,
                    "signal_view": signal_view,
                    "signal_key": None,
                    "detail_tl": detail_tl,
                    "detail_tl_key": None,
                    "safety_badge": safety_badge,
                    "basis_label": basis_label,
                    "pending_label": pending_label,
                    "next_labels": next_labels,
                    "vehicles_label": v_label,
                    "peds_label": p_label,
                    "phase_label": ph_label,
                    "crossing": crossing_label,
                    "details_box": details_box,
                    "freshness_label": fresh_label,
                    "ctrl_label": c_label,
                    "decision_label": d_label,
                    "lease_label": l_label,
                }

    def _show_scene(visible: bool) -> None:
        for element in (scene_layer, camera, mode_badge, cam_card):
            element.set_visibility(visible)
        for element in (svg_wrapper, zoom_in, zoom_out):
            element.set_visibility(not visible)

    def _apply_card_mode() -> None:
        focused = state["active_3d_id"]
        if focused is not None:
            cards_stack.classes(add="mesh-cards-focused")
        else:
            cards_stack.classes(remove="mesh-cards-focused")
        for key, refs in card_refs.items():
            if focused is not None:
                is_focused = key == focused
                display.visible(refs["card"], is_focused)
                display.visible(refs["details_box"], is_focused)
                display.visible(refs["compact_meta"], False)
                display.visible(refs["compact_bar"], False)
                if is_focused:
                    refs["card"].classes(add="mesh-card-focused")
                else:
                    refs["card"].classes(remove="mesh-card-focused")
            else:
                display.visible(refs["card"], True)
                display.visible(refs["details_box"], False)
                display.visible(refs["compact_meta"], True)
                display.visible(refs["compact_bar"], True)
                refs["card"].classes(remove="mesh-card-focused")

    def _dispose_3d() -> None:
        timer = state["render_timer"]
        if timer is not None:
            timer.cancel()
            state["render_timer"] = None
        old_scene = state["scene"]
        if old_scene is not None:
            ui.run_javascript(f"window.meshCameraPreviews?.stop({json.dumps(old_scene.id)})")
        state["preview_live"] = None
        state["entity_nodes"].clear()
        state["scene_frame"] = state["scene_source"] = None
        state["veh_lamps"] = []
        state["ped_lamps"] = []
        state["scene"] = None
        state["active_3d_id"] = None
        scene_container.clear()
        scene_layer.props(remove="data-scene-id")
        _show_scene(False)
        _apply_card_mode()

    def _physical_overlay_svg(obs: Any, zones: tuple[Any, ...] = ()) -> str:
        if obs is None or not obs.image_width or not obs.image_height:
            return ""
        if not obs.detections and not (zone_ui["show"] and zones):
            return ""
        from mesh.camera_intelligence import render_camera_overlay_svg
        from mesh.physical_camera import DETECTION_CLASS_COLORS

        return render_camera_overlay_svg(
            obs.detections,
            zones,
            int(obs.image_width),
            int(obs.image_height),
            class_colors=DETECTION_CLASS_COLORS,
            zone_states=tuple(getattr(obs, "zone_states", ()) or ()),
            show_zones=bool(zone_ui["show"]),
            zone_filter=str(zone_ui["filter"]),
            zone_opacity=float(zone_ui["opacity"]),
            selected_track_id=dbg_state["selected"],
        )

    phys_slot_keys: dict[int, tuple[Any, ...]] = {}
    phys_slot_owned: dict[int, bool] = {}

    def _sync_physical_cameras(jid: str) -> None:
        from mesh.physical_camera import get_physical_camera_manager

        mgr = get_physical_camera_manager()
        scene = state["scene"]
        any_phys = False
        now = monotonic_now()
        last_phys = state.get("last_phys_sync", 0.0)
        if now - last_phys < 0.2:
            return
        state["last_phys_sync"] = now

        for idx, spec in enumerate(cam_specs):
            pos = spec["label"]
            worker = mgr.get_for_slot(jid, pos)
            if worker is None:
                if phys_slot_owned.get(idx, False):
                    # U07-F02: release physical badge ownership and restore simulated badge immediately.
                    phys_slot_owned[idx] = False
                    phys_slot_keys.pop(idx, None)
                    sim_live = bool(state.get("preview_live"))
                    sim_text = "SIM LIVE" if sim_live else "Waiting"
                    sim_bg = "#15803d" if sim_live else "#475569"
                    cam_phys_badges[idx].set_content(
                        f'<span data-md01-status="{idx}" style="font-size:10px;font-weight:600;color:#fff;'
                        f'background:{sim_bg};padding:1px 6px;border-radius:999px;">{sim_text}</span>'
                    )
                    cam_sim_canvases[idx].set_visibility(True)
                    cam_phys_views[idx].set_visibility(False)
                    cam_phys_overlays[idx].set_visibility(False)
                    # U07-F03: resume simulated offscreen rendering for this slot.
                    if scene is not None:
                        ui.run_javascript(
                            f"window.meshCameraPreviews?.setSlotEnabled({json.dumps(scene.id)}, {idx}, true)"
                        )
                continue

            any_phys = True
            if not phys_slot_owned.get(idx, False):
                phys_slot_owned[idx] = True
                cam_sim_canvases[idx].set_visibility(False)
                # U07-F03: suspend simulated offscreen rendering for this physical-owned slot.
                if scene is not None:
                    ui.run_javascript(
                        f"window.meshCameraPreviews?.setSlotEnabled({json.dumps(scene.id)}, {idx}, false)"
                    )

            feed_state, _ = worker.feed_state()
            pkt = worker.latest_frame()
            obs = worker.observation()
            # U07-F04: suppress unchanged DOM updates while preserving freshness, delayed AI, and reconnects.
            slot_key = (
                worker.config.camera_id,
                feed_state,
                pkt.seq if pkt is not None else None,
                obs.frame_seq,
                obs.validity,
                len(obs.detections),
                len(worker.config.zones),
            )
            if phys_slot_keys.get(idx) == slot_key:
                continue
            phys_slot_keys[idx] = slot_key

            bg = "#15803d" if feed_state in ("AI LIVE", "CAMERA LIVE") else ("#b45309" if feed_state in ("DELAYED", "STALE") else "#b91c1c")
            cam_phys_badges[idx].set_content(
                f'<span data-md01-status="{idx}" data-phys-owner="1" style="font-size:10px;font-weight:600;color:#fff;'
                f'background:{bg};padding:1px 6px;border-radius:999px;">{feed_state}</span>'
            )
            if pkt is not None and feed_state in ("AI LIVE", "CAMERA LIVE", "DELAYED"):
                cam_phys_views[idx].set_visibility(True)
                cam_phys_views[idx].props(f'src="/mesh-camera/{worker.config.camera_id}.jpg?seq={pkt.seq}"')
                if feed_state == "AI LIVE" and (obs.detections or worker.config.zones):
                    cam_phys_overlays[idx].set_content(_physical_overlay_svg(obs, worker.config.zones))
                    cam_phys_overlays[idx].set_visibility(True)
                else:
                    cam_phys_overlays[idx].set_visibility(False)
            else:
                cam_phys_views[idx].set_visibility(False)
                cam_phys_overlays[idx].set_visibility(False)
        if any_phys:
            display.text(cam_footer, "Physical ESP32-CAM · observation-only (relative speed, no km/h)")
        else:
            display.text(cam_footer, "SIM TRACKING · simulated imagery, not AI inference")

    def _sync_3d() -> None:
        scene = state["scene"]
        jid = state["active_3d_id"]
        if not state["page_visible"] or scene is None or jid is None:
            return
        _sync_physical_cameras(jid)
        # HTTP polling is bounded to the selected-card rate, local 3D remains at 20 Hz.
        interval = layout.selected_interval_s if providers[jid].mode == "http" else 0.0
        snap = _read_frame(jid, interval)
        fresh = snap is not None and is_fresh(snap.observed_at_monotonic, 2.0)
        display.visible(scene_container, fresh)
        if state.get("preview_live") != fresh:
            state["preview_live"] = fresh
            ui.run_javascript(
                f"window.meshCameraPreviews?.setLive({json.dumps(scene.id)}, "
                f"{'true' if fresh else 'false'}, {json.dumps('No current data')})"
            )
        if not fresh:
            display.text(mode_badge, f"{jid} · No current data")
            return
        display.text(mode_badge, f"{jid} · 3D")
        source = (frames[jid][0], snap.source_id)
        if source != state["scene_source"]:
            for node in state["entity_nodes"].values():
                node.delete()
            state["entity_nodes"].clear()
            state["scene_source"] = source
            state["scene_frame"] = None
        previous = state["scene_frame"]
        if previous is None or (snap.phase, snap.entities) != (previous.phase, previous.entities):
            sync_scene_entities(scene, snap, state["veh_lamps"], state["ped_lamps"],
                                state["entity_nodes"], previous=previous)
            state["scene_frame"] = snap
            ui.run_javascript(
                f"window.meshCameraPreviews?.setDetections({json.dumps(scene.id)}, 'sim_tracking', "
                + json.dumps(build_detection_items(snap))
                + ")"
            )

    def _activate_3d(jid: str) -> None:
        if state["active_3d_id"] == jid or jid not in junctions:
            return
        if state["scene"] is not None:
            _dispose_3d()
        _show_scene(True)
        from mesh.sim_backend import get_simulation_service

        _collapse_cameras()
        j_geom = get_simulation_service(jid).geometry
        j_cam_specs = md01_camera_specs(geometry=j_geom)
        for i, col in enumerate(cam_slot_cols):
            col.set_visibility(i < len(j_cam_specs))
        for lbl, spec in zip(cam_labels, j_cam_specs):
            lbl.set_text(f"{jid} · {spec['label']}")
        with scene_container:
            with ui.scene(width=920, height=540).classes("w-full h-full") as scene:
                reset_scene_camera(scene)
                _build_static_road(scene, geometry=j_geom)
                veh_lamps, ped_lamps = _build_signals(scene, geometry=j_geom)
        scene_layer.props(f'data-scene-id="{scene.id}"')
        state["scene"] = scene
        state["veh_lamps"] = veh_lamps
        state["ped_lamps"] = ped_lamps
        state["active_3d_id"] = jid
        state["preview_live"] = None
        display.text(mode_badge, f"{jid} · 3D")
        _apply_card_mode()
        init_snap = _read_frame(jid, layout.selected_interval_s)
        card_warnings[jid] = _refresh_card(jid, summarize_observation(init_snap), init_snap.signal_state if init_snap else None)
        _sync_3d()
        from mesh.settings_service import get_settings_service

        init_frame = state["scene_frame"]
        is_alg_test = (jid == "J01" and get_settings_service().j01_sim_mode == "algorithm_testing")
        state["alg_test_active"] = is_alg_test
        display.text(mode_badge, f"{jid} · ALGORITHM TESTING" if is_alg_test else f"{jid} · 3D")
        ui.run_javascript(
            "window.meshCameraPreviews?.start("
            + json.dumps({
                "sceneId": scene.id,
                "live": bool(state.get("preview_live")),
                "specs": j_cam_specs,
                "detectionSource": "sim_tracking",
                "detections": build_detection_items(init_frame) if init_frame is not None else [],
            })
            + ")"
        )
        if is_alg_test:
            ui.run_javascript(f"window.meshCameraPreviews?.setEmitBoxes({json.dumps(scene.id)}, true)")
        state["render_timer"] = ui.timer(layout.scene_interval_s, _sync_3d, active=state["page_visible"])

    def _focus_junction(jid: str) -> None:
        if jid in junctions:
            _select_junction(jid)
            if state["scene"] is None:
                _activate_3d(jid)

    def _select_junction(jid: str) -> None:
        state["selected_id"] = jid
        ui.run_javascript(
            "document.querySelectorAll('[data-mesh-svg-wrapper] [data-junction-highlight]')"
            ".forEach(el => el.setAttribute('visibility', "
            f"el.dataset.junctionHighlight === {json.dumps(jid)} ? 'visible' : 'hidden'))"
        )
        for key, refs in card_refs.items():
            if key == jid:
                refs["card"].style("border-left: 3px solid #ea580c")
            else:
                refs["card"].style("border-left: 1px solid #e4e4e7")
        if state["scene"] is not None:
            _activate_3d(jid)

    def _refresh_map(jid: str, snap: ObservationSnapshot | None, summary: ObservationSummary) -> None:
        entities = snap.entities if snap is not None and summary.live else None
        phase = summary.phase if summary.live else "unknown"
        lamp = {"vehicle_green": "#4ade80", "vehicle_amber": "#fbbf24", "vehicle_red_amber": "#fbbf24"}.get(phase)
        if lamp is None:
            lamp = "#94a3b8" if phase_label(phase) == "Phase unknown" else "#f87171"
        source = (providers[jid].mode, providers[jid].endpoint, snap.source, snap.source_id) if entities is not None else None
        previous = map_frames.get(jid)
        reset = previous is None or map_sources.get(jid) != source
        if reset or previous != (entities, lamp):
            changes = None
            if reset or previous[0] != entities:
                old = {} if reset else map_items.get(jid, {})
                current = build_traffic_items(layout, junctions[jid], snap) if entities is not None else {}
                changes = {key: None for key in old.keys() - current.keys()}
                changes.update({key: markup for key, markup in current.items() if old.get(key) != markup})
                map_items[jid] = current
            map_updates.append((jid, changes, lamp, reset))
            map_frames[jid] = (entities, lamp)
            map_sources[jid] = source

    def _refresh_card(
        jid: str,
        summary: ObservationSummary,
        signal_state: dict[str, object] | None = None,
    ) -> str | None:
        refs = card_refs[jid]
        sig = signal_state if isinstance(signal_state, dict) else {}
        live = summary.live
        focused = state["active_3d_id"] == jid
        phase = str(sig.get("effective_phase", summary.phase)) if live else "unknown"
        is_fault = bool(sig.get("fault_lockout")) and live
        is_startup = bool(sig.get("startup_active") or phase == "startup_all_red") and live
        is_hold = (phase == "all_red_occupancy") and live
        stage_idx = int(sig.get("stage_index", 0)) if isinstance(sig.get("stage_index"), (int, float)) else 0
        elapsed = float(sig.get("stage_elapsed_s", 0.0)) if isinstance(sig.get("stage_elapsed_s"), (int, float)) else 0.0
        alloc = float(sig.get("stage_duration_s", 0.0)) if isinstance(sig.get("stage_duration_s"), (int, float)) else 0.0
        rem = float(sig.get("remaining_s", 0.0)) if isinstance(sig.get("remaining_s"), (int, float)) else 0.0
        prog = float(sig.get("cycle_progress", 0.0)) if isinstance(sig.get("cycle_progress"), (int, float)) else 0.0
        active_cfg = _parse_timing(sig.get("active_timing"))
        has_pending = bool(sig.get("has_pending")) and isinstance(sig.get("pending_timing"), dict)
        pending_cfg = _parse_timing(sig.get("pending_timing")) if has_pending else None
        asp = sig.get("aspects") if isinstance(sig.get("aspects"), dict) else {}
        ped_lit = bool(asp.get("ped_lit", False))

        short_dec, basis_text, safety_label, safety_tone = _decision_and_safety(summary, sig)

        h_label, h_tone = _health_from_validity(summary.validity, ctrl.last_command_status if jid == "J01" else "")
        if is_fault:
            h_label, h_tone = ("Fault", "negative")
        elif is_startup:
            h_label, h_tone = ("Startup", "warning")
        elif is_hold:
            h_label, h_tone = ("Hold", "warning")
        display.text(refs["health_badge"], h_label)
        display.prop(refs["health_badge"], "color", h_tone)

        sig_key = (
            live,
            phase,
            ped_lit,
            bool(asp.get("vehicle_red", False)),
            bool(asp.get("vehicle_amber", False)),
            bool(asp.get("vehicle_green", False)),
        )
        if refs["mini_sig_key"] != sig_key:
            refs["mini_sig"].set_content(_mini_signal_svg(phase, live, elapsed_in_stage_s=elapsed))
            refs["mini_sig_key"] = sig_key

        if live and is_fault:
            timing_str = "LOCK"
        elif live and isinstance(sig.get("remaining_s"), (int, float)) and alloc > 0:
            timing_str = f"{alloc:.0f}s · {rem:.1f}s"
        elif live and isinstance(sig.get("remaining_s"), (int, float)):
            timing_str = f"{rem:.1f}s"
        else:
            timing_str = "— / —"
        display.text(refs["timing_num"], timing_str)

        if not focused:
            display.text(refs["compact_decision"], short_dec)
            tag = "PEND" if (live and has_pending) else (providers[jid].mode.upper() if jid == "J01" and providers[jid].mode == "http" else "SIM")
            display.text(refs["compact_tag"], tag if live else summary.validity.upper())
            # Quantize cursor to 0.5% to keep motion smooth while suppressing redundant DOM writes.
            q_prog = None if (not live or is_fault or is_startup) else round(prog / 0.005) * 0.005
            bar_key = (active_cfg.durations, stage_idx, q_prog, live, is_fault)
            if refs["compact_bar_key"] != bar_key:
                refs["compact_bar"].set_content(
                    compact_timeline_svg(
                        active_cfg,
                        active_stage=stage_idx,
                        cursor_progress=q_prog,
                        live=live,
                        fault_lockout=is_fault,
                        scope=jid.lower(),
                    )
                )
                refs["compact_bar_key"] = bar_key
        else:
            display.text(refs["source_badge"], source_label(providers[jid], summary))
            if refs["signal_key"] != sig_key:
                refs["signal_view"].set_content(_signal_svg(phase, live, elapsed_in_stage_s=elapsed))
                refs["signal_key"] = sig_key
            if live and is_fault:
                display.text(refs["phase_label"], f"Fault lockout · all-red hold")
            elif live and isinstance(sig.get("remaining_s"), (int, float)):
                stage_txt = f"Stage {stage_idx}/7" if stage_idx > 0 else "Startup"
                display.text(refs["phase_label"], f"{short_dec} · {stage_txt} · {rem:.1f}s / {alloc:.0f}s")
            else:
                display.text(refs["phase_label"], summary.phase_text)
            if refs.get("fault_tint") != is_fault:
                if is_fault:
                    refs["phase_label"].classes(add="text-red-700", remove="text-zinc-900")
                else:
                    refs["phase_label"].classes(add="text-zinc-900", remove="text-red-700")
                refs["fault_tint"] = is_fault

            q_prog = None if (not live or is_fault or is_startup) else round(prog / 0.005) * 0.005
            det_key = (active_cfg.durations, stage_idx, q_prog, live, is_fault)
            if refs["detail_tl_key"] != det_key:
                refs["detail_tl"].set_content(
                    timeline_svg(
                        active_cfg,
                        stage_idx,
                        selected_stage=0,
                        cursor_progress=q_prog,
                        show_durations=True,
                        live=live,
                        fault_lockout=is_fault,
                        scope=f"det-{jid.lower()}",
                    )
                )
                refs["detail_tl_key"] = det_key

            display.text(refs["safety_badge"], safety_label)
            display.prop(refs["safety_badge"], "color", safety_tone)
            display.text(refs["basis_label"], f"Basis: {basis_text}")
            if live and pending_cfg is not None:
                cyc_rem = max(0.0, float(sig.get("cycle_duration_s", active_cfg.cycle_duration)) - float(sig.get("cycle_elapsed_s", 0.0)))
                display.text(refs["pending_label"], f"Pending config: {pending_cfg.cycle_duration:.0f}s cycle activates in ~{cyc_rem:.1f}s")
                display.visible(refs["pending_label"], True)
            else:
                display.visible(refs["pending_label"], False)

            if live and not is_fault:
                transitions = upcoming_stages(
                    stage_idx,
                    active_cfg,
                    count=3,
                    remaining_s=rem,
                    startup_active=is_startup,
                    fault_lockout=is_fault,
                    pending_timing=pending_cfg,
                )
                for idx, lbl in enumerate(refs["next_labels"]):
                    if idx < len(transitions):
                        t = transitions[idx]
                        display.text(lbl, f"{idx + 1}. S{t['stage_index']} {t['label']} ({t['duration_s']:.0f}s) · in {t['eta_s']:.1f}s")
                    else:
                        display.text(lbl, "—")
            elif is_fault:
                display.text(refs["next_labels"][0], "Held in all-red until manual reset")
                display.text(refs["next_labels"][1], "—")
                display.text(refs["next_labels"][2], "—")
            else:
                for lbl in refs["next_labels"]:
                    display.text(lbl, "—")

            display.text(refs["vehicles_label"], summary.vehicle_text)
            display.text(refs["peds_label"], summary.pedestrian_text)
            display.text(refs["crossing"], summary.crossing_text)
            display.text(refs["freshness_label"], summary.freshness_text)

            if jid != "J01":
                cyc = sig.get("cycle_duration_s")
                cyc_txt = f" ({float(cyc):.0f}s cycle)" if isinstance(cyc, (int, float)) else ""
                display.text(refs["ctrl_label"], f"Controller: local fixed-time{cyc_txt}")
                display.text(refs["decision_label"], "Decision: no external controller")
                display.text(refs["lease_label"], "Lease: none")
            else:
                ctrl_state = "running" if ctrl.is_running else "stopped"
                display.text(refs["ctrl_label"], f"Controller: {ctrl_state} ({ctrl.last_command_status})")
                dec = ctrl.last_decision
                display.text(refs["decision_label"], f"Last decision: {phase_label(dec.requested_phase)} — {dec.reason}" if dec else "Decision: none")
                lease = ctrl.active_lease
                display.text(refs["lease_label"], f"Lease: {lease.lease_id}" if lease else "Lease: none")

        warning = None if live else f"{jid} · {summary.freshness_text}"
        if is_fault:
            warning = f"{jid} · Fault lockout: {sig.get('fault_reason', 'all-red hold')}"
        return warning

    last_card_refresh: dict[str, float] = {}
    card_warnings: dict[str, str | None] = {}

    def _refresh_all(force: bool = False) -> None:
        if not state["page_visible"]:
            return
        if force:
            map_frames.clear()
        now = monotonic_now()
        show_map = state["scene"] is None
        focused = state["active_3d_id"]
        for jid in junctions:
            interval = layout.selected_interval_s if jid == state["selected_id"] else layout.overview_interval_s
            card_due = force or now - last_card_refresh.get(jid, -math.inf) >= interval - 0.01
            if not (card_due or show_map):
                continue
            snap = _read_frame(jid, layout.selected_interval_s)
            summary = summarize_observation(snap)
            if card_due:
                if focused is None or jid == focused:
                    card_warnings[jid] = _refresh_card(jid, summary, snap.signal_state if snap else None)
                else:
                    card_warnings[jid] = None if summary.live else f"{jid} · {summary.freshness_text}"
                last_card_refresh[jid] = now
            if show_map:
                _refresh_map(jid, snap, summary)
        _flush_map()
        warnings = [warning for warning in card_warnings.values() if warning]
        display.text(warning_label, " | ".join(warnings))
        display.visible(warning_bar, bool(warnings))

    # The city owns map gestures; a live canvas owns its native camera gestures.
    def _on_view_event(e: Any) -> None:
        args = e.args if isinstance(e.args, dict) else {}
        if isinstance(args.get("visible"), bool):
            visible = args["visible"]
            if visible == state["page_visible"]:
                return
            state["page_visible"] = visible
            timer = state["render_timer"]
            if not visible:
                card_timer.deactivate()
                if timer is not None:
                    timer.deactivate()
                if state["scene"] is not None:
                    state["preview_live"] = False
                    ui.run_javascript(
                        f"window.meshCameraPreviews?.setLive({json.dumps(state['scene'].id)}, false, 'Paused')"
                    )
                return
            # Discard UI read cache; validate freshness before displaying again.
            frames.clear()
            _refresh_all(force=True)
            _sync_3d()
            card_timer.activate()
            if timer is not None:
                timer.activate()
        elif args.get("overview"):
            if state["scene"] is not None:
                _dispose_3d()
                _refresh_all(force=True)
        elif isinstance(args.get("select"), str) and args["select"] in junctions:
            _select_junction(args["select"])
        elif args.get("focus") is True:
            _focus_junction(state["selected_id"])
        elif isinstance(args.get("jid"), str):
            _focus_junction(args["jid"])

    from mesh.camera_intelligence import (
        CameraByteTracker,
        DEFAULTS as CAM_DEFAULTS,
        aggregate_demand,
        evaluate_zones,
        render_camera_overlay_svg,
    )
    from mesh.physical_camera import DETECTION_CLASS_COLORS, RawDetection, get_physical_camera_manager

    alg_tracker = CameraByteTracker()

    def _render_demand_html(demand: dict[str, Any]) -> str:
        if not demand.get("observed"):
            return '<div style="font-size:11px;color:#71717a;">Traffic demand: unavailable / not observed</div>'
        cap = CAM_DEFAULTS.max_demand_icons

        def _icons(count: int, color: str, glyph: str) -> str:
            shown = min(count, cap)
            extra = f' <span style="color:#52525b;">+{count - cap}</span>' if count > cap else ""
            return f'<span style="color:{color};letter-spacing:1px;">{glyph * shown}</span>{extra}'

        vw = int(demand["veh_waiting"] or 0)
        vm = int(demand["veh_moving"] or 0)
        pw = int(demand["ped_waiting"] or 0)
        pm = int(demand["ped_moving"] or 0)
        v_mean = f"{demand['veh_wait_mean_s']:.1f}s" if demand["veh_wait_mean_s"] is not None else "—"
        v_max = f"{demand['veh_wait_max_s']:.1f}s" if demand["veh_wait_max_s"] is not None else "—"
        p_mean = f"{demand['ped_wait_mean_s']:.1f}s" if demand["ped_wait_mean_s"] is not None else "—"
        p_max = f"{demand['ped_wait_max_s']:.1f}s" if demand["ped_wait_max_s"] is not None else "—"
        if not demand.get("crossing_observed"):
            xing = "Crossing: unobserved"
        else:
            xing = "Crossing: Occupied" if demand.get("crossing_occupied") else "Crossing: Clear (observed)"
        ret = int(demand.get("retained_count") or 0)
        ret_note = f' · <span style="color:#b45309;">{ret} retained</span>' if ret else ""
        return (
            '<div style="display:flex;flex-direction:column;gap:2px;font-size:10.5px;color:#27272a;">'
            f'<div><b>Veh</b> W:{vw} {_icons(vw, "#f97316", "▪")} M:{vm} {_icons(vm, "#22c55e", "▪")} '
            f'<span style="color:#71717a;">(mean {v_mean} / max {v_max})</span></div>'
            f'<div><b>Ped</b> W:{pw} {_icons(pw, "#f97316", "●")} M:{pm} {_icons(pm, "#22c55e", "●")} '
            f'<span style="color:#71717a;">(mean {p_mean} / max {p_max})</span></div>'
            f'<div style="color:#52525b;">{xing}{ret_note}</div>'
            '</div>'
        )

    def _update_inspector(tracks: tuple[Any, ...]) -> None:
        by_id = {t.track_id: t for t in tracks}
        opts = {"none": "— None —"}
        for t in tracks:
            opts[str(t.track_id)] = f"#{t.track_id:03d} {t.class_name}"
        if dbg_select.options != opts:
            dbg_select.options = opts
            dbg_select.update()
        sel = dbg_state["selected"]
        if sel is None or sel not in by_id:
            if sel is not None:
                dbg_state["selected"] = None
                dbg_select.set_value("none")
            dbg_id_lbl.set_text("ID / Class: —")
            dbg_mot_lbl.set_text("Motion: —")
            dbg_spd_lbl.set_text("Rel. speed: —")
            dbg_acc_lbl.set_text("Rel. accel: —")
            dbg_wait_lbl.set_text("Waiting: —")
            dbg_zone_lbl.set_text("Zone: —")
            dbg_trk_lbl.set_text("Track state: —")
            return
        t = by_id[sel]
        dbg_id_lbl.set_text(f"ID / Class: #{t.track_id:03d} {t.class_name}")
        dbg_mot_lbl.set_text(f"Motion: {t.behavior_state} ({t.movement_dir})")
        dbg_spd_lbl.set_text(f"Rel. speed: {t.rel_speed:.3f} (uncal.)" if t.rel_speed is not None else "Rel. speed: —")
        dbg_acc_lbl.set_text(f"Rel. accel: {t.accel_state}")
        dbg_wait_lbl.set_text(f"Waiting: {t.waiting_s:.1f} s" if t.behavior_state == "waiting" else "Waiting: —")
        dbg_zone_lbl.set_text(f"Zone: {', '.join(t.zone_ids)}" if t.zone_ids else "Zone: —")
        dbg_trk_lbl.set_text(f"Track state: {'retained (lost)' if t.retained else 'fresh'}")

    def _on_alg_boxes(e: Any) -> None:
        if state.get("active_3d_id") != "J01" or not state.get("alg_test_active"):
            return
        args = e.args if isinstance(e.args, dict) else {}
        raw_list = args.get("boxes")
        w = int(args.get("w") or 0)
        h = int(args.get("h") or 0)
        if not isinstance(raw_list, list) or w <= 0 or h <= 0:
            return
        # Strictly anonymous RawDetection items (no privileged IDs/speeds/positions).
        raw_dets = [
            RawDetection(
                class_name=str(b.get("cls", "Car")),
                x1=float(b["x1"]),
                y1=float(b["y1"]),
                x2=float(b["x2"]),
                y2=float(b["y2"]),
                confidence=1.0,
            )
            for b in raw_list
            if isinstance(b, dict) and {"x1", "y1", "x2", "y2"}.issubset(b.keys())
        ]
        cam_w = get_physical_camera_manager().get_for_slot("J01", "MD-01 A")
        zones = cam_w.config.zones if cam_w is not None else ()
        z_opts = {"all": "All"}
        for z in zones:
            z_opts[z.zone_id] = z.name
        if zone_filter_sel.options != z_opts:
            zone_filter_sel.options = z_opts
            zone_filter_sel.update()
        tracks = alg_tracker.update(raw_dets, timestamp_s=monotonic_now(), img_w=w, img_h=h, zones=zones)
        z_states = evaluate_zones(zones, tracks, observed=True) if zones else ()
        demand = aggregate_demand(tracks, zones, observed=True)
        j01_demand_html.set_content(_render_demand_html(demand))
        _update_inspector(tracks)
        svg_markup = render_camera_overlay_svg(
            tracks,
            zones,
            w,
            h,
            class_colors=DETECTION_CLASS_COLORS,
            zone_states=z_states,
            show_zones=bool(zone_ui["show"]),
            zone_filter=str(zone_ui["filter"]),
            zone_opacity=float(zone_ui["opacity"]),
            selected_track_id=dbg_state["selected"],
        )
        cam_phys_overlays[0].set_content(svg_markup)
        cam_phys_overlays[0].set_visibility(bool(svg_markup))
        z_summary = " · ".join(str(z.get("status", "")) for z in z_states) if z_states else "no zones configured"
        display.text(
            cam_footer,
            f"ALGORITHM TESTING · {len(tracks)} tracked · {z_summary} · adaptive control unavailable (fixed-time V1)",
        )

    viewport.on("mesh-view", _on_view_event, js_handler="(event) => emit(event.detail)")
    viewport.on("mesh-alg-boxes", _on_alg_boxes, js_handler="(event) => emit(event.detail)")
    exit_distance = math.hypot(*DEFAULT_CAMERA_POSITION) * layout.zoom_in_threshold / layout.zoom_out_threshold
    card_timer = ui.timer(layout.selected_interval_s, lambda: _refresh_all())
    ui.run_javascript(_CAMERA_PREVIEW_JS)
    ui.run_javascript(
        _MAP_GESTURES.replace("MAP_CONFIG", json.dumps({
            "min": layout.zoom_min, "max": layout.zoom_max,
            "enterZoom": layout.zoom_in_threshold, "exitZoom": layout.zoom_out_threshold,
            "exitDistance": exit_distance,
        }))
    )

    _select_junction(state["selected_id"])
    _refresh_all(force=True)

    def _on_disconnect() -> None:
        card_timer.cancel()
        _dispose_3d()

    ui.context.client.on_disconnect(_on_disconnect)
