"""Starter template gallery endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Project, get_db
from app.models import ProjectResponse, TemplateUseRequest
from app.routers.projects import _project_to_response
from app.services.templates_service import get_template, list_templates
from app.utils import generate_session_id

router = APIRouter(prefix='/api/templates', tags=['templates'])


@router.get('')
@router.get('/')
async def api_list_templates():
    """List starter templates (metadata only)."""
    return {'templates': await list_templates()}


@router.get('/{slug}')
async def api_get_template(slug: str):
    """Return one template including its HTML."""
    template = await get_template(slug)
    if template is None:
        raise HTTPException(status_code=404, detail='Template not found')
    return template


@router.post('/{slug}/use', response_model=ProjectResponse, status_code=201)
async def api_use_template(
    slug: str,
    req: TemplateUseRequest | None = None,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Create a new project from a template."""
    template = await get_template(slug)
    if template is None:
        raise HTTPException(status_code=404, detail='Template not found')
    project = Project(
        name=(req.name if req and req.name else None) or template['name'],
        prompt=template.get('prompt') or template['name'],
        current_code=template['html'],
        session_id=(req.session_id if req and req.session_id else None) or generate_session_id(),
        preset=template.get('preset'),
    )
    db.add(project)
    await db.flush()
    await db.refresh(project)
    return _project_to_response(project)
