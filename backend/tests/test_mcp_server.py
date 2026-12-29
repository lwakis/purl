"""Unit tests for the stdio MCP server tools and JSON-RPC handling."""

import json

import pytest

from app import mcp_server
from app.mcp_server import _call_tool, _collect, handle_message

_HTML = '<!DOCTYPE html><html><head><title>Test</title></head><body><section data-purl-section="hero"><h1>Hello</h1><p>Copy</p></section></body></html>'


def _text(response):
    return json.loads(response['result']['content'][0]['text'])


async def test_collect_parses_code_complete_and_structured_events():
    async def stream():
        yield 'event: ping'
        yield 'data: ' + json.dumps({'type': 'plan', 'content': 'step 1'})
        yield 'data: ' + json.dumps({'type': 'plan', 'content': ' step 2'})
        yield 'data: ' + json.dumps({'type': 'code', 'content': '```html\n<div>x</div>\n```'})
        yield 'data: ' + json.dumps({'type': 'spec', 'content': '{"page_type":"landing"}'})
        yield 'data: ' + json.dumps({'type': 'qa', 'content': 'not-json'})
        yield 'data: ' + json.dumps({'type': 'error', 'content': 'boom'})

    result = await _collect(stream())

    assert result['plan'] == 'step 1 step 2'
    assert result['spec'] == {'page_type': 'landing'}
    assert result['qa'] == 'not-json'
    assert result['error'] == 'boom'
    assert result['html'] == '<div>x</div>'
    assert 'code' not in result


async def test_collect_prefers_complete_html():
    async def stream():
        yield 'data: ' + json.dumps({'type': 'code', 'content': '<div>partial</div>'})
        yield 'data: ' + json.dumps({'type': 'complete', 'content': '<html>final</html>'})

    result = await _collect(stream())

    assert result['html'] == '<html>final</html>'


async def test_list_tools_and_presets(client):
    presets = await _call_tool('list_presets', {})
    assert len(presets['presets']) >= 7

    templates = await _call_tool('list_templates', {})
    assert len(templates['templates']) >= 10


async def test_generate_page_and_multi_page(client):
    page = await _call_tool('generate_page', {'prompt': 'Landing page for a coffee roastery'})
    assert page['html'].startswith('<!DOCTYPE html>')
    assert page['spec']
    assert page['design_system']
    assert 'qa' in page

    site = await _call_tool(
        'generate_page', {'prompt': 'Site for a design studio', 'multi_page': True}
    )
    assert site['site_complete']['pages']
    assert site['html'].startswith('<!DOCTYPE html>')


async def test_generate_page_requires_prompt(client):
    with pytest.raises(ValueError, match='prompt is required'):
        await _call_tool('generate_page', {'prompt': '   '})


async def test_iterate_page_and_regenerate_section(client):
    iterated = await _call_tool(
        'iterate_page', {'code': _HTML, 'message': 'Make the heading larger'}
    )
    assert iterated['html'].startswith('<!DOCTYPE html>')

    with pytest.raises(ValueError, match='code and message are required'):
        await _call_tool('iterate_page', {'code': '', 'message': 'x'})

    regenerated = await _call_tool(
        'regenerate_section',
        {'code': _HTML, 'section_id': 'hero', 'instruction': 'Make it bolder'},
    )
    assert regenerated['html'].startswith('<!DOCTYPE html>')


async def test_semantic_diff_and_run_qa(client):
    diff = await _call_tool(
        'semantic_diff',
        {
            'old_code': '<html><body><section id="hero"><h1>Old</h1></section></body></html>',
            'new_code': '<html><body><section id="hero"><h1>New</h1></section></body></html>',
        },
    )
    assert diff['summary']['changed'] == 1

    report = await _call_tool('run_qa', {'code': _HTML, 'use_browser': False})
    assert 'score' in report
    assert 'issues' in report


