"""Async multi-provider LLM orchestration with SSE streaming and a mock fallback.

Orchestration only: resolves the provider, dispatches to the wire-protocol
streamers (``app.services.providers``) or the mock-mode generator
(``app.services.mock_provider``), and formats SSE events. Owns the single
shared ``httpx.AsyncClient`` reused across all streaming requests.
"""

from __future__ import annotations

import asyncio
import dataclasses
import json
import logging
import re
from collections.abc import AsyncGenerator, Sequence

import httpx

from app.config import LLM_PRESETS, api_key_for_provider, settings
from app.services.token_usage import UsageAccumulator

logger = logging.getLogger(__name__)


@dataclasses.dataclass(frozen=True)
class ProviderConfig:
    """Resolved LLM endpoint ready for streaming."""

    name: str
    base_url: str
    model: str
    api: str
    api_key: str
    ready: bool


def resolve_provider(model: str | None = None) -> ProviderConfig:
    """Resolve settings into a concrete provider endpoint.

    ``model`` may be a ``"provider:model"`` override (e.g. ``"openai:gpt-4o"``).
    When the override names a known preset whose provider is ready (its own API
    key set; ``ollama`` is always ready), the preset's base URL and wire protocol
    are used with the requested model id. A ``"custom:model"`` override uses
    ``LLM_BASE_URL`` when both it and the custom key are configured. Otherwise —
    unknown provider, invalid format, or not-ready provider — the override is
    ignored and settings-based resolution proceeds as before.

    ``custom`` uses LLM_BASE_URL/LLM_MODEL verbatim (any OpenAI-compatible
    endpoint). ``ollama`` needs no API key; every other preset needs its own
    provider-specific key (``LLM_API_KEY`` only applies to the configured
    provider). An unknown provider name or a missing required endpoint yields
    ``ready=False``.
    """
    name = settings.llm_provider.lower()

    if model:
        provider_key, sep, model_id = model.partition(':')
        if sep and model_id and provider_key in LLM_PRESETS:
            base_url, _default_model, api = LLM_PRESETS[provider_key]
            api_key = api_key_for_provider(provider_key)
            if provider_key == 'ollama' or bool(api_key):
                return ProviderConfig(provider_key, base_url, model_id, api, api_key, True)
        elif sep and model_id and provider_key == 'custom':
            api_key = api_key_for_provider('custom')
            if settings.llm_base_url and api_key:
                return ProviderConfig(
                    'custom', settings.llm_base_url, model_id, 'openai', api_key, True
                )

    if name == 'custom':
        if not settings.llm_base_url:
            return ProviderConfig('custom', '', '', 'openai', '', False)
        endpoint: tuple[str, str, str] = (
            settings.llm_base_url,
            settings.llm_model or 'gpt-4o',
            'openai',
        )
    elif name in LLM_PRESETS:
        endpoint = LLM_PRESETS[name]
    else:
        return ProviderConfig(name, '', '', 'openai', '', False)

    base_url, model, api = endpoint
    api_key = api_key_for_provider(name)
    ready = name == 'ollama' or bool(api_key)
    return ProviderConfig(name, base_url, model, api, api_key, ready)


def resolve_fallback_provider(primary: ProviderConfig | None = None) -> ProviderConfig | None:
    """Resolve ``LLM_FALLBACK_MODEL`` into a usable secondary endpoint.

    Returns ``None`` when no fallback is configured, the ``"provider:model"``
    value is malformed or names an unknown provider, the provider is not ready
    (no explicit fallback key and no key of its own; ``ollama`` never needs
    one), or the resolved endpoint is identical to *primary* — retrying the
    same endpoint would only loop. ``LLM_API_KEY`` only counts for the
    configured provider, so a cross-provider fallback never inherits it.
    ``custom`` needs a base URL (fallback base URL, else the primary one).
    """
    value = settings.llm_fallback_model.strip()
    if not value:
        return None

    provider, sep, model_id = value.partition(':')
    provider = provider.strip()
    model_id = model_id.strip()
    if not sep or not provider or not model_id:
        return None

    if provider in LLM_PRESETS:
        base_url, _default_model, api = LLM_PRESETS[provider]
    elif provider == 'custom':
        base_url = settings.llm_fallback_base_url or settings.llm_base_url
        if not base_url:
            return None
        api = 'openai'
    else:
        return None

    # An explicit fallback key always wins. Otherwise the target provider may
    # only use its own key (or LLM_API_KEY when it is the configured provider) —
    # never the primary provider's key.
    api_key = settings.llm_fallback_api_key or api_key_for_provider(provider)

    ready = provider == 'ollama' or bool(api_key)
    if not ready:
        return None

    if primary is not None and (
        provider == primary.name and base_url == primary.base_url and model_id == primary.model
    ):
        return None

    return ProviderConfig(provider, base_url, model_id, api, api_key, True)


