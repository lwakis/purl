"""Plugin catalog and installable plugin bundles."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import PluginInstallRequest
from app.services.plugin_service import (
    PluginError,
    install_plugin,
    list_plugins,
    set_plugin_enabled,
    uninstall_plugin,
)

router = APIRouter(prefix='/api/plugins', tags=['plugins'])


def _raise(exc: PluginError) -> None:
    raise HTTPException(status_code=exc.status_code, detail=exc.message) from None


@router.get('')
async def api_list_plugins(db: AsyncSession = Depends(get_db)):  # noqa: B008
    """List installed custom plugins and the built-in plugin catalog."""
    return await list_plugins(db)


@router.get('/example')
async def example_plugin():
    """Return a ready-to-edit example manifest for the plugin installer."""
    return {
        'manifest': {
            'id': 'example-pack',
            'name': 'Example pack',
            'version': '1.0.0',
            'description': 'A sample preset, template and prompt guidance bundle.',
            'category': 'example',
            'prompt': 'Keep the layout editorial and calm; prefer generous whitespace.',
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
async def api_install_plugin(
    req: PluginInstallRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    try:
        return await install_plugin(db, req.manifest)
    except PluginError as exc:
        _raise(exc)


@router.post('/{slug}/enable')
async def api_enable_plugin(slug: str, db: AsyncSession = Depends(get_db)):  # noqa: B008
    try:
        return await set_plugin_enabled(db, slug, True)
    except PluginError as exc:
        _raise(exc)


@router.post('/{slug}/disable')
async def api_disable_plugin(slug: str, db: AsyncSession = Depends(get_db)):  # noqa: B008
    try:
        return await set_plugin_enabled(db, slug, False)
    except PluginError as exc:
        _raise(exc)


@router.delete('/{slug}', status_code=204)
async def api_uninstall_plugin(slug: str, db: AsyncSession = Depends(get_db)):  # noqa: B008
    try:
        await uninstall_plugin(db, slug)
    except PluginError as exc:
        _raise(exc)
    return None
