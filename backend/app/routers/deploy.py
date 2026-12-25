"""Deployment endpoints: Netlify and GitHub Pages."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Deployment, ProjectPage, get_db
from app.models import DeployRequest
from app.routers.projects import _get_project_or_404
from app.services.deploy_service import DeployError, deploy_github_pages, deploy_netlify

router = APIRouter(prefix='/api/projects', tags=['deploy'])


@router.post('/{project_id}/deploy')
async def deploy_project(
    project_id: int,
    req: DeployRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Deploy the project's home page (or a chosen page) to a static host."""
    project = await _get_project_or_404(db, project_id)
    html = ''
    pages: list[dict] = []
    if req.page_slug:
        page = (
            await db.execute(
                select(ProjectPage).where(
                    ProjectPage.project_id == project_id, ProjectPage.slug == req.page_slug
                )
            )
        ).scalar_one_or_none()
        if page is None:
            raise HTTPException(status_code=404, detail='Page not found')
        html = page.html or ''
    else:
        rows = (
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
        if rows:
            home = next((page for page in rows if page.is_home), rows[0])
            html = home.html or ''
            if req.all_pages:
                pages = [
                    {
                        'slug': page.slug,
                        'title': page.title,
                        'html': page.html or '',
                        'is_home': page.is_home,
                    }
                    for page in rows
                ]
        if not html:
            html = project.current_code or ''
    if not html.strip():
        raise HTTPException(status_code=400, detail='Nothing to deploy yet')

    try:
        if req.provider == 'netlify':
            result = await deploy_netlify(
                html, project.name, site_id=req.site_id, pages=pages or None
            )
        else:
            result = await deploy_github_pages(html, repo=req.repo, pages=pages or None)
    except DeployError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None

    deployment = Deployment(
        project_id=project_id,
        provider=req.provider,
        url=result.get('url'),
        status='ok',
    )
    db.add(deployment)
    await db.flush()
    await db.refresh(deployment)
    return {**result, 'deployment_id': deployment.id}


@router.get('/{project_id}/deployments')
async def list_deployments(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """List deployment history for a project."""
    await _get_project_or_404(db, project_id)
    rows = (
        (
            await db.execute(
                select(Deployment)
                .where(Deployment.project_id == project_id)
                .order_by(Deployment.id.desc())
            )
        )
        .scalars()
        .all()
    )
    return [
        {
            'id': row.id,
            'provider': row.provider,
            'url': row.url,
            'status': row.status,
            'created_at': row.created_at,
        }
        for row in rows
    ]