def _sse_event(event_type: str, content: str) -> str:
    """Format a Server-Sent Event data frame."""
    payload = json.dumps({'type': event_type, 'content': content}, ensure_ascii=False)
    return f'data: {payload}\n\n'


def _strip_code_fences(html: str) -> str:
    """Remove markdown code-fence markers from a finished HTML document."""
    html = re.sub(r'^```[a-zA-Z0-9_-]*\s*\n?', '', html)
    html = re.sub(r'\n```\s*$', '', html)
    html = re.sub(r'\n```[a-zA-Z0-9_-]*\s*\n', '\n', html)
    return html.strip()


_DOCTYPE_RE = re.compile(r'<!doctype html', re.IGNORECASE)
_HTML_OPEN_RE = re.compile(r'<html[\s>]', re.IGNORECASE)
_HTML_CLOSE_RE = re.compile(r'</html\s*>', re.IGNORECASE)


def _strip_leading_prose(html: str) -> str:
    """Drop prose or a markdown plan that precedes the HTML document.

    Leading HTML comments are kept: the mock generator prepends its plan as a
    comment, and tests assert that it survives. Anything else before the
    doctype (or ``<html>`` when the doctype is missing) is model chatter.
    """
    starts = [
        match.start() for pattern in (_DOCTYPE_RE, _HTML_OPEN_RE) if (match := pattern.search(html))
    ]
    if not starts:
        return html
    start = min(starts)
    if start == 0 or html[:start].lstrip().startswith('<!--'):
        return html
    return html[start:]


def finalize_html(raw: str) -> str:
    """Return a clean HTML document from a model response.

    Models often wrap their output in prose or markdown fences and sometimes
    append a closing remark. Strip everything outside the document, remove
    fences, drop a trailing remark, and add the doctype when the model omitted
    it. Leading HTML comments (the mock plan annotation) are preserved.
    """
    html = _strip_code_fences(raw)
    html = _strip_leading_prose(html)

    closes = list(_HTML_CLOSE_RE.finditer(html))
    if closes:
        html = html[: closes[-1].end()]
    html = html.strip()

    if html and not _DOCTYPE_RE.search(html):
        opener = _HTML_OPEN_RE.search(html)
        if opener:
            html = html[: opener.start()] + '<!DOCTYPE html>\n' + html[opener.start() :]
    return html


class FenceStripper:
    """Strip markdown code fences from a stream of code chunks.

    LLMs commonly wrap their HTML output in ```html ... ``` fences. The
    ``complete`` event cleans them up via ``_strip_code_fences``, but the
    intermediate ``code`` chunks are streamed raw — so the opening fence
    (````` ```html ````) and the closing one (````` ``` ````) flash in the live
    preview during generation. This stripper removes fence markers on the fly,
    tolerating fences split across chunk boundaries.
    """

    def __init__(self) -> None:
        self._buffer = ''
        self._seen_code = False

    def feed(self, chunk: str) -> str:
        """Return *chunk* with fence markers removed, preserving newlines.

        Incomplete trailing lines are buffered until the rest of the line
        arrives, so a fence split across two chunks is still recognised.
        """
        self._buffer += chunk
        out: list[str] = []
        while '\n' in self._buffer:
            line, sep, self._buffer = self._buffer.partition('\n')
            cleaned = self._clean_line(line)
            if cleaned is not None:
                out.append(cleaned + sep)
        return ''.join(out)

    def flush(self) -> str:
        """Emit any buffered tail, dropping a trailing fence marker."""
        if not self._buffer:
            return ''
        tail, self._buffer = self._buffer, ''
        cleaned = self._clean_line(tail)
        return cleaned if cleaned is not None else ''

    def _clean_line(self, line: str) -> str | None:
        """Return the line with fence markers removed, or None to drop it."""
        stripped = line.rstrip('\r\n')
        if not self._seen_code and self._is_opening_fence(stripped):
            self._seen_code = True
            return None
        if self._seen_code and self._is_closing_fence(stripped):
            self._seen_code = False
            return None
        if self._seen_code and self._is_opening_fence(stripped):
            return None
        return line

    @staticmethod
    def _is_opening_fence(line: str) -> bool:
        return re.fullmatch(r'```(?:[a-zA-Z0-9_-]+)?', line) is not None

    @staticmethod
    def _is_closing_fence(line: str) -> bool:
        return line == '```'


