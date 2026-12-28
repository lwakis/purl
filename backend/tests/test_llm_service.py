"""Unit tests for LLM streaming helpers, provider dispatch and public streams."""

from __future__ import annotations

import json

import httpx

from app.config import settings
from app.services import llm_service, providers
from app.services.llm_service import (
    ProviderConfig,
    _generate_code,
    _get_client,
    _iterate_code,
    _mock_plan,
    _sse_event,
    _stream_llm,
    _stream_llm_complete,
    close_llm_client,
    generate,
    iterate_stream,
    stream_plan,
)

_READY = ProviderConfig(
    'openai', 'https://api.example.test/v1', 'gpt-test', 'openai', 'sk-test', True
)
_ANTHROPIC = ProviderConfig(
    'anthropic', 'https://api.anthropic.test/v1', 'claude-test', 'anthropic', 'sk-test', True
)


def _payloads(events: list[str]) -> list[dict]:
    return [json.loads(event[6:]) for event in events if event.startswith('data: ')]


async def test_shared_client_is_created_reused_and_closed(monkeypatch):
    monkeypatch.setattr(llm_service, '_client', None)
    first = await _get_client()
    second = await _get_client()
    assert first is second
    await close_llm_client()
    assert llm_service._client is None
    await close_llm_client()


async def test_stream_llm_dispatches_openai_and_anthropic(monkeypatch):
    async def fake_provider(provider, system_prompt, user_message, images=(), usage=None):
        yield _sse_event('code', f'openai:{provider.model}')

    async def fake_anthropic(provider, system_prompt, user_message, images=(), usage=None):
        yield _sse_event('code', f'anthropic:{provider.model}')

    monkeypatch.setattr(providers, '_stream_provider', fake_provider)
    monkeypatch.setattr(providers, '_stream_anthropic', fake_anthropic)

    openai_events = [sse async for sse in _stream_llm(_READY, 'system', 'user')]
    anthropic_events = [sse async for sse in _stream_llm(_ANTHROPIC, 'system', 'user')]

    assert _payloads(openai_events)[0]['content'] == 'openai:gpt-test'
    assert _payloads(anthropic_events)[0]['content'] == 'anthropic:claude-test'


async def test_stream_llm_translates_http_errors_to_error_events(monkeypatch):
    async def failing(provider, system_prompt, user_message, images=(), usage=None):
        raise httpx.ConnectError('offline')
        yield  # pragma: no cover - keeps this an async generator

    monkeypatch.setattr(providers, '_stream_provider', failing)
    events = [sse async for sse in _stream_llm(_READY, 'system', 'user')]
    assert _payloads(events) == [{'type': 'error', 'content': 'llm_provider_error:'}]

    async def failing_status(provider, system_prompt, user_message, images=(), usage=None):
        request = httpx.Request('POST', 'https://api.example.test/v1/chat/completions')
        response = httpx.Response(503, request=request)
        raise httpx.HTTPStatusError('unavailable', request=request, response=response)
        yield  # pragma: no cover

    monkeypatch.setattr(providers, '_stream_provider', failing_status)
    events = [sse async for sse in _stream_llm(_READY, 'system', 'user')]
    assert _payloads(events) == [{'type': 'error', 'content': 'llm_provider_error:503'}]


async def test_stream_plan_maps_code_events_and_skips_malformed(monkeypatch):
    async def fake_complete(provider, system_prompt, user_message, images=(), usage=None):
        yield 'not-an-sse-line'
        yield _sse_event('code', '## Plan')
        yield _sse_event('complete', 'ignored')

    monkeypatch.setattr(llm_service, '_stream_llm_complete', fake_complete)
    events = [sse async for sse in stream_plan(_READY, 'Landing page')]
    assert _payloads(events) == [{'type': 'plan', 'content': '## Plan'}]


