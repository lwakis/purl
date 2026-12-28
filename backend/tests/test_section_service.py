"""Unit tests for section splitting, reordering and element patching."""

import pytest

from app.services.section_service import (
    ensure_section_markers,
    escape_text,
    extract_element_info,
    extract_section,
    insert_section,
    patch_element,
    preserve_locked_sections,
    reorder_sections,
    replace_section,
    section_ids,
    section_prompt_context,
    semantic_diff,
    split_sections,
    transfer_section,
)

_PAGE = (
    '<!DOCTYPE html><html><head><title>Page</title></head><body>'
    '<header data-purl-section="header"><h1>Site</h1></header>'
    '<section id="hero" data-purl-section="hero"><h2>Hero title</h2><p>Copy</p></section>'
    '<section aria-label="Features" data-purl-section="features"><p>Features</p></section>'
    '<footer data-purl-section="footer"><p>Footer</p></footer>'
    '</body></html>'
)


def test_split_sections_uses_markers_ids_and_titles():
    sections = split_sections(_PAGE)

    assert [section['id'] for section in sections] == ['header', 'hero', 'features', 'footer']
    assert sections[0]['title'] == 'Site'
    assert sections[1]['title'] == 'Hero title'
    assert sections[2]['title'] == 'Features'
    assert sections[3]['title'] == 'Footer'


def test_split_sections_falls_back_to_top_level_blocks():
    html = '<html><body><div id="a">A</div><div>B</div><section>C</section></body></html>'
    sections = split_sections(html)
    assert [section['id'] for section in sections] == ['a', 'section-2']


def test_split_sections_dedupes_duplicate_ids():
    html = '<html><body><section id="hero">A</section><section id="hero">B</section></body></html>'
    sections = split_sections(html)
    assert [section['id'] for section in sections] == ['hero', 'hero-2']


def test_semantic_diff_reports_added_removed_changed_and_unchanged():
    old = (
        '<html><body>'
        '<section data-purl-section="hero"><h1>Old</h1></section>'
        '<section data-purl-section="removed"><h1>Gone</h1></section>'
        '<section data-purl-section="same"><h1>Same</h1></section>'
        '</body></html>'
    )
    new = (
        '<html><body>'
        '<section data-purl-section="hero"><h1>New</h1></section>'
        '<section data-purl-section="same"><h1>Same</h1></section>'
        '<section data-purl-section="added"><h1>Added</h1></section>'
        '</body></html>'
    )

    diff = semantic_diff(old, new)
    statuses = {section['id']: section['status'] for section in diff['sections']}

    assert statuses == {
        'hero': 'changed',
        'same': 'unchanged',
        'added': 'added',
        'removed': 'removed',
    }
    assert diff['summary'] == {'added': 1, 'removed': 1, 'changed': 1, 'unchanged': 1}


def test_ensure_section_markers_adds_missing_markers():
    html = '<html><body><section id="hero">A</section><section>B</section></body></html>'
    marked = ensure_section_markers(html)
    assert 'data-purl-section="hero"' in marked
    assert 'data-purl-section="section-2"' in marked
    assert ensure_section_markers(marked) == marked


def test_replace_section_handles_fragments_and_errors():
    replaced = replace_section(_PAGE, 'hero', '<section><h2>New hero</h2></section>')
    assert 'New hero' in replaced
    assert 'data-purl-section="hero"' in replaced

    wrapped = replace_section(_PAGE, 'hero', '<html><body><section>Wrapped</section></body></html>')
    assert 'Wrapped' in wrapped

    with pytest.raises(ValueError, match='Section not found'):
        replace_section(_PAGE, 'missing', '<section>X</section>')
    with pytest.raises(ValueError, match='Replacement section is empty'):
        replace_section(_PAGE, 'hero', '   ')


def test_reorder_sections_and_errors():
    reordered = reorder_sections(_PAGE, ['footer', 'hero', 'unknown'])
    ids = section_ids(reordered)
    assert ids[:2] == ['footer', 'hero']
    assert set(ids) == {'header', 'hero', 'features', 'footer'}

    assert reorder_sections('<html><body></body></html>', ['x']) == '<html><body></body></html>'

    nested = (
        '<html><body><section data-purl-section="a"><section data-purl-section="b">B</section>'
        '</section></body></html>'
    )
    with pytest.raises(ValueError, match='share a parent'):
        reorder_sections(nested, ['b', 'a'])