class DocumentStartFilter:
    """Drop model chatter that precedes the HTML document in a live stream.

    Some models open with a sentence or a markdown plan before the doctype.
    Streaming that text into the live preview renders it above the page, so
    hold output until a document marker appears. If the stream never produces
    one, :meth:`flush` releases the buffered text unchanged so nothing is lost.
    """

    _MARKERS = ('<!doctype', '<html')

    def __init__(self) -> None:
        self._buffer = ''
        self._started = False

    def feed(self, chunk: str) -> str:
        if self._started:
            return chunk
        if not chunk:
            return ''
        self._buffer += chunk
        lowered = self._buffer.lower()
        starts = [index for marker in self._MARKERS if (index := lowered.find(marker)) != -1]
        if not starts:
            return ''
        self._started = True
        start = min(starts)
        out, self._buffer = self._buffer[start:], ''
        return out

    def flush(self) -> str:
        if self._started:
            return ''
        self._started = True
        out, self._buffer = self._buffer, ''
        return out


async def _stream_cleaned_code(
    events: AsyncGenerator[str],
) -> AsyncGenerator[tuple[str, str]]:
    """Yield ``(sse, cleaned)`` pairs for an SSE event stream.

    ``code`` events have markdown fences removed and any chatty preamble before
    the document suppressed; every other event type passes through untouched
    (``cleaned`` is ``''``). Buffers are flushed before the ``complete`` event
    so no code arrives after the client has finalised the page.
    """
    stripper = FenceStripper()
    document = DocumentStartFilter()

    def drain() -> list[str]:
        """Flush both filters, returning any remaining cleaned code."""
        out: list[str] = []
        tail = document.feed(stripper.flush())
        if tail:
            out.append(tail)
        tail = document.flush()
        if tail:
            out.append(tail)
        return out

    async for sse in events:
        payload: dict | None = None
        if sse.startswith('data: '):
            try:
                payload = json.loads(sse[6:])
            except (json.JSONDecodeError, IndexError):
                payload = None
        event_type = payload.get('type') if isinstance(payload, dict) else None

        if event_type == 'code':
            cleaned = document.feed(stripper.feed(payload.get('content', '')))
            yield _sse_event('code', cleaned), cleaned
            continue
        if event_type == 'complete':
            for cleaned in drain():
                yield _sse_event('code', cleaned), cleaned
            yield sse, ''
            continue
        yield sse, ''

    for cleaned in drain():
        yield _sse_event('code', cleaned), cleaned


# ── Shared HTTP client ────────────────────────────────────────────────────────
# One client for the whole process: httpx.AsyncClient pools connections and
# supports concurrent streams, so per-request clients are unnecessary.

_client: httpx.AsyncClient | None = None


async def _get_client() -> httpx.AsyncClient:
    """Return the shared streaming client, creating it lazily on first use."""
    global _client
    if _client is None:
        _client = httpx.AsyncClient(timeout=120.0)
    return _client


async def close_llm_client() -> None:
    """Close the shared streaming client; called on application shutdown."""
    global _client
    if _client is not None:
        await _client.aclose()
        _client = None


# ── Streaming dispatch ────────────────────────────────────────────────────────


