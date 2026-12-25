"""Purl command-line interface.

Examples:
    purl generate "Landing page for a coffee roastery" --preset warm --out index.html
    purl generate "Site for a design studio" --site --out-dir ./site
    purl iterate index.html "Make the buttons larger" --out index.html
    purl qa index.html --fail-on error --report qa.json
    purl export index.html --format react --out react.zip
    purl templates
    purl share 12 --expires 24

HTTP commands talk to a running Purl instance (``PURL_URL``, default
``http://localhost:8000``, and optional ``PURL_TOKEN``). ``qa`` and ``export``
run locally without a server, which makes them usable in CI.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
from pathlib import Path

import httpx

from app.version import __version__

DEFAULT_URL = os.environ.get('PURL_URL', 'http://localhost:8000')
DEFAULT_TOKEN = os.environ.get('PURL_TOKEN', '')


def _headers(token: str | None) -> dict[str, str]:
    headers = {'Content-Type': 'application/json'}
    value = token or DEFAULT_TOKEN
    if value:
        headers['Authorization'] = f'Bearer {value}'
    return headers


def _base(url: str | None) -> str:
    return (url or DEFAULT_URL).rstrip('/')


def _stream_post(
    path: str,
    payload: dict,
    *,
    url: str | None = None,
    token: str | None = None,
    quiet: bool = False,
) -> dict:
    """POST an SSE endpoint and collect code/complete/extra events."""
    result: dict = {'code': '', 'events': []}
    with httpx.stream(
        'POST',
        f'{_base(url)}{path}',
        json=payload,
        headers=_headers(token),
        timeout=300.0,
    ) as response:
        if response.status_code >= 400:
            body = response.read().decode('utf-8', 'replace')[:400]
            raise SystemExit(f'Request failed ({response.status_code}): {body}')
        for line in response.iter_lines():
            if not line.startswith('data: '):
                continue
            try:
                event = json.loads(line[6:])
            except json.JSONDecodeError:
                continue
            if not isinstance(event, dict):
                continue
            event_type = event.get('type')
            content = event.get('content', '')
            result['events'].append(event_type)
            if event_type == 'code':
                result['code'] += content
            elif event_type == 'complete':
                result['html'] = content
            elif event_type in (
                'spec',
                'design_system',
                'qa',
                'site_plan',
                'site_complete',
                'plan',
                'page_complete',
                'page_start',
            ):
                try:
                    parsed = json.loads(content)
                except (json.JSONDecodeError, TypeError):
                    parsed = content
                if event_type == 'page_complete':
                    result.setdefault('pages', []).append(parsed)
                elif event_type == 'plan':
                    result['plan'] = result.get('plan', '') + str(parsed)
                else:
                    result[event_type] = parsed
            elif event_type == 'error':
                raise SystemExit(f'Generation failed: {content}')
            if not quiet and event_type in ('analysis', 'design', 'page_start', 'repair'):
                print(f'[{event_type}] {content[:80]}', file=sys.stderr)
    result.pop('code', None) if result.get('html') else None
    return result


def _cmd_generate(args: argparse.Namespace) -> int:
    payload = {'prompt': args.prompt, 'model': args.model, 'preset': args.preset, 'plan': args.plan}
    if args.site:
        result = _stream_post(
            '/api/generate-site', payload, url=args.url, token=args.token, quiet=args.quiet
        )
        site_complete = result.get('site_complete')
        pages = (
            site_complete.get('pages') if isinstance(site_complete, dict) else result.get('pages')
        ) or []
        out_dir = Path(args.out_dir or 'purl-site')
        out_dir.mkdir(parents=True, exist_ok=True)
        for index, page in enumerate(pages):
            if not isinstance(page, dict):
                continue
            slug = (
                re.sub(r'[^a-z0-9-]+', '-', str(page.get('slug') or '').lower()).strip('-')[:80]
                or f'page-{index + 1}'
            )
            (out_dir / f'{slug}.html').write_text(str(page.get('html') or ''), encoding='utf-8')
        if args.json:
            print(
                json.dumps(
                    {'pages': [p['slug'] for p in pages], 'site_plan': result.get('site_plan')},
                    ensure_ascii=False,
                )
            )
        else:
            print(f'Wrote {len(pages)} page(s) to {out_dir}')
        return 0
    result = _stream_post(
        '/api/generate', payload, url=args.url, token=args.token, quiet=args.quiet
    )
    html = result.get('html', '')
    if args.out:
        Path(args.out).write_text(html, encoding='utf-8')
    elif not args.json:
        print(html)
    if args.json:
        print(
            json.dumps(
                {
                    'html': html,
                    'spec': result.get('spec'),
                    'design_system': result.get('design_system'),
                    'qa': result.get('qa'),
                    'plan': result.get('plan'),
                },
                ensure_ascii=False,
            )
        )
    else:
        qa = result.get('qa')
        if qa:
            print(
                f'QA: score {qa.get("score")} ({"passed" if qa.get("passed") else "issues found"})',
                file=sys.stderr,
            )
    return 0


def _cmd_iterate(args: argparse.Namespace) -> int:
    code = Path(args.file).read_text(encoding='utf-8')
    payload = {
        'current_code': code,
        'message': args.message,
        'model': args.model,
        'preset': args.preset,
        'plan': args.plan,
    }
    if args.section:
        payload['section_id'] = args.section
    result = _stream_post('/api/iterate', payload, url=args.url, token=args.token, quiet=args.quiet)
    html = result.get('html', '')
    if args.out:
        Path(args.out).write_text(html, encoding='utf-8')
    elif args.json:
        print(json.dumps({'html': html, 'qa': result.get('qa')}, ensure_ascii=False))
    else:
        print(html)
    return 0


async def _local_qa(args: argparse.Namespace) -> int:
    from app.services.qa_service import run_qa

    html = Path(args.file).read_text(encoding='utf-8')
    design_system = None
    if args.design_system:
        design_system = json.loads(Path(args.design_system).read_text(encoding='utf-8'))
        if isinstance(design_system, dict) and 'tokens' not in design_system:
            design_system = {'tokens': design_system}
    report = await run_qa(
        html,
        design_system=design_system,
        use_browser=not args.no_browser,
        use_vision=args.vision,
        baseline_dir=getattr(args, 'baseline', None),
        update_baseline=getattr(args, 'update_baseline', False),
    )
    if args.report:
        Path(args.report).write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8'
        )
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f'QA score: {report["score"]} — {"PASSED" if report["passed"] else "FAILED"}')
        for issue in report['issues']:
            selector = f' [{issue["selector"]}]' if issue.get('selector') else ''
            print(f'  {issue["severity"]:7} {issue["category"]:14}{selector} {issue["message"]}')
    fail_on = args.fail_on
    if fail_on == 'none':
        return 0
    severities = {issue.get('severity') for issue in report['issues']}
    if fail_on == 'warning' and severities & {'warning', 'error'}:
        return 2
    if fail_on == 'error' and 'error' in severities:
        return 2
    return 0


def _cmd_qa(args: argparse.Namespace) -> int:
    return asyncio.run(_local_qa(args))


def _cmd_export(args: argparse.Namespace) -> int:
    from app.services.export_service import build_export

    code = Path(args.file).read_text(encoding='utf-8')
    design_system = None
    if args.design_system:
        design_system = json.loads(Path(args.design_system).read_text(encoding='utf-8'))
        if isinstance(design_system, dict) and 'tokens' not in design_system:
            design_system = {'tokens': design_system}
    exported = build_export(code, args.format, design_system=design_system)
    out = Path(args.out or exported['filename'])
    out.write_bytes(exported['content'])
    print(
        f'Wrote {out} ({len(exported["content"])} bytes, syntax verified: {exported["verified"]})'
    )
    if args.verify_build:
        from app.services.export_build_service import verify_export_build

        result = verify_export_build(args.format, code, design_system=design_system)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if not result['ok']:
            return 1
    return 0


def _cmd_diff(args: argparse.Namespace) -> int:
    from app.services.section_service import semantic_diff

    old_code = Path(args.old).read_text(encoding='utf-8')
    new_code = Path(args.new).read_text(encoding='utf-8')
    result = semantic_diff(old_code, new_code)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        summary = result['summary']
        print(
            f'Sections: {summary["changed"]} changed, {summary["added"]} added, '
            f'{summary["removed"]} removed, {summary["unchanged"]} unchanged'
        )
        for section in result['sections']:
            print(f'  {section["status"]:9} {section["id"]} — {section["title"]}')
    return 0


def _cmd_autofix(args: argparse.Namespace) -> int:
    from app.services.qa_service import auto_fix_html

    code = Path(args.file).read_text(encoding='utf-8')
    fixed, fixes = auto_fix_html(code)
    if args.out:
        Path(args.out).write_text(fixed, encoding='utf-8')
        print(f'Wrote {args.out} ({len(fixes)} fixes)')
    else:
        print(fixed)
    for fix in fixes:
        print(f'  - {fix}', file=sys.stderr)
    return 0


def _cmd_http_get(args: argparse.Namespace, path: str, params: dict | None = None) -> int:
    response = httpx.get(
        f'{_base(args.url)}{path}', headers=_headers(args.token), params=params, timeout=60.0
    )
    if response.status_code >= 400:
        print(response.text[:400], file=sys.stderr)
        return 1
    print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    return 0


def _cmd_templates(args: argparse.Namespace) -> int:
    response = httpx.get(
        f'{_base(args.url)}/api/templates', headers=_headers(args.token), timeout=60.0
    )
    if response.status_code >= 400:
        print(response.text[:400], file=sys.stderr)
        return 1
    templates = response.json().get('templates', [])
    if args.json:
        print(json.dumps(templates, ensure_ascii=False, indent=2))
    else:
        for template in templates:
            print(f'{template["slug"]:24} {template["name"]} — {template.get("description", "")}')
    return 0


def _cmd_post(args: argparse.Namespace, path: str, payload: dict) -> int:
    response = httpx.post(
        f'{_base(args.url)}{path}', json=payload, headers=_headers(args.token), timeout=120.0
    )
    if response.status_code >= 400:
        print(response.text[:400], file=sys.stderr)
        return 1
    print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='purl', description='Purl AI design CLI')
    parser.add_argument('--version', action='version', version=f'purl {__version__}')
    parser.add_argument(
        '--url', default=None, help='Purl instance URL (default: PURL_URL or localhost:8000)'
    )
    parser.add_argument('--token', default=None, help='Instance bearer token (default: PURL_TOKEN)')
    sub = parser.add_subparsers(dest='command', required=True)

    gen = sub.add_parser('generate', help='Generate a page or a multi-page site')
    gen.add_argument('prompt')
    gen.add_argument('--model')
    gen.add_argument('--preset')
    gen.add_argument('--plan', action='store_true')
    gen.add_argument('--site', action='store_true', help='Generate a multi-page site')
    gen.add_argument('--out', help='Write the HTML to this file')
    gen.add_argument('--out-dir', help='Directory for --site pages')
    gen.add_argument('--json', action='store_true')
    gen.add_argument('--quiet', action='store_true')
    gen.set_defaults(func=_cmd_generate)

    it = sub.add_parser('iterate', help='Iterate on an existing HTML file')
    it.add_argument('file')
    it.add_argument('message')
    it.add_argument('--model')
    it.add_argument('--preset')
    it.add_argument('--plan', action='store_true')
    it.add_argument('--section', help='Regenerate only this section id')
    it.add_argument('--out')
    it.add_argument('--json', action='store_true')
    it.add_argument('--quiet', action='store_true')
    it.set_defaults(func=_cmd_iterate)

    qa = sub.add_parser('qa', help='Run local automated design QA on an HTML file')
    qa.add_argument('file')
    qa.add_argument('--json', action='store_true')
    qa.add_argument('--report', help='Write the JSON report to this path')
    qa.add_argument('--fail-on', choices=['error', 'warning', 'none'], default='error')
    qa.add_argument('--no-browser', action='store_true')
    qa.add_argument('--vision', action='store_true')
    qa.add_argument('--design-system', help='Path to a tokens JSON file')
    qa.add_argument('--baseline', help='Directory with desktop.png/mobile.png visual baselines')
    qa.add_argument('--update-baseline', action='store_true')
    qa.set_defaults(func=_cmd_qa)

    ex = sub.add_parser('export', help='Export an HTML file as a project archive')
    ex.add_argument('file')
    ex.add_argument(
        '--format',
        choices=['html', 'react', 'vue', 'svelte', 'astro', 'tailwind', 'figma'],
        default='react',
    )
    ex.add_argument('--out')
    ex.add_argument('--design-system', help='Path to a design-system JSON file')
    ex.add_argument('--verify-build', action='store_true', help='Run npm install && npm run build')
    ex.set_defaults(func=_cmd_export)

    fix = sub.add_parser('autofix', help='Apply deterministic accessibility/security fixes')
    fix.add_argument('file')
    fix.add_argument('--out', help='Write the fixed HTML to this path')
    fix.set_defaults(func=_cmd_autofix)

    diff = sub.add_parser('diff', help='Compare two HTML files section by section')
    diff.add_argument('old')
    diff.add_argument('new')
    diff.add_argument('--json', action='store_true')
    diff.set_defaults(func=_cmd_diff)

    site_files = sub.add_parser('site-files', help='Show generated site files for a project')
    site_files.add_argument('project_id', type=int)
    site_files.set_defaults(
        func=lambda args: _cmd_http_get(args, f'/api/projects/{args.project_id}/site-files')
    )

    tpl = sub.add_parser('templates', help='List starter templates')
    tpl.add_argument('--json', action='store_true')
    tpl.set_defaults(func=_cmd_templates)

    share = sub.add_parser('share', help='Create a share link for a project')
    share.add_argument('project_id', type=int)
    share.add_argument('--page')
    share.add_argument('--version', type=int, help='Create a preview link for a saved version')
    share.add_argument('--expires', type=int)
    share.set_defaults(
        func=lambda args: _cmd_post(
            args,
            f'/api/projects/{args.project_id}/share',
            {
                'page_slug': args.page,
                'version_id': args.version,
                'expires_in_hours': args.expires,
            },
        )
    )

    deploy = sub.add_parser('deploy', help='Deploy a project to Netlify or GitHub Pages')
    deploy.add_argument('project_id', type=int)
    deploy.add_argument('--provider', choices=['netlify', 'github_pages'], default='netlify')
    deploy.add_argument('--page')
    deploy.add_argument('--site-id')
    deploy.add_argument('--repo')
    deploy.add_argument('--all-pages', action='store_true', help='Deploy every project page')
    deploy.add_argument('--force', action='store_true', help='Ignore the project quality gate')
    deploy.set_defaults(
        func=lambda args: _cmd_post(
            args,
            f'/api/projects/{args.project_id}/deploy',
            {
                'provider': args.provider,
                'page_slug': args.page,
                'site_id': args.site_id,
                'repo': args.repo,
                'all_pages': args.all_pages,
                'force': args.force,
            },
        )
    )

    enh = sub.add_parser('enhance', help='Enhance a short design brief')
    enh.add_argument('prompt')
    enh.add_argument('--model')
    enh.set_defaults(
        func=lambda args: _cmd_post(
            args, '/api/enhance-prompt', {'prompt': args.prompt, 'model': args.model}
        )
    )

    models = sub.add_parser('models', help='List configured LLM providers')
    models.set_defaults(func=lambda args: _cmd_http_get(args, '/api/models'))

    presets = sub.add_parser('presets', help='List style presets')
    presets.set_defaults(func=lambda args: _cmd_http_get(args, '/api/presets'))

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        code = args.func(args)
    except httpx.HTTPError as exc:
        print(f'HTTP error: {exc}', file=sys.stderr)
        raise SystemExit(1) from None
    raise SystemExit(code or 0)


if __name__ == '__main__':
    main()
