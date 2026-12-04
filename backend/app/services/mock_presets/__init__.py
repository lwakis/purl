"""Handcrafted, offline landing pages for the seven Purl style presets.

These pages are rendered in mock mode instead of calling an LLM. Each preset
is a self-contained design built on the same Morrow Coffee Roasters copy from
:mod:`app.services.mock_presets.content`.
"""

from __future__ import annotations

from collections.abc import Callable

from . import brutalist, editorial, minimal, playful, retro, swiss, warm

PRESET_IDS: tuple[str, ...] = (
    'swiss',
    'editorial',
    'brutalist',
    'minimal',
    'warm',
    'playful',
    'retro',
)

_RENDERERS: dict[str, Callable[[str], str]] = {
    'swiss': swiss.render,
    'editorial': editorial.render,
    'brutalist': brutalist.render,
    'minimal': minimal.render,
    'warm': warm.render,
    'playful': playful.render,
    'retro': retro.render,
}

__all__ = ['PRESET_IDS', 'render_preset_page']


def render_preset_page(preset_id: str, lang: str = 'en') -> str | None:
    """Render the full HTML page for *preset_id*, or ``None`` if unknown."""
    renderer = _RENDERERS.get(preset_id)
    if renderer is None:
        return None
    code = 'ru' if str(lang or '').strip().lower().startswith('ru') else 'en'
    return renderer(code)
