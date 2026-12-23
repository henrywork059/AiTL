"""Reusable native NiceGUI controls, status badges, notifications, and dialogs."""

from __future__ import annotations

from typing import Callable, Literal

from nicegui import ui

from mesh.theme import CARD_CLASSES, PAGE_SUBTITLE_CLASSES, PAGE_TITLE_CLASSES, SECTION_TITLE_CLASSES

StatusTone = Literal["neutral", "positive", "warning", "negative", "info"]
NotifyLevel = Literal["info", "positive", "warning", "negative"]

_TONE_COLORS: dict[StatusTone, str] = {
    "neutral": "grey-7",
    "positive": "positive",
    "warning": "warning",
    "negative": "negative",
    "info": "info",
}


def page_header(title: str, subtitle: str = "") -> None:
    """Render a consistent page title and optional subtitle."""
    with ui.column().classes("w-full gap-1"):
        ui.label(title).classes(PAGE_TITLE_CLASSES)
        if subtitle:
            ui.label(subtitle).classes(PAGE_SUBTITLE_CLASSES)


def section_card(title: str = "") -> ui.card:
    """Create a minimalist bordered card with an optional section heading."""
    card = ui.card().classes(CARD_CLASSES)
    if title:
        with card:
            ui.label(title).classes(SECTION_TITLE_CLASSES)
    return card


def action_button(
    label: str,
    on_click: Callable[[], None] | None = None,
    *,
    icon: str | None = None,
    color: str = "primary",
) -> ui.button:
    """Create a standard action button."""
    return ui.button(label, on_click=on_click, icon=icon, color=color).props("unelevated")


def status_badge(label: str, tone: StatusTone = "neutral") -> ui.badge:
    """Render a compact status badge."""
    return ui.badge(label, color=_TONE_COLORS[tone]).classes("text-xs font-medium px-2 py-1")


def notify(message: str, level: NotifyLevel = "info") -> None:
    """Show a consistent NiceGUI toast notification."""
    ui.notify(message, type=level, position="top-right")


def confirm_dialog(
    title: str,
    message: str,
    on_confirm: Callable[[], None],
    *,
    confirm_label: str = "Confirm",
    cancel_label: str = "Cancel",
) -> ui.dialog:
    """Create a reusable confirmation dialog."""
    dialog = ui.dialog()
    with dialog, ui.card().classes("w-full max-w-md p-5 gap-4"):
        ui.label(title).classes(SECTION_TITLE_CLASSES)
        ui.label(message).classes(PAGE_SUBTITLE_CLASSES)
        with ui.row().classes("w-full justify-end gap-2"):
            ui.button(cancel_label, on_click=dialog.close).props("flat")

            def _confirm() -> None:
                dialog.close()
                on_confirm()

            ui.button(confirm_label, on_click=_confirm, color="primary").props("unelevated")
    return dialog


class DisplayUpdates:
    """Page-local suppression of repeated presentation setters."""

    def __init__(self) -> None:
        self._values: dict[tuple[int, str], object] = {}

    def _apply(self, element, field: str, value, setter) -> None:
        key = (element.id, field)
        if key not in self._values or self._values[key] != value:
            setter(value)
            self._values[key] = value

    def text(self, element, value: str) -> None:
        self._apply(element, "text", value, element.set_text)

    def prop(self, element, name: str, value: str) -> None:
        self._apply(element, name, value, lambda v: element.props(f'{name}="{v}"'))

    def visible(self, element, value: bool) -> None:
        self._apply(element, "visible", value, element.set_visibility)
