"""Minimal Model Context Protocol (MCP) server over stdio.

Run with ``python -m app.mcp_server`` (or ``uv run --project backend python -m
app.mcp_server``). The server speaks newline-delimited JSON-RPC 2.0 and exposes
Purl's generation, QA, design-system and sharing tools to coding agents such as
Claude Code, Cursor or Antigravity — without any extra dependency.

Example MCP client config:

    {
      "mcpServers": {
        "purl": {
          "command": "uv",
          "args": ["run", "--project", "/path/to/purl/backend", "python", "-m", "app.mcp_server"]
        }
      }
    }
"""

from __future__ import annotations

import asyncio
import json
import secrets
import sys
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.database import Project, ProjectPage, ShareLink, async_session_factory, init_db
from app.presets import presets_payload
from app.services.custom_presets import load_custom_presets
from app.services.design_system_service import (
    UrlExtractionError,
    design_system_markdown,
    extract_from_html,
    extract_from_url,
    figma_variables,
    shadcn_css,
    tailwind_config,
)
from app.services.llm_service import _strip_code_fences
from app.services.pipeline_service import (
    generate_site_stream,
    generate_structured,
    import_from_url,
    iterate_structured,
    regenerate_section_stream,
)
from app.services.prompt_service import build_system_prompt
from app.services.qa_service import run_qa
from app.services.section_service import patch_element, semantic_diff
from app.services.templates_service import list_templates, seed_templates
from app.version import __version__

PROTOCOL_VERSION = '2024-11-05'
SERVER_INFO = {'name': 'purl', 'version': __version__}

TOOLS: list[dict] = [
    {
        'name': 'list_templates',
        'description': 'List Purl starter templates (metadata only).',
        'inputSchema': {'type': 'object', 'properties': {}},
    },
    {
        'name': 'list_presets',
        'description': 'List available style presets.',
        'inputSchema': {'type': 'object', 'properties': {}},
    },
    {
        'name': 'generate_page',
        'description': (
            'Generate a complete self-contained HTML page from a brief. Returns the HTML, '
            'the page spec, design-system tokens and the automated QA report. Set '
            'multi_page=true to generate a small multi-page site instead.'
        ),
        'inputSchema': {
            'type': 'object',
            'properties': {
                'prompt': {'type': 'string'},
                'preset': {'type': 'string'},
                'model': {'type': 'string'},
                'plan': {'type': 'boolean'},
                'multi_page': {'type': 'boolean'},
                'design_system': {'type': 'object'},
                'auto_qa': {'type': 'boolean'},
            },
            'required': ['prompt'],
        },
    },
    {
        'name': 'iterate_page',
        'description': 'Modify an existing HTML page with a natural-language instruction.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'code': {'type': 'string'},
                'message': {'type': 'string'},
                'history': {'type': 'array'},
                'preset': {'type': 'string'},
                'model': {'type': 'string'},
                'design_system': {'type': 'object'},
            },
            'required': ['code', 'message'],
        },
    },
    {
        'name': 'regenerate_section',
        'description': 'Regenerate one section of a page and splice it back in.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'code': {'type': 'string'},
                'section_id': {'type': 'string'},
                'instruction': {'type': 'string'},
                'model': {'type': 'string'},
                'preset': {'type': 'string'},
                'design_system': {'type': 'object'},
            },
            'required': ['code', 'section_id', 'instruction'],
        },
    },
    {
        'name': 'patch_element',
        'description': 'Deterministically patch an element (text, attributes, inline styles).',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'code': {'type': 'string'},
                'selector': {'type': 'string'},
                'changes': {'type': 'object'},
            },
            'required': ['code', 'selector', 'changes'],
        },
    },
    {
        'name': 'semantic_diff',
        'description': 'Compare two HTML pages section by section (added/removed/changed).',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'old_code': {'type': 'string'},
                'new_code': {'type': 'string'},
            },
            'required': ['old_code', 'new_code'],
        },
    },
    {
        'name': 'run_qa',
        'description': 'Run automated design QA (static + browser + axe) on an HTML page.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'code': {'type': 'string'},
                'design_system': {'type': 'object'},
                'use_browser': {'type': 'boolean'},
                'use_vision': {'type': 'boolean'},
            },
            'required': ['code'],
        },
    },
    {
        'name': 'export_design_system',
        'description': 'Extract a design system from HTML or a URL and export it.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'code': {'type': 'string'},
                'url': {'type': 'string'},
                'format': {
                    'type': 'string',
                    'enum': ['design-md', 'tokens', 'tailwind', 'figma', 'shadcn'],
                },
            },
        },
    },
    {
        'name': 'import_url',
        'description': 'Fetch a URL and return a redesign brief plus its extracted design system.',
        'inputSchema': {
            'type': 'object',
            'properties': {'url': {'type': 'string'}},
            'required': ['url'],
        },
    },
    {
        'name': 'create_share_link',
        'description': 'Create a public share link for a saved project page.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'project_id': {'type': 'integer'},
                'page_slug': {'type': 'string'},
                'expires_in_hours': {'type': 'integer'},
            },
            'required': ['project_id'],
        },
    },
    {
        'name': 'get_project',
        'description': 'Read a saved project (code, design system, QA report, site plan).',
        'inputSchema': {
            'type': 'object',
            'properties': {'project_id': {'type': 'integer'}},
            'required': ['project_id'],
        },
    },
]


