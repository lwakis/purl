"""Project design-system endpoints: read, update, extract and export."""

from __future__ import annotations

import io
import json
import zipfile

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Asset, ProjectPage, ReviewComment, get_db
from app.models import (
    DesignSystemCssImportRequest,
    DesignSystemExtractRequest,
    DesignSystemImportRequest,
    DesignSystemUpdate,
)
from app.routers.projects import _dumps, _get_project_or_404, _page_to_dict
from app.services.design_system_service import (
    UrlExtractionError,
    apply_design_system_to_html,
    design_system_markdown,
    extract_from_html,
    extract_from_url,
    figma_frames,
    figma_variables,
    import_design_system_css,
    import_figma_variables,
    normalize_design_system,
    shadcn_css,
    tailwind_config,
)
from app.services.section_service import split_sections
from app.utils import parse_json_dict

router = APIRouter(prefix='/api/projects', tags=['design-system'])


@router.get('/{project_id}/design-system')
async def get_design_system(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Return the project's design system (or null)."""
    project = await _get_project_or_404(db, project_id)
    return {'design_system': parse_json_dict(project.design_system)}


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
    previous = parse_json_dict(project.design_system)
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


@router.post('/{project_id}/design-system/import')
async def import_project_design_system(
    project_id: int,
    req: DesignSystemImportRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Import Figma Variables / Tokens Studio JSON into the project design system."""
    project = await _get_project_or_404(db, project_id)
    try:
        imported = import_figma_variables(req.payload, base=parse_json_dict(project.design_system))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    project.design_system = _dumps(imported)
    await db.flush()
    await db.refresh(project)
    return {'design_system': imported}


@router.post('/{project_id}/design-system/import-css')
async def import_project_design_system_css(
    project_id: int,
    req: DesignSystemCssImportRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Import shadcn/ui CSS variables or a Tailwind config into the design system."""
    project = await _get_project_or_404(db, project_id)
    try:
        imported = import_design_system_css(req.css, base=parse_json_dict(project.design_system))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    project.design_system = _dumps(imported)
    await db.flush()
    await db.refresh(project)
    return {'design_system': imported}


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


def _handoff_markdown(
    project,
    design_system: dict,
    pages: list[ProjectPage],
    comments: list[ReviewComment],
    assets: list[Asset],
) -> str:
    tokens = design_system.get('tokens') or {}
    colors = tokens.get('colors') or {}
    fonts = tokens.get('fonts') or {}
    lines = [
        f'# {project.name} — Design Handoff',
        '',
        f'- Prompt: {project.prompt or "—"}',
        f'- Preset: {project.preset or "auto"}',
        f'- Design system: {design_system.get("name") or "Brand"}',
        '',
        '## Colors',
        '',
        '| Token | Value |',
        '|---|---|',
    ]
    for key, value in colors.items():
        lines.append(f'| {key} | {value} |')
    lines += [
        '',
        '## Typography',
        '',
        f'- Display: {fonts.get("display") or "—"}',
        f'- Body: {fonts.get("body") or "—"}',
        '',
        '## Spacing',
        '',
        ', '.join(str(item) for item in (tokens.get('spacing') or [])) or '—',
        '',
        '## Radii',
        '',
        ', '.join(str(item) for item in (tokens.get('radii') or [])) or '—',
        '',
        '## Components',
        '',
        '\n'.join(f'- {item}' for item in (design_system.get('components') or [])) or '—',
        '',
        '## Pages',
        '',
    ]
    for page in pages:
        sections = split_sections(page.html or '')
        lines.append(f'### {page.title} (`/{page.slug}`)')
        if sections:
            for section in sections:
                lines.append(f'- `{section["id"]}` — {section["title"]}')
        else:
            lines.append('- (no sections)')
        lines.append('')
    if comments:
        lines += ['## Review comments', '']
        for comment in comments:
            lines.append(
                f'- [{comment.status}/{comment.severity or "medium"}/'
                f'{comment.category or "general"}] ({comment.x:.0f}%, {comment.y:.0f}%) '
                f'{comment.author}: {comment.text}'
            )
        lines.append('')
    if assets:
        lines += ['## Assets', '']
        for asset in assets:
            size = f' ({asset.width}×{asset.height})' if asset.width and asset.height else ''
            kind = ' [reference]' if (asset.kind or 'asset') == 'reference' else ''
            note = f' — {asset.note}' if asset.note else ''
            lines.append(f'- {asset.name}{size} — {asset.mime}{kind}{note}')
        lines.append('')
    if design_system.get('notes'):
        lines += ['## Notes', '', str(design_system['notes']), '']
    return '\n'.join(lines).strip() + '\n'


def _handoff_zip(
    project,
    design_system: dict,
    pages: list[ProjectPage],
    comments: list[ReviewComment],
    assets: list[Asset],
) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            'README.md',
            '# Purl design handoff\n\nOpen HANDOFF.md for the design spec, DESIGN.md for the token system, and pages/ for the HTML pages.\n',
        )
        archive.writestr(
            'HANDOFF.md', _handoff_markdown(project, design_system, pages, comments, assets)
        )
        archive.writestr('DESIGN.md', design_system_markdown(design_system))
        archive.writestr(
            'tokens.json', json.dumps(design_system['tokens'], indent=2, ensure_ascii=False)
        )
        archive.writestr('tailwind.config.js', tailwind_config(design_system))
        archive.writestr(
            'figma-variables.json',
            json.dumps(figma_variables(design_system), indent=2, ensure_ascii=False),
        )
        archive.writestr('shadcn-theme.css', shadcn_css(design_system))
        archive.writestr(
            'figma-frames.json',
            json.dumps(
                figma_frames(project.name, list(pages), design_system),
                indent=2,
                ensure_ascii=False,
            ),
        )
        for page in pages:
            archive.writestr(f'pages/{page.slug}.html', page.html or '')
        archive.writestr(
            'comments.json',
            json.dumps(
                [
                    {
                        'page_slug': item.page_slug,
                        'x': item.x,
                        'y': item.y,
                        'selector': item.selector,
                        'text': item.text,
                        'author': item.author,
                        'status': item.status,
                    }
                    for item in comments
                ],
                indent=2,
                ensure_ascii=False,
            ),
        )
        archive.writestr(
            'assets.json',
            json.dumps(
                [
                    {
                        'name': item.name,
                        'mime': item.mime,
                        'width': item.width,
                        'height': item.height,
                        'note': item.note,
                        'kind': item.kind or 'asset',
                        'data_url': item.data_url,
                    }
                    for item in assets
                ],
                indent=2,
                ensure_ascii=False,
            ),
        )
    return buffer.getvalue()


@router.get('/{project_id}/design-system/export')
async def export_design_system(
    project_id: int,
    format: str = Query('design-md'),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Export the design system as DESIGN.md, tokens, Tailwind, Figma, shadcn or a handoff zip."""
    project = await _get_project_or_404(db, project_id)
    design_system = parse_json_dict(project.design_system)
    if not design_system:
        raise HTTPException(status_code=404, detail='Project has no design system')
    design_system = normalize_design_system(design_system, preset_id=project.preset)
    key = format.lower()
    if key in ('handoff', 'handoff-zip', 'design-handoff'):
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
        if not pages and project.current_code:
            pages = [
                ProjectPage(
                    project_id=project_id,
                    slug='home',
                    title=project.name or 'Home',
                    html=project.current_code,
                    order=0,
                    is_home=True,
                )
            ]
        comments = (
            (
                await db.execute(
                    select(ReviewComment)
                    .where(ReviewComment.project_id == project_id)
                    .order_by(ReviewComment.created_at.asc())
                )
            )
            .scalars()
            .all()
        )
        assets = (
            (
                await db.execute(
                    select(Asset).where(Asset.project_id == project_id).order_by(Asset.id.asc())
                )
            )
            .scalars()
            .all()
        )
        return Response(
            content=_handoff_zip(project, design_system, list(pages), list(comments), list(assets)),
            media_type='application/zip',
            headers={'Content-Disposition': 'attachment; filename="purl-handoff.zip"'},
        )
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
    if key in ('figma-frames', 'figma_frames', 'frames'):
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
        if not pages and project.current_code:
            pages = [
                ProjectPage(
                    project_id=project_id,
                    slug='home',
                    title=project.name or 'Home',
                    html=project.current_code,
                    order=0,
                    is_home=True,
                )
            ]
        return Response(
            content=json.dumps(
                figma_frames(project.name, list(pages), design_system),
                indent=2,
                ensure_ascii=False,
            ),
            media_type='application/json',
            headers={'Content-Disposition': 'attachment; filename="figma-frames.json"'},
        )
    if key == 'shadcn':
        return Response(
            content=shadcn_css(design_system),
            media_type='text/css; charset=utf-8',
            headers={'Content-Disposition': 'attachment; filename="shadcn-theme.css"'},
        )
    raise HTTPException(status_code=400, detail=f'Unsupported format: {format}')
