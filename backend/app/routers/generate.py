"""API endpoints for design generation, iteration, QA and design-system tools."""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
from collections.abc import AsyncGenerator, Awaitable, Callable, Sequence

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.constants import DEFAULT_DESIGN_COLORS
from app.database import (
    Asset,
    CustomSection,
    Project,
    ProjectPage,
    QaBaseline,
    ReviewComment,
    ShareLink,
    async_session_factory,
    get_db,
)
from app.models import (
    MAX_IMAGE_BYTES,
    MAX_IMAGES,
    AutoFixRequest,
    ContentApplyRequest,
    ContentExtractRequest,
    CustomPresetCreate,
    DesignSystemExtractRequest,
    DiffRequest,
    GenerateRequest,
    ImportUrlRequest,
    IterateRequest,
    PatchRequest,
    PresetFromProjectRequest,
    PresetListResponse,
    QaRequest,
    SectionInsertRequest,
    SectionLibraryRequest,
    SectionRegenerateRequest,
    SectionReorderRequest,
    SectionTransferRequest,
    SectionVariantsRequest,
    SiteGenerateRequest,
)
from app.presets import presets_payload
from app.services.cache_service import cache
from app.services.content_service import apply_content, audit_content, extract_content
from app.services.custom_presets import (
    create_custom_preset,
    delete_custom_preset,
    list_custom_presets,
    load_custom_presets,
)
from app.services.design_system_service import (
    UrlExtractionError,
    design_system_prompt_block,
    extract_from_html,
    extract_from_url,
    normalize_design_system,
)
from app.services.llm_service import (
    _stream_llm,
    generate,
    iterate_stream,
    resolve_provider,
)
from app.services.pipeline_service import (
    brief_prompt_block,
    generate_section_variants,
    generate_site_stream,
    generate_structured,
    import_from_url,
    iterate_structured,
    regenerate_section_stream,
    resolve_design_system,
)
from app.services.plugin_service import get_enabled_plugins
from app.services.prompt_service import build_system_prompt
from app.services.provider_catalog import list_providers
from app.services.qa_service import auto_fix_html, run_qa
from app.services.rate_limiter import rate_limiter
from app.services.section_library_service import (
    insert_section_html,
    insert_section_template,
    list_section_templates,
)
from app.services.section_service import (
    patch_element,
    preserve_locked_sections,
    reorder_sections,
    semantic_diff,
    transfer_section,
)
from app.services.token_usage import usage_store
from app.utils import client_ip_from_request, parse_json_dict, parse_sse_event
from app.versioning import cache_version

logger = logging.getLogger(__name__)

router = APIRouter(prefix='/api', tags=['generate'])


# ── Provider connection test ─────────────────────────────────────────────────


class ModelTestRequest(BaseModel):
    """Request body for the provider connection test."""

    model: str | None = None


class ModelTestResponse(BaseModel):
    """Result of a provider connection test."""

    ok: bool
    reason: str
    provider: str | None = None
    model: str | None = None


_TEST_SYSTEM_PROMPT = 'You are a connection test. Reply with the single word: OK.'
_TEST_USER_MESSAGE = 'ping'
_TEST_TIMEOUT_SECONDS = 20


@router.get('/models')
async def api_models():
    """List available LLM providers and their models."""
    return {'providers': list_providers()}


@router.get('/presets', response_model=PresetListResponse)
async def api_presets():
    """List curated + custom style presets (metadata only; fragments stay private)."""
    await load_custom_presets()
    return {'presets': presets_payload()}


@router.get('/presets/custom')
async def api_custom_presets():
    """List user-defined presets including their style fragments."""
    return {'presets': await list_custom_presets()}


@router.post('/presets/custom', status_code=201)
async def api_create_custom_preset(req: CustomPresetCreate):
    """Create a user-defined style preset."""
    return await create_custom_preset(req.name, req.description, req.swatch, req.fragment)


@router.delete('/presets/custom/{slug}', status_code=204)
async def api_delete_custom_preset(slug: str):
    """Delete a user-defined style preset."""
    deleted = await delete_custom_preset(slug)
    if not deleted:
        raise HTTPException(status_code=404, detail='Preset not found')
    return Response(status_code=204)


