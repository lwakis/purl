"""Tests for design-platform features: variants, review comments, assets, handoff and responsive patches."""

from __future__ import annotations

import io
import json
import zipfile

from app.services.section_service import patch_element


def test_variants_endpoint_returns_distinct_directions(client):
    resp = client.post(
        '/api/variants',
        json={
            'prompt': 'Landing page for a coffee roastery',
            'count': 3,
            'session_id': 'variant-test',
        },
    )
    assert resp.status_code == 200, resp.text
    variants = resp.json()['variants']
    assert len(variants) == 3
    assert [item['id'] for item in variants] == ['variant-1', 'variant-2', 'variant-3']
    htmls = [item['html'] for item in variants]
    assert all(html.startswith('<!DOCTYPE html>') for html in htmls)
    assert len(set(htmls)) == 3
    assert all(item['design'] for item in variants)
    assert all(item['qa']['score'] > 0 for item in variants)


def test_review_comments_crud(client, create_project):
    project = create_project()
    project_id = project['id']

    created = client.post(
        f'/api/projects/{project_id}/comments',
        json={
            'page_slug': 'home',
            'x': 42.5,
            'y': 18.0,
            'selector': 'h1',
            'text': 'Make the headline shorter',
            'author': 'Client',
        },
    )
    assert created.status_code == 201, created.text
    comment = created.json()
    assert comment['status'] == 'open'
    assert comment['text'] == 'Make the headline shorter'

    listed = client.get(f'/api/projects/{project_id}/comments?page_slug=home')
    assert listed.status_code == 200
    assert [item['id'] for item in listed.json()['comments']] == [comment['id']]

    resolved = client.put(
        f'/api/projects/{project_id}/comments/{comment["id"]}',
        json={'status': 'resolved', 'text': 'Done'},
    )
    assert resolved.status_code == 200
    assert resolved.json()['status'] == 'resolved'
    assert resolved.json()['text'] == 'Done'

    deleted = client.delete(f'/api/projects/{project_id}/comments/{comment["id"]}')
    assert deleted.status_code == 204
    assert client.get(f'/api/projects/{project_id}/comments').json()['comments'] == []


def test_asset_library_crud(client, create_project):
    project = create_project()
    project_id = project['id']
    data_url = 'data:image/png;base64,iVBORw0KGgo='

    created = client.post(
        f'/api/projects/{project_id}/assets',
        json={
            'name': 'logo.png',
            'mime': 'image/png',
            'data_url': data_url,
            'width': 64,
            'height': 64,
            'note': 'Warm editorial reference',
            'kind': 'reference',
        },
    )
    assert created.status_code == 201, created.text
    asset = created.json()
    assert asset['name'] == 'logo.png'
    assert asset['data_url'] == data_url
    assert asset['note'] == 'Warm editorial reference'
    assert asset['kind'] == 'reference'

    listed = client.get(f'/api/projects/{project_id}/assets')
    assert listed.status_code == 200
    assert [item['id'] for item in listed.json()['assets']] == [asset['id']]

    deleted = client.delete(f'/api/projects/{project_id}/assets/{asset["id"]}')
    assert deleted.status_code == 204
    assert client.get(f'/api/projects/{project_id}/assets').json()['assets'] == []

    invalid = client.post(
        f'/api/projects/{project_id}/assets',
        json={'name': 'bad.txt', 'mime': 'text/plain', 'data_url': 'not-a-data-url'},
    )
    assert invalid.status_code == 422


