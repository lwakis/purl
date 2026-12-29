"""Regression tests for bugs found in the third deep audit pass."""

from __future__ import annotations

import json

import pytest
from bs4 import BeautifulSoup

from app.config import settings
from app.database import QaBaseline, async_session_factory
from app.routers.generate import _persist_project_result
from app.services import pipeline_service, providers
from app.services.llm_service import ProviderConfig
from app.services.qa_service import auto_fix_html
from app.services.rate_limiter import InMemoryRateLimiter
from app.services.token_usage import UsageAccumulator

_HOME = '<!DOCTYPE html><html><body><h1>Home</h1></body></html>'
_FEATURES = (
    '<!DOCTYPE html><html><body>'
    '<section data-purl-section="hero"><h1>Features</h1></section>'
    '</body></html>'
)


def _create_pages(client, project_id: int) -> tuple[dict, dict]:
    home = client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'home', 'title': 'Home', 'html': _HOME, 'is_home': True},
    )
    assert home.status_code == 201, home.text
    features = client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'features', 'title': 'Features', 'html': _FEATURES, 'order': 1},
    )
    assert features.status_code == 201, features.text
    return home.json(), features.json()


# ── Rate limiter ─────────────────────────────────────────────────────────────


def test_rate_limiter_returns_seconds_not_monotonic_timestamp():
    limiter = InMemoryRateLimiter()
    first = limiter.check('client', 1)
    assert first.allowed is True
    assert 0 < first.reset_time <= 3600

    second = limiter.check('client', 1)
    assert second.allowed is False
    assert 0 < second.reset_time <= 3600


def test_rate_limit_response_retry_after_is_bounded(client, monkeypatch):
    monkeypatch.setattr(settings, 'rate_limit_per_hour', 0)
    resp = client.post('/api/generate', json={'prompt': 'Landing page'})
    assert resp.status_code == 429
    retry_after = int(resp.headers['Retry-After'])
    assert 0 < retry_after <= 3600
    body = resp.json()
    assert body['retry_after_seconds'] == retry_after


# ── Iterate / section regeneration persistence ──────────────────────────────


def test_iterate_with_page_slug_updates_active_page_and_keeps_home(client, create_project):
    project = create_project(current_code=_HOME)
    project_id = project['id']
    _create_pages(client, project_id)

    resp = client.post(
        '/api/iterate',
        json={
            'message': 'Make the features CTA blue',
            'current_code': _FEATURES,
            'project_id': project_id,
            'page_slug': 'features',
        },
    )
    assert resp.status_code == 200, resp.text

    pages = client.get(f'/api/projects/{project_id}/pages').json()
    home = next(page for page in pages if page['slug'] == 'home')
    features = next(page for page in pages if page['slug'] == 'features')
    assert home['html'] == _HOME
    assert features['html'] != _FEATURES
    assert 'Make the features CTA blue' in features['html']
    project_after = client.get(f'/api/projects/{project_id}').json()
    assert project_after['current_code'] == _HOME


def test_section_regenerate_with_page_slug_updates_active_page(client, create_project):
    project = create_project(current_code=_HOME)
    project_id = project['id']
    _create_pages(client, project_id)

    resp = client.post(
        '/api/sections/regenerate',
        json={
            'code': _FEATURES,
            'section_id': 'hero',
            'instruction': 'Make it bolder',
            'project_id': project_id,
            'page_slug': 'features',
        },
    )
    assert resp.status_code == 200, resp.text
    pages = client.get(f'/api/projects/{project_id}/pages').json()
    home = next(page for page in pages if page['slug'] == 'home')
    features = next(page for page in pages if page['slug'] == 'features')
    assert home['html'] == _HOME
    assert features['html'] != _FEATURES
    assert client.get(f'/api/projects/{project_id}').json()['current_code'] == _HOME