async def test_export_design_system_formats(client):
    for fmt in ('design-md', 'tokens', 'tailwind', 'figma', 'shadcn'):
        result = await _call_tool('export_design_system', {'code': _HTML, 'format': fmt})
        assert result['format'] == fmt
        assert result['content']

    with pytest.raises(ValueError, match='code or url is required'):
        await _call_tool('export_design_system', {})

    with pytest.raises(ValueError, match='Unsupported format'):
        await _call_tool('export_design_system', {'code': _HTML, 'format': 'nope'})


async def test_export_design_system_from_url(client, monkeypatch):
    async def fake_extract(url):
        return {'design_system': {'name': 'Example', 'tokens': {'colors': {}}}}

    monkeypatch.setattr(mcp_server, 'extract_from_url', fake_extract)
    result = await _call_tool('export_design_system', {'url': 'https://example.com'})
    assert result['format'] == 'design-md'


async def test_import_url_tool(client, monkeypatch):
    async def fake_import(url):
        return {'url': url, 'prompt': 'Redesign', 'design_system': {}}

    monkeypatch.setattr(mcp_server, 'import_from_url', fake_import)
    result = await _call_tool('import_url', {'url': 'https://example.com'})
    assert result['url'] == 'https://example.com'


async def test_create_share_link_validation_and_success(client, create_project):
    project = create_project(name='Share project')
    project_id = project['id']

    with pytest.raises(ValueError, match='Project not found'):
        await _call_tool('create_share_link', {'project_id': 999999})

    with pytest.raises(ValueError, match='Page not found'):
        await _call_tool('create_share_link', {'project_id': project_id, 'page_slug': 'missing'})

    with pytest.raises(ValueError, match='expires_in_hours'):
        await _call_tool('create_share_link', {'project_id': project_id, 'expires_in_hours': 0})

    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'home', 'title': 'Home', 'html': '<html>home</html>', 'is_home': True},
    )
    link = await _call_tool(
        'create_share_link',
        {'project_id': project_id, 'page_slug': 'home', 'expires_in_hours': 24},
    )
    assert link['token']
    assert link['path'].startswith('/share/')
    assert link['expires_at']

    client.post(
        f'/api/projects/{project_id}/pages',
        json={'slug': 'about', 'title': 'About', 'html': '<html>about</html>'},
    )
    page_link = await _call_tool(
        'create_share_link', {'project_id': project_id, 'page_slug': 'about'}
    )
    assert page_link['page_id']

    site_link = await _call_tool('create_share_link', {'project_id': project_id})
    assert site_link['page_id'] is None
    assert client.get(site_link['path']).status_code == 200
    assert client.get(f"{site_link['path']}/about").status_code == 200
    raw_home = client.get(f"{site_link['path']}?raw=1")
    assert raw_home.status_code == 200
    assert 'home' in raw_home.text


async def test_create_share_link_requires_content(client, create_project):
    project = create_project(name='Empty project', current_code='')
    with pytest.raises(ValueError, match='Nothing to share yet'):
        await _call_tool('create_share_link', {'project_id': project['id']})


async def test_get_project_tool(client, create_project):
    project = create_project(name='Read me')
    result = await _call_tool('get_project', {'project_id': project['id']})
    assert result['name'] == 'Read me'
    assert result['current_code']

    with pytest.raises(ValueError, match='Project not found'):
        await _call_tool('get_project', {'project_id': 999999})


async def test_unknown_tool_raises(client):
    with pytest.raises(ValueError, match='Unknown tool'):
        await _call_tool('nope', {})


async def test_handle_message_protocol_edges(client):
    invalid = await handle_message('not a dict')
    assert invalid['error']['code'] == -32600

    assert await handle_message({'jsonrpc': '2.0', 'method': 'notifications/initialized'}) is None
    assert await handle_message({'jsonrpc': '2.0', 'method': 'ping'}) is None

    ping = await handle_message({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'})
    assert ping['result'] == {}

    error = await handle_message(
        {
            'jsonrpc': '2.0',
            'id': 2,
            'method': 'tools/call',
            'params': {'name': 'generate_page', 'arguments': {'prompt': ''}},
        }
    )
    assert error['result']['isError'] is True
    assert 'prompt is required' in _text(error)['error']

    missing = await handle_message(
        {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'nope'}}
    )
    assert missing['result']['isError'] is True