def test_handoff_export_contains_design_spec_pages_comments_and_assets(client, create_project):
    project = create_project(
        name='Coffee brand',
        current_code='<!DOCTYPE html><html><body><section data-purl-section="hero"><h1>Coffee</h1></section></body></html>',
        design_system={
            'name': 'Coffee',
            'tokens': {'colors': {'primary': '#B4532A', 'background': '#FBF6EF'}},
        },
    )
    project_id = project['id']
    client.post(
        f'/api/projects/{project_id}/comments',
        json={'page_slug': 'home', 'x': 10, 'y': 20, 'text': 'Tighten hero spacing'},
    )
    client.post(
        f'/api/projects/{project_id}/assets',
        json={
            'name': 'bean.png',
            'mime': 'image/png',
            'data_url': 'data:image/png;base64,AAAA',
            'width': 32,
            'height': 32,
        },
    )

    resp = client.get(f'/api/projects/{project_id}/design-system/export?format=handoff')
    assert resp.status_code == 200, resp.text
    assert resp.headers['content-type'] == 'application/zip'
    with zipfile.ZipFile(io.BytesIO(resp.content)) as archive:
        names = set(archive.namelist())
        assert {
            'README.md',
            'HANDOFF.md',
            'DESIGN.md',
            'tokens.json',
            'tailwind.config.js',
            'figma-variables.json',
            'figma-frames.json',
            'shadcn-theme.css',
            'comments.json',
            'assets.json',
            'pages/home.html',
        } <= names
        handoff = archive.read('HANDOFF.md').decode()
        assert 'Coffee brand' in handoff
        assert 'Tighten hero spacing' in handoff
        assert 'bean.png' in handoff
        assert 'hero' in handoff
        comments = json.loads(archive.read('comments.json'))
        assert comments[0]['text'] == 'Tighten hero spacing'
        assets = json.loads(archive.read('assets.json'))
        assert assets[0]['name'] == 'bean.png'
        frames = json.loads(archive.read('figma-frames.json'))
        assert frames['frames'][0]['sections'][0]['texts'][0]['text'] == 'Coffee'


def test_figma_frames_export(client, create_project):
    project = create_project(
        name='Coffee',
        current_code=(
            '<!DOCTYPE html><html><body>'
            '<section data-purl-section="hero"><h1>Coffee</h1><p>Fresh roast</p>'
            '<a href="#">Order</a></section>'
            '<footer data-purl-section="footer"><p>Footer</p></footer>'
            '</body></html>'
        ),
        design_system={
            'name': 'Coffee',
            'tokens': {'colors': {'primary': '#B4532A', 'background': '#FBF6EF'}},
        },
    )
    resp = client.get(f'/api/projects/{project["id"]}/design-system/export?format=figma-frames')
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data['source'] == 'purl'
    assert data['width'] == 1440
    frame = data['frames'][0]
    assert frame['width'] == 1440
    assert frame['sections'][0]['name'] == 'Coffee'
    texts = [item['text'] for item in frame['sections'][0]['texts']]
    assert 'Coffee' in texts
    assert 'Fresh roast' in texts
    assert 'Order' in texts
    assert frame['sections'][1]['height'] == 240


def test_patch_element_supports_responsive_overrides():
    html = '<!DOCTYPE html><html><head></head><body><h1 class="title">Hi</h1></body></html>'
    patched = patch_element(
        html,
        'h1.title',
        {'responsive': {'mobile': {'font-size': '1.5rem'}, 'tablet': {'padding': '8px'}}},
    )
    assert '@media (max-width: 640px)' in patched
    assert 'h1.title { font-size: 1.5rem }' in patched
    assert '@media (max-width: 1024px)' in patched
    assert 'data-purl-responsive="h1.title"' in patched

    again = patch_element(
        patched,
        'h1.title',
        {'responsive': {'mobile': {'font-size': '1.25rem'}}},
    )
    assert again.count('data-purl-responsive="h1.title"') == 1
    assert 'font-size: 1.25rem' in again
    assert 'font-size: 1.5rem' not in again