@pytest.mark.asyncio
async def test_persist_project_result_targets_page_slug_and_home(client, create_project):
    project = create_project(current_code=_HOME)
    project_id = project['id']
    _create_pages(client, project_id)

    await _persist_project_result(
        project_id, html='<html>features updated</html>', page_slug='features'
    )
    pages = client.get(f'/api/projects/{project_id}/pages').json()
    assert next(p for p in pages if p['slug'] == 'features')['html'] == '<html>features updated</html>'
    assert next(p for p in pages if p['slug'] == 'home')['html'] == _HOME
    assert client.get(f'/api/projects/{project_id}').json()['current_code'] == _HOME

    await _persist_project_result(project_id, html='<html>home updated</html>', page_slug='home')
    pages = client.get(f'/api/projects/{project_id}/pages').json()
    assert next(p for p in pages if p['slug'] == 'home')['html'] == '<html>home updated</html>'
    assert client.get(f'/api/projects/{project_id}').json()['current_code'] == '<html>home updated</html>'


@pytest.mark.asyncio
async def test_persist_project_result_replaces_stale_pages_and_related_data(client, create_project):
    project = create_project(current_code=_HOME)
    project_id = project['id']
    _create_pages(client, project_id)
    comment = client.post(
        f'/api/projects/{project_id}/comments',
        json={'page_slug': 'features', 'text': 'Old comment'},
    )
    assert comment.status_code == 201
    share = client.post(
        f'/api/projects/{project_id}/share', json={'page_slug': 'features'}
    )
    assert share.status_code == 201
    async with async_session_factory() as session:
        session.add(
            QaBaseline(
                project_id=project_id,
                page_slug='features',
                viewport='desktop',
                image='abc',
            )
        )
        await session.commit()

    await _persist_project_result(
        project_id,
        pages=[
            {'slug': 'home', 'title': 'Home', 'html': _HOME},
            {'slug': 'pricing', 'title': 'Pricing', 'html': '<html>pricing</html>'},
        ],
        replace_pages=True,
    )

    pages = client.get(f'/api/projects/{project_id}/pages').json()
    assert [page['slug'] for page in pages] == ['home', 'pricing']
    comments = client.get(f'/api/projects/{project_id}/comments').json()['comments']
    assert comments == []
    baselines = client.get(f'/api/projects/{project_id}/qa/baselines').json()['baselines']
    assert baselines == []
    shares = client.get(f'/api/projects/{project_id}/shares').json()
    assert shares == []


def test_single_page_generate_replaces_stale_pages(client, create_project):
    project = create_project(current_code=_HOME)
    project_id = project['id']
    _create_pages(client, project_id)
    resp = client.post(
        '/api/generate',
        json={'prompt': 'Single landing page', 'project_id': project_id},
    )
    assert resp.status_code == 200
    assert client.get(f'/api/projects/{project_id}/pages').json() == []


# ── Page rename/delete/home sync ─────────────────────────────────────────────


@pytest.mark.asyncio
async def test_page_rename_migrates_comments_and_baselines(client, create_project):
    project = create_project(current_code=_HOME)
    project_id = project['id']
    _, features = _create_pages(client, project_id)
    comment = client.post(
        f'/api/projects/{project_id}/comments',
        json={'page_slug': 'features', 'text': 'Rename me'},
    )
    assert comment.status_code == 201
    async with async_session_factory() as session:
        session.add(
            QaBaseline(
                project_id=project_id,
                page_slug='features',
                viewport='desktop',
                image='abc',
            )
        )
        await session.commit()

    resp = client.put(
        f'/api/projects/{project_id}/pages/{features["id"]}',
        json={'slug': 'solutions'},
    )
    assert resp.status_code == 200, resp.text
    comments = client.get(f'/api/projects/{project_id}/comments').json()['comments']
    assert [item['page_slug'] for item in comments] == ['solutions']
    baselines = client.get(
        f'/api/projects/{project_id}/qa/baselines', params={'page_slug': 'solutions'}
    ).json()['baselines']
    assert len(baselines) == 1
    old_baselines = client.get(
        f'/api/projects/{project_id}/qa/baselines', params={'page_slug': 'features'}
    ).json()['baselines']
    assert old_baselines == []


