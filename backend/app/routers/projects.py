"""CRUD API endpoints for projects and project versions."""

from __future__ import annotations

import io
import json
import zipfile
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants import MAX_ARCHIVE_BYTES
from app.database import (
    Asset,
    ChatMessage,
    CustomSection,
    Project,
    ProjectPage,
    ProjectVersion,
    QaBaseline,
    ReviewComment,
    ShareLink,
    get_db,
)
from app.models import (
    BranchFromVersionRequest,
    ChatMessageCreate,
    DuplicateProjectRequest,
    PageCreate,
    PageUpdate,
    PaginatedProjects,
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
    ProjectVersionCreate,
    ProjectVersionResponse,
)
from app.services.page_links import rewrite_page_links
from app.utils import (
    generate_session_id,
    parse_json_dict,
    parse_json_list,
    slugify,
    unique_slug,
)

router = APIRouter(prefix='/api/projects', tags=['projects'])


# ── Helpers ──────────────────────────────────────────────────────────────────


async def _get_project_or_404(db: AsyncSession, project_id: int) -> Project:
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail='Project not found')
    return project


def _dumps(value: dict | list | None) -> str | None:
    if value is None:
        return None
    return json.dumps(value, ensure_ascii=False)


def _sync_home_code(project: Project, pages: list[ProjectPage]) -> None:
    home = next((page for page in pages if page.is_home), pages[0] if pages else None)
    if home is not None and home.html:
        project.current_code = home.html