async def _collect(generator) -> dict:
    """Collect an SSE generator into a structured result."""
    result: dict = {'code': '', 'events': []}
    async for sse in generator:
        if not sse.startswith('data: '):
            continue
        try:
            payload = json.loads(sse[6:])
        except (json.JSONDecodeError, IndexError):
            continue
        if not isinstance(payload, dict):
            continue
        event_type = payload.get('type')
        content = payload.get('content', '')
        result['events'].append(event_type)
        if event_type == 'code':
            result['code'] += content
        elif event_type == 'complete':
            result['html'] = content
        elif event_type in ('spec', 'design_system', 'qa', 'site_plan', 'site_complete'):
            try:
                result[event_type] = json.loads(content)
            except (json.JSONDecodeError, TypeError):
                result[event_type] = content
        elif event_type == 'plan':
            result['plan'] = result.get('plan', '') + content
        elif event_type == 'error':
            result['error'] = content
    if 'html' not in result and result.get('code'):
        result['html'] = _strip_code_fences(result['code'])
    result.pop('code', None)
    return result


async def _call_tool(name: str, arguments: dict) -> dict:
    if name == 'list_templates':
        return {'templates': await list_templates()}
    if name == 'list_presets':
        await load_custom_presets()
        return {'presets': presets_payload()}
    if name == 'generate_page':
        prompt = str(arguments.get('prompt') or '').strip()
        if not prompt:
            raise ValueError('prompt is required')
        if arguments.get('multi_page'):
            return await _collect(
                generate_site_stream(
                    prompt,
                    model=arguments.get('model'),
                    preset=arguments.get('preset'),
                    design_system=arguments.get('design_system'),
                    auto_qa=arguments.get('auto_qa'),
                )
            )
        return await _collect(
            generate_structured(
                prompt,
                model=arguments.get('model'),
                plan=bool(arguments.get('plan')),
                preset=arguments.get('preset'),
                design_system=arguments.get('design_system'),
                auto_qa=arguments.get('auto_qa'),
            )
        )
    if name == 'iterate_page':
        code = str(arguments.get('code') or '')
        message = str(arguments.get('message') or '').strip()
        if not code or not message:
            raise ValueError('code and message are required')
        history = arguments.get('history') or []
        if not isinstance(history, list):
            history = []
        return await _collect(
            iterate_structured(
                build_system_prompt(plan=False, preset=arguments.get('preset')),
                history,
                code,
                message,
                model=arguments.get('model'),
                preset=arguments.get('preset'),
                design_system=arguments.get('design_system'),
            )
        )
    if name == 'regenerate_section':
        return await _collect(
            regenerate_section_stream(
                str(arguments.get('code') or ''),
                str(arguments.get('section_id') or ''),
                str(arguments.get('instruction') or ''),
                model=arguments.get('model'),
                preset=arguments.get('preset'),
                design_system=arguments.get('design_system'),
            )
        )
    if name == 'patch_element':
        patched = patch_element(
            str(arguments.get('code') or ''),
            str(arguments.get('selector') or ''),
            arguments.get('changes') or {},
        )
        return {'code': patched}
    if name == 'semantic_diff':
        return semantic_diff(
            str(arguments.get('old_code') or ''), str(arguments.get('new_code') or '')
        )
    if name == 'run_qa':
        return await run_qa(
            str(arguments.get('code') or ''),
            design_system=arguments.get('design_system'),
            use_browser=arguments.get('use_browser'),
            use_vision=arguments.get('use_vision'),
        )
    if name == 'export_design_system':
        if arguments.get('url'):
            extracted = await extract_from_url(str(arguments['url']))
            ds = extracted['design_system']
        elif arguments.get('code'):
            ds = extract_from_html(str(arguments['code']))
        else:
            raise ValueError('code or url is required')
        fmt = str(arguments.get('format') or 'design-md')
        if fmt == 'design-md':
            return {'format': fmt, 'content': design_system_markdown(ds)}
        if fmt == 'tokens':
            return {
                'format': fmt,
                'content': json.dumps(ds['tokens'], indent=2, ensure_ascii=False),
            }
        if fmt == 'tailwind':
            return {'format': fmt, 'content': tailwind_config(ds)}
        if fmt == 'figma':
            return {
                'format': fmt,
                'content': json.dumps(figma_variables(ds), indent=2, ensure_ascii=False),
            }
        if fmt == 'shadcn':
            return {'format': fmt, 'content': shadcn_css(ds)}
        raise ValueError(f'Unsupported format: {fmt}')
    if name == 'import_url':
        return await import_from_url(str(arguments.get('url') or ''))
    if name == 'create_share_link':
        project_id = int(arguments.get('project_id') or 0)
        page_slug = arguments.get('page_slug')
        async with async_session_factory() as session:
            project = await session.get(Project, project_id)
            if project is None:
                raise ValueError('Project not found')
            page_id = None
            html = ''
            if page_slug:
                page = (
                    await session.execute(
                        select(ProjectPage).where(
                            ProjectPage.project_id == project_id,
                            ProjectPage.slug == str(page_slug),
                        )
                    )
                ).scalar_one_or_none()
                if page is None:
                    raise ValueError('Page not found')
                page_id = page.id
                html = page.html or ''
            else:
                pages = (
                    (
                        await session.execute(
                            select(ProjectPage)
                            .where(ProjectPage.project_id == project_id)
                            .order_by(ProjectPage.order.asc())
                        )
                    )
                    .scalars()
                    .all()
                )
                if pages:
                    home = next((item for item in pages if item.is_home), pages[0])
                    page_id = home.id
                    html = home.html or ''
                if not html:
                    html = project.current_code or ''
            if not html.strip():
                raise ValueError('Nothing to share yet')
            expires_at = None
            hours = arguments.get('expires_in_hours')
            if hours:
                hours_value = int(hours)
                if hours_value < 1 or hours_value > 24 * 365:
                    raise ValueError('expires_in_hours must be between 1 and 8760')
                expires_at = datetime.now(UTC) + timedelta(hours=hours_value)
            link = ShareLink(
                token=secrets.token_urlsafe(18),
                project_id=project_id,
                page_id=page_id,
                expires_at=expires_at,
            )
            session.add(link)
            await session.commit()
            await session.refresh(link)
            return {
                'id': link.id,
                'token': link.token,
                'path': f'/share/{link.token}',
                'page_id': link.page_id,
                'expires_at': link.expires_at,
            }
    if name == 'get_project':
        project_id = int(arguments.get('project_id') or 0)

        def _safe_json(value: str | None) -> dict | None:
            if not value:
                return None
            try:
                parsed = json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return None
            return parsed if isinstance(parsed, dict) else None

        async with async_session_factory() as session:
            project = await session.get(Project, project_id)
            if project is None:
                raise ValueError('Project not found')
            return {
                'id': project.id,
                'name': project.name,
                'prompt': project.prompt,
                'current_code': project.current_code,
                'preset': project.preset,
                'design_system': _safe_json(project.design_system),
                'qa_report': _safe_json(project.qa_report),
                'site_plan': _safe_json(project.site_plan),
            }
    raise ValueError(f'Unknown tool: {name}')


