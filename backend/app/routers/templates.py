"""Starter template gallery endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Project, ProjectPage, get_db
from app.models import ProjectResponse, TemplateSaveRequest, TemplateUseRequest
from app.routers.projects import _get_project_or_404, _project_to_response
from app.services.templates_service import (
    create_custom_template,
    delete_custom_template,
    get_template,
    list_templates,
)
from app.utils import generate_session_id

router = APIRouter(prefix='/api/templates', tags=['templates'])


@router.get('')
@router.get('/')
async def api_list_templates():
    """List starter templates (metadata only)."""
    return {'templates': await list_templates()}


@router.post('/from-project/{project_id}', status_code=201)
async def api_save_project_as_template(
    project_id: int,
    req: TemplateSaveRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Save a project's home page as a reusable custom template."""
    project = await _get_project_or_404(db, project_id)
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
    home = next((page for page in pages if page.is_home), pages[0] if pages else None)
    html = (home.html if home is not None else '') or project.current_code or ''
    if not html.strip():
        raise HTTPException(status_code=400, detail='Project has no page to save')
    return await create_custom_template(
        name=req.name,
        description=req.description,
        category=req.category,
        tags=req.tags,
        preset=project.preset,
        prompt=project.prompt or req.name,
        html=html,
        source_project_id=project.id,
    )


@router.delete('/{slug}', status_code=204)
async def api_delete_custom_template(slug: str):
    """Delete a user-saved custom template."""
    deleted = await delete_custom_template(slug)
    if not deleted:
        raise HTTPException(status_code=404, detail='Custom template not found')
    return None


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
