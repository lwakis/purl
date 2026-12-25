"""Project custom domains for public share links."""

from __future__ import annotations

import secrets
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import CustomDomain, get_db
from app.models import DomainCreateRequest
from app.routers.projects import _get_project_or_404
from app.services.domain_service import normalize_domain, verification_record, verify_domain_dns

router = APIRouter(prefix='/api/projects', tags=['domains'])


def _domain_to_dict(row: CustomDomain, request: Request | None = None) -> dict:
    dns = verification_record(row.domain, row.token)
    target = ''
    if settings.site_base_url:
        target = urlparse(settings.site_base_url).hostname or ''
    if not target and request is not None:
        target = request.url.hostname or ''
    return {
        'id': row.id,
        'project_id': row.project_id,
        'domain': row.domain,
        'verified': bool(row.verified),
        'token': row.token,
        'url': f'https://{row.domain}',
        'dns': {
            **dns,
            'cname_name': row.domain,
            'cname_target': target,
        },
        'created_at': row.created_at,
    }


@router.get('/{project_id}/domains')
async def list_domains(
    project_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    rows = (
        (
            await db.execute(
                select(CustomDomain)
                .where(CustomDomain.project_id == project_id)
                .order_by(CustomDomain.id)
            )
        )
        .scalars()
        .all()
    )
    return {'domains': [_domain_to_dict(row, request) for row in rows]}


@router.post('/{project_id}/domains', status_code=201)
async def add_domain(
    project_id: int,
    req: DomainCreateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    try:
        domain = normalize_domain(req.domain)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    existing = (
        await db.execute(select(CustomDomain).where(CustomDomain.domain == domain))
    ).scalar_one_or_none()
    if existing is not None:
        if existing.project_id == project_id:
            return _domain_to_dict(existing, request)
        raise HTTPException(status_code=409, detail='Domain is already used by another project')
    row = CustomDomain(
        project_id=project_id,
        domain=domain,
        token=secrets.token_urlsafe(12),
        verified=False,
    )
    db.add(row)
    await db.flush()
    await db.refresh(row)
    return _domain_to_dict(row, request)


@router.post('/{project_id}/domains/{domain_id}/verify')
async def verify_domain(
    project_id: int,
    domain_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    row = (
        await db.execute(
            select(CustomDomain).where(
                CustomDomain.id == domain_id, CustomDomain.project_id == project_id
            )
        )
    ).scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail='Domain not found')
    verified, reason = verify_domain_dns(row.domain, row.token)
    if verified:
        row.verified = True
        await db.flush()
        await db.refresh(row)
    payload = _domain_to_dict(row, request)
    payload['reason'] = reason
    return payload


@router.delete('/{project_id}/domains/{domain_id}', status_code=204)
async def delete_domain(
    project_id: int,
    domain_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    row = (
        await db.execute(
            select(CustomDomain).where(
                CustomDomain.id == domain_id, CustomDomain.project_id == project_id
            )
        )
    ).scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail='Domain not found')
    await db.delete(row)
    await db.flush()
    return None
