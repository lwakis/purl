"""Tests for visual editing, section locks, brand kit, templates and previews."""

from __future__ import annotations

import pytest

from app.cli import main
from app.services.design_system_service import (
    apply_design_system_to_html,
    normalize_design_system,
)
from app.services.page_links import rewrite_page_links
from app.services.qa_service import auto_fix_html
from app.services.section_service import (
    preserve_locked_sections,
    reorder_sections,
    split_sections,
    transfer_section,
)

_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Site</title>
<style>:root { --color-primary: #111111; }</style>
</head><body>
<header data-purl-section="header"><img src="logo.png" alt="Logo"><nav><a href="about.html">About</a></nav></header>
<section data-purl-section="hero"><h1>Hello</h1></section>
<section data-purl-section="features"><h2>Features</h2></section>
<footer data-purl-section="footer"><p>Footer</p></footer>
</body></html>"""


def test_section_reorder_transfer_and_locked_preservation():
    reordered = reorder_sections(_HTML, ['features', 'hero'])
    assert [section['id'] for section in split_sections(reordered)] == [
        'features',
        'hero',
        'header',
        'footer',
    ]
    source = (
        '<html><body><section data-purl-section="pricing"><h2>Pricing</h2></section></body></html>'
    )
    transferred = transfer_section(source, _HTML, 'pricing', 2)
    assert 'pricing' in [section['id'] for section in split_sections(transferred)]
    changed = _HTML.replace('<h1>Hello</h1>', '<h1>Changed</h1>')
    locked = preserve_locked_sections(_HTML, changed, ['hero'])
    assert '<h1>Hello</h1>' in locked
    assert 'Changed' not in locked


def test_section_api_reorder_and_transfer(client):
    resp = client.post(
        '/api/sections/reorder',
        json={'code': _HTML, 'order': ['footer', 'hero']},
    )
    assert resp.status_code == 200
    ids = [section['id'] for section in split_sections(resp.json()['code'])]
    assert ids[0] == 'footer' and ids[1] == 'hero' and ids[2] == 'header'
    resp = client.post(
        '/api/sections/transfer',
        json={
            'source_code': '<section data-purl-section="faq"><h2>FAQ</h2></section>',
            'target_code': _HTML,
            'section_id': 'faq',
        },
    )
    assert resp.status_code == 200
    assert 'faq' in [section['id'] for section in split_sections(resp.json()['code'])]


def test_design_system_apply_and_brand_kit():
    ds = normalize_design_system(
        {
            'name': 'Acme',
            'tokens': {'colors': {'primary': '#222222'}},
            'brand_kit': {
                'logo_data_url': 'data:image/svg+xml;base64,PHN2Zz48L3N2Zz4=',
                'logo_alt': 'Acme logo',
                'palette': ['#222222', '#FFFFFF'],
            },
        }
    )
    assert ds['brand_kit']['logo_alt'] == 'Acme logo'
    assert ds['brand_kit']['palette'] == ['#222222', '#FFFFFF']
    previous = normalize_design_system({'tokens': {'colors': {'primary': '#111111'}}})
    applied = apply_design_system_to_html(_HTML, ds, previous=previous)
    assert '#222222' in applied
    assert 'purl-design-tokens' in applied
    assert 'data:image/svg+xml;base64' in applied
    assert 'Acme logo' in applied


def test_design_system_apply_endpoint_updates_all_pages(client, create_project):
    project = create_project(
        current_code=_HTML,
        design_system={'tokens': {'colors': {'primary': '#111111'}}},
    )
    project_id = project['id']
    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'home', 'title': 'Home', 'html': _HTML, 'is_home': True},
    )
    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'about', 'title': 'About', 'html': _HTML},
    )
    resp = client.post(
        f'/api/projects/{project_id}/design-system/apply',
        json={
            'design_system': {
                'name': 'Acme',
                'tokens': {'colors': {'primary': '#333333'}},
                'brand_kit': {'logo_data_url': 'data:image/png;base64,AAAA'},
            }
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert '#333333' in body['current_code']
    assert all('#333333' in page['html'] for page in body['pages'])


def test_auto_fix_html():
    bad = (
        '<html><body><img src="x.png"><a href="javascript:alert(1)">x</a>'
        '<a href="https://x.test" target="_blank">y</a></body></html>'
    )
    fixed, fixes = auto_fix_html(bad)
    assert fixed.lower().startswith('<!doctype html>')
    assert 'lang="en"' in fixed
    assert 'viewport' in fixed
    assert 'alt=""' in fixed
    assert 'noopener' in fixed
    assert 'javascript:' not in fixed
    assert fixes


def test_autofix_endpoint_and_cli(client, tmp_path, capsys):
    resp = client.post(
        '/api/qa/autofix', json={'code': '<html><body><img src="x.png"></body></html>'}
    )
    assert resp.status_code == 200
    assert resp.json()['fixes']
    assert 'alt=""' in resp.json()['code']

    source = tmp_path / 'bad.html'
    target = tmp_path / 'fixed.html'
    source.write_text('<html><body><img src="x.png"></body></html>')
    with pytest.raises(SystemExit) as exc:
        main(['autofix', str(source), '--out', str(target)])
    assert exc.value.code == 0
    assert 'alt=""' in target.read_text()
    captured = capsys.readouterr()
    assert 'fixes' in captured.out.lower()
    assert 'alt' in captured.err.lower()


def test_page_rename_rewrites_links(client, create_project):
    project = create_project(current_code=_HTML)
    project_id = project['id']
    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'home', 'title': 'Home', 'html': _HTML, 'is_home': True},
    )
    about = client.post(
        f'/api/projects/{project_id}/pages',
        json={
            'slug': 'about',
            'title': 'About',
            'html': '<html><body><h1>About</h1></body></html>',
        },
    ).json()
    resp = client.put(
        f'/api/projects/{project_id}/pages/{about["id"]}',
        json={'slug': 'company'},
    )
    assert resp.status_code == 200
    pages = client.get(f'/api/projects/{project_id}/pages').json()
    home = next(page for page in pages if page['slug'] == 'home')
    assert 'company.html' in home['html']


def test_rewrite_page_links():
    html = '<a href="about.html">A</a><a href="./about.html#x">B</a><a href="/about.html?q=1">C</a>'
    rewritten = rewrite_page_links(html, 'about', 'company')
    assert 'company.html' in rewritten
    assert 'about.html' not in rewritten


def test_save_project_as_template_and_preset(client, create_project):
    project = create_project(
        current_code=_HTML,
        design_system={'name': 'Acme', 'tokens': {'colors': {'primary': '#123456'}}},
    )
    project_id = project['id']
    resp = client.post(
        f'/api/templates/from-project/{project_id}',
        json={
            'name': 'My Saved Template',
            'description': 'Saved',
            'category': 'landing',
            'tags': ['custom'],
        },
    )
    assert resp.status_code == 201
    template = resp.json()
    assert template['custom'] is True
    assert template['slug'].startswith('custom-')
    listed = client.get('/api/templates').json()['templates']
    assert any(item['slug'] == template['slug'] for item in listed)
    used = client.post(f'/api/templates/{template["slug"]}/use', json={})
    assert used.status_code == 201
    assert used.json()['current_code'] == _HTML
    assert client.delete(f'/api/templates/{template["slug"]}').status_code == 204
    assert client.delete('/api/templates/saas-landing').status_code == 404

    resp = client.post(
        f'/api/projects/{project_id}/save-as-preset',
        json={'name': 'Acme Preset', 'description': 'Saved palette'},
    )
    assert resp.status_code == 200
    preset = resp.json()
    assert preset['custom'] is True
    assert '#123456' in preset['fragment']
    custom = client.get('/api/presets/custom').json()['presets']
    assert any(item['id'] == preset['id'] for item in custom)
    assert client.delete(f'/api/presets/custom/{preset["id"]}').status_code == 204


def test_version_preview_share_link(client, create_project):
    project = create_project(current_code=_HTML)
    project_id = project['id']
    version = client.post(
        f'/api/projects/{project_id}/versions',
        json={'code': '<html><body><h1>Version one</h1></body></html>', 'message': 'v1'},
    ).json()
    resp = client.post(f'/api/projects/{project_id}/versions/{version["id"]}/preview')
    assert resp.status_code == 201
    link = resp.json()
    assert link['version_id'] == version['id']
    assert link['site'] is False
    served = client.get(link['path'])
    assert served.status_code == 200
    assert '<iframe' in served.text
    assert 'sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"' in served.text
    raw = client.get(f'{link["path"]}?raw=1')
    assert raw.status_code == 200
    assert 'Version one' in raw.text
    assert 'sandbox' in raw.headers['Content-Security-Policy']
    assert client.get(f'{link["path"]}/other').status_code == 404


def test_locked_section_regeneration_is_rejected(client, create_project):
    project = create_project(current_code=_HTML, locked_sections=['hero'])
    resp = client.post(
        '/api/sections/regenerate',
        json={
            'code': _HTML,
            'section_id': 'hero',
            'instruction': 'Make it bolder',
            'project_id': project['id'],
        },
    )
    assert resp.status_code == 409
    assert 'locked' in resp.json()['detail'].lower()