async def _stream_llm(
    provider: ProviderConfig,
    system_prompt: str,
    user_message: str,
    images: Sequence[str] = (),
    usage: UsageAccumulator | None = None,
) -> AsyncGenerator[str]:
    """Dispatch to the provider's wire protocol, translating failures to SSE error events."""
    from app.services.providers import _stream_anthropic, _stream_provider

    try:
        if provider.api == 'anthropic':
            async for sse in _stream_anthropic(
                provider, system_prompt, user_message, images, usage=usage
            ):
                yield sse
        else:
            async for sse in _stream_provider(
                provider, system_prompt, user_message, images, usage=usage
            ):
                yield sse
    except httpx.HTTPError as exc:
        # A machine-readable code, not a localized string: the frontend maps it
        # to the active locale's dictionary (see `ERROR_CODE_TO_KEY` in sse.ts).
        status = exc.response.status_code if exc.response is not None else ''
        yield _sse_event('error', f'llm_provider_error:{status}')


# Statuses worth retrying on the fallback provider: transient network/timeout
# failures surface as an empty status, the rest are classic retryable HTTP codes.
_RETRYABLE_STATUSES = frozenset({'', '408', '429', '500', '502', '503', '504'})
_ERROR_PREFIX = 'llm_provider_error'


def _error_status(content: str) -> str | None:
    """Return the machine-readable status of an error event, or None if unknown."""
    prefix, sep, status = content.partition(':')
    if prefix == _ERROR_PREFIX and sep:
        return status.strip()
    return None


async def _stream_llm_with_fallback(
    provider: ProviderConfig,
    system_prompt: str,
    user_message: str,
    images: Sequence[str] = (),
    usage: UsageAccumulator | None = None,
) -> AsyncGenerator[str]:
    """Stream from *provider*, retrying once on the fallback for early retryable failures.

    Only an ``error`` event that arrives before any ``code`` content and carries
    a retryable status triggers the fallback; the primary's error is then
    swallowed and the fallback's stream is relayed instead. Post-content errors
    and non-retryable ones are forwarded unchanged so callers still surface them.
    """
    fallback = resolve_fallback_provider(provider)
    if fallback is None:
        async for sse in _stream_llm(provider, system_prompt, user_message, images, usage=usage):
            yield sse
        return

    emitted_code = False

    async for sse in _stream_llm(provider, system_prompt, user_message, images, usage=usage):
        if sse.startswith('data: '):
            try:
                payload = json.loads(sse[6:])
            except (json.JSONDecodeError, IndexError):
                payload = None
            if isinstance(payload, dict):
                event_type = payload.get('type')
                if event_type == 'code':
                    if payload.get('content'):
                        emitted_code = True
                elif event_type == 'error' and not emitted_code:
                    status = _error_status(str(payload.get('content', '')))
                    if status in _RETRYABLE_STATUSES:
                        logger.warning(
                            'Provider %s failed before streaming (status %r); '
                            'retrying with fallback %s',
                            provider.name,
                            status,
                            fallback.name,
                        )
                        async for fallback_sse in _stream_llm(
                            fallback, system_prompt, user_message, images, usage=usage
                        ):
                            yield fallback_sse
                        return
        yield sse


# ── Continuation & plan helpers ──────────────────────────────────────────────

_PLAN_SYSTEM_PROMPT = (
    'You are a senior product designer. Before any code is written, produce a concise '
    'markdown design plan for the requested page: page type and goal, target audience, '
    'layout archetype, section order with purpose, typography pairing, color palette '
    'with hex values, spacing/radius system, signature visual element, key copy, and '
    'accessibility/responsive notes. Keep it under 400 words. Return only the plan.'
)


