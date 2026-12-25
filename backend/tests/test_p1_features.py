"""P1 tests: QA, design systems, section edits, element patching, eval harness."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from helpers import extract_complete_html, parse_sse

from app.services.design_system_service import (
    UrlExtractionError,
    contrast_ratio,
    design_system_markdown,
    extract_from_html,
    extract_from_url,
    figma_variables,
    normalize_design_system,
    shadcn_css,
    tailwind_config,
    validate_contrast,
)
from app.services.qa_service import run_qa
from app.services.section_service import patch_element, replace_section, split_sections

_GOOD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Good page</title>
  <meta name="description" content="A well-formed page">
  <style>
    :root { --color-primary: #D8492F; --color-background: #F7F5F0; --color-text: #171614; }
    body { font-family: 'DM Sans', sans-serif; background: var(--color-background); color: var(--color-text); }
  </style>
</head>
<body>
  <header data-purl-section="header"><nav aria-label="Main"><a href="#main">Skip</a></nav></header>
  <main id="main">
    <section data-purl-section="hero">
      <h1>Build faster</h1>
      <p>Concrete copy for a real product.</p>
      <img src="data:image/png;base64,AAAA" alt="Product screenshot" width="640" height="360">
      <form><label for="email">Email</label><input id="email" type="email" autocomplete="email"></form>
      <button type="button">Start free</button>
    </section>
  </main>
  <footer data-purl-section="footer"><p>© 2026</p></footer>
</body>
</html>"""

_BAD_HTML = """<html><head></head><body>
  <img src="x.png">
  <h2>Skipped heading</h2>
  <form><input type="text"></form>
  <a href="">empty link</a>
  <p>Lorem ipsum dolor sit amet</p>
</body></html>"""


@pytest.mark.asyncio
async def test_qa_static_passes_good_page():
    report = await run_qa(_GOOD_HTML, use_browser=False, use_vision=False)
    errors = [issue for issue in report['issues'] if issue['severity'] == 'error']
    assert errors == []
    assert report['passed'] is True
    assert report['score'] >= 90
    assert report['checks']['static']['h1_count'] == 1


@pytest.mark.asyncio
async def test_qa_static_reports_bad_page():
    report = await run_qa(_BAD_HTML, use_browser=False, use_vision=False)
    messages = ' | '.join(issue['message'] for issue in report['issues'])
    assert report['passed'] is False
    assert 'DOCTYPE' in messages
    assert 'No <h1>' in messages
    assert 'alt' in messages
    assert 'label' in messages
    assert 'Placeholder copy' in messages
    assert 'lang' in messages
    assert 'viewport' in messages


@pytest.mark.asyncio
async def test_qa_design_system_checks_tokens():
    ds = normalize_design_system(
        {'tokens': {'colors': {'primary': '#123456', 'background': '#FFFFFF', 'text': '#000000'}}}
    )
    report = await run_qa(_GOOD_HTML, design_system=ds, use_browser=False, use_vision=False)
    messages = ' | '.join(issue['message'] for issue in report['issues'])
    assert 'Design-system colors not found' in messages


def test_contrast_ratio_and_validation():
    assert contrast_ratio('#000000', '#FFFFFF') > 20
    assert contrast_ratio('#777777', '#FFFFFF') < 4.5
    ds = normalize_design_system(
        {'tokens': {'colors': {'text': '#CCCCCC', 'background': '#FFFFFF', 'muted': '#EEEEEE'}}}
    )
    issues = validate_contrast(ds)
    assert any('body text on background' in issue for issue in issues)


def test_extract_design_system_from_html():
    html = """<html><head><style>
      :root { --color-primary: #e03c31; --color-bg: #f2f0eb; --color-text: #111111; }
      body { font-family: 'Space Grotesk', sans-serif; }
      h1 { font-family: 'Playfair Display', serif; }
      .card { border-radius: 12px; padding: 24px; }
    </style></head><body><h1>Hi</h1><button>Go</button><form><input></form></body></html>"""
    ds = extract_from_html(html, name='Test')
    colors = ds['tokens']['colors']
    assert colors['primary'] == '#E03C31'
    assert colors['background'] == '#F2F0EB'
    assert colors['text'] == '#111111'
    assert ds['tokens']['fonts']['display'] in ('Space Grotesk', 'Playfair Display')
    assert '12px' in ds['tokens']['radii']
    assert 'button' in ds['components']


def test_design_system_export_formats():
    ds = normalize_design_system({'name': 'Acme', 'tokens': {'colors': {'primary': '#112233'}}})
    md = design_system_markdown(ds)
    assert '# Acme — Design System' in md
    assert 'primary: "#112233"' in md
    tailwind = tailwind_config(ds)
    assert "primary: '#112233'" in tailwind
    figma = figma_variables(ds)
    assert figma['variables']['color/primary']['value'] == '#112233'
    assert '--primary: #112233' in shadcn_css(ds)


@pytest.mark.asyncio
async def test_extract_from_url_blocks_private_addresses():
    with pytest.raises(UrlExtractionError):
        await extract_from_url('http://127.0.0.1:8000/')
    with pytest.raises(UrlExtractionError):
        await extract_from_url('http://localhost/')
    with pytest.raises(UrlExtractionError):
        await extract_from_url('file:///etc/passwd')


