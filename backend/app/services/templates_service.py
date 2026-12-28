"""Curated starter templates.

Templates are seeded from the offline mock generator so they work without an
LLM key and stay deterministic. Each template carries a prompt, preset and a
complete HTML page; using one creates a normal project the user can iterate on.
"""

from __future__ import annotations

import json
import secrets

from sqlalchemy import delete, func, select

from app.constants import (
    MAX_CATEGORY_LENGTH,
    MAX_DESCRIPTION_LENGTH,
    MAX_DISPLAY_NAME_LENGTH,
    MAX_TAG_LENGTH,
    MAX_TAGS,
    MAX_TEXT_LENGTH,
)
from app.database import Template, async_session_factory
from app.presets import PRESETS
from app.services.mock_provider import _mock_generate_html
from app.utils import slugify

_PRESET_NAMES = {
    'swiss': 'Swiss',
    'editorial': 'Editorial',
    'brutalist': 'Brutalist',
    'minimal': 'Minimal',
    'warm': 'Warm',
    'playful': 'Playful',
    'retro': 'Retro terminal',
}

_PAGE_TEMPLATES: list[dict] = [
    {
        'slug': 'saas-landing',
        'name': 'SaaS landing page',
        'description': 'Conversion-focused landing with hero, benefits, proof and CTA.',
        'category': 'landing',
        'tags': ['landing', 'saas', 'marketing'],
        'preset': None,
        'prompt': 'Landing page for a SaaS product with hero, benefits, social proof and pricing teaser',
    },
    {
        'slug': 'analytics-dashboard',
        'name': 'Analytics dashboard',
        'description': 'App shell with sidebar, KPI cards, charts and a data table.',
        'category': 'dashboard',
        'tags': ['dashboard', 'app', 'analytics'],
        'preset': None,
        'prompt': 'Analytics dashboard for a SaaS product with KPIs, charts and a data table',
    },
    {
        'slug': 'pricing-page',
        'name': 'Pricing page',
        'description': 'Three tiers, billing toggle, comparison table and FAQ.',
        'category': 'pricing',
        'tags': ['pricing', 'saas', 'marketing'],
        'preset': None,
        'prompt': 'Pricing page for a SaaS product with plans, comparison table and FAQ',
    },
    {
        'slug': 'signup-form',
        'name': 'Sign-up form',
        'description': 'Split auth layout with labelled fields and validation states.',
        'category': 'auth',
        'tags': ['auth', 'form', 'app'],
        'preset': None,
        'prompt': 'Sign up form for a design tool with email, password and provider buttons',
    },
    {
        'slug': 'portfolio',
        'name': 'Portfolio',
        'description': 'Editorial portfolio with featured work and project index.',
        'category': 'editorial',
        'tags': ['portfolio', 'editorial', 'personal'],
        'preset': None,
        'prompt': 'Portfolio for a product designer with featured projects and an index',
    },
    {
        'slug': 'product-page',
        'name': 'Product page',
        'description': 'Ecommerce product detail with gallery, buy box and reviews.',
        'category': 'ecommerce',
        'tags': ['ecommerce', 'product', 'shop'],
        'preset': None,
        'prompt': 'Product page for a ceramic mug with gallery, variants, reviews and related products',
    },
    {
        'slug': 'blog-article',
        'name': 'Blog article',
        'description': 'Long-form editorial article with reading measure and metadata.',
        'category': 'editorial',
        'tags': ['blog', 'article', 'editorial'],
        'preset': None,
        'prompt': 'Blog article about design systems with a readable measure and related posts',
    },
]


def _preset_templates() -> list[dict]:
    templates: list[dict] = []
    for preset in PRESETS:
        prompt = 'Design a landing page for Morrow Coffee Roasters'
        templates.append(
            {
                'slug': f'morrow-{preset.id}',
                'name': f'Coffee roastery — {_PRESET_NAMES.get(preset.id, preset.id)}',
                'description': preset.description.get('en', ''),
                'category': 'landing',
                'tags': ['landing', 'coffee', preset.id],
                'preset': preset.id,
                'prompt': prompt,
                'html': _mock_generate_html(prompt, preset=preset.id),
            }
        )
    return templates