async def test_stream_plan_forwards_errors_and_stops(monkeypatch):
    async def fake_complete(provider, system_prompt, user_message, images=(), usage=None):
        yield _sse_event('error', 'llm_provider_error:503')
        yield _sse_event('code', 'should not be emitted')

    monkeypatch.setattr(llm_service, '_stream_llm_complete', fake_complete)
    events = [sse async for sse in stream_plan(_READY, 'Landing page')]
    assert _payloads(events) == [{'type': 'error', 'content': 'llm_provider_error:503'}]


async def test_stream_llm_complete_passes_through_malformed_frames(monkeypatch):
    async def fake_stream(provider, system_prompt, user_message, images=(), usage=None):
        yield 'keep-me'
        yield _sse_event('code', '<html>')

    monkeypatch.setattr(llm_service, '_stream_llm', fake_stream)
    monkeypatch.setattr(settings, 'llm_fallback_model', '')
    events = [sse async for sse in _stream_llm_complete(_READY, 'system', 'user')]
    assert events[0] == 'keep-me'
    assert _payloads(events)[0] == {'type': 'code', 'content': '<html>'}


async def test_stream_llm_complete_emits_truncated_when_no_content_was_collected(monkeypatch):
    async def fake_stream(provider, system_prompt, user_message, images=(), usage=None):
        yield _sse_event('truncated', '')

    monkeypatch.setattr(llm_service, '_stream_llm', fake_stream)
    monkeypatch.setattr(settings, 'llm_fallback_model', '')
    events = [sse async for sse in _stream_llm_complete(_READY, 'system', 'user')]
    assert _payloads(events) == [{'type': 'truncated', 'content': ''}]


