"""Tests for design-platform features: variants, review comments, assets, handoff and responsive patches."""

from __future__ import annotations

import io
import json
import zipfile

from app.services.section_service import patch_element


def test_variants_endpoint_returns_distinct_directions(client):
    resp = client.post(
        '/api/variants',
        json={
            'prompt': 'Landing page for a coffee roastery',
            'count': 3,
            'session_id': 'variant-test',
        },
    )
    assert resp.status_code == 200, resp.text
    variants = resp.json()['variants']
    assert len(variants) == 3
    assert [item['id'] for item in variants] == ['variant-1', 'variant-2', 'variant-3']
    htmls = [item['html'] for item in variants]
    assert all(html.startswith('<!DOCTYPE html>') for html in htmls)
    assert len(set(htmls)) == 3
    assert all(item['design'] for item in variants)
    assert all(item['qa']['score'] > 0 for item in variants)


def test_review_comments_crud(client, create_project):
    project = create_project()
    project_id = project['id']

    created = client.post(
        f'/api/projects/{project_id}/comments',
        json={
            'page_slug': 'home',
            'x': 42.5,
            'y': 18.0,
            'selector': 'h1',
            'text': 'Make the headline shorter',
            'author': 'Client',
        },
    )
    assert created.status_code == 201, created.text
    comment = created.json()
    assert comment['status'] == 'open'
    assert comment['text'] == 'Make the headline shorter'

    listed = client.get(f'/api/projects/{project_id}/comments?page_slug=home')
    assert listed.status_code == 200
    assert [item['id'] for item in listed.json()['comments']] == [comment['id']]

    resolved = client.put(
        f'/api/projects/{project_id}/comments/{comment["id"]}',
        json={'status': 'resolved', 'text': 'Done'},
    )
    assert resolved.status_code == 200
    assert resolved.json()['status'] == 'resolved'
    assert resolved.json()['text'] == 'Done'

    deleted = client.delete(f'/api/projects/{project_id}/comments/{comment["id"]}')
    assert deleted.status_code == 204
    assert client.get(f'/api/projects/{project_id}/comments').json()['comments'] == []


def test_asset_library_crud(client, create_project):
    project = create_project()
    project_id = project['id']
    data_url = 'data:image/png;base64,iVBORw0KGgo='

    created = client.post(
        f'/api/projects/{project_id}/assets',
        json={
            'name': 'logo.png',
            'mime': 'image/png',
            'data_url': data_url,
            'width': 64,
            'height': 64,
            'note': 'Warm editorial reference',
            'kind': 'reference',
        },
    )
    assert created.status_code == 201, created.text
    asset = created.json()
    assert asset['name'] == 'logo.png'
    assert asset['data_url'] == data_url
    assert asset['note'] == 'Warm editorial reference'
    assert asset['kind'] == 'reference'

    listed = client.get(f'/api/projects/{project_id}/assets')
    assert listed.status_code == 200
    assert [item['id'] for item in listed.json()['assets']] == [asset['id']]

    deleted = client.delete(f'/api/projects/{project_id}/assets/{asset["id"]}')
    assert deleted.status_code == 204
    assert client.get(f'/api/projects/{project_id}/assets').json()['assets'] == []

    invalid = client.post(
        f'/api/projects/{project_id}/assets',
        json={'name': 'bad.txt', 'mime': 'text/plain', 'data_url': 'not-a-data-url'},
    )
    assert invalid.status_code == 422


def test_handoff_export_contains_design_spec_pages_comments_and_assets(client, create_project):
    project = create_project(
        name='Coffee brand',
        current_code='<!DOCTYPE html><html><body><section data-purl-section="hero"><h1>Coffee</h1></section></body></html>',
        design_system={
            'name': 'Coffee',
            'tokens': {'colors': {'primary': '#B4532A', 'background': '#FBF6EF'}},
        },
    )
    project_id = project['id']
    client.post(
        f'/api/projects/{project_id}/comments',
        json={'page_slug': 'home', 'x': 10, 'y': 20, 'text': 'Tighten hero spacing'},
    )
    client.post(
        f'/api/projects/{project_id}/assets',
        json={
            'name': 'bean.png',
            'mime': 'image/png',
            'data_url': 'data:image/png;base64,AAAA',
            'width': 32,
            'height': 32,
        },
    )

    resp = client.get(f'/api/projects/{project_id}/design-system/export?format=handoff')
    assert resp.status_code == 200, resp.text
    assert resp.headers['content-type'] == 'application/zip'
    with zipfile.ZipFile(io.BytesIO(resp.content)) as archive:
        names = set(archive.namelist())
        assert {
            'README.md',
            'HANDOFF.md',
            'DESIGN.md',
            'tokens.json',
            'tailwind.config.js',
            'figma-variables.json',
            'figma-frames.json',
            'shadcn-theme.css',
            'comments.json',
            'assets.json',
            'pages/home.html',
        } <= names
        handoff = archive.read('HANDOFF.md').decode()
        assert 'Coffee brand' in handoff
        assert 'Tighten hero spacing' in handoff
        assert 'bean.png' in handoff
        assert 'hero' in handoff
        comments = json.loads(archive.read('comments.json'))
        assert comments[0]['text'] == 'Tighten hero spacing'
        assets = json.loads(archive.read('assets.json'))
        assert assets[0]['name'] == 'bean.png'
        frames = json.loads(archive.read('figma-frames.json'))
        assert frames['frames'][0]['sections'][0]['texts'][0]['text'] == 'Coffee'


