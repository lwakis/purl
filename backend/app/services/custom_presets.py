"""User-defined style presets stored in SQLite.

Custom presets behave like built-in presets: they append an additive style
fragment to the fixed system prompt and are exposed through ``GET /api/presets``
with the same metadata shape. The fragment is user-authored on their own
instance, so it is returned by the CRUD endpoints (the built-in fragments stay
private).
"""

from __future__ import annotations

import json
import secrets

from sqlalchemy import delete, select

from app.constants import BRAND_SURFACE, DEFAULT_DESIGN_COLORS
from app.database import CustomPreset, async_session_factory
from app.utils import slugify

_cache: dict[str, dict] | None = None


def _row_to_dict(row: CustomPreset) -> dict:
    try:
        swatch = json.loads(row.swatch) if row.swatch else []
    except json.JSONDecodeError:
        swatch = []
    while len(swatch) < 3:
        swatch.append(DEFAULT_DESIGN_COLORS['accent'] if len(swatch) == 2 else BRAND_SURFACE)
    return {
        'id': row.slug,
        'name': row.name,
        'description': row.description or '',
        'swatch': swatch[:3],
        'fragment': row.fragment,
        'custom': True,
    }


def clear_cache() -> None:
    global _cache
    _cache = None


async def load_custom_presets(force: bool = False) -> dict[str, dict]:
    """Load custom presets into the in-memory cache."""
    global _cache
    if _cache is not None and not force:
        return _cache
    loaded: dict[str, dict] = {}
    try:
        async with async_session_factory() as session:
            rows = (
                (await session.execute(select(CustomPreset).order_by(CustomPreset.id)))
                .scalars()
                .all()
            )
            for row in rows:
                loaded[row.slug] = _row_to_dict(row)
    except Exception:  # noqa: BLE001 — DB unavailable: behave as no custom presets
        loaded = {}
    _cache = loaded
    return loaded


def get_cached_custom_preset(preset_id: str | None) -> dict | None:
    if not preset_id or _cache is None:
        return None
    return _cache.get(preset_id)


def public_payload(preset: dict) -> dict:
    """Metadata-only shape used by ``GET /api/presets``."""
    return {
        'id': preset['id'],
        'name': {'ru': preset['name'], 'en': preset['name']},
        'description': {'ru': preset['description'], 'en': preset['description']},
        'swatch': list(preset['swatch']),
    }


async def list_custom_presets() -> list[dict]:
    presets = await load_custom_presets()
    return list(presets.values())


async def create_custom_preset(
    name: str,
    description: str,
    swatch: list[str],
    fragment: str,
) -> dict:
    base = slugify(name, fallback='preset', max_length=40)
    slug = f'custom-{base}'
    existing = await load_custom_presets()
    if slug in existing:
        slug = f'custom-{base}-{secrets.token_hex(2)}'
    colors = [str(color) for color in swatch if str(color).strip()][:3]
    while len(colors) < 3:
        colors.append(DEFAULT_DESIGN_COLORS['accent'] if len(colors) == 2 else BRAND_SURFACE)
    row = CustomPreset(
        slug=slug,
        name=name.strip(),
        description=description.strip(),
        swatch=json.dumps(colors),
        fragment=fragment.strip(),
    )
    async with async_session_factory() as session:
        session.add(row)
        await session.commit()
        await session.refresh(row)
        payload = _row_to_dict(row)
    await load_custom_presets(force=True)
    return payload


async def delete_custom_preset(slug: str) -> bool:
    async with async_session_factory() as session:
        result = await session.execute(delete(CustomPreset).where(CustomPreset.slug == slug))
        await session.commit()
        deleted = bool(result.rowcount)
    await load_custom_presets(force=True)
    return deleted
