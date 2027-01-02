"""Shared metric geometry for a single Hong Kong-style midblock pedestrian crossing.

Left-hand traffic:
- Lane 0: eastbound (+x), left side is +y (+1.75 m), stop line at x = -4.0 m.
- Lane 1: westbound (-x), left side is -y (-1.75 m), stop line at x = +4.0 m.
- Lane 2: northbound pedestrian (+y), x = -0.8 m, waits at south kerb y = -3.5 m.
- Lane 3: southbound pedestrian (-y), x = +0.8 m, waits at north kerb y = +3.5 m.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class RoadGeometry:
    """Configurable metric defaults (not statutory standards or surveyed dimensions)."""

    road_length: float = 80.0
    lane_width: float = 3.5
    pavement_width: float = 2.5
    crossing_width: float = 4.0
    stop_line_setback: float = 2.0
    vehicle_speed_mps: float = 30.0 / 3.6  # 30 km/h
    pedestrian_speed_mps: float = 1.2
    vehicle_length: float = 4.4
    vehicle_width: float = 1.8
    vehicle_height: float = 1.5
    vehicle_gap: float = 2.0
    ped_length: float = 0.5
    ped_width: float = 0.5
    ped_height: float = 1.7
    ped_gap: float = 0.6
    one_way: bool = False

    @property
    def carriageway_width(self) -> float:
        return self.lane_width if self.one_way else self.lane_width * 2.0

    @property
    def carriageway_half(self) -> float:
        return self.carriageway_width / 2.0

    @property
    def total_width(self) -> float:
        return self.carriageway_width + self.pavement_width * 2.0

    @property
    def road_half(self) -> float:
        return self.road_length / 2.0

    @property
    def crossing_half(self) -> float:
        return self.crossing_width / 2.0

    @property
    def vehicle_stop_progress(self) -> float:
        """Front-bumper progress along the 80 m lane to the stop line."""
        return self.road_half - self.crossing_half - self.stop_line_setback

    @property
    def ped_path_length(self) -> float:
        return self.carriageway_width + 4.0  # start/end 2.0 m onto each pavement

    @property
    def ped_stop_progress(self) -> float:
        """Progress along pedestrian path to the kerb edge before the crossing."""
        return 2.0

    def pose_for(self, lane: int, progress: float) -> tuple[float, float, float]:
        """Return world (x, y, heading_rad) for a lane and progress distance."""
        if lane == 0:  # eastbound (+x); centered in one-way mode, left-hand (+y) otherwise
            y = 0.0 if self.one_way else self.lane_width / 2.0
            return (-self.road_half + progress, y, 0.0)
        if lane == 1:  # westbound (-x), left-hand side (-y)
            if self.one_way:
                raise ValueError("Lane 1 disabled in one_way geometry")
            return (self.road_half - progress, -self.lane_width / 2.0, math.pi)
        if lane == 2:  # northbound pedestrian (+y)
            return (-0.8, -(self.carriageway_half + 2.0) + progress, math.pi / 2.0)
        if lane == 3:  # southbound pedestrian (-y)
            return (0.8, (self.carriageway_half + 2.0) - progress, -math.pi / 2.0)
        raise ValueError(f"Invalid lane: {lane}")

    def is_in_conflict_zone(
        self,
        x: float,
        y: float,
        length: float,
        width: float,
        heading: float,
    ) -> bool:
        """Axis-aligned footprint overlap check with the crossing conflict box."""
        cos_h = abs(math.cos(heading))
        sin_h = abs(math.sin(heading))
        half_x = (length * cos_h + width * sin_h) / 2.0
        half_y = (length * sin_h + width * cos_h) / 2.0
        return (
            (x + half_x > -self.crossing_half)
            and (x - half_x < self.crossing_half)
            and (y + half_y > -self.carriageway_half)
            and (y - half_y < self.carriageway_half)
        )

    def to_dict(self) -> dict[str, float | bool]:
        return {
            "road_length": self.road_length,
            "lane_width": self.lane_width,
            "carriageway_width": self.carriageway_width,
            "pavement_width": self.pavement_width,
            "total_width": self.total_width,
            "crossing_width": self.crossing_width,
            "stop_line_setback": self.stop_line_setback,
            "one_way": self.one_way,
        }


DEFAULT_GEOMETRY = RoadGeometry()
MINIATURE_GEOMETRY = RoadGeometry(one_way=True)