def test_design_system_endpoints(client, create_project):
    project = create_project()
    project_id = project['id']
    updated = client.put(
        f'/api/projects/{project_id}/design-system',
        json={
            'design_system': {
                'name': 'Acme',
                'locked': True,
                'tokens': {'colors': {'primary': '#112233'}},
            }
        },
    )
    assert updated.status_code == 200
    assert updated.json()['design_system']['locked'] is True

    fetched = client.get(f'/api/projects/{project_id}/design-system')
    assert fetched.json()['design_system']['tokens']['colors']['primary'] == '#112233'

    md = client.get(
        f'/api/projects/{project_id}/design-system/export', params={'format': 'design-md'}
    )
    assert md.status_code == 200
    assert '# Acme — Design System' in md.text

    tokens = client.get(
        f'/api/projects/{project_id}/design-system/export', params={'format': 'tokens'}
    )
    assert json.loads(tokens.text)['colors']['primary'] == '#112233'

    bad = client.get(f'/api/projects/{project_id}/design-system/export', params={'format': 'nope'})
    assert bad.status_code == 400


def test_design_system_extract_endpoint(client):
    resp = client.post(
        '/api/design-system/extract',
        json={
            'code': '<html><head><style>:root{--color-primary:#ff0000}</style></head><body><h1>x</h1></body></html>'
        },
    )
    assert resp.status_code == 200
    assert resp.json()['design_system']['tokens']['colors']['primary'] == '#FF0000'

    blocked = client.post('/api/design-system/extract', json={'url': 'http://127.0.0.1:8000'})
    assert blocked.status_code == 400


def test_split_and_replace_section():
    html = (
        '<!DOCTYPE html><html><body>'
        '<header data-purl-section="header"><h1>Brand</h1></header>'
        '<section data-purl-section="hero"><h2>Hero</h2><p>Old</p></section>'
        '<footer data-purl-section="footer"><p>Footer</p></footer>'
        '</body></html>'
    )
    sections = split_sections(html)
    assert [section['id'] for section in sections] == ['header', 'hero', 'footer']
    assert sections[1]['title'] == 'Hero'

    replaced = replace_section(html, 'hero', '<section><h2>New hero</h2><p>Fresh</p></section>')
    assert 'New hero' in replaced
    assert 'Old' not in replaced
    assert 'data-purl-section="hero"' in replaced
    with pytest.raises(ValueError):
        replace_section(html, 'missing', '<section>x</section>')


def test_patch_element_text_styles_and_attributes():
    html = '<!DOCTYPE html><html><body><button id="cta" class="btn" style="color: red">Go</button></body></html>'
    patched = patch_element(
        html,
        '#cta',
        {
            'text': 'Start now',
            'styles': {'background-color': '#112233', 'color': None},
            'attributes': {'aria-label': 'Start now', 'disabled': None},
        },
    )
    assert 'Start now' in patched
    assert 'background-color: #112233' in patched
    assert 'color: red' not in patched
    assert 'aria-label="Start now"' in patched
    with pytest.raises(ValueError):
        patch_element(html, '#missing', {'text': 'x'})


def test_patch_endpoint(client):
    code = '<!DOCTYPE html><html><body><h1 id="title">Old</h1></body></html>'
    resp = client.post(
        '/api/patch',
        json={'code': code, 'selector': '#title', 'changes': {'text': 'New title'}},
    )
    assert resp.status_code == 200
    assert 'New title' in resp.json()['code']

    bad = client.post(
        '/api/patch',
        json={'code': code, 'selector': '#missing', 'changes': {'text': 'x'}},
    )
    assert bad.status_code == 400


def test_section_regenerate_mock(client):
    code = (
        '<!DOCTYPE html><html><body>'
        '<section data-purl-section="hero"><h2>Hero</h2></section>'
        '<section data-purl-section="cta"><h2>CTA</h2></section>'
        '</body></html>'
    )
    resp = client.post(
        '/api/sections/regenerate',
        json={'code': code, 'section_id': 'hero', 'instruction': 'Make it bolder'},
    )
    assert resp.status_code == 200
    events = parse_sse(resp.text)
    assert 'section' in [event['type'] for event in events]
    html = extract_complete_html(resp.text)
    assert 'data-regenerated="true"' in html
    assert 'CTA' in html


def test_iterate_with_section_id_routes_to_section_regen(client):
    code = (
        '<!DOCTYPE html><html><body>'
        '<section data-purl-section="hero"><h2>Hero</h2></section>'
        '</body></html>'
    )
    resp = client.post(
        '/api/iterate',
        json={'current_code': code, 'message': 'Bolder', 'section_id': 'hero'},
    )
    assert resp.status_code == 200
    assert 'data-regenerated="true"' in extract_complete_html(resp.text)


def test_qa_endpoint(client):
    resp = client.post('/api/qa', json={'code': _BAD_HTML, 'use_browser': False})
    assert resp.status_code == 200
    body = resp.json()
    assert body['passed'] is False
    assert body['issues']


def test_structured_iterate_emits_qa_and_complete(client):
    code = '<!DOCTYPE html><html><body><h1>Hello</h1></body></html>'
    resp = client.post('/api/iterate', json={'current_code': code, 'message': 'Make it blue'})
    events = parse_sse(resp.text)
    types = [event['type'] for event in events]
    assert 'qa' in types
    assert 'complete' in types
    assert '<!-- Iteration' in extract_complete_html(resp.text)


@pytest.mark.asyncio
async def test_eval_harness_runs_in_mock_mode(tmp_path):
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'evals'))
    import run_eval

    briefs = run_eval.load_briefs()[:2]
    results, summary = await run_eval.evaluate(briefs, mock=True, browser=False)
    assert summary['count'] == 2
    assert summary['avg_score'] > 0
    assert len(results) == 2
    assert results[0]['purl']['score'] >= 0
    markdown = run_eval.render_markdown(results, summary)
    assert '# Purl design benchmark' in markdown
    assert briefs[0]['id'] in markdown
    out = tmp_path / 'report.md'
    out.write_text(markdown, encoding='utf-8')
    assert out.read_text(encoding='utf-8')
