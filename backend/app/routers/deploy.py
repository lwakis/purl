"""Deployment endpoints: Netlify and GitHub Pages."""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Deployment, ProjectPage, get_db
from app.models import DeployRequest
from app.routers.projects import _get_project_or_404, _loads, _loads_list
from app.services.deploy_service import (
    DeployError,
    deploy_github_pages,
    deploy_netlify,
    rollback_github_pages,
    rollback_netlify,
)
from app.services.qa_service import evaluate_quality_gate, run_qa
from app.services.site_service import normalize_redirects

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

    design_system = _loads(project.design_system)
    redirects = normalize_redirects(_loads_list(project.redirects))
    if project.quality_gate and not req.force:
        try:
            gate = json.loads(project.quality_gate)
        except (json.JSONDecodeError, TypeError):
            gate = None
        if isinstance(gate, dict) and gate.get('enabled'):
            report = await run_qa(
                html,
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
        if req.provider == 'netlify':
            result = await deploy_netlify(
                html,
                project.name,
                site_id=req.site_id,
                pages=pages or None,
                design_system=design_system,
                redirects=redirects,
                include_site_files=req.all_pages,
            )
        else:
            result = await deploy_github_pages(
                html,
                repo=req.repo,
                pages=pages or None,
                title=project.name,
                design_system=design_system,
                redirects=redirects,
                include_site_files=req.all_pages,
            )
    except DeployError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None

    deployment = Deployment(
        project_id=project_id,
        provider=req.provider,
        url=result.get('url'),
        status='ok',
        site_id=result.get('site_id'),
        deploy_id=result.get('deploy_id'),
        commit_sha=result.get('commit'),
        repo=result.get('repo'),
        branch=result.get('branch'),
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
            'site_id': row.site_id,
            'deploy_id': row.deploy_id,
            'commit': row.commit_sha,
            'repo': row.repo,
            'branch': row.branch,
            'version_id': row.version_id,
            'created_at': row.created_at,
        }
        for row in rows
    ]


@router.post('/{project_id}/deployments/{deployment_id}/rollback')
async def rollback_deployment(
    project_id: int,
    deployment_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Roll a deployment back to the recorded provider release/commit."""
    await _get_project_or_404(db, project_id)
    deployment = await db.get(Deployment, deployment_id)
    if deployment is None or deployment.project_id != project_id:
        raise HTTPException(status_code=404, detail='Deployment not found')
    try:
        if deployment.provider == 'netlify':
            if not deployment.site_id or not deployment.deploy_id:
                raise DeployError('Deployment has no Netlify release to restore')
            result = await rollback_netlify(deployment.site_id, deployment.deploy_id)
        else:
            if not deployment.repo or not deployment.branch or not deployment.commit_sha:
                raise DeployError('Deployment has no GitHub commit to restore')
            result = await rollback_github_pages(
                deployment.repo, deployment.branch, deployment.commit_sha
            )
    except DeployError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    new_deployment = Deployment(
        project_id=project_id,
        provider=deployment.provider,
        url=result.get('url') or deployment.url,
        status='ok',
        site_id=result.get('site_id') or deployment.site_id,
        deploy_id=result.get('deploy_id') or deployment.deploy_id,
        commit_sha=result.get('commit') or deployment.commit_sha,
        repo=result.get('repo') or deployment.repo,
        branch=result.get('branch') or deployment.branch,
        version_id=deployment.version_id,
    )
    db.add(new_deployment)
    await db.flush()
    await db.refresh(new_deployment)
    return {**result, 'deployment_id': new_deployment.id}
