"""Async SQLAlchemy engine, session, and ORM models."""

import uuid
from collections.abc import AsyncGenerator
from datetime import UTC, datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    inspect,
    text,
)
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, relationship

from app.config import settings

# ── Engine & Session ─────────────────────────────────────────────────────────

engine = create_async_engine(settings.database_url, echo=False)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession]:  # type: ignore[misc]
    """FastAPI dependency yielding an async database session."""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Create all tables on startup, then apply lightweight schema migrations."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # create_all never alters an existing table, so additive columns such as
        # ``projects.preset`` need an explicit, inspector-based migration.
        await conn.run_sync(migrate_projects_table)
        await conn.run_sync(migrate_schema)


def migrate_projects_table(sync_conn: Connection) -> None:
    """Add post-initial columns to ``projects`` on already-existing databases.

    Dialect-safe: relies on SQLAlchemy's inspector rather than SQLite PRAGMA.
    No-op when the table is missing (fresh DB handled by ``create_all``) or the
    column already exists.
    """
    inspector = inspect(sync_conn)
    if 'projects' not in inspector.get_table_names():
        return
    columns = {column['name'] for column in inspector.get_columns('projects')}
    additions = {
        'preset': 'VARCHAR(32)',
        'design_system': 'TEXT',
        'qa_report': 'TEXT',
        'site_plan': 'TEXT',
        'locked_sections': 'TEXT',
        'redirects': 'TEXT',
        'quality_gate': 'TEXT',
        'tags': 'TEXT',
        'favorite': 'BOOLEAN DEFAULT 0',
        'brief': 'TEXT',
    }
    for name, ddl in additions.items():
        if name not in columns:
            sync_conn.execute(text(f'ALTER TABLE projects ADD COLUMN {name} {ddl}'))


def migrate_schema(sync_conn: Connection) -> None:
    """Add post-initial columns to tables introduced after the first release."""
    inspector = inspect(sync_conn)
    tables = set(inspector.get_table_names())
    additions: dict[str, dict[str, str]] = {
        'share_links': {'version_id': 'INTEGER', 'custom_domain': 'VARCHAR(255)'},
        'templates': {'custom': 'BOOLEAN DEFAULT 0', 'source_project_id': 'INTEGER'},
        'deployments': {
            'site_id': 'VARCHAR(120)',
            'deploy_id': 'VARCHAR(120)',
            'commit_sha': 'VARCHAR(80)',
            'repo': 'VARCHAR(200)',
            'branch': 'VARCHAR(120)',
            'version_id': 'INTEGER',
        },
        'plugins': {'enabled': 'BOOLEAN DEFAULT 1', 'builtin': 'BOOLEAN DEFAULT 0'},
        'assets': {'note': 'TEXT', 'kind': "VARCHAR(20) DEFAULT 'asset'"},
        'review_comments': {
            'severity': "VARCHAR(16) DEFAULT 'medium'",
            'category': "VARCHAR(32) DEFAULT 'general'",
        },
    }
    for table, columns in additions.items():
        if table not in tables:
            continue
        existing = {column['name'] for column in inspector.get_columns(table)}
        for name, ddl in columns.items():
            if name not in existing:
                sync_conn.execute(text(f'ALTER TABLE {table} ADD COLUMN {name} {ddl}'))


# ── Base ─────────────────────────────────────────────────────────────────────


class Base(DeclarativeBase):
    pass


# ── Helpers ──────────────────────────────────────────────────────────────────


def _utcnow() -> datetime:
    return datetime.now(UTC)


def _uuid() -> str:
    return uuid.uuid4().hex[:12]


# ── Project ──────────────────────────────────────────────────────────────────


class Project(Base):
    __tablename__ = 'projects'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), default='Untitled')
    session_id = Column(String(50), nullable=True, index=True)
    prompt = Column(Text, nullable=True)
    current_code = Column(Text, nullable=True)
    preset = Column(String(32), nullable=True)
    design_system = Column(Text, nullable=True)
    qa_report = Column(Text, nullable=True)
    site_plan = Column(Text, nullable=True)
    locked_sections = Column(Text, nullable=True)
    redirects = Column(Text, nullable=True)
    quality_gate = Column(Text, nullable=True)
    tags = Column(Text, nullable=True)
    favorite = Column(Boolean, nullable=False, default=False)
    brief = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)

    versions = relationship(
        'ProjectVersion', back_populates='project', cascade='all, delete-orphan'
    )
    messages = relationship('ChatMessage', back_populates='project', cascade='all, delete-orphan')
    pages = relationship('ProjectPage', back_populates='project', cascade='all, delete-orphan')
    comments = relationship('ReviewComment', back_populates='project', cascade='all, delete-orphan')
    assets = relationship('Asset', back_populates='project', cascade='all, delete-orphan')

    def __repr__(self) -> str:
        return f'<Project id={self.id} name={self.name!r}>'


# ── ProjectVersion ───────────────────────────────────────────────────────────


class ProjectVersion(Base):
    __tablename__ = 'project_versions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False)
    version_num = Column(Integer, nullable=False)
    code = Column(Text, nullable=True)
    message = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow)

    project = relationship('Project', back_populates='versions')

    def __repr__(self) -> str:
        return f'<ProjectVersion id={self.id} project={self.project_id} v{self.version_num}>'


# ── ChatMessage ──────────────────────────────────────────────────────────────


class ChatMessage(Base):
    __tablename__ = 'chat_messages'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    role = Column(String(16), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)

    project = relationship('Project', back_populates='messages')


# ── ProjectPage ──────────────────────────────────────────────────────────────


