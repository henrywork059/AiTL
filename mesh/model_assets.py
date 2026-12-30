"""Local presentation assets from approved legacy designs. No simulation semantics."""

from __future__ import annotations

import base64
import json
from functools import lru_cache
import logging
import math
from pathlib import Path
from typing import Any

from core.fleet import commercial_vehicle
from nicegui import ui
from fastapi import HTTPException, Response

MODEL_DIR = Path(__file__).with_name("models")
MODEL_ROUTE = "/mesh-models"
PASSENGER_MODELS = ("LP-H01-R3", "LP-S01-R1", "LP-U01-R1")


# Original body vertex colours (linear RGB bytes); other materials stay intact.
BODY_COLORS = dict(zip(PASSENGER_MODELS, ((9, 49, 152), (36, 66, 99), (49, 96, 134))))
PAINT_COLORS = {
    "white": (210, 210, 210), "black": (7, 8, 10),
    "silver": (100, 108, 118), "blue": (9, 49, 152),
    "red": (120, 7, 10), "green": (22, 48, 25),
}


@lru_cache(maxsize=18)
def vehicle_variant(name: str, paint: str) -> str:
    """Recolour only body vertices, sharing the original mesh on disk."""
    original = BODY_COLORS[name]
    replacement = PAINT_COLORS[paint]
    model = json.loads((MODEL_DIR / f"{name}.gltf").read_text(encoding="utf-8"))
    accessor = model["accessors"][model["meshes"][0]["primitives"][0]["attributes"]["COLOR_0"]]
    view = model["bufferViews"][accessor["bufferView"]]
    buffer = model["buffers"][view["buffer"]]
    prefix, encoded = buffer["uri"].split(",", 1)
    data = bytearray(base64.b64decode(encoded))
    start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    stride = view.get("byteStride", 4)
    for offset in range(start, start + accessor["count"] * stride, stride):
        if tuple(data[offset:offset + 3]) == original:
            data[offset:offset + 3] = bytes(replacement)
    buffer["uri"] = prefix + "," + base64.b64encode(data).decode("ascii")
    return json.dumps(model, separators=(",", ":"))


def mount_vehicle_variants(app: Any) -> None:
    @app.get("/mesh-vehicle/{name}/{paint}.gltf")
    def get_variant(name: str, paint: str) -> Response:
        if name not in BODY_COLORS or paint not in PAINT_COLORS or not model_url(name):
            raise HTTPException(status_code=404)
        return Response(vehicle_variant(name, paint), media_type="model/gltf+json",
                        headers={"Cache-Control": "public, max-age=3600"})


@lru_cache(maxsize=12)
def model_url(name: str) -> str | None:
    if (MODEL_DIR / f"{name}.gltf").is_file():
        return f"{MODEL_ROUTE}/{name}.gltf"
    logging.getLogger(__name__).warning("Missing 3D model %s; using procedural fallback", name)
    return None


def passenger_paint(entity_id: int) -> str:
    return tuple(PAINT_COLORS)[(entity_id // len(PASSENGER_MODELS)) % len(PAINT_COLORS)]


@lru_cache(maxsize=9)
def _paint_faces(rgb: tuple[int, int, int]) -> tuple[str, str, str]:
    # Convert linear glTF vertex colours to display sRGB, with isometric shading.
    def face(light: float) -> str:
        def channel(v: int) -> int:
            x = min(1.0, v / 255 * light)
            return round(255 * (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055))
        return "#" + "".join(f"{channel(v):02x}" for v in rgb)
    return face(1.0), face(.75), face(.48)


def vehicle_faces(entity_id: int) -> tuple[str, str, str]:
    commercial = commercial_vehicle(entity_id)
    if commercial:
        # Representative schematic colours; original multicolour liveries remain in 3D.
        rgb = {"LP-DB01-R1": (180, 150, 85), "LP-V01-R1": (209, 188, 134),
               "LP-LG01-R1": (210, 210, 210)}[commercial[0]]
    else:
        rgb = PAINT_COLORS[passenger_paint(entity_id)]
    return _paint_faces(rgb)


def vehicle_model_name(entity_id: int) -> str:
    commercial = commercial_vehicle(entity_id)
    return commercial[0] if commercial else PASSENGER_MODELS[entity_id % len(PASSENGER_MODELS)]


def road_user_model(kind: str, entity_id: int) -> str | None:
    """Stable visual variants within the existing nominal footprint."""
    if kind == "pedestrian":
        return model_url("pedestrian")
    name = vehicle_model_name(entity_id)
    if name not in PASSENGER_MODELS:
        url = model_url(name)
        # Invalidate browser/loader caches for the corrected Hong Kong minibus asset.
        return f"{url}?livery=hk-green-r2" if url and name == "LP-V01-R1" else url
    paint = passenger_paint(entity_id)
    return f"/mesh-vehicle/{name}/{paint}.gltf" if model_url(name) else None


# HP19.02 class labels and contrasting badge colours for existing simulation assets.
# Emergency slot is reserved for future support without inventing simulation entities.
DETECTION_STYLES: dict[str, tuple[str, str]] = {
    "Car": ("#16a34a", "#ffffff"),
    "SUV": ("#16a34a", "#ffffff"),
    "Bus": ("#ea580c", "#ffffff"),
    "Minibus": ("#ea580c", "#ffffff"),
    "Truck": ("#eab308", "#0f172a"),
    "Pedestrian": ("#2563eb", "#ffffff"),
    "Emergency": ("#dc2626", "#ffffff"),
}

_MODEL_DETECTION_CLASS: dict[str, str] = {
    "LP-H01-R3": "Car",
    "LP-S01-R1": "Car",
    "LP-U01-R1": "SUV",
    "LP-DB01-R1": "Bus",
    "LP-V01-R1": "Minibus",
    "LP-LG01-R1": "Truck",
}


def detection_class(kind: str, entity_id: int) -> tuple[str, str, str]:
    """Return (class_name, outline_color, text_color) for an existing entity."""
    if kind == "pedestrian":
        cls = "Pedestrian"
    else:
        cls = _MODEL_DETECTION_CLASS.get(vehicle_model_name(entity_id), "Car")
    color, text_color = DETECTION_STYLES[cls]
    return cls, color, text_color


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
