"""Configurable isometric miniature city layout and static SVG builder (HP01, HP03, HP08, HP09, HP11, HP12)."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math
from html import escape

from core.geometry import DEFAULT_GEOMETRY
from mesh.contracts import ObservationSnapshot
from mesh.model_assets import vehicle_faces, vehicle_model_name


@dataclass(frozen=True)
class JunctionSpec:
    """Configuration for a junction shown in the city overview."""

    junction_id: str
    label: str
    x: float
    y: float
    orientation_deg: float = 0.0
    operational: bool = False
    source_kind: str = "simulation"


@dataclass(frozen=True)
class RoadSegmentSpec:
    """Decorative or approach road segment in city coordinates (meters)."""

    x1: float
    y1: float
    x2: float
    y2: float
    width: float = 7.0


@dataclass(frozen=True)
class BuildingSpec:
    """Deterministic decorative building block in city coordinates."""

    x: float
    y: float
    w: float
    d: float
    h: float
    roof: str = "#e2e8f0"
    left: str = "#cbd5e1"
    right: str = "#94a3b8"


@dataclass(frozen=True)
class CityLayoutConfig:
    """City overview configuration."""

    city_width: float = 240.0
    city_height: float = 180.0
    zoom_min: float = 0.7
    zoom_max: float = 3.5
    zoom_in_threshold: float = 2.2
    zoom_out_threshold: float = 1.8
    overview_interval_s: float = 1.0  # 1 Hz
    selected_interval_s: float = 0.2  # 5 Hz
    scene_interval_s: float = 0.05  # 20 FPS (<= 30 FPS)
    junctions: tuple[JunctionSpec, ...] = ()
    roads: tuple[RoadSegmentSpec, ...] = ()
    buildings: tuple[BuildingSpec, ...] = ()


DEFAULT_CITY_LAYOUT = CityLayoutConfig(
    junctions=(
        JunctionSpec(
            junction_id="J01",
            label="West Midblock Crossing",
            x=-22.0,
            y=0.0,
            orientation_deg=0.0,
            operational=True,
            source_kind="simulation",
        ),
        JunctionSpec(
            junction_id="J02",
            label="East Midblock Crossing",
            x=28.0,
            y=0.0,
            orientation_deg=0.0,
            operational=True,
            source_kind="simulation",
        ),
        JunctionSpec("J03", "Northwest Midblock Crossing", -30.0, 34.0, operational=True),
        JunctionSpec("J04", "Northeast Midblock Crossing", 25.0, 34.0, operational=True),
        JunctionSpec("J05", "South Midblock Crossing", 0.0, -34.0, operational=True),
    ),
    roads=(
        # Main E-W road hosting two independent crossings
        RoadSegmentSpec(-65.0, 0.0, 65.0, 0.0, width=7.0),
        # Perimeter streets with three additional crossings
        RoadSegmentSpec(-65.0, -34.0, 65.0, -34.0, width=7.0),
        RoadSegmentSpec(-65.0, 34.0, 65.0, 34.0, width=7.0),
        RoadSegmentSpec(-58.0, -76.0, -58.0, 76.0, width=5.0),
        RoadSegmentSpec(58.0, -76.0, 58.0, 76.0, width=5.0),
        # Outer decorative network; keep operational approach extents unchanged.
        *(RoadSegmentSpec(-108.0, y, 108.0, y, width=6.0) for y in (-76.0, 76.0)),
        *(RoadSegmentSpec(x, -76.0, x, 76.0, width=6.0) for x in (-108.0, 108.0)),
        *(RoadSegmentSpec(a, y, b, y, width=7.0)
          for y in (-34.0, 0.0, 34.0) for a, b in ((-108.0, -65.0), (65.0, 108.0))),
    ),
    buildings=(
        # Soft-colour procedural blocks north of main road
        BuildingSpec(-38.0, 17.0, 14.0, 10.0, 14.0, "#eef2f6", "#d5dce5", "#bcc6d4"),
        BuildingSpec(-20.0, 18.0, 12.0, 9.0, 22.0, "#f1f5f9", "#d8e2ec", "#b8c7d9"),
        BuildingSpec(-2.0, 19.0, 15.0, 9.0, 10.0, "#f4f1ea", "#dfd8cc", "#c7beb0"),
        BuildingSpec(18.0, 17.0, 13.0, 10.0, 18.0, "#e9f0f4", "#cddbe3", "#b2c5d1"),
        BuildingSpec(36.0, 18.0, 14.0, 9.0, 12.0, "#eef3ef", "#d1ded4", "#b7c9bb"),
        # Soft-colour procedural blocks south of main road
        BuildingSpec(-36.0, -18.0, 13.0, 10.0, 16.0, "#f1f3f5", "#d4dae0", "#b8c1cb"),
        BuildingSpec(-18.0, -19.0, 14.0, 9.0, 11.0, "#eef2f6", "#d3dce6", "#b6c4d4"),
        BuildingSpec(2.0, -18.0, 12.0, 10.0, 20.0, "#f3f0ec", "#ddd6cc", "#c5bcb0"),
        BuildingSpec(20.0, -19.0, 14.0, 9.0, 13.0, "#ebf1f5", "#cfdde6", "#b3c7d4"),
        BuildingSpec(38.0, -18.0, 12.0, 10.0, 17.0, "#eff3f0", "#d3dfd6", "#b8c8bc"),
        # Outer neighbourhoods: deterministic low-rise and mid-rise blocks.
        *(BuildingSpec(x, y, 15.0, 12.0, 10.0 + ((i * 7) % 17))
          for i, (x, y) in enumerate(
              ( (x, y) for y in (-55.0, 55.0) for x in (-90.0, -70.0, -42.0, -20.0, 2.0, 24.0, 44.0, 72.0, 92.0) )
          )),
        *(BuildingSpec(x, y, 14.0, 12.0, 12.0 + ((i * 5) % 13))
          for i, (x, y) in enumerate(
              ( (x, y) for x in (-91.0, -72.0, 72.0, 91.0) for y in (-18.0, 18.0) )
          )),
    ),
)


_ISO_COS, _ISO_SIN = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))


def _iso(x: float, y: float, z: float = 0.0) -> tuple[float, float]:
    """Project city (x, y, z) into fixed isometric SVG coordinates."""
    sx = (x - y) * _ISO_COS * 3.0 + 480.0
    sy = ((x + y) * _ISO_SIN - z) * 3.0 + 260.0
    return (round(sx, 1), round(sy, 1))


def _poly(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x},{y}" for x, y in pts)


def _building_projected_bounds(b: BuildingSpec) -> tuple[float, float, float, float]:
    """Return projected SVG (min_x, min_y, max_x, max_y) for all 8 corners of a building."""
    hw, hd = b.w / 2.0, b.d / 2.0
    # Projection is monotonic along each axis; only the extrema are needed.
    min_x, _ = _iso(b.x - hw, b.y + hd)
    max_x, _ = _iso(b.x + hw, b.y - hd)
    _, min_y = _iso(b.x - hw, b.y - hd, b.h)
    _, max_y = _iso(b.x + hw, b.y + hd)
    return min_x, min_y, max_x, max_y


def _junction_projected_bounds(j: JunctionSpec, pad: float = 8.0) -> tuple[float, float, float, float]:
    """Return projected SVG (min_x, min_y, max_x, max_y) for an operational junction crossing and signal posts."""
    pts = [
        _iso(j.x - 2.2, j.y - 3.6),
        _iso(j.x + 2.2, j.y - 3.6),
        _iso(j.x + 2.2, j.y + 3.6),
        _iso(j.x - 2.2, j.y + 3.6),
        _iso(j.x - 4.2, j.y + 4.0, 3.2),
        _iso(j.x + 4.2, j.y - 4.0, 3.2),
    ]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


def is_building_occluding_junction(b: BuildingSpec, j: JunctionSpec) -> bool:
    """Return True when building b is in front of j in isometric depth and overlaps j's projection."""
    if not j.operational:
        return False
    # The isometric camera looks from positive x and y.
    if b.x + b.y + (b.w + b.d) / 2 <= j.x + j.y:
        return False
    bmin_x, bmin_y, bmax_x, bmax_y = _building_projected_bounds(b)
    jmin_x, jmin_y, jmax_x, jmax_y = _junction_projected_bounds(j)
    return not (bmax_x < jmin_x or bmin_x > jmax_x or bmax_y < jmin_y or bmin_y > jmax_y)


