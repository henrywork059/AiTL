"""Shared application shell, navigation, and responsive workspace."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

from nicegui import ui

from mesh.controls import status_badge
from mesh.theme import WORKSPACE_CLASSES, apply_theme

if TYPE_CHECKING:
    from mesh.registry import ModuleSpec


def render_shell(
    active_spec: ModuleSpec,
    modules: tuple[ModuleSpec, ...],
    content_fn: Callable[[], None],
) -> None:
    """Render the shared NiceGUI application shell for any registered page."""
    apply_theme()

    home = active_spec.key == "home"
    drawer = ui.left_drawer(value=not home, bordered=True).classes("bg-white p-3 gap-2")
    with drawer:
        ui.label("Navigation").classes("text-xs font-semibold uppercase tracking-wider text-zinc-500 px-2 py-1")
        with ui.column().classes("w-full gap-1"):
            for mod in modules:
                is_active = mod.route == active_spec.route
                link_classes = (
                    "w-full px-3 py-2 rounded-r-md text-sm font-semibold bg-zinc-100 text-zinc-900 border-l-2 border-orange-600 no-underline"
                    if is_active
                    else "w-full px-3 py-2 rounded-md text-sm text-zinc-600 hover:bg-zinc-50 hover:text-zinc-900 no-underline transition-colors"
                )
                ui.link(mod.label, mod.route).classes(link_classes)

    with ui.header(elevated=False).classes("bg-white text-zinc-900 border-b border-zinc-200 px-4 py-2 items-center justify-between"):
        with ui.row().classes("items-center gap-2.5"):
            ui.button(icon="menu", on_click=drawer.toggle).props("flat round dense size=sm color=dark")
            ui.element("span").classes("inline-block w-2 h-2 rounded-full bg-orange-600")
            ui.label("M.E.S.H.").classes("text-base font-semibold tracking-tight text-zinc-900")
        with ui.row().classes("items-center gap-2"):
            status_badge("City overview" if home else active_spec.label, tone="info")
            if active_spec.key != "settings":
                gear = ui.button(
                    icon="settings",
                    on_click=lambda: ui.run_javascript(
                        "window.open('/settings', 'mesh-settings', 'width=1024,height=760')"
                    ),
                ).props('flat round dense size=sm color=dark aria-label="Open Settings (Ctrl+Shift+S)"')
                gear.tooltip("Settings (Ctrl+Shift+S)")

    ui.add_body_html(
        "<script>"
        "if(!window._meshSettingsKeyBound){"
        "window._meshSettingsKeyBound=1;"
        "document.addEventListener('keydown',function(e){"
        "if(e.ctrlKey&&e.shiftKey&&(e.key==='S'||e.key==='s')){"
        "e.preventDefault();window.open('/settings','mesh-settings','width=1024,height=760');}"
        "});}"
        "</script>"
    )

    with ui.column().classes("w-full gap-2" if home else WORKSPACE_CLASSES):
        content_fn()