def test_patch_element_supports_hover_and_focus_states():
    html = '<!DOCTYPE html><html><head></head><body><a class="cta">Go</a></body></html>'
    patched = patch_element(
        html,
        'a.cta',
        {'states': {'hover': {'background-color': '#111'}, 'focus': {'outline': '2px solid #111'}}},
    )
    assert 'a.cta:hover { background-color: #111 }' in patched
    assert 'a.cta:focus-visible { outline: 2px solid #111 }' in patched
    assert 'data-purl-states="a.cta"' in patched

    again = patch_element(patched, 'a.cta', {'states': {'hover': {'color': '#fff'}}})
    assert again.count('data-purl-states="a.cta"') == 1
    assert 'a.cta:hover { color: #fff }' in again
    assert 'background-color: #111' not in again


def test_public_share_review_comments(client, create_project):
    project = create_project(
        current_code=(
            '<!DOCTYPE html><html lang="ru"><head><title>X</title></head>'
            '<body><h1>Hi</h1></body></html>'
        )
    )
    project_id = project['id']
    link = client.post(f'/api/projects/{project_id}/share', json={}).json()
    token = link['token']

    plain = client.get(f'/share/{token}')
    assert plain.status_code == 200
    assert 'purl-review' not in plain.text

    reviewed = client.get(f'/share/{token}?review=true')
    assert reviewed.status_code == 200
    assert 'purl-review' in reviewed.text
    assert 'Комментировать' in reviewed.text
    assert "connect-src 'self'" in reviewed.headers['content-security-policy']

    created = client.post(
        f'/api/share/{token}/comments',
        json={'text': 'Tighten hero', 'author': 'Client', 'x': 25, 'y': 40, 'page_slug': ''},
    )
    assert created.status_code == 201, created.text
    comment = created.json()
    assert comment['text'] == 'Tighten hero'
    assert comment['author'] == 'Client'

    listed = client.get(f'/api/share/{token}/comments')
    assert [item['id'] for item in listed.json()['comments']] == [comment['id']]
    workspace = client.get(f'/api/projects/{project_id}/comments')
    assert any(item['text'] == 'Tighten hero' for item in workspace.json()['comments'])
    assert client.post('/api/share/missing/comments', json={'text': 'x'}).status_code == 404


def test_section_library_lists_and_inserts_templates(client):
    library = client.post(
        '/api/sections/library',
        json={'design_system': {'tokens': {'colors': {'primary': '#B4532A'}}}},
    )
    assert library.status_code == 200
    templates = library.json()['templates']
    assert len(templates) >= 6
    assert any(item['id'] == 'pricing-tiers' for item in templates)
    pricing = next(item for item in templates if item['id'] == 'pricing-tiers')
    assert '#B4532A' in pricing['html']

    code = (
        '<!DOCTYPE html><html><body>'
        '<section data-purl-section="hero"><h1>Hi</h1></section>'
        '<footer data-purl-section="footer"><p>Footer</p></footer>'
        '</body></html>'
    )
    inserted = client.post(
        '/api/sections/insert',
        json={
            'code': code,
            'template_id': 'pricing-tiers',
            'after_section_id': 'hero',
            'design_system': {'tokens': {'colors': {'primary': '#B4532A'}}},
        },
    )
    assert inserted.status_code == 200, inserted.text
    updated = inserted.json()['code']
    assert 'data-purl-section="pricing-tiers"' in updated
    assert updated.index('pricing-tiers') < updated.index('footer')
    assert (
        client.post(
            '/api/sections/insert', json={'code': code, 'template_id': 'missing'}
        ).status_code
        == 400
    )


def test_content_extract_and_apply(client):
    code = (
        '<!DOCTYPE html><html><body>'
        '<section data-purl-section="hero"><h1>Old headline</h1>'
        '<p>Body <strong>bold</strong></p><a href="#">CTA</a></section>'
        '</body></html>'
    )
    extracted = client.post('/api/content/extract', json={'code': code})
    assert extracted.status_code == 200
    items = extracted.json()['items']
    assert any(item['text'] == 'Old headline' for item in items)
    assert any(item['text'] == 'CTA' for item in items)
    assert not any(item['text'] == 'Body bold' for item in items)
    selector = next(item['selector'] for item in items if item['text'] == 'Old headline')
    applied = client.post(
        '/api/content/apply',
        json={'code': code, 'edits': [{'selector': selector, 'text': 'New headline'}]},
    )
    assert applied.status_code == 200
    body = applied.json()
    assert body['updated'] == 1
    assert 'New headline' in body['code']
    assert 'Old headline' not in body['code']