async def _stream_llm_complete(
    provider: ProviderConfig,
    system_prompt: str,
    user_message: str,
    images: Sequence[str] = (),
    usage: UsageAccumulator | None = None,
    max_continuations: int | None = None,
) -> AsyncGenerator[str]:
    """Stream a completion, continuing automatically when the model hits max tokens.

    Providers emit a ``truncated`` event when ``finish_reason``/``stop_reason`` is
    length/max_tokens. The wrapper swallows that event, asks the model to continue
    from the tail of the partial document, and relays the continuation as ordinary
    ``code`` events. If the document is still truncated after the allowed rounds,
    a final ``truncated`` event is forwarded so callers can surface it.
    """
    limit = settings.max_continuations if max_continuations is None else max_continuations
    collected = ''
    truncated = False

    async def relay(stream: AsyncGenerator[str]) -> AsyncGenerator[str]:
        nonlocal collected, truncated
        async for sse in stream:
            if not sse.startswith('data: '):
                yield sse
                continue
            try:
                payload = json.loads(sse[6:])
            except (json.JSONDecodeError, IndexError):
                yield sse
                continue
            if not isinstance(payload, dict):
                yield sse
                continue
            event_type = payload.get('type')
            if event_type == 'truncated':
                truncated = True
                continue
            if event_type == 'code':
                collected += payload.get('content', '')
            yield sse

    async for sse in relay(
        _stream_llm_with_fallback(provider, system_prompt, user_message, images, usage=usage)
    ):
        yield sse

    rounds = 0
    while truncated and rounds < limit and collected.strip():
        rounds += 1
        truncated = False
        tail = collected[-6000:]
        continuation = (
            'The response below was cut off because of the output token limit. '
            'Continue from exactly where it stopped. Do not repeat any earlier content, '
            'do not add explanations or code fences, and finish the response.\n\n'
            '--- PARTIAL RESPONSE (tail) ---\n'
            f'{tail}\n'
            '--- END ---'
        )
        async for sse in relay(
            _stream_llm_with_fallback(provider, system_prompt, continuation, (), usage=usage)
        ):
            yield sse

    if truncated:
        yield _sse_event('truncated', '')


async def stream_plan(
    provider: ProviderConfig,
    prompt: str,
    *,
    usage: UsageAccumulator | None = None,
) -> AsyncGenerator[str]:
    """Stream a markdown design plan as ``plan`` SSE events."""
    user_message = f'Write the design plan for this brief:\n\n{prompt}'
    async for sse in _stream_llm_complete(provider, _PLAN_SYSTEM_PROMPT, user_message, usage=usage):
        if not sse.startswith('data: '):
            continue
        try:
            payload = json.loads(sse[6:])
        except (json.JSONDecodeError, IndexError):
            continue
        if not isinstance(payload, dict):
            continue
        event_type = payload.get('type')
        if event_type == 'code':
            yield _sse_event('plan', payload.get('content', ''))
        elif event_type == 'error':
            yield sse
            return


def _mock_plan(prompt: str, preset: str | None = None) -> str:
    """Deterministic plan text for mock mode."""
    from app.recipes import detect_recipe
    from app.services.mock_provider import detect_lang

    recipe = detect_recipe(prompt)
    page_type = recipe.id if recipe else 'content'
    if detect_lang(prompt) == 'ru':
        return (
            f'## План дизайна\n\n'
            f'- Тип страницы: {page_type}\n'
            f'- Стиль: {preset or "auto"}\n'
            f'- Структура: шапка с навигацией, hero с главным оффером, 3–5 смысловых '
            f'секций, финальный CTA и подвал\n'
            f'- Типографика: выразительная display-пара + читаемый текстовый шрифт\n'
            f'- Палитра: нейтральная база + один акцент, контраст AA\n'
            f'- Адаптив: 320 / 768 / 1280 px, доступность с клавиатуры\n'
        )
    return (
        f'## Design plan\n\n'
        f'- Page type: {page_type}\n'
        f'- Style: {preset or "auto"}\n'
        f'- Structure: header with navigation, hero with the main offer, 3–5 content '
        f'sections, closing CTA and footer\n'
        f'- Typography: distinctive display face paired with a readable text face\n'
        f'- Palette: neutral base plus one accent, AA contrast\n'
        f'- Responsive: 320 / 768 / 1280 px, keyboard accessible\n'
    )


# ── Public API ───────────────────────────────────────────────────────────────