def build_traffic_svg(layout: CityLayoutConfig, j: JunctionSpec, snap: ObservationSnapshot) -> str:
    """Project vehicles and pedestrians into the junction's schematic road stretch."""
    g = DEFAULT_GEOMETRY
    road = next((r for r in layout.roads if r.y1 == r.y2 == j.y
                 and min(r.x1, r.x2) < j.x < max(r.x1, r.x2)), None)
    if road is None:
        return ""
    left, right = min(road.x1, road.x2), max(road.x1, road.x2)
    for other in layout.junctions:
        if other.operational and other.y == j.y:
            midpoint = (other.x + j.x) / 2
            if other.x < j.x:
                left = max(left, midpoint)
            elif other.x > j.x:
                right = min(right, midpoint)

    # Preserve metric geometry around the crossing; compress only the approaches.
    extent = g.road_half + g.vehicle_length / 2
    core = g.crossing_half + g.stop_line_setback + g.vehicle_length
    if min(j.x - left, right - j.x) <= core:
        return ""

    def map_x(x: float) -> float:
        if x < -core:
            return j.x - core + (x + core) * (j.x - left - core) / (extent - core)
        if x > core:
            return j.x + core + (x - core) * (right - j.x - core) / (extent - core)
        return j.x + x

    parts = []
    attrs = f'data-traffic-junction="{escape(j.junction_id, quote=True)}"'
    for vehicle in snap.entities:
        x, y = vehicle.x, vehicle.y
        if x is None or y is None or not math.isfinite(x) or not math.isfinite(y):
            continue
        if vehicle.kind == "pedestrian":
            if abs(x) <= g.crossing_half and abs(y) <= g.total_width / 2:
                wx, wy = j.x + x, j.y + y
                length = vehicle.length if vehicle.length is not None else g.ped_length
                width = vehicle.width if vehicle.width is not None else g.ped_width
                height = vehicle.height if vehicle.height is not None else g.ped_height
                if not all(math.isfinite(v) and v > 0 for v in (length, width, height)):
                    continue
                parts.append(_depth_item(wx - length / 2, wx + length / 2,
                    wy - width / 2, wy + width / 2, height,
                    _pedestrian_silhouette(wx, wy, height), attrs))
            continue
        if vehicle.kind != "vehicle":
            continue
        length = vehicle.length if vehicle.length is not None else g.vehicle_length
        width = vehicle.width if vehicle.width is not None else g.vehicle_width
        height = vehicle.height if vehicle.height is not None else g.vehicle_height
        if not all(math.isfinite(v) for v in (x, y, length, width, height)):
            continue
        if min(length, width, height) <= 0 or abs(x) > g.road_half:
            continue
        if abs(y) + width / 2 > road.width / 2:
            continue
        x1 = max(left, map_x(x - length / 2))
        x2 = min(right, map_x(x + length / 2))
        y1, y2 = j.y + y - width / 2, j.y + y + width / 2
        if x1 >= x2:
            continue
        parts.append(_depth_item(x1, x2, y1, y2, height,
                                 _vehicle_silhouette(vehicle.id, vehicle.lane, x1, x2, y1, y2, height), attrs))
    return "".join(parts)