def test_presentation_export_endpoint(client, monkeypatch):
    import app.routers.export as export_router

    monkeypatch.setattr(
        export_router,
        'render_presentation',
        lambda code, fmt, full_page: b'PNGDATA' if fmt == 'png' else b'PDFDATA',
    )
    png = client.post(
        '/api/export/presentation',
        json={'code': '<html><body>Hi</body></html>', 'format': 'png'},
    )
    assert png.status_code == 200
    assert png.headers['content-type'] == 'image/png'
    assert png.content == b'PNGDATA'
    pdf = client.post(
        '/api/export/presentation',
        json={'code': '<html><body>Hi</body></html>', 'format': 'pdf'},
    )
    assert pdf.status_code == 200
    assert pdf.headers['content-type'] == 'application/pdf'
    assert pdf.content == b'PDFDATA'


def test_section_variants_endpoint(client):
    code = (
        '<!DOCTYPE html><html><head></head><body>'
        '<section data-purl-section="hero"><h1>Hi</h1><p>Text</p></section>'
        '<footer data-purl-section="footer"><p>Footer</p></footer>'
        '</body></html>'
    )
    resp = client.post(
        '/api/sections/variants',
        json={'code': code, 'section_id': 'hero', 'instruction': 'Make it bolder', 'count': 3},
    )
    assert resp.status_code == 200, resp.text
    variants = resp.json()['variants']
    assert len(variants) == 3
    assert [item['label'] for item in variants] == ['A', 'B', 'C']
    assert len({item['html'] for item in variants}) == 3
    assert all('data-purl-variant' in item['html'] for item in variants)
    assert all('footer' in item['html'] for item in variants)
    missing = client.post(
        '/api/sections/variants',
        json={'code': code, 'section_id': 'missing', 'instruction': 'x'},
    )
    assert missing.status_code == 400


def test_project_brief_round_trip_and_prompt_block(client, create_project):
    from app.services.pipeline_service import brief_prompt_block, deterministic_spec

    project = create_project()
    brief = {
        'audience': 'Independent coffee roasters',
        'goal': 'Book wholesale tastings',
        'tone': 'Warm and editorial',
        'must_have': ['Pricing', 'Testimonials'],
        'avoid': 'Stock photos',
        'references': 'Morrow Coffee, Kinfolk',
    }
    updated = client.put(f'/api/projects/{project["id"]}', json={'brief': brief})
    assert updated.status_code == 200
    assert updated.json()['brief'] == brief
    fetched = client.get(f'/api/projects/{project["id"]}').json()
    assert fetched['brief']['audience'] == 'Independent coffee roasters'

    block = brief_prompt_block(brief)
    assert 'Audience: Independent coffee roasters' in block
    assert 'Must-have sections: Pricing, Testimonials' in block
    spec = deterministic_spec('Landing page for a coffee roastery', brief=brief)
    assert spec['audience'] == 'Independent coffee roasters'
    assert spec['goal'] == 'Book wholesale tastings'
    assert any(section['title'] == 'Pricing' for section in spec['sections'])

    moodboard_block = brief_prompt_block(
        {**brief, 'moodboard': ['Warm paper texture', 'Editorial grid']}
    )
    assert 'Moodboard references: Warm paper texture; Editorial grid' in moodboard_block

    client.post(
        f'/api/projects/{project["id"]}/assets',
        json={
            'name': 'reference.png',
            'mime': 'image/png',
            'data_url': 'data:image/png;base64,iVBORw0KGgo=',
            'note': 'Warm paper texture',
            'kind': 'reference',
        },
    )
    import asyncio

    from app.routers.generate import _load_project_brief, _load_project_moodboard_images

    loaded = asyncio.run(_load_project_brief(project['id']))
    assert loaded is not None
    assert loaded['moodboard'] == ['Warm paper texture']
    images = asyncio.run(_load_project_moodboard_images(project['id']))
    assert images == ['data:image/png;base64,iVBORw0KGgo=']


