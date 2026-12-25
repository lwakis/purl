"""P2 tests: templates, custom presets, sharing, deploy, exports, MCP, CLI, multi-page, URL import."""

from __future__ import annotations

import io
import json
import zipfile

import httpx
import pytest
from helpers import parse_sse

from app.services import design_system_service
from app.services.deploy_service import deploy_github_pages, deploy_netlify
from app.services.export_service import build_export
from app.services.prompt_service import build_system_prompt

_SAMPLE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Sample</title>
  <style>
    :root { --color-primary: #D8492F; }
    body { font-family: 'DM Sans', sans-serif; margin: 0; }
    .btn { padding: 12px 20px; border-radius: 8px; }
  </style>
</head>
<body>
  <header data-purl-section="header"><nav><a href="#main">Brand</a></nav></header>
  <main id="main">
    <section data-purl-section="hero">
      <h1>Hello world</h1>
      <p class="lead">A concrete product promise.</p>
      <button class="btn" type="button">Start free</button>
      <img src="data:image/png;base64,AAAA" alt="Preview" width="640" height="360">
    </section>
  </main>
  <footer data-purl-section="footer"><p>© 2026</p></footer>
  <script>document.querySelectorAll('.btn').forEach(function (b) { b.addEventListener('click', function () {}); });</script>
</body>
</html>"""


def _open_zip(content: bytes) -> zipfile.ZipFile:
    return zipfile.ZipFile(io.BytesIO(content))


def test_templates_are_seeded_and_usable(client):
    listed = client.get('/api/templates')
    assert listed.status_code == 200
    templates = listed.json()['templates']
    assert len(templates) >= 10
    slugs = {template['slug'] for template in templates}
    assert 'morrow-swiss' in slugs
    assert 'analytics-dashboard' in slugs

    detail = client.get('/api/templates/morrow-swiss')
    assert detail.status_code == 200
    assert 'data-preset="swiss"' in detail.json()['html']

    used = client.post('/api/templates/morrow-swiss/use', json={'session_id': 'ses-tpl'})
    assert used.status_code == 201
    project = used.json()
    assert project['preset'] == 'swiss'
    assert 'data-preset="swiss"' in project['current_code']
    assert project['session_id'] == 'ses-tpl'

    assert client.get('/api/templates/missing').status_code == 404


def test_custom_presets_crud_and_prompt_injection(client):
    created = client.post(
        '/api/presets/custom',
        json={
            'name': 'Neon',
            'description': 'Cyberpunk glow',
            'swatch': ['#0B0F1A', '#E6F1FF', '#00F0FF'],
            'fragment': 'Apply a neon cyberpunk direction with glowing borders and dark surfaces.',
        },
    )
    assert created.status_code == 201
    preset = created.json()
    assert preset['id'].startswith('custom-neon')
    assert preset['custom'] is True

    listed = client.get('/api/presets').json()['presets']
    assert len(listed) == 8
    assert any(item['id'] == preset['id'] for item in listed)

    prompt = build_system_prompt(preset=preset['id'])
    assert 'neon cyberpunk direction' in prompt

    custom_list = client.get('/api/presets/custom').json()['presets']
    assert any(item['id'] == preset['id'] for item in custom_list)

    deleted = client.delete(f'/api/presets/custom/{preset["id"]}')
    assert deleted.status_code == 204
    assert len(client.get('/api/presets').json()['presets']) == 7
    assert client.delete(f'/api/presets/custom/{preset["id"]}').status_code == 404


def test_share_link_lifecycle(client, create_project):
    project = create_project(current_code=_SAMPLE_HTML)
    project_id = project['id']

    created = client.post(f'/api/projects/{project_id}/share', json={})
    assert created.status_code == 201
    link = created.json()
    assert link['token']
    assert link['path'] == f'/share/{link["token"]}'

    public = client.get(link['path'])
    assert public.status_code == 200
    assert 'Hello world' in public.text
    assert "default-src 'none'" in public.headers['Content-Security-Policy']
    assert public.headers['X-Robots-Tag'] == 'noindex'

    shares = client.get(f'/api/projects/{project_id}/shares').json()
    assert shares[0]['views'] == 1

    revoked = client.delete(f'/api/share/{link["id"]}')
    assert revoked.status_code == 204
    assert client.get(link['path']).status_code == 404


def test_share_requires_content(client, create_project):
    project = create_project(current_code='')
    resp = client.post(f'/api/projects/{project["id"]}/share', json={})
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_deploy_netlify_with_mock_transport():
    calls: list[tuple[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, str(request.url)))
        if request.method == 'POST' and request.url.path == '/api/v1/sites':
            return httpx.Response(200, json={'id': 'site-1', 'url': 'https://site-1.netlify.app'})
        if request.method == 'POST' and request.url.path == '/api/v1/sites/site-1/deploys':
            return httpx.Response(
                200, json={'id': 'dep-1', 'ssl_url': 'https://site-1.netlify.app'}
            )
        return httpx.Response(404)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        result = await deploy_netlify(_SAMPLE_HTML, 'My Site', token='tok', client=http)
    assert result['url'] == 'https://site-1.netlify.app'
    assert result['site_id'] == 'site-1'
    assert ('POST', 'https://api.netlify.com/api/v1/sites') in calls


@pytest.mark.asyncio
async def test_deploy_github_pages_with_mock_transport():
    calls: list[tuple[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path))
        path = request.url.path
        if path == '/repos/acme/site' and request.method == 'GET':
            return httpx.Response(200, json={'default_branch': 'main'})
        if path == '/repos/acme/site/git/ref/heads/gh-pages':
            return httpx.Response(404, json={'message': 'Not Found'})
        if path == '/repos/acme/site/git/ref/heads/main':
            return httpx.Response(200, json={'object': {'sha': 'abc123'}})
        if path == '/repos/acme/site/git/refs' and request.method == 'POST':
            return httpx.Response(201, json={'ref': 'refs/heads/gh-pages'})
        if path == '/repos/acme/site/contents/index.html' and request.method == 'GET':
            return httpx.Response(404, json={'message': 'Not Found'})
        if path == '/repos/acme/site/contents/index.html' and request.method == 'PUT':
            return httpx.Response(200, json={'commit': {'sha': 'def456'}})
        return httpx.Response(404)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        result = await deploy_github_pages(_SAMPLE_HTML, repo='acme/site', token='tok', client=http)
    assert result['url'] == 'https://acme.github.io/site/'
    assert result['commit'] == 'def456'
    assert ('PUT', '/repos/acme/site/contents/index.html') in calls


def test_deploy_endpoint_requires_token(client, create_project):
    project = create_project(current_code=_SAMPLE_HTML)
    resp = client.post(f'/api/projects/{project["id"]}/deploy', json={'provider': 'netlify'})
    assert resp.status_code == 400
    assert 'NETLIFY_AUTH_TOKEN' in resp.json()['detail']


def test_export_react_project_splits_components_and_validates(client):
    resp = client.post('/api/export', json={'code': _SAMPLE_HTML, 'format': 'react'})
    assert resp.status_code == 200
    assert resp.headers['content-type'].startswith('application/zip')
    assert resp.headers['X-Purl-Build-Verified'] == 'true'
    with _open_zip(resp.content) as archive:
        names = archive.namelist()
        app = archive.read('src/App.jsx').decode()
        hero = archive.read('src/components/Hero.jsx').decode()
        legacy = archive.read('src/legacy.js').decode()
        styles = archive.read('src/styles.css').decode()
    assert 'src/App.jsx' in names
    assert 'src/components/Header.jsx' in names
    assert 'src/components/Hero.jsx' in names
    assert 'src/components/Footer.jsx' in names
    assert 'import Header' in app
    assert 'className="purl-page"' in app
    assert 'className="btn"' in hero
    assert 'initLegacy' in legacy
    assert 'font-family' in styles


def test_export_is_deterministic_and_supports_all_formats(client):
    payload = {'code': _SAMPLE_HTML, 'format': 'react'}
    first = client.post('/api/export', json=payload).content
    second = client.post('/api/export', json=payload).content
    assert first == second

    expected = {
        'html': 'index.html',
        'vue': 'src/App.vue',
        'svelte': 'src/App.svelte',
        'astro': 'src/pages/index.astro',
        'tailwind': 'tailwind.config.js',
        'figma': 'DESIGN.md',
    }
    for fmt, filename in expected.items():
        resp = client.post('/api/export', json={'code': _SAMPLE_HTML, 'format': fmt})
        assert resp.status_code == 200, fmt
        with _open_zip(resp.content) as archive:
            assert filename in archive.namelist(), fmt

    bad = client.post('/api/export', json={'code': _SAMPLE_HTML, 'format': 'unknown'})
    assert bad.status_code == 400


def test_build_export_figma_contains_tokens():
    exported = build_export(_SAMPLE_HTML, 'figma')
    with _open_zip(exported['content']) as archive:
        assert 'DESIGN.md' in archive.namelist()
        assert 'tokens.json' in archive.namelist()
        assert 'figma-variables.json' in archive.namelist()
        variables = json.loads(archive.read('figma-variables.json'))
        assert variables['variables']


@pytest.mark.asyncio
async def test_mcp_protocol_and_tools():
    from app.mcp_server import handle_message

    init = await handle_message({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}})
    assert init['result']['protocolVersion'] == '2024-11-05'
    assert init['result']['serverInfo']['name'] == 'purl'

    listed = await handle_message({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})
    names = {tool['name'] for tool in listed['result']['tools']}
    assert {'generate_page', 'iterate_page', 'run_qa', 'export_design_system'} <= names

    templates = await handle_message(
        {
            'jsonrpc': '2.0',
            'id': 3,
            'method': 'tools/call',
            'params': {'name': 'list_templates', 'arguments': {}},
        }
    )
    payload = json.loads(templates['result']['content'][0]['text'])
    assert len(payload['templates']) >= 10

    patched = await handle_message(
        {
            'jsonrpc': '2.0',
            'id': 4,
            'method': 'tools/call',
            'params': {
                'name': 'patch_element',
                'arguments': {
                    'code': '<html><body><h1 id="t">Old</h1></body></html>',
                    'selector': '#t',
                    'changes': {'text': 'New'},
                },
            },
        }
    )
    assert 'New' in json.loads(patched['result']['content'][0]['text'])['code']

    unknown = await handle_message({'jsonrpc': '2.0', 'id': 5, 'method': 'nope'})
    assert unknown['error']['code'] == -32601


def test_cli_qa_and_export_locally(tmp_path, capsys):
    from app.cli import main

    html_file = tmp_path / 'page.html'
    html_file.write_text(_SAMPLE_HTML, encoding='utf-8')
    report = tmp_path / 'qa.json'

    with pytest.raises(SystemExit) as exc:
        main(['qa', str(html_file), '--no-browser', '--json', '--report', str(report)])
    assert exc.value.code == 0
    output = json.loads(capsys.readouterr().out)
    assert 'score' in output
    assert json.loads(report.read_text(encoding='utf-8'))['score'] == output['score']

    out_zip = tmp_path / 'react.zip'
    with pytest.raises(SystemExit) as exc2:
        main(['export', str(html_file), '--format', 'react', '--out', str(out_zip)])
    assert exc2.value.code == 0
    assert out_zip.is_file()
    with _open_zip(out_zip.read_bytes()) as archive:
        assert 'src/App.jsx' in archive.namelist()


def test_cli_parser_generate():
    from app.cli import build_parser

    args = build_parser().parse_args(
        ['generate', 'A landing page', '--preset', 'warm', '--out', 'x.html']
    )
    assert args.command == 'generate'
    assert args.prompt == 'A landing page'
    assert args.preset == 'warm'


def test_generate_site_streams_pages_and_persists(client, create_project):
    project = create_project(name='Site project')
    project_id = project['id']
    resp = client.post(
        '/api/generate-site',
        json={'prompt': 'Landing page for a coffee roastery', 'project_id': project_id},
    )
    assert resp.status_code == 200
    events = parse_sse(resp.text)
    types = [event['type'] for event in events]
    assert 'site_plan' in types
    assert 'page_start' in types
    assert 'page_complete' in types
    assert 'site_complete' in types
    assert 'complete' in types

    site = json.loads(next(e['content'] for e in events if e['type'] == 'site_complete'))
    assert len(site['pages']) >= 3
    assert all(page['html'].startswith('<!DOCTYPE html>') for page in site['pages'])

    pages = client.get(f'/api/projects/{project_id}/pages').json()
    assert len(pages) >= 3
    assert pages[0]['is_home'] is True
    project_after = client.get(f'/api/projects/{project_id}').json()
    assert project_after['site_plan']['pages']


def test_import_url_endpoint(client, monkeypatch):
    async def fake_extract(url: str):
        return {
            'url': url,
            'design_system': {'name': 'Example', 'tokens': {'colors': {'primary': '#123456'}}},
            'meta': {
                'title': 'Example Co',
                'description': 'We make widgets',
                'headings': ['Widgets for teams'],
                'nav': ['Home', 'Pricing'],
                'text_excerpt': 'Widgets for teams',
            },
        }

    monkeypatch.setattr(design_system_service, 'extract_from_url', fake_extract)
    resp = client.post('/api/import/url', json={'url': 'https://example.com'})
    assert resp.status_code == 200
    body = resp.json()
    assert body['design_system']['tokens']['colors']['primary'] == '#123456'
    assert 'Example Co' in body['prompt']
    assert body['meta']['title'] == 'Example Co'
