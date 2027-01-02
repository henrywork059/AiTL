"""Reusable metric junction renderer with local model assets and live aspects."""

from __future__ import annotations

import math
from typing import Any

from nicegui import ui

from core.geometry import DEFAULT_GEOMETRY
from mesh.contracts import ObservationSnapshot
from mesh.model_assets import build_signal, detection_class, model_url, road_user_model, vehicle_faces

_OFF = "#1e293b"
_RED = "#ef4444"
_AMBER = "#f59e0b"
_GREEN = "#22c55e"
DEFAULT_CAMERA_POSITION = (0, -26, 20)


def reset_scene_camera(scene: ui.scene) -> None:
    """Restore the default crossing camera without changing simulation state."""
    x, y, z = DEFAULT_CAMERA_POSITION
    scene.move_camera(x=x, y=y, z=z, look_at_x=0, look_at_y=0, look_at_z=0)


def _build_static_road(scene: ui.scene, geometry: Any = DEFAULT_GEOMETRY) -> None:
    """Render road surface, centre line, crossing, stop lines, pavements, kerbs, and tactile paving."""
    g = geometry
    ch = g.carriageway_half
    xh = g.crossing_half

    # Ground / road surface (80 m x carriageway_width)
    scene.box(width=g.road_length, height=g.carriageway_width, depth=0.1).move(0, 0, -0.05).material("#334155")

    # Dashed centre line only for two-way roads (skipping crossing box)
    if not g.one_way:
        x = -g.road_half + 2.0
        while x < g.road_half - 1.0:
            if abs(x) > xh + 1.0:
                scene.box(width=2.0, height=0.12, depth=0.02).move(x, 0, 0.01).material("#f8fafc")
            x += 4.0

    # Zebra crossing stripes across carriageway
    stripe_y = -ch + 0.5
    while stripe_y <= ch - 0.4:
        scene.box(width=g.crossing_width, height=0.45, depth=0.02).move(0, stripe_y, 0.015).material("#e2e8f0")
        stripe_y += 0.9

    # Direction-specific stop lines
    stop_offset = xh + g.stop_line_setback
    if g.one_way:
        scene.box(width=0.35, height=g.lane_width - 0.2, depth=0.02).move(-stop_offset, 0.0, 0.015).material("#f8fafc")
    else:
        scene.box(width=0.35, height=g.lane_width - 0.2, depth=0.02).move(-stop_offset, g.lane_width / 2.0, 0.015).material("#f8fafc")
        scene.box(width=0.35, height=g.lane_width - 0.2, depth=0.02).move(stop_offset, -g.lane_width / 2.0, 0.015).material("#f8fafc")

    # Pavements (north +y, south -y)
    pav_y = ch + g.pavement_width / 2.0
    scene.box(width=g.road_length, height=g.pavement_width, depth=0.16).move(0, pav_y, 0.03).material("#cbd5e1")
    scene.box(width=g.road_length, height=g.pavement_width, depth=0.16).move(0, -pav_y, 0.03).material("#cbd5e1")

    # Kerbs split around dropped kerb opening at x in [-xh, +xh]
    seg_len = g.road_half - xh
    seg_cx = xh + seg_len / 2.0
    for side in (-1.0, 1.0):
        ky = side * (ch + 0.09)
        scene.box(width=seg_len, height=0.18, depth=0.18).move(-seg_cx, ky, 0.04).material("#94a3b8")
        scene.box(width=seg_len, height=0.18, depth=0.18).move(seg_cx, ky, 0.04).material("#94a3b8")
        # Dropped kerb ramp inside crossing width
        scene.box(width=g.crossing_width, height=0.22, depth=0.04).move(0, ky, 0.0).material("#94a3b8")
        # Tactile paving strip behind dropped kerb (two pedestrian waiting areas)
        scene.box(width=g.crossing_width, height=0.6, depth=0.02).move(0, side * (ch + 0.55), 0.12).material("#eab308")


# Derived from mesh/models/MD-01-pole.gltf camera_optic node (matrix y=+2.8):
# local aperture center (-0.068, 2.7337, 0.2222); downward pitch ~6.29 deg below +Z.
MD01_APERTURE_LOCAL = (-0.068, 2.7337, 0.2222)
MD01_PITCH_RAD = math.radians(6.29)
MD01_LENS_CLEARANCE_M = 0.06  # clears camera_glass (z=0.2272) and rain_lip (z=0.2504)
MD01_PREVIEW_DEFAULTS = {
    "width": 480,
    "height": 270,
    "maxFps": 15,
    "hfovDeg": 90.0,
}


