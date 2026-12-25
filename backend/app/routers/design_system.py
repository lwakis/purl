"""Project design-system endpoints: read, update, extract and export."""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import ProjectPage, get_db
from app.models import DesignSystemExtractRequest, DesignSystemUpdate
from app.routers.projects import _dumps, _get_project_or_404, _loads, _page_to_dict
from app.services.design_system_service import (
    UrlExtractionError,
    apply_design_system_to_html,
    design_system_markdown,
    extract_from_html,
    extract_from_url,
    figma_variables,
    normalize_design_system,
    shadcn_css,
    tailwind_config,
)

router = APIRouter(prefix='/api/projects', tags=['design-system'])


@router.get('/{project_id}/design-system')
async def get_design_system(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Return the project's design system (or null)."""
    project = await _get_project_or_404(db, project_id)
    return {'design_system': _loads(project.design_system)}


@router.put('/{project_id}/design-system')
async def update_design_system(
    project_id: int,
    req: DesignSystemUpdate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Replace the project's design system with normalized tokens."""
    project = await _get_project_or_404(db, project_id)
    normalized = normalize_design_system(req.design_system, preset_id=project.preset)
    project.design_system = _dumps(normalized)
    await db.flush()
    await db.refresh(project)
    return {'design_system': normalized}


@router.post('/{project_id}/design-system/apply')
async def apply_project_design_system(
    project_id: int,
    req: DesignSystemUpdate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Apply tokens and brand kit to every page and the project's current code."""
    project = await _get_project_or_404(db, project_id)
    previous = _loads(project.design_system)
    normalized = normalize_design_system(req.design_system, preset_id=project.preset)
    project.design_system = _dumps(normalized)
    pages = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project_id)
                .order_by(ProjectPage.order.asc())
            )
        )
        .scalars()
        .all()
    )
    for page in pages:
        if page.html:
            page.html = apply_design_system_to_html(page.html, normalized, previous=previous)
    if project.current_code:
        project.current_code = apply_design_system_to_html(
            project.current_code, normalized, previous=previous
        )
    await db.flush()
    await db.refresh(project)
    return {
        'design_system': normalized,
        'pages': [_page_to_dict(page) for page in pages],
        'current_code': project.current_code,
    }


@router.post('/{project_id}/design-system/extract')
async def extract_project_design_system(
    project_id: int,
    req: DesignSystemExtractRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Extract tokens from a URL or HTML and save them on the project."""
    project = await _get_project_or_404(db, project_id)
    if req.url:
        try:
            extracted = await extract_from_url(req.url)
        except UrlExtractionError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        design_system = extracted['design_system']
        meta = extracted['meta']
    elif req.code:
        design_system = extract_from_html(req.code, name=req.name or project.name, source='code')
        meta = {}
    else:
        raise HTTPException(status_code=422, detail='Provide url or code')
    project.design_system = _dumps(design_system)
    await db.flush()
    await db.refresh(project)
    return {'design_system': design_system, 'meta': meta}


@router.get('/{project_id}/design-system/export')
async def export_design_system(
    project_id: int,
    format: str = Query('design-md'),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Export the design system as DESIGN.md, tokens, Tailwind, Figma or shadcn."""
    project = await _get_project_or_404(db, project_id)
    design_system = _loads(project.design_system)
    if not design_system:
        raise HTTPException(status_code=404, detail='Project has no design system')
    design_system = normalize_design_system(design_system, preset_id=project.preset)
    key = format.lower()
    if key in ('design-md', 'md', 'design_md'):
        return Response(
            content=design_system_markdown(design_system),
            media_type='text/markdown; charset=utf-8',
            headers={'Content-Disposition': 'attachment; filename="DESIGN.md"'},
        )
    if key in ('tokens', 'tokens-json', 'json'):
        return Response(
            content=json.dumps(design_system['tokens'], indent=2, ensure_ascii=False),
            media_type='application/json',
            headers={'Content-Disposition': 'attachment; filename="tokens.json"'},
        )
    if key == 'tailwind':
        return Response(
            content=tailwind_config(design_system),
            media_type='text/javascript; charset=utf-8',
            headers={'Content-Disposition': 'attachment; filename="tailwind.config.js"'},
        )
    if key == 'figma':
        return Response(
            content=json.dumps(figma_variables(design_system), indent=2, ensure_ascii=False),
            media_type='application/json',
            headers={'Content-Disposition': 'attachment; filename="figma-variables.json"'},
        )
    if key == 'shadcn':
        return Response(
            content=shadcn_css(design_system),
            media_type='text/css; charset=utf-8',
            headers={'Content-Disposition': 'attachment; filename="shadcn-theme.css"'},
        )
    raise HTTPException(status_code=400, detail=f'Unsupported format: {format}')