@router.get('/usage')
async def api_usage(session_id: str):
    """Return cumulative token usage for a session."""
    usage = usage_store.get(session_id)
    if usage is None:
        return {}
    return {
        'input': usage.prompt_tokens,
        'output': usage.completion_tokens,
        'total': usage.total,
    }


def _get_rate_limit_key(request: Request) -> tuple[str, int]:
    """Determine rate-limit bucket and limit for a request."""
    return client_ip_from_request(request), settings.rate_limit_per_hour


async def _stream_events(
    event_generator: AsyncGenerator[str],
    request: Request,
) -> AsyncGenerator[str]:
    """Wrap an event generator, checking for client disconnection."""
    async for event in event_generator:
        if await request.is_disconnected():
            break
        yield event


def _build_sse_response(
    generator: AsyncGenerator[bytes],
) -> StreamingResponse:
    """Build a StreamingResponse with proper SSE headers."""
    return StreamingResponse(
        generator,
        media_type='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'X-Accel-Buffering': 'no',
        },
    )


def _rate_limit_error(retry_after: int) -> StreamingResponse:
    """Build a 429 rate-limit error response."""
    return StreamingResponse(
        content=iter(
            [
                json.dumps(
                    {
                        'detail': 'Rate limit exceeded. Try again later.',
                        'retry_after_seconds': retry_after,
                    }
                ).encode(),
            ]
        ),
        status_code=429,
        media_type='application/json',
        headers={'Retry-After': str(retry_after)},
    )


async def _probe_provider(provider) -> None:
    """Send one minimal completion through the streaming LLM path.

    Returns as soon as the first content chunk arrives (that is all a
    connection test needs). Raises on a provider error event or any transport
    failure so the caller can report ``ok=False``.
    """
    async for sse in _stream_llm(provider, _TEST_SYSTEM_PROMPT, _TEST_USER_MESSAGE):
        payload = parse_sse_event(sse)
        if payload is None:
            continue
        event_type = payload.get('type')
        if event_type == 'error':
            raise RuntimeError(payload.get('content', 'llm_provider_error'))
        if event_type == 'code' and payload.get('content'):
            return


@router.post('/models/test')
async def api_models_test(req: ModelTestRequest, request: Request):
    """Test connectivity to the configured (or requested) LLM provider.

    Never fails the request: any provider error or timeout is reported as
    ``{ok: false, reason: "error"}`` with HTTP 200.
    """
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))

    provider = resolve_provider(req.model)

    if not provider.ready:
        return ModelTestResponse(ok=True, reason='mock', provider=None, model=None)

    try:
        await asyncio.wait_for(_probe_provider(provider), timeout=_TEST_TIMEOUT_SECONDS)
    except Exception as exc:  # noqa: BLE001 — any failure maps to ok=False
        logger.warning('Provider connection test failed for %s: %s', provider.name, exc)
        return ModelTestResponse(
            ok=False, reason='error', provider=provider.name, model=provider.model
        )

    return ModelTestResponse(ok=True, reason='ok', provider=provider.name, model=provider.model)


# ── Project persistence helpers ──────────────────────────────────────────────


async def _load_project_locked_sections(project_id: int | None) -> list[str]:
    if not project_id:
        return []
    try:
        async with async_session_factory() as session:
            project = await session.get(Project, project_id)
            if project is not None and project.locked_sections:
                try:
                    raw = json.loads(project.locked_sections)
                except (json.JSONDecodeError, TypeError):
                    return []
                if isinstance(raw, list):
                    return [str(item) for item in raw]
    except Exception:  # noqa: BLE001 — best-effort context
        return []
    return []