def md01_placements(geometry: Any = DEFAULT_GEOMETRY) -> tuple[tuple[str, float, float, float], ...]:
    """Return Position B (label, x, y, yaw) for MD-01 devices using shared geometry.

    J01 miniature (`one_way=True`) mounts a single MD-01 A device downstream of the
    crossing on the south pavement, facing upstream (-x) across the pedestrian
    crossing, stop line, and incoming eastbound traffic/queue (DU-F04-R1).
    """
    g = geometry
    ch = g.carriageway_half
    if g.one_way:
        x = g.crossing_half + 1.0
        y = -(ch + 1.0)
        target_x = -g.crossing_half
        target_y = 0.0
        yaw = math.atan2(target_x - x, -(target_y - y))
        return (("MD-01 A", x, y, yaw),)
    out: list[tuple[str, float, float, float]] = []
    for label, side in (("MD-01 A", -1), ("MD-01 B", 1)):
        x, y = side * (g.crossing_half + 1.0), -side * (ch + 1.0)
        target_y = -side * (ch - 1.0)
        yaw = math.atan2(-x, y - target_y)
        out.append((label, x, y, yaw))
    return tuple(out)


def md01_camera_specs(
    *,
    geometry: Any = DEFAULT_GEOMETRY,
    width: int = MD01_PREVIEW_DEFAULTS["width"],
    height: int = MD01_PREVIEW_DEFAULTS["height"],
    max_fps: int = MD01_PREVIEW_DEFAULTS["maxFps"],
    hfov_deg: float = MD01_PREVIEW_DEFAULTS["hfovDeg"],
) -> list[dict[str, Any]]:
    """Derive world-space optical camera poses from the MD-01 mounting transforms."""
    aspect = width / height
    vfov_deg = math.degrees(2.0 * math.atan(math.tan(math.radians(hfov_deg) / 2.0) / aspect))
    lx, ly, lz = MD01_APERTURE_LOCAL
    cos_p, sin_p = math.cos(MD01_PITCH_RAD), math.sin(MD01_PITCH_RAD)
    specs: list[dict[str, Any]] = []
    for label, x, y, yaw in md01_placements(geometry):
        cos_y, sin_y = math.cos(yaw), math.sin(yaw)
        # Transform local glTF (Y-up, +Z forward) through Rx(+pi/2) then Rz(yaw) + (x, y, 0.11).
        dx = cos_p * sin_y
        dy = -cos_p * cos_y
        dz = -sin_p
        ox = x + lx * cos_y + lz * sin_y + dx * MD01_LENS_CLEARANCE_M
        oy = y + lx * sin_y - lz * cos_y + dy * MD01_LENS_CLEARANCE_M
        oz = 0.11 + ly + dz * MD01_LENS_CLEARANCE_M
        specs.append({
            "label": label,
            "pos": [round(ox, 4), round(oy, 4), round(oz, 4)],
            "target": [round(ox + dx * 10.0, 4), round(oy + dy * 10.0, 4), round(oz + dz * 10.0, 4)],
            "vfovDeg": round(vfov_deg, 3),
            "width": width,
            "height": height,
            "maxFps": max_fps,
        })
    return specs


def _build_signals(
    scene: ui.scene,
    geometry: Any = DEFAULT_GEOMETRY,
) -> tuple[list[tuple[Any, Any, Any]], list[tuple[Any, Any]]]:
    """Place approved signal models facing their respective approaches."""
    g = geometry
    ch = g.carriageway_half
    stop = g.crossing_half + g.stop_line_setback + .5
    veh_lamps = [build_signal(scene, "vehicle", -stop, ch + .4, -math.pi / 2)]
    if not g.one_way:
        veh_lamps.append(build_signal(scene, "vehicle", stop, -ch - .4, math.pi / 2))
    ped_lamps = [
        build_signal(scene, "pedestrian", g.crossing_half + .35, ch + .45, 0),
        build_signal(scene, "pedestrian", -g.crossing_half - .35, -ch - .45, math.pi),
    ]
    # Static presentation devices: beside signal approaches, facing the crossing.
    url = model_url("MD-01-pole")
    if url:
        for _, x, y, yaw in md01_placements(g):
            with scene.group().move(x, y, .11).rotate(0, 0, yaw):
                with scene.group().rotate(math.pi / 2, 0, 0):
                    scene.gltf(url)
    _update_signal_colors("all_red", veh_lamps, ped_lamps)
    return veh_lamps, ped_lamps


def _update_signal_colors(
    phase: str,
    veh_lamps: list[tuple[Any, Any, Any]],
    ped_lamps: list[tuple[Any, Any]],
    *,
    elapsed_in_stage_s: float = 0.0,
) -> None:
    from core.signals import signal_aspects

    asp = signal_aspects(phase, elapsed_in_stage_s=elapsed_in_stage_s, live=True)
    vr = _RED if asp["vehicle_red"] else _OFF
    va = _AMBER if asp["vehicle_amber"] else _OFF
    vg = _GREEN if asp["vehicle_green"] else _OFF
    for r_lamp, a_lamp, g_lamp in veh_lamps:
        r_lamp.material(vr)
        a_lamp.material(va)
        g_lamp.material(vg)

    pr = _RED if asp["ped_red"] else _OFF
    pg = _GREEN if asp["ped_green"] else _OFF
    for pr_lamp, pg_lamp in ped_lamps:
        pr_lamp.material(pr)
        pg_lamp.material(pg)


