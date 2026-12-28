"""Unit tests for deterministic pipeline helpers and structured generation."""

import json

from app.services import pipeline_service
from app.services.llm_service import ProviderConfig
from app.services.pipeline_service import (
    _apply_mock_section_variant,
    brief_prompt_block,
    build_site_plan,
    build_spec,
    deterministic_site_plan,
    deterministic_spec,
    generate_section_variants,
    import_from_url,
    resolve_design_system,
    spec_prompt_block,
    spec_to_plan,
)

_HTML = (
    '<!DOCTYPE html><html><head><title>Page</title></head><body>'
    '<section data-purl-section="hero"><h1>Hero</h1><p>Copy</p></section>'
    '<section data-purl-section="features"><h2>Features</h2><p>More</p></section>'
    '</body></html>'
)

_READY = ProviderConfig('openai', 'https://api.example.com/v1', 'gpt-4o', 'openai', 'sk-test', True)


def test_brief_prompt_block_renders_all_fields():
    block = brief_prompt_block(
        {
            'audience': 'Founders',
            'goal': 'Book demos',
            'tone': 'Confident',
            'avoid': 'Clutter',
            'references': 'Linear',
            'must_have': ['Pricing', 'FAQ'],
            'moodboard': ['Warm paper', 'Editorial type'],
        }
    )
    assert 'DESIGN BRIEF' in block
    assert 'Audience: Founders' in block
    assert 'Must-have sections: Pricing, FAQ' in block
    assert 'Moodboard references: Warm paper; Editorial type' in block
    assert brief_prompt_block(None) == ''
    assert brief_prompt_block({'audience': '  '}) == ''


def test_deterministic_spec_uses_recipe_brief_and_brand():
    spec = deterministic_spec(
        'Landing page for "Northstar Coffee"',
        brief={
            'must_have': ['Testimonials', 'FAQ'],
            'audience': 'Coffee lovers',
            'goal': 'Sell beans',
        },
    )
    assert spec['page_type'] == 'landing'
    assert spec['brand'] == 'Northstar Coffee'
    assert spec['audience'] == 'Coffee lovers'
    assert spec['goal'] == 'Sell beans'
    ids = [section['id'] for section in spec['sections']]
    assert 'testimonials' in ids
    assert 'faq' in ids
    assert spec['layout']

    ru = deterministic_spec('Лендинг для Студия Кофе')
    assert ru['language'] == 'ru'
    assert ru['brand'] == 'Студия Кофе'

    fallback = deterministic_spec('   ')
    assert fallback['title'] == 'Page'
    assert fallback['brand'] == 'Brand'


def test_spec_prompt_block_and_plan():
    spec = deterministic_spec('Landing page for a coffee roastery')
    block = spec_prompt_block(spec)
    assert 'PAGE SPECIFICATION' in block
    assert 'Sections in order' in block
    assert spec_prompt_block({}) == ''

    plan = spec_to_plan(spec)
    assert plan.startswith('## ')
    assert 'Page type:' in plan
    assert 'Sections:' in plan


def test_resolve_design_system_prefers_existing_tokens():
    existing = {'tokens': {'colors': {'primary': '#123456'}}}
    resolved = resolve_design_system(existing, 'swiss')
    assert resolved['tokens']['colors']['primary'] == '#123456'

    preset = resolve_design_system(None, 'swiss')
    assert preset['tokens']['fonts']['display'] == 'Archivo'

    with_spec = resolve_design_system(None, None, {'tokens': {'colors': {'primary': '#ABCDEF'}}})
    assert with_spec['tokens']['colors']['primary'] == '#ABCDEF'


def test_apply_mock_section_variant_marks_and_styles_variants():
    first = _apply_mock_section_variant('<section><h1>Hi</h1></section>', 0, None)
    assert 'data-purl-variant="a"' in first
    assert '<style>' not in first

    second = _apply_mock_section_variant('<section><h1>Hi</h1></section>', 1, None)
    assert 'data-purl-variant="b"' in second
    assert 'letter-spacing:-0.02em' in second

    third = _apply_mock_section_variant(
        '<section><h1>Hi</h1><a href="#">Go</a></section>',
        2,
        {'tokens': {'colors': {'surface': '#111111', 'primary': '#222222'}}},
    )
    assert 'data-purl-variant="c"' in third
    assert 'background:#111111' in third
    assert 'background:#222222' in third

    assert _apply_mock_section_variant('', 0, None) == ''