async def handle_message(message: dict) -> dict | None:
    """Handle one JSON-RPC message; returns a response dict or None for notifications."""
    if not isinstance(message, dict):
        return {
            'jsonrpc': '2.0',
            'id': None,
            'error': {'code': -32600, 'message': 'Invalid Request'},
        }
    method = message.get('method')
    request_id = message.get('id')
    params = message.get('params') if isinstance(message.get('params'), dict) else {}

    if method == 'notifications/initialized' or (request_id is None and method):
        return None
    if method == 'initialize':
        return {
            'jsonrpc': '2.0',
            'id': request_id,
            'result': {
                'protocolVersion': PROTOCOL_VERSION,
                'capabilities': {'tools': {}},
                'serverInfo': SERVER_INFO,
            },
        }
    if method == 'ping':
        return {'jsonrpc': '2.0', 'id': request_id, 'result': {}}
    if method == 'tools/list':
        return {'jsonrpc': '2.0', 'id': request_id, 'result': {'tools': TOOLS}}
    if method == 'tools/call':
        name = str(params.get('name') or '')
        arguments = params.get('arguments')
        if not isinstance(arguments, dict):
            arguments = {}
        try:
            result = await _call_tool(name, arguments)
            return {
                'jsonrpc': '2.0',
                'id': request_id,
                'result': {
                    'content': [{'type': 'text', 'text': json.dumps(result, ensure_ascii=False)}],
                    'isError': False,
                },
            }
        except (ValueError, UrlExtractionError) as exc:
            return {
                'jsonrpc': '2.0',
                'id': request_id,
                'result': {
                    'content': [{'type': 'text', 'text': json.dumps({'error': str(exc)})}],
                    'isError': True,
                },
            }
        except Exception as exc:  # noqa: BLE001 — MCP must return a structured error
            return {
                'jsonrpc': '2.0',
                'id': request_id,
                'result': {
                    'content': [{'type': 'text', 'text': json.dumps({'error': str(exc)})}],
                    'isError': True,
                },
            }
    return {
        'jsonrpc': '2.0',
        'id': request_id,
        'error': {'code': -32601, 'message': f'Method not found: {method}'},
    }


async def _prepare() -> None:
    await init_db()
    await seed_templates()
    await load_custom_presets(force=True)


def main() -> None:
    """Run the stdio MCP loop."""
    asyncio.run(_prepare())
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = asyncio.run(handle_message(message))
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + '\n')
            sys.stdout.flush()


if __name__ == '__main__':
    main()