def test_update_page_syncs_home_code_and_delete_cleans_comments(client, create_project):
    project = create_project(current_code=_HOME)
    project_id = project['id']
    home, features = _create_pages(client, project_id)

    updated = client.put(
        f'/api/projects/{project_id}/pages/{home["id"]}',
        json={'html': '<html>home new</html>'},
    )
    assert updated.status_code == 200
    assert client.get(f'/api/projects/{project_id}').json()['current_code'] == '<html>home new</html>'

    promoted = client.put(
        f'/api/projects/{project_id}/pages/{features["id"]}',
        json={'is_home': True, 'html': '<html>features home</html>'},
    )
    assert promoted.status_code == 200
    assert (
        client.get(f'/api/projects/{project_id}').json()['current_code']
        == '<html>features home</html>'
    )

    comment = client.post(
        f'/api/projects/{project_id}/comments',
        json={'page_slug': 'features', 'text': 'Delete with page'},
    )
    assert comment.status_code == 201
    deleted = client.delete(f'/api/projects/{project_id}/pages/{features["id"]}')
    assert deleted.status_code == 204
    assert client.get(f'/api/projects/{project_id}/comments').json()['comments'] == []
    assert client.get(f'/api/projects/{project_id}').json()['current_code'] == '<html>home new</html>'


# ── Branch from version ──────────────────────────────────────────────────────


def test_branch_from_version_copies_pages_locked_sections_and_brief(client, create_project):
    project = create_project(
        current_code=_HOME,
        locked_sections=['hero'],
        brief={'tone': 'calm', 'audience': 'teams'},
    )
    project_id = project['id']
    _create_pages(client, project_id)
    version = client.post(
        f'/api/projects/{project_id}/versions',
        json={'code': '<html>version home</html>', 'message': 'v1'},
    )
    assert version.status_code == 201

    resp = client.post(
        f'/api/projects/{project_id}/versions/{version.json()["id"]}/branch'
    )
    assert resp.status_code == 201, resp.text
    branch = resp.json()
    assert branch['current_code'] == '<html>version home</html>'
    assert branch['locked_sections'] == ['hero']
    assert branch['brief'] == {'tone': 'calm', 'audience': 'teams'}

    pages = client.get(f'/api/projects/{branch["id"]}/pages').json()
    assert [page['slug'] for page in pages] == ['home', 'features']
    assert pages[0]['is_home'] is True
    assert pages[0]['html'] == '<html>version home</html>'
    assert pages[1]['html'] == _FEATURES


# ── Site plan / auto-fix / provider frames / plugin manifest ────────────────


@pytest.mark.asyncio
async def test_build_site_plan_handles_non_object_and_null_shapes(monkeypatch):
    ready = ProviderConfig(
        'openai', 'https://api.example.com/v1', 'test-model', 'openai', 'sk-test', True
    )
    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: ready)

    async def fake_stream(provider, system_prompt, user_message, usage=None):
        yield 'data: ' + json.dumps(
            {
                'type': 'code',
                'content': json.dumps(
                    {
                        'brand': 'Malformed',
                        'pages': [
                            {'slug': 'home', 'title': 'Home', 'sections': None},
                            'not-a-dict',
                        ],
                        'nav': None,
                    }
                ),
            }
        )

    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_stream)
    plan = await pipeline_service.build_site_plan('coffee shop')
    assert plan['brand'] == 'Malformed'
    assert [page['slug'] for page in plan['pages']] == ['home']
    assert plan['pages'][0]['sections'] == []
    assert plan['nav'][0]['slug'] == 'home'

    async def fake_null_pages(provider, system_prompt, user_message, usage=None):
        yield 'data: ' + json.dumps(
            {'type': 'code', 'content': json.dumps({'pages': None, 'nav': 'nope'})}
        )

    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_null_pages)
    fallback = await pipeline_service.build_site_plan('coffee shop')
    assert fallback['pages']

    async def fake_non_object(provider, system_prompt, user_message, usage=None):
        yield 'data: ' + json.dumps({'type': 'code', 'content': '[]'})

    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_non_object)
    fallback_list = await pipeline_service.build_site_plan('coffee shop')
    assert fallback_list['pages']