async def test_generate_section_variants_mock_mode():
    result = await generate_section_variants(_HTML, 'hero', 'Make it bolder', count=2)
    variants = result['variants']
    assert len(variants) == 2
    assert variants[0]['id'] == 'variant-1'
    assert variants[0]['section_html']
    assert 'data-purl-variant' in variants[0]['section_html']
    assert variants[0]['html']


async def test_generate_section_variants_rejects_missing_section():
    try:
        await generate_section_variants(_HTML, 'missing', 'x')
    except ValueError as exc:
        assert 'Section not found' in str(exc)
    else:
        raise AssertionError('expected ValueError')


def test_deterministic_site_plan_uses_recipe_pages():
    plan = deterministic_site_plan('Landing page for a coffee roastery')
    assert plan['page_type'] == 'landing'
    assert [page['slug'] for page in plan['pages']] == ['home', 'features', 'pricing', 'contact']
    assert plan['nav'][0]['slug'] == 'home'
    assert plan['language'] == 'en'


async def test_build_spec_uses_llm_json_when_ready(monkeypatch):
    async def fake_stream(provider, system_prompt, user_message, usage=None):
        payload = {
            'page_type': 'landing',
            'title': 'LLM spec',
            'language': 'en',
            'brand': 'Acme',
            'audience': 'Founders',
            'goal': 'Demo',
            'layout': 'split hero',
            'sections': [
                {
                    'id': 'hero',
                    'type': 'hero',
                    'title': 'Hero',
                    'purpose': 'Hook',
                    'content': 'Copy',
                }
            ],
            'interactions': ['hover'],
            'imagery': 'CSS',
        }
        yield 'data: ' + json.dumps({'type': 'code', 'content': json.dumps(payload)})

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_stream)

    spec = await build_spec('Landing page', session_id='sess-1')
    assert spec['title'] == 'LLM spec'
    assert spec['sections'][0]['id'] == 'hero'


async def test_build_spec_falls_back_when_llm_returns_invalid_json(monkeypatch):
    async def fake_stream(provider, system_prompt, user_message, usage=None):
        yield 'data: ' + json.dumps({'type': 'code', 'content': 'not json'})

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_stream)

    spec = await build_spec('Landing page for a coffee roastery')
    assert spec['page_type'] == 'landing'
    assert spec['sections']


async def test_build_site_plan_uses_llm_json_when_ready(monkeypatch):
    async def fake_stream(provider, system_prompt, user_message, usage=None):
        payload = {
            'brand': 'Acme',
            'language': 'en',
            'pages': [
                {'slug': 'home', 'title': 'Home', 'purpose': 'Main', 'sections': ['hero']},
                {'slug': 'About Us', 'title': 'About', 'purpose': 'Story', 'sections': []},
            ],
            'nav': [{'label': 'Home', 'slug': 'home'}, {'label': 'About', 'slug': 'about-us'}],
        }
        yield 'data: ' + json.dumps({'type': 'code', 'content': json.dumps(payload)})

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_stream)

    plan = await build_site_plan('Site for Acme', session_id='sess-1')
    assert plan['brand'] == 'Acme'
    assert [page['slug'] for page in plan['pages']] == ['home', 'about-us']
    assert plan['nav'][0]['slug'] == 'home'


async def test_import_from_url_builds_redesign_prompt(monkeypatch):
    async def fake_extract(url):
        return {
            'url': url,
            'design_system': {'name': 'Example'},
            'meta': {
                'title': 'Example',
                'description': 'A description',
                'headings': ['One', 'Two'],
                'nav': [],
                'text_excerpt': '',
            },
        }

    from app.services import design_system_service

    monkeypatch.setattr(design_system_service, 'extract_from_url', fake_extract)
    result = await import_from_url('https://example.com')
    assert result['url'] == 'https://example.com'
    assert 'Redesign the website Example' in result['prompt']
    assert 'Original headings: One; Two' in result['prompt']


# ── Ready-provider pipeline branches ─────────────────────────────────────────