def sync_scene_entities(
    scene: ui.scene,
    snap: ObservationSnapshot,
    veh_lamps: list[tuple[Any, Any, Any]],
    ped_lamps: list[tuple[Any, Any]],
    entity_nodes: dict[int, Any],
    *,
    previous: ObservationSnapshot | None = None,
) -> None:
    """Synchronize live entities and skip unchanged signal/pose updates."""
    sig = snap.signal_state if isinstance(snap.signal_state, dict) else {}
    old_sig = previous.signal_state if (previous is not None and isinstance(previous.signal_state, dict)) else {}
    elapsed = float(sig.get("stage_elapsed_s", 0.0)) if isinstance(sig.get("stage_elapsed_s"), (int, float)) else 0.0
    asp = sig.get("aspects") if isinstance(sig.get("aspects"), dict) else {}
    old_asp = old_sig.get("aspects") if isinstance(old_sig.get("aspects"), dict) else {}
    if (
        previous is None
        or previous.phase != snap.phase
        or asp.get("ped_lit") != old_asp.get("ped_lit")
        or asp.get("vehicle_amber") != old_asp.get("vehicle_amber")
    ):
        _update_signal_colors(snap.phase, veh_lamps, ped_lamps, elapsed_in_stage_s=elapsed)
    previous_entities = {e.id: e for e in previous.entities} if previous else {}

    active_ids = {e.id for e in snap.entities}
    for stale_id in list(entity_nodes.keys()):
        if stale_id not in active_ids:
            entity_nodes[stale_id].delete()
            del entity_nodes[stale_id]

    g = DEFAULT_GEOMETRY
    for ent in snap.entities:
        x = ent.x if ent.x is not None else ent.position - g.road_half
        y = ent.y if ent.y is not None else 0.0
        heading = ent.heading if ent.heading is not None else 0.0
        length = ent.length if ent.length is not None else (g.ped_length if ent.kind == "pedestrian" else g.vehicle_length)
        width = ent.width if ent.width is not None else (g.ped_width if ent.kind == "pedestrian" else g.vehicle_width)
        height = ent.height if ent.height is not None else (g.ped_height if ent.kind == "pedestrian" else g.vehicle_height)
        node = entity_nodes.get(ent.id)
        old = previous_entities.get(ent.id)
        if node is not None and old is not None:
            if (old.kind, old.length, old.width, old.height) != (ent.kind, ent.length, ent.width, ent.height):
                node.delete()
                node = None
            elif (old.x, old.y, old.heading, old.position) == (ent.x, ent.y, ent.heading, ent.position):
                continue
        url = road_user_model(ent.kind, ent.id)
        ground = .11 if ent.kind == "pedestrian" and abs(y) > g.carriageway_half else .025
        z = ground if url else ground + height / 2
        if node is None:
            if url:
                # glTF is normalized X forward/Y up; scale to the authoritative dimensions.
                node = scene.gltf(url).scale(length, height, width)
            else:
                color = vehicle_faces(ent.id)[0] if ent.kind == "vehicle" else "#16a34a"
                node = scene.box(width=length, height=width, depth=height).material(color)
            entity_nodes[ent.id] = node
        node.move(x, y, z)
        node.rotate(math.pi / 2 if url else 0, 0, heading)


def build_detection_items(snap: ObservationSnapshot) -> list[dict[str, Any]]:
    """Build source-tagged simulated tracking box records from an authoritative snapshot.

    No confidence scores or invented classes are emitted (HP19.02).
    """
    g = DEFAULT_GEOMETRY
    items: list[dict[str, Any]] = []
    for ent in snap.entities:
        x = ent.x if ent.x is not None else ent.position - g.road_half
        y = ent.y if ent.y is not None else 0.0
        heading = ent.heading if ent.heading is not None else 0.0
        length = ent.length if ent.length is not None else (g.ped_length if ent.kind == "pedestrian" else g.vehicle_length)
        width = ent.width if ent.width is not None else (g.ped_width if ent.kind == "pedestrian" else g.vehicle_width)
        height = ent.height if ent.height is not None else (g.ped_height if ent.kind == "pedestrian" else g.vehicle_height)
        ground = .11 if ent.kind == "pedestrian" and abs(y) > g.carriageway_half else .025
        cls, color, text_color = detection_class(ent.kind, ent.id)
        items.append({
            "id": ent.id,
            "cls": cls,
            "label": f"{cls} · ID {ent.id:03d}",
            "color": color,
            "textColor": text_color,
            "x": x,
            "y": y,
            "z": ground + height / 2.0,
            "length": length,
            "width": width,
            "height": height,
            "heading": heading,
        })
    return items
