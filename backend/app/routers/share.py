"""Share links: create/revoke links and serve shared pages publicly."""

from __future__ import annotations

import re
import secrets
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import CustomDomain, Project, ProjectPage, ProjectVersion, ShareLink, get_db
from app.models import ShareCreateRequest
from app.routers.projects import _get_project_or_404

router = APIRouter(prefix='/api', tags=['share'])
public_router = APIRouter(tags=['share'])


def _share_to_dict(link: ShareLink) -> dict:
    base = settings.share_base_url.rstrip('/')
    path = f'/share/{link.token}'
    if link.custom_domain:
        url = f'https://{link.custom_domain}{path}'
    else:
        url = f'{base}{path}' if base else path
    return {
        'id': link.id,
        'token': link.token,
        'project_id': link.project_id,
        'page_id': link.page_id,
        'version_id': link.version_id,
        'site': link.page_id is None and link.version_id is None,
        'url': url,
        'path': path,
        'custom_domain': link.custom_domain,
        'views': link.views,
        'expires_at': link.expires_at,
        'created_at': link.created_at,
    }


async def _resolve_html(
    db: AsyncSession, project: Project, page_slug: str | None
) -> tuple[str, int | None]:
    if page_slug:
        page = (
            await db.execute(
                select(ProjectPage).where(
                    ProjectPage.project_id == project.id, ProjectPage.slug == page_slug
                )
            )
        ).scalar_one_or_none()
        if page is None:
            raise HTTPException(status_code=404, detail='Page not found')
        return page.html or '', page.id
    pages = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project.id)
                .order_by(ProjectPage.order.asc())
            )
        )
        .scalars()
        .all()
    )
    if pages:
        home = next((page for page in pages if page.is_home), pages[0])
        return home.html or '', home.id
    return project.current_code or '', None


