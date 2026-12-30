"""Quality regression tests for built-in page and plugin templates."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from app.database import Template, async_session_factory
from app.services.design_critique_service import critique_design
from app.services.plugin_service import BUILTIN_PLUGINS
from app.services.qa_service import _score, _static_checks
from app.services.templates_service import _all_seed_templates, seed_templates

_SAMPLE_HTML = (
    '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width, initial-scale=1">'
    '<title>Sample</title></head><body><h1>Sample</h1></body></html>'
)


def _assert_quality(label: str, html: str) -> None:
    issues, summary = _static_checks(html, None)
    design = critique_design(html)
    assert _score(issues) == 100, f'{label} static issues: {issues}'
    assert design['score'] >= 85, f'{label} design issues: {design["issues"]}'
    assert summary['images'] >= 1, f'{label} has no images'
    assert 'data-purl-section' in html, f'{label} has no section markers'


def test_seed_templates_pass_static_qa_and_design_critique():
    templates = _all_seed_templates()
    assert len(templates) >= 14
    for item in templates:
        _assert_quality(item['slug'], item['html'])


def test_plugin_templates_pass_static_qa_and_design_critique():
    seen = 0
    for plugin in BUILTIN_PLUGINS:
        for template in plugin.get('templates') or []:
            seen += 1
            _assert_quality(f'{plugin["id"]}/{template["name"]}', template['html'])
    assert seen >= 10


@pytest.mark.asyncio
async def test_seed_templates_refreshes_builtins_and_keeps_custom(client, create_project):
    project = create_project(current_code=_SAMPLE_HTML)
    saved = client.post(
        f'/api/templates/from-project/{project["id"]}',
        json={
            'name': 'My Custom Page',
            'description': 'Saved from project',
            'category': 'landing',
            'tags': ['custom'],
        },
    )
    assert saved.status_code == 201
    custom_slug = saved.json()['slug']

    async with async_session_factory() as session:
        row = (
            await session.execute(select(Template).where(Template.slug == 'saas-landing'))
        ).scalar_one()
        row.html = '<html><body>stale</body></html>'
        await session.commit()

    changed = await seed_templates()
    assert changed >= 1

    detail = client.get('/api/templates/saas-landing').json()
    assert '<img' in detail['html']
    assert detail['html'].startswith('<!DOCTYPE html>')
    listed = {item['slug'] for item in client.get('/api/templates').json()['templates']}
    assert custom_slug in listed