def _project_to_response(p: Project) -> ProjectResponse:
    return ProjectResponse(
        id=p.id,
        name=p.name,
        prompt=p.prompt,
        current_code=p.current_code,
        session_id=p.session_id,
        preset=p.preset,
        design_system=parse_json_dict(p.design_system),
        qa_report=parse_json_dict(p.qa_report),
        site_plan=parse_json_dict(p.site_plan),
        locked_sections=[str(item) for item in parse_json_list(p.locked_sections)],
        tags=[str(item) for item in parse_json_list(p.tags)],
        favorite=bool(p.favorite),
        brief=parse_json_dict(p.brief),
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


def _version_to_response(v: ProjectVersion) -> ProjectVersionResponse:
    return ProjectVersionResponse(
        id=v.id,
        project_id=v.project_id,
        version_num=v.version_num,
        code=v.code,
        message=v.message,
        created_at=v.created_at,
    )


# ── Projects ─────────────────────────────────────────────────────────────────


DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 100


@router.get('', response_model=PaginatedProjects)
@router.get('/', response_model=PaginatedProjects)
async def list_projects(
    session_id: str | None = Query(None),
    q: str | None = Query(None, description='Case-insensitive name/prompt search'),
    page: int = Query(1, ge=1),
    page_size: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """List projects, optionally filtered by session_id and search query, paginated."""
    # Build a single filtered query shared by the count and the page slice.
    base = select(Project)
    if session_id is not None:
        base = base.where(Project.session_id == session_id)
    if q:
        pattern = f'%{q.strip()}%'
        base = base.where(
            func.lower(Project.name).like(pattern) | func.lower(Project.prompt).like(pattern)
        )

    total = await db.scalar(select(func.count()).select_from(base.subquery()))

    stmt = base.order_by(Project.updated_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    projects = result.scalars().all()

    return PaginatedProjects(
        items=[_project_to_response(p) for p in projects],
        total=total or 0,
        page=page,
        page_size=page_size,
    )


@router.post('', response_model=ProjectResponse, status_code=201)
@router.post('/', response_model=ProjectResponse, status_code=201)
async def create_project(
    req: ProjectCreate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Create a new project."""
    project = Project(
        name=req.name or 'Untitled',
        prompt=req.prompt,
        current_code=req.current_code,
        session_id=req.session_id or generate_session_id(),
        preset=req.preset,
        design_system=_dumps(req.design_system),
        qa_report=_dumps(req.qa_report),
        site_plan=_dumps(req.site_plan),
        locked_sections=_dumps(req.locked_sections),
        tags=_dumps([str(item) for item in req.tags]),
        favorite=bool(req.favorite),
        brief=_dumps(req.brief),
    )
    db.add(project)
    await db.flush()
    await db.refresh(project)
    return _project_to_response(project)


@router.post('/import', response_model=ProjectResponse, status_code=201)
async def import_project(
    file: Annotated[UploadFile, File()],
    session_id: str | None = Query(None),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Import a project exported as a zip archive."""
    raw = await file.read(MAX_ARCHIVE_BYTES + 1)
    if len(raw) > MAX_ARCHIVE_BYTES:
        raise HTTPException(status_code=413, detail='Archive is too large')
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            info = archive.getinfo('project.json')
            if info.file_size > MAX_ARCHIVE_BYTES:
                raise HTTPException(status_code=413, detail='Archive is too large')
            with archive.open(info) as entry:
                project_json = entry.read(MAX_ARCHIVE_BYTES + 1)
    except (zipfile.BadZipFile, KeyError, RuntimeError, OSError):
        raise HTTPException(status_code=400, detail='Invalid project archive') from None
    if len(project_json) > MAX_ARCHIVE_BYTES:
        raise HTTPException(status_code=413, detail='Archive is too large')
    try:
        payload = json.loads(project_json.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(status_code=400, detail='Invalid project archive') from None
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail='Invalid project archive')

    def _dict_or_none(value) -> dict | None:
        return value if isinstance(value, dict) else None

    project = Project(
        name=str(payload.get('name') or 'Imported project'),
        prompt=payload.get('prompt') if isinstance(payload.get('prompt'), str) else None,
        current_code=payload.get('current_code')
        if isinstance(payload.get('current_code'), str)
        else None,
        session_id=session_id
        or (payload.get('session_id') if isinstance(payload.get('session_id'), str) else None)
        or generate_session_id(),
        preset=payload.get('preset') if isinstance(payload.get('preset'), str) else None,
        design_system=_dumps(_dict_or_none(payload.get('design_system'))),
        qa_report=_dumps(_dict_or_none(payload.get('qa_report'))),
        site_plan=_dumps(_dict_or_none(payload.get('site_plan'))),
        locked_sections=_dumps(
            [str(item) for item in payload.get('locked_sections', [])]
            if isinstance(payload.get('locked_sections'), list)
            else []
        ),
        tags=_dumps(
            [str(item) for item in payload.get('tags', [])]
            if isinstance(payload.get('tags'), list)
            else []
        ),
        favorite=bool(payload.get('favorite')),
        brief=_dumps(_dict_or_none(payload.get('brief'))),
    )
    db.add(project)
    await db.flush()

    versions = payload.get('versions') if isinstance(payload.get('versions'), list) else []
    for version in versions:
        if not isinstance(version, dict):
            continue
        try:
            version_num = int(version.get('version_num') or 1)
        except (TypeError, ValueError):
            version_num = 1
        db.add(
            ProjectVersion(
                project_id=project.id,
                version_num=version_num,
                code=version.get('code') if isinstance(version.get('code'), str) else None,
                message=version.get('message') if isinstance(version.get('message'), str) else None,
            )
        )
    messages = payload.get('messages') if isinstance(payload.get('messages'), list) else []
    for message in messages:
        if not isinstance(message, dict) or message.get('role') not in ('user', 'assistant'):
            continue
        db.add(
            ChatMessage(
                project_id=project.id,
                role=message['role'],
                content=str(message.get('content') or ''),
            )
        )
    pages = payload.get('pages') if isinstance(payload.get('pages'), list) else []
    used_slugs: set[str] = set()
    for index, page in enumerate(pages):
        if not isinstance(page, dict):
            continue
        base_slug = slugify(str(page.get('slug') or ''), fallback=f'page-{index + 1}')
        slug = unique_slug(base_slug, used_slugs)
        used_slugs.add(slug)
        try:
            order = int(page.get('order') or 0)
        except (TypeError, ValueError):
            order = index
        db.add(
            ProjectPage(
                project_id=project.id,
                slug=slug,
                title=str(page.get('title') or 'Page'),
                html=str(page.get('html') or ''),
                order=order,
                is_home=bool(page.get('is_home')),
            )
        )
    await db.flush()
    await db.refresh(project)
    return _project_to_response(project)


@router.get('/{project_id}', response_model=ProjectResponse)
async def get_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Get a single project by ID."""
    project = await _get_project_or_404(db, project_id)
    return _project_to_response(project)


@router.post('/{project_id}/duplicate', response_model=ProjectResponse, status_code=201)
async def duplicate_project(
    project_id: int,
    req: DuplicateProjectRequest | None = None,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Duplicate a project, copying all of its versions."""
    source = await _get_project_or_404(db, project_id)

    project = Project(
        name=(req.name if req and req.name else None) or f'{source.name} (copy)',
        prompt=source.prompt,
        current_code=source.current_code,
        session_id=source.session_id,
        preset=source.preset,
        design_system=source.design_system,
        qa_report=source.qa_report,
        site_plan=source.site_plan,
        locked_sections=source.locked_sections,
        tags=source.tags,
        favorite=source.favorite,
        brief=source.brief,
    )
    db.add(project)
    await db.flush()

    for message in (
        (
            await db.execute(
                select(ChatMessage)
                .where(ChatMessage.project_id == project_id)
                .order_by(ChatMessage.id.asc())
            )
        )
        .scalars()
        .all()
    ):
        db.add(ChatMessage(project_id=project.id, role=message.role, content=message.content))
    for page in (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project_id)
                .order_by(ProjectPage.order.asc())
            )
        )
        .scalars()
        .all()
    ):
        db.add(
            ProjectPage(
                project_id=project.id,
                slug=page.slug,
                title=page.title,
                html=page.html,
                order=page.order,
                is_home=page.is_home,
            )
        )

    stmt = (
        select(ProjectVersion)
        .where(ProjectVersion.project_id == project_id)
        .order_by(ProjectVersion.version_num.asc())
    )
    result = await db.execute(stmt)
    for version in result.scalars().all():
        db.add(
            ProjectVersion(
                project_id=project.id,
                version_num=version.version_num,
                code=version.code,
                message=version.message,
            )
        )

    await db.flush()
    await db.refresh(project)
    return _project_to_response(project)


@router.put('/{project_id}', response_model=ProjectResponse)
async def update_project(
    project_id: int,
    req: ProjectUpdate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Update project metadata and/or code."""
    project = await _get_project_or_404(db, project_id)
    if req.name is not None:
        project.name = req.name
    if req.prompt is not None:
        project.prompt = req.prompt
    if req.current_code is not None:
        project.current_code = req.current_code
    if 'preset' in req.model_fields_set:
        project.preset = req.preset
    if 'design_system' in req.model_fields_set:
        project.design_system = _dumps(req.design_system)
    if 'qa_report' in req.model_fields_set:
        project.qa_report = _dumps(req.qa_report)
    if 'site_plan' in req.model_fields_set:
        project.site_plan = _dumps(req.site_plan)
    if 'locked_sections' in req.model_fields_set:
        project.locked_sections = _dumps([str(item) for item in (req.locked_sections or [])])
    if 'tags' in req.model_fields_set:
        project.tags = _dumps([str(item) for item in (req.tags or [])])
    if 'favorite' in req.model_fields_set:
        project.favorite = bool(req.favorite)
    if 'brief' in req.model_fields_set:
        project.brief = _dumps(req.brief)
    await db.flush()
    await db.refresh(project)
    return _project_to_response(project)


@router.delete('/{project_id}', status_code=204)
async def delete_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Delete a project and all of its related rows."""
    project = await _get_project_or_404(db, project_id)
    await db.execute(delete(ShareLink).where(ShareLink.project_id == project_id))
    await db.execute(delete(ReviewComment).where(ReviewComment.project_id == project_id))
    await db.execute(delete(Asset).where(Asset.project_id == project_id))
    await db.execute(delete(CustomSection).where(CustomSection.project_id == project_id))
    await db.execute(delete(QaBaseline).where(QaBaseline.project_id == project_id))
    await db.delete(project)
    await db.flush()
    return None


# ── Versions ─────────────────────────────────────────────────────────────────


@router.get('/{project_id}/versions', response_model=list[ProjectVersionResponse])
async def list_versions(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """List all versions for a project, newest first."""
    # Verify project exists
    await _get_project_or_404(db, project_id)
    stmt = (
        select(ProjectVersion)
        .where(ProjectVersion.project_id == project_id)
        .order_by(ProjectVersion.version_num.desc())
    )
    result = await db.execute(stmt)
    versions = result.scalars().all()
    return [_version_to_response(v) for v in versions]


@router.post('/{project_id}/versions', response_model=ProjectVersionResponse, status_code=201)
async def save_version(
    project_id: int,
    req: ProjectVersionCreate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Save a new version of a project."""
    await _get_project_or_404(db, project_id)

    # Determine next version number
    stmt = select(func.max(ProjectVersion.version_num)).where(
        ProjectVersion.project_id == project_id
    )
    result = await db.execute(stmt)
    max_ver = result.scalar() or 0

    version = ProjectVersion(
        project_id=project_id,
        version_num=max_ver + 1,
        code=req.code,
        message=req.message,
    )
    db.add(version)
    await db.flush()
    await db.refresh(version)
    return _version_to_response(version)


@router.get('/{project_id}/versions/{version_id}', response_model=ProjectVersionResponse)
async def get_version(
    project_id: int,
    version_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Get a specific version by ID."""
    stmt = select(ProjectVersion).where(
        ProjectVersion.id == version_id,
        ProjectVersion.project_id == project_id,
    )
    result = await db.execute(stmt)
    version = result.scalar_one_or_none()
    if version is None:
        raise HTTPException(status_code=404, detail='Version not found')
    return _version_to_response(version)


@router.post(
    '/{project_id}/versions/{version_id}/branch',
    response_model=ProjectResponse,
    status_code=201,
)
async def branch_from_version(
    project_id: int,
    version_id: int,
    req: BranchFromVersionRequest | None = None,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Create a new project branched from a specific version."""
    source = await _get_project_or_404(db, project_id)

    stmt = select(ProjectVersion).where(
        ProjectVersion.id == version_id,
        ProjectVersion.project_id == project_id,
    )
    result = await db.execute(stmt)
    version = result.scalar_one_or_none()
    if version is None:
        raise HTTPException(status_code=404, detail='Version not found')

    project = Project(
        name=(req.name if req and req.name else None) or f'{source.name} — v{version.version_num}',
        prompt=version.message or source.prompt,
        current_code=version.code,
        session_id=source.session_id,
        preset=source.preset,
        design_system=source.design_system,
        qa_report=source.qa_report,
        site_plan=source.site_plan,
        locked_sections=source.locked_sections,
        brief=source.brief,
    )
    db.add(project)
    await db.flush()

    source_pages = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project_id)
                .order_by(ProjectPage.order.asc(), ProjectPage.id.asc())
            )
        )
        .scalars()
        .all()
    )
    if source_pages:
        home_id = next(
            (page.id for page in source_pages if page.is_home), source_pages[0].id
        )
        for page in source_pages:
            html = version.code if page.id == home_id and version.code else page.html
            db.add(
                ProjectPage(
                    project_id=project.id,
                    slug=page.slug,
                    title=page.title,
                    html=html,
                    order=page.order,
                    is_home=page.id == home_id,
                )
            )

    await db.flush()
    await db.refresh(project)
    return _project_to_response(project)


# ── Chat messages ────────────────────────────────────────────────────────────


def _message_to_dict(message: ChatMessage) -> dict:
    return {
        'id': message.id,
        'project_id': message.project_id,
        'role': message.role,
        'content': message.content,
        'created_at': message.created_at,
    }


@router.get('/{project_id}/messages')
async def list_messages(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """List persisted chat messages for a project, oldest first."""
    await _get_project_or_404(db, project_id)
    rows = (
        (
            await db.execute(
                select(ChatMessage)
                .where(ChatMessage.project_id == project_id)
                .order_by(ChatMessage.id.asc())
            )
        )
        .scalars()
        .all()
    )
    return [_message_to_dict(row) for row in rows]


@router.post('/{project_id}/messages', status_code=201)
async def create_message(
    project_id: int,
    req: ChatMessageCreate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Persist one chat message on a project."""
    await _get_project_or_404(db, project_id)
    message = ChatMessage(project_id=project_id, role=req.role, content=req.content)
    db.add(message)
    await db.flush()
    await db.refresh(message)
    return _message_to_dict(message)


@router.delete('/{project_id}/messages', status_code=204)
async def clear_messages(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Delete all chat messages for a project."""
    await _get_project_or_404(db, project_id)
    rows = (
        (await db.execute(select(ChatMessage).where(ChatMessage.project_id == project_id)))
        .scalars()
        .all()
    )
    for row in rows:
        await db.delete(row)
    await db.flush()
    return None


# ── Pages ────────────────────────────────────────────────────────────────────


def _page_to_dict(page: ProjectPage) -> dict:
    return {
        'id': page.id,
        'project_id': page.project_id,
        'slug': page.slug,
        'title': page.title,
        'html': page.html or '',
        'order': page.order,
        'is_home': bool(page.is_home),
        'created_at': page.created_at,
        'updated_at': page.updated_at,
    }


@router.get('/{project_id}/pages')
async def list_pages(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """List pages of a multi-page project."""
    await _get_project_or_404(db, project_id)
    rows = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project_id)
                .order_by(ProjectPage.order.asc(), ProjectPage.id.asc())
            )
        )
        .scalars()
        .all()
    )
    return [_page_to_dict(row) for row in rows]


@router.post('/{project_id}/pages', status_code=201)
async def create_page(
    project_id: int,
    req: PageCreate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Create a page on a project."""
    await _get_project_or_404(db, project_id)
    duplicate = (
        await db.execute(
            select(ProjectPage).where(
                ProjectPage.project_id == project_id, ProjectPage.slug == req.slug
            )
        )
    ).scalar_one_or_none()
    if duplicate is not None:
        raise HTTPException(status_code=409, detail='Page slug already exists')
    if req.is_home:
        siblings = (
            (await db.execute(select(ProjectPage).where(ProjectPage.project_id == project_id)))
            .scalars()
            .all()
        )
        for sibling in siblings:
            sibling.is_home = False
    page = ProjectPage(
        project_id=project_id,
        slug=req.slug,
        title=req.title,
        html=req.html,
        order=req.order,
        is_home=req.is_home,
    )
    db.add(page)
    await db.flush()
    await db.refresh(page)
    return _page_to_dict(page)


@router.put('/{project_id}/pages/{page_id}')
async def update_page(
    project_id: int,
    page_id: int,
    req: PageUpdate,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Update a page's slug, title, HTML, order or home flag."""
    project = await _get_project_or_404(db, project_id)
    page = await db.get(ProjectPage, page_id)
    if page is None or page.project_id != project_id:
        raise HTTPException(status_code=404, detail='Page not found')
    if req.slug is not None and req.slug != page.slug:
        duplicate = (
            await db.execute(
                select(ProjectPage).where(
                    ProjectPage.project_id == project_id, ProjectPage.slug == req.slug
                )
            )
        ).scalar_one_or_none()
        if duplicate is not None:
            raise HTTPException(status_code=409, detail='Page slug already exists')
        old_slug = page.slug
        page.slug = req.slug
        siblings = (
            (await db.execute(select(ProjectPage).where(ProjectPage.project_id == project_id)))
            .scalars()
            .all()
        )
        for sibling in siblings:
            if sibling.id != page.id and sibling.html:
                sibling.html = rewrite_page_links(sibling.html, old_slug, req.slug)
        if project.current_code:
            project.current_code = rewrite_page_links(project.current_code, old_slug, req.slug)
        await db.execute(
            delete(QaBaseline).where(
                QaBaseline.project_id == project_id, QaBaseline.page_slug == req.slug
            )
        )
        comments = (
            (
                await db.execute(
                    select(ReviewComment).where(
                        ReviewComment.project_id == project_id,
                        ReviewComment.page_slug == old_slug,
                    )
                )
            )
            .scalars()
            .all()
        )
        for comment in comments:
            comment.page_slug = req.slug
        baselines = (
            (
                await db.execute(
                    select(QaBaseline).where(
                        QaBaseline.project_id == project_id,
                        QaBaseline.page_slug == old_slug,
                    )
                )
            )
            .scalars()
            .all()
        )
        for baseline in baselines:
            baseline.page_slug = req.slug
    if req.title is not None:
        page.title = req.title
    if req.html is not None:
        page.html = req.html
    if req.order is not None:
        page.order = req.order
    if req.is_home is not None:
        if req.is_home:
            siblings = (
                (await db.execute(select(ProjectPage).where(ProjectPage.project_id == project_id)))
                .scalars()
                .all()
            )
            for sibling in siblings:
                if sibling.id != page.id:
                    sibling.is_home = False
        page.is_home = req.is_home
    await db.flush()
    pages = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project_id)
                .order_by(ProjectPage.order.asc(), ProjectPage.id.asc())
            )
        )
        .scalars()
        .all()
    )
    _sync_home_code(project, pages)
    await db.flush()
    await db.refresh(page)
    return _page_to_dict(page)


@router.delete('/{project_id}/pages/{page_id}', status_code=204)
async def delete_page(
    project_id: int,
    page_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Delete a page from a project."""
    project = await _get_project_or_404(db, project_id)
    page = await db.get(ProjectPage, page_id)
    if page is None or page.project_id != project_id:
        raise HTTPException(status_code=404, detail='Page not found')
    await db.execute(delete(ShareLink).where(ShareLink.page_id == page_id))
    await db.execute(
        delete(QaBaseline).where(
            QaBaseline.project_id == project_id, QaBaseline.page_slug == page.slug
        )
    )
    await db.execute(
        delete(ReviewComment).where(
            ReviewComment.project_id == project_id, ReviewComment.page_slug == page.slug
        )
    )
    await db.delete(page)
    await db.flush()
    remaining = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project_id)
                .order_by(ProjectPage.order.asc(), ProjectPage.id.asc())
            )
        )
        .scalars()
        .all()
    )
    _sync_home_code(project, remaining)
    await db.flush()
    return None


# ── Project export ───────────────────────────────────────────────────────────


@router.get('/{project_id}/export')
async def export_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Download a project (metadata, versions, messages, pages) as a zip."""
    project = await _get_project_or_404(db, project_id)
    versions = (
        (
            await db.execute(
                select(ProjectVersion)
                .where(ProjectVersion.project_id == project_id)
                .order_by(ProjectVersion.version_num.asc())
            )
        )
        .scalars()
        .all()
    )
    messages = (
        (
            await db.execute(
                select(ChatMessage)
                .where(ChatMessage.project_id == project_id)
                .order_by(ChatMessage.id.asc())
            )
        )
        .scalars()
        .all()
    )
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

    payload = {
        'format': 'purl-project/1',
        'name': project.name,
        'prompt': project.prompt,
        'current_code': project.current_code,
        'session_id': project.session_id,
        'preset': project.preset,
        'design_system': parse_json_dict(project.design_system),
        'qa_report': parse_json_dict(project.qa_report),
        'site_plan': parse_json_dict(project.site_plan),
        'locked_sections': [str(item) for item in parse_json_list(project.locked_sections)],
        'brief': parse_json_dict(project.brief),
        'versions': [
            {
                'version_num': version.version_num,
                'code': version.code,
                'message': version.message,
                'created_at': version.created_at.isoformat() if version.created_at else None,
            }
            for version in versions
        ],
        'messages': [
            {
                'role': message.role,
                'content': message.content,
                'created_at': message.created_at.isoformat() if message.created_at else None,
            }
            for message in messages
        ],
        'pages': [
            {
                'slug': page.slug,
                'title': page.title,
                'html': page.html,
                'order': page.order,
                'is_home': bool(page.is_home),
            }
            for page in pages
        ],
    }

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        info = zipfile.ZipInfo('project.json', date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(info, json.dumps(payload, ensure_ascii=False, indent=2))
        if project.current_code:
            info = zipfile.ZipInfo('current.html', date_time=(2026, 1, 1, 0, 0, 0))
            archive.writestr(info, project.current_code)
        used_names: set[str] = set()
        for index, page in enumerate(pages):
            safe_slug = slugify(str(page.slug or ''), fallback=f'page-{index + 1}')
            name = unique_slug(safe_slug, used_names)
            used_names.add(name)
            info = zipfile.ZipInfo(f'pages/{name}.html', date_time=(2026, 1, 1, 0, 0, 0))
            archive.writestr(info, page.html or '')
        for version in versions:
            info = zipfile.ZipInfo(
                f'versions/v{version.version_num}.html', date_time=(2026, 1, 1, 0, 0, 0)
            )
            archive.writestr(info, version.code or '')

    filename = f'project-{project.id}.zip'
    return Response(
        content=buffer.getvalue(),
        media_type='application/zip',
        headers={'Content-Disposition': f'attachment; filename="{filename}"'},
    )
