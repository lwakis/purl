"""Regression tests for issues found during the review pass."""

from __future__ import annotations

import io
import json
import socket
import zipfile

import httpx
import pytest

from app.mcp_server import handle_message
from app.routers.generate import _persist_project_result
from app.services.design_system_service import UrlExtractionError, _fetch_public
from app.services.export_service import build_export
from app.services.section_service import replace_section


@pytest.mark.asyncio
async def test_fetch_public_blocks_redirect_to_private_address(monkeypatch):
    real_getaddrinfo = socket.getaddrinfo

    def fake_getaddrinfo(host, port, *args, **kwargs):
        if host == 'public.test':
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('93.184.216.34', port))]
        if host == 'internal.test':
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('127.0.0.1', port))]
        return real_getaddrinfo(host, port, *args, **kwargs)

    monkeypatch.setattr(socket, 'getaddrinfo', fake_getaddrinfo)
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        if request.url.host == 'public.test':
            return httpx.Response(302, headers={'location': 'http://internal.test/secret'})
        return httpx.Response(200, text='secret')

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler), follow_redirects=False
    ) as client:
        with pytest.raises(UrlExtractionError):
            await _fetch_public(client, 'http://public.test/', 1024)

    assert calls == ['http://public.test/']


class _FakeNetworkStream:
    def __init__(self, peer):
        self.peer = peer

    def get_extra_info(self, info):
        return self.peer if info == 'server_addr' else None


@pytest.mark.asyncio
async def test_fetch_public_rejects_private_connected_peer(monkeypatch):
    real_getaddrinfo = socket.getaddrinfo

    def fake_getaddrinfo(host, port, *args, **kwargs):
        if host == 'public.test':
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, '', ('93.184.216.34', port))]
        return real_getaddrinfo(host, port, *args, **kwargs)

    monkeypatch.setattr(socket, 'getaddrinfo', fake_getaddrinfo)

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            text='secret',
            extensions={'network_stream': _FakeNetworkStream(('127.0.0.1', 80))},
        )

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler), follow_redirects=False
    ) as client:
        with pytest.raises(UrlExtractionError):
            await _fetch_public(client, 'http://public.test/', 1024)


def test_page_slug_validation_and_duplicates(client, create_project):
    project = create_project()
    project_id = project['id']

    bad = client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': '../evil', 'title': 'Evil', 'html': '<html></html>'},
    )
    assert bad.status_code == 422

    created = client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'home', 'title': 'Home', 'html': '<html>home</html>', 'is_home': True},
    )
    assert created.status_code == 201
    duplicate = client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'home', 'title': 'Again', 'html': '<html>again</html>'},
    )
    assert duplicate.status_code == 409


def test_import_sanitizes_page_slugs_and_export_has_no_traversal(client):
    payload = {
        'name': 'Evil archive',
        'current_code': '<html>home</html>',
        'pages': [
            {'slug': '../evil', 'title': 'Evil', 'html': '<html>evil</html>', 'order': 0},
            {'slug': 'about', 'title': 'About', 'html': '<html>about</html>', 'order': 1},
        ],
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        archive.writestr('project.json', json.dumps(payload))
    imported = client.post(
        '/api/projects/import',
        files={'file': ('project.zip', buffer.getvalue(), 'application/zip')},
    )
    assert imported.status_code == 201
    project_id = imported.json()['id']
    pages = client.get(f'/api/projects/{project_id}/pages').json()
    assert [page['slug'] for page in pages] == ['evil', 'about']

    exported = client.get(f'/api/projects/{project_id}/export')
    assert exported.status_code == 200
    with zipfile.ZipFile(io.BytesIO(exported.content)) as archive:
        names = archive.namelist()
    assert 'pages/evil.html' in names
    assert all('..' not in name for name in names)


def test_import_rejects_decompressed_zip_bomb(client):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('project.json', 'A' * (20 * 1024 * 1024 + 1))
    imported = client.post(
        '/api/projects/import',
        files={'file': ('bomb.zip', buffer.getvalue(), 'application/zip')},
    )
    assert imported.status_code == 413


def test_delete_project_removes_share_links(client, create_project):
    project = create_project(current_code='<html>share me</html>')
    project_id = project['id']
    link = client.post(f'/api/projects/{project_id}/share', json={}).json()
    assert client.get(link['path']).status_code == 200

    assert client.delete(f'/api/projects/{project_id}').status_code == 204
    assert client.get(link['path']).status_code == 404


def test_replace_section_preserves_id_and_unwraps_document():
    html = (
        '<!DOCTYPE html><html><body>'
        '<section data-purl-section="hero"><p>Old</p></section>'
        '</body></html>'
    )
    replaced = replace_section(
        html,
        'hero',
        '<html><body><section data-purl-section="other"><p>New</p></section></body></html>',
    )
    assert 'data-purl-section="hero"' in replaced
    assert 'data-purl-section="other"' not in replaced
    assert 'New' in replaced


def test_export_escapes_jsx_text_and_custom_properties():
    html = (
        '<!DOCTYPE html><html lang="en"><head><title>A &amp; "B"</title></head>'
        '<body><section data-purl-section="hero">'
        '<p>a &lt; b &amp; {x}</p>'
        '<div style="--brand: #fff; color: red">Hi</div>'
        '</section></body></html>'
    )
    exported = build_export(html, 'react')
    with zipfile.ZipFile(io.BytesIO(exported['content'])) as archive:
        hero = archive.read('src/components/Hero.jsx').decode()
    assert '&lt;' in hero
    assert '&amp;' in hero
    assert '&#123;' in hero
    assert '"--brand"' in hero

    vue = build_export(html, 'vue')
    with zipfile.ZipFile(io.BytesIO(vue['content'])) as archive:
        index = archive.read('index.html').decode()
    assert 'A &amp; &quot;B&quot;' in index


@pytest.mark.asyncio
async def test_mcp_share_link_resolves_page_slug(client, create_project):
    project = create_project(current_code='<html>home</html>')
    project_id = project['id']
    page = client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'about', 'title': 'About', 'html': '<html>about page</html>'},
    ).json()

    response = await handle_message(
        {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'create_share_link',
                'arguments': {'project_id': project_id, 'page_slug': 'about'},
            },
        }
    )
    payload = json.loads(response['result']['content'][0]['text'])
    assert payload['page_id'] == page['id']
    public = client.get(payload['path'])
    assert public.status_code == 200
    assert '<iframe' in public.text
    raw = client.get(f"{payload['path']}?raw=1")
    assert raw.status_code == 200
    assert 'about page' in raw.text


@pytest.mark.asyncio
async def test_persist_project_result_dedupes_page_slugs(client, create_project):
    project = create_project()
    project_id = project['id']
    await _persist_project_result(
        project_id,
        pages=[
            {'slug': 'home', 'title': 'Home', 'html': '<html>one</html>'},
            {'slug': 'home', 'title': 'Duplicate', 'html': '<html>two</html>'},
        ],
    )
    pages = client.get(f'/api/projects/{project_id}/pages').json()
    assert len(pages) == 1
    assert pages[0]['title'] == 'Home'
