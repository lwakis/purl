"""Tests for browser QA baselines, multi-page editing, plugins, domains and mock tokens."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.services.design_critique_service import critique_design
from app.services.mock_provider import _mock_generate_html
from app.services.plugin_service import BUILTIN_PLUGINS, apply_plugins_to_html
from app.services.qa_service import run_qa
from tests.helpers import extract_complete_html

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


def test_design_critique_scores_weak_and_strong_pages():
    weak = critique_design(
        '<!DOCTYPE html><html><head><style>body{font-family:Arial;color:#111}</style></head>'
        '<body><div>Hello</div></body></html>'
    )
    assert weak['score'] < 50
    assert weak['verdict'] == 'needs-work'
    assert any(issue['category'] == 'conversion' for issue in weak['issues'])
    assert any(issue['category'] == 'responsive' for issue in weak['issues'])
    assert any(issue.get('selector') for issue in weak['issues'])

    strong = critique_design(_mock_generate_html('Landing page for a coffee shop'))
    assert strong['score'] >= 80
    assert strong['verdict'] in ('strong', 'solid')
    assert strong['strengths']
    assert strong['metrics']['h1'] == 1


@pytest.mark.asyncio
async def test_qa_report_includes_design_critique():
    report = await run_qa(_HTML, use_browser=False, use_vision=False)
    assert report['design']['score'] >= 0
    assert report['design']['verdict'] in ('strong', 'solid', 'needs-work')
    assert report['checks']['design']['score'] == report['design']['score']
    assert report['checks']['design']['issues'] == len(report['design']['issues'])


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


def _disable_all_plugins(client) -> None:
    for item in client.get('/api/plugins').json().get('catalog', []):
        if item.get('enabled'):
            client.post(f'/api/plugins/{item["slug"]}/disable')


def test_builtin_plugin_catalog_toggle_and_generation(client):
    _disable_all_plugins(client)
    catalog = client.get('/api/plugins').json()['catalog']
    ids = {item['slug'] for item in catalog}
    assert {
        'seo-social',
        'structured-data',
        'local-business',
        'forms-design',
        'pwa',
        'a11y-pro',
        'performance',
        'rtl-ready',
        'legal-consent',
        'conversion-cta',
        'ecommerce-kit',
        'content-studio',
        'brand-kit',
        'typography-pairing',
        'palette-contrast',
        'layout-grid',
        'motion-presets',
        'component-library',
        'icon-library',
    } <= ids
    assert 'netlify-forms' not in ids
    assert all(item['builtin'] for item in catalog)
    by_slug = {item['slug']: item for item in catalog}
    assert by_slug['brand-kit']['group'] == 'design'
    assert by_slug['seo-social']['group'] == 'launch'

    try:
        enabled = client.post('/api/plugins/seo-social/enable')
        assert enabled.status_code == 200
        assert enabled.json()['enabled'] is True
        assert client.delete('/api/plugins/seo-social').status_code == 400

        resp = client.post(
            '/api/generate',
            json={'prompt': 'Landing page for a coffee shop', 'session_id': 'plugin-seo'},
        )
        html = extract_complete_html(resp.text)
        assert 'property="og:title"' in html
        assert 'application/ld+json' in html
        assert 'data-purl-plugin="seo-social"' in html

        a11y = client.post('/api/plugins/a11y-pro/enable')
        assert a11y.status_code == 200
        resp = client.post(
            '/api/generate',
            json={'prompt': 'Landing page for a coffee shop', 'session_id': 'plugin-a11y'},
        )
        html = extract_complete_html(resp.text)
        assert 'purl-skip-link' in html
        assert 'id="main-content"' in html
    finally:
        _disable_all_plugins(client)

    resp = client.post(
        '/api/generate',
        json={'prompt': 'Landing page for a coffee shop', 'session_id': 'plugin-off'},
    )
    html = extract_complete_html(resp.text)
    assert 'property="og:title"' not in html
    assert 'purl-skip-link' not in html


def test_builtin_plugin_assets_and_custom_manifest(client, create_project):
    _disable_all_plugins(client)
    try:
        enabled = client.post('/api/plugins/conversion-cta/enable')
        assert enabled.status_code == 200
        plugin = enabled.json()
        assert len(plugin['preset_slugs']) == 2
        assert len(plugin['template_slugs']) == 3
        presets = client.get('/api/presets/custom').json()['presets']
        assert any(item['name'] == 'Direct response' for item in presets)
        templates = client.get('/api/templates').json()['templates']
        assert any(item['name'] == 'Lead magnet landing' for item in templates)
        assert any(item['name'] == 'Waitlist landing' for item in templates)

        disabled = client.post('/api/plugins/conversion-cta/disable')
        assert disabled.status_code == 200
        assert disabled.json()['enabled'] is False
        assert disabled.json()['preset_slugs'] == []
        assert not any(
            item['name'] == 'Direct response'
            for item in client.get('/api/presets/custom').json()['presets']
        )
        assert not any(
            item['name'] == 'Lead magnet landing'
            for item in client.get('/api/templates').json()['templates']
        )

        reserved = client.post(
            '/api/plugins/install',
            json={'manifest': {'id': 'seo-social', 'name': 'Duplicate', 'prompt': 'x'}},
        )
        assert reserved.status_code == 409

        custom = {
            'id': 'custom-head',
            'name': 'Custom head',
            'version': '1.2.0',
            'description': 'Adds a head meta and body snippet',
            'prompt': 'Keep the page calm.',
            'head': '<meta name="x-custom" content="1">',
            'body': '<div data-custom-snippet="1">Hello</div>',
        }
        installed = client.post('/api/plugins/install', json={'manifest': custom})
        assert installed.status_code == 201
        assert installed.json()['enabled'] is True

        project = create_project(current_code=_HTML)
        applied = client.post(f'/api/projects/{project["id"]}/plugins/apply')
        assert applied.status_code == 200
        body = applied.json()
        assert 'custom-head' in body['applied']
        assert 'name="x-custom"' in body['current_code']
        assert 'data-custom-snippet="1"' in body['current_code']

        assert client.delete('/api/plugins/custom-head').status_code == 204
    finally:
        _disable_all_plugins(client)
        client.delete('/api/plugins/custom-head')


@pytest.mark.asyncio
async def test_builtin_plugin_transforms_are_idempotent():
    plugins = [
        {'slug': item['id'], 'name': item['name'], 'manifest': item} for item in BUILTIN_PLUGINS
    ]
    html = _HTML.replace(
        '<footer data-purl-section="footer"><p>Footer</p></footer>',
        '<footer data-purl-section="footer"><p>Footer</p></footer>'
        '<img src="hero.png"><iframe src="https://example.com"></iframe>'
        '<a href="https://example.com" target="_blank">External</a>',
    )
    once = apply_plugins_to_html(html, plugins, prompt='Landing page for a coffee shop')
    assert 'property="og:title"' in once
    assert 'application/ld+json' in once
    assert 'purl-skip-link' in once
    assert 'id="main-content"' in once
    assert 'loading="lazy"' in once
    assert 'decoding="async"' in once
    assert 'dir="ltr"' in once
    assert 'purl-consent' in once
    assert 'rel="noopener noreferrer"' in once
    assert 'purl-rise' in once
    assert 'prefers-reduced-motion: reduce' in once
    assert apply_plugins_to_html(once, plugins, prompt='Landing page for a coffee shop') == once

    rtl_manifest = next(item for item in BUILTIN_PLUGINS if item['id'] == 'rtl-ready')
    rtl = [{'slug': 'rtl-ready', 'name': 'RTL', 'manifest': rtl_manifest}]
    arabic = apply_plugins_to_html(_HTML, rtl, prompt='صفحة هبوط لمقهى')
    assert 'dir="rtl"' in arabic
    assert 'lang="ar"' in arabic


def test_structured_data_plugin_extracts_article_product_and_faq():
    manifest = next(item for item in BUILTIN_PLUGINS if item['id'] == 'structured-data')
    plugins = [{'slug': 'structured-data', 'name': 'Structured Data', 'manifest': manifest}]
    html = (
        '<!DOCTYPE html><html lang="en"><head><title>Widget</title></head><body>'
        '<article><h1>Widget</h1><p>A useful widget for teams.</p>'
        '<time datetime="2026-03-01">March 1, 2026</time>'
        '<p>$42.00</p>'
        '<details><summary>Is it waterproof?</summary><p>Yes, IP68.</p></details>'
        '</article></body></html>'
    )
    out = apply_plugins_to_html(html, plugins, prompt='Product page for Widget')
    assert 'data-schema-type="WebPage"' in out
    assert 'data-schema-type="Article"' in out
    assert 'data-schema-type="Product"' in out
    assert 'data-schema-type="FAQPage"' in out
    assert '"price": "42.00"' in out
    assert '"priceCurrency": "USD"' in out
    assert '"name": "Is it waterproof?"' in out
    assert apply_plugins_to_html(out, plugins, prompt='Product page for Widget') == out


def test_local_business_plugin_adds_schema_and_templates(client):
    _disable_all_plugins(client)
    try:
        enabled = client.post('/api/plugins/local-business/enable')
        assert enabled.status_code == 200
        assert len(enabled.json()['template_slugs']) == 2
        templates = client.get('/api/templates').json()['templates']
        assert any(item['name'] == 'Cafe / restaurant' for item in templates)
        assert any(item['name'] == 'Service business' for item in templates)

        manifest = next(item for item in BUILTIN_PLUGINS if item['id'] == 'local-business')
        plugins = [{'slug': 'local-business', 'name': 'Local Business', 'manifest': manifest}]
        html = (
            '<!DOCTYPE html><html lang="en"><head><title>Cafe</title></head><body>'
            '<h1>Cafe</h1><address>12 Market Street</address>'
            '<a href="tel:+15550101234">Call</a>'
            '<p data-purl-section="hours">Mon-Fri 7-18</p></body></html>'
        )
        out = apply_plugins_to_html(html, plugins, prompt='Cafe page')
        assert 'data-schema-type="LocalBusiness"' in out
        assert '"telephone": "+15550101234"' in out
        assert '"streetAddress": "12 Market Street"' in out
        assert '"openingHours": "Mon-Fri 7-18"' in out
        assert apply_plugins_to_html(out, plugins, prompt='Cafe page') == out
    finally:
        _disable_all_plugins(client)


def test_forms_design_plugin_and_custom_netlify_postprocess(client):
    _disable_all_plugins(client)
    try:
        enabled = client.post('/api/plugins/forms-design/enable')
        assert enabled.status_code == 200
        assert len(enabled.json()['template_slugs']) == 2
        templates = client.get('/api/templates').json()['templates']
        assert any(item['name'] == 'Contact page' for item in templates)
        assert any(item['name'] == 'Booking request' for item in templates)

        custom = {
            'id': 'custom-netlify-forms',
            'name': 'Custom Netlify Forms',
            'version': '1.0.0',
            'description': 'Hosting-specific form postprocess installed as a custom plugin.',
            'prompt': 'Use semantic forms with labels and name attributes.',
            'postprocess': ['netlifyforms'],
        }
        installed = client.post('/api/plugins/install', json={'manifest': custom})
        assert installed.status_code == 201
        manifest = installed.json()['manifest']
        plugins = [
            {'slug': 'custom-netlify-forms', 'name': 'Custom Netlify Forms', 'manifest': manifest}
        ]
        html = (
            '<!DOCTYPE html><html lang="en"><head><title>Contact</title></head><body>'
            '<form id="contact"><label for="email">Email</label>'
            '<input id="email" name="email" type="email">'
            '<button type="submit">Send</button></form></body></html>'
        )
        out = apply_plugins_to_html(html, plugins, prompt='Contact page')
        assert 'data-netlify="true"' in out
        assert 'name="form-name"' in out
        assert 'value="contact"' in out
        assert 'netlify-honeypot="bot-field"' in out
        assert 'name="bot-field"' in out
        assert apply_plugins_to_html(out, plugins, prompt='Contact page') == out
        assert client.delete('/api/plugins/custom-netlify-forms').status_code == 204
    finally:
        _disable_all_plugins(client)


def test_pwa_plugin_and_site_manifest(client, create_project):
    _disable_all_plugins(client)
    try:
        enabled = client.post('/api/plugins/pwa/enable')
        assert enabled.status_code == 200
        assert enabled.json()['template_slugs'] == []

        manifest = next(item for item in BUILTIN_PLUGINS if item['id'] == 'pwa')
        plugins = [{'slug': 'pwa', 'name': 'PWA & Mobile', 'manifest': manifest}]
        out = apply_plugins_to_html(_HTML, plugins, prompt='Landing page')
        assert 'rel="manifest"' in out
        assert 'href="manifest.webmanifest"' in out
        assert 'name="theme-color"' in out
        assert 'rel="apple-touch-icon"' in out
        assert 'name="mobile-web-app-capable"' in out
        assert apply_plugins_to_html(out, plugins, prompt='Landing page') == out

        project = create_project(current_code=_HTML)
        files = client.get(f'/api/projects/{project["id"]}/site-files').json()['files']
        assert 'manifest.webmanifest' in files
        assert 'icon-192.svg' in files
        assert 'icon-512.svg' in files
        assert 'apple-touch-icon.svg' in files
        assert '"name": "Test Project"' in files['manifest.webmanifest']
        assert 'icon-512.svg' in files['manifest.webmanifest']
        assert '<svg' in files['icon-192.svg']
    finally:
        _disable_all_plugins(client)


def test_legal_and_content_plugin_templates(client):
    _disable_all_plugins(client)
    try:
        legal = client.post('/api/plugins/legal-consent/enable')
        assert legal.status_code == 200
        assert len(legal.json()['template_slugs']) == 2
        templates = client.get('/api/templates').json()['templates']
        assert any(item['name'] == 'Privacy policy' for item in templates)
        assert any(item['name'] == 'Terms of service' for item in templates)

        content = client.post('/api/plugins/content-studio/enable')
        assert content.status_code == 200
        assert len(content.json()['template_slugs']) == 3
        templates = client.get('/api/templates').json()['templates']
        assert any(item['name'] == 'FAQ page' for item in templates)
    finally:
        _disable_all_plugins(client)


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


def test_component_and_icon_plugins_transform_html():
    html = (
        '<!DOCTYPE html><html lang="en"><head><title>Site</title></head><body>'
        '<section data-purl-section="hero"><h1>Hi</h1>'
        '<button type="button">Start</button>'
        '<input type="email" placeholder="you@example.com">'
        '<div class="card">Card</div>'
        '<svg viewBox="0 0 24 24"><path d="M4 12h16"></path></svg>'
        '</section></body></html>'
    )
    plugins = [
        {
            'slug': 'component-library',
            'name': 'Components',
            'manifest': {'postprocess': ['components']},
        },
        {'slug': 'icon-library', 'name': 'Icons', 'manifest': {'postprocess': ['icons']}},
    ]
    once = apply_plugins_to_html(html, plugins, prompt='Landing page')
    assert 'purl-btn' in once
    assert 'purl-input' in once
    assert 'purl-card' in once
    assert 'data-purl-plugin="component-library"' in once
    assert 'data-purl-plugin="icon-library"' in once
    assert 'stroke="currentColor"' in once
    assert 'stroke-width="1.5"' in once
    assert 'aria-hidden="true"' in once
    assert apply_plugins_to_html(once, plugins, prompt='Landing page') == once
