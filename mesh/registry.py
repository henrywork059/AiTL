"""Explicit module registration and NiceGUI page routing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from nicegui import ui


@dataclass(frozen=True)
class ModuleSpec:
    """Metadata and page renderer for a registered M.E.S.H. module."""

    key: str
    label: str
    route: str
    description: str = ""
    render: Callable[[], None] | None = None


class ModuleRegistry:
    """Explicit registry for M.E.S.H. Core modules and routes."""

    def __init__(self) -> None:
        self._modules: dict[str, ModuleSpec] = {}

    def register(self, spec: ModuleSpec) -> None:
        """Register a module explicitly; reject duplicate keys or routes."""
        if spec.key in self._modules:
            raise ValueError(f"Duplicate module key: {spec.key}")
        if any(existing.route == spec.route for existing in self._modules.values()):
            raise ValueError(f"Duplicate module route: {spec.route}")
        self._modules[spec.key] = spec

    def list_modules(self) -> tuple[ModuleSpec, ...]:
        """Return registered modules in registration order."""
        return tuple(self._modules.values())

    def get(self, key: str) -> ModuleSpec | None:
        """Return a registered module by key."""
        return self._modules.get(key)

    def mount_pages(self) -> None:
        """Bind NiceGUI @ui.page routes for all registered modules."""
        for spec in self._modules.values():
            self._bind_page(spec)

    def _bind_page(self, spec: ModuleSpec) -> None:
        @ui.page(spec.route)
        def _page() -> None:
            if spec.render is not None:
                spec.render()
                return
            _render_skeleton_page(spec, self.list_modules())


def _render_skeleton_page(spec: ModuleSpec, modules: tuple[ModuleSpec, ...]) -> None:
    """Minimal C01 skeleton page; full shell and module UIs are deferred to C02+."""
    with ui.column().classes("w-full max-w-3xl mx-auto p-6 gap-4"):
        ui.label(f"M.E.S.H. Core — {spec.label}").classes("text-2xl font-semibold")
        if spec.description:
            ui.label(spec.description).classes("text-sm text-gray-600")
        with ui.row().classes("gap-3 flex-wrap"):
            for mod in modules:
                ui.link(mod.label, mod.route).classes("text-blue-600 underline")


def register_default_modules(registry: ModuleRegistry) -> None:
    """Register the core M.E.S.H. routes for C01."""
    registry.register(
        ModuleSpec(
            key="home",
            label="Home",
            route="/",
            description="M.E.S.H. Core application skeleton.",
        )
    )
    registry.register(
        ModuleSpec(
            key="simulation",
            label="Simulation",
            route="/simulation",
            description="Simulation module route (UI deferred to C04).",
        )
    )
    registry.register(
        ModuleSpec(
            key="observation",
            label="Observation",
            route="/observation",
            description="Observation module route (UI deferred to C05).",
        )
    )
    registry.register(
        ModuleSpec(
            key="control",
            label="Control",
            route="/control",
            description="Control module route (UI deferred to C06).",
        )
    )
    registry.register(
        ModuleSpec(
            key="settings",
            label="Settings",
            route="/settings",
            description="Settings module route (UI deferred to C07).",
        )
    )
