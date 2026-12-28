"""P0 tests: cache versioning, security headers, proxy IP, chat, export/import, plan, continuation."""

from __future__ import annotations

import io
import json
import zipfile

import pytest
from helpers import extract_complete_html, parse_sse

from app.config import settings
from app.services import llm_service
from app.services.llm_service import ProviderConfig, _stream_llm_complete
from app.utils import hash_prompt


def test_hash_prompt_changes_with_version():
    assert hash_prompt('prompt', version='a') != hash_prompt('prompt', version='b')
    assert hash_prompt('prompt', version='a') == hash_prompt('prompt', version='a')


def test_security_headers_and_request_id(client):
    resp = client.get('/health', headers={'X-Request-ID': 'req-123'})
    assert resp.status_code == 200
    assert resp.headers['X-Request-ID'] == 'req-123'
    assert resp.headers['X-Content-Type-Options'] == 'nosniff'
    assert resp.headers['X-Frame-Options'] == 'SAMEORIGIN'
    assert 'Content-Security-Policy' in resp.headers
    assert 'Referrer-Policy' in resp.headers


def test_request_id_generated_when_missing(client):
    resp = client.get('/health')
    assert resp.headers.get('X-Request-ID')


def test_proxy_headers_are_trusted_only_when_enabled(client, monkeypatch):
    monkeypatch.setattr(settings, 'rate_limit_per_hour', 1)
    monkeypatch.setattr(settings, 'trust_proxy_headers', True)
    payload = {'prompt': 'Proxy rate limit test'}

    first = client.post(
        '/api/enhance-prompt', json=payload, headers={'X-Forwarded-For': '203.0.113.1'}
    )
    assert first.status_code == 200
    second = client.post(
        '/api/enhance-prompt', json=payload, headers={'X-Forwarded-For': '203.0.113.2'}
    )
    assert second.status_code == 200
    third = client.post(
        '/api/enhance-prompt', json=payload, headers={'X-Forwarded-For': '203.0.113.1'}
    )
    assert third.status_code == 429


def test_proxy_headers_ignored_by_default(client, monkeypatch):
    monkeypatch.setattr(settings, 'rate_limit_per_hour', 1)
    monkeypatch.setattr(settings, 'trust_proxy_headers', False)
    payload = {'prompt': 'Proxy ignored test'}
    assert (
        client.post(
            '/api/enhance-prompt', json=payload, headers={'X-Forwarded-For': '203.0.113.1'}
        ).status_code
        == 200
    )
    assert (
        client.post(
            '/api/enhance-prompt', json=payload, headers={'X-Forwarded-For': '203.0.113.2'}
        ).status_code
        == 429
    )


def test_chat_messages_crud(client, create_project):
    project = create_project()
    project_id = project['id']

    created = client.post(
        f'/api/projects/{project_id}/messages',
        json={'role': 'user', 'content': 'Make the hero bigger'},
    )
    assert created.status_code == 201
    assert created.json()['role'] == 'user'

    client.post(
        f'/api/projects/{project_id}/messages',
        json={'role': 'assistant', 'content': 'Done'},
    )
    listed = client.get(f'/api/projects/{project_id}/messages')
    assert listed.status_code == 200
    assert [m['content'] for m in listed.json()] == ['Make the hero bigger', 'Done']

    cleared = client.delete(f'/api/projects/{project_id}/messages')
    assert cleared.status_code == 204
    assert client.get(f'/api/projects/{project_id}/messages').json() == []


def test_chat_messages_404_for_missing_project(client):
    assert client.get('/api/projects/999999/messages').status_code == 404


def test_project_export_import_roundtrip(client, create_project):
    project = create_project(name='Export me', prompt='A landing page')
    project_id = project['id']
    client.post(
        f'/api/projects/{project_id}/versions',
        json={'code': '<!DOCTYPE html><html><body>v1</body></html>', 'message': 'v1'},
    )
    client.post(
        f'/api/projects/{project_id}/messages',
        json={'role': 'user', 'content': 'hello'},
    )
    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'pricing', 'title': 'Pricing', 'html': '<html>pricing</html>', 'order': 1},
    )
    client.put(
        f'/api/projects/{project_id}',
        json={'design_system': {'name': 'Brand', 'tokens': {'colors': {'primary': '#112233'}}}},
    )

    exported = client.get(f'/api/projects/{project_id}/export')
    assert exported.status_code == 200
    assert exported.headers['content-type'].startswith('application/zip')
    with zipfile.ZipFile(io.BytesIO(exported.content)) as archive:
        names = archive.namelist()
        payload = json.loads(archive.read('project.json'))
    assert 'project.json' in names
    assert 'current.html' in names
    assert 'pages/pricing.html' in names
    assert 'versions/v1.html' in names
    assert payload['name'] == 'Export me'
    assert payload['design_system']['tokens']['colors']['primary'] == '#112233'

    imported = client.post(
        '/api/projects/import',
        params={'session_id': 'ses-imported'},
        files={'file': ('project.zip', exported.content, 'application/zip')},
    )
    assert imported.status_code == 201
    body = imported.json()
    assert body['name'] == 'Export me'
    assert body['session_id'] == 'ses-imported'
    assert body['design_system']['tokens']['colors']['primary'] == '#112233'

    new_id = body['id']
    assert [m['content'] for m in client.get(f'/api/projects/{new_id}/messages').json()] == [
        'hello'
    ]
    assert [p['slug'] for p in client.get(f'/api/projects/{new_id}/pages').json()] == ['pricing']
    assert [v['version_num'] for v in client.get(f'/api/projects/{new_id}/versions').json()] == [1]


