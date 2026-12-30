"""Rendered preview pages for the curated prompt library."""

from __future__ import annotations

from collections.abc import Callable

from app.services.prompt_previews import (
    atelier_brief,
    aurora_signin,
    brutalist_shop,
    editorial_waitlist,
    foundry,
    glass_dashboard,
    high_contrast,
    loam,
    midnight_pricing,
    softly,
    verdance,
    warm_calendar,
)

PREVIEW_BUILDERS: dict[str, Callable[[], str]] = {
    'saas-landing': foundry.render,
    'analytics-dashboard': glass_dashboard.render,
    'pricing-page': midnight_pricing.render,
    'signup-form': aurora_signin.render,
    'portfolio': loam.render,
    'product-page': brutalist_shop.render,
    'verdance-studio': verdance.render,
    'softly-waitlist': softly.render,
    'editorial-waitlist': editorial_waitlist.render,
    'warm-calendar': warm_calendar.render,
    'atelier-brief': atelier_brief.render,
    'high-contrast-landing': high_contrast.render,
}


def render_preview(slug: str) -> str | None:
    builder = PREVIEW_BUILDERS.get(slug)
    if builder:
        return builder()
    from app.services.prompt_previews import generated

    return generated.render(slug)