def test_design_system_prompt_includes_brand_kit_and_lock():
    from app.services.design_system_service import design_system_prompt_block

    block = design_system_prompt_block(
        {
            'name': 'Coffee',
            'locked': True,
            'tokens': {'colors': {'primary': '#B4532A'}},
            'brand_kit': {
                'logo_data_url': 'data:image/png;base64,iVBORw0KGgo=',
                'logo_alt': 'Coffee logo',
                'palette': ['#B4532A', '#FBF6EF'],
            },
        }
    )
    assert 'Brand palette: #B4532A, #FBF6EF' in block
    assert 'Brand logo is provided (alt: "Coffee logo")' in block
    assert 'tokens are locked' in block


def test_project_tags_and_favorite_round_trip(client, create_project):
    project = create_project()
    project_id = project['id']
    updated = client.put(
        f'/api/projects/{project_id}',
        json={'tags': ['brand', 'landing'], 'favorite': True},
    )
    assert updated.status_code == 200
    body = updated.json()
    assert body['tags'] == ['brand', 'landing']
    assert body['favorite'] is True

    fetched = client.get(f'/api/projects/{project_id}').json()
    assert fetched['tags'] == ['brand', 'landing']
    assert fetched['favorite'] is True


def test_figma_variables_import_merges_tokens(client, create_project):
    project = create_project()
    resp = client.post(
        f'/api/projects/{project["id"]}/design-system/import',
        json={
            'payload': {
                'name': 'Imported brand',
                'variables': {
                    'color/primary': {'type': 'color', 'value': '#123456'},
                    'color/background': {'type': 'color', 'value': '#FAFAF7'},
                    'font/display': {'type': 'fontFamilies', 'value': 'Fraunces'},
                    'font/body': {'type': 'fontFamilies', 'value': 'Manrope'},
                    'spacing/1': {'type': 'spacing', 'value': '6px'},
                    'spacing/2': {'type': 'spacing', 'value': '12px'},
                    'radius/1': {'type': 'borderRadius', 'value': '4px'},
                },
            }
        },
    )
    assert resp.status_code == 200, resp.text
    ds = resp.json()['design_system']
    assert ds['name'] == 'Imported brand'
    assert ds['tokens']['colors']['primary'] == '#123456'
    assert ds['tokens']['colors']['background'] == '#FAFAF7'
    assert ds['tokens']['fonts']['display'] == 'Fraunces'
    assert ds['tokens']['fonts']['body'] == 'Manrope'
    assert ds['tokens']['spacing'][:2] == ['6px', '12px']
    assert ds['tokens']['radii'][0] == '4px'

    tokens = client.post(
        f'/api/projects/{project["id"]}/design-system/import',
        json={
            'payload': {
                'name': 'Tokens import',
                'tokens': {
                    'colors': {'primary': '#ABCDEF'},
                    'fonts': {'display': 'Sora', 'body': 'Inter'},
                },
            }
        },
    )
    assert tokens.status_code == 200, tokens.text
    assert tokens.json()['design_system']['tokens']['colors']['primary'] == '#ABCDEF'
    assert tokens.json()['design_system']['tokens']['fonts']['display'] == 'Sora'

    invalid = client.post(
        f'/api/projects/{project["id"]}/design-system/import',
        json={'payload': {'variables': 'nope'}},
    )
    assert invalid.status_code == 422