async def test_generate_structured_ready_provider_plans_and_repairs(monkeypatch):
    from app.config import settings
    from app.services import pipeline_service
    from app.services.llm_service import _sse_event

    captured: dict = {}
    qa_calls: list[str] = []

    async def fake_spec(prompt, **kwargs):
        return deterministic_spec('Landing page for a coffee roastery')

    async def fake_plan(provider, prompt, **kwargs):
        yield _sse_event('plan', '## Plan from provider')

    async def fake_generate(prompt, **kwargs):
        captured.update(kwargs)
        yield _sse_event('code', '<!DOCTYPE html><html><body>Draft</body></html>')
        yield _sse_event('complete', '<!DOCTYPE html><html><body>Draft</body></html>')

    async def fake_iterate(system_prompt, history, current_code, user_message, **kwargs):
        captured['repair_user_extra'] = kwargs.get('user_extra')
        yield _sse_event('complete', '<!DOCTYPE html><html><body>Repaired</body></html>')

    async def fake_qa(html, **kwargs):
        qa_calls.append(html)
        passed = len(qa_calls) > 1
        issues = (
            [] if passed else [{'severity': 'error', 'category': 'a11y', 'message': 'Missing alt'}]
        )
        return {'score': 95 if passed else 70, 'passed': passed, 'issues': issues}

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, 'build_spec', fake_spec)
    monkeypatch.setattr(pipeline_service, 'stream_plan', fake_plan)
    monkeypatch.setattr(pipeline_service, '_generate_code', fake_generate)
    monkeypatch.setattr(pipeline_service, '_iterate_code', fake_iterate)
    monkeypatch.setattr(pipeline_service, 'run_qa', fake_qa)
    monkeypatch.setattr(settings, 'qa_enabled', True)
    monkeypatch.setattr(settings, 'qa_auto_fix', True)
    monkeypatch.setattr(settings, 'qa_max_fix_rounds', 2)

    events = [
        sse
        async for sse in pipeline_service.generate_structured(
            'Landing page for a coffee roastery',
            plan=True,
            auto_qa=True,
            skip_status=True,
            session_id='sess-1',
        )
    ]
    payloads = [json.loads(event[6:]) for event in events if event.startswith('data: ')]
    types = [payload['type'] for payload in payloads]
    assert 'plan' in types
    assert types.count('qa') == 2
    assert 'repair' in types
    assert payloads[-1] == {
        'type': 'complete',
        'content': '<!DOCTYPE html><html><body>Repaired</body></html>',
    }
    assert captured['plan_text'] == '## Plan from provider'
    assert 'AUTOMATED QA' in captured['repair_user_extra']


async def test_generate_structured_reports_empty_generation(monkeypatch):
    from app.services import pipeline_service
    from app.services.llm_service import _sse_event

    async def fake_spec(prompt, **kwargs):
        return deterministic_spec('Landing page')

    async def fake_generate(prompt, **kwargs):
        yield _sse_event('code', '<html>partial')

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, 'build_spec', fake_spec)
    monkeypatch.setattr(pipeline_service, '_generate_code', fake_generate)

    events = [
        sse
        async for sse in pipeline_service.generate_structured(
            'Landing page', auto_qa=False, skip_status=True
        )
    ]
    payloads = [json.loads(event[6:]) for event in events if event.startswith('data: ')]
    assert payloads[-1] == {'type': 'error', 'content': 'empty_generation'}


async def test_iterate_structured_ready_provider_plans_and_repairs(monkeypatch):
    from app.config import settings
    from app.services import pipeline_service
    from app.services.llm_service import _sse_event

    captured: dict = {}
    qa_calls: list[str] = []

    async def fake_plan(provider, prompt, **kwargs):
        yield _sse_event('plan', '## Change plan')

    async def fake_iterate(system_prompt, history, current_code, user_message, **kwargs):
        if kwargs.get('user_extra'):
            yield _sse_event('complete', _HTML.replace('Copy', 'Repaired copy'))
        else:
            captured.update(kwargs)
            yield _sse_event('complete', _HTML.replace('Copy', 'Updated copy'))

    async def fake_qa(html, **kwargs):
        qa_calls.append(html)
        passed = len(qa_calls) > 1
        issues = (
            [] if passed else [{'severity': 'error', 'category': 'a11y', 'message': 'Missing alt'}]
        )
        return {'score': 95 if passed else 70, 'passed': passed, 'issues': issues}

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, 'stream_plan', fake_plan)
    monkeypatch.setattr(pipeline_service, '_iterate_code', fake_iterate)
    monkeypatch.setattr(pipeline_service, 'run_qa', fake_qa)
    monkeypatch.setattr(settings, 'qa_enabled', True)
    monkeypatch.setattr(settings, 'qa_auto_fix', True)
    monkeypatch.setattr(settings, 'qa_max_fix_rounds', 2)

    events = [
        sse
        async for sse in pipeline_service.iterate_structured(
            'system prompt',
            [],
            _HTML,
            'Make it warmer',
            plan=True,
            auto_qa=True,
            skip_status=True,
            design_system={'name': 'Brand'},
            brief={'audience': 'Founders'},
            locked_sections=['features'],
            session_id='sess-1',
        )
    ]
    payloads = [json.loads(event[6:]) for event in events if event.startswith('data: ')]
    types = [payload['type'] for payload in payloads]
    assert 'plan' in types
    assert types.count('qa') == 2
    assert 'repair' in types
    assert 'Repaired copy' in payloads[-1]['content']
    assert captured['plan_text'] == '## Change plan'
    assert 'DESIGN BRIEF' in captured['system_extra']


