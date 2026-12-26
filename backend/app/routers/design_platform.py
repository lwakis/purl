"""Design-platform endpoints: variants, review comments and asset library."""

from __future__ import annotations

import json
import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import (
    Asset,
    CustomSection,
    Project,
    ReviewComment,
    async_session_factory,
    get_db,
)
from app.models import (
    AssetCreate,
    CustomSectionCreate,
    ReviewCommentCreate,
    ReviewCommentUpdate,
    VariantRequest,
)
from app.services.pipeline_service import generate_structured
from app.services.plugin_service import get_enabled_plugins
from app.services.rate_limiter import rate_limiter
from app.utils import client_ip_from_request

logger = logging.getLogger(__name__)

router = APIRouter(prefix='/api', tags=['design-platform'])


def _safe_json(value: str | None) -> dict | None:
    if not value:
        return None
    try:
        parsed = json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return None
    return parsed if isinstance(parsed, dict) else None


async def _project_design_system(project_id: int | None) -> dict | None:
    if not project_id:
        return None
    try:
        async with async_session_factory() as session:
            project = await session.get(Project, project_id)
            if project is not None and project.design_system:
                return _safe_json(project.design_system)
    except Exception as exc:  # noqa: BLE001 — best-effort context
        logger.warning('Could not load project design system: %s', exc)
    return None


async def _get_project_or_404(db: AsyncSession, project_id: int) -> Project:
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail='Project not found')
    return project


def _comment_to_dict(comment: ReviewComment) -> dict:
    return {
        'id': comment.id,
        'project_id': comment.project_id,
        'page_slug': comment.page_slug,
        'version_id': comment.version_id,
        'x': comment.x,
        'y': comment.y,
        'selector': comment.selector,
        'text': comment.text,
        'author': comment.author,
        'status': comment.status,
        'severity': comment.severity or 'medium',
        'category': comment.category or 'general',
        'created_at': comment.created_at,
        'updated_at': comment.updated_at,
    }


def _asset_to_dict(asset: Asset) -> dict:
    return {
        'id': asset.id,
        'project_id': asset.project_id,
        'name': asset.name,
        'mime': asset.mime,
        'data_url': asset.data_url,
        'width': asset.width,
        'height': asset.height,
        'note': asset.note,
        'kind': asset.kind or 'asset',
        'created_at': asset.created_at,
    }


# ── Design variants ──────────────────────────────────────────────────────────


@router.post('/variants')
async def api_variants(req: VariantRequest, request: Request):
    """Generate 2-4 distinct design directions for one brief.

    Each direction runs the structured pipeline with a different composition
    and palette. Mock mode rotates through the handcrafted presets; real
    providers receive an explicit variant directive.
    """
    rate_key = client_ip_from_request(request)
    result = rate_limiter.check(rate_key, settings.rate_limit_per_hour)
    if not result.allowed:
        raise HTTPException(
            status_code=429,
            detail='Rate limit exceeded. Try again later.',
            headers={'Retry-After': str(int(result.reset_time))},
        )

    design_system = req.design_system or await _project_design_system(req.project_id)
    plugins = await get_enabled_plugins()
    variants: list[dict] = []
    for index in range(req.count):
        html = ''
        qa: dict | None = None
        ds: dict | None = None
        spec: dict | None = None
        async for event in generate_structured(
            req.prompt,
            model=req.model,
            preset=req.preset,
            design_system=design_system,
            session_id=req.session_id,
            auto_qa=True,
            use_browser=False,
            use_vision=False,
            skip_status=True,
            plugins=plugins,
            variant=index,
            brief=req.brief,
        ):
            if not event.startswith('data: '):
                continue
            try:
                payload = json.loads(event[6:])
            except (json.JSONDecodeError, IndexError):
                continue
            if not isinstance(payload, dict):
                continue
            event_type = payload.get('type')
            if event_type == 'complete':
                html = str(payload.get('content') or '')
            elif event_type == 'qa':
                qa = _safe_json(payload.get('content'))
            elif event_type == 'design_system':
                ds = _safe_json(payload.get('content'))
            elif event_type == 'spec':
                spec = _safe_json(payload.get('content'))
        if not html:
            continue
        variants.append(
            {
                'id': f'variant-{index + 1}',
                'index': index,
                'html': html,
                'qa': qa,
                'design': (qa or {}).get('design'),
                'design_system': ds,
                'spec': spec,
            }
        )
    if not variants:
        raise HTTPException(status_code=502, detail='Could not generate design variants')
    return {'variants': variants}


# ── Review comments ──────────────────────────────────────────────────────────


