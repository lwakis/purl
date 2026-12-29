"""Generation and iteration endpoint tests (mock mode)."""

from helpers import extract_complete_html, parse_sse

from app.config import settings


def test_usage_returns_empty_for_unknown_session(client):
    resp = client.get('/api/usage', params={'session_id': 'ses-nonexistent'})
    assert resp.status_code == 200
    assert resp.json() == {}


def test_usage_returns_zero_in_mock_mode(client):
    """Mock provider records no usage, so the endpoint reports zeros."""
    payload = {'prompt': 'Создай лендинг', 'session_id': 'ses-usage-mock'}
    assert client.post('/api/generate', json=payload).status_code == 200

    resp = client.get('/api/usage', params={'session_id': 'ses-usage-mock'})
    assert resp.status_code == 200
    assert resp.json() == {'input': 0, 'output': 0, 'total': 0}


def test_generate_streams_all_events(client):
    resp = client.post('/api/generate', json={'prompt': 'Создай лендинг для SaaS-продукта'})
    assert resp.status_code == 200
    assert resp.headers['content-type'].startswith('text/event-stream')

    events = parse_sse(resp.text)
    event_types = [e['type'] for e in events]
    assert 'analysis' in event_types
    assert 'design' in event_types
    assert 'code' in event_types
    assert 'complete' in event_types

    html = extract_complete_html(resp.text)
    assert html.startswith('<!DOCTYPE html>')


def test_generate_second_identical_call_served_from_cache(client):
    payload = {'prompt': 'Дашборд аналитики'}

    first = client.post('/api/generate', json=payload)
    assert first.status_code == 200
    first_html = extract_complete_html(first.text)

    second = client.post('/api/generate', json=payload)
    assert second.status_code == 200
    events = parse_sse(second.text)
    assert [e['type'] for e in events] == ['analysis', 'design_system', 'qa', 'complete']
    assert extract_complete_html(second.text) == first_html


def test_generate_rate_limit_returns_429(client, monkeypatch):
    monkeypatch.setattr(settings, 'rate_limit_per_hour', 2)
    payload = {'prompt': 'Портфолио'}

    assert client.post('/api/generate', json=payload).status_code == 200
    assert client.post('/api/generate', json=payload).status_code == 200

    resp = client.post('/api/generate', json=payload)
    assert resp.status_code == 429
    assert 'Retry-After' in resp.headers


def test_iterate_streams_complete_with_message(client):
    current_code = '<!DOCTYPE html>\n<html><body><h1>Hello</h1></body></html>'
    message = 'Сделай кнопку красной'
    resp = client.post(
        '/api/iterate',
        json={'message': message, 'current_code': current_code},
    )
    assert resp.status_code == 200
    assert resp.headers['content-type'].startswith('text/event-stream')

    events = parse_sse(resp.text)
    assert 'complete' in [e['type'] for e in events]

    html = extract_complete_html(resp.text)
    assert message in html
    assert '<!-- Iteration' in html


def test_preserve_locked_complete_restores_locked_section_in_legacy_stream():
    import asyncio
    import json

    from app.routers.generate import _preserve_locked_complete

    old_html = (
        '<!DOCTYPE html><html><body>'
        '<section data-purl-section="hero"><h1>Hello</h1></section>'
        '<section data-purl-section="features"><h2>Old</h2></section>'
        '</body></html>'
    )
    changed_html = old_html.replace('<h1>Hello</h1>', '<h1>Changed</h1>').replace(
        '<h2>Old</h2>', '<h2>New</h2>'
    )

    async def source():
        yield 'data: {"type": "code", "content": "<html>"}\n\n'
        yield f'data: {json.dumps({"type": "complete", "content": changed_html})}\n\n'

    async def collect():
        return [chunk async for chunk in _preserve_locked_complete(source(), old_html, ['hero'])]

    chunks = asyncio.run(collect())
    assert chunks[0] == 'data: {"type": "code", "content": "<html>"}\n\n'
    complete = json.loads(chunks[1].removeprefix('data: ').strip())
    assert complete['type'] == 'complete'
    assert '<h1>Hello</h1>' in complete['content']
    assert 'Changed' not in complete['content']
    assert '<h2>New</h2>' in complete['content']