def _pedestrian_silhouette(x: float, y: float, height: float) -> str:
    """Compact upright schematic, anchored at the observed ground position."""
    px, py = _iso(x, y)
    scale = height / DEFAULT_GEOMETRY.ped_height
    return (
        f'<g transform="translate({px} {py}) scale({scale})">'
        '<ellipse cx="0" cy="0" rx="1.25" ry=".55" fill="#0f172a" opacity=".24"/>'
        '<path d="M-.45 -2.4 L-.65 -.2 M.45 -2.4 L.65 -.2" '
        'stroke="#334155" stroke-width=".65" stroke-linecap="round" fill="none"/>'
        '<path d="M-1.05 -2.2 L-.65 -3.6 L.65 -3.6 L1.05 -2.2" '
        'stroke="#0f766e" stroke-width=".55" stroke-linecap="round" fill="none"/>'
        '<rect x="-.65" y="-3.8" width="1.3" height="1.65" rx=".35" fill="#0f766e"/>'
        '<circle cx="0" cy="-4.45" r=".65" fill="#d6b394" stroke="#475569" stroke-width=".15"/>'
        '</g>'
    )


def _depth_item(x1: float, x2: float, y1: float, y2: float, h: float,
                content: str, attrs: str = "") -> str:
    """Expose each object's metric footprint to the browser's shared depth sorter."""
    bounds = " ".join(str(v) for v in (x1, x2, y1, y2, h))
    return f'<g data-city-bounds="{bounds}" {attrs}>{content}</g>'