def _all_seed_templates() -> list[dict]:
    templates = _preset_templates()
    for item in _PAGE_TEMPLATES:
        templates.append(
            {
                **item,
                'html': _mock_generate_html(item['prompt'], preset=item['preset']),
            }
        )
    return templates


async def seed_templates(force: bool = False) -> int:
    """Insert starter templates when the table is empty (or *force*)."""
    try:
        async with async_session_factory() as session:
            count = await session.scalar(select(func.count()).select_from(Template))
            if count and not force:
                return 0
            if force:
                rows = (
                    (await session.execute(select(Template).where(Template.custom == False)))  # noqa: E712
                    .scalars()
                    .all()
                )
                for row in rows:
                    await session.delete(row)
            inserted = 0
            for item in _all_seed_templates():
                session.add(
                    Template(
                        slug=item['slug'],
                        name=item['name'],
                        description=item.get('description', ''),
                        category=item.get('category', 'landing'),
                        tags=json.dumps(item.get('tags', [])),
                        preset=item.get('preset'),
                        prompt=item.get('prompt'),
                        html=item['html'],
                    )
                )
                inserted += 1
            await session.commit()
            return inserted
    except Exception:  # noqa: BLE001 — seeding must never block startup
        return 0


def _row_to_meta(row: Template) -> dict:
    try:
        tags = json.loads(row.tags) if row.tags else []
    except json.JSONDecodeError:
        tags = []
    return {
        'id': row.id,
        'slug': row.slug,
        'name': row.name,
        'description': row.description or '',
        'category': row.category or 'landing',
        'tags': tags,
        'preset': row.preset,
        'prompt': row.prompt or '',
        'custom': bool(row.custom),
        'source_project_id': row.source_project_id,
    }


async def list_templates() -> list[dict]:
    async with async_session_factory() as session:
        rows = (await session.execute(select(Template).order_by(Template.id))).scalars().all()
        return [_row_to_meta(row) for row in rows]


async def create_custom_template(
    *,
    name: str,
    description: str,
    category: str,
    tags: list[str],
    preset: str | None,
    prompt: str,
    html: str,
    source_project_id: int | None = None,
) -> dict:
    """Save a project page as a reusable custom template."""
    base = slugify(name, fallback='template', max_length=48)
    slug = f'custom-{base}'
    async with async_session_factory() as session:
        existing = (
            await session.execute(select(Template).where(Template.slug == slug))
        ).scalar_one_or_none()
        if existing is not None:
            slug = f'custom-{base}-{secrets.token_hex(2)}'
        row = Template(
            slug=slug,
            name=name.strip()[:MAX_DISPLAY_NAME_LENGTH],
            description=description.strip()[:MAX_DESCRIPTION_LENGTH],
            category=category.strip()[:MAX_CATEGORY_LENGTH] or 'landing',
            tags=json.dumps([str(tag)[:MAX_TAG_LENGTH] for tag in tags[:MAX_TAGS]]),
            preset=preset,
            prompt=prompt[:MAX_TEXT_LENGTH],
            html=html,
            custom=True,
            source_project_id=source_project_id,
        )
        session.add(row)
        await session.commit()
        await session.refresh(row)
        payload = _row_to_meta(row)
        payload['html'] = row.html
        return payload


async def delete_custom_template(slug: str) -> bool:
    async with async_session_factory() as session:
        result = await session.execute(
            delete(Template).where(Template.slug == slug, Template.custom == True)  # noqa: E712
        )
        await session.commit()
        return bool(result.rowcount)


async def get_template(slug: str) -> dict | None:
    async with async_session_factory() as session:
        row = (
            await session.execute(select(Template).where(Template.slug == slug))
        ).scalar_one_or_none()
        if row is None:
            return None
        payload = _row_to_meta(row)
        payload['html'] = row.html
        return payload
