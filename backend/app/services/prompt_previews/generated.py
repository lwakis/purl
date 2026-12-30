"""Dispatch parametric previews for the full prompt library."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from app.services.prompt_library import PROMPT_TEMPLATES
from app.services.prompt_previews.archetypes_a import (
    render_auth,
    render_form,
    render_landing,
    render_mega_footer,
    render_pricing,
    render_settings,
    render_waitlist,
)
from app.services.prompt_previews.archetypes_b import (
    render_dashboard,
    render_ecommerce,
    render_editorial,
)
from app.services.prompt_previews.archetypes_c import (
    render_chat,
    render_email,
    render_mobile,
    render_onboarding,
)
from app.services.prompt_previews.archetypes_d import (
    render_animation,
    render_component,
    render_style,
)
from app.services.prompt_previews.gen_core import brand_name, build_theme, flavor

_RENDERERS: dict[str, Callable[[dict[str, Any], dict[str, Any], str, dict[str, str]], str]] = {
    'landing': render_landing,
    'pricing': render_pricing,
    'auth': render_auth,
    'form': render_form,
    'mega_footer': render_mega_footer,
    'waitlist': render_waitlist,
    'settings': render_settings,
    'dashboard': render_dashboard,
    'ecommerce': render_ecommerce,
    'editorial': render_editorial,
    'mobile': render_mobile,
    'onboarding': render_onboarding,
    'email': render_email,
    'chat': render_chat,
    'style': render_style,
    'animation': render_animation,
    'component': render_component,
}

_BY_SLUG = {item['slug']: item for item in PROMPT_TEMPLATES}


def archetype_for(item: dict[str, Any]) -> str:
    slug = str(item.get('slug') or '')
    category = str(item.get('category') or 'landing')
    if 'mega-footer' in slug or ('footer' in slug and category == 'form'):
        return 'mega_footer'
    if 'workspace-settings' in slug or 'forms-that-feel-effortless' in slug:
        return 'settings'
    if slug in {
        'ledgerline-deep-teal-mint-fintech-startup-dashboard-hero',
        'validar-forms-that-catch-mistakes-before-they-cost-you',
    }:
        return 'landing'
    if 'atelier-early-access-waitlist' in slug:
        return 'waitlist'
    if category in _RENDERERS:
        return category
    if category == 'calendar':
        return 'landing'
    return 'landing'


def render(slug: str) -> str | None:
    item = _BY_SLUG.get(slug)
    if item is None:
        return None
    theme = build_theme(item)
    brand = brand_name(item)
    fl = flavor(item)
    renderer = _RENDERERS.get(archetype_for(item), render_landing)
    return renderer(item, theme, brand, fl)
