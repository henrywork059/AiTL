"""Configurable isometric miniature city layout and static SVG builder (HP01, HP03, HP08, HP09, HP11, HP12)."""

from __future__ import annotations

from dataclasses import dataclass
import math

from core.geometry import DEFAULT_GEOMETRY
from mesh.contracts import ObservationSnapshot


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

    city_width: float = 160.0
    city_height: float = 120.0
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
    ),
    roads=(
        # Main E-W road hosting both independent crossings
        RoadSegmentSpec(-65.0, 0.0, 65.0, 0.0, width=7.0),
        # Decorative non-operational surrounding perimeter streets
        RoadSegmentSpec(-65.0, -34.0, 65.0, -34.0, width=5.0),
        RoadSegmentSpec(-65.0, 34.0, 65.0, 34.0, width=5.0),
        RoadSegmentSpec(-58.0, -38.0, -58.0, 38.0, width=5.0),
        RoadSegmentSpec(58.0, -38.0, 58.0, 38.0, width=5.0),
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
    ),
)


def _iso(x: float, y: float, z: float = 0.0) -> tuple[float, float]:
    """Project city (x, y, z) into fixed isometric SVG coordinates."""
    angle = math.radians(30.0)
    sx = (x - y) * math.cos(angle) * 3.0 + 480.0
    sy = ((x + y) * math.sin(angle) - z) * 3.0 + 260.0
    return (round(sx, 1), round(sy, 1))


def _poly(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x},{y}" for x, y in pts)


def _building_projected_bounds(b: BuildingSpec) -> tuple[float, float, float, float]:
    """Return projected SVG (min_x, min_y, max_x, max_y) for all 8 corners of a building."""
    hw, hd = b.w / 2.0, b.d / 2.0
    corners = [
        _iso(b.x - hw, b.y - hd, 0),
        _iso(b.x + hw, b.y - hd, 0),
        _iso(b.x + hw, b.y + hd, 0),
        _iso(b.x - hw, b.y + hd, 0),
        _iso(b.x - hw, b.y - hd, b.h),
        _iso(b.x + hw, b.y - hd, b.h),
        _iso(b.x + hw, b.y + hd, b.h),
        _iso(b.x - hw, b.y + hd, b.h),
    ]
    xs = [p[0] for p in corners]
    ys = [p[1] for p in corners]
    return (min(xs), min(ys), max(xs), max(ys))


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
    # Depth order matches painter's sort: larger (x + y) is closer to the viewer.
    if (b.x + b.y) <= (j.x + j.y):
        return False
    bmin_x, bmin_y, bmax_x, bmax_y = _building_projected_bounds(b)
    jmin_x, jmin_y, jmax_x, jmax_y = _junction_projected_bounds(j)
    return not (bmax_x < jmin_x or bmin_x > jmax_x or bmax_y < jmin_y or bmin_y > jmax_y)


def build_vehicle_svg(layout: CityLayoutConfig, j: JunctionSpec, snap: ObservationSnapshot) -> str:
    """Keep each independent world on its side of the midpoint between crossings."""
    left, right = -DEFAULT_GEOMETRY.road_half, DEFAULT_GEOMETRY.road_half
    for other in layout.junctions:
        if other.operational and other.y == j.y:
            midpoint = (other.x - j.x) / 2
            if midpoint < 0:
                left = max(left, midpoint)
            elif midpoint > 0:
                right = min(right, midpoint)

    parts = ['<svg viewBox="0 0 960 520" style="display:block;width:100%;height:100%" aria-hidden="true" '
             'stroke="#334155" stroke-width="0.7" stroke-linejoin="round">']
    half = DEFAULT_GEOMETRY.vehicle_length / 2
    w = DEFAULT_GEOMETRY.vehicle_width / 2
    for vehicle in snap.entities:
        x, y = vehicle.x, vehicle.y
        if vehicle.kind != "vehicle" or x is None or y is None:
            continue
        if not left + half <= x <= right - half or not math.isfinite(y):
            continue
        points = _poly([_iso(j.x + x + dx, j.y + y + dy) for dx, dy in
                        ((-half, -w), (half, -w), (half, w), (-half, w))])
        colour = "#7dd3fc" if vehicle.lane == 0 else "#fdba74"
        parts.append(f'<polygon points="{points}" fill="{colour}"/>')
    parts.append("</svg>")
    return "".join(parts)