def test_extract_and_insert_section():
    extracted = extract_section(_PAGE, 'hero')
    assert 'Hero title' in extracted
    with pytest.raises(ValueError, match='Section not found'):
        extract_section(_PAGE, 'missing')

    inserted = insert_section(_PAGE, '<section data-purl-section="new"><h2>New</h2></section>', 1)
    assert section_ids(inserted)[1] == 'new'

    before_footer = insert_section(_PAGE, '<section data-purl-section="cta">CTA</section>')
    assert section_ids(before_footer)[-2:] == ['cta', 'footer']

    appended = insert_section('<html><body></body></html>', '<section>Only</section>')
    assert 'Only' in appended

    with pytest.raises(ValueError, match='Section is empty'):
        insert_section(_PAGE, '   ')


def test_transfer_section_replaces_or_inserts():
    target = '<html><body><section data-purl-section="hero"><h1>Old</h1></section></body></html>'
    replaced = transfer_section(_PAGE, target, 'hero')
    assert 'Hero title' in replaced

    inserted = transfer_section(
        _PAGE, '<html><body><section data-purl-section="x">X</section></body></html>', 'footer'
    )
    assert 'Footer' in inserted
    assert 'footer' in section_ids(inserted)


def test_preserve_locked_sections_restores_and_reinserts():
    old = (
        '<html><body>'
        '<section data-purl-section="header"><h1>Locked</h1></section>'
        '<section data-purl-section="hero"><h1>Old hero</h1></section>'
        '</body></html>'
    )
    new = (
        '<html><body>'
        '<section data-purl-section="header"><h1>Changed</h1></section>'
        '<section data-purl-section="hero"><h1>New hero</h1></section>'
        '</body></html>'
    )

    preserved = preserve_locked_sections(old, new, ['header'])
    assert 'Locked' in preserved
    assert 'Changed' not in preserved

    reinserted = preserve_locked_sections(
        old,
        '<html><body><section data-purl-section="hero"><h1>New</h1></section></body></html>',
        ['header'],
    )
    assert 'Locked' in reinserted

    assert preserve_locked_sections(old, new, []) == new
    assert preserve_locked_sections(old, new, ['missing']) == new


def test_patch_element_supports_text_html_attributes_styles_and_states():
    html = '<!DOCTYPE html><html><head></head><body><h1 id="t" class="old" style="color: red">Old</h1></body></html>'

    patched = patch_element(
        html,
        '#t',
        {
            'text': 'New',
            'attributes': {'class': 'new', 'data-x': '1', 'style': None},
            'styles': {'color': 'blue', 'font-size': '20px'},
            'responsive': {'mobile': {'font-size': '16px'}, 'tablet': {'font-size': '18px'}},
            'states': {'hover': {'color': 'green'}, 'focus': {'outline': '2px solid'}},
        },
    )
    assert 'New' in patched
    assert 'class="new"' in patched
    assert 'data-x="1"' in patched
    assert 'color: blue' in patched
    assert 'font-size: 20px' in patched
    assert 'data-purl-responsive="#t"' in patched
    assert '@media (max-width: 640px)' in patched
    assert 'data-purl-states="#t"' in patched
    assert '#t:hover' in patched

    html_patched = patch_element(html, '#t', {'html': '<span>Inner</span>'})
    assert '<span>Inner</span>' in html_patched

    cleared = patch_element(html, '#t', {'styles': {'color': ''}})
    assert 'style' not in cleared.split('<h1', 1)[1].split('>', 1)[0]

    with pytest.raises(ValueError, match='Invalid selector'):
        patch_element(html, '[[[', {'text': 'x'})
    with pytest.raises(ValueError, match='Element not found'):
        patch_element(html, '#missing', {'text': 'x'})


def test_extract_element_info_and_section_prompt_context():
    info = extract_element_info(_PAGE, '#hero')
    assert info['tag'] == 'section'
    assert info['text'] == 'Hero title Copy'
    assert info['attributes']['id'] == 'hero'

    context = section_prompt_context(_PAGE, 'hero')
    assert context['section']['id'] == 'hero'
    assert context['previous'] == 'Site'
    assert context['next'] == 'Features'
    assert context['total'] == 4

    with pytest.raises(ValueError, match='Section not found'):
        section_prompt_context(_PAGE, 'missing')
    with pytest.raises(ValueError, match='Invalid selector'):
        extract_element_info(_PAGE, '[[[')
    with pytest.raises(ValueError, match='Element not found'):
        extract_element_info(_PAGE, '#missing')


def test_escape_text_escapes_markup_but_not_quotes():
    assert escape_text('<b>Hi</b> & "x"') == '&lt;b&gt;Hi&lt;/b&gt; &amp; "x"'