async def test_iterate_structured_reports_empty_iteration(monkeypatch):
    from app.services import pipeline_service
    from app.services.llm_service import _sse_event

    async def fake_iterate(system_prompt, history, current_code, user_message, **kwargs):
        yield _sse_event('code', '<html>partial')

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, '_iterate_code', fake_iterate)

    events = [
        sse
        async for sse in pipeline_service.iterate_structured(
            'system', [], _HTML, 'Change it', auto_qa=False, skip_status=True
        )
    ]
    payloads = [json.loads(event[6:]) for event in events if event.startswith('data: ')]
    assert payloads[-1] == {'type': 'error', 'content': 'empty_iteration'}


async def test_regenerate_section_stream_ready_provider_returns_section(monkeypatch):
    from app.services import pipeline_service
    from app.services.llm_service import _sse_event

    captured: dict = {}

    async def fake_complete(provider, system_prompt, user_message, images=(), usage=None):
        captured['system'] = system_prompt
        captured['user'] = user_message
        yield _sse_event(
            'code',
            '<section data-purl-section="hero"><h1>Fresh hero</h1></section>',
        )

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_complete)

    events = [
        sse
        async for sse in pipeline_service.regenerate_section_stream(
            _HTML,
            'hero',
            'Make it bolder',
            design_system={'name': 'Brand'},
            plugins=[{'slug': 'seo', 'name': 'SEO', 'manifest': {'prompt': 'Add SEO'}}],
            brief={'audience': 'Founders'},
            session_id='sess-1',
        )
    ]
    payloads = [json.loads(event[6:]) for event in events if event.startswith('data: ')]
    assert payloads[0] == {'type': 'analysis', 'content': 'regenerate_section'}
    assert payloads[1]['type'] == 'section'
    assert 'Fresh hero' in payloads[1]['content']
    assert payloads[-1]['type'] == 'complete'
    assert 'Fresh hero' in payloads[-1]['content']
    assert 'Add SEO' in captured['system']
    assert 'DESIGN BRIEF' in captured['system']
    assert 'Make it bolder' in captured['user']


async def test_regenerate_section_stream_handles_missing_section_and_llm_errors(monkeypatch):
    from app.services import pipeline_service
    from app.services.llm_service import _sse_event

    missing = [
        sse async for sse in pipeline_service.regenerate_section_stream(_HTML, 'missing', 'x')
    ]
    assert json.loads(missing[0][6:]) == {'type': 'error', 'content': 'section_not_found'}

    async def fake_error(provider, system_prompt, user_message, images=(), usage=None):
        yield _sse_event('error', 'llm_provider_error:503')

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_error)
    failed = [
        sse
        async for sse in pipeline_service.regenerate_section_stream(_HTML, 'hero', 'Make it bolder')
    ]
    assert json.loads(failed[-1][6:]) == {'type': 'error', 'content': 'llm_provider_error:503'}

    async def fake_no_html(provider, system_prompt, user_message, images=(), usage=None):
        yield _sse_event('code', 'no markup here')

    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_no_html)
    invalid = [
        sse
        async for sse in pipeline_service.regenerate_section_stream(_HTML, 'hero', 'Make it bolder')
    ]
    assert json.loads(invalid[-1][6:]) == {
        'type': 'error',
        'content': 'section_generation_failed',
    }


async def test_build_site_plan_falls_back_on_invalid_or_failed_llm(monkeypatch):
    from app.services import pipeline_service
    from app.services.llm_service import _sse_event

    async def fake_invalid(provider, system_prompt, user_message, images=(), usage=None):
        yield _sse_event('code', 'not json')

    monkeypatch.setattr(pipeline_service, 'resolve_provider', lambda model=None: _READY)
    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_invalid)
    fallback = await pipeline_service.build_site_plan('Landing page for a coffee roastery')
    assert fallback['page_type'] == 'landing'

    async def fake_raises(provider, system_prompt, user_message, images=(), usage=None):
        raise RuntimeError('provider down')
        yield  # pragma: no cover

    monkeypatch.setattr(pipeline_service, '_stream_llm_complete', fake_raises)
    failed = await pipeline_service.build_site_plan('Landing page for a coffee roastery')
    assert failed['page_type'] == 'landing'
