"""Unit tests for provider wire protocols and prompt enhancement."""

import json

import pytest

from app.services import providers
from app.services.enhance_service import LLMProviderError, enhance_prompt
from app.services.llm_service import ProviderConfig
from app.services.token_usage import UsageAccumulator


def _provider(api='openai'):
    return ProviderConfig(
        'openai' if api == 'openai' else 'anthropic',
        'https://api.example.com/v1',
        'test-model',
        api,
        'sk-test',
        True,
    )


class _FakeResponse:
    def __init__(self, lines, status_error=None):
        self.lines = lines
        self.status_error = status_error

    def raise_for_status(self):
        if self.status_error:
            raise self.status_error

    async def aiter_lines(self):
        for line in self.lines:
            yield line

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


class _FakeClient:
    def __init__(self, lines, status_error=None):
        self.lines = lines
        self.status_error = status_error
        self.calls = []

    def stream(self, method, url, headers=None, json=None):
        self.calls.append({'method': method, 'url': url, 'headers': headers, 'json': json})
        return _FakeResponse(self.lines, self.status_error)


def _sse_payloads(events):
    return [json.loads(event[6:]) for event in events]


def test_parse_data_url_handles_valid_and_fallback_values():
    assert providers._parse_data_url('data:image/png;base64,AAAA') == ('image/png', 'AAAA')
    assert providers._parse_data_url('data:;base64,BBBB') == ('image/png', 'BBBB')
    assert providers._parse_data_url('raw-data') == ('image/png', 'raw-data')


def test_build_user_content_returns_plain_text_without_images():
    assert providers._build_user_content('hello', [], 'openai') == 'hello'


def test_build_user_content_adds_openai_and_anthropic_image_parts():
    openai = providers._build_user_content('hello', ['data:image/png;base64,AAAA'], 'openai')
    assert openai == [
        {'type': 'text', 'text': 'hello'},
        {'type': 'image_url', 'image_url': {'url': 'data:image/png;base64,AAAA'}},
    ]

    anthropic = providers._build_user_content('hello', ['data:image/jpeg;base64,BBBB'], 'anthropic')
    assert anthropic == [
        {'type': 'text', 'text': 'hello'},
        {
            'type': 'image',
            'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': 'BBBB'},
        },
    ]


async def test_stream_provider_parses_code_usage_and_truncation(monkeypatch):
    lines = [
        'event: ping',
        'data: not-json',
        'data: ' + json.dumps({'choices': [{'delta': {'content': '<div>'}}]}),
        'data: '
        + json.dumps({'choices': [], 'usage': {'prompt_tokens': 10, 'completion_tokens': 4}}),
        'data: '
        + json.dumps({'choices': [{'delta': {'content': '</div>'}, 'finish_reason': 'length'}]}),
        'data: [DONE]',
    ]
    client = _FakeClient(lines)
    monkeypatch.setattr(providers, '_get_client', lambda: _async_value(client))
    usage = UsageAccumulator()

    events = [
        event
        async for event in providers._stream_provider(
            _provider(), 'system', 'user', images=['data:image/png;base64,AAAA'], usage=usage
        )
    ]

    payloads = _sse_payloads(events)
    assert [payload['type'] for payload in payloads] == ['code', 'code', 'truncated']
    assert payloads[0]['content'] == '<div>'
    assert payloads[1]['content'] == '</div>'
    assert usage.snapshot().prompt_tokens == 10
    assert usage.snapshot().completion_tokens == 4
    call = client.calls[0]
    assert call['url'] == 'https://api.example.com/v1/chat/completions'
    assert call['headers']['authorization'] == 'Bearer sk-test'
    assert call['json']['stream_options'] == {'include_usage': True}


async def test_stream_provider_accepts_data_lines_without_space_or_with_bom(monkeypatch):
    # SSE makes the space after "data:" optional, and some OpenAI-compatible
    # endpoints/proxies emit "data:{...}" (or prefix the stream with a BOM).
    # Those frames must not be silently dropped.
    lines = [
        '\ufeffdata:' + json.dumps({'choices': [{'delta': {'content': '<div>'}}]}),
        'data:' + json.dumps({'choices': [{'delta': {'content': '</div>'}}]}),
        'data:[DONE]',
        'data:' + json.dumps({'choices': [{'delta': {'content': 'late'}}]}),
    ]
    client = _FakeClient(lines)
    monkeypatch.setattr(providers, '_get_client', lambda: _async_value(client))

    events = [event async for event in providers._stream_provider(_provider(), 's', 'u')]

    assert [payload['content'] for payload in _sse_payloads(events)] == ['<div>', '</div>']