def test_content_audit_reports_copy_and_accessibility_issues(client):
    html = (
        '<!DOCTYPE html><html><body>'
        '<section data-purl-section="hero"><h1>' + 'Very long headline ' * 8 + '</h1>'
        '<img src="x.png"><a href="#"></a><button></button>'
        '<a href="#a">Buy now</a><a href="#b">Buy now</a><a href="#c">Buy now</a>'
        '<p>Lorem ipsum dolor sit amet</p></section></body></html>'
    )
    resp = client.post('/api/content/audit', json={'code': html})
    assert resp.status_code == 200, resp.text
    issues = resp.json()['issues']
    messages = ' '.join(item['message'] for item in issues)
    assert 'Image is missing alt text' in messages
    assert 'Link has no accessible text' in messages
    assert 'Button has no accessible text' in messages
    assert 'Heading is very long' in messages
    assert 'Repeated CTA text' in messages
    assert 'Lorem ipsum' in messages
    assert all(item['category'] in ('accessibility', 'copy') for item in issues)


def test_review_comment_severity_and_category(client, create_project):
    project = create_project()
    project_id = project['id']
    created = client.post(
        f'/api/projects/{project_id}/comments',
        json={
            'page_slug': 'home',
            'x': 10,
            'y': 20,
            'text': 'Fix contrast',
            'severity': 'high',
            'category': 'accessibility',
        },
    )
    assert created.status_code == 201, created.text
    comment = created.json()
    assert comment['severity'] == 'high'
    assert comment['category'] == 'accessibility'

    updated = client.put(
        f'/api/projects/{project_id}/comments/{comment["id"]}',
        json={'severity': 'low', 'category': 'copy'},
    )
    assert updated.status_code == 200
    assert updated.json()['severity'] == 'low'
    assert updated.json()['category'] == 'copy'

    invalid = client.post(
        f'/api/projects/{project_id}/comments',
        json={'text': 'Bad severity', 'severity': 'urgent'},
    )
    assert invalid.status_code == 422


def test_custom_section_library_round_trip(client, create_project):
    project = create_project()
    project_id = project['id']
    section_html = '<section data-purl-section="quote-band"><h2>Client quote</h2></section>'
    created = client.post(
        f'/api/projects/{project_id}/sections',
        json={
            'name': 'Quote band',
            'description': 'Saved from the current page',
            'category': 'social-proof',
            'html': section_html,
        },
    )
    assert created.status_code == 201, created.text
    section = created.json()
    assert section['name'] == 'Quote band'

    listed = client.get(f'/api/projects/{project_id}/sections')
    assert [item['id'] for item in listed.json()['sections']] == [section['id']]

    library = client.post(
        '/api/sections/library',
        json={'project_id': project_id, 'design_system': None},
    )
    assert library.status_code == 200, library.text
    templates = library.json()['templates']
    custom = next(item for item in templates if item['id'] == f'custom-{section["id"]}')
    assert custom['custom'] is True
    assert custom['html'] == section_html

    code = (
        '<!DOCTYPE html><html><body>'
        '<section data-purl-section="hero"><h1>Hi</h1></section>'
        '<footer data-purl-section="footer"><p>Footer</p></footer>'
        '</body></html>'
    )
    inserted = client.post(
        '/api/sections/insert',
        json={
            'code': code,
            'template_id': f'custom-{section["id"]}',
            'after_section_id': 'hero',
            'project_id': project_id,
        },
    )
    assert inserted.status_code == 200, inserted.text
    updated = inserted.json()['code']
    assert 'data-purl-section="quote-band"' in updated
    assert updated.index('quote-band') < updated.index('footer')

    deleted = client.delete(f'/api/projects/{project_id}/sections/{section["id"]}')
    assert deleted.status_code == 204
    assert client.get(f'/api/projects/{project_id}/sections').json()['sections'] == []