def _prism(x1: float, x2: float, y1: float, y2: float, height: float,
           roof: str, left: str, right: str, *, contact_shadow: bool = False) -> str:
    b0, b1, b2 = _iso(x1, y2), _iso(x2, y2), _iso(x2, y1)
    t0, t1, t2, t3 = (_iso(x1, y2, height), _iso(x2, y2, height),
                      _iso(x2, y1, height), _iso(x1, y1, height))
    shadow = ""
    if contact_shadow:
        footprint = _poly([b0, b1, b2, _iso(x1, y1)])
        shadow = (f'<polygon points="{footprint}" fill="#0f172a" stroke="#0f172a" '
                  'stroke-width="1.6" stroke-linejoin="round" opacity=".24"/>')
    return shadow + "".join(
        f'<polygon points="{_poly(points)}" fill="{colour}" stroke="#64748b" stroke-width="0.5"/>'
        for points, colour in (([b0, b1, t1, t0], left), ([b1, b2, t2, t1], right),
                               ([t0, t1, t2, t3], roof))
    )


# Normalized cabin start/end (rear to front), body height and cabin inset.
_VEHICLE_PROFILES = {
    "LP-H01-R3": (.08, .72, .52, .09),
    "LP-S01-R1": (.23, .69, .48, .10),
    "LP-U01-R1": (.06, .79, .55, .07),
    "LP-LG01-R1": (.03, .68, .64, .025),
    "LP-V01-R1": (.03, .96, .30, .025),
    "LP-DB01-R1": (.02, .98, .18, .015),
}


def _vehicle_silhouette(entity_id: int, lane: int, x1: float, x2: float,
                        y1: float, y2: float, height: float) -> str:
    name = vehicle_model_name(entity_id)
    start, end, base, inset = _VEHICLE_PROFILES[name]
    roof, left, right = vehicle_faces(entity_id)
    length, width = x2 - x1, y2 - y1
    def longitudinal(t: float) -> float:
        return x1 + length * (t if lane == 0 else 1 - t)

    a, b = sorted((longitudinal(start), longitudinal(end)))
    c, d = y1 + width * inset, y2 - width * inset
    z = height * base
    body = _prism(x1, x2, y1, y2, z, roof, left, right, contact_shadow=True)

    # The upper cabin sits on the lower body, entirely within the same depth bounds.
    p = lambda x, y, h: _iso(x, y, h)
    def polygon(points, colour):
        return f'<polygon points="{_poly(points)}" fill="{colour}" stroke="#64748b" stroke-width=".35"/>'

    cabin = polygon([p(a,d,z), p(b,d,z), p(b,d,height), p(a,d,height)], left)
    cabin += polygon([p(b,d,z), p(b,c,z), p(b,c,height), p(b,d,height)], right)
    cabin += polygon([p(a,d,height), p(b,d,height), p(b,c,height), p(a,c,height)], roof)

    # Window bands are inset on the visible cabin side; no separate depth objects.
    if name != "LP-LG01-R1":
        bands = ((.12,.40),(.56,.84)) if name == "LP-DB01-R1" else ((.30,.82),)
        wa, wb = a + (b-a)*.08, b - (b-a)*.08
        for low, high in bands:
            lo, hi = z + (height-z)*low, z + (height-z)*high
            cabin += polygon([p(wa,d,lo), p(wb,d,lo), p(wb,d,hi), p(wa,d,hi)], "#334155")
    return body + cabin


