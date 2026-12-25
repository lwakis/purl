"""Site structure, quality gate and generated static site files."""

from __future__ import annotations

import io
import zipfile

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import ProjectPage, get_db
from app.models import (
    PageReorderRequest,
    PageSectionSyncRequest,
    PageSectionTransferRequest,
    QualityGateEvaluateRequest,
    QualityGateUpdate,
    SiteStructureUpdate,
)
from app.routers.projects import (
    _dumps,
    _get_project_or_404,
    _loads,
    _loads_list,
    _page_to_dict,
)
from app.services.plugin_service import apply_plugins_to_html, get_enabled_plugins
from app.services.qa_service import evaluate_quality_gate, normalize_quality_gate, run_qa
from app.services.section_service import transfer_section
from app.services.site_service import (
    build_site_files,
    normalize_redirects,
    site_structure_payload,
)

router = APIRouter(prefix='/api/projects', tags=['site'])

_ZIP_DATE_TIME = (2026, 1, 1, 0, 0, 0)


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


def _project_gate(project) -> dict:
    return normalize_quality_gate(_loads(project.quality_gate))


@router.get('/{project_id}/quality-gate')
async def get_quality_gate(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    project = await _get_project_or_404(db, project_id)
    return {'quality_gate': _project_gate(project)}


@router.put('/{project_id}/quality-gate')
async def update_quality_gate(
    project_id: int,
    req: QualityGateUpdate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    project = await _get_project_or_404(db, project_id)
    normalized = normalize_quality_gate(req.model_dump())
    project.quality_gate = _dumps(normalized)
    await db.flush()
    return {'quality_gate': normalized}


@router.post('/{project_id}/quality-gate/evaluate')
async def evaluate_project_quality_gate(
    project_id: int,
    req: QualityGateEvaluateRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    project = await _get_project_or_404(db, project_id)
    code = req.code
    if code is None:
        pages = await _load_pages(db, project_id)
        home = next((page for page in pages if page.is_home), pages[0] if pages else None)
        code = (home.html if home is not None else '') or project.current_code or ''
    if not code.strip():
        raise HTTPException(status_code=400, detail='Nothing to evaluate yet')
    report = await run_qa(
        code,
        design_system=_loads(project.design_system),
        use_browser=req.use_browser,
        use_vision=False,
    )
    evaluation = evaluate_quality_gate(report, _project_gate(project))
    return {'quality_gate': evaluation, 'report': report}


@router.get('/{project_id}/site-structure')
async def get_site_structure(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    project = await _get_project_or_404(db, project_id)
    pages = await _load_pages(db, project_id)
    return site_structure_payload(
        [_page_to_dict(page) for page in pages],
        redirects=normalize_redirects(_loads_list(project.redirects)),
        locked_sections=[str(item) for item in _loads_list(project.locked_sections)],
        quality_gate=_project_gate(project),
    )


@router.put('/{project_id}/site-structure')
async def update_site_structure(
    project_id: int,
    req: SiteStructureUpdate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    project = await _get_project_or_404(db, project_id)
    pages = await _load_pages(db, project_id)
    if req.redirects is not None:
        project.redirects = _dumps(normalize_redirects(req.redirects))
    if req.page_order is not None:
        by_slug = {page.slug: page for page in pages}
        for index, slug in enumerate(req.page_order):
            page = by_slug.get(slug)
            if page is not None:
                page.order = index
    if req.home_slug is not None:
        for page in pages:
            page.is_home = page.slug == req.home_slug
    await db.flush()
    pages = await _load_pages(db, project_id)
    return site_structure_payload(
        [_page_to_dict(page) for page in pages],
        redirects=normalize_redirects(_loads_list(project.redirects)),
        locked_sections=[str(item) for item in _loads_list(project.locked_sections)],
        quality_gate=_project_gate(project),
    )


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


def _sync_home_code(project, pages: list[ProjectPage]) -> None:
    home = next((page for page in pages if page.is_home), pages[0] if pages else None)
    if home is not None and home.html:
        project.current_code = home.html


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


def _site_files_for(project, pages: list[ProjectPage]) -> dict[str, str]:
    return build_site_files(
        [_page_to_dict(page) for page in pages],
        title=project.name,
        design_system=_loads(project.design_system),
        redirects=normalize_redirects(_loads_list(project.redirects)),
        current_code=project.current_code or '',
    )


@router.get('/{project_id}/site-files')
async def get_site_files(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    project = await _get_project_or_404(db, project_id)
    pages = await _load_pages(db, project_id)
    return {'files': _site_files_for(project, pages)}


@router.get('/{project_id}/site-files.zip')
async def download_site_files(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    project = await _get_project_or_404(db, project_id)
    pages = await _load_pages(db, project_id)
    files = _site_files_for(project, pages)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            info = zipfile.ZipInfo(name, date_time=_ZIP_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content)
    return Response(
        content=buffer.getvalue(),
        media_type='application/zip',
        headers={'Content-Disposition': f'attachment; filename="site-{project.id}.zip"'},
    )
