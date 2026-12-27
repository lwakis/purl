"""Multi-page editing and plugin application endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import ProjectPage, get_db
from app.models import (
    PageReorderRequest,
    PageSectionSyncRequest,
    PageSectionTransferRequest,
)
from app.routers.projects import _get_project_or_404, _page_to_dict
from app.services.plugin_service import apply_plugins_to_html, get_enabled_plugins
from app.services.section_service import transfer_section

router = APIRouter(prefix='/api/projects', tags=['pages'])


async def _load_pages(db: AsyncSession, project_id: int) -> list[ProjectPage]:
    return (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project_id)
                .order_by(ProjectPage.order.asc(), ProjectPage.id.asc())
            )
        )
        .scalars()
        .all()
    )


def _sync_home_code(project, pages: list[ProjectPage]) -> None:
    home = next((page for page in pages if page.is_home), pages[0] if pages else None)
    if home is not None and home.html:
        project.current_code = home.html


@router.post('/{project_id}/pages/reorder')
async def reorder_pages(
    project_id: int,
    req: PageReorderRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    pages = await _load_pages(db, project_id)
    by_slug = {page.slug: page for page in pages}
    for index, slug in enumerate(req.slugs):
        page = by_slug.get(slug)
        if page is not None:
            page.order = index
    await db.flush()
    pages = await _load_pages(db, project_id)
    return [_page_to_dict(page) for page in pages]


@router.post('/{project_id}/pages/transfer-section')
async def transfer_page_section(
    project_id: int,
    req: PageSectionTransferRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Copy a section from one page into another page of the same site."""
    project = await _get_project_or_404(db, project_id)
    if req.source_slug == req.target_slug:
        raise HTTPException(status_code=400, detail='Choose a different target page')
    pages = await _load_pages(db, project_id)
    by_slug = {page.slug: page for page in pages}
    source = by_slug.get(req.source_slug)
    target = by_slug.get(req.target_slug)
    if source is None or target is None:
        raise HTTPException(status_code=404, detail='Page not found')
    if not (source.html or '').strip() or not (target.html or '').strip():
        raise HTTPException(status_code=400, detail='Both pages need HTML content')
    try:
        target.html = transfer_section(
            source.html or '', target.html or '', req.section_id, req.target_index
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    await db.flush()
    _sync_home_code(project, pages)
    await db.flush()
    return {
        'pages': [_page_to_dict(page) for page in pages],
        'target_slug': target.slug,
    }


@router.post('/{project_id}/pages/sync-section')
async def sync_page_section(
    project_id: int,
    req: PageSectionSyncRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Copy a section (for example a shared header or footer) to every page."""
    project = await _get_project_or_404(db, project_id)
    pages = await _load_pages(db, project_id)
    by_slug = {page.slug: page for page in pages}
    source = by_slug.get(req.source_slug)
    if source is None:
        raise HTTPException(status_code=404, detail='Page not found')
    if not (source.html or '').strip():
        raise HTTPException(status_code=400, detail='Source page has no HTML content')
    targets = pages
    if req.target_slugs is not None:
        wanted = set(req.target_slugs)
        targets = [page for page in pages if page.slug in wanted]
    updated: list[str] = []
    for page in targets:
        if page.slug == source.slug or not (page.html or '').strip():
            continue
        try:
            page.html = transfer_section(source.html or '', page.html or '', req.section_id)
        except ValueError:
            continue
        updated.append(page.slug)
    await db.flush()
    _sync_home_code(project, pages)
    await db.flush()
    return {
        'pages': [_page_to_dict(page) for page in pages],
        'updated': updated,
    }


@router.post('/{project_id}/plugins/apply')
async def apply_project_plugins(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Apply the currently enabled plugins to every page of a project."""
    project = await _get_project_or_404(db, project_id)
    plugins = await get_enabled_plugins()
    pages = await _load_pages(db, project_id)
    if pages:
        for page in pages:
            if page.html:
                page.html = apply_plugins_to_html(page.html, plugins, prompt=project.prompt or '')
        await db.flush()
        _sync_home_code(project, pages)
        await db.flush()
        return {
            'pages': [_page_to_dict(page) for page in pages],
            'applied': [plugin['slug'] for plugin in plugins],
            'current_code': project.current_code,
        }
    code = project.current_code or ''
    if code:
        project.current_code = apply_plugins_to_html(code, plugins, prompt=project.prompt or '')
        await db.flush()
    return {
        'pages': [],
        'applied': [plugin['slug'] for plugin in plugins],
        'current_code': project.current_code,
    }
