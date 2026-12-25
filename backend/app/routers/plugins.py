"""Installable plugin bundles: custom presets and templates from a JSON manifest."""

from __future__ import annotations

import json
import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Plugin, get_db
from app.models import PluginInstallRequest
from app.services.custom_presets import create_custom_preset, delete_custom_preset
from app.services.templates_service import create_custom_template, delete_custom_template

router = APIRouter(prefix='/api/plugins', tags=['plugins'])

_SLUG_RE = re.compile(r'^[a-z0-9][a-z0-9-]{0,79}$')


def _slugify(value: str) -> str:
    slug = re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')[:64]
    return slug or 'plugin'


def _loads_list(value: str | None) -> list[str]:
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return []
    return [str(item) for item in parsed] if isinstance(parsed, list) else []


def _plugin_to_dict(row: Plugin) -> dict:
    try:
        manifest = json.loads(row.manifest) if row.manifest else {}
    except json.JSONDecodeError:
        manifest = {}
    return {
        'id': row.id,
        'slug': row.slug,
        'name': row.name,
        'version': row.version,
        'description': row.description or '',
        'manifest': manifest,
        'preset_slugs': _loads_list(row.preset_slugs),
        'template_slugs': _loads_list(row.template_slugs),
        'created_at': row.created_at,
    }


async def _remove_assets(row: Plugin) -> None:
    for slug in _loads_list(row.preset_slugs):
        await delete_custom_preset(slug)
    for slug in _loads_list(row.template_slugs):
        await delete_custom_template(slug)


def _validate_manifest(raw: dict) -> dict:
    if not isinstance(raw, dict):
        raise HTTPException(status_code=422, detail='Plugin manifest must be a JSON object')
    name = str(raw.get('name') or '').strip()
    if not name:
        raise HTTPException(status_code=422, detail='Plugin manifest needs a name')
    slug = str(raw.get('id') or raw.get('slug') or _slugify(name)).strip().lower()
    if not _SLUG_RE.fullmatch(slug):
        raise HTTPException(
            status_code=422,
            detail='Plugin id must contain lowercase letters, digits and hyphens',
        )
    presets = raw.get('presets') or []
    templates = raw.get('templates') or []
    if not isinstance(presets, list) or not isinstance(templates, list):
        raise HTTPException(status_code=422, detail='presets and templates must be arrays')
    if len(presets) > 20 or len(templates) > 20:
        raise HTTPException(status_code=422, detail='A plugin can add at most 20 items per type')
    if not presets and not templates:
        raise HTTPException(status_code=422, detail='Plugin adds no presets or templates')
    for item in presets:
        if not isinstance(item, dict) or not str(item.get('name') or '').strip():
            raise HTTPException(status_code=422, detail='Each preset needs a name')
        if len(str(item.get('fragment') or '').strip()) < 10:
            raise HTTPException(status_code=422, detail='Each preset needs a style fragment')
    for item in templates:
        if not isinstance(item, dict) or not str(item.get('name') or '').strip():
            raise HTTPException(status_code=422, detail='Each template needs a name')
        if len(str(item.get('html') or '').strip()) < 20:
            raise HTTPException(status_code=422, detail='Each template needs HTML content')
    return {
        'slug': slug,
        'name': name[:160],
        'version': str(raw.get('version') or '1.0.0')[:40],
        'description': str(raw.get('description') or '')[:500],
        'presets': presets,
        'templates': templates,
        'raw': raw,
    }


@router.get('')
async def list_plugins(db: AsyncSession = Depends(get_db)):  # noqa: B008
    rows = (await db.execute(select(Plugin).order_by(Plugin.id))).scalars().all()
    return {'plugins': [_plugin_to_dict(row) for row in rows]}


@router.get('/example')
async def example_plugin():
    """Return a ready-to-edit example manifest for the plugin installer."""
    return {
        'manifest': {
            'id': 'example-pack',
            'name': 'Example pack',
            'version': '1.0.0',
            'description': 'A sample preset and template bundle.',
            'presets': [
                {
                    'name': 'Editorial blue',
                    'description': 'Cool paper, deep ink and one cobalt accent',
                    'swatch': ['#F4F6FA', '#111827', '#2563EB'],
                    'fragment': (
                        'Use a cool editorial palette: paper #F4F6FA, ink #111827, '
                        'cobalt #2563EB. Pair a sharp serif display face with a quiet '
                        'sans body, generous margins and thin rules.'
                    ),
                }
            ],
            'templates': [
                {
                    'name': 'Example landing',
                    'description': 'A minimal landing page starter',
                    'category': 'landing',
                    'tags': ['example', 'landing'],
                    'prompt': 'Landing page for a focused product',
                    'html': (
                        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
                        '<meta name="viewport" content="width=device-width, initial-scale=1">'
                        '<title>Example landing</title></head><body><main>'
                        '<h1>Example landing</h1><p>Replace this starter with your own page.</p>'
                        '</main></body></html>'
                    ),
                }
            ],
        }
    }


@router.post('/install', status_code=201)
async def install_plugin(
    req: PluginInstallRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    manifest = _validate_manifest(req.manifest)
    existing = (
        await db.execute(select(Plugin).where(Plugin.slug == manifest['slug']))
    ).scalar_one_or_none()
    if existing is not None:
        await _remove_assets(existing)
        await db.delete(existing)
        await db.flush()

    preset_slugs: list[str] = []
    for item in manifest['presets']:
        created = await create_custom_preset(
            str(item['name']),
            str(item.get('description') or ''),
            [str(color) for color in (item.get('swatch') or [])][:3],
            str(item['fragment']),
        )
        preset_slugs.append(created['id'])

    template_slugs: list[str] = []
    for item in manifest['templates']:
        created = await create_custom_template(
            name=str(item['name']),
            description=str(item.get('description') or ''),
            category=str(item.get('category') or 'landing'),
            tags=[str(tag) for tag in (item.get('tags') or [])][:10],
            preset=item.get('preset'),
            prompt=str(item.get('prompt') or ''),
            html=str(item['html']),
        )
        template_slugs.append(created['slug'])

    row = Plugin(
        slug=manifest['slug'],
        name=manifest['name'],
        version=manifest['version'],
        description=manifest['description'],
        manifest=json.dumps(manifest['raw'], ensure_ascii=False),
        preset_slugs=json.dumps(preset_slugs),
        template_slugs=json.dumps(template_slugs),
    )
    db.add(row)
    await db.flush()
    await db.refresh(row)
    return _plugin_to_dict(row)


@router.delete('/{slug}', status_code=204)
async def uninstall_plugin(
    slug: str,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    row = (await db.execute(select(Plugin).where(Plugin.slug == slug))).scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail='Plugin not found')
    await _remove_assets(row)
    await db.delete(row)
    await db.flush()
    return None