async def test_stream_anthropic_accepts_data_lines_without_space(monkeypatch):
    lines = [
        'data:'
        + json.dumps(
            {'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': '<p>'}}
        ),
        'data:[DONE]',
    ]
    client = _FakeClient(lines)
    monkeypatch.setattr(providers, '_get_client', lambda: _async_value(client))

    events = [
        event
        async for event in providers._stream_anthropic(_provider('anthropic'), 'system', 'user')
    ]

    assert _sse_payloads(events) == [{'type': 'code', 'content': '<p>'}]


async def test_stream_provider_skips_usage_when_absent(monkeypatch):
    lines = ['data: ' + json.dumps({'choices': [{'delta': {'content': 'x'}}]})]
    client = _FakeClient(lines)
    monkeypatch.setattr(providers, '_get_client', lambda: _async_value(client))

    events = [event async for event in providers._stream_provider(_provider(), 's', 'u')]

    assert _sse_payloads(events) == [{'type': 'code', 'content': 'x'}]
    assert 'stream_options' not in client.calls[0]['json']


async def test_stream_anthropic_parses_text_usage_and_truncation(monkeypatch):
    lines = [
        'event: ping',
        'data: not-json',
        'data: '
        + json.dumps(
            {'type': 'message_start', 'message': {'usage': {'input_tokens': 7, 'output_tokens': 1}}}
        ),
        'data: '
        + json.dumps(
            {'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': '<p>'}}
        ),
        'data: '
        + json.dumps(
            {
                'type': 'content_block_delta',
                'delta': {'type': 'input_json_delta', 'partial_json': '{}'},
            }
        ),
        'data: '
        + json.dumps(
            {
                'type': 'message_delta',
                'delta': {'stop_reason': 'max_tokens'},
                'usage': {'output_tokens': 5},
            }
        ),
        'data: [DONE]',
    ]
    client = _FakeClient(lines)
    monkeypatch.setattr(providers, '_get_client', lambda: _async_value(client))
    usage = UsageAccumulator()

    events = [
        event
        async for event in providers._stream_anthropic(
            _provider('anthropic'), 'system', 'user', usage=usage
        )
    ]

    payloads = _sse_payloads(events)
    assert [payload['type'] for payload in payloads] == ['code', 'truncated']
    assert payloads[0]['content'] == '<p>'
    assert usage.snapshot().prompt_tokens == 7
    assert usage.snapshot().completion_tokens == 6
    call = client.calls[0]
    assert call['url'] == 'https://api.example.com/v1/messages'
    assert call['headers']['x-api-key'] == 'sk-test'
    assert call['headers']['anthropic-version'] == '2023-06-01'


def test_accumulate_anthropic_usage_ignores_empty_events():
    usage = UsageAccumulator()
    providers._accumulate_anthropic_usage({'type': 'message_start', 'message': {}}, usage)
    providers._accumulate_anthropic_usage({'type': 'message_delta', 'usage': {}}, usage)
    providers._accumulate_anthropic_usage({'type': 'content_block_delta'}, usage)
    assert usage.snapshot().total == 0


async def test_enhance_prompt_uses_ready_provider(monkeypatch):
    from app.services import enhance_service

    async def fake_stream(provider, system_prompt, prompt, usage=None):
        yield 'data: ' + json.dumps({'type': 'code', 'content': '```html\nBetter brief\n```'})
        yield 'data: ' + json.dumps({'type': 'complete', 'content': ''})

    monkeypatch.setattr(
        enhance_service,
        'resolve_provider',
        lambda model=None: _provider(),
    )
    monkeypatch.setattr(enhance_service, '_stream_llm_complete', fake_stream)

    result = await enhance_prompt('short brief', session_id='sess-1')

    assert result == 'Better brief'


async def test_enhance_prompt_falls_back_to_original_when_provider_returns_nothing(monkeypatch):
    from app.services import enhance_service

    async def fake_stream(provider, system_prompt, prompt, usage=None):
        yield 'data: ' + json.dumps({'type': 'complete', 'content': ''})

    monkeypatch.setattr(enhance_service, 'resolve_provider', lambda model=None: _provider())
    monkeypatch.setattr(enhance_service, '_stream_llm_complete', fake_stream)

    assert await enhance_prompt('short brief') == 'short brief'


async def test_enhance_prompt_raises_on_provider_error(monkeypatch):
    from app.services import enhance_service

    async def fake_stream(provider, system_prompt, prompt, usage=None):
        yield 'data: ' + json.dumps({'type': 'error', 'content': 'llm_provider_error:401'})

    monkeypatch.setattr(enhance_service, 'resolve_provider', lambda model=None: _provider())
    monkeypatch.setattr(enhance_service, '_stream_llm_complete', fake_stream)

    with pytest.raises(LLMProviderError, match='llm_provider_error:401'):
        await enhance_prompt('short brief')


async def _async_value(value):
    return value
