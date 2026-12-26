"""Structured generation pipeline: spec → design system → code → QA → repair.

The legacy one-shot path still exists in :mod:`app.services.llm_service`; this
module wraps it with explicit stages so the product can show a plan/spec, lock
design tokens, validate the result and repair it automatically.

SSE event sequence for a fresh generation:

    analysis → design → spec → [plan] → design_system → code* → qa → [repair] → complete

Mock mode keeps the handcrafted preset pages and runs static QA only (fast,
offline, deterministic). Browser QA and auto-repair run only with a ready
provider unless explicitly requested.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
from collections.abc import AsyncGenerator, Sequence

from bs4 import BeautifulSoup
from pydantic import BaseModel, Field, ValidationError

from app.config import settings
from app.recipes import detect_recipe
from app.services.design_system_service import (
    design_system_prompt_block,
    normalize_design_system,
)
from app.services.llm_service import (
    _generate_code,
    _iterate_code,
    _sse_event,
    _stream_llm_complete,
    _strip_code_fences,
    finalize_html,
    resolve_provider,
    stream_plan,
)
from app.services.mock_provider import detect_lang, status_texts
from app.services.plugin_service import plugin_prompt_block
from app.services.prompt_service import build_system_prompt
from app.services.qa_service import qa_prompt_block, run_qa
from app.services.section_service import preserve_locked_sections, replace_section, split_sections
from app.services.token_usage import UsageAccumulator, usage_store

logger = logging.getLogger(__name__)


# ── Spec models ──────────────────────────────────────────────────────────────


class SectionSpec(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    type: str = Field(default='content', max_length=64)
    title: str = Field(default='Section', max_length=160)
    purpose: str = Field(default='', max_length=400)
    content: str = Field(default='', max_length=600)


class PageSpec(BaseModel):
    page_type: str = Field(default='content', max_length=64)
    title: str = Field(default='Page', max_length=200)
    language: str = Field(default='en', max_length=16)
    brand: str = Field(default='Brand', max_length=120)
    audience: str = Field(default='', max_length=300)
    goal: str = Field(default='', max_length=300)
    layout: str = Field(default='', max_length=200)
    sections: list[SectionSpec] = Field(default_factory=list, max_length=16)
    interactions: list[str] = Field(default_factory=list, max_length=12)
    imagery: str = Field(default='', max_length=300)


_RECIPE_SECTIONS: dict[str, list[tuple[str, str, str]]] = {
    'landing': [
        ('header', 'navigation', 'Sticky header with brand, nav links and primary CTA'),
        ('hero', 'hero', 'Value proposition, primary CTA and product visual'),
        ('social-proof', 'proof', 'Logos, metrics or testimonials strip'),
        ('benefits', 'features', '3–5 benefits with distinct layouts'),
        ('product-demo', 'demo', 'Product or visual demonstration'),
        ('testimonial', 'testimonial', 'Customer quote with name and role'),
        ('pricing-teaser', 'pricing', 'Plan teaser or pricing summary'),
        ('faq', 'faq', 'Frequently asked questions'),
        ('cta', 'cta', 'Closing call to action'),
        ('footer', 'footer', 'Footer with real links'),
    ],
    'dashboard': [
        ('sidebar', 'navigation', 'Persistent grouped navigation'),
        ('topbar', 'header', 'Search, notifications and user menu'),
        ('kpis', 'metrics', '3–5 KPI cards with trend indicators'),
        ('primary-chart', 'chart', 'Primary chart area'),
        ('secondary-chart', 'chart', 'Secondary chart'),
        ('data-table', 'table', 'Data table with realistic rows and pagination'),
    ],
    'auth': [
        ('brand-panel', 'brand', 'Brand panel or header'),
        ('auth-form', 'form', 'Heading, labelled fields, submit and provider buttons'),
        ('legal-footer', 'footer', 'Legal and footer links'),
    ],
    'pricing': [
        ('header', 'navigation', 'Header with nav and CTA'),
        ('pricing-hero', 'hero', 'Value-oriented heading and billing toggle'),
        ('tiers', 'pricing', '2–4 tiers with one highlighted recommendation'),
        ('comparison', 'table', 'Feature comparison table'),
        ('faq', 'faq', 'Pricing FAQ'),
        ('cta', 'cta', 'Closing CTA'),
        ('footer', 'footer', 'Footer'),
    ],
    'ecommerce': [
        ('header', 'navigation', 'Header with search and cart'),
        ('product-gallery', 'gallery', 'Product gallery with thumbnails'),
        ('buy-box', 'form', 'Title, price, variants, quantity and add-to-cart'),
        ('trust-info', 'proof', 'Delivery and trust information'),
        ('details', 'content', 'Details and specifications'),
        ('reviews', 'testimonial', 'Customer reviews'),
        ('related', 'grid', 'Related products'),
        ('footer', 'footer', 'Footer'),
    ],
    'editorial': [
        ('masthead', 'header', 'Masthead or author header'),
        ('featured', 'hero', 'Featured item'),
        ('index', 'grid', 'Index of entries with dates and tags'),
        ('article-detail', 'content', 'Article or project detail with reading measure'),
        ('related', 'grid', 'Related items'),
        ('footer', 'footer', 'Footer'),
    ],
    'content': [
        ('header', 'navigation', 'Header with navigation'),
        ('intro', 'hero', 'Clear page intro'),
        ('sections', 'content', '3–5 sections with distinct layouts'),
        ('cta', 'cta', 'Closing CTA'),
        ('footer', 'footer', 'Footer'),
    ],
}

_RECIPE_LAYOUTS = {
    'landing': 'split hero + alternating editorial sections',
    'dashboard': 'app shell with sidebar and dense data grid',
    'auth': 'split brand panel + centered form card',
    'pricing': 'centered header + three-tier grid + comparison table',
    'ecommerce': 'two-column product gallery + buy box, stacked on mobile',
    'editorial': 'editorial stack with oversized headlines and rules',
    'content': 'editorial stack with varied section rhythm',
}


def brief_prompt_block(brief: dict | None) -> str:
    """Render a structured design brief as an additive prompt section."""
    if not isinstance(brief, dict):
        return ''
    lines: list[str] = []
    for key, label in (
        ('audience', 'Audience'),
        ('goal', 'Goal'),
        ('tone', 'Tone'),
        ('avoid', 'Avoid'),
        ('references', 'References'),
    ):
        value = brief.get(key)
        if isinstance(value, str) and value.strip():
            lines.append(f'- {label}: {value.strip()}')
    must_have = brief.get('must_have')
    if isinstance(must_have, list):
        items = [str(item).strip() for item in must_have if str(item).strip()]
        if items:
            lines.append(f'- Must-have sections: {", ".join(items[:12])}')
    moodboard = brief.get('moodboard')
    if isinstance(moodboard, list):
        notes = [str(item).strip() for item in moodboard if str(item).strip()]
        if notes:
            lines.append(f'- Moodboard references: {"; ".join(notes[:12])}')
    if not lines:
        return ''
    return 'DESIGN BRIEF (honor these constraints):\n' + '\n'.join(lines)


def deterministic_spec(prompt: str, preset: str | None = None, brief: dict | None = None) -> dict:
    """Build a complete, deterministic spec without calling an LLM."""
    recipe = detect_recipe(prompt)
    page_type = recipe.id if recipe else 'content'
    lang = detect_lang(prompt)
    sections = [
        {
            'id': section_id,
            'type': section_type,
            'title': section_id.replace('-', ' ').title(),
            'purpose': purpose,
            'content': '',
        }
        for section_id, section_type, purpose in _RECIPE_SECTIONS.get(
            page_type, _RECIPE_SECTIONS['content']
        )
    ]
    if isinstance(brief, dict):
        must_have = brief.get('must_have')
        if isinstance(must_have, list):
            existing = {section['id'] for section in sections}
            for item in must_have[:8]:
                label = str(item).strip()
                if not label:
                    continue
                section_id = re.sub(r'[^a-z0-9]+', '-', label.lower()).strip('-')[:48]
                if not section_id or section_id in existing:
                    continue
                existing.add(section_id)
                sections.append(
                    {
                        'id': section_id,
                        'type': 'section',
                        'title': label[:80],
                        'purpose': 'Required by the design brief',
                        'content': '',
                    }
                )
    brand = _guess_brand(prompt)
    title = prompt.strip().splitlines()[0][:80] if prompt.strip() else 'Page'
    audience = ''
    goal = ''
    if isinstance(brief, dict):
        audience = str(brief.get('audience') or '')[:300]
        goal = str(brief.get('goal') or '')[:300]
    spec = PageSpec(
        page_type=page_type,
        title=title,
        language=lang,
        brand=brand,
        audience=audience,
        goal=goal,
        layout=_RECIPE_LAYOUTS.get(page_type, _RECIPE_LAYOUTS['content']),
        sections=[SectionSpec(**section) for section in sections],
        interactions=['hover and focus states', 'mobile navigation', 'reduced-motion support'],
        imagery='CSS gradients, SVG shapes and typographic composition; no broken external images',
    )
    return spec.model_dump()


def _guess_brand(prompt: str) -> str:
    quoted = re.search(r'["«“]([^"»”]{2,40})["»”]', prompt)
    if quoted:
        return quoted.group(1).strip()
    for pattern in (
        r'\bfor\s+([A-Z][\w&.-]*(?:\s+[A-Z][\w&.-]*){0,2})',
        r'\bдля\s+([A-ZА-ЯЁ][\w&.-]*(?:\s+[A-ZА-ЯЁ][\w&.-]*){0,2})',
    ):
        match = re.search(pattern, prompt)
        if match:
            return match.group(1).strip()
    return 'Brand'


_SPEC_SYSTEM_PROMPT = (
    'You are a senior product designer and information architect. Turn the brief into a '
    'strict JSON page specification. Return ONLY valid JSON with this exact shape:\n'
    '{"page_type": "landing|dashboard|auth|pricing|ecommerce|editorial|content", '
    '"title": "...", "language": "en|ru|...", "brand": "...", "audience": "...", '
    '"goal": "...", "layout": "...", '
    '"sections": [{"id": "kebab-id", "type": "...", "title": "...", "purpose": "...", "content": "specific copy notes"}], '
    '"interactions": ["..."], "imagery": "..."}\n'
    'Rules: 4–10 sections in reading order; ids unique kebab-case; content notes must be '
    'specific to the domain (real headings, numbers, offers), never lorem ipsum; keep the '
    'brief language. No markdown fences, no commentary.'
)


async def build_spec(
    prompt: str,
    *,
    preset: str | None = None,
    model: str | None = None,
    design_system: dict | None = None,
    session_id: str | None = None,
    brief: dict | None = None,
) -> dict:
    """Return a validated page spec (LLM when ready, deterministic fallback)."""
    provider = resolve_provider(model)
    if not provider.ready:
        return deterministic_spec(prompt, preset, brief)

    from app.recipes import recipe_fragment

    brief_block = brief_prompt_block(brief)
    user_message = (
        f'Brief:\n{prompt}\n\n'
        f'{brief_block}\n\n'
        f'{recipe_fragment(prompt)}\n\n'
        f'{design_system_prompt_block(design_system)}'
    )
    usage = UsageAccumulator()
    chunks: list[str] = []
    try:
        async for sse in _stream_llm_complete(
            provider, _SPEC_SYSTEM_PROMPT, user_message, usage=usage
        ):
            if not sse.startswith('data: '):
                continue
            try:
                payload = json.loads(sse[6:])
            except (json.JSONDecodeError, IndexError):
                continue
            if payload.get('type') == 'code':
                chunks.append(payload.get('content', ''))
            elif payload.get('type') == 'error':
                break
    except Exception as exc:  # noqa: BLE001 — spec failure falls back to deterministic
        logger.warning('Spec generation failed: %s', exc)
    usage_store.add(session_id, usage.snapshot())

    raw = _strip_code_fences(''.join(chunks)).strip()
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
            spec = PageSpec.model_validate(parsed)
            if spec.sections:
                return spec.model_dump()
        except (json.JSONDecodeError, ValidationError) as exc:
            logger.warning('Spec JSON invalid, using deterministic spec: %s', exc)
    return deterministic_spec(prompt, preset, brief)


def spec_prompt_block(spec: dict) -> str:
    """Render a spec as an additive prompt section for code generation."""
    if not spec:
        return ''
    lines = [
        'PAGE SPECIFICATION (follow this structure and copy direction):',
        f'- Page type: {spec.get("page_type", "content")}',
        f'- Title: {spec.get("title", "")}',
        f'- Brand: {spec.get("brand", "")}',
    ]
    if spec.get('audience'):
        lines.append(f'- Audience: {spec["audience"]}')
    if spec.get('goal'):
        lines.append(f'- Goal: {spec["goal"]}')
    if spec.get('layout'):
        lines.append(f'- Layout archetype: {spec["layout"]}')
    if spec.get('sections'):
        lines.append(
            '- Sections in order (wrap each top-level section with data-purl-section="id"):'
        )
        for section in spec['sections']:
            content = f' — {section["content"]}' if section.get('content') else ''
            lines.append(
                f'  * {section.get("id")} ({section.get("type")}): {section.get("title")}{content}'
            )
    if spec.get('interactions'):
        lines.append(f'- Interactions: {", ".join(spec["interactions"])}')
    if spec.get('imagery'):
        lines.append(f'- Imagery: {spec["imagery"]}')
    return '\n'.join(lines)


def spec_to_plan(spec: dict) -> str:
    """Render a spec as a readable markdown plan."""
    lines = [
        f'## {spec.get("title", "Design plan")}',
        '',
        f'- Page type: {spec.get("page_type", "content")}',
        f'- Brand: {spec.get("brand", "")}',
        f'- Layout: {spec.get("layout", "")}',
        '- Sections:',
    ]
    for section in spec.get('sections', []):
        lines.append(f'  - {section.get("title")} — {section.get("purpose", "")}')
    if spec.get('interactions'):
        lines.append(f'- Interactions: {", ".join(spec["interactions"])}')
    return '\n'.join(lines)


def resolve_design_system(
    existing: dict | None,
    preset: str | None,
    spec: dict | None = None,
) -> dict:
    """Return the design system for a generation: locked project tokens win."""
    if existing and isinstance(existing, dict) and existing.get('tokens'):
        return normalize_design_system(existing, preset_id=preset)
    ds = normalize_design_system(None, preset_id=preset)
    if spec and isinstance(spec.get('tokens'), dict):
        ds = normalize_design_system(
            {**ds, 'tokens': {**ds['tokens'], **spec['tokens']}}, preset_id=preset
        )
    return ds


# ── Structured fresh generation ──────────────────────────────────────────────


async def _collect_complete(
    events: AsyncGenerator[str],
    *,
    pass_code: bool = True,
) -> AsyncGenerator[tuple[str, str | None]]:
    """Yield ``(sse, complete_html)`` pairs; ``complete`` is intercepted.

    ``complete_html`` is non-None only on the intercepted ``complete`` event.
    """
    async for sse in events:
        if sse.startswith('data: '):
            try:
                payload = json.loads(sse[6:])
            except (json.JSONDecodeError, IndexError):
                payload = None
            if isinstance(payload, dict) and payload.get('type') == 'complete':
                yield sse, payload.get('content', '')
                continue
            if isinstance(payload, dict) and payload.get('type') == 'code' and not pass_code:
                continue
        yield sse, None


async def generate_structured(
    prompt: str,
    *,
    model: str | None = None,
    plan: bool = False,
    images: Sequence[str] = (),
    session_id: str | None = None,
    preset: str | None = None,
    design_system: dict | None = None,
    auto_qa: bool | None = None,
    use_browser: bool | None = None,
    use_vision: bool | None = None,
    skip_status: bool = False,
    plugins: Sequence[dict] = (),
    variant: int = 0,
    brief: dict | None = None,
) -> AsyncGenerator[str]:
    """Structured fresh generation with spec, tokens, QA and optional repair."""
    provider = resolve_provider(model)
    st = status_texts(detect_lang(prompt))
    brief_block = brief_prompt_block(brief)
    effective_prompt = f'{prompt}\n\n{brief_block}' if brief_block else prompt
    if not skip_status:
        yield _sse_event('analysis', st['analysis'])
        await asyncio.sleep(0.3)
        yield _sse_event('design', st['design'])
        await asyncio.sleep(0.3)

    spec = await build_spec(
        effective_prompt,
        preset=preset,
        model=model,
        design_system=design_system,
        session_id=session_id,
        brief=brief,
    )
    yield _sse_event('spec', json.dumps(spec, ensure_ascii=False))

    ds = resolve_design_system(design_system, preset, spec)
    yield _sse_event('design_system', json.dumps(ds, ensure_ascii=False))

    plan_text = spec_to_plan(spec)
    if plan:
        if provider.ready:
            chunks: list[str] = []
            async for sse in stream_plan(provider, effective_prompt):
                if sse.startswith('data: '):
                    try:
                        payload = json.loads(sse[6:])
                    except (json.JSONDecodeError, IndexError):
                        payload = {}
                    if payload.get('type') == 'plan':
                        chunks.append(payload.get('content', ''))
                    elif payload.get('type') == 'error':
                        break
            if chunks:
                plan_text = ''.join(chunks)
        yield _sse_event('plan', plan_text)

    system_extra = design_system_prompt_block(ds)
    user_extra = spec_prompt_block(spec)

    html = ''
    async for sse, complete in _collect_complete(
        _generate_code(
            effective_prompt,
            model=model,
            plan=(plan and not provider.ready),
            images=images,
            session_id=session_id,
            preset=preset,
            design_system=ds,
            system_extra=system_extra,
            user_extra=user_extra,
            plan_text=plan_text if (plan and provider.ready) else '',
            plugins=plugins,
            variant=variant,
        )
    ):
        if complete is not None:
            html = complete
            continue
        yield sse

    if not html:
        yield _sse_event('error', 'empty_generation')
        return

    if auto_qa is None:
        auto_qa = settings.qa_enabled
    if auto_qa:
        browser_default = provider.ready and settings.qa_use_browser
        report = await run_qa(
            html,
            design_system=ds,
            model=model,
            use_browser=browser_default if use_browser is None else use_browser,
            use_vision=(provider.ready and settings.qa_use_vision)
            if use_vision is None
            else use_vision,
        )
        yield _sse_event('qa', json.dumps(report, ensure_ascii=False))

        rounds = 0
        while (
            provider.ready
            and settings.qa_auto_fix
            and not report.get('passed')
            and rounds < settings.qa_max_fix_rounds
        ):
            rounds += 1
            yield _sse_event(
                'repair',
                json.dumps(
                    {
                        'round': rounds,
                        'score': report.get('score'),
                        'issues': len(report.get('issues', [])),
                    }
                ),
            )
            fix_message = (
                'Fix the automated QA issues listed below. Keep the existing design, '
                'content and structure; change only what is needed to resolve them.'
            )
            system_prompt = build_system_prompt(plan=False, preset=preset, prompt=prompt)
            repaired = ''
            async for _sse, complete in _collect_complete(
                _iterate_code(
                    system_prompt,
                    [],
                    html,
                    fix_message,
                    model=model,
                    plan=False,
                    images=(),
                    session_id=session_id,
                    system_extra=design_system_prompt_block(ds),
                    user_extra=qa_prompt_block(report),
                    plugins=plugins,
                ),
                pass_code=False,
            ):
                if complete is not None:
                    repaired = complete
                    continue
            if repaired and repaired != html:
                html = repaired
                report = await run_qa(
                    html,
                    design_system=ds,
                    model=model,
                    use_browser=browser_default if use_browser is None else use_browser,
                    use_vision=False,
                )
                yield _sse_event('qa', json.dumps(report, ensure_ascii=False))
            else:
                break

    yield _sse_event('complete', finalize_html(html))


# ── Structured iteration ─────────────────────────────────────────────────────


async def iterate_structured(
    system_prompt: str,
    history: list[dict[str, str]],
    current_code: str,
    user_message: str,
    *,
    model: str | None = None,
    plan: bool = False,
    images: Sequence[str] = (),
    selected_element: str | None = None,
    session_id: str | None = None,
    preset: str | None = None,
    design_system: dict | None = None,
    auto_qa: bool | None = None,
    use_browser: bool | None = None,
    skip_status: bool = False,
    locked_sections: Sequence[str] = (),
    plugins: Sequence[dict] = (),
    brief: dict | None = None,
) -> AsyncGenerator[str]:
    """Iteration with design-system context, plan events and QA."""
    provider = resolve_provider(model)
    st = status_texts(detect_lang(user_message))
    if not skip_status:
        yield _sse_event('analysis', st['iter_analysis'])
        await asyncio.sleep(0.3)
        yield _sse_event('design', st['iter_design'])
        await asyncio.sleep(0.3)

    plan_text = ''
    if plan:
        if provider.ready:
            chunks: list[str] = []
            async for sse in stream_plan(provider, user_message):
                if sse.startswith('data: '):
                    try:
                        payload = json.loads(sse[6:])
                    except (json.JSONDecodeError, IndexError):
                        payload = {}
                    if payload.get('type') == 'plan':
                        chunks.append(payload.get('content', ''))
                    elif payload.get('type') == 'error':
                        break
            plan_text = ''.join(chunks)
        if not plan_text:
            plan_text = (
                f'## План правки\n\n- {user_message}\n'
                if detect_lang(user_message) == 'ru'
                else f'## Change plan\n\n- {user_message}\n'
            )
        yield _sse_event('plan', plan_text)

    ds = normalize_design_system(design_system, preset_id=preset) if design_system else None
    system_extra = design_system_prompt_block(ds) if ds else ''
    brief_block = brief_prompt_block(brief)
    if brief_block:
        system_extra = f'{system_extra}\n\n{brief_block}'.strip()

    html = ''
    async for sse, complete in _collect_complete(
        _iterate_code(
            system_prompt,
            history,
            current_code,
            user_message,
            model=model,
            plan=(plan and not provider.ready),
            images=images,
            selected_element=selected_element,
            session_id=session_id,
            system_extra=system_extra,
            plan_text=plan_text if (plan and provider.ready) else '',
            plugins=plugins,
        )
    ):
        if complete is not None:
            html = complete
            continue
        yield sse

    if not html:
        yield _sse_event('error', 'empty_iteration')
        return
    if locked_sections:
        html = preserve_locked_sections(current_code, html, locked_sections)

    if auto_qa is None:
        auto_qa = settings.qa_enabled
    if auto_qa:
        browser_default = provider.ready and settings.qa_use_browser
        report = await run_qa(
            html,
            design_system=ds,
            model=model,
            use_browser=browser_default if use_browser is None else use_browser,
            use_vision=False,
        )
        yield _sse_event('qa', json.dumps(report, ensure_ascii=False))

        rounds = 0
        while (
            provider.ready
            and settings.qa_auto_fix
            and not report.get('passed')
            and rounds < settings.qa_max_fix_rounds
        ):
            rounds += 1
            yield _sse_event(
                'repair',
                json.dumps(
                    {
                        'round': rounds,
                        'score': report.get('score'),
                        'issues': len(report.get('issues', [])),
                    }
                ),
            )
            fix_message = (
                'Fix the automated QA issues listed below. Keep the existing design, '
                'content and structure; change only what is needed to resolve them.'
            )
            repaired = ''
            async for _sse, complete in _collect_complete(
                _iterate_code(
                    system_prompt,
                    [],
                    html,
                    fix_message,
                    model=model,
                    plan=False,
                    images=(),
                    session_id=session_id,
                    system_extra=design_system_prompt_block(ds) if ds else '',
                    user_extra=qa_prompt_block(report),
                    plugins=plugins,
                ),
                pass_code=False,
            ):
                if complete is not None:
                    repaired = complete
                    continue
            if repaired and repaired != html:
                html = repaired
                if locked_sections:
                    html = preserve_locked_sections(current_code, html, locked_sections)
                report = await run_qa(
                    html,
                    design_system=ds,
                    model=model,
                    use_browser=browser_default if use_browser is None else use_browser,
                    use_vision=False,
                )
                yield _sse_event('qa', json.dumps(report, ensure_ascii=False))
            else:
                break

    yield _sse_event('complete', finalize_html(html))


# ── Section regeneration ─────────────────────────────────────────────────────

_SECTION_SYSTEM_PROMPT = (
    'You are an expert frontend engineer editing one section of an existing HTML page. '
    'Return ONLY the replacement HTML for that single section (a <section>, <header>, '
    '<footer>, <nav> or <div> element with its data-purl-section attribute preserved). '
    'Keep the existing design system, typography, palette, spacing and copy language. '
    'No explanations, no markdown fences, no full document.'
)


async def regenerate_section_stream(
    code: str,
    section_id: str,
    instruction: str,
    *,
    model: str | None = None,
    preset: str | None = None,
    design_system: dict | None = None,
    session_id: str | None = None,
    plugins: Sequence[dict] = (),
    brief: dict | None = None,
) -> AsyncGenerator[str]:
    """Regenerate a single section and splice it back into the document."""
    sections = split_sections(code)
    target = next((section for section in sections if section['id'] == section_id), None)
    if target is None:
        yield _sse_event('error', 'section_not_found')
        return

    provider = resolve_provider(model)
    yield _sse_event('analysis', 'regenerate_section')

    if not provider.ready:
        new_section = (
            target['html'].replace('>', ' data-regenerated="true">', 1)
            if '>' in target['html']
            else target['html']
        )
        safe_instruction = instruction[:120].replace('--', '- -')
        new_section = f'<!-- Section regenerated: {safe_instruction} -->\n{new_section}'
        updated = replace_section(code, section_id, new_section)
        yield _sse_event(
            'section', json.dumps({'id': section_id, 'html': new_section}, ensure_ascii=False)
        )
        yield _sse_event('complete', updated)
        return

    ds = normalize_design_system(design_system, preset_id=preset) if design_system else None
    system = _SECTION_SYSTEM_PROMPT
    if ds:
        system += '\n\n' + design_system_prompt_block(ds)
    plugin_block = plugin_prompt_block(plugins)
    if plugin_block:
        system += '\n\n' + plugin_block
    brief_block = brief_prompt_block(brief)
    if brief_block:
        system += '\n\n' + brief_block
    index = target['index']
    previous = sections[index - 1]['title'] if index > 0 else None
    following = sections[index + 1]['title'] if index + 1 < len(sections) else None
    user_message = (
        f'Page context: previous section "{previous}", next section "{following}".\n'
        f'Instruction: {instruction}\n\n'
        f'CURRENT SECTION HTML:\n```html\n{target["html"]}\n```\n\n'
        'Return only the replacement section HTML.'
    )
    usage = UsageAccumulator()
    chunks: list[str] = []
    async for sse in _stream_llm_complete(provider, system, user_message, usage=usage):
        if not sse.startswith('data: '):
            continue
        try:
            payload = json.loads(sse[6:])
        except (json.JSONDecodeError, IndexError):
            continue
        if payload.get('type') == 'code':
            chunks.append(payload.get('content', ''))
        elif payload.get('type') == 'error':
            yield sse
            return
    usage_store.add(session_id, usage.snapshot())

    raw = _strip_code_fences(''.join(chunks)).strip()
    match = re.search(r'<(section|header|footer|nav|div|main)\b.*', raw, re.DOTALL | re.IGNORECASE)
    if not match:
        yield _sse_event('error', 'section_generation_failed')
        return
    new_section = match.group(0).strip()
    try:
        updated = replace_section(code, section_id, new_section)
    except ValueError:
        yield _sse_event('error', 'section_replace_failed')
        return
    yield _sse_event(
        'section', json.dumps({'id': section_id, 'html': new_section}, ensure_ascii=False)
    )
    yield _sse_event('complete', finalize_html(updated))


_SECTION_VARIANT_DIRECTIVES: tuple[tuple[str, str], ...] = (
    ('A', 'Keep the current hierarchy and tighten spacing and alignment.'),
    ('B', 'Make the typography bolder and more editorial; increase headline contrast.'),
    ('C', 'Try a card/panel treatment with a distinct background and stronger CTA.'),
)


def _apply_mock_section_variant(section_html: str, index: int, design_system: dict | None) -> str:
    soup = BeautifulSoup(section_html, 'html.parser')
    root = soup.find()
    if root is None:
        return section_html
    letter = chr(ord('a') + index)
    root['data-purl-variant'] = letter
    if index == 0:
        return str(soup)
    ds = normalize_design_system(design_system) if design_system else None
    colors = ds['tokens']['colors'] if ds else {}
    surface = colors.get('surface') or '#F7F5F0'
    primary = colors.get('primary') or '#D8492F'
    style = soup.new_tag('style')
    if index == 1:
        style.string = (
            f'[data-purl-variant="{letter}"]{{padding-block:1.5rem}}'
            f'[data-purl-variant="{letter}"] h1,[data-purl-variant="{letter}"] h2'
            '{letter-spacing:-0.02em}'
        )
    else:
        style.string = (
            f'[data-purl-variant="{letter}"]{{background:{surface};border-radius:24px;padding:2rem}}'
            f'[data-purl-variant="{letter}"] a,[data-purl-variant="{letter}"] button'
            f'{{background:{primary};color:#fff}}'
        )
    root.insert(0, style)
    return str(soup)


async def generate_section_variants(
    code: str,
    section_id: str,
    instruction: str,
    *,
    count: int = 3,
    model: str | None = None,
    preset: str | None = None,
    design_system: dict | None = None,
    session_id: str | None = None,
    plugins: Sequence[dict] = (),
    brief: dict | None = None,
) -> dict:
    """Generate 2-3 alternative versions of one section."""
    sections = split_sections(code)
    if not any(section['id'] == section_id for section in sections):
        raise ValueError(f'Section not found: {section_id}')
    provider = resolve_provider(model)
    variants: list[dict] = []
    for index in range(max(2, min(count, 3))):
        label, directive = _SECTION_VARIANT_DIRECTIVES[index % len(_SECTION_VARIANT_DIRECTIVES)]
        variant_instruction = f'{instruction}\n\nVariant {label}: {directive}'
        section_html = ''
        updated_html = ''
        async for sse in regenerate_section_stream(
            code,
            section_id,
            variant_instruction,
            model=model,
            preset=preset,
            design_system=design_system,
            session_id=session_id,
            plugins=plugins,
            brief=brief,
        ):
            if not sse.startswith('data: '):
                continue
            try:
                payload = json.loads(sse[6:])
            except (json.JSONDecodeError, IndexError):
                continue
            if not isinstance(payload, dict):
                continue
            if payload.get('type') == 'section':
                try:
                    data = json.loads(payload.get('content') or '{}')
                except (json.JSONDecodeError, TypeError):
                    data = {}
                section_html = str(data.get('html') or '')
            elif payload.get('type') == 'complete':
                updated_html = str(payload.get('content') or '')
        if not section_html:
            continue
        if not provider.ready:
            section_html = _apply_mock_section_variant(section_html, index, design_system)
            updated_html = replace_section(code, section_id, section_html)
        variants.append(
            {
                'id': f'variant-{index + 1}',
                'index': index,
                'label': label,
                'directive': directive,
                'section_html': section_html,
                'html': updated_html,
            }
        )
    return {'variants': variants}


# ── Multi-page site generation ───────────────────────────────────────────────

_SITE_PAGES: dict[str, list[tuple[str, str, str]]] = {
    'landing': [
        ('home', 'Home', 'Landing page with hero, benefits, proof and CTA'),
        ('features', 'Features', 'Detailed product capabilities and use cases'),
        ('pricing', 'Pricing', 'Plans, comparison table and FAQ'),
        ('contact', 'Contact', 'Contact form and company details'),
    ],
    'ecommerce': [
        ('home', 'Home', 'Storefront landing with featured products'),
        ('catalog', 'Catalog', 'Product catalog with filters'),
        ('product', 'Product', 'Product detail page with gallery and buy box'),
        ('cart', 'Cart', 'Shopping cart and checkout summary'),
    ],
    'editorial': [
        ('home', 'Home', 'Portfolio or publication home'),
        ('work', 'Work', 'Index of projects or articles'),
        ('about', 'About', 'About the author or studio'),
        ('contact', 'Contact', 'Contact page'),
    ],
    'dashboard': [
        ('overview', 'Overview', 'Dashboard overview with KPIs and charts'),
        ('analytics', 'Analytics', 'Detailed analytics and reports'),
        ('settings', 'Settings', 'Account and workspace settings'),
    ],
    'auth': [
        ('sign-in', 'Sign in', 'Sign-in form'),
        ('sign-up', 'Sign up', 'Registration form'),
    ],
    'pricing': [
        ('home', 'Home', 'Landing page with pricing teaser'),
        ('pricing', 'Pricing', 'Plans and comparison'),
        ('contact', 'Contact', 'Contact page'),
    ],
    'content': [
        ('home', 'Home', 'Main page'),
        ('about', 'About', 'About page'),
        ('contact', 'Contact', 'Contact page'),
    ],
}

_SITE_PLAN_PROMPT = (
    'You are a senior information architect. Return ONLY valid JSON describing a small '
    'multi-page website: {"brand": "...", "language": "en|ru", "pages": [{"slug": '
    '"kebab-case", "title": "...", "purpose": "...", "sections": ["..."]}], '
    '"nav": [{"label": "...", "slug": "..."}]}. Use 3–5 pages, the first page is home, '
    'every nav slug must exist in pages. No markdown fences, no commentary.'
)


def deterministic_site_plan(prompt: str, preset: str | None = None) -> dict:
    recipe = detect_recipe(prompt)
    page_type = recipe.id if recipe else 'content'
    pages = [
        {'slug': slug, 'title': title, 'purpose': purpose, 'sections': []}
        for slug, title, purpose in _SITE_PAGES.get(page_type, _SITE_PAGES['content'])
    ]
    lang = detect_lang(prompt)
    return {
        'brand': _guess_brand(prompt),
        'language': lang,
        'page_type': page_type,
        'pages': pages,
        'nav': [{'label': page['title'], 'slug': page['slug']} for page in pages],
    }


async def build_site_plan(
    prompt: str,
    *,
    preset: str | None = None,
    model: str | None = None,
    design_system: dict | None = None,
    session_id: str | None = None,
    brief: dict | None = None,
) -> dict:
    provider = resolve_provider(model)
    if not provider.ready:
        return deterministic_site_plan(prompt, preset)
    brief_block = brief_prompt_block(brief)
    user_message = (
        f'Website brief:\n{prompt}\n\n{brief_block}\n\n{design_system_prompt_block(design_system)}'
    )
    usage = UsageAccumulator()
    chunks: list[str] = []
    try:
        async for sse in _stream_llm_complete(
            provider, _SITE_PLAN_PROMPT, user_message, usage=usage
        ):
            if not sse.startswith('data: '):
                continue
            try:
                payload = json.loads(sse[6:])
            except (json.JSONDecodeError, IndexError):
                continue
            if payload.get('type') == 'code':
                chunks.append(payload.get('content', ''))
            elif payload.get('type') == 'error':
                break
    except Exception as exc:  # noqa: BLE001
        logger.warning('Site plan generation failed: %s', exc)
    usage_store.add(session_id, usage.snapshot())
    raw = _strip_code_fences(''.join(chunks)).strip()
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
            pages = [
                {
                    'slug': re.sub(r'[^a-z0-9-]+', '-', str(page.get('slug', '')).lower()).strip(
                        '-'
                    )
                    or f'page-{index + 1}',
                    'title': str(page.get('title') or page.get('slug') or f'Page {index + 1}'),
                    'purpose': str(page.get('purpose') or ''),
                    'sections': [str(item) for item in page.get('sections', [])][:12],
                }
                for index, page in enumerate(parsed.get('pages', []))
                if isinstance(page, dict)
            ]
            if pages:
                seen_slugs: set[str] = set()
                for page in pages:
                    base_slug = page['slug']
                    slug = base_slug
                    suffix = 2
                    while slug in seen_slugs:
                        slug = f'{base_slug}-{suffix}'
                        suffix += 1
                    page['slug'] = slug
                    seen_slugs.add(slug)
                slugs = {page['slug'] for page in pages}
                nav = [
                    {
                        'label': str(item.get('label') or item.get('slug')),
                        'slug': str(item.get('slug')),
                    }
                    for item in parsed.get('nav', [])
                    if isinstance(item, dict) and str(item.get('slug')) in slugs
                ]
                return {
                    'brand': str(parsed.get('brand') or _guess_brand(prompt)),
                    'language': str(parsed.get('language') or detect_lang(prompt)),
                    'page_type': str(parsed.get('page_type') or 'content'),
                    'pages': pages,
                    'nav': nav
                    or [{'label': page['title'], 'slug': page['slug']} for page in pages],
                }
        except json.JSONDecodeError:
            pass
    return deterministic_site_plan(prompt, preset)


async def generate_site_stream(
    prompt: str,
    *,
    model: str | None = None,
    preset: str | None = None,
    design_system: dict | None = None,
    session_id: str | None = None,
    auto_qa: bool | None = None,
    plugins: Sequence[dict] = (),
    brief: dict | None = None,
) -> AsyncGenerator[str]:
    """Generate a multi-page site sharing one design system and navigation."""
    st = status_texts(detect_lang(prompt))
    brief_block = brief_prompt_block(brief)
    yield _sse_event('analysis', st['analysis'])
    await asyncio.sleep(0.2)

    site_plan = await build_site_plan(
        prompt,
        preset=preset,
        model=model,
        design_system=design_system,
        session_id=session_id,
        brief=brief,
    )
    yield _sse_event('site_plan', json.dumps(site_plan, ensure_ascii=False))

    ds = resolve_design_system(design_system, preset)
    yield _sse_event('design_system', json.dumps(ds, ensure_ascii=False))

    pages = site_plan['pages']
    nav_text = ', '.join(f'{item["label"]} → {item["slug"]}.html' for item in site_plan['nav'])
    generated: list[dict] = []
    home_html = ''

    for index, page in enumerate(pages):
        yield _sse_event(
            'page_start',
            json.dumps(
                {'slug': page['slug'], 'title': page['title'], 'index': index, 'total': len(pages)},
                ensure_ascii=False,
            ),
        )
        page_prompt = (
            f'{prompt}\n\n'
            f'{brief_block}\n\n'
            f'This is the "{page["title"]}" page ({page["slug"]}) of a multi-page website '
            f'for {site_plan["brand"]}. Purpose: {page["purpose"]}. '
            f'Shared navigation: {nav_text}. Link navigation items to their .html files. '
            f'Keep the same header, footer, design system and brand across all pages.'
        )
        system_extra = design_system_prompt_block(ds)
        user_extra = (
            f'SITE PLAN:\n{json.dumps(site_plan, ensure_ascii=False)}\n\n'
            f'CURRENT PAGE: {page["slug"]} — {page["title"]}'
        )
        html = ''
        async for sse, complete in _collect_complete(
            _generate_code(
                page_prompt,
                model=model,
                plan=False,
                images=(),
                session_id=session_id,
                preset=preset,
                design_system=ds,
                system_extra=system_extra,
                user_extra=user_extra,
                plugins=plugins,
            ),
            pass_code=(index == 0),
        ):
            if complete is not None:
                html = complete
                continue
            yield sse
        if not html:
            continue
        if index == 0:
            home_html = html
        report = None
        if auto_qa is None:
            auto_qa = settings.qa_enabled
        if auto_qa:
            report = await run_qa(
                html,
                design_system=ds,
                model=model,
                use_browser=False,
                use_vision=False,
            )
        generated.append(
            {
                'slug': page['slug'],
                'title': page['title'],
                'html': html,
                'qa': {'score': report['score'], 'passed': report['passed']} if report else None,
            }
        )
        yield _sse_event(
            'page_complete',
            json.dumps(
                {
                    'slug': page['slug'],
                    'title': page['title'],
                    'html': html,
                    'index': index,
                    'total': len(pages),
                },
                ensure_ascii=False,
            ),
        )

    if not home_html and generated:
        home_html = generated[0]['html']

    yield _sse_event(
        'site_complete',
        json.dumps(
            {
                'site_plan': site_plan,
                'design_system': ds,
                'pages': [
                    {'slug': page['slug'], 'title': page['title'], 'html': page['html']}
                    for page in generated
                ],
            },
            ensure_ascii=False,
        ),
    )
    yield _sse_event('complete', home_html)


# ── URL import ───────────────────────────────────────────────────────────────


async def import_from_url(url: str) -> dict:
    """Fetch a URL, extract its design system and build a redesign brief."""
    from app.services.design_system_service import extract_from_url

    extracted = await extract_from_url(url)
    meta = extracted['meta']
    headings = '; '.join(meta.get('headings', [])[:8])
    prompt = (
        f'Redesign the website {meta.get("title") or extracted["url"]} as a modern, '
        f'high-quality page. Keep the same purpose and content themes, but improve the '
        f'design. Original description: {meta.get("description") or "n/a"}. '
        f'Original headings: {headings or "n/a"}. '
        f'Use the extracted design system as the starting point and refine it.'
    )
    return {
        'url': extracted['url'],
        'design_system': extracted['design_system'],
        'prompt': prompt[: settings.max_prompt_length],
        'meta': meta,
    }