@router.get('/projects/{project_id}/comments')
async def list_comments(
    project_id: int,
    page_slug: str | None = Query(None),
    status: str | None = Query(None),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    stmt = select(ReviewComment).where(ReviewComment.project_id == project_id)
    if page_slug is not None:
        stmt = stmt.where(ReviewComment.page_slug == page_slug)
    if status:
        stmt = stmt.where(ReviewComment.status == status)
    rows = (await db.execute(stmt.order_by(ReviewComment.created_at.asc()))).scalars().all()
    return {'comments': [_comment_to_dict(row) for row in rows]}


@router.post('/projects/{project_id}/comments', status_code=201)
async def create_comment(
    project_id: int,
    req: ReviewCommentCreate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    comment = ReviewComment(
        project_id=project_id,
        page_slug=req.page_slug,
        version_id=req.version_id,
        x=req.x,
        y=req.y,
        selector=req.selector,
        text=req.text,
        author=req.author,
        status='open',
        severity=req.severity,
        category=req.category.strip()[:32] or 'general',
    )
    db.add(comment)
    await db.flush()
    await db.refresh(comment)
    return _comment_to_dict(comment)


@router.put('/projects/{project_id}/comments/{comment_id}')
async def update_comment(
    project_id: int,
    comment_id: int,
    req: ReviewCommentUpdate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    comment = await db.get(ReviewComment, comment_id)
    if comment is None or comment.project_id != project_id:
        raise HTTPException(status_code=404, detail='Comment not found')
    if req.text is not None:
        comment.text = req.text
    if req.status is not None:
        comment.status = req.status
    if req.severity is not None:
        comment.severity = req.severity
    if req.category is not None:
        comment.category = req.category.strip()[:32] or 'general'
    await db.flush()
    await db.refresh(comment)
    return _comment_to_dict(comment)


@router.delete('/projects/{project_id}/comments/{comment_id}', status_code=204)
async def delete_comment(
    project_id: int,
    comment_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    comment = await db.get(ReviewComment, comment_id)
    if comment is None or comment.project_id != project_id:
        raise HTTPException(status_code=404, detail='Comment not found')
    await db.delete(comment)
    await db.flush()
    return Response(status_code=204)


# ── Custom section library ───────────────────────────────────────────────────


def _custom_section_to_dict(section: CustomSection) -> dict:
    return {
        'id': section.id,
        'project_id': section.project_id,
        'name': section.name,
        'description': section.description,
        'category': section.category,
        'html': section.html,
        'created_at': section.created_at,
    }


@router.get('/projects/{project_id}/sections')
async def list_custom_sections(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    rows = (
        (
            await db.execute(
                select(CustomSection)
                .where(CustomSection.project_id == project_id)
                .order_by(CustomSection.id.desc())
            )
        )
        .scalars()
        .all()
    )
    return {'sections': [_custom_section_to_dict(row) for row in rows]}


@router.post('/projects/{project_id}/sections', status_code=201)
async def create_custom_section(
    project_id: int,
    req: CustomSectionCreate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    count = len(
        (await db.execute(select(CustomSection.id).where(CustomSection.project_id == project_id)))
        .scalars()
        .all()
    )
    if count >= 100:
        raise HTTPException(status_code=422, detail='Section library is full (max 100 sections)')
    section = CustomSection(
        project_id=project_id,
        name=req.name.strip()[:120],
        description=req.description.strip()[:300],
        category=req.category.strip()[:32] or 'custom',
        html=req.html,
    )
    db.add(section)
    await db.flush()
    await db.refresh(section)
    return _custom_section_to_dict(section)


@router.delete('/projects/{project_id}/sections/{section_id}', status_code=204)
async def delete_custom_section(
    project_id: int,
    section_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    section = await db.get(CustomSection, section_id)
    if section is None or section.project_id != project_id:
        raise HTTPException(status_code=404, detail='Section not found')
    await db.delete(section)
    await db.flush()
    return Response(status_code=204)


# ── Asset library ────────────────────────────────────────────────────────────


@router.get('/projects/{project_id}/assets')
async def list_assets(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    rows = (
        (
            await db.execute(
                select(Asset).where(Asset.project_id == project_id).order_by(Asset.id.desc())
            )
        )
        .scalars()
        .all()
    )
    return {'assets': [_asset_to_dict(row) for row in rows]}


@router.post('/projects/{project_id}/assets', status_code=201)
async def create_asset(
    project_id: int,
    req: AssetCreate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    count = len(
        (await db.execute(select(Asset.id).where(Asset.project_id == project_id))).scalars().all()
    )
    if count >= 100:
        raise HTTPException(status_code=422, detail='Asset library is full (max 100 assets)')
    asset = Asset(
        project_id=project_id,
        name=req.name,
        mime=req.mime,
        data_url=req.data_url,
        width=req.width,
        height=req.height,
        note=(req.note or '').strip() or None,
        kind=req.kind,
    )
    db.add(asset)
    await db.flush()
    await db.refresh(asset)
    return _asset_to_dict(asset)


@router.delete('/projects/{project_id}/assets/{asset_id}', status_code=204)
async def delete_asset(
    project_id: int,
    asset_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    asset = await db.get(Asset, asset_id)
    if asset is None or asset.project_id != project_id:
        raise HTTPException(status_code=404, detail='Asset not found')
    await db.delete(asset)
    await db.flush()
    return Response(status_code=204)