def build_city_svg(layout: CityLayoutConfig = DEFAULT_CITY_LAYOUT) -> str:
    """Build static isometric miniature city SVG from CityLayoutConfig."""
    parts: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 520" '
        'style="width:100%;height:100%;display:block;user-select:none;" '
        'aria-label="M.E.S.H. isometric miniature city">'
    ]

    # Soft ground plane
    g_pts = [_iso(-72, -46), _iso(72, -46), _iso(72, 46), _iso(-72, 46)]
    parts.append(f'<polygon points="{_poly(g_pts)}" fill="#e9eef2" stroke="#cbd5e1" stroke-width="1.5"/>')

    # Decorative roads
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
        parts.append(f'<polygon points="{_poly(r_pts)}" fill="#64748b" opacity="0.92"/>')
        c1, c2 = _iso(road.x1, road.y1), _iso(road.x2, road.y2)
        parts.append(
            f'<line x1="{c1[0]}" y1="{c1[1]}" x2="{c2[0]}" y2="{c2[1]}" '
            'stroke="#f8fafc" stroke-width="1.2" stroke-dasharray="8 8" opacity="0.7"/>'
        )

    operational_junctions = tuple(j for j in layout.junctions if j.operational)

    # Painter's sort buildings back-to-front by (x + y).
    # Occluding buildings are hidden in place (never repositioned, resized, or deleted).
    for idx, b in enumerate(sorted(layout.buildings, key=lambda item: item.x + item.y)):
        hw, hd = b.w / 2.0, b.d / 2.0
        occluded = any(is_building_occluding_junction(b, j) for j in operational_junctions)
        vis_style = "visibility:hidden;" if occluded else "visibility:visible;"
        parts.append(f'<g data-building-idx="{idx}" data-occluded="{str(occluded).lower()}" style="{vis_style}">')

        # Subtle shadow
        sh = [
            _iso(b.x - hw + 2.5, b.y - hd + 2.5),
            _iso(b.x + hw + 2.5, b.y - hd + 2.5),
            _iso(b.x + hw + 2.5, b.y + hd + 2.5),
            _iso(b.x - hw + 2.5, b.y + hd + 2.5),
        ]
        parts.append(f'<polygon points="{_poly(sh)}" fill="#94a3b8" opacity="0.22"/>')

        b0 = _iso(b.x - hw, b.y + hd, 0)
        b1 = _iso(b.x + hw, b.y + hd, 0)
        b2 = _iso(b.x + hw, b.y - hd, 0)
        t0 = _iso(b.x - hw, b.y + hd, b.h)
        t1 = _iso(b.x + hw, b.y + hd, b.h)
        t2 = _iso(b.x + hw, b.y - hd, b.h)
        t3 = _iso(b.x - hw, b.y - hd, b.h)

        parts.append(f'<polygon points="{_poly([b0, b1, t1, t0])}" fill="{b.left}" stroke="#94a3b8" stroke-width="0.6"/>')
        parts.append(f'<polygon points="{_poly([b1, b2, t2, t1])}" fill="{b.right}" stroke="#94a3b8" stroke-width="0.6"/>')
        parts.append(f'<polygon points="{_poly([t0, t1, t2, t3])}" fill="{b.roof}" stroke="#cbd5e1" stroke-width="0.6"/>')
        parts.append("</g>")

    # Miniature signal-controlled midblock crossings, without map pins.
    for j in operational_junctions:
        def rect(x1: float, y1: float, x2: float, y2: float) -> str:
            return _poly([_iso(j.x + x, j.y + y) for x, y in
                          ((x1, y1), (x2, y1), (x2, y2), (x1, y2))])

        parts.append(f'<g data-junction-id="{j.junction_id}">')
        parts.append(f'<polygon points="{rect(-4.5, -3.5, 4.5, 3.5)}" fill="#64748b"/>')
        for y in (-3, -2, -1, 0, 1, 2):
            parts.append(f'<polygon points="{rect(-2, y, 2, y + 0.55)}" fill="#f8fafc"/>')
        for x, y1, y2 in ((-4, 0, 3.5), (4, -3.5, 0)):
            parts.append(f'<polygon points="{rect(x - 0.15, y1, x + 0.15, y2)}" fill="#f8fafc"/>')
        for x, y in ((-4.2, 4.0), (4.2, -4.0)):
            base, top = _iso(j.x + x, j.y + y), _iso(j.x + x, j.y + y, 3.2)
            parts.append(f'<line x1="{base[0]}" y1="{base[1]}" x2="{top[0]}" y2="{top[1]}" stroke="#475569" stroke-width="1.5"/>')
            parts.append(f'<rect x="{top[0]-2}" y="{top[1]-4}" width="4" height="7" rx="1" fill="#334155"/>')
        parts.append("</g>")

    parts.append("</svg>")
    return "".join(parts)