@lru_cache(maxsize=4)
def build_city_svg(layout: CityLayoutConfig = DEFAULT_CITY_LAYOUT) -> str:
    """Build static isometric miniature city SVG from CityLayoutConfig."""
    hw, hd = layout.city_width / 2, layout.city_height / 2
    g_pts = [_iso(-hw, -hd), _iso(hw, -hd), _iso(hw, hd), _iso(-hw, hd)]
    bounds = g_pts.copy()
    for b in layout.buildings:
        bx1, by1, bx2, by2 = _building_projected_bounds(b)
        bounds.extend(((bx1, by1), (bx2, by2)))
    x0, y0 = min(x for x, _ in bounds) - 12, min(y for _, y in bounds) - 12
    x1, y1 = max(x for x, _ in bounds) + 12, max(y for _, y in bounds) + 12
    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1-x0} {y1-y0}" '
        'style="width:100%;height:100%;display:block;user-select:none;" '
        'aria-label="M.E.S.H. isometric miniature city">'
    ]

    # Soft ground plane
    parts.append(f'<polygon points="{_poly(g_pts)}" fill="#e9eef2" stroke="#cbd5e1" stroke-width="1.5"/>')

    # Shadows belong to the ground, not the building's foreground layer.
    operational_junctions = tuple(j for j in layout.junctions if j.operational)
    depth_layers = []
    shadows = []
    for idx, b in enumerate(layout.buildings):
        hw, hd = b.w / 2.0, b.d / 2.0
        x1, x2, y1, y2 = b.x - hw, b.x + hw, b.y - hd, b.y + hd
        occluded = any(is_building_occluding_junction(b, j) for j in operational_junctions)
        if not occluded:
            # Northwest sun (315° azimuth, 55° elevation); +x east, +y north.
            # The swept rectangular footprint is a convex hexagon.
            offset = b.h / (math.tan(math.radians(55)) * math.sqrt(2))
            sh = [_iso(x, y) for x, y in (
                (x1, y1), (x1 + offset, y1 - offset),
                (x2 + offset, y1 - offset), (x2 + offset, y2 - offset),
                (x2, y2), (x1, y2),
            )]
            shadows.append(f'<polygon points="{_poly(sh)}" fill="#475569"/>')
        attrs = f'data-building-idx="{idx}" data-occluded="{str(occluded).lower()}"'
        if occluded:
            attrs += ' visibility="hidden"'
        depth_layers.append((b.x + b.y, _depth_item(x1, x2, y1, y2, b.h,
                            _prism(x1, x2, y1, y2, b.h, b.roof, b.left, b.right), attrs)))

    # Draw opaque road surfaces first, then markings clipped away from intersections.
    markings = []
    for road in layout.roads:
        dx = road.x2 - road.x1
        dy = road.y2 - road.y1
        length = math.hypot(dx, dy) or 1.0
        nx = -dy / length * (road.width / 2.0)
        ny = dx / length * (road.width / 2.0)
        r_pts = [
            _iso(road.x1 + nx, road.y1 + ny),
            _iso(road.x2 + nx, road.y2 + ny),
            _iso(road.x2 - nx, road.y2 - ny),
            _iso(road.x1 - nx, road.y1 - ny),
        ]
        parts.append(f'<polygon points="{_poly(r_pts)}" fill="#64748b"/>')
        horizontal = road.y1 == road.y2
        lo, hi = sorted((road.x1, road.x2) if horizontal else (road.y1, road.y2))
        fixed = road.y1 if horizontal else road.x1
        cuts = []
        for cross in layout.roads:
            if horizontal and cross.x1 == cross.x2 and min(cross.y1, cross.y2) <= fixed <= max(cross.y1, cross.y2):
                center = cross.x1
            elif not horizontal and cross.y1 == cross.y2 and min(cross.x1, cross.x2) <= fixed <= max(cross.x1, cross.x2):
                center = cross.y1
            else:
                continue
            cuts.append((center - cross.width / 2, center + cross.width / 2))
        cursor = lo
        for start, end in sorted(cuts) + [(hi, hi)]:
            if start > cursor and cursor < hi:
                stop = min(start, hi)
                c1 = _iso(cursor, fixed) if horizontal else _iso(fixed, cursor)
                c2 = _iso(stop, fixed) if horizontal else _iso(fixed, stop)
                markings.append(
                    f'<line x1="{c1[0]}" y1="{c1[1]}" x2="{c2[0]}" y2="{c2[1]}" '
                    'stroke="#f8fafc" stroke-width="1.2" stroke-dasharray="8 8" opacity="0.7"/>'
                )
            cursor = max(cursor, end)
    # One opacity for the entire shadow layer avoids dark overlapping shadows.
    parts.append('<g opacity="0.22">' + "".join(shadows) + '</g>')
    parts.extend(markings)

    # Miniature signal-controlled midblock crossings, without map pins.
    labels = []
    for j in operational_junctions:
        def rect(x1: float, y1: float, x2: float, y2: float) -> str:
            return _poly([_iso(j.x + x, j.y + y) for x, y in
                          ((x1, y1), (x2, y1), (x2, y2), (x1, y2))])

        jid = escape(j.junction_id, quote=True)
        parts.append(f'<g data-junction-id="{jid}">')
        parts.append(f'<polygon points="{rect(-4.5, -3.5, 4.5, 3.5)}" fill="#64748b"/>')
        for y in (-3, -2, -1, 0, 1, 2):
            parts.append(f'<polygon points="{rect(-2, y, 2, y + 0.55)}" fill="#f8fafc"/>')
        for x, y1, y2 in ((-4, 0, 3.5), (4, -3.5, 0)):
            parts.append(f'<polygon points="{rect(x - 0.15, y1, x + 0.15, y2)}" fill="#f8fafc"/>')
        for x, y in ((-4.2, 4.0), (4.2, -4.0)):
            base, top = _iso(j.x + x, j.y + y), _iso(j.x + x, j.y + y, 3.2)
            signal = (
                f'<line x1="{base[0]}" y1="{base[1]}" x2="{top[0]}" y2="{top[1]}" stroke="#475569" stroke-width="1.5"/>'
                f'<rect x="{top[0]-2}" y="{top[1]-4}" width="4" height="7" rx="1" fill="#334155"/>'
                f'<circle data-signal="{jid}" cx="{top[0]}" cy="{top[1]-0.5}" r="1.6" fill="#94a3b8"/>'
            )
            wx, wy = j.x + x, j.y + y
            depth_layers.append((wx + wy, _depth_item(wx - 0.5, wx + 0.5, wy - 0.5, wy + 0.5, 4.6, signal)))
        parts.append("</g>")
        cx, cy = _iso(j.x, j.y)
        labels.append(
            f'<g data-junction-label="{jid}" transform="translate({cx} {cy-27})" pointer-events="none">'
            '<rect x="-14" y="-8" width="28" height="15" rx="4" fill="#163451"/>'
            f'<text y="3" text-anchor="middle" fill="white" font-size="9" font-weight="600">{jid}</text></g>'
        )

    # Each volume is a sibling so live objects can interleave with static scenery.
    parts.append('<g data-city-depth-layer="1">')
    parts.extend(item for _, item in sorted(depth_layers, key=lambda item: item[0]))
    parts.append("</g>")
    parts.extend(labels)
    # Selection overlay is above scenery, independent of live traffic updates.
    for j in operational_junctions:
        jid = escape(j.junction_id, quote=True)
        corners = [_iso(j.x + x, j.y + y) for x, y in
                   ((-6.8, -5.5), (6.8, -5.5), (6.8, 5.5), (-6.8, 5.5))]
        outline = _poly(corners)
        brackets = []
        for i, (x, y) in enumerate(corners):
            prev, nxt = corners[i - 1], corners[(i + 1) % 4]
            ends = [(round(x + .28 * (p[0] - x), 1),
                     round(y + .28 * (p[1] - y), 1)) for p in (prev, nxt)]
            brackets.append(f'M{ends[0][0]},{ends[0][1]} L{x},{y} L{ends[1][0]},{ends[1][1]}')
        path = " ".join(brackets)
        cx, cy = _iso(j.x, j.y)
        parts.append(
            f'<g data-junction-highlight="{jid}" pointer-events="none" visibility="hidden">'
            f'<polygon points="{outline}" fill="#38bdf8" fill-opacity=".10" '
            'stroke="#0284c7" stroke-opacity=".55" stroke-width="1" vector-effect="non-scaling-stroke"/>'
            f'<path d="{path}" fill="none" stroke="white" stroke-width="5" '
            'stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>'
            f'<path d="{path}" fill="none" stroke="#0284c7" stroke-width="2.5" '
            'stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>'
            f'<g transform="translate({cx} {cy-27})">'
            '<rect x="-17" y="-10" width="34" height="19" rx="5" fill="#0369a1" stroke="white" stroke-width="1.5"/>'
            f'<text y="3" text-anchor="middle" fill="white" font-size="10" font-weight="700">{jid}</text></g></g>'
        )
    parts.append("</svg>")
    return "".join(parts)
