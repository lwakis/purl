"""Tests for browser QA baselines, multi-page editing, plugins, domains and mock tokens."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.services.mock_provider import _mock_generate_html
from app.services.qa_service import run_qa

_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Site</title></head><body>
<header data-purl-section="header"><h1>Brand</h1></header>
<section data-purl-section="hero"><h2>Hero</h2></section>
<footer data-purl-section="footer"><p>Footer</p></footer>
</body></html>"""


@pytest.mark.asyncio
async def test_mock_generic_follows_design_system_and_has_section_markers():
    ds = {
        'name': 'Acme',
        'tokens': {
            'colors': {
                'background': '#101010',
                'surface': '#202020',
                'text': '#F5F5F5',
                'muted': '#B0B0B0',
                'primary': '#3366FF',
                'accent': '#FF6633',
                'border': '#333333',
            },
            'fonts': {'display': 'Archivo', 'body': 'DM Sans'},
            'spacing': ['4px', '8px', '16px', '24px', '32px', '48px'],
            'radii': ['0px', '8px'],
        },
    }
    html = _mock_generate_html('Landing page for a SaaS product', design_system=ds)
    assert 'data-purl-section="hero"' in html
    assert 'data-purl-section="header"' in html
    assert '--color-primary: #3366FF' in html
    assert '--font-display' in html and 'Archivo' in html
    assert '--font-body' in html and 'DM Sans' in html
    report = await run_qa(html, design_system=ds, use_browser=False, use_vision=False)
    messages = ' '.join(issue['message'] for issue in report['issues'])
    assert 'Design-system colors not found' not in messages
    assert 'Design-system font not referenced' not in messages