@router.post('/projects/{project_id}/share', status_code=201)
async def create_share(
    project_id: int,
    req: ShareCreateRequest | None = None,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Create a public share link for the project's home page or a chosen page."""
    project = await _get_project_or_404(db, project_id)
    page_slug = req.page_slug if req else None
    version_id = req.version_id if req else None
    if version_id and page_slug:
        raise HTTPException(status_code=422, detail='Choose either page_slug or version_id')
    if version_id:
        version = (
            await db.execute(
                select(ProjectVersion).where(
                    ProjectVersion.id == version_id, ProjectVersion.project_id == project_id
                )
            )
        ).scalar_one_or_none()
        if version is None:
            raise HTTPException(status_code=404, detail='Version not found')
        html = version.code or ''
        page_id = None
    else:
        html, page_id = await _resolve_html(db, project, page_slug)
        if not page_slug:
            page_id = None
    if not html.strip():
        raise HTTPException(status_code=400, detail='Nothing to share yet')
    expires_at = None
    if req and req.expires_in_hours:
        expires_at = datetime.now(UTC) + timedelta(hours=req.expires_in_hours)
    custom_domain = None
    if req and req.domain_id:
        domain = (
            await db.execute(
                select(CustomDomain).where(
                    CustomDomain.id == req.domain_id,
                    CustomDomain.project_id == project_id,
                )
            )
        ).scalar_one_or_none()
        if domain is None:
            raise HTTPException(status_code=404, detail='Domain not found')
        if not domain.verified:
            raise HTTPException(status_code=400, detail='Verify the domain before using it')
        custom_domain = domain.domain
    link = ShareLink(
        token=secrets.token_urlsafe(18),
        project_id=project_id,
        page_id=page_id,
        version_id=version_id,
        custom_domain=custom_domain,
        expires_at=expires_at,
    )
    db.add(link)
    await db.flush()
    await db.refresh(link)
    return _share_to_dict(link)


@router.post('/projects/{project_id}/versions/{version_id}/preview', status_code=201)
async def create_version_preview(
    project_id: int,
    version_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Create a public preview link for one saved version."""
    await _get_project_or_404(db, project_id)
    version = (
        await db.execute(
            select(ProjectVersion).where(
                ProjectVersion.id == version_id, ProjectVersion.project_id == project_id
            )
        )
    ).scalar_one_or_none()
    if version is None:
        raise HTTPException(status_code=404, detail='Version not found')
    if not (version.code or '').strip():
        raise HTTPException(status_code=400, detail='Version has no code')
    link = ShareLink(
        token=secrets.token_urlsafe(18),
        project_id=project_id,
        page_id=None,
        version_id=version_id,
    )
    db.add(link)
    await db.flush()
    await db.refresh(link)
    return _share_to_dict(link)


@router.get('/projects/{project_id}/shares')
async def list_shares(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """List share links for a project."""
    await _get_project_or_404(db, project_id)
    rows = (
        (
            await db.execute(
                select(ShareLink)
                .where(ShareLink.project_id == project_id)
                .order_by(ShareLink.id.desc())
            )
        )
        .scalars()
        .all()
    )
    return [_share_to_dict(row) for row in rows]


@router.delete('/share/{share_id}', status_code=204)
async def delete_share(
    share_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Revoke a share link."""
    link = await db.get(ShareLink, share_id)
    if link is None:
        raise HTTPException(status_code=404, detail='Share link not found')
    await db.delete(link)
    await db.flush()
    return None


def _rewrite_share_links(html: str, token: str, pages: list[ProjectPage]) -> str:
    """Point generated ``*.html`` navigation links at public share routes."""
    if not pages:
        return html
    home = next((page for page in pages if page.is_home), pages[0])
    targets: dict[str, str] = {}
    for page in pages:
        target = f'/share/{token}' if page.slug == home.slug else f'/share/{token}/{page.slug}'
        targets[f'{page.slug}.html'] = target
        targets[f'/{page.slug}.html'] = target
        targets[f'./{page.slug}.html'] = target
    targets['index.html'] = f'/share/{token}'
    targets['/index.html'] = f'/share/{token}'
    targets['./index.html'] = f'/share/{token}'

    def replace(match: re.Match[str]) -> str:
        quote = match.group(1)
        href = match.group(2)
        path, sep, suffix = href.partition('#')
        query = ''
        if '?' in path:
            path, query = path.split('?', 1)
            query = f'?{query}'
        target = targets.get(path)
        if target is None:
            return match.group(0)
        return f'href={quote}{target}{query}{sep}{suffix}{quote}'

    return re.sub(r'href=(["\'])([^"\']+)\1', replace, html)


async def _serve_share(
    token: str,
    slug: str | None,
    db: AsyncSession,
) -> HTMLResponse:
    link = (
        await db.execute(select(ShareLink).where(ShareLink.token == token))
    ).scalar_one_or_none()
    if link is None:
        raise HTTPException(status_code=404, detail='Share link not found')
    if link.expires_at is not None:
        expires = link.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=UTC)
        if expires <= datetime.now(UTC):
            raise HTTPException(status_code=410, detail='Share link expired')

    pages = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == link.project_id)
                .order_by(ProjectPage.order.asc())
            )
        )
        .scalars()
        .all()
    )
    html = ''
    if link.version_id:
        if slug:
            raise HTTPException(status_code=404, detail='Page not found')
        version = await db.get(ProjectVersion, link.version_id)
        if version is not None:
            html = version.code or ''
    elif link.page_id:
        page = await db.get(ProjectPage, link.page_id)
        if page is not None:
            if slug and slug != page.slug:
                raise HTTPException(status_code=404, detail='Page not found')
            html = page.html or ''
    elif slug:
        page = next((item for item in pages if item.slug == slug), None)
        if page is None:
            raise HTTPException(status_code=404, detail='Page not found')
        html = page.html or ''
    elif pages:
        home = next((page for page in pages if page.is_home), pages[0])
        html = home.html or ''
    if not html and link.version_id:
        raise HTTPException(status_code=404, detail='Shared version is empty')
    if not html:
        project = await db.get(Project, link.project_id)
        if project is not None:
            html = project.current_code or ''
    if not html:
        raise HTTPException(status_code=404, detail='Shared page is empty')
    if link.page_id is None and link.version_id is None and pages:
        html = _rewrite_share_links(html, token, pages)
    link.views = (link.views or 0) + 1
    await db.flush()
    return HTMLResponse(
        content=html,
        headers={
            'Content-Security-Policy': (
                "default-src 'none'; style-src 'unsafe-inline' https://fonts.googleapis.com; "
                'font-src https://fonts.gstatic.com data:; img-src https: data: blob:; '
                "script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; "
                "frame-ancestors 'self'"
            ),
            'X-Content-Type-Options': 'nosniff',
            'Referrer-Policy': 'no-referrer',
            'X-Robots-Tag': 'noindex',
            'Cache-Control': 'no-store',
        },
    )


@public_router.get('/share/{token}')
async def public_share(
    token: str,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Serve a shared page (or the home page of a shared site)."""
    return await _serve_share(token, None, db)


@public_router.get('/share/{token}/{slug}')
async def public_share_page(
    token: str,
    slug: str,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Serve a non-home page of a site-wide share link."""
    return await _serve_share(token, slug, db)
