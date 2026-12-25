"""Tests for the quality pass: QA depth, export builds, semantic diff, site deploy/share."""

from __future__ import annotations

import io
import json
import zipfile

import httpx
import pytest

from app.cli import main
from app.mcp_server import handle_message
from app.services import qa_service
from app.services.deploy_service import DeployError, deploy_github_pages, deploy_netlify
from app.services.design_system_service import (
    normalize_design_system,
    validate_design_system_contract,
)
from app.services.export_build_service import verify_export_build
from app.services.export_service import build_export
from app.services.qa_service import _browser_issues, run_qa
from app.services.section_service import semantic_diff

_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quality</title>
<style>:root { --color-primary: #D8492F; --color-background: #F7F5F0; --color-text: #171614; }</style>
</head><body>
<header data-purl-section="header"><nav><a href="#features">Features</a></nav></header>
<section data-purl-section="hero"><h1>Hello</h1><a href="#missing">Broken</a></section>
<section data-purl-section="features" id="features"><h2>Features</h2></section>
</body></html>"""


def test_semantic_diff_reports_changed_added_removed():
    old = (
        '<html><body>'
        '<section data-purl-section="hero"><h1>Old</h1></section>'
        '<section data-purl-section="pricing"><h2>Pricing</h2></section>'
        '</body></html>'
    )
    new = (
        '<html><body>'
        '<section data-purl-section="hero"><h1>New</h1></section>'
        '<section data-purl-section="faq"><h2>FAQ</h2></section>'
        '</body></html>'
    )
    result = semantic_diff(old, new)
    statuses = {section['id']: section['status'] for section in result['sections']}
    assert statuses == {'hero': 'changed', 'faq': 'added', 'pricing': 'removed'}
    assert result['summary'] == {'added': 1, 'removed': 1, 'changed': 1, 'unchanged': 0}


def test_semantic_diff_api_and_cli(client, tmp_path, capsys):
    resp = client.post(
        '/api/diff',
        json={
            'old_code': '<section data-purl-section="hero"><h1>Old</h1></section>',
            'new_code': '<section data-purl-section="hero"><h1>New</h1></section>',
        },
    )
    assert resp.status_code == 200
    assert resp.json()['summary']['changed'] == 1

    old_file = tmp_path / 'old.html'
    new_file = tmp_path / 'new.html'
    old_file.write_text('<section data-purl-section="hero"><h1>Old</h1></section>')
    new_file.write_text('<section data-purl-section="hero"><h1>New</h1></section>')
    with pytest.raises(SystemExit) as exc:
        main(['diff', str(old_file), str(new_file), '--json'])
    assert exc.value.code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload['summary']['changed'] == 1


@pytest.mark.asyncio
async def test_mcp_semantic_diff_tool():
    response = await handle_message(
        {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'semantic_diff',
                'arguments': {
                    'old_code': '<section data-purl-section="hero"><h1>Old</h1></section>',
                    'new_code': '<section data-purl-section="hero"><h1>New</h1></section>',
                },
            },
        }
    )
    payload = json.loads(response['result']['content'][0]['text'])
    assert payload['summary']['changed'] == 1


def test_design_system_contract_detects_changed_and_missing_tokens():
    ds = normalize_design_system(
        {
            'locked': True,
            'tokens': {
                'colors': {'primary': '#123456', 'background': '#FFFFFF', 'text': '#000000'},
                'fonts': {'display': 'Space Grotesk', 'body': 'DM Sans'},
            },
        }
    )
    html = (
        '<html><head><style>:root { --color-primary: #FF0000; '
        '--color-background: #FFFFFF; --color-text: #000000; '
        "--font-display: 'Space Grotesk'; --font-body: 'DM Sans'; }</style></head></html>"
    )
    issues = validate_design_system_contract(html, ds)
    messages = ' | '.join(issue['message'] for issue in issues)
    assert '--color-primary changed from #123456 to #FF0000' in messages
    assert all(issue['severity'] == 'error' for issue in issues)

    missing = validate_design_system_contract('<html><body>plain</body></html>', ds)
    assert any('Design-system colors not found' in issue['message'] for issue in missing)


@pytest.mark.asyncio
async def test_qa_static_checks_broken_anchor_and_blocking_script():
    html = (
        '<!DOCTYPE html><html lang="en"><head>'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Test</title><script src="https://cdn.example/app.js"></script>'
        '</head><body><h1>Hi</h1><a href="#missing">Broken</a></body></html>'
    )
    report = await run_qa(html, use_browser=False, use_vision=False)
    messages = ' | '.join(issue['message'] for issue in report['issues'])
    assert 'Broken anchor link: #missing' in messages
    assert 'render-blocking script' in messages
    assert report['checks']['static']['broken_links'] == 1


def test_browser_issues_parse_links_fonts_performance_and_visual():
    payload = {
        'ok': True,
        'viewports': [
            {
                'width': 375,
                'brokenLinks': [{'href': '#missing', 'text': 'Broken'}],
                'failedFonts': [{'url': 'https://fonts.gstatic.com/x.woff2', 'error': 'failed'}],
                'performance': {
                    'lcpMs': 3000,
                    'cls': 0.2,
                    'transferBytes': 2_000_000,
                    'requests': 70,
                    'renderBlocking': 1,
                },
            }
        ],
        'visual': [{'name': 'desktop', 'status': 'mismatch', 'diffRatio': 0.2}],
    }
    issues = _browser_issues(payload)
    categories = {issue['category'] for issue in issues}
    assert {'links', 'fonts', 'performance', 'visual'} <= categories
    messages = ' | '.join(issue['message'] for issue in issues)
    assert 'Broken link: #missing' in messages
    assert 'Font failed to load' in messages
    assert 'LCP is 3000 ms' in messages
    assert 'Visual regression on desktop' in messages


@pytest.mark.asyncio
async def test_run_qa_passes_baseline_options(monkeypatch):
    captured: dict = {}

    def fake_browser(html, *, screenshots=False, baseline_dir=None, update_baseline=False):
        captured.update(
            screenshots=screenshots,
            baseline_dir=baseline_dir,
            update_baseline=update_baseline,
        )
        return {'available': True, 'ok': True, 'viewports': [], 'visual': []}

    monkeypatch.setattr(qa_service, '_run_browser_qa', fake_browser)
    await run_qa(
        _HTML,
        use_browser=True,
        use_vision=False,
        baseline_dir='/tmp/purl-baselines',
        update_baseline=True,
    )
    assert captured == {
        'screenshots': False,
        'baseline_dir': '/tmp/purl-baselines',
        'update_baseline': True,
    }


def test_export_build_service_skips_and_runs_fake_npm(tmp_path):
    skipped = verify_export_build('html', _HTML)
    assert skipped['ok'] is True and skipped['skipped'] is True

    missing = verify_export_build('react', _HTML, npm=str(tmp_path / 'missing-npm'))
    assert missing['ok'] is False and missing['skipped'] is True

    log = tmp_path / 'npm.log'
    fake_npm = tmp_path / 'fake-npm'
    fake_npm.write_text(
        f'#!/bin/sh\necho "$@" >> "{log}"\nexit 0\n',
        encoding='utf-8',
    )
    fake_npm.chmod(0o755)
    result = verify_export_build('react', _HTML, npm=str(fake_npm))
    assert result['ok'] is True and result['skipped'] is False
    assert len(result['steps']) == 2
    assert 'install' in log.read_text()
    assert 'run build' in log.read_text()


def test_export_api_verify_build_header_and_failure(client, monkeypatch):
    from app.routers import export as export_router

    monkeypatch.setattr(
        export_router,
        'verify_export_build',
        lambda *args, **kwargs: {'ok': True, 'skipped': False, 'format': 'react'},
    )
    resp = client.post('/api/export', json={'code': _HTML, 'format': 'react', 'verify_build': True})
    assert resp.status_code == 200
    assert resp.headers['X-Purl-Build-Checked'] == 'true'

    monkeypatch.setattr(
        export_router,
        'verify_export_build',
        lambda *args, **kwargs: {'ok': False, 'skipped': False, 'error': 'build broke'},
    )
    failed = client.post(
        '/api/export', json={'code': _HTML, 'format': 'react', 'verify_build': True}
    )
    assert failed.status_code == 422
    assert 'build broke' in failed.json()['detail']


def test_site_share_serves_pages_and_rewrites_navigation(client, create_project):
    project = create_project(current_code='<html>home</html>')
    project_id = project['id']
    client.post(
        f'/api/projects/{project_id}/pages',
        json={
            'slug': 'home',
            'title': 'Home',
            'html': '<html><body><nav><a href="about.html">About</a></nav>Home</body></html>',
            'is_home': True,
        },
    )
    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'about', 'title': 'About', 'html': '<html><body>About page</body></html>'},
    )
    link = client.post(f'/api/projects/{project_id}/share', json={}).json()
    assert link['site'] is True
    root = client.get(link['path'])
    assert root.status_code == 200
    assert f'href="/share/{link["token"]}/about"' in root.text
    about = client.get(f'{link["path"]}/about')
    assert about.status_code == 200
    assert 'About page' in about.text

    page_link = client.post(f'/api/projects/{project_id}/share', json={'page_slug': 'home'}).json()
    assert page_link['site'] is False
    assert client.get(f'{page_link["path"]}/about').status_code == 404


@pytest.mark.asyncio
async def test_deploy_netlify_site_zip_contains_all_pages():
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == 'POST' and request.url.path == '/api/v1/sites':
            return httpx.Response(200, json={'id': 'site-1'})
        if request.method == 'POST' and request.url.path == '/api/v1/sites/site-1/deploys':
            captured['zip'] = request.content
            return httpx.Response(
                200, json={'id': 'dep-1', 'ssl_url': 'https://site-1.netlify.app'}
            )
        return httpx.Response(404)

    pages = [
        {'slug': 'home', 'html': '<html>home</html>', 'is_home': True},
        {'slug': 'about', 'html': '<html>about</html>', 'is_home': False},
    ]
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        result = await deploy_netlify(
            '<html>home</html>', 'My Site', token='tok', pages=pages, client=http
        )
    assert result['url'] == 'https://site-1.netlify.app'
    with zipfile.ZipFile(io.BytesIO(captured['zip'])) as archive:
        assert set(archive.namelist()) == {'index.html', 'about.html'}


@pytest.mark.asyncio
async def test_deploy_github_pages_rejects_missing_head_sha():
    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == '/repos/acme/site' and request.method == 'GET':
            return httpx.Response(200, json={'default_branch': 'main'})
        if path == '/repos/acme/site/git/ref/heads/gh-pages':
            return httpx.Response(200, json={'object': {}})
        return httpx.Response(404)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        with pytest.raises(DeployError, match='base commit'):
            await deploy_github_pages(
                '<html>home</html>',
                repo='acme/site',
                token='tok',
                pages=[{'slug': 'home', 'html': '<html>home</html>', 'is_home': True}],
                client=http,
            )


@pytest.mark.asyncio
async def test_deploy_github_pages_site_uses_git_data_api():
    calls: list[tuple[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path))
        path = request.url.path
        if path == '/repos/acme/site' and request.method == 'GET':
            return httpx.Response(200, json={'default_branch': 'main'})
        if path == '/repos/acme/site/git/ref/heads/gh-pages':
            return httpx.Response(200, json={'object': {'sha': 'head1'}})
        if path == '/repos/acme/site/git/commits/head1':
            return httpx.Response(200, json={'tree': {'sha': 'tree0'}})
        if path == '/repos/acme/site/git/blobs' and request.method == 'POST':
            return httpx.Response(201, json={'sha': 'blob1'})
        if path == '/repos/acme/site/git/trees' and request.method == 'POST':
            return httpx.Response(201, json={'sha': 'tree1'})
        if path == '/repos/acme/site/git/commits' and request.method == 'POST':
            return httpx.Response(201, json={'sha': 'commit1'})
        if path == '/repos/acme/site/git/refs/heads/gh-pages' and request.method == 'PATCH':
            return httpx.Response(200, json={'ref': 'refs/heads/gh-pages'})
        return httpx.Response(404)

    pages = [
        {'slug': 'home', 'html': '<html>home</html>', 'is_home': True},
        {'slug': 'about', 'html': '<html>about</html>', 'is_home': False},
    ]
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        result = await deploy_github_pages(
            '<html>home</html>', repo='acme/site', token='tok', pages=pages, client=http
        )
    assert result['url'] == 'https://acme.github.io/site/'
    assert result['commit'] == 'commit1'
    assert ('POST', '/repos/acme/site/git/blobs') in calls
    assert ('POST', '/repos/acme/site/git/trees') in calls
    assert ('PATCH', '/repos/acme/site/git/refs/heads/gh-pages') in calls


def test_deploy_endpoint_all_pages_passes_pages(client, create_project, monkeypatch):
    from app.routers import deploy as deploy_router

    project = create_project(current_code='<html>home</html>')
    project_id = project['id']
    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'home', 'title': 'Home', 'html': '<html>home</html>', 'is_home': True},
    )
    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'about', 'title': 'About', 'html': '<html>about</html>'},
    )
    captured: dict = {}

    async def fake_deploy(html, title, *, site_id=None, pages=None, **kwargs):
        captured['pages'] = pages
        captured['kwargs'] = kwargs
        return {'provider': 'netlify', 'url': 'https://demo.netlify.app'}

    monkeypatch.setattr(deploy_router, 'deploy_netlify', fake_deploy)
    resp = client.post(
        f'/api/projects/{project_id}/deploy',
        json={'provider': 'netlify', 'all_pages': True},
    )
    assert resp.status_code == 200
    assert {page['slug'] for page in captured['pages']} == {'home', 'about'}


def test_export_build_script_skips_non_build_formats():
    exported = build_export(_HTML, 'html')
    assert exported['media_type'] == 'application/zip'