def test_project_import_rejects_bad_zip(client):
    resp = client.post(
        '/api/projects/import',
        files={'file': ('bad.zip', b'not a zip', 'application/zip')},
    )
    assert resp.status_code == 400


def test_project_import_rejects_oversized_archive(client, monkeypatch):
    from app.routers import projects

    monkeypatch.setattr(projects, 'MAX_ARCHIVE_BYTES', 10)
    resp = client.post(
        '/api/projects/import',
        files={'file': ('big.zip', b'x' * 11, 'application/zip')},
    )
    assert resp.status_code == 413


def test_pages_crud(client, create_project):
    project = create_project()
    project_id = project['id']
    created = client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'home', 'title': 'Home', 'html': '<html>home</html>', 'is_home': True},
    )
    assert created.status_code == 201
    page_id = created.json()['id']

    updated = client.put(
        f'/api/projects/{project_id}/pages/{page_id}',
        json={'title': 'Landing', 'html': '<html>updated</html>'},
    )
    assert updated.status_code == 200
    assert updated.json()['title'] == 'Landing'

    listed = client.get(f'/api/projects/{project_id}/pages')
    assert [p['slug'] for p in listed.json()] == ['home']

    deleted = client.delete(f'/api/projects/{project_id}/pages/{page_id}')
    assert deleted.status_code == 204
    assert client.get(f'/api/projects/{project_id}/pages').json() == []


def test_plan_event_is_streamed_in_mock(client):
    resp = client.post('/api/generate', json={'prompt': 'Лендинг для кофейни', 'plan': True})
    events = parse_sse(resp.text)
    types = [event['type'] for event in events]
    assert 'plan' in types
    plan = ''.join(event['content'] for event in events if event['type'] == 'plan')
    assert 'План' in plan or 'plan' in plan.lower()
    assert extract_complete_html(resp.text).startswith('<!-- PLAN:')


def test_structured_generate_emits_spec_design_system_and_qa(client):
    resp = client.post('/api/generate', json={'prompt': 'Landing page for a coffee roastery'})
    events = parse_sse(resp.text)
    types = [event['type'] for event in events]
    assert {'analysis', 'design', 'spec', 'design_system', 'code', 'qa', 'complete'} <= set(types)

    spec = json.loads(next(e['content'] for e in events if e['type'] == 'spec'))
    assert spec['page_type'] == 'landing'
    assert len(spec['sections']) >= 4
    ds = json.loads(next(e['content'] for e in events if e['type'] == 'design_system'))
    assert ds['tokens']['colors']['primary'].startswith('#')
    qa = json.loads(next(e['content'] for e in events if e['type'] == 'qa'))
    assert 'score' in qa and 'issues' in qa


@pytest.mark.asyncio
async def test_stream_llm_complete_continues_after_truncation(monkeypatch):
    calls: list[str] = []

    async def fake_stream(provider, system_prompt, user_message, images=(), usage=None):
        calls.append(user_message)
        if len(calls) == 1:
            yield (
                'data: '
                + json.dumps({'type': 'code', 'content': '<!DOCTYPE html><html><body>'})
                + '\n\n'
            )
            yield 'data: ' + json.dumps({'type': 'truncated', 'content': ''}) + '\n\n'
        else:
            yield 'data: ' + json.dumps({'type': 'code', 'content': '</body></html>'}) + '\n\n'

    monkeypatch.setattr(llm_service, '_stream_llm', fake_stream)
    monkeypatch.setattr(settings, 'llm_fallback_model', '')
    provider = ProviderConfig(
        'openai', 'https://example.test/v1', 'gpt-test', 'openai', 'sk-test', True
    )

    events = [sse async for sse in _stream_llm_complete(provider, 'system', 'user')]
    payloads = [json.loads(sse[6:]) for sse in events if sse.startswith('data: ')]
    code = ''.join(p['content'] for p in payloads if p['type'] == 'code')
    assert code == '<!DOCTYPE html><html><body></body></html>'
    assert all(p['type'] != 'truncated' for p in payloads)
    assert len(calls) == 2
    assert 'Continue from exactly where it stopped' in calls[1]


@pytest.mark.asyncio
async def test_stream_llm_complete_reports_persistent_truncation(monkeypatch):
    async def fake_stream(provider, system_prompt, user_message, images=(), usage=None):
        yield 'data: ' + json.dumps({'type': 'code', 'content': '<html>'}) + '\n\n'
        yield 'data: ' + json.dumps({'type': 'truncated', 'content': ''}) + '\n\n'

    monkeypatch.setattr(llm_service, '_stream_llm', fake_stream)
    monkeypatch.setattr(settings, 'llm_fallback_model', '')
    monkeypatch.setattr(settings, 'max_continuations', 1)
    provider = ProviderConfig(
        'openai', 'https://example.test/v1', 'gpt-test', 'openai', 'sk-test', True
    )

    events = [sse async for sse in _stream_llm_complete(provider, 'system', 'user')]
    payloads = [json.loads(sse[6:]) for sse in events if sse.startswith('data: ')]
    assert any(p['type'] == 'truncated' for p in payloads)
