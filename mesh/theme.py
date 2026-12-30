"""Shared Carbon & Orange theme and Lato typography constants for M.E.S.H. Core (V01–V06)."""

from __future__ import annotations

from nicegui import ui

PALETTE = {
    "primary": "#18181B",    # Carbon
    "secondary": "#475569",  # Muted slate
    "accent": "#EA580C",     # Orange (branding & selection only)
    "positive": "#15803D",   # Healthy / live green
    "negative": "#B91C1C",   # Failure / offline red
    "warning": "#B45309",    # Warning / stale amber
    "info": "#0369A1",       # Neutral info
}

PAGE_TITLE_CLASSES = "text-2xl font-semibold tracking-tight text-zinc-900"
PAGE_SUBTITLE_CLASSES = "text-sm text-zinc-500"
SECTION_TITLE_CLASSES = "text-base font-medium text-zinc-800"
CARD_CLASSES = "w-full p-4 border border-zinc-200 rounded-xl shadow-none bg-white transition-colors"
WORKSPACE_CLASSES = "w-full max-w-6xl mx-auto p-4 sm:p-6 gap-4"


def apply_theme() -> None:
    """Apply shared Carbon & Orange palette and Lato typography for the current page."""
    ui.colors(**PALETTE)
    ui.add_head_html(
        "<style>"
        "body{font-family:'Lato',system-ui,-apple-system,'Segoe UI',sans-serif;background:#fafafa;color:#18181b;}"
        ".q-tab--active{color:#ea580c!important;}"
        ".q-tab__indicator{background:#ea580c!important;}"
        ":focus-visible{outline:2px solid #ea580c;outline-offset:2px;}"
        "::-webkit-scrollbar{width:6px;height:6px;}"
        "::-webkit-scrollbar-track{background:transparent;}"
        "::-webkit-scrollbar-thumb{background:#cbd5e1;border-radius:999px;}"
        "::-webkit-scrollbar-thumb:hover{background:#94a3b8;}"
        "</style>"
    )