def test_design_system_css_and_tailwind_import(client, create_project):
    project = create_project()
    project_id = project['id']
    css = (
        ':root {\n'
        '  --background: 0 0% 100%;\n'
        '  --foreground: 222 47% 11%;\n'
        '  --card: #F7F5F0;\n'
        '  --primary: 12 80% 52%;\n'
        '  --muted-foreground: #6B665E;\n'
        '  --border: #E4DFD5;\n'
        '  --radius: 0.75rem;\n'
        '  --font-display: "Fraunces", serif;\n'
        '  --font-sans: "Manrope", sans-serif;\n'
        '}\n'
    )
    resp = client.post(
        f'/api/projects/{project_id}/design-system/import-css',
        json={'css': css},
    )
    assert resp.status_code == 200, resp.text
    ds = resp.json()['design_system']
    assert ds['tokens']['colors']['background'] == '#FFFFFF'
    assert ds['tokens']['colors']['text'] == '#0F1729'
    assert ds['tokens']['colors']['surface'] == '#F7F5F0'
    assert ds['tokens']['colors']['primary'] == '#E74A23'
    assert ds['tokens']['colors']['muted'] == '#6B665E'
    assert ds['tokens']['radii'][0] == '0.75rem'
    assert ds['tokens']['fonts']['display'] == 'Fraunces'
    assert ds['tokens']['fonts']['body'] == 'Manrope'

    tailwind = (
        'export default { theme: { extend: { '
        "colors: { primary: '#123456', background: '#FAFAF7' }, "
        "fontFamily: { display: ['Sora', 'sans-serif'], body: ['Inter', 'sans-serif'] }, "
        "borderRadius: { DEFAULT: '4px', lg: '12px' }, "
        "spacing: { sm: '6px', md: '12px' } "
        '} } };'
    )
    tw = client.post(
        f'/api/projects/{project_id}/design-system/import-css',
        json={'css': tailwind},
    )
    assert tw.status_code == 200, tw.text
    tw_ds = tw.json()['design_system']
    assert tw_ds['tokens']['colors']['primary'] == '#123456'
    assert tw_ds['tokens']['colors']['background'] == '#FAFAF7'
    assert tw_ds['tokens']['fonts']['display'] == 'Sora'
    assert tw_ds['tokens']['fonts']['body'] == 'Inter'
    assert tw_ds['tokens']['radii'][:2] == ['4px', '12px']
    assert tw_ds['tokens']['spacing'][:2] == ['6px', '12px']

    invalid = client.post(
        f'/api/projects/{project_id}/design-system/import-css',
        json={'css': 'body { color: red; }'},
    )
    assert invalid.status_code == 422


def test_presentation_deck_endpoint(client, monkeypatch):
    import app.routers.export as export_router

    captured = {}

    def fake_deck(pages):
        captured['pages'] = pages
        return b'DECKPDF'

    monkeypatch.setattr(export_router, 'render_presentation_deck', fake_deck)
    resp = client.post(
        '/api/export/presentation-deck',
        json={
            'pages': [
                {'title': 'Home', 'html': '<html><body><section>Home</section></body></html>'},
                {'title': 'About', 'html': '<html><body><section>About</section></body></html>'},
            ]
        },
    )
    assert resp.status_code == 200, resp.text
    assert resp.headers['content-type'] == 'application/pdf'
    assert resp.content == b'DECKPDF'
    assert [page['title'] for page in captured['pages']] == ['Home', 'About']


def test_build_deck_html_splits_sections():
    from app.services.export_service import build_deck_html

    deck = build_deck_html(
        [
            {
                'title': 'Home',
                'html': (
                    '<!DOCTYPE html><html><head><style>.hero{color:#111}</style></head><body>'
                    '<section data-purl-section="hero"><h1>Hi</h1></section>'
                    '<footer data-purl-section="footer"><p>Footer</p></footer>'
                    '</body></html>'
                ),
            }
        ]
    )
    assert deck.count('class="purl-slide"') == 2
    assert '.hero{color:#111}' in deck
    assert 'page-break-after: always' in deck
