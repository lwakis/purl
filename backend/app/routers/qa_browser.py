"""Project-scoped browser QA and visual-regression baselines."""

from __future__ import annotations

import base64
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants import MAX_SLUG_LENGTH
from app.database import ProjectPage, QaBaseline, get_db
from app.models import QaBrowserRequest
from app.routers.projects import _get_project_or_404
from app.services.qa_service import run_qa
from app.utils import parse_json_dict

router = APIRouter(prefix='/api/projects', tags=['qa'])

_VIEWPORTS = ('desktop', 'mobile')


def _baseline_to_dict(row: QaBaseline) -> dict:
    return {
        'id': row.id,
        'project_id': row.project_id,
        'page_slug': row.page_slug,
        'viewport': row.viewport,
        'updated_at': row.updated_at,
    }


async def _resolve_code(
    db: AsyncSession,
    project,
    page_slug: str | None,
    code: str | None,
) -> str:
    if code is not None and code.strip():
        return code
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
        return page.html or ''
    pages = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project.id)
                .order_by(ProjectPage.order.asc(), ProjectPage.id.asc())
            )
        )
        .scalars()
        .all()
    )
    home = next((page for page in pages if page.is_home), pages[0] if pages else None)
    return (home.html if home is not None else '') or project.current_code or ''


@router.get('/{project_id}/qa/baselines')
async def list_qa_baselines(
    project_id: int,
    page_slug: str | None = Query(None, max_length=MAX_SLUG_LENGTH),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    query = select(QaBaseline).where(QaBaseline.project_id == project_id)
    if page_slug is not None:
        query = query.where(QaBaseline.page_slug == page_slug)
    rows = (await db.execute(query.order_by(QaBaseline.viewport))).scalars().all()
    return {'baselines': [_baseline_to_dict(row) for row in rows]}


@router.post('/{project_id}/qa/browser')
async def run_project_browser_qa(
    project_id: int,
    req: QaBrowserRequest,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Run browser QA with project baselines and optionally approve new ones."""
    project = await _get_project_or_404(db, project_id)
    page_slug = req.page_slug or ''
    code = await _resolve_code(db, project, req.page_slug, req.code)
    if not code.strip():
        raise HTTPException(status_code=400, detail='Nothing to check yet')

    rows = (
        (
            await db.execute(
                select(QaBaseline).where(
                    QaBaseline.project_id == project_id,
                    QaBaseline.page_slug == page_slug,
                )
            )
        )
        .scalars()
        .all()
    )
    with tempfile.TemporaryDirectory(prefix='purl-qa-') as tmp:
        tmp_dir = Path(tmp)
        for row in rows:
            try:
                (tmp_dir / f'{row.viewport}.png').write_bytes(base64.b64decode(row.image))
            except Exception:  # noqa: BLE001 — corrupt baseline is ignored
                continue
        report = await run_qa(
            code,
            design_system=parse_json_dict(project.design_system),
            use_browser=True,
            use_vision=False,
            screenshots=True,
            baseline_dir=tmp,
            update_baseline=req.update_baseline,
        )
        if req.update_baseline:
            for viewport in _VIEWPORTS:
                path = tmp_dir / f'{viewport}.png'
                if not path.is_file():
                    continue
                encoded = base64.b64encode(path.read_bytes()).decode('ascii')
                existing = next((row for row in rows if row.viewport == viewport), None)
                if existing is None:
                    db.add(
                        QaBaseline(
                            project_id=project_id,
                            page_slug=page_slug,
                            viewport=viewport,
                            image=encoded,
                        )
                    )
                else:
                    existing.image = encoded
            await db.flush()

    visual_images: dict[str, dict[str, str]] = {}
    browser = (report.get('checks') or {}).get('browser') or {}
    for entry in browser.get('visual') or []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get('name') or 'viewport')
        images: dict[str, str] = {}
        for key, label in (
            ('currentImage', 'current'),
            ('baselineImage', 'baseline'),
            ('diffImage', 'diff'),
        ):
            value = entry.pop(key, None)
            if value:
                images[label] = value
        entry.pop('baseline', None)
        if images:
            visual_images[name] = images
    report.pop('screenshots', None)

    baselines = (
        (
            await db.execute(
                select(QaBaseline)
                .where(
                    QaBaseline.project_id == project_id,
                    QaBaseline.page_slug == page_slug,
                )
                .order_by(QaBaseline.viewport)
            )
        )
        .scalars()
        .all()
    )
    return {
        'report': report,
        'visual_images': visual_images,
        'baselines': [_baseline_to_dict(row) for row in baselines],
    }


@router.delete('/{project_id}/qa/baselines', status_code=204)
async def delete_qa_baselines(
    project_id: int,
    page_slug: str | None = Query(None, max_length=MAX_SLUG_LENGTH),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    await _get_project_or_404(db, project_id)
    query = delete(QaBaseline).where(QaBaseline.project_id == project_id)
    if page_slug is not None:
        query = query.where(QaBaseline.page_slug == page_slug)
    await db.execute(query)
    await db.flush()
    return None
