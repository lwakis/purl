"""Handcrafted, offline landing pages for the seven Purl style presets.

These pages are rendered in mock mode instead of calling an LLM. Each preset
is a self-contained design built on the same Morrow Coffee Roasters copy from
:mod:`app.services.mock_presets.content`.
"""

from __future__ import annotations

from app.presets import PRESETS

PRESET_IDS: tuple[str, ...] = tuple(preset.id for preset in PRESETS)

__all__ = ['PRESET_IDS', 'render_preset_page']


def render_preset_page(preset_id: str, lang: str = 'en') -> str | None:
    """Render the full HTML page for *preset_id*, or ``None`` if unknown."""
    from app.services.template_pages import render_morrow_page

    if preset_id not in PRESET_IDS:
        return None
    return render_morrow_page(preset_id, lang)