async def _load_project_brief(project_id: int | None) -> dict | None:
    if not project_id:
        return None
    try:
        async with async_session_factory() as session:
            project = await session.get(Project, project_id)
            brief = (
                parse_json_dict(project.brief) if project is not None and project.brief else None
            )
            references = (
                (
                    await session.execute(
                        select(Asset)
                        .where(Asset.project_id == project_id, Asset.kind == 'reference')
                        .order_by(Asset.id.desc())
                        .limit(12)
                    )
                )
                .scalars()
                .all()
            )
            moodboard = []
            for asset in references:
                label = (asset.note or '').strip() or asset.name
                if label:
                    moodboard.append(label[:300])
            if moodboard:
                merged = dict(brief) if isinstance(brief, dict) else {}
                merged['moodboard'] = moodboard
                return merged
            return brief if isinstance(brief, dict) else None
    except Exception as exc:  # noqa: BLE001 — DB failure must not break generation
        logger.warning('Could not load project brief: %s', exc)
    return None


async def _load_project_moodboard_images(project_id: int | None) -> list[str]:
    """Return reference images from the project moodboard as multimodal inputs."""
    if not project_id:
        return []
    try:
        async with async_session_factory() as session:
            rows = (
                (
                    await session.execute(
                        select(Asset)
                        .where(Asset.project_id == project_id, Asset.kind == 'reference')
                        .order_by(Asset.id.desc())
                        .limit(MAX_IMAGES)
                    )
                )
                .scalars()
                .all()
            )
            images: list[str] = []
            for asset in rows:
                data = asset.data_url or ''
                prefix, sep, raw = data.partition(',')
                if not sep or not raw or not prefix.startswith('data:image/'):
                    continue
                decoded = (len(raw) // 4) * 3 - raw[-2:].count('=')
                if decoded > MAX_IMAGE_BYTES:
                    continue
                images.append(data)
            return images
    except Exception as exc:  # noqa: BLE001 — DB failure must not break generation
        logger.warning('Could not load project moodboard images: %s', exc)
    return []


async def _load_project_design_system(project_id: int | None) -> dict | None:
    if not project_id:
        return None
    try:
        async with async_session_factory() as session:
            project = await session.get(Project, project_id)
            if project is not None and project.design_system:
                return parse_json_dict(project.design_system)
    except Exception as exc:  # noqa: BLE001 — DB failure must not break generation
        logger.warning('Could not load project design system: %s', exc)
    return None


async def _delete_pages_and_related(
    session: AsyncSession, project_id: int, rows: Sequence[ProjectPage]
) -> None:
    if not rows:
        return
    page_ids = [row.id for row in rows if row.id]
    slugs = [row.slug for row in rows]
    if page_ids:
        await session.execute(delete(ShareLink).where(ShareLink.page_id.in_(page_ids)))
    if slugs:
        await session.execute(
            delete(QaBaseline).where(
                QaBaseline.project_id == project_id, QaBaseline.page_slug.in_(slugs)
            )
        )
        await session.execute(
            delete(ReviewComment).where(
                ReviewComment.project_id == project_id, ReviewComment.page_slug.in_(slugs)
            )
        )
    for row in rows:
        await session.delete(row)


async def _persist_project_result(
    project_id: int | None,
    *,
    html: str | None = None,
    design_system: dict | None = None,
    qa_report: dict | None = None,
    site_plan: dict | None = None,
    pages: list[dict] | None = None,
    page_slug: str | None = None,
    replace_pages: bool = False,
) -> None:
    """Persist generation artefacts onto the project (best-effort)."""
    if not project_id:
        return
    try:
        async with async_session_factory() as session:
            project = await session.get(Project, project_id)
            if project is None:
                return
            if design_system is not None:
                existing = parse_json_dict(project.design_system)
                if not (existing and existing.get('locked')):
                    project.design_system = json.dumps(design_system, ensure_ascii=False)
            if qa_report is not None:
                project.qa_report = json.dumps(qa_report, ensure_ascii=False)
            if site_plan is not None:
                project.site_plan = json.dumps(site_plan, ensure_ascii=False)
            rows = (
                (
                    await session.execute(
                        select(ProjectPage)
                        .where(ProjectPage.project_id == project_id)
                        .order_by(ProjectPage.order.asc(), ProjectPage.id.asc())
                    )
                )
                .scalars()
                .all()
            )
            if pages:
                by_slug = {row.slug: row for row in rows}
                seen_slugs: set[str] = set()
                for index, page in enumerate(pages):
                    slug = str(page.get('slug') or f'page-{index + 1}')
                    if slug in seen_slugs:
                        continue
                    seen_slugs.add(slug)
                    row = by_slug.get(slug)
                    if row is None:
                        row = ProjectPage(
                            project_id=project_id,
                            slug=slug,
                            title=str(page.get('title') or slug),
                            html=str(page.get('html') or ''),
                            order=index,
                            is_home=index == 0,
                        )
                        session.add(row)
                    else:
                        row.title = str(page.get('title') or row.title)
                        row.html = str(page.get('html') or row.html or '')
                        row.order = index
                        row.is_home = index == 0
                if replace_pages:
                    stale = [row for row in rows if row.slug not in seen_slugs]
                    await _delete_pages_and_related(session, project_id, stale)
                if html is not None:
                    project.current_code = html
                else:
                    project.current_code = str(pages[0].get('html') or project.current_code or '')
            elif html is not None:
                if replace_pages and rows:
                    await _delete_pages_and_related(session, project_id, rows)
                    project.current_code = html
                elif page_slug:
                    if rows:
                        target = next((row for row in rows if row.slug == page_slug), None)
                        home = next((row for row in rows if row.is_home), rows[0])
                        if target is not None:
                            target.html = html
                            if target.is_home:
                                project.current_code = html
                            elif home is not None:
                                project.current_code = home.html or project.current_code
                        else:
                            logger.warning(
                                'Could not persist code: page %s not found on project %s',
                                page_slug,
                                project_id,
                            )
                    else:
                        project.current_code = html
                else:
                    project.current_code = html
                    home = next((row for row in rows if row.is_home), rows[0] if rows else None)
                    if home is not None:
                        home.html = html
            await session.commit()
    except Exception as exc:  # noqa: BLE001 — persistence is best-effort
        logger.warning('Could not persist project result: %s', exc)


def _cache_version_for(
    design_system: dict | None,
    structured: bool,
    plugins: Sequence[dict] = (),
    brief: dict | None = None,
) -> str:
    version = cache_version()
    if design_system:
        digest = hashlib.sha256(
            json.dumps(design_system, sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()[:12]
        version += f':ds-{digest}'
    if brief:
        digest = hashlib.sha256(
            json.dumps(brief, sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()[:12]
        version += f':brief-{digest}'
    if plugins:
        payload = json.dumps(
            [
                {'slug': plugin.get('slug'), 'manifest': plugin.get('manifest')}
                for plugin in plugins
            ],
            sort_keys=True,
            ensure_ascii=False,
        )
        digest = hashlib.sha256(payload.encode()).hexdigest()[:12]
        version += f':plugins-{digest}'
    if not structured:
        version += ':legacy'
    return version


async def _preserve_locked_complete(
    generator: AsyncGenerator[str],
    old_html: str,
    locked_sections: Sequence[str],
) -> AsyncGenerator[str]:
    """Restore locked sections inside the streamed complete event."""
    async for event in generator:
        payload = parse_sse_event(event)
        if payload is not None and payload.get('type') == 'complete':
            html = str(payload.get('content') or '')
            preserved = preserve_locked_sections(old_html, html, locked_sections)
            if preserved != html:
                yield f'data: {json.dumps({"type": "complete", "content": preserved}, ensure_ascii=False)}\n\n'
                continue
        yield event


async def _relay_events(
    generator: AsyncGenerator[str],
    request: Request,
    collected: dict,
    on_event: Callable[[dict], Awaitable[None]] | None = None,
) -> AsyncGenerator[bytes]:
    """Relay SSE events, recording key payloads for persistence/caching."""
    async for event in _stream_events(generator, request):
        payload = parse_sse_event(event)
        if payload is not None:
            event_type = payload.get('type')
            if event_type == 'complete':
                collected['html'] = payload.get('content', '')
            elif event_type == 'design_system':
                collected['design_system'] = parse_json_dict(payload.get('content'))
            elif event_type == 'qa':
                collected['qa'] = parse_json_dict(payload.get('content'))
            elif event_type == 'site_plan':
                collected['site_plan'] = parse_json_dict(payload.get('content'))
            elif event_type == 'site_complete':
                collected['site'] = parse_json_dict(payload.get('content'))
            if on_event is not None:
                await on_event(payload)
        line = event if event.endswith('\n') else event + '\n'
        yield line.encode()


# ── Generation endpoints ─────────────────────────────────────────────────────


@router.post('/generate')
async def api_generate(
    req: GenerateRequest,
    request: Request,
):
    """Generate a new design from a text prompt.

    Returns an SSE stream with events: analysis, design, spec, design_system,
    code, qa, complete (plus plan/repair when applicable).
    """
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))

    design_system = req.design_system or await _load_project_design_system(req.project_id)
    brief = req.brief or await _load_project_brief(req.project_id)
    structured = settings.structured_pipeline if req.structured is None else req.structured
    plugins = await get_enabled_plugins()
    version = _cache_version_for(design_system, structured, plugins, brief)
    moodboard_images = await _load_project_moodboard_images(req.project_id)
    images = list(req.images)
    for image in moodboard_images:
        if image not in images and len(images) < MAX_IMAGES:
            images.append(image)

    # Check cache — skipped entirely when images are present (data URLs are huge)
    if not images:
        cached_html = await cache.aget_cached(
            req.prompt, req.model, req.plan, req.preset or '', version
        )
        if cached_html is not None:
            ds = resolve_design_system(design_system, req.preset)
            auto_qa = settings.qa_enabled if req.auto_qa is None else req.auto_qa
            cached_qa = None
            if auto_qa:
                cached_qa = await run_qa(
                    cached_html,
                    design_system=ds,
                    use_browser=False,
                    use_vision=False,
                )
            await _persist_project_result(
                req.project_id,
                html=cached_html,
                design_system=ds,
                qa_report=cached_qa,
                replace_pages=True,
            )

            async def _cached() -> AsyncGenerator[bytes]:
                yield f'data: {json.dumps({"type": "analysis", "content": "load_from_cache"}, ensure_ascii=False)}\n\n'.encode()
                yield f'data: {json.dumps({"type": "design_system", "content": json.dumps(ds, ensure_ascii=False)}, ensure_ascii=False)}\n\n'.encode()
                if cached_qa is not None:
                    yield f'data: {json.dumps({"type": "qa", "content": json.dumps(cached_qa, ensure_ascii=False)}, ensure_ascii=False)}\n\n'.encode()
                yield f'data: {json.dumps({"type": "complete", "content": cached_html}, ensure_ascii=False)}\n\n'.encode()

            return _build_sse_response(_cached())

    async def _generate_sse() -> AsyncGenerator[bytes]:
        collected: dict = {}
        if structured:
            generator = generate_structured(
                req.prompt,
                model=req.model,
                plan=req.plan,
                images=images,
                session_id=req.session_id,
                preset=req.preset,
                design_system=design_system,
                auto_qa=req.auto_qa,
                use_browser=req.use_browser,
                use_vision=req.use_vision,
                plugins=plugins,
                brief=brief,
            )
        else:
            legacy_extra = design_system_prompt_block(design_system)
            brief_block = brief_prompt_block(brief)
            if brief_block:
                legacy_extra = f'{legacy_extra}\n\n{brief_block}'.strip()
            generator = generate(
                req.prompt,
                model=req.model,
                plan=req.plan,
                images=images,
                session_id=req.session_id,
                preset=req.preset,
                design_system=design_system,
                system_extra=legacy_extra,
                plugins=plugins,
            )
        async for chunk in _relay_events(generator, request, collected):
            yield chunk

        if collected.get('html') and not images:
            await cache.aset_cache(
                req.prompt,
                collected['html'],
                req.model,
                req.plan,
                req.preset or '',
                version=version,
            )
        await _persist_project_result(
            req.project_id,
            html=collected.get('html'),
            design_system=collected.get('design_system') or design_system,
            qa_report=collected.get('qa'),
            replace_pages=True,
        )

    return _build_sse_response(_generate_sse())


@router.post('/generate-site')
async def api_generate_site(req: SiteGenerateRequest, request: Request):
    """Generate a multi-page website sharing one design system and navigation."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))

    design_system = req.design_system or await _load_project_design_system(req.project_id)
    brief = req.brief or await _load_project_brief(req.project_id)
    plugins = await get_enabled_plugins()

    async def _site_sse() -> AsyncGenerator[bytes]:
        collected: dict = {}
        generator = generate_site_stream(
            req.prompt,
            model=req.model,
            preset=req.preset,
            design_system=design_system,
            session_id=req.session_id,
            auto_qa=req.auto_qa,
            plugins=plugins,
            brief=brief,
        )
        async def _persist_site_pages() -> None:
            site = collected.get('site') or {}
            pages = site.get('pages') if isinstance(site, dict) else None
            await _persist_project_result(
                req.project_id,
                design_system=collected.get('design_system') or design_system,
                qa_report=collected.get('qa'),
                site_plan=collected.get('site_plan')
                or (site.get('site_plan') if isinstance(site, dict) else None),
                pages=pages if isinstance(pages, list) else None,
                replace_pages=True,
            )

        async def _on_site_event(payload: dict) -> None:
            if payload.get('type') == 'site_complete':
                await _persist_site_pages()

        async for chunk in _relay_events(
            generator, request, collected, on_event=_on_site_event
        ):
            yield chunk
        site = collected.get('site') or {}
        pages = site.get('pages') if isinstance(site, dict) else None
        await _persist_project_result(
            req.project_id,
            html=collected.get('html'),
            design_system=collected.get('design_system') or design_system,
            qa_report=collected.get('qa'),
            site_plan=collected.get('site_plan')
            or (site.get('site_plan') if isinstance(site, dict) else None),
            pages=pages if isinstance(pages, list) else None,
            replace_pages=True,
        )

    return _build_sse_response(_site_sse())


async def _iterate_response(req: IterateRequest, request: Request) -> StreamingResponse:
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))

    design_system = req.design_system or await _load_project_design_system(req.project_id)
    brief = req.brief or await _load_project_brief(req.project_id)
    structured = settings.structured_pipeline if req.structured is None else req.structured
    plugins = await get_enabled_plugins()
    moodboard_images = await _load_project_moodboard_images(req.project_id)
    images = list(req.images)
    for image in moodboard_images:
        if image not in images and len(images) < MAX_IMAGES:
            images.append(image)
    history_dicts = [{'role': message.role, 'content': message.content} for message in req.history]
    locked_sections = await _load_project_locked_sections(req.project_id)
    if req.section_id and req.section_id in locked_sections:
        raise HTTPException(status_code=409, detail='Section is locked')

    async def _iterate_sse() -> AsyncGenerator[bytes]:
        collected: dict = {}
        if req.section_id:
            generator = regenerate_section_stream(
                req.current_code,
                req.section_id,
                req.message,
                model=req.model,
                preset=req.preset,
                design_system=design_system,
                session_id=req.session_id,
                plugins=plugins,
            )
        elif structured:
            generator = iterate_structured(
                build_system_prompt(plan=False, preset=req.preset),
                history_dicts,
                req.current_code,
                req.message,
                model=req.model,
                plan=req.plan,
                images=images,
                selected_element=req.selected_element,
                session_id=req.session_id,
                preset=req.preset,
                design_system=design_system,
                auto_qa=req.auto_qa,
                use_browser=req.use_browser,
                locked_sections=locked_sections,
                plugins=plugins,
                brief=brief,
            )
        else:
            legacy_extra = design_system_prompt_block(design_system)
            brief_block = brief_prompt_block(brief)
            if brief_block:
                legacy_extra = f'{legacy_extra}\n\n{brief_block}'.strip()
            generator = iterate_stream(
                build_system_prompt(plan=req.plan, preset=req.preset),
                history_dicts,
                req.current_code,
                req.message,
                model=req.model,
                plan=req.plan,
                images=images,
                selected_element=req.selected_element,
                session_id=req.session_id,
                system_extra=legacy_extra,
                plugins=plugins,
            )
            if locked_sections and not req.section_id:
                generator = _preserve_locked_complete(
                    generator, req.current_code, locked_sections
                )
        async for chunk in _relay_events(generator, request, collected):
            yield chunk
        html = collected.get('html')
        if html and locked_sections and not req.section_id:
            html = preserve_locked_sections(req.current_code, html, locked_sections)
        await _persist_project_result(
            req.project_id,
            html=html,
            design_system=collected.get('design_system') or design_system,
            qa_report=collected.get('qa'),
            page_slug=req.page_slug,
        )

    return _build_sse_response(_iterate_sse())


@router.post('/iterate')
async def api_iterate(req: IterateRequest, request: Request):
    """Iterate on an existing design (or regenerate a single section)."""
    return await _iterate_response(req, request)


@router.post('/sections/regenerate')
async def api_regenerate_section(req: SectionRegenerateRequest, request: Request):
    """Regenerate one section and splice it back into the page."""
    iterate_req = IterateRequest(
        session_id=req.session_id,
        message=req.instruction,
        current_code=req.code,
        model=req.model,
        preset=req.preset,
        section_id=req.section_id,
        design_system=req.design_system,
        project_id=req.project_id,
        page_slug=req.page_slug,
    )
    return await _iterate_response(iterate_req, request)


@router.post('/sections/variants')
async def api_section_variants(req: SectionVariantsRequest, request: Request):
    """Generate 2-3 alternative versions of one section."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    design_system = req.design_system or await _load_project_design_system(req.project_id)
    brief = req.brief or await _load_project_brief(req.project_id)
    plugins = await get_enabled_plugins()
    try:
        variants = await generate_section_variants(
            req.code,
            req.section_id,
            req.instruction or 'Improve this section',
            count=req.count,
            model=req.model,
            preset=req.preset,
            design_system=design_system,
            session_id=req.session_id,
            plugins=plugins,
            brief=brief,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    if not variants['variants']:
        raise HTTPException(status_code=502, detail='Could not generate section variants')
    return variants


@router.post('/sections/library')
async def api_section_library(
    req: SectionLibraryRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """List built-in and project custom section templates."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    templates = list_section_templates(req.design_system)
    if req.project_id:
        rows = (
            (
                await db.execute(
                    select(CustomSection)
                    .where(CustomSection.project_id == req.project_id)
                    .order_by(CustomSection.id.desc())
                )
            )
            .scalars()
            .all()
        )
        templates.extend(
            {
                'id': f'custom-{row.id}',
                'name': row.name,
                'description': row.description,
                'category': row.category,
                'html': row.html,
                'custom': True,
            }
            for row in rows
        )
    return {'templates': templates}


@router.post('/sections/insert')
async def api_section_insert(
    req: SectionInsertRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Insert a built-in or custom section template into the page."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    try:
        if req.template_id.startswith('custom-'):
            if not req.project_id:
                raise ValueError('project_id is required for custom sections')
            try:
                section_id = int(req.template_id.split('-', 1)[1])
            except ValueError:
                raise ValueError('Unknown section template') from None
            section = await db.get(CustomSection, section_id)
            if section is None or section.project_id != req.project_id:
                raise HTTPException(status_code=404, detail='Section not found')
            code = insert_section_html(
                req.code,
                section.html,
                req.template_id,
                after_section_id=req.after_section_id,
            )
        else:
            code = insert_section_template(
                req.code,
                req.template_id,
                after_section_id=req.after_section_id,
                design_system=req.design_system,
            )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    return {'code': code, 'template_id': req.template_id}


@router.post('/patch')
async def api_patch(req: PatchRequest, request: Request):
    """Apply deterministic element edits (text, attributes, inline styles)."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    try:
        patched = patch_element(req.code, req.selector, req.changes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    return {'code': patched}


@router.post('/content/extract')
async def api_content_extract(req: ContentExtractRequest, request: Request):
    """List editable copy elements with stable selectors."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    return {'items': extract_content(req.code)}


@router.post('/content/audit')
async def api_content_audit(req: ContentExtractRequest, request: Request):
    """Return deterministic copy/accessibility issues for the content panel."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    return {'issues': audit_content(req.code)}


@router.post('/content/apply')
async def api_content_apply(req: ContentApplyRequest, request: Request):
    """Apply copy edits by selector and return the updated page."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    code, updated = apply_content(req.code, [edit.model_dump() for edit in req.edits])
    return {'code': code, 'updated': updated}


@router.post('/diff')
async def api_diff(req: DiffRequest, request: Request):
    """Compare two pages section by section (semantic diff)."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    return semantic_diff(req.old_code, req.new_code)


@router.post('/qa')
async def api_qa(req: QaRequest, request: Request):
    """Run automated design QA on a page and return the report."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    report = await run_qa(
        req.code,
        design_system=req.design_system,
        model=req.model,
        use_browser=req.use_browser,
        use_vision=req.use_vision,
        screenshots=req.screenshots,
    )
    return report


@router.post('/design-system/extract')
async def api_extract_design_system(req: DesignSystemExtractRequest, request: Request):
    """Extract a design system from a URL or an HTML document."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    if req.url:
        try:
            extracted = await extract_from_url(req.url)
        except UrlExtractionError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        return {'design_system': extracted['design_system'], 'meta': extracted['meta']}
    if req.code:
        return {
            'design_system': extract_from_html(
                req.code, name=req.name or 'Extracted', source='code'
            ),
            'meta': {},
        }
    raise HTTPException(status_code=422, detail='Provide url or code')


@router.post('/sections/reorder')
async def api_reorder_sections(req: SectionReorderRequest, request: Request):
    """Reorder top-level sections deterministically."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    try:
        return {'code': reorder_sections(req.code, req.order)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@router.post('/sections/transfer')
async def api_transfer_section(req: SectionTransferRequest, request: Request):
    """Copy a section from one version into another."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    try:
        return {
            'code': transfer_section(
                req.source_code, req.target_code, req.section_id, req.target_index
            )
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@router.post('/qa/autofix')
async def api_qa_autofix(req: AutoFixRequest, request: Request):
    """Apply deterministic accessibility and security fixes to a page."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    code, fixes = auto_fix_html(req.code)
    return {'code': code, 'fixes': fixes}


@router.post('/projects/{project_id}/save-as-preset')
async def api_save_project_as_preset(
    project_id: int,
    req: PresetFromProjectRequest,
    request: Request,
):
    """Save a project's design system as a reusable custom style preset."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    async with async_session_factory() as session:
        project = await session.get(Project, project_id)
        if project is None:
            raise HTTPException(status_code=404, detail='Project not found')
        raw_ds = parse_json_dict(project.design_system)
    if not raw_ds:
        raise HTTPException(status_code=400, detail='Project has no design system')
    ds = normalize_design_system(raw_ds)
    colors = ds['tokens']['colors']
    fonts = ds['tokens']['fonts']
    fragment = (
        f'Use the saved brand palette: background {colors.get("background")}, '
        f'surface {colors.get("surface")}, text {colors.get("text")}, '
        f'primary {colors.get("primary")}, accent {colors.get("accent")}, '
        f"border {colors.get('border')}. Typography: display '{fonts.get('display')}', "
        f"body '{fonts.get('body')}'. Radii: {', '.join(ds['tokens']['radii'][:4])}. "
        'Keep this palette, typography and spacing rhythm consistent across the page.'
    )
    swatch = [
        colors.get('primary', DEFAULT_DESIGN_COLORS['primary']),
        colors.get('background', DEFAULT_DESIGN_COLORS['background']),
        colors.get('text', DEFAULT_DESIGN_COLORS['text']),
    ]
    return await create_custom_preset(
        req.name, req.description or f'Saved from {ds["name"]}', swatch, fragment
    )


@router.post('/import/url')
async def api_import_url(req: ImportUrlRequest, request: Request):
    """Fetch a URL and return a redesign brief plus its extracted design system."""
    rate_key, limit = _get_rate_limit_key(request)
    result = rate_limiter.check(rate_key, limit)
    if not result.allowed:
        return _rate_limit_error(int(result.reset_time))
    try:
        return await import_from_url(req.url)
    except UrlExtractionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
