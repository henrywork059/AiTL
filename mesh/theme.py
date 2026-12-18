"""Shared theme and typography constants for M.E.S.H. Core."""

from __future__ import annotations

from nicegui import ui

PALETTE = {
    "primary": "#1E3A5F",
    "secondary": "#475569",
    "accent": "#0284C7",
    "positive": "#15803D",
    "negative": "#B91C1C",
    "warning": "#B45309",
    "info": "#0369A1",
}

PAGE_TITLE_CLASSES = "text-2xl font-semibold tracking-tight text-slate-900"
PAGE_SUBTITLE_CLASSES = "text-sm text-slate-600"
SECTION_TITLE_CLASSES = "text-base font-medium text-slate-800"
CARD_CLASSES = "w-full p-4 border border-slate-200 shadow-none bg-white"
WORKSPACE_CLASSES = "w-full max-w-6xl mx-auto p-4 sm:p-6 gap-4"


def apply_theme() -> None:
    """Apply shared NiceGUI color palette for the current page."""
    ui.colors(**PALETTE)
