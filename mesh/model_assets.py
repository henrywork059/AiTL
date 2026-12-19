"""Local presentation assets from approved legacy designs. No simulation semantics."""

from __future__ import annotations

from functools import lru_cache
import logging
import math
from pathlib import Path
from typing import Any

from nicegui import ui

MODEL_DIR = Path(__file__).with_name("models")
MODEL_ROUTE = "/mesh-models"
PASSENGER_MODELS = ("LP-H01-R3", "LP-S01-R1", "LP-U01-R1")


@lru_cache(maxsize=8)
def model_url(name: str) -> str | None:
    if (MODEL_DIR / f"{name}.gltf").is_file():
        return f"{MODEL_ROUTE}/{name}.gltf"
    logging.getLogger(__name__).warning("Missing 3D model %s; using procedural fallback", name)
    return None


def road_user_model(kind: str, entity_id: int) -> str | None:
    """Stable visual variants within the existing nominal footprint."""
    name = "pedestrian" if kind == "pedestrian" else PASSENGER_MODELS[entity_id % len(PASSENGER_MODELS)]
    return model_url(name)


class Aspect:
    """One independently coloured lens or group of pedestrian-symbol parts."""

    def __init__(self, parts: list[Any], off: str) -> None:
        self.parts, self.off = parts, off

    def material(self, color: str) -> None:
        for part in self.parts:
            part.material(self.off if color == "#1e293b" else color)


def _symbol(scene: ui.scene, y: float, walking: bool) -> Aspect:
    """TL-01-R1 standing/walking symbol, in the source Y-up signal coordinates."""
    off = "#163d2e" if walking else "#421d22"
    parts = [scene.cylinder(.024, .024, .009, 12).rotate(math.pi / 2, 0, 0)
             .move(0, y + .089, .409).material(off)]
    strokes = (
        ((.012, .052, -.012, -.023), (.008, .038, -.05, .002), (.008, .038, .059, .012),
         (-.012, -.023, .041, -.095), (-.012, -.023, -.069, -.076))
        if walking else
        ((0, .051, 0, -.025), (0, .04, -.048, -.004), (0, .04, .048, -.004),
         (0, -.019, -.029, -.092), (0, -.019, .029, -.092))
    )
    for x1, y1, x2, y2 in strokes:
        dx, dy = x2 - x1, y2 - y1
        parts.append(scene.cylinder(.012, .012, math.hypot(dx, dy), 8)
                     .rotate(0, 0, -math.atan2(dx, dy))
                     .move((x1 + x2) / 2, y + (y1 + y2) / 2, .409).material(off))
    return Aspect(parts, off)


def build_signal(scene: ui.scene, kind: str, x: float, y: float, yaw: float) -> tuple[Aspect, ...]:
    """Mount TL-01-R1 static geometry and live aspects on the existing pavement."""
    url = model_url(f"TL-01-R1-{kind}")
    vehicle = kind == "vehicle"
    with scene.group().move(x, y, .11).rotate(0, 0, yaw):
        # Source Y up / +Z forward maps to Core Z up / -Y forward.
        with scene.group().rotate(math.pi / 2, 0, 0):
            if url:
                scene.gltf(url)
            else:
                h, cy = (3.45, 2.94) if vehicle else (2.80, 2.39)
                scene.cylinder(.065, .065, h, 16).move(0, h / 2, 0).material("#777e80")
                scene.box(.31 if vehicle else .37, .99 if vehicle else .74, .19).move(0, cy, .34).material("#252a2c")
            if vehicle:
                return tuple(
                    Aspect([scene.cylinder(.103, .103, .018, 16).rotate(math.pi / 2, 0, 0)
                            .move(0, 2.94 + dy, .449).material(off)], off)
                    for dy, off in ((.315, "#421d22"), (0, "#4c3519"), (-.315, "#163d2e"))
                )
            return (_symbol(scene, 2.39 + .181, False), _symbol(scene, 2.39 - .181, True))