async def test_generate_code_ready_provider_uses_extras_plan_variant_and_plugins(monkeypatch):
    captured: dict[str, str] = {}

    async def fake_complete(provider, system_prompt, user_message, images=(), usage=None):
        captured['system'] = system_prompt
        captured['user'] = user_message
        yield _sse_event('code', '<!DOCTYPE html><html><head></head><body>Hi</body></html>')

    monkeypatch.setattr(llm_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(llm_service, '_stream_llm_complete', fake_complete)
    plugin = {
        'slug': 'seo',
        'name': 'SEO',
        'manifest': {'prompt': 'Add SEO metadata', 'postprocess': ['seo']},
    }

    events = [
        sse
        async for sse in _generate_code(
            'Landing page',
            model='openai:gpt-test',
            plan=True,
            plan_text='PLAN TEXT',
            system_extra='SYSTEM EXTRA',
            user_extra='USER EXTRA',
            variant=2,
            plugins=[plugin],
            session_id='sess-1',
        )
    ]

    assert 'SYSTEM EXTRA' in captured['system']
    assert 'Add SEO metadata' in captured['system']
    assert 'DESIGN PLAN TO FOLLOW:\nPLAN TEXT' in captured['user']
    assert 'USER EXTRA' in captured['user']
    assert 'design direction #3' in captured['user']
    payloads = _payloads(events)
    assert payloads[-1]['type'] == 'complete'
    assert 'data-purl-plugin' in payloads[-1]['content']


async def test_generate_ready_provider_streams_plan_then_code(monkeypatch):
    calls: list[tuple[str, str]] = []

    async def fake_complete(provider, system_prompt, user_message, images=(), usage=None):
        calls.append((system_prompt, user_message))
        if len(calls) == 1:
            yield _sse_event('code', '## Design plan')
            yield _sse_event('complete', '')
        else:
            yield _sse_event('code', '<!DOCTYPE html><html><body>Hi</body></html>')
            yield _sse_event('complete', '')

    monkeypatch.setattr(llm_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(llm_service, '_stream_llm_complete', fake_complete)

    events = [
        sse
        async for sse in generate(
            'Landing page',
            model='openai:gpt-test',
            plan=True,
            skip_status=True,
            session_id='sess-1',
        )
    ]
    payloads = _payloads(events)
    types = [payload['type'] for payload in payloads]
    assert 'plan' in types
    assert types[-1] == 'complete'
    assert 'DESIGN PLAN TO FOLLOW' in calls[1][1]


async def test_generate_ready_provider_returns_early_on_plan_error(monkeypatch):
    async def fake_complete(provider, system_prompt, user_message, images=(), usage=None):
        yield _sse_event('error', 'llm_provider_error:503')

    monkeypatch.setattr(llm_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(llm_service, '_stream_llm_complete', fake_complete)

    events = [
        sse
        async for sse in generate('Landing page', plan=True, skip_status=True, session_id='sess-1')
    ]
    assert _payloads(events) == [{'type': 'error', 'content': 'llm_provider_error:503'}]


async def test_iterate_code_ready_provider_uses_extras_and_plugins(monkeypatch):
    captured: dict[str, str] = {}

    async def fake_complete(provider, system_prompt, user_message, images=(), usage=None):
        captured['system'] = system_prompt
        captured['user'] = user_message
        yield _sse_event('code', '<!DOCTYPE html><html><body>Updated</body></html>')

    monkeypatch.setattr(llm_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(llm_service, '_stream_llm_complete', fake_complete)
    plugin = {
        'slug': 'a11y',
        'name': 'A11y',
        'manifest': {'prompt': 'Improve accessibility', 'postprocess': ['a11y']},
    }

    events = [
        sse
        async for sse in _iterate_code(
            'base system',
            [{'role': 'user', 'content': 'hi'}],
            '<!DOCTYPE html><html><body>Old</body></html>',
            'Make it bolder',
            plan=True,
            plan_text='ITER PLAN',
            system_extra='SYS EXTRA',
            user_extra='USR EXTRA',
            plugins=[plugin],
            session_id='sess-1',
        )
    ]

    assert 'SYS EXTRA' in captured['system']
    assert 'Improve accessibility' in captured['system']
    assert 'ITER PLAN' in captured['user']
    assert 'USR EXTRA' in captured['user']
    assert _payloads(events)[-1]['type'] == 'complete'


async def test_iterate_stream_ready_provider_streams_plan_and_code(monkeypatch):
    calls: list[str] = []

    async def fake_complete(provider, system_prompt, user_message, images=(), usage=None):
        calls.append(user_message)
        if len(calls) == 1:
            yield _sse_event('code', '## Change plan')
            yield _sse_event('complete', '')
        else:
            yield _sse_event('code', '<!DOCTYPE html><html><body>Updated</body></html>')
            yield _sse_event('complete', '')

    monkeypatch.setattr(llm_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(llm_service, '_stream_llm_complete', fake_complete)

    events = [
        sse
        async for sse in iterate_stream(
            'system',
            [],
            '<!DOCTYPE html><html><body>Old</body></html>',
            'Make it bolder',
            plan=True,
            skip_status=True,
            session_id='sess-1',
        )
    ]
    types = [payload['type'] for payload in _payloads(events)]
    assert 'plan' in types
    assert types[-1] == 'complete'
    assert 'DESIGN PLAN TO FOLLOW' in calls[1]


async def test_iterate_stream_ready_provider_returns_early_on_plan_error(monkeypatch):
    async def fake_complete(provider, system_prompt, user_message, images=(), usage=None):
        yield _sse_event('error', 'llm_provider_error:503')

    monkeypatch.setattr(llm_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(llm_service, '_stream_llm_complete', fake_complete)

    events = [
        sse
        async for sse in iterate_stream(
            'system',
            [],
            '<!DOCTYPE html><html><body>Old</body></html>',
            'Make it bolder',
            plan=True,
            skip_status=True,
            session_id='sess-1',
        )
    ]
    assert _payloads(events) == [{'type': 'error', 'content': 'llm_provider_error:503'}]


def test_mock_plan_supports_russian_and_english():
    ru = _mock_plan('Лендинг для кофейни', preset='warm')
    en = _mock_plan('Landing page for a coffee shop')
    assert '## План дизайна' in ru
    assert 'Стиль: warm' in ru
    assert '## Design plan' in en
    assert 'Style: auto' in en