class ProjectPage(Base):
    __tablename__ = 'project_pages'
    __table_args__ = (UniqueConstraint('project_id', 'slug', name='uq_project_page_slug'),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    slug = Column(String(80), nullable=False)
    title = Column(String(255), nullable=False, default='Page')
    html = Column(Text, nullable=True)
    order = Column(Integer, nullable=False, default=0)
    is_home = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)

    project = relationship('Project', back_populates='pages')


# ── ShareLink ────────────────────────────────────────────────────────────────


class ShareLink(Base):
    __tablename__ = 'share_links'

    id = Column(Integer, primary_key=True, autoincrement=True)
    token = Column(String(64), nullable=False, unique=True, index=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    page_id = Column(Integer, ForeignKey('project_pages.id'), nullable=True)
    version_id = Column(Integer, ForeignKey('project_versions.id'), nullable=True)
    custom_domain = Column(String(255), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    views = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), default=_utcnow)


# ── Template ─────────────────────────────────────────────────────────────────


class Template(Base):
    __tablename__ = 'templates'

    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String(80), nullable=False, unique=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(64), nullable=True)
    tags = Column(Text, nullable=True)
    preset = Column(String(32), nullable=True)
    prompt = Column(Text, nullable=True)
    html = Column(Text, nullable=False)
    custom = Column(Boolean, nullable=False, default=False)
    source_project_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow)


# ── CustomPreset ─────────────────────────────────────────────────────────────


class CustomPreset(Base):
    __tablename__ = 'custom_presets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String(64), nullable=False, unique=True, index=True)
    name = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)
    swatch = Column(Text, nullable=True)
    fragment = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)


# ── QA baselines ─────────────────────────────────────────────────────────────


class QaBaseline(Base):
    __tablename__ = 'qa_baselines'
    __table_args__ = (
        UniqueConstraint('project_id', 'page_slug', 'viewport', name='uq_qa_baseline'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    page_slug = Column(String(80), nullable=False, default='')
    viewport = Column(String(32), nullable=False)
    image = Column(Text, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


# ── Plugins ──────────────────────────────────────────────────────────────────


class Plugin(Base):
    __tablename__ = 'plugins'

    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String(80), nullable=False, unique=True, index=True)
    name = Column(String(160), nullable=False)
    version = Column(String(40), nullable=False, default='1.0.0')
    description = Column(Text, nullable=True)
    manifest = Column(Text, nullable=False)
    preset_slugs = Column(Text, nullable=True)
    template_slugs = Column(Text, nullable=True)
    enabled = Column(Boolean, nullable=False, default=True)
    builtin = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)


# ── Custom domains ───────────────────────────────────────────────────────────


class CustomDomain(Base):
    __tablename__ = 'custom_domains'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    domain = Column(String(255), nullable=False, unique=True, index=True)
    token = Column(String(80), nullable=False)
    verified = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)


# ── Deployment ───────────────────────────────────────────────────────────────


class Deployment(Base):
    __tablename__ = 'deployments'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    provider = Column(String(32), nullable=False)
    url = Column(Text, nullable=True)
    status = Column(String(32), nullable=False, default='ok')
    site_id = Column(String(120), nullable=True)
    deploy_id = Column(String(120), nullable=True)
    commit_sha = Column(String(80), nullable=True)
    repo = Column(String(200), nullable=True)
    branch = Column(String(120), nullable=True)
    version_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow)


# ── Review comments ──────────────────────────────────────────────────────────


class ReviewComment(Base):
    __tablename__ = 'review_comments'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    page_slug = Column(String(80), nullable=False, default='')
    version_id = Column(Integer, nullable=True)
    x = Column(Float, nullable=False, default=50.0)
    y = Column(Float, nullable=False, default=50.0)
    selector = Column(String(500), nullable=True)
    text = Column(Text, nullable=False)
    author = Column(String(120), nullable=False, default='Designer')
    status = Column(String(16), nullable=False, default='open')
    severity = Column(String(16), nullable=False, default='medium')
    category = Column(String(32), nullable=False, default='general')
    created_at = Column(DateTime(timezone=True), default=_utcnow)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)

    project = relationship('Project', back_populates='comments')


# ── Assets ───────────────────────────────────────────────────────────────────


class Asset(Base):
    __tablename__ = 'assets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    mime = Column(String(120), nullable=False, default='image/png')
    data_url = Column(Text, nullable=False)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    note = Column(Text, nullable=True)
    kind = Column(String(20), nullable=False, default='asset')
    created_at = Column(DateTime(timezone=True), default=_utcnow)

    project = relationship('Project', back_populates='assets')


# ── Custom sections ──────────────────────────────────────────────────────────


class CustomSection(Base):
    __tablename__ = 'custom_sections'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    name = Column(String(120), nullable=False)
    description = Column(String(300), nullable=False, default='')
    category = Column(String(32), nullable=False, default='custom')
    html = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)


# ── CacheEntry ───────────────────────────────────────────────────────────────


class CacheEntry(Base):
    """Persistent generated-HTML cache row.

    ``expires_at`` / ``created_at`` are epoch seconds (floats) so TTL math stays
    simple and free of timezone pitfalls across SQLite and Python.
    """

    __tablename__ = 'cache_entries'

    key = Column(String(128), primary_key=True)
    value = Column(Text, nullable=False)
    expires_at = Column(Float, nullable=False, index=True)
    created_at = Column(Float, nullable=False)

    def __repr__(self) -> str:
        return f'<CacheEntry key={self.key!r} expires_at={self.expires_at}>'
