"""Deterministic path-based virtual crossing, independent of graphics."""
from dataclasses import dataclass
from random import Random
import time
from .signals import phase_at, permissions

@dataclass
class Entity:
    id: int
    kind: str
    lane: int
    position: float

class World:
    DT = 0.05
    LENGTH = 60.0
    STOP = 25.0
    EXIT = 35.0

    def __init__(self, seed=1):
        self.random = Random(seed)
        self.tick = 0
        self.entities = []
        self.next_id = 1
        self.external_phase: str | None = None
        self.external_expires_at: float | None = None

    @property
    def phase(self):
        if self.external_phase is not None and self.external_expires_at is not None:
            if time.monotonic() <= self.external_expires_at:
                return self.safe_phase(self.external_phase)
            self.external_phase = None
            self.external_expires_at = None
        return self.safe_phase(phase_at(self.tick * self.DT))

    def set_external_phase(self, requested: str, expires_at_monotonic: float) -> str:
        self.external_phase = requested
        self.external_expires_at = expires_at_monotonic
        return self.safe_phase(requested)

    def safe_phase(self, requested):
        drive, walk = permissions(requested)
        occupied = [e for e in self.entities if self.STOP < e.position < self.EXIT]
        if (drive and any(e.lane == 2 for e in occupied)) or (
            walk and any(e.lane != 2 for e in occupied)
        ):
            return "all_red_occupancy"
        return requested

    def step(self):
        drive, walk = permissions(self.phase)
        if self.tick % 40 == 0:
            lane = self.random.randrange(3)
            if len(self.entities) < 60 and not any(
                e.lane == lane and e.position < 5 for e in self.entities
            ):
                self.entities.append(Entity(self.next_id,
                    "pedestrian" if lane == 2 else "vehicle", lane, 0.0))
                self.next_id += 1
        for lane in range(3):
            front = self.LENGTH + 5
            for e in sorted((e for e in self.entities if e.lane == lane),
                            key=lambda e: e.position, reverse=True):
                speed = 1.5 if lane == 2 else 5.0
                allowed = walk if lane == 2 else drive
                target = min(e.position + speed * self.DT, front - 5)
                if not allowed and e.position <= self.STOP:
                    target = min(target, self.STOP)
                e.position = max(e.position, target)
                front = e.position
        self.entities = [e for e in self.entities if e.position < self.LENGTH]
        self.tick += 1

    def snapshot(self):
        return {"source": "simulation", "tick": self.tick,
                "time": self.tick * self.DT,
                "produced_at_monotonic": time.monotonic(),
                "phase": self.phase,
                "vehicles": sum(e.kind == "vehicle" for e in self.entities),
                "pedestrians": sum(e.kind == "pedestrian" for e in self.entities),
                "entities": [vars(e).copy() for e in self.entities]}