def test_figma_frames_export(client, create_project):
    project = create_project(
        name='Coffee',
        current_code=(
            '<!DOCTYPE html><html><body>'
            '<section data-purl-section="hero"><h1>Coffee</h1><p>Fresh roast</p>'
            '<a href="#">Order</a></section>'
            '<footer data-purl-section="footer"><p>Footer</p></footer>'
            '</body></html>'
        ),
        design_system={
            'name': 'Coffee',
            'tokens': {'colors': {'primary': '#B4532A', 'background': '#FBF6EF'}},
        },
    )
    resp = client.get(f'/api/projects/{project["id"]}/design-system/export?format=figma-frames')
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data['source'] == 'purl'
    assert data['width'] == 1440
    frame = data['frames'][0]
    assert frame['width'] == 1440
    assert frame['sections'][0]['name'] == 'Coffee'
    texts = [item['text'] for item in frame['sections'][0]['texts']]
    assert 'Coffee' in texts
    assert 'Fresh roast' in texts
    assert 'Order' in texts
    assert frame['sections'][1]['height'] == 240


def test_patch_element_supports_responsive_overrides():
    html = '<!DOCTYPE html><html><head></head><body><h1 class="title">Hi</h1></body></html>'
    patched = patch_element(
        html,
        'h1.title',
        {'responsive': {'mobile': {'font-size': '1.5rem'}, 'tablet': {'padding': '8px'}}},
    )
    assert '@media (max-width: 640px)' in patched
    assert 'h1.title { font-size: 1.5rem }' in patched
    assert '@media (max-width: 1024px)' in patched
    assert 'data-purl-responsive="h1.title"' in patched

    again = patch_element(
        patched,
        'h1.title',
        {'responsive': {'mobile': {'font-size': '1.25rem'}}},
    )
    assert again.count('data-purl-responsive="h1.title"') == 1
    assert 'font-size: 1.25rem' in again
    assert 'font-size: 1.5rem' not in again


def test_patch_element_supports_hover_and_focus_states():
    html = '<!DOCTYPE html><html><head></head><body><a class="cta">Go</a></body></html>'
    patched = patch_element(
        html,
        'a.cta',
        {'states': {'hover': {'background-color': '#111'}, 'focus': {'outline': '2px solid #111'}}},
    )
    assert 'a.cta:hover { background-color: #111 }' in patched
    assert 'a.cta:focus-visible { outline: 2px solid #111 }' in patched
    assert 'data-purl-states="a.cta"' in patched

    again = patch_element(patched, 'a.cta', {'states': {'hover': {'color': '#fff'}}})
    assert again.count('data-purl-states="a.cta"') == 1
    assert 'a.cta:hover { color: #fff }' in again
    assert 'background-color: #111' not in again


def test_public_share_review_comments(client, create_project):
    project = create_project(
        current_code=(
            '<!DOCTYPE html><html lang="ru"><head><title>X</title></head>'
            '<body><h1>Hi</h1></body></html>'
        )
    )
    project_id = project['id']
    link = client.post(f'/api/projects/{project_id}/share', json={}).json()
    token = link['token']

    plain = client.get(f'/share/{token}')
    assert plain.status_code == 200
    assert 'purl-review' not in plain.text

    reviewed = client.get(f'/share/{token}?review=true')
    assert reviewed.status_code == 200
    assert 'purl-review' in reviewed.text
    assert 'Комментировать' in reviewed.text
    assert "connect-src 'self'" in reviewed.headers['content-security-policy']

    created = client.post(
        f'/api/share/{token}/comments',
        json={'text': 'Tighten hero', 'author': 'Client', 'x': 25, 'y': 40, 'page_slug': ''},
    )
    assert created.status_code == 201, created.text
    comment = created.json()
    assert comment['text'] == 'Tighten hero'
    assert comment['author'] == 'Client'

    listed = client.get(f'/api/share/{token}/comments')
    assert [item['id'] for item in listed.json()['comments']] == [comment['id']]
    workspace = client.get(f'/api/projects/{project_id}/comments')
    assert any(item['text'] == 'Tighten hero' for item in workspace.json()['comments'])
    assert client.post('/api/share/missing/comments', json={'text': 'x'}).status_code == 404


def test_project_tags_and_favorite_round_trip(client, create_project):
    project = create_project()
    project_id = project['id']
    updated = client.put(
        f'/api/projects/{project_id}',
        json={'tags': ['brand', 'landing'], 'favorite': True},
    )
    assert updated.status_code == 200
    body = updated.json()
    assert body['tags'] == ['brand', 'landing']
    assert body['favorite'] is True

    fetched = client.get(f'/api/projects/{project_id}').json()
    assert fetched['tags'] == ['brand', 'landing']
    assert fetched['favorite'] is True