async def _generate_code(
    prompt: str,
    *,
    model: str | None = None,
    plan: bool = False,
    images: Sequence[str] = (),
    session_id: str | None = None,
    preset: str | None = None,
    design_system: dict | None = None,
    system_extra: str = '',
    user_extra: str = '',
    plan_text: str = '',
    plugins: Sequence[dict] = (),
    variant: int = 0,
) -> AsyncGenerator[str]:
    """Stream code + complete events for a fresh generation (no status events)."""
    from app.services.mock_provider import (
        _mock_generate_html,
        _stream_mock,
        detect_lang,
        status_texts,
    )
    from app.services.plugin_service import apply_plugins_to_html, plugin_prompt_block
    from app.services.prompt_service import build_generate_prompt, build_system_prompt
    from app.services.token_usage import usage_store

    system = build_system_prompt(plan=plan, preset=preset, prompt=prompt)
    plugin_block = plugin_prompt_block(plugins)
    if plugin_block:
        system += '\n\n' + plugin_block
    if system_extra:
        system += '\n\n' + system_extra
    user_msg = build_generate_prompt(prompt)
    if plan_text:
        user_msg += f'\n\nDESIGN PLAN TO FOLLOW:\n{plan_text}'
    if user_extra:
        user_msg += '\n\n' + user_extra
    if variant > 0:
        user_msg += (
            f'\n\nVARIANT DIRECTIVE: This is design direction #{variant + 1}. '
            'Make it visibly distinct from the other directions: change the composition, '
            'hero layout, palette temperature and typography pairing while keeping the '
            'brief, content and accessibility contract intact.'
        )

    provider = resolve_provider(model)
    st = status_texts(detect_lang(prompt))
    full_html = ''
    usage = UsageAccumulator()

    if not provider.ready:
        full_html = _mock_generate_html(
            prompt, plan=plan, preset=preset, design_system=design_system, variant=variant
        )
        async for sse in _stream_mock(full_html, intro=st['intro']):
            yield sse
    else:
        async for sse, cleaned in _stream_cleaned_code(
            _stream_llm_complete(provider, system, user_msg, images, usage=usage)
        ):
            full_html += cleaned
            yield sse

    usage_store.add(session_id, usage.snapshot())
    final_html = finalize_html(full_html)
    final_html = apply_plugins_to_html(final_html, plugins, prompt=prompt)
    yield _sse_event('complete', final_html)


async def generate(
    prompt: str,
    *,
    model: str | None = None,
    plan: bool = False,
    images: Sequence[str] = (),
    session_id: str | None = None,
    preset: str | None = None,
    design_system: dict | None = None,
    system_extra: str = '',
    user_extra: str = '',
    skip_status: bool = False,
    plugins: Sequence[dict] = (),
) -> AsyncGenerator[str]:
    """Generate a design as an SSE event stream.

    Yields event strings in the format ``data: {"type": "...", "content": "..."}\n\n``.

    Event types:
    - ``analysis`` – analysing the prompt
    - ``design`` – designing the layout
    - ``plan`` – streamed design plan when ``plan=True``
    - ``code`` – streaming HTML tokens
    - ``complete`` – final event with the full HTML code
    - ``error`` – an error occurred

    Token usage for *session_id* is recorded into the shared usage store when a
    ready provider is used (mock mode records nothing).
    """
    from app.services.mock_provider import detect_lang, status_texts
    from app.services.token_usage import usage_store

    st = status_texts(detect_lang(prompt))
    if not skip_status:
        yield _sse_event('analysis', st['analysis'])
        await asyncio.sleep(0.3)
        yield _sse_event('design', st['design'])
        await asyncio.sleep(0.3)

    provider = resolve_provider(model)
    plan_text = ''
    usage = UsageAccumulator()

    if plan:
        if provider.ready:
            chunks: list[str] = []
            async for sse in stream_plan(provider, prompt, usage=usage):
                if sse.startswith('data: '):
                    try:
                        payload = json.loads(sse[6:])
                    except (json.JSONDecodeError, IndexError):
                        payload = {}
                    if payload.get('type') == 'plan':
                        chunks.append(payload.get('content', ''))
                    elif payload.get('type') == 'error':
                        yield sse
                        return
                yield sse
            plan_text = ''.join(chunks)
        else:
            plan_text = _mock_plan(prompt, preset)
            yield _sse_event('plan', plan_text)

    async for sse in _generate_code(
        prompt,
        model=model,
        plan=(plan and not provider.ready),
        images=images,
        session_id=session_id,
        preset=preset,
        design_system=design_system,
        system_extra=system_extra,
        user_extra=user_extra,
        plan_text=plan_text if (plan and provider.ready) else '',
        plugins=plugins,
    ):
        yield sse
    usage_store.add(session_id, usage.snapshot())


