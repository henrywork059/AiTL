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
            from mesh.shell import render_shell

            def _content() -> None:
                if spec.render is not None:
                    spec.render()
                    return
                _render_skeleton_page(spec)

            render_shell(spec, self.list_modules(), _content)


def _render_skeleton_page(spec: ModuleSpec) -> None:
    """Minimal placeholder workspace for modules pending functional UI."""
    from mesh.controls import page_header, section_card

    page_header(spec.label, spec.description)
    with section_card("Workspace"):
        ui.label(f"Route: {spec.route}").classes("text-sm text-slate-600")


def register_default_modules(registry: ModuleRegistry) -> None:
    """Register the core M.E.S.H. routes for C01."""
    from mesh.home_page import render_home_page

    registry.register(
        ModuleSpec(
            key="home",
            label="Home",
            route="/",
            description="Isometric miniature city overview with zoom-driven 3D junction view.",
            render=render_home_page,
        )
    )
    from mesh.sim_page import render_simulation_page

    registry.register(
        ModuleSpec(
            key="simulation",
            label="Simulation",
            route="/simulation",
            description="Headless virtual crossing with on-demand 3D rendering.",
            render=render_simulation_page,
        )
    )
    from mesh.obs_page import render_observation_page

    registry.register(
        ModuleSpec(
            key="observation",
            label="Observation",
            route="/observation",
            description="Direct simulation observations and normalized summaries (no AI inference).",
            render=render_observation_page,
        )
    )
    from mesh.control_page import render_control_page

    registry.register(
        ModuleSpec(
            key="control",
            label="Control",
            route="/control",
            description="Virtual-only fixed-time controller with lease validation and occupancy interlocks.",
            render=render_control_page,
        )
    )
    from mesh.settings_page import render_settings_page

    registry.register(
        ModuleSpec(
            key="settings",
            label="Settings",
            route="/settings",
            description="Connection management, module health, and safe recovery.",
            render=render_settings_page,
        )
    )
