"""Deterministic path-based virtual crossing with opposing left-hand traffic and spatial occupancy."""

from __future__ import annotations

from dataclasses import dataclass
from random import Random
import time

from .fleet import commercial_vehicle
from .geometry import DEFAULT_GEOMETRY, RoadGeometry
from .signals import (
    DEFAULT_TIMING,
    FAULT_PHASE,
    FixedTimeStateMachine,
    STARTUP_PHASE,
    SignalTimingConfig,
    permissions,
)


@dataclass
class Entity:
    id: int
    kind: str
    lane: int
    position: float  # longitudinal progress along the entity's own path (m)
    x: float = 0.0
    y: float = 0.0
    heading: float = 0.0
    length: float = 4.4
    width: float = 1.8
    height: float = 1.5
    speed: float = 0.0


class World:
    DT = 0.05
    LENGTH = DEFAULT_GEOMETRY.road_length
    STOP = DEFAULT_GEOMETRY.vehicle_stop_progress
    EXIT = DEFAULT_GEOMETRY.road_half + DEFAULT_GEOMETRY.crossing_half

    def __init__(
        self,
        seed: int = 1,
        geometry: RoadGeometry = DEFAULT_GEOMETRY,
        timing: SignalTimingConfig = DEFAULT_TIMING,
    ):
        self.random = Random(seed)
        self.geometry = geometry
        self.tick = 0
        self.entities: list[Entity] = []
        self.next_id = 1
        self.external_phase: str | None = None
        self.external_expires_at: float | None = None
        self.controller = FixedTimeStateMachine(
            timing=timing,
            crossing_distance_m=geometry.carriageway_width,
            walking_speed_mps=geometry.pedestrian_speed_mps,
        )

    @property
    def phase(self) -> str:
        # Fault lockout and startup clearance cannot be bypassed by external commands.
        if self.controller.fault_lockout:
            return FAULT_PHASE
        if self.controller.startup_active:
            return STARTUP_PHASE
        if self.external_phase is not None and self.external_expires_at is not None:
            if time.monotonic() <= self.external_expires_at:
                return self.safe_phase(self.external_phase)
            self.external_phase = None
            self.external_expires_at = None
        return self.safe_phase(self.controller.current_phase)

    def set_external_phase(self, requested: str, expires_at_monotonic: float) -> str:
        if self.controller.fault_lockout:
            return FAULT_PHASE
        if self.controller.startup_active:
            return STARTUP_PHASE
        self.external_phase = requested
        self.external_expires_at = expires_at_monotonic
        return self.safe_phase(requested)

    def safe_phase(self, requested: str) -> str:
        drive, walk = permissions(requested)
        g = self.geometry
        occupied = [
            e
            for e in self.entities
            if g.is_in_conflict_zone(e.x, e.y, e.length, e.width, e.heading)
        ]
        if (drive and any(e.kind == "pedestrian" for e in occupied)) or (
            walk and any(e.kind == "vehicle" for e in occupied)
        ):
            return "all_red_occupancy"
        return requested

    def _spawn(self) -> None:
        if self.tick % 40 != 0 or len(self.entities) >= 60:
            return
        g = self.geometry
        active_lanes = (0, 2, 3) if g.one_way else (0, 1, 2, 3)
        lane = self.random.choice(active_lanes)
        is_ped = lane >= 2
        length = g.ped_length if is_ped else g.vehicle_length
        width = g.ped_width if is_ped else g.vehicle_width
        height = g.ped_height if is_ped else g.vehicle_height
        commercial = None if is_ped else commercial_vehicle(self.next_id)
        if commercial:
            _, length, width, height = commercial
        gap = g.ped_gap if is_ped else g.vehicle_gap
        if any(e.lane == lane and e.position < (length + e.length) / 2 + gap for e in self.entities):
            return
        x, y, heading = g.pose_for(lane, 0.0)
        self.entities.append(
            Entity(
                id=self.next_id,
                kind="pedestrian" if is_ped else "vehicle",
                lane=lane,
                position=0.0,
                x=x,
                y=y,
                heading=heading,
                length=length,
                width=width,
                height=height,
                speed=0.0,
            )
        )
        self.next_id += 1

    def step(self) -> None:
        g = self.geometry
        drive, walk = permissions(self.phase)
        self._spawn()

        active_lanes = (0, 2, 3) if g.one_way else (0, 1, 2, 3)
        for lane in active_lanes:
            is_ped = lane >= 2
            path_len = g.ped_path_length if is_ped else g.road_length
            max_speed = g.pedestrian_speed_mps if is_ped else g.vehicle_speed_mps
            allowed = walk if is_ped else drive
            stop_line = g.ped_stop_progress if is_ped else g.vehicle_stop_progress
            gap = g.ped_gap if is_ped else g.vehicle_gap
            front = None

            for e in sorted(
                (ent for ent in self.entities if ent.lane == lane),
                key=lambda ent: ent.position,
                reverse=True,
            ):
                target = e.position + max_speed * self.DT
                if front is not None:
                    target = min(target, front.position - (front.length + e.length) / 2 - gap)
                # Compare in center coordinates, including pedestrian footprint.
                # A road user already beyond the line must be allowed to clear.
                max_center = stop_line - e.length / 2.0
                if not allowed and e.position <= max_center + 1e-9:
                    target = min(target, max_center)
                new_pos = max(e.position, target)
                e.speed = (new_pos - e.position) / self.DT
                e.position = new_pos
                e.x, e.y, e.heading = g.pose_for(lane, e.position)
                front = e

        self.entities = [
            e
            for e in self.entities
            if e.position < (g.ped_path_length if e.lane >= 2 else g.road_length)
        ]
        # Advance sequential state machine in deterministic simulation time.
        # Hold progression only if conflict zone forces an all_red_occupancy safety hold.
        if self.phase != "all_red_occupancy":
            self.controller.advance(self.DT)
        self.tick += 1

    def snapshot(self) -> dict[str, object]:
        state = self.controller.state_dict()
        effective = self.phase
        state["effective_phase"] = effective
        return {
            "source": "simulation",
            "tick": self.tick,
            "time": self.tick * self.DT,
            "produced_at_monotonic": time.monotonic(),
            "phase": effective,
            "signal_state": state,
            "vehicles": sum(e.kind == "vehicle" for e in self.entities),
            "pedestrians": sum(e.kind == "pedestrian" for e in self.entities),
            "geometry": self.geometry.to_dict(),
            "entities": [vars(e).copy() for e in self.entities],
        }