async def _iterate_code(
    system_prompt: str,
    history: list[dict[str, str]],
    current_code: str,
    user_message: str,
    *,
    model: str | None = None,
    plan: bool = False,
    images: Sequence[str] = (),
    selected_element: str | None = None,
    session_id: str | None = None,
    system_extra: str = '',
    user_extra: str = '',
    plan_text: str = '',
    plugins: Sequence[dict] = (),
) -> AsyncGenerator[str]:
    """Stream code + complete events for an iteration (no status events)."""
    from app.services.mock_provider import (
        _stream_mock,
        detect_lang,
        plan_comment,
        status_texts,
    )
    from app.services.plugin_service import apply_plugins_to_html, plugin_prompt_block
    from app.services.prompt_service import build_iterate_prompt
    from app.services.token_usage import usage_store

    system = system_prompt + ('\n\n' + system_extra if system_extra else '')
    plugin_block = plugin_prompt_block(plugins)
    if plugin_block:
        system += '\n\n' + plugin_block
    iterate_msg = build_iterate_prompt(history, current_code, user_message, selected_element)
    if plan_text:
        iterate_msg += f'\n\nDESIGN PLAN TO FOLLOW:\n{plan_text}'
    if user_extra:
        iterate_msg += '\n\n' + user_extra

    provider = resolve_provider(model)
    st = status_texts(detect_lang(user_message))
    full_html = ''
    usage = UsageAccumulator()

    if not provider.ready:
        full_html = current_code
        if '<!-- Iteration' not in full_html:
            full_html = current_code.replace(
                '</body>',
                f'  <!-- Iteration: {user_message} -->\n</body>',
            )
            if full_html == current_code:
                full_html += f'\n<!-- Iteration: {user_message} -->\n'
        if plan:
            full_html = plan_comment(detect_lang(user_message)) + '\n' + full_html
        async for sse in _stream_mock(full_html, intro=st['iter_intro']):
            yield sse
    else:
        async for sse, cleaned in _stream_cleaned_code(
            _stream_llm_complete(provider, system, iterate_msg, images, usage=usage)
        ):
            full_html += cleaned
            yield sse

    usage_store.add(session_id, usage.snapshot())
    final_html = finalize_html(full_html)
    final_html = apply_plugins_to_html(final_html, plugins, prompt=user_message)
    yield _sse_event('complete', final_html)


async def iterate_stream(
    system_prompt: str,
    history: list[dict[str, str]],
    current_code: str,
    user_message: str,
    *,
    model: str | None = None,
    plan: bool = False,
    images: Sequence[str] = (),
    selected_element: str | None = None,
    session_id: str | None = None,
    system_extra: str = '',
    user_extra: str = '',
    skip_status: bool = False,
    plugins: Sequence[dict] = (),
) -> AsyncGenerator[str]:
    """Iterate on existing design, yielding SSE events.

    *system_prompt* – the full system prompt.
    *history* – list of ``{"role": "user"|"assistant", "content": "..."}`` messages.
    *current_code* – the current HTML code.
    *user_message* – the user's iteration request.
    """
    from app.services.mock_provider import detect_lang, status_texts
    from app.services.token_usage import usage_store

    st = status_texts(detect_lang(user_message))
    if not skip_status:
        yield _sse_event('analysis', st['iter_analysis'])
        await asyncio.sleep(0.3)
        yield _sse_event('design', st['iter_design'])
        await asyncio.sleep(0.3)

    provider = resolve_provider(model)
    plan_text = ''
    usage = UsageAccumulator()

    if plan:
        if provider.ready:
            chunks: list[str] = []
            async for sse in stream_plan(provider, user_message, usage=usage):
                if sse.startswith('data: '):
                    try:
                        payload = json.loads(sse[6:])
                    except (json.JSONDecodeError, IndexError):
                        payload = {}
                    if payload.get('type') == 'plan':
                        chunks.append(payload.get('content', ''))
                    elif payload.get('type') == 'error':
                        yield sse
                        return
                yield sse
            plan_text = ''.join(chunks)
        else:
            plan_text = _mock_plan(user_message)
            yield _sse_event('plan', plan_text)

    async for sse in _iterate_code(
        system_prompt,
        history,
        current_code,
        user_message,
        model=model,
        plan=(plan and not provider.ready),
        images=images,
        selected_element=selected_element,
        session_id=session_id,
        system_extra=system_extra,
        user_extra=user_extra,
        plan_text=plan_text if (plan and provider.ready) else '',
        plugins=plugins,
    ):
        yield sse
    usage_store.add(session_id, usage.snapshot())
