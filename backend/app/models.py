"""Pydantic models for request/response schemas."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.constants import (
    MAX_AUTHOR_LENGTH,
    MAX_CATEGORY_LENGTH,
    MAX_CODE_LENGTH,
    MAX_DESCRIPTION_LENGTH,
    MAX_DISPLAY_NAME_LENGTH,
    MAX_FORMAT_LENGTH,
    MAX_GUEST_AUTHOR_LENGTH,
    MAX_IMAGE_BYTES,
    MAX_IMAGES,
    MAX_MIME_LENGTH,
    MAX_NAME_LENGTH,
    MAX_NOTE_LENGTH,
    MAX_PATCH_SELECTOR_LENGTH,
    MAX_PRESET_ID_LENGTH,
    MAX_SELECTOR_LENGTH,
    MAX_SHORT_CATEGORY_LENGTH,
    MAX_SLUG_LENGTH,
    MAX_TAGS,
    MAX_TEXT_LENGTH,
)

# ── Attachments ──────────────────────────────────────────────────────────────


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
    prompt: str = Field(
        ..., max_length=MAX_TEXT_LENGTH, description='User prompt describing the design'
    )
    session_id: str | None = Field(None, description='Client-generated browser session identifier')
    model: str | None = Field(None, description='Provider override in "provider:model" format')
    plan: bool = Field(False, description='Ask the model to plan before generating code')
    preset: str | None = Field(
        None, max_length=MAX_PRESET_ID_LENGTH, description='Style preset id (null = Auto)'
    )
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
    prompt: str = Field(..., max_length=MAX_TEXT_LENGTH)
    session_id: str | None = None
    model: str | None = None
    preset: str | None = Field(None, max_length=MAX_PRESET_ID_LENGTH)
    project_id: int | None = None
    design_system: dict | None = None
    auto_qa: bool | None = None
    brief: dict | None = None


class SectionRegenerateRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    section_id: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    instruction: str = Field(..., min_length=1, max_length=MAX_TEXT_LENGTH)
    model: str | None = None
    preset: str | None = Field(None, max_length=MAX_PRESET_ID_LENGTH)
    design_system: dict | None = None
    session_id: str | None = None
    project_id: int | None = None
    page_slug: str | None = Field(None, max_length=MAX_SLUG_LENGTH)


class SectionVariantsRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    section_id: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    instruction: str = Field('', max_length=MAX_TEXT_LENGTH)
    count: int = Field(3, ge=2, le=3)
    model: str | None = None
    preset: str | None = Field(None, max_length=MAX_PRESET_ID_LENGTH)
    design_system: dict | None = None
    session_id: str | None = None
    project_id: int | None = None
    brief: dict | None = None


class SectionLibraryRequest(BaseModel):
    design_system: dict | None = None
    project_id: int | None = None


class SectionInsertRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    template_id: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    after_section_id: str | None = Field(None, max_length=MAX_SLUG_LENGTH)
    design_system: dict | None = None
    project_id: int | None = None


class CustomSectionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=MAX_DISPLAY_NAME_LENGTH)
    description: str = Field('', max_length=MAX_DESCRIPTION_LENGTH)
    category: str = Field('custom', max_length=MAX_SHORT_CATEGORY_LENGTH)
    html: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)


class ContentEdit(BaseModel):
    selector: str = Field(..., min_length=1, max_length=MAX_SELECTOR_LENGTH)
    text: str = Field('', max_length=MAX_TEXT_LENGTH)


class ContentExtractRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)


class ContentApplyRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    edits: list[ContentEdit] = Field(default_factory=list, max_length=250)


class PatchRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    selector: str = Field(..., min_length=1, max_length=MAX_PATCH_SELECTOR_LENGTH)
    changes: dict = Field(default_factory=dict)


class SectionReorderRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    order: list[str] = Field(default_factory=list, max_length=100)


class SectionTransferRequest(BaseModel):
    source_code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    target_code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    section_id: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    target_index: int | None = Field(None, ge=0, le=100)


class AutoFixRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)


class QaRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    design_system: dict | None = None
    model: str | None = None
    use_browser: bool | None = None
    use_vision: bool | None = None
    screenshots: bool = False


class QaBrowserRequest(BaseModel):
    code: str | None = Field(None, max_length=MAX_CODE_LENGTH)
    page_slug: str | None = Field(None, max_length=MAX_SLUG_LENGTH)
    update_baseline: bool = False


class DesignSystemExtractRequest(BaseModel):
    url: str | None = Field(None, max_length=MAX_TEXT_LENGTH)
    code: str | None = Field(None, max_length=MAX_CODE_LENGTH)
    name: str | None = Field(None, max_length=MAX_DISPLAY_NAME_LENGTH)


class DesignSystemImportRequest(BaseModel):
    payload: dict = Field(..., description='Figma Variables / Tokens Studio JSON document')


class DesignSystemCssImportRequest(BaseModel):
    css: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)


class DesignSystemUpdate(BaseModel):
    design_system: dict


class ImportUrlRequest(BaseModel):
    url: str = Field(..., min_length=4, max_length=MAX_TEXT_LENGTH)


class PresentationExportRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    format: Literal['png', 'pdf'] = 'png'
    full_page: bool = True


class ExportRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=MAX_CODE_LENGTH)
    format: str = Field('react', max_length=MAX_FORMAT_LENGTH)
    model: str | None = None
    design_system: dict | None = None
    project_id: int | None = None
    verify_build: bool = False


class DiffRequest(BaseModel):
    old_code: str = Field('', max_length=MAX_CODE_LENGTH)
    new_code: str = Field('', max_length=MAX_CODE_LENGTH)


class ShareCreateRequest(BaseModel):
    page_slug: str | None = Field(None, max_length=MAX_SLUG_LENGTH)
    version_id: int | None = Field(None, ge=1)
    expires_in_hours: int | None = Field(None, ge=1, le=24 * 365)


class PageReorderRequest(BaseModel):
    slugs: list[str] = Field(default_factory=list, max_length=100)


class PageSectionTransferRequest(BaseModel):
    source_slug: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    target_slug: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    section_id: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    target_index: int | None = Field(None, ge=0, le=100)


class PageSectionSyncRequest(BaseModel):
    source_slug: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    section_id: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    target_slugs: list[str] | None = Field(None, max_length=100)


class PluginInstallRequest(BaseModel):
    manifest: dict


class TemplateSaveRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=MAX_DISPLAY_NAME_LENGTH)
    description: str = Field('', max_length=MAX_DESCRIPTION_LENGTH)
    category: str = Field('landing', max_length=MAX_CATEGORY_LENGTH)
    tags: list[str] = Field(default_factory=list, max_length=MAX_TAGS)


class PresetFromProjectRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=MAX_DISPLAY_NAME_LENGTH)
    description: str = Field('', max_length=MAX_DESCRIPTION_LENGTH)


class TemplateUseRequest(BaseModel):
    session_id: str | None = None
    name: str | None = Field(None, max_length=MAX_DISPLAY_NAME_LENGTH)


class CustomPresetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=MAX_DISPLAY_NAME_LENGTH)
    description: str = Field('', max_length=MAX_DESCRIPTION_LENGTH)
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
    slug: str = Field(..., min_length=1, max_length=MAX_SLUG_LENGTH)
    title: str = Field('Page', max_length=MAX_NAME_LENGTH)
    html: str = ''
    order: int = 0
    is_home: bool = False

    _check_slug = field_validator('slug')(validate_page_slug)


class PageUpdate(BaseModel):
    slug: str | None = Field(None, min_length=1, max_length=MAX_SLUG_LENGTH)
    title: str | None = Field(None, max_length=MAX_NAME_LENGTH)
    html: str | None = None
    order: int | None = None
    is_home: bool | None = None

    _check_slug = field_validator('slug')(validate_page_slug)


class EnhancePromptRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=MAX_TEXT_LENGTH)
    model: str | None = None
    session_id: str | None = None


class ReactExportRequest(BaseModel):
    code: str = Field(
        ...,
        min_length=1,
        max_length=MAX_CODE_LENGTH,
        description='Single-file HTML page to convert',
    )
    model: str | None = Field(None, description='Provider override in "provider:model" format')


class IterateRequest(BaseModel):
    session_id: str | None = None
    message: str = Field(..., max_length=MAX_TEXT_LENGTH)
    current_code: str
    history: list[ChatMessage] = Field(default_factory=list)
    model: str | None = Field(None, description='Provider override in "provider:model" format')
    plan: bool = Field(False, description='Ask the model to plan before generating code')
    preset: str | None = Field(
        None, max_length=MAX_PRESET_ID_LENGTH, description='Style preset id (null = Auto)'
    )
    images: list[str] = Field(
        default_factory=list, description='Base64 data URLs for multimodal input'
    )
    selected_element: str | None = Field(
        None, description='Element the user clicked for iteration context'
    )
    project_id: int | None = Field(None, description='Project the iteration belongs to')
    page_slug: str | None = Field(
        None, max_length=MAX_SLUG_LENGTH, description='Page the iteration belongs to'
    )
    section_id: str | None = Field(
        None, max_length=MAX_SLUG_LENGTH, description='Regenerate only this section'
    )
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
    preset: str | None = Field(None, max_length=MAX_PRESET_ID_LENGTH, description='Style preset id')
    design_system: dict | None = None
    qa_report: dict | None = None
    site_plan: dict | None = None
    locked_sections: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    favorite: bool = False
    brief: dict | None = None


class ProjectUpdate(BaseModel):
    name: str | None = None
    prompt: str | None = None
    current_code: str | None = None
    preset: str | None = Field(None, max_length=MAX_PRESET_ID_LENGTH, description='Style preset id')
    design_system: dict | None = None
    qa_report: dict | None = None
    site_plan: dict | None = None
    locked_sections: list[str] | None = None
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
    prompt: str = Field(..., min_length=1, max_length=MAX_TEXT_LENGTH)
    count: int = Field(3, ge=2, le=4)
    session_id: str | None = None
    model: str | None = None
    preset: str | None = Field(None, max_length=MAX_PRESET_ID_LENGTH)
    project_id: int | None = None
    design_system: dict | None = None
    brief: dict | None = None


class ReviewCommentCreate(BaseModel):
    page_slug: str = Field('', max_length=MAX_SLUG_LENGTH)
    version_id: int | None = None
    x: float = Field(50.0, ge=0, le=100)
    y: float = Field(50.0, ge=0, le=100)
    selector: str | None = Field(None, max_length=MAX_SELECTOR_LENGTH)
    text: str = Field(..., min_length=1, max_length=MAX_TEXT_LENGTH)
    author: str = Field('Designer', max_length=MAX_AUTHOR_LENGTH)
    severity: Literal['low', 'medium', 'high'] = 'medium'
    category: str = Field('general', max_length=MAX_SHORT_CATEGORY_LENGTH)


class ReviewCommentUpdate(BaseModel):
    text: str | None = Field(None, min_length=1, max_length=MAX_TEXT_LENGTH)
    status: Literal['open', 'resolved'] | None = None
    severity: Literal['low', 'medium', 'high'] | None = None
    category: str | None = Field(None, max_length=MAX_SHORT_CATEGORY_LENGTH)


class PublicReviewCommentCreate(BaseModel):
    page_slug: str = Field('', max_length=MAX_SLUG_LENGTH)
    x: float = Field(50.0, ge=0, le=100)
    y: float = Field(50.0, ge=0, le=100)
    text: str = Field(..., min_length=1, max_length=1000)
    author: str = Field('Guest', max_length=MAX_GUEST_AUTHOR_LENGTH)
    severity: Literal['low', 'medium', 'high'] = 'medium'
    category: str = Field('general', max_length=MAX_SHORT_CATEGORY_LENGTH)


class AssetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=MAX_NAME_LENGTH)
    mime: str = Field('image/png', max_length=MAX_MIME_LENGTH)
    data_url: str = Field(..., min_length=1)
    width: int | None = Field(None, ge=0, le=100000)
    height: int | None = Field(None, ge=0, le=100000)
    note: str | None = Field(None, max_length=MAX_NOTE_LENGTH)
    kind: Literal['asset', 'reference'] = 'asset'

    @field_validator('data_url')
    @classmethod
    def _validate_data_url(cls, value: str) -> str:
        if not value.startswith('data:'):
            raise ValueError('Asset must be a data URL')
        if len(value) > 8 * 1024 * 1024:
            raise ValueError('Asset is too large (max 8 MB data URL)')
        return value
