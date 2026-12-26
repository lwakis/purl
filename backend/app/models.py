"""Pydantic models for request/response schemas."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

# ── Attachments ──────────────────────────────────────────────────────────────

MAX_IMAGES = 8
MAX_IMAGE_BYTES = 5 * 1024 * 1024


def validate_images(value: list[str]) -> list[str]:
    """Validate multimodal image attachments (base64 data URLs).

    Mirrors the client-side limits enforced in ``ChatPanel.tsx`` so direct
    API callers meet the same contract: at most ``MAX_IMAGES`` entries, each
    an ``image/*`` data URL no larger than ``MAX_IMAGE_BYTES`` once decoded.
    """
    if len(value) > MAX_IMAGES:
        raise ValueError(f'At most {MAX_IMAGES} images are allowed')
    for url in value:
        prefix, sep, raw = url.partition(',')
        if not sep or not raw or not prefix.startswith('data:image/'):
            raise ValueError('Each image must be a data:image/* URL')
        # Decoded size without allocating the payload: every group of 4 base64
        # chars encodes 3 bytes; each trailing '=' marks one byte less.
        decoded = (len(raw) // 4) * 3 - raw[-2:].count('=')
        if decoded > MAX_IMAGE_BYTES:
            raise ValueError(f'Each image must be at most {MAX_IMAGE_BYTES} bytes after decoding')
    return value


# ── Generation ───────────────────────────────────────────────────────────────


class GenerateRequest(BaseModel):
    prompt: str = Field(..., max_length=2000, description='User prompt describing the design')
    session_id: str | None = Field(None, description='Client-generated browser session identifier')
    model: str | None = Field(None, description='Provider override in "provider:model" format')
    plan: bool = Field(False, description='Ask the model to plan before generating code')
    preset: str | None = Field(None, max_length=32, description='Style preset id (null = Auto)')
    images: list[str] = Field(
        default_factory=list, description='Base64 data URLs for multimodal input'
    )
    project_id: int | None = Field(None, description='Project to attach the result to')
    design_system: dict | None = Field(None, description='Design-system tokens to apply')
    auto_qa: bool | None = Field(None, description='Run automated QA after generation')
    use_browser: bool | None = Field(None, description='Use headless browser QA checks')
    use_vision: bool | None = Field(None, description='Use vision critique on the screenshot')
    structured: bool | None = Field(None, description='Use the structured spec/QA pipeline')
    brief: dict | None = Field(None, description='Structured design brief / art direction')

    _check_images = field_validator('images')(validate_images)


class SiteGenerateRequest(BaseModel):
    prompt: str = Field(..., max_length=2000)
    session_id: str | None = None
    model: str | None = None
    preset: str | None = Field(None, max_length=32)
    project_id: int | None = None
    design_system: dict | None = None
    auto_qa: bool | None = None
    brief: dict | None = None


class SectionRegenerateRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)
    section_id: str = Field(..., min_length=1, max_length=80)
    instruction: str = Field(..., min_length=1, max_length=2000)
    model: str | None = None
    preset: str | None = Field(None, max_length=32)
    design_system: dict | None = None
    session_id: str | None = None
    project_id: int | None = None


class SectionVariantsRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)
    section_id: str = Field(..., min_length=1, max_length=80)
    instruction: str = Field('', max_length=2000)
    count: int = Field(3, ge=2, le=3)
    model: str | None = None
    preset: str | None = Field(None, max_length=32)
    design_system: dict | None = None
    session_id: str | None = None
    project_id: int | None = None
    brief: dict | None = None


class SectionLibraryRequest(BaseModel):
    design_system: dict | None = None
    project_id: int | None = None


class SectionInsertRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)
    template_id: str = Field(..., min_length=1, max_length=80)
    after_section_id: str | None = Field(None, max_length=80)
    design_system: dict | None = None
    project_id: int | None = None


class CustomSectionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str = Field('', max_length=300)
    category: str = Field('custom', max_length=32)
    html: str = Field(..., min_length=1, max_length=200_000)


class ContentEdit(BaseModel):
    selector: str = Field(..., min_length=1, max_length=500)
    text: str = Field('', max_length=2000)


class ContentExtractRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)


class ContentApplyRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)
    edits: list[ContentEdit] = Field(default_factory=list, max_length=250)


class PatchRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)
    selector: str = Field(..., min_length=1, max_length=300)
    changes: dict = Field(default_factory=dict)


class SectionReorderRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)
    order: list[str] = Field(default_factory=list, max_length=100)


class SectionTransferRequest(BaseModel):
    source_code: str = Field(..., min_length=1, max_length=200_000)
    target_code: str = Field(..., min_length=1, max_length=200_000)
    section_id: str = Field(..., min_length=1, max_length=80)
    target_index: int | None = Field(None, ge=0, le=100)


class AutoFixRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)


class QaRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)
    design_system: dict | None = None
    model: str | None = None
    use_browser: bool | None = None
    use_vision: bool | None = None
    screenshots: bool = False


class QaBrowserRequest(BaseModel):
    code: str | None = Field(None, max_length=200_000)
    page_slug: str | None = Field(None, max_length=80)
    update_baseline: bool = False


class DesignSystemExtractRequest(BaseModel):
    url: str | None = Field(None, max_length=2000)
    code: str | None = Field(None, max_length=200_000)
    name: str | None = Field(None, max_length=120)


class DesignSystemImportRequest(BaseModel):
    payload: dict = Field(..., description='Figma Variables / Tokens Studio JSON document')


class DesignSystemCssImportRequest(BaseModel):
    css: str = Field(..., min_length=1, max_length=200_000)


class DesignSystemUpdate(BaseModel):
    design_system: dict


class ImportUrlRequest(BaseModel):
    url: str = Field(..., min_length=4, max_length=2000)


class PresentationExportRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)
    format: Literal['png', 'pdf'] = 'png'
    full_page: bool = True


class DeckPage(BaseModel):
    title: str = Field('Page', max_length=200)
    html: str = Field(..., min_length=1, max_length=200_000)


class PresentationDeckRequest(BaseModel):
    pages: list[DeckPage] = Field(..., min_length=1, max_length=50)


class ExportRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=200_000)
    format: str = Field('react', max_length=32)
    model: str | None = None
    design_system: dict | None = None
    project_id: int | None = None
    verify_build: bool = False
    force: bool = False


class DiffRequest(BaseModel):
    old_code: str = Field('', max_length=200_000)
    new_code: str = Field('', max_length=200_000)


class ShareCreateRequest(BaseModel):
    page_slug: str | None = Field(None, max_length=80)
    version_id: int | None = Field(None, ge=1)
    expires_in_hours: int | None = Field(None, ge=1, le=24 * 365)
    domain_id: int | None = Field(None, ge=1)


class DeployRequest(BaseModel):
    provider: Literal['netlify', 'github_pages'] = 'netlify'
    page_slug: str | None = Field(None, max_length=80)
    site_id: str | None = Field(None, max_length=120)
    repo: str | None = Field(None, max_length=200)
    all_pages: bool = False
    force: bool = False


class QualityGateUpdate(BaseModel):
    enabled: bool = False
    block_on_error: bool = True
    max_weight_kb: int | None = Field(None, ge=1, le=100_000)
    max_lcp_ms: int | None = Field(None, ge=1, le=120_000)
    max_cls: float | None = Field(None, ge=0, le=10)
    max_requests: int | None = Field(None, ge=1, le=10_000)
    fail_on_categories: list[str] = Field(default_factory=list, max_length=20)


class QualityGateEvaluateRequest(BaseModel):
    code: str | None = Field(None, max_length=200_000)
    use_browser: bool | None = None


class SiteStructureUpdate(BaseModel):
    redirects: list[dict] | None = None
    page_order: list[str] | None = None
    home_slug: str | None = Field(None, max_length=80)


class PageReorderRequest(BaseModel):
    slugs: list[str] = Field(default_factory=list, max_length=100)


class PageSectionTransferRequest(BaseModel):
    source_slug: str = Field(..., min_length=1, max_length=80)
    target_slug: str = Field(..., min_length=1, max_length=80)
    section_id: str = Field(..., min_length=1, max_length=80)
    target_index: int | None = Field(None, ge=0, le=100)


class PageSectionSyncRequest(BaseModel):
    source_slug: str = Field(..., min_length=1, max_length=80)
    section_id: str = Field(..., min_length=1, max_length=80)
    target_slugs: list[str] | None = Field(None, max_length=100)


class PluginInstallRequest(BaseModel):
    manifest: dict


class DomainCreateRequest(BaseModel):
    domain: str = Field(..., min_length=3, max_length=255)


class TemplateSaveRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str = Field('', max_length=300)
    category: str = Field('landing', max_length=64)
    tags: list[str] = Field(default_factory=list, max_length=10)


class PresetFromProjectRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str = Field('', max_length=300)


class TemplateUseRequest(BaseModel):
    session_id: str | None = None
    name: str | None = Field(None, max_length=120)


class CustomPresetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str = Field('', max_length=300)
    swatch: list[str] = Field(default_factory=list, max_length=3)
    fragment: str = Field(..., min_length=10, max_length=4000)


class ChatMessageCreate(BaseModel):
    role: Literal['user', 'assistant']
    content: str = Field(..., min_length=1, max_length=20_000)


_SLUG_RE = re.compile(r'^[a-z0-9][a-z0-9-]{0,79}$')


def validate_page_slug(value: str | None) -> str | None:
    if value is None:
        return value
    cleaned = value.strip()
    if not _SLUG_RE.fullmatch(cleaned):
        raise ValueError('Slug must contain lowercase letters, digits and hyphens')
    return cleaned


class PageCreate(BaseModel):
    slug: str = Field(..., min_length=1, max_length=80)
    title: str = Field('Page', max_length=255)
    html: str = ''
    order: int = 0
    is_home: bool = False

    _check_slug = field_validator('slug')(validate_page_slug)


class PageUpdate(BaseModel):
    slug: str | None = Field(None, min_length=1, max_length=80)
    title: str | None = Field(None, max_length=255)
    html: str | None = None
    order: int | None = None
    is_home: bool | None = None

    _check_slug = field_validator('slug')(validate_page_slug)


class EnhancePromptRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=2000)
    model: str | None = None
    session_id: str | None = None


class ReactExportRequest(BaseModel):
    code: str = Field(
        ..., min_length=1, max_length=200_000, description='Single-file HTML page to convert'
    )
    model: str | None = Field(None, description='Provider override in "provider:model" format')


class IterateRequest(BaseModel):
    session_id: str | None = None
    message: str = Field(..., max_length=2000)
    current_code: str
    history: list[ChatMessage] = Field(default_factory=list)
    model: str | None = Field(None, description='Provider override in "provider:model" format')
    plan: bool = Field(False, description='Ask the model to plan before generating code')
    preset: str | None = Field(None, max_length=32, description='Style preset id (null = Auto)')
    images: list[str] = Field(
        default_factory=list, description='Base64 data URLs for multimodal input'
    )
    selected_element: str | None = Field(
        None, description='Element the user clicked for iteration context'
    )
    project_id: int | None = Field(None, description='Project the iteration belongs to')
    section_id: str | None = Field(None, max_length=80, description='Regenerate only this section')
    design_system: dict | None = Field(None, description='Design-system tokens to apply')
    auto_qa: bool | None = Field(None, description='Run automated QA after iteration')
    use_browser: bool | None = Field(None, description='Use headless browser QA checks')
    structured: bool | None = Field(None, description='Use the structured pipeline')
    brief: dict | None = Field(None, description='Structured design brief / art direction')

    _check_images = field_validator('images')(validate_images)


class ChatMessage(BaseModel):
    role: Literal['user', 'assistant']
    content: str


# ── API responses ────────────────────────────────────────────────────────────


class GenerateResponse(BaseModel):
    session_id: str | None = None
    event_type: str
    data: str


class PresetInfo(BaseModel):
    """Public metadata for a curated style preset (never the fragment)."""

    id: str
    name: dict[str, str]
    description: dict[str, str]
    swatch: list[str]


class PresetListResponse(BaseModel):
    """Envelope returned by ``GET /api/presets``."""

    presets: list[PresetInfo]


class ProjectResponse(BaseModel):
    id: int
    name: str
    prompt: str | None = None
    current_code: str | None = None
    session_id: str | None = None
    preset: str | None = None
    design_system: dict | None = None
    qa_report: dict | None = None
    site_plan: dict | None = None
    locked_sections: list[str] = Field(default_factory=list)
    redirects: list[dict] = Field(default_factory=list)
    quality_gate: dict | None = None
    tags: list[str] = Field(default_factory=list)
    favorite: bool = False
    brief: dict | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {'from_attributes': True}


class ProjectVersionResponse(BaseModel):
    id: int
    project_id: int
    version_num: int
    code: str | None = None
    message: str | None = None
    created_at: datetime | None = None

    model_config = {'from_attributes': True}


class PaginatedProjects(BaseModel):
    """Paginated project listing envelope returned by ``GET /api/projects``.

    Carries the page slice plus the total number of matching projects so the
    client can render paging without a separate count request.
    """

    items: list[ProjectResponse]
    total: int
    page: int
    page_size: int


class ProjectCreate(BaseModel):
    name: str = 'Untitled'
    prompt: str | None = None
    current_code: str | None = None
    session_id: str | None = None
    preset: str | None = Field(None, max_length=32, description='Style preset id')
    design_system: dict | None = None
    qa_report: dict | None = None
    site_plan: dict | None = None
    locked_sections: list[str] = Field(default_factory=list)
    redirects: list[dict] = Field(default_factory=list)
    quality_gate: dict | None = None
    tags: list[str] = Field(default_factory=list)
    favorite: bool = False
    brief: dict | None = None


class ProjectUpdate(BaseModel):
    name: str | None = None
    prompt: str | None = None
    current_code: str | None = None
    preset: str | None = Field(None, max_length=32, description='Style preset id')
    design_system: dict | None = None
    qa_report: dict | None = None
    site_plan: dict | None = None
    locked_sections: list[str] | None = None
    redirects: list[dict] | None = None
    quality_gate: dict | None = None
    tags: list[str] | None = None
    favorite: bool | None = None
    brief: dict | None = None


class ProjectVersionCreate(BaseModel):
    code: str
    message: str | None = None


class DuplicateProjectRequest(BaseModel):
    name: str | None = None


class BranchFromVersionRequest(BaseModel):
    name: str | None = None


# ── Design platform: variants, review comments, assets ───────────────────────


class VariantRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=2000)
    count: int = Field(3, ge=2, le=4)
    session_id: str | None = None
    model: str | None = None
    preset: str | None = Field(None, max_length=32)
    project_id: int | None = None
    design_system: dict | None = None
    brief: dict | None = None


class ReviewCommentCreate(BaseModel):
    page_slug: str = Field('', max_length=80)
    version_id: int | None = None
    x: float = Field(50.0, ge=0, le=100)
    y: float = Field(50.0, ge=0, le=100)
    selector: str | None = Field(None, max_length=500)
    text: str = Field(..., min_length=1, max_length=2000)
    author: str = Field('Designer', max_length=120)
    severity: Literal['low', 'medium', 'high'] = 'medium'
    category: str = Field('general', max_length=32)


class ReviewCommentUpdate(BaseModel):
    text: str | None = Field(None, min_length=1, max_length=2000)
    status: Literal['open', 'resolved'] | None = None
    severity: Literal['low', 'medium', 'high'] | None = None
    category: str | None = Field(None, max_length=32)


class PublicReviewCommentCreate(BaseModel):
    page_slug: str = Field('', max_length=80)
    x: float = Field(50.0, ge=0, le=100)
    y: float = Field(50.0, ge=0, le=100)
    text: str = Field(..., min_length=1, max_length=1000)
    author: str = Field('Guest', max_length=80)
    severity: Literal['low', 'medium', 'high'] = 'medium'
    category: str = Field('general', max_length=32)


class AssetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    mime: str = Field('image/png', max_length=120)
    data_url: str = Field(..., min_length=1)
    width: int | None = Field(None, ge=0, le=100000)
    height: int | None = Field(None, ge=0, le=100000)
    note: str | None = Field(None, max_length=500)
    kind: Literal['asset', 'reference'] = 'asset'

    @field_validator('data_url')
    @classmethod
    def _validate_data_url(cls, value: str) -> str:
        if not value.startswith('data:'):
            raise ValueError('Asset must be a data URL')
        if len(value) > 8 * 1024 * 1024:
            raise ValueError('Asset is too large (max 8 MB data URL)')
        return value
