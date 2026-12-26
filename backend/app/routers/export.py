"""Multi-format export endpoint (HTML, React, Vue, Svelte, Astro, Tailwind, Figma)."""

from __future__ import annotations

import asyncio
import json

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import Project, get_db
from app.models import ExportRequest, PresentationDeckRequest, PresentationExportRequest
from app.services.export_build_service import verify_export_build
from app.services.export_service import build_export, render_presentation, render_presentation_deck
from app.services.qa_service import evaluate_quality_gate, run_qa
from app.services.rate_limiter import rate_limiter
from app.utils import client_ip_from_request

router = APIRouter(prefix='/api', tags=['export'])


@router.post('/export')
async def api_export(
    req: ExportRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Download the page as a production project archive in the chosen format."""
    rate_key = client_ip_from_request(request)
    result = rate_limiter.check(rate_key, settings.rate_limit_per_hour)
    if not result.allowed:
        raise HTTPException(
            status_code=429,
            detail='Rate limit exceeded. Try again later.',
            headers={'Retry-After': str(int(result.reset_time))},
        )
    design_system = req.design_system
    project = await db.get(Project, req.project_id) if req.project_id else None
    if design_system is None and project is not None and project.design_system:
        try:
            parsed = json.loads(project.design_system)
        except (json.JSONDecodeError, TypeError):
            parsed = None
        if isinstance(parsed, dict):
            design_system = parsed
    if project is not None and project.quality_gate and not req.force:
        try:
            gate = json.loads(project.quality_gate)
        except (json.JSONDecodeError, TypeError):
            gate = None
        if isinstance(gate, dict) and gate.get('enabled'):
            report = await run_qa(
                req.code,
                design_system=design_system,
                use_browser=False,
                use_vision=False,
            )
            evaluation = evaluate_quality_gate(report, gate)
            if not evaluation['passed']:
                messages = '; '.join(item['message'] for item in evaluation['violations'][:5])
                raise HTTPException(
                    status_code=422,
                    detail=f'Quality gate failed: {messages}',
                )
    try:
        exported = build_export(
            req.code,
            req.format,
            design_system=design_system,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    headers = {
        'Content-Disposition': f'attachment; filename="{exported["filename"]}"',
        'X-Purl-Build-Verified': 'true' if exported['verified'] else 'false',
    }
    if req.verify_build or settings.verify_export_build:
        build_result = await asyncio.to_thread(
            verify_export_build,
            req.format,
            req.code,
            design_system=design_system,
        )
        if not build_result['ok'] and not build_result.get('skipped'):
            raise HTTPException(
                status_code=422,
                detail=build_result.get('error') or 'Export build failed',
            )
        headers['X-Purl-Build-Checked'] = 'skipped' if build_result.get('skipped') else 'true'
    return Response(
        content=exported['content'],
        media_type=exported['media_type'],
        headers=headers,
    )


@router.post('/export/presentation')
async def api_export_presentation(req: PresentationExportRequest, request: Request):
    """Render the page to a full-page PNG or PDF for client presentation."""
    rate_key = client_ip_from_request(request)
    result = rate_limiter.check(rate_key, settings.rate_limit_per_hour)
    if not result.allowed:
        raise HTTPException(
            status_code=429,
            detail='Rate limit exceeded. Try again later.',
            headers={'Retry-After': str(int(result.reset_time))},
        )
    try:
        content = await asyncio.to_thread(render_presentation, req.code, req.format, req.full_page)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from None
    media_type = 'image/png' if req.format == 'png' else 'application/pdf'
    return Response(
        content=content,
        media_type=media_type,
        headers={
            'Content-Disposition': f'attachment; filename="presentation.{req.format}"',
        },
    )


@router.post('/export/presentation-deck')
async def api_export_presentation_deck(req: PresentationDeckRequest, request: Request):
    """Render project pages as a multi-slide PDF deck."""
    rate_key = client_ip_from_request(request)
    result = rate_limiter.check(rate_key, settings.rate_limit_per_hour)
    if not result.allowed:
        raise HTTPException(
            status_code=429,
            detail='Rate limit exceeded. Try again later.',
            headers={'Retry-After': str(int(result.reset_time))},
        )
    try:
        content = await asyncio.to_thread(
            render_presentation_deck, [page.model_dump() for page in req.pages]
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from None
    return Response(
        content=content,
        media_type='application/pdf',
        headers={'Content-Disposition': 'attachment; filename="presentation-deck.pdf"'},
    )