def test_project_browser_qa_baselines_and_visual_images(client, create_project, monkeypatch):
    project = create_project(current_code=_HTML)
    project_id = project['id']
    calls: list[dict] = []

    async def fake_run_qa(code, **kwargs):
        calls.append(kwargs)
        baseline_dir = Path(kwargs['baseline_dir'])
        if kwargs.get('update_baseline'):
            (baseline_dir / 'desktop.png').write_bytes(b'desktop-png')
            (baseline_dir / 'mobile.png').write_bytes(b'mobile-png')
        return {
            'score': 100,
            'passed': True,
            'issues': [],
            'checks': {
                'browser': {
                    'available': True,
                    'ok': True,
                    'visual': [
                        {
                            'name': 'desktop',
                            'status': 'updated' if kwargs.get('update_baseline') else 'missing',
                            'currentImage': 'Y3VycmVudA==',
                            'baselineImage': 'YmFzZWxpbmU=',
                            'diffImage': 'ZGlmZg==',
                            'baseline': '/tmp/desktop.png',
                        }
                    ],
                }
            },
            'screenshots': {'desktop': 'Y3VycmVudA=='},
        }

    monkeypatch.setattr('app.routers.qa_browser.run_qa', fake_run_qa)
    resp = client.post(
        f'/api/projects/{project_id}/qa/browser',
        json={'code': _HTML, 'page_slug': 'home', 'update_baseline': True},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body['report']['score'] == 100
    assert 'screenshots' not in body['report']
    visual = body['report']['checks']['browser']['visual'][0]
    assert 'currentImage' not in visual and 'baseline' not in visual
    assert body['visual_images']['desktop'] == {
        'current': 'Y3VycmVudA==',
        'baseline': 'YmFzZWxpbmU=',
        'diff': 'ZGlmZg==',
    }
    assert {item['viewport'] for item in body['baselines']} == {'desktop', 'mobile'}
    assert calls[0]['update_baseline'] is True

    listed = client.get(f'/api/projects/{project_id}/qa/baselines', params={'page_slug': 'home'})
    assert listed.status_code == 200
    assert len(listed.json()['baselines']) == 2

    deleted = client.delete(
        f'/api/projects/{project_id}/qa/baselines', params={'page_slug': 'home'}
    )
    assert deleted.status_code == 204
    assert client.get(f'/api/projects/{project_id}/qa/baselines').json()['baselines'] == []


def test_multipage_section_transfer_and_sync(client, create_project):
    project = create_project(current_code=_HTML)
    project_id = project['id']
    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'home', 'title': 'Home', 'html': _HTML, 'is_home': True},
    )
    client.post(
        f'/api/projects/{project_id}/pages',
        json={
            'slug': 'about',
            'title': 'About',
            'html': '<html><body><header data-purl-section="header"><h1>Old</h1></header>'
            '<section data-purl-section="hero"><h2>About</h2></section></body></html>',
        },
    )
    resp = client.post(
        f'/api/projects/{project_id}/pages/transfer-section',
        json={
            'source_slug': 'home',
            'target_slug': 'about',
            'section_id': 'footer',
        },
    )
    assert resp.status_code == 200
    pages = {page['slug']: page for page in resp.json()['pages']}
    assert 'data-purl-section="footer"' in pages['about']['html']

    resp = client.post(
        f'/api/projects/{project_id}/pages/sync-section',
        json={'source_slug': 'home', 'section_id': 'header'},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body['updated'] == ['about']
    pages = {page['slug']: page for page in body['pages']}
    assert '<h1>Brand</h1>' in pages['about']['html']
    assert '<h1>Old</h1>' not in pages['about']['html']


def test_plugin_install_and_uninstall(client):
    example = client.get('/api/plugins/example').json()['manifest']
    assert example['id'] == 'example-pack'
    resp = client.post('/api/plugins/install', json={'manifest': example})
    assert resp.status_code == 201
    plugin = resp.json()
    assert plugin['slug'] == 'example-pack'
    assert len(plugin['preset_slugs']) == 1
    assert len(plugin['template_slugs']) == 1

    presets = client.get('/api/presets/custom').json()['presets']
    assert any(item['id'] == plugin['preset_slugs'][0] for item in presets)
    templates = client.get('/api/templates').json()['templates']
    assert any(item['slug'] == plugin['template_slugs'][0] for item in templates)

    listed = client.get('/api/plugins').json()['plugins']
    assert any(item['slug'] == 'example-pack' for item in listed)

    assert client.delete('/api/plugins/example-pack').status_code == 204
    assert client.get('/api/plugins').json()['plugins'] == []
    assert not any(
        item['id'] == plugin['preset_slugs'][0]
        for item in client.get('/api/presets/custom').json()['presets']
    )
    assert not any(
        item['slug'] == plugin['template_slugs'][0]
        for item in client.get('/api/templates').json()['templates']
    )


def test_custom_domain_verification_and_share_link(client, create_project, monkeypatch):
    project = create_project(current_code=_HTML)
    project_id = project['id']
    resp = client.post(
        f'/api/projects/{project_id}/domains',
        json={'domain': 'https://Shop.Example.com/path'},
    )
    assert resp.status_code == 201
    domain = resp.json()
    assert domain['domain'] == 'shop.example.com'
    assert domain['verified'] is False
    assert domain['dns']['txt_name'] == '_purl.shop.example.com'
    assert domain['dns']['txt_value'].startswith('purl-verify=')

    bad = client.post(f'/api/projects/{project_id}/domains', json={'domain': 'not a domain'})
    assert bad.status_code == 422

    unverified = client.post(
        f'/api/projects/{project_id}/share',
        json={'domain_id': domain['id']},
    )
    assert unverified.status_code == 400

    monkeypatch.setattr('app.routers.domains.verify_domain_dns', lambda d, t: (True, 'verified'))
    verified = client.post(f'/api/projects/{project_id}/domains/{domain["id"]}/verify')
    assert verified.status_code == 200
    assert verified.json()['verified'] is True

    share = client.post(
        f'/api/projects/{project_id}/share',
        json={'domain_id': domain['id']},
    )
    assert share.status_code == 201
    link = share.json()
    assert link['url'] == f'https://shop.example.com/share/{link["token"]}'
    assert link['custom_domain'] == 'shop.example.com'

    assert client.delete(f'/api/projects/{project_id}/domains/{domain["id"]}').status_code == 204
    assert client.get(f'/api/projects/{project_id}/domains').json()['domains'] == []