def test_auto_fix_html_moves_fragment_content_into_body():
    fixed, fixes = auto_fix_html('<h1>Hello</h1><p>Body text</p>')
    soup = BeautifulSoup(fixed, 'html.parser')
    assert soup.html is not None
    assert soup.head is not None
    assert soup.body is not None
    assert soup.body.find('h1').get_text() == 'Hello'
    assert soup.body.find('p').get_text() == 'Body text'
    assert soup.head.find('meta', attrs={'name': 'viewport'}) is not None
    assert fixes


def test_auto_fix_html_moves_title_and_content_into_head_and_body():
    fixed, _ = auto_fix_html('<title>My page</title><main>Content</main>')
    soup = BeautifulSoup(fixed, 'html.parser')
    assert soup.head.find('title').get_text() == 'My page'
    assert soup.body.find('main').get_text() == 'Content'


class _FakeResponse:
    def __init__(self, lines):
        self.lines = lines

    def raise_for_status(self):
        return None

    async def aiter_lines(self):
        for line in self.lines:
            yield line

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


class _FakeClient:
    def __init__(self, lines):
        self.lines = lines

    def stream(self, *args, **kwargs):
        return _FakeResponse(self.lines)


def _async_value(value):
    async def _get():
        return value

    return _get()


def _provider(kind: str = 'openai') -> ProviderConfig:
    return ProviderConfig(kind, 'https://api.example.com/v1', 'model', kind, 'sk-test', True)


@pytest.mark.asyncio
async def test_provider_streams_ignore_non_object_json_frames(monkeypatch):
    lines = [
        'data: []',
        'data: null',
        'data: "text"',
        'data: ' + json.dumps({'choices': None}),
        'data: ' + json.dumps({'choices': ['bad']}),
        'data: ' + json.dumps({'choices': [{'delta': {'content': 'ok'}}]}),
    ]
    monkeypatch.setattr(
        providers, '_get_client', lambda: _async_value(_FakeClient(lines))
    )
    usage = UsageAccumulator()
    events = [
        event
        async for event in providers._stream_provider(
            _provider(), 'system', 'user', usage=usage
        )
    ]
    assert [json.loads(event[6:]) for event in events] == [{'type': 'code', 'content': 'ok'}]

    anthropic_lines = [
        'data: []',
        'data: null',
        'data: ' + json.dumps({'type': 'message_delta', 'delta': None, 'usage': None}),
        'data: ' + json.dumps({'type': 'content_block_delta', 'delta': 'bad'}),
        'data: ' + json.dumps(
            {'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': 'ok'}}
        ),
    ]
    monkeypatch.setattr(
        providers, '_get_client', lambda: _async_value(_FakeClient(anthropic_lines))
    )
    events = [
        event
        async for event in providers._stream_anthropic(
            _provider('anthropic'), 'system', 'user', usage=usage
        )
    ]
    assert [json.loads(event[6:]) for event in events] == [{'type': 'code', 'content': 'ok'}]


def test_postprocess_only_plugin_manifest_is_accepted(client):
    resp = client.post(
        '/api/plugins/install',
        json={
            'manifest': {
                'id': 'postprocess-only',
                'name': 'Postprocess Only',
                'postprocess': ['seo'],
            }
        },
    )
    assert resp.status_code == 201, resp.text
    assert client.delete('/api/plugins/postprocess-only').status_code == 204
