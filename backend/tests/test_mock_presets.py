"""Mock-mode preset pages: seven handcrafted Morrow Coffee landing pages."""

from __future__ import annotations

from helpers import extract_complete_html

from app.presets import PRESETS
from app.services.mock_presets import PRESET_IDS, render_preset_page
from app.services.mock_provider import _mock_generate_html


def test_mock_preset_ids_match_style_catalog():
    assert PRESET_IDS == tuple(preset.id for preset in PRESETS)


def test_each_preset_renders_a_distinct_page():
    pages = {}
    for preset_id in PRESET_IDS:
        html = _mock_generate_html('Design a landing page for Morrow Coffee', preset=preset_id)
        assert html.startswith('<!DOCTYPE html>')
        assert f'data-preset="{preset_id}"' in html
        assert 'data-mock-theme="morrow"' in html
        assert 'Morrow Coffee Roasters' in html
        assert 'Coffee with a sense of place.' in html
        pages[preset_id] = html

    assert len(set(pages.values())) == len(PRESET_IDS)


def test_preset_pages_are_localized():
    html = _mock_generate_html('Создай лендинг для обжарщика кофе', preset='warm')
    assert '<html lang="ru">' in html
    assert 'Кофе с характером места.' in html
    assert 'Урожай этого месяца' in html


def test_unknown_preset_keeps_generic_mock():
    html = _mock_generate_html('Design a landing page', preset='does-not-exist')
    assert 'data-mock-theme="morrow"' not in html
    assert 'data-preset=' not in html


def test_plan_comment_precedes_preset_page():
    html = _mock_generate_html('Coffee roastery', plan=True, preset='retro')
    assert html.startswith('<!-- PLAN:')
    assert 'data-preset="retro"' in html


def test_render_preset_page_returns_none_for_unknown_id():
    assert render_preset_page('does-not-exist') is None


def test_generate_endpoint_uses_preset_mock(client):
    resp = client.post(
        '/api/generate',
        json={
            'prompt': 'Design a coffee roastery landing page',
            'preset': 'swiss',
        },
    )
    assert resp.status_code == 200
    html = extract_complete_html(resp.text)
    assert 'data-preset="swiss"' in html
    assert 'Coffee with a sense of place.' in html
