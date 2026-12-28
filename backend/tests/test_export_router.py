"""Tests for the multi-format and presentation export endpoints."""

from __future__ import annotations

from app.config import settings
from app.routers import export as export_router

_HTML = '<!DOCTYPE html><html><head></head><body><h1>Hi</h1></body></html>'


def test_export_rate_limit_returns_429(client, monkeypatch):
    monkeypatch.setattr(settings, 'rate_limit_per_hour', 0)
    resp = client.post('/api/export', json={'code': _HTML, 'format': 'html'})
    assert resp.status_code == 429
    assert 'Retry-After' in resp.headers


def test_presentation_rate_limit_returns_429(client, monkeypatch):
    monkeypatch.setattr(settings, 'rate_limit_per_hour', 0)
    resp = client.post('/api/export/presentation', json={'code': _HTML, 'format': 'png'})
    assert resp.status_code == 429
    assert 'Retry-After' in resp.headers


def test_export_uses_project_design_system_when_request_omits_it(
    client, create_project, monkeypatch
):
    design_system = {'name': 'Brand', 'tokens': {'colors': {'primary': '#123456'}}}
    project = create_project(design_system=design_system)
    captured: dict = {}

    def fake_build_export(code, fmt, *, design_system=None):
        captured['design_system'] = design_system
        return {
            'content': b'ok',
            'media_type': 'application/zip',
            'filename': 'export.zip',
            'verified': True,
        }

    monkeypatch.setattr(export_router, 'build_export', fake_build_export)
    resp = client.post(
        '/api/export',
        json={'code': _HTML, 'format': 'html', 'project_id': project['id']},
    )
    assert resp.status_code == 200
    assert captured['design_system'] == design_system


def test_export_request_design_system_overrides_project(client, create_project, monkeypatch):
    project = create_project(design_system={'name': 'Project'})
    captured: dict = {}

    def fake_build_export(code, fmt, *, design_system=None):
        captured['design_system'] = design_system
        return {
            'content': b'ok',
            'media_type': 'application/zip',
            'filename': 'export.zip',
            'verified': True,
        }

    monkeypatch.setattr(export_router, 'build_export', fake_build_export)
    resp = client.post(
        '/api/export',
        json={
            'code': _HTML,
            'format': 'html',
            'project_id': project['id'],
            'design_system': {'name': 'Request'},
        },
    )
    assert resp.status_code == 200
    assert captured['design_system'] == {'name': 'Request'}


def test_export_invalid_format_returns_400(client):
    resp = client.post('/api/export', json={'code': _HTML, 'format': 'unknown'})
    assert resp.status_code == 400


def test_export_verify_build_skipped_sets_header(client, monkeypatch):
    monkeypatch.setattr(
        export_router,
        'verify_export_build',
        lambda *args, **kwargs: {'ok': True, 'skipped': True},
    )
    resp = client.post('/api/export', json={'code': _HTML, 'format': 'react', 'verify_build': True})
    assert resp.status_code == 200
    assert resp.headers['X-Purl-Build-Checked'] == 'skipped'


def test_export_verify_build_failure_without_error_message(client, monkeypatch):
    monkeypatch.setattr(
        export_router,
        'verify_export_build',
        lambda *args, **kwargs: {'ok': False, 'skipped': False},
    )
    resp = client.post('/api/export', json={'code': _HTML, 'format': 'react', 'verify_build': True})
    assert resp.status_code == 422
    assert resp.json()['detail'] == 'Export build failed'


def test_presentation_export_passes_full_page_flag(client, monkeypatch):
    captured: dict = {}

    def fake_render(code, fmt, full_page):
        captured.update(code=code, fmt=fmt, full_page=full_page)
        return b'PNG'

    monkeypatch.setattr(export_router, 'render_presentation', fake_render)
    resp = client.post(
        '/api/export/presentation',
        json={'code': _HTML, 'format': 'png', 'full_page': False},
    )
    assert resp.status_code == 200
    assert captured == {'code': _HTML, 'fmt': 'png', 'full_page': False}
    assert resp.headers['content-disposition'] == 'attachment; filename="presentation.png"'


def test_presentation_export_maps_value_and_runtime_errors(client, monkeypatch):
    def raise_value(code, fmt, full_page):
        raise ValueError('bad page')

    monkeypatch.setattr(export_router, 'render_presentation', raise_value)
    bad = client.post('/api/export/presentation', json={'code': _HTML, 'format': 'pdf'})
    assert bad.status_code == 400
    assert bad.json()['detail'] == 'bad page'

    def raise_runtime(code, fmt, full_page):
        raise RuntimeError('browser unavailable')

    monkeypatch.setattr(export_router, 'render_presentation', raise_runtime)
    unavailable = client.post('/api/export/presentation', json={'code': _HTML, 'format': 'pdf'})
    assert unavailable.status_code == 503
    assert unavailable.json()['detail'] == 'browser unavailable'
