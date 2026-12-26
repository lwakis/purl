"""Automated design QA: static checks + headless browser checks + vision critique.

The QA report is a plain dict:

    {
      "score": 92,
      "passed": true,
      "issues": [{"severity": "error|warning|info", "category": "...", "message": "...", "selector": "..."}],
      "checks": {"static": {...}, "browser": {...}, "vision": {...}},
      "duration_ms": 1234
    }

Static checks always run (BeautifulSoup). Browser checks run through
``frontend/qa/run-qa.mjs`` (Playwright + axe-core) when Node and the frontend
dependencies are available; otherwise the report notes ``browser.available``
as false and continues. Vision critique is opt-in and needs a ready provider
plus a screenshot.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

from bs4 import BeautifulSoup

from app.config import settings
from app.services.design_critique_service import critique_design
from app.services.design_system_service import (
    normalize_design_system,
    validate_contrast,
    validate_design_system_contract,
)

logger = logging.getLogger(__name__)

_REPO_ROOT = Path(__file__).resolve().parents[3]
_QA_SCRIPT = Path(os.environ.get('PURL_QA_SCRIPT') or _REPO_ROOT / 'frontend' / 'qa' / 'run-qa.mjs')

_PLACEHOLDER_RE = re.compile(
    r'lorem ipsum|your company|your brand|placeholder|company name|product name',
    re.IGNORECASE,
)

_SEVERITY_WEIGHT = {'error': 8, 'warning': 3, 'info': 1}


def _issue(severity: str, category: str, message: str, selector: str | None = None) -> dict:
    issue = {'severity': severity, 'category': category, 'message': message}
    if selector:
        issue['selector'] = selector
    return issue


def _static_checks(html: str, design_system: dict | None) -> tuple[list[dict], dict]:
    soup = BeautifulSoup(html, 'html.parser')
    issues: list[dict] = []

    if not re.match(r'\s*<!doctype html', html, re.IGNORECASE):
        issues.append(_issue('error', 'structure', 'Missing <!DOCTYPE html>'))
    html_tag = soup.find('html')
    lang = str(html_tag.get('lang', '')).strip() if html_tag else ''
    if not lang:
        issues.append(_issue('warning', 'accessibility', 'Missing lang attribute on <html>'))
    viewport = soup.find('meta', attrs={'name': 'viewport'})
    if not viewport:
        issues.append(_issue('error', 'responsive', 'Missing viewport meta tag'))
    elif 'user-scalable=no' in str(viewport.get('content', '')).lower():
        issues.append(_issue('warning', 'accessibility', 'Viewport disables user scaling'))
    title = soup.title.get_text(strip=True) if soup.title else ''
    if not title:
        issues.append(_issue('warning', 'seo', 'Missing <title>'))
    description = soup.find('meta', attrs={'name': 'description'})
    if not description or not str(description.get('content', '')).strip():
        issues.append(_issue('info', 'seo', 'Missing meta description'))

    headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
    h1_count = sum(1 for heading in headings if heading.name == 'h1')
    if h1_count == 0:
        issues.append(_issue('error', 'accessibility', 'No <h1> on the page'))
    elif h1_count > 1:
        issues.append(_issue('warning', 'accessibility', f'Multiple <h1> elements ({h1_count})'))
    previous_level = 0
    for heading in headings:
        level = int(heading.name[1])
        if previous_level and level > previous_level + 1:
            issues.append(
                _issue(
                    'warning',
                    'accessibility',
                    f'Heading level skipped: h{previous_level} → h{level}',
                    heading.name,
                )
            )
        previous_level = level

    for img in soup.find_all('img'):
        if not img.has_attr('alt'):
            issues.append(_issue('error', 'accessibility', 'Image without alt attribute', 'img'))
        if not (img.get('width') and img.get('height')) and 'aspect-ratio' not in str(
            img.get('style', '')
        ):
            issues.append(
                _issue(
                    'info',
                    'performance',
                    'Image does not reserve space (width/height or aspect-ratio)',
                    'img',
                )
            )

    for control in soup.find_all(['input', 'select', 'textarea']):
        input_type = str(control.get('type', '')).lower()
        if input_type in ('hidden', 'submit', 'button'):
            continue
        control_id = control.get('id')
        labelled = bool(
            control.get('aria-label')
            or control.get('aria-labelledby')
            or (control_id and soup.find('label', attrs={'for': control_id}))
            or control.find_parent('label')
        )
        if not labelled:
            issues.append(
                _issue(
                    'error',
                    'accessibility',
                    f'Form control without label ({control.name})',
                    control.name,
                )
            )

    ids: dict[str, int] = {}
    for tag in soup.find_all(id=True):
        value = str(tag.get('id'))
        ids[value] = ids.get(value, 0) + 1
    for value, count in ids.items():
        if count > 1:
            issues.append(
                _issue(
                    'warning', 'structure', f'Duplicate id "{value}" ({count} times)', f'#{value}'
                )
            )

    all_ids = {str(tag.get('id')) for tag in soup.find_all(id=True)}
    broken_links: list[str] = []
    for anchor in soup.find_all('a'):
        href = anchor.get('href')
        raw_href = str(href).strip() if href is not None else ''
        if href is None or raw_href == '':
            issues.append(_issue('warning', 'accessibility', 'Link without href', 'a'))
        elif raw_href.startswith('#'):
            target_id = raw_href[1:]
            if target_id and target_id not in all_ids:
                broken_links.append(raw_href)
                issues.append(_issue('warning', 'links', f'Broken anchor link: {raw_href}', 'a'))
        elif raw_href.lower().startswith('javascript:'):
            issues.append(_issue('warning', 'security', 'javascript: link URL', 'a'))
        if str(anchor.get('target', '')).lower() == '_blank':
            rel = str(anchor.get('rel', '')).lower()
            if 'noopener' not in rel:
                issues.append(
                    _issue('warning', 'security', 'target="_blank" without rel="noopener"', 'a')
                )

    for iframe in soup.find_all('iframe'):
        if not iframe.get('title'):
            issues.append(_issue('warning', 'accessibility', 'iframe without title', 'iframe'))

    for tag in soup.find_all(attrs={'tabindex': True}):
        try:
            if int(str(tag.get('tabindex'))) > 0:
                issues.append(
                    _issue(
                        'warning', 'accessibility', 'Positive tabindex breaks focus order', tag.name
                    )
                )
        except ValueError:
            pass

    text = soup.get_text(' ', strip=True)
    if _PLACEHOLDER_RE.search(text):
        issues.append(
            _issue('warning', 'content', 'Placeholder copy detected (lorem ipsum / generic brand)')
        )

    external_scripts = [
        script.get('src')
        for script in soup.find_all('script', src=True)
        if str(script.get('src', '')).startswith(('http://', 'https://'))
    ]
    if external_scripts:
        issues.append(
            _issue(
                'info', 'performance', f'{len(external_scripts)} external script(s) — offline risk'
            )
        )
    external_images = [
        img.get('src')
        for img in soup.find_all('img', src=True)
        if str(img.get('src', '')).startswith(('http://', 'https://'))
    ]
    if external_images:
        issues.append(
            _issue(
                'info', 'performance', f'{len(external_images)} external image(s) — offline risk'
            )
        )
    external_stylesheets = [
        link.get('href')
        for link in soup.find_all('link', href=True)
        if 'stylesheet' in [str(item).lower() for item in (link.get('rel') or [])]
        and str(link.get('href', '')).startswith(('http://', 'https://'))
    ]
    if external_stylesheets:
        issues.append(
            _issue(
                'info',
                'performance',
                f'{len(external_stylesheets)} external stylesheet(s) — offline risk',
            )
        )
    render_blocking = [
        script
        for script in soup.find_all('script', src=True)
        if script.find_parent('head') is not None
        and not script.has_attr('async')
        and not script.has_attr('defer')
    ]
    if render_blocking:
        issues.append(
            _issue(
                'warning',
                'performance',
                f'{len(render_blocking)} render-blocking script(s) in <head>',
            )
        )
    html_bytes = len(html.encode())
    if html_bytes > 1_000_000:
        issues.append(
            _issue('warning', 'performance', f'Page HTML is very large ({html_bytes // 1024} KB)')
        )
    elif html_bytes > 500_000:
        issues.append(
            _issue('info', 'performance', f'Page HTML is large ({html_bytes // 1024} KB)')
        )

    if design_system:
        ds = normalize_design_system(design_system)
        for contract_issue in validate_design_system_contract(html, ds):
            issues.append(
                _issue(
                    contract_issue['severity'],
                    'design-system',
                    contract_issue['message'],
                )
            )
        for contrast_issue in validate_contrast(ds):
            issues.append(_issue('warning', 'design-system', contrast_issue))

    sections = soup.find_all(attrs={'data-purl-section': True})
    if not sections:
        issues.append(
            _issue(
                'info', 'structure', 'No data-purl-section markers (section edits use heuristics)'
            )
        )

    summary = {
        'title': title,
        'lang': lang,
        'headings': len(headings),
        'h1_count': h1_count,
        'images': len(soup.find_all('img')),
        'forms': len(soup.find_all(['input', 'select', 'textarea'])),
        'external_scripts': len(external_scripts),
        'external_images': len(external_images),
        'external_stylesheets': len(external_stylesheets),
        'render_blocking_scripts': len(render_blocking),
        'broken_links': len(broken_links),
        'sections': len(sections),
        'bytes': html_bytes,
    }
    return issues, summary


def _run_browser_qa(
    html: str,
    *,
    screenshots: bool = False,
    baseline_dir: str | None = None,
    update_baseline: bool = False,
) -> dict:
    """Run the Playwright QA script; returns ``{available, ok, ...}``."""
    if not settings.qa_use_browser:
        return {'available': False, 'reason': 'disabled'}
    if not _QA_SCRIPT.is_file():
        return {'available': False, 'reason': 'qa script missing'}
    node = shutil_which('node')
    if not node:
        return {'available': False, 'reason': 'node not installed'}

    tmp_path = ''
    try:
        with tempfile.NamedTemporaryFile(
            'w', suffix='.html', delete=False, encoding='utf-8'
        ) as handle:
            handle.write(html)
            tmp_path = handle.name
        command = [node, str(_QA_SCRIPT), tmp_path]
        if screenshots:
            command.append('--screenshots')
        if baseline_dir:
            command.extend(['--baseline', baseline_dir])
            if update_baseline:
                command.append('--update-baseline')
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=settings.qa_browser_timeout_seconds,
            check=False,
        )
        output = completed.stdout.strip()
        if not output:
            return {
                'available': True,
                'ok': False,
                'error': (completed.stderr or 'empty output').strip()[:400],
            }
        payload = json.loads(output.splitlines()[-1])
        if not isinstance(payload, dict):
            return {'available': True, 'ok': False, 'error': 'invalid QA output'}
        payload['available'] = True
        return payload
    except subprocess.TimeoutExpired:
        return {'available': True, 'ok': False, 'error': 'browser QA timed out'}
    except Exception as exc:  # noqa: BLE001 — browser QA must never break generation
        logger.warning('Browser QA failed: %s', exc)
        return {'available': True, 'ok': False, 'error': str(exc)[:400]}
    finally:
        if tmp_path:
            try:
                Path(tmp_path).unlink(missing_ok=True)
            except OSError:
                pass


def shutil_which(name: str) -> str | None:
    import shutil

    return shutil.which(name)


def _browser_issues(payload: dict) -> list[dict]:
    issues: list[dict] = []
    if not payload.get('ok'):
        return issues
    viewports = payload.get('viewports', [])
    seen_axe: set[str] = set()
    seen_links: set[str] = set()
    seen_fonts: set[str] = set()
    performance_checked = False
    for viewport in viewports:
        width = viewport.get('width')
        for link in viewport.get('brokenLinks', []):
            href = str(link.get('href') or '')
            if href in seen_links:
                continue
            seen_links.add(href)
            issues.append(
                _issue(
                    'warning',
                    'links',
                    f'Broken link: {href or "(empty href)"}',
                    'a',
                )
            )
        for font in viewport.get('failedFonts', []):
            url = str(font.get('url') or '')[:160]
            if url in seen_fonts:
                continue
            seen_fonts.add(url)
            issues.append(_issue('warning', 'fonts', f'Font failed to load: {url}'))
        if not performance_checked and isinstance(viewport.get('performance'), dict):
            performance_checked = True
            perf = viewport['performance']
            lcp = int(perf.get('lcpMs') or 0)
            cls = float(perf.get('cls') or 0)
            transfer = int(perf.get('transferBytes') or 0)
            requests = int(perf.get('requests') or 0)
            blocking = int(perf.get('renderBlocking') or 0)
            if lcp > 2500:
                issues.append(
                    _issue('warning', 'performance', f'LCP is {lcp} ms (target <= 2500 ms)')
                )
            if cls > 0.1:
                issues.append(_issue('warning', 'performance', f'CLS is {cls:.3f} (target <= 0.1)'))
            if transfer > 1_000_000:
                issues.append(
                    _issue(
                        'warning',
                        'performance',
                        f'Page weight is {transfer // 1024} KB (target <= 1000 KB)',
                    )
                )
            if requests > 60:
                issues.append(
                    _issue('warning', 'performance', f'{requests} network requests (target <= 60)')
                )
            if blocking > 0:
                issues.append(
                    _issue(
                        'warning',
                        'performance',
                        f'{blocking} render-blocking resource(s) in <head>',
                    )
                )
        if viewport.get('overflow'):
            offenders = viewport.get('offenders') or []
            selector = offenders[0].get('selector') if offenders else None
            issues.append(
                _issue(
                    'error',
                    'responsive',
                    f'Horizontal overflow at {width}px'
                    + (f' (e.g. {selector})' if selector else ''),
                    selector,
                )
            )
        for image in viewport.get('brokenImages', []):
            issues.append(
                _issue('error', 'assets', f'Broken image: {image.get("src", "")[:120]}', 'img')
            )
        for target in viewport.get('smallTargets', []):
            issues.append(
                _issue(
                    'warning',
                    'accessibility',
                    f'Tap target smaller than 44px ({target.get("width")}×{target.get("height")}px)',
                    target.get('selector'),
                )
            )
        for control in viewport.get('unlabeledControls', []):
            issues.append(
                _issue('error', 'accessibility', f'Unlabeled form control: {control}', control)
            )
        for error in viewport.get('pageErrors', []):
            issues.append(_issue('error', 'runtime', f'Runtime error: {error}'))
        for error in viewport.get('consoleErrors', []):
            if error not in {item['message'].replace('Console error: ', '') for item in issues}:
                issues.append(_issue('warning', 'runtime', f'Console error: {error[:200]}'))
        for violation in viewport.get('axeViolations', []):
            key = f'{violation.get("id")}:{violation.get("help")}'
            if key in seen_axe:
                continue
            seen_axe.add(key)
            impact = violation.get('impact', 'moderate')
            severity = (
                'error'
                if impact in ('critical', 'serious')
                else 'warning'
                if impact == 'moderate'
                else 'info'
            )
            nodes = violation.get('nodes') or []
            selector = None
            if nodes:
                target = nodes[0].get('target')
                selector = str(target[0]) if isinstance(target, list) and target else None
            issues.append(
                _issue(
                    severity,
                    'accessibility',
                    f'axe {violation.get("id")}: {violation.get("help")}',
                    selector,
                )
            )
    for visual in payload.get('visual', []):
        status = visual.get('status')
        name = visual.get('name') or 'viewport'
        if status == 'mismatch':
            ratio = float(visual.get('diffRatio') or 0)
            issues.append(
                _issue(
                    'error',
                    'visual',
                    f'Visual regression on {name}: {ratio:.2%} pixels differ from baseline',
                )
            )
        elif status == 'missing':
            issues.append(
                _issue(
                    'info',
                    'visual',
                    f'No visual baseline for {name}; run QA with --update-baseline to create it',
                )
            )
    return issues


def _dedupe(issues: list[dict]) -> list[dict]:
    seen: set[tuple] = set()
    result: list[dict] = []
    for issue in issues:
        key = (
            issue.get('severity'),
            issue.get('category'),
            issue.get('message'),
            issue.get('selector'),
        )
        if key in seen:
            continue
        seen.add(key)
        result.append(issue)
    return result


def _score(issues: list[dict]) -> int:
    penalty = sum(_SEVERITY_WEIGHT.get(issue.get('severity', 'info'), 1) for issue in issues)
    return max(0, 100 - penalty)


_VISION_PROMPT = (
    'You are a senior design critic reviewing a rendered web page screenshot. '
    'Return ONLY a JSON object: {"issues": [{"severity": "error|warning", '
    '"category": "visual", "message": "...", "fix": "..."}]}. '
    'Look for: broken layout or misalignment, unreadable contrast, overlapping '
    'text, cramped spacing, inconsistent typography, generic template feel, '
    'missing visual hierarchy, awkward empty space, and mobile issues. '
    'Report at most 6 concrete issues; return {"issues": []} when the page looks solid.'
)


async def _vision_critique(
    screenshot_base64: str,
    html: str,
    model: str | None,
) -> list[dict]:
    from app.services.llm_service import _stream_llm_with_fallback, resolve_provider

    provider = resolve_provider(model)
    if not provider.ready:
        return []
    data_url = f'data:image/png;base64,{screenshot_base64}'
    user_message = (
        'Review this rendered page. Here is the page HTML for context (truncated):\n\n'
        f'```html\n{html[:6000]}\n```'
    )
    chunks: list[str] = []
    try:
        async for sse in _stream_llm_with_fallback(
            provider, _VISION_PROMPT, user_message, images=[data_url]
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
                return []
    except Exception as exc:  # noqa: BLE001 — critique is best-effort
        logger.warning('Vision critique failed: %s', exc)
        return []
    raw = ''.join(chunks).strip()
    raw = re.sub(r'^```(?:json)?\s*', '', raw)
    raw = re.sub(r'\s*```$', '', raw)
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if not match:
        return []
    try:
        parsed = json.loads(match.group(0))
    except json.JSONDecodeError:
        return []
    if not isinstance(parsed, dict):
        return []
    raw_issues = parsed.get('issues')
    if not isinstance(raw_issues, list):
        return []
    issues: list[dict] = []
    for item in raw_issues[:6]:
        if not isinstance(item, dict):
            continue
        severity = 'error' if item.get('severity') == 'error' else 'warning'
        message = str(item.get('message') or '').strip()
        if not message:
            continue
        fix = str(item.get('fix') or '').strip()
        issues.append(
            _issue(
                severity,
                'visual',
                message + (f' — fix: {fix}' if fix else ''),
            )
        )
    return issues


async def run_qa(
    html: str,
    *,
    design_system: dict | None = None,
    model: str | None = None,
    use_browser: bool | None = None,
    use_vision: bool | None = None,
    screenshots: bool = False,
    baseline_dir: str | None = None,
    update_baseline: bool | None = None,
) -> dict:
    """Run static + browser (+ optional vision) QA and return a report."""
    started = time.perf_counter()
    static_issues, summary = _static_checks(html, design_system)

    browser_payload: dict = {'available': False, 'reason': 'disabled'}
    browser_issues: list[dict] = []
    if use_browser is None:
        use_browser = settings.qa_use_browser
    if use_browser:
        effective_baseline = baseline_dir if baseline_dir is not None else settings.qa_baseline_dir
        effective_update = (
            update_baseline if update_baseline is not None else settings.qa_update_baseline
        )
        browser_payload = await asyncio.to_thread(
            _run_browser_qa,
            html,
            screenshots=screenshots,
            baseline_dir=effective_baseline or None,
            update_baseline=bool(effective_update),
        )
        browser_issues = _browser_issues(browser_payload)

    vision_issues: list[dict] = []
    vision_meta: dict = {'enabled': False}
    if use_vision is None:
        use_vision = settings.qa_use_vision
    if use_vision and browser_payload.get('ok'):
        shot = (browser_payload.get('screenshots') or {}).get('desktop')
        if shot:
            vision_issues = await _vision_critique(shot, html, model)
            vision_meta = {'enabled': True, 'issues': len(vision_issues)}
        else:
            vision_meta = {'enabled': True, 'issues': 0, 'reason': 'no screenshot'}

    issues = _dedupe(static_issues + browser_issues + vision_issues)
    score = _score(issues)
    passed = not any(issue['severity'] == 'error' for issue in issues)
    design = critique_design(html, design_system=design_system)
    report = {
        'score': score,
        'passed': passed,
        'issues': issues,
        'design': design,
        'checks': {
            'static': summary,
            'browser': {
                'available': bool(browser_payload.get('available')),
                'ok': bool(browser_payload.get('ok')),
                'reason': browser_payload.get('reason') or browser_payload.get('error'),
                'viewports': [
                    {
                        'width': viewport.get('width'),
                        'overflow': viewport.get('overflow'),
                        'axe_violations': len(viewport.get('axeViolations', [])),
                        'broken_links': len(viewport.get('brokenLinks', [])),
                        'failed_fonts': len(viewport.get('failedFonts', [])),
                    }
                    for viewport in browser_payload.get('viewports', [])
                ],
                'performance': (
                    browser_payload.get('viewports', [{}])[0].get('performance')
                    if browser_payload.get('viewports')
                    else None
                ),
                'visual': browser_payload.get('visual', []),
            },
            'vision': vision_meta,
            'design': {
                'score': design['score'],
                'verdict': design['verdict'],
                'issues': len(design['issues']),
            },
        },
        'duration_ms': int((time.perf_counter() - started) * 1000),
    }
    if screenshots and browser_payload.get('screenshots'):
        report['screenshots'] = browser_payload['screenshots']
    return report


def normalize_quality_gate(raw: dict | None) -> dict:
    """Return a safe, complete quality-gate configuration."""
    data = raw if isinstance(raw, dict) else {}

    def _positive_int(key: str) -> int | None:
        value = data.get(key)
        if value is None or value == '':
            return None
        try:
            number = int(value)
        except (TypeError, ValueError):
            return None
        return number if number > 0 else None

    max_cls: float | None = None
    raw_cls = data.get('max_cls')
    if raw_cls is not None and raw_cls != '':
        try:
            parsed = float(raw_cls)
            if parsed >= 0:
                max_cls = parsed
        except (TypeError, ValueError):
            max_cls = None
    categories = data.get('fail_on_categories')
    return {
        'enabled': bool(data.get('enabled', False)),
        'block_on_error': bool(data.get('block_on_error', True)),
        'max_weight_kb': _positive_int('max_weight_kb'),
        'max_lcp_ms': _positive_int('max_lcp_ms'),
        'max_cls': max_cls,
        'max_requests': _positive_int('max_requests'),
        'fail_on_categories': [str(item) for item in categories][:20]
        if isinstance(categories, list)
        else [],
    }


def evaluate_quality_gate(report: dict, gate: dict | None) -> dict:
    """Evaluate a QA report against a project's quality budget."""
    config = normalize_quality_gate(gate)
    issues = report.get('issues') if isinstance(report.get('issues'), list) else []
    browser = (report.get('checks') or {}).get('browser') or {}
    perf = browser.get('performance') if isinstance(browser, dict) else None
    metrics = {
        'weight_kb': round(float(perf.get('transferBytes') or 0) / 1024, 1)
        if isinstance(perf, dict)
        else None,
        'lcp_ms': perf.get('lcpMs') if isinstance(perf, dict) else None,
        'cls': perf.get('cls') if isinstance(perf, dict) else None,
        'requests': perf.get('requests') if isinstance(perf, dict) else None,
    }
    if not config['enabled']:
        return {'enabled': False, 'passed': True, 'violations': [], 'metrics': metrics}
    violations: list[dict] = []
    if config['block_on_error']:
        for issue in issues:
            if issue.get('severity') == 'error':
                violations.append(
                    {
                        'rule': 'error',
                        'severity': 'error',
                        'message': f'{issue.get("category", "qa")}: {issue.get("message", "")}',
                    }
                )
    categories = set(config['fail_on_categories'])
    if categories:
        for issue in issues:
            if issue.get('category') in categories:
                violations.append(
                    {
                        'rule': f'category:{issue.get("category")}',
                        'severity': issue.get('severity', 'warning'),
                        'message': f'{issue.get("category")}: {issue.get("message", "")}',
                    }
                )
    if config['max_weight_kb'] is not None and metrics['weight_kb'] is not None:
        if metrics['weight_kb'] > config['max_weight_kb']:
            violations.append(
                {
                    'rule': 'max_weight_kb',
                    'severity': 'error',
                    'message': f'Page weight {metrics["weight_kb"]} KB exceeds {config["max_weight_kb"]} KB',
                }
            )
    if config['max_lcp_ms'] is not None and metrics['lcp_ms'] is not None:
        if metrics['lcp_ms'] > config['max_lcp_ms']:
            violations.append(
                {
                    'rule': 'max_lcp_ms',
                    'severity': 'error',
                    'message': f'LCP {metrics["lcp_ms"]} ms exceeds {config["max_lcp_ms"]} ms',
                }
            )
    if config['max_cls'] is not None and metrics['cls'] is not None:
        if metrics['cls'] > config['max_cls']:
            violations.append(
                {
                    'rule': 'max_cls',
                    'severity': 'error',
                    'message': f'CLS {metrics["cls"]} exceeds {config["max_cls"]}',
                }
            )
    if config['max_requests'] is not None and metrics['requests'] is not None:
        if metrics['requests'] > config['max_requests']:
            violations.append(
                {
                    'rule': 'max_requests',
                    'severity': 'error',
                    'message': f'{metrics["requests"]} requests exceed {config["max_requests"]}',
                }
            )
    return {
        'enabled': True,
        'passed': not violations,
        'violations': violations,
        'metrics': metrics,
    }


def auto_fix_html(html: str) -> tuple[str, list[str]]:
    """Apply deterministic, low-risk accessibility/security fixes to *html*."""
    fixes: list[str] = []
    soup = BeautifulSoup(html, 'html.parser')
    if not re.match(r'\s*<!doctype html', html, re.IGNORECASE):
        fixes.append('Added <!DOCTYPE html>')
        has_doctype = False
    else:
        has_doctype = True
    html_tag = soup.find('html')
    if html_tag is None:
        html_tag = soup.new_tag('html')
        if soup.contents:
            soup.insert(0, html_tag)
        else:
            soup.append(html_tag)
        fixes.append('Added <html> element')
    if not str(html_tag.get('lang', '')).strip():
        html_tag['lang'] = 'en'
        fixes.append('Added lang attribute')
    head = soup.head
    if head is None:
        head = soup.new_tag('head')
        html_tag.insert(0, head)
    if soup.find('meta', attrs={'name': 'viewport'}) is None:
        viewport = soup.new_tag('meta', attrs={'name': 'viewport'})
        viewport['content'] = 'width=device-width, initial-scale=1'
        head.insert(0, viewport)
        fixes.append('Added viewport meta tag')
    if soup.title is None or not soup.title.get_text(strip=True):
        title = soup.new_tag('title')
        title.string = 'Page'
        head.append(title)
        fixes.append('Added <title>')
    for img in soup.find_all('img'):
        if not img.has_attr('alt'):
            img['alt'] = ''
            fixes.append('Added empty alt to image')
    for iframe in soup.find_all('iframe'):
        if not iframe.get('title'):
            iframe['title'] = 'Embedded content'
            fixes.append('Added title to iframe')
    for anchor in soup.find_all('a'):
        href = str(anchor.get('href') or '').strip()
        if href.lower().startswith('javascript:'):
            anchor['href'] = '#'
            fixes.append('Replaced javascript: link')
        if str(anchor.get('target', '')).lower() == '_blank':
            rel = str(anchor.get('rel') or '').split()
            if 'noopener' not in [item.lower() for item in rel]:
                rel.append('noopener')
                anchor['rel'] = ' '.join(item for item in rel if item)
                fixes.append('Added rel="noopener" to target="_blank" link')
    output = str(soup)
    if not has_doctype:
        output = '<!DOCTYPE html>\n' + output
    return output, list(dict.fromkeys(fixes))


def qa_prompt_block(report: dict) -> str:
    """Render QA and design-critique issues as an additive prompt block for auto-repair."""
    issues = [
        issue for issue in report.get('issues', []) if issue.get('severity') in ('error', 'warning')
    ]
    design_issues = [
        issue
        for issue in (report.get('design') or {}).get('issues', [])
        if issue.get('severity') in ('error', 'warning')
    ]
    if not issues and not design_issues:
        return ''
    lines: list[str] = []
    if issues:
        lines.append('AUTOMATED QA FOUND THESE ISSUES — fix every one while preserving the design:')
        for issue in issues[:12]:
            selector = f' [{issue["selector"]}]' if issue.get('selector') else ''
            lines.append(
                f'- ({issue["severity"]}/{issue["category"]}){selector} {issue["message"]}'
            )
    if design_issues:
        lines.append('DESIGN CRITIQUE — improve these while keeping the same concept:')
        for issue in design_issues[:8]:
            fix = f' Fix: {issue["fix"]}' if issue.get('fix') else ''
            lines.append(f'- ({issue["severity"]}/{issue["category"]}) {issue["message"]}{fix}')
    return '\n'.join(lines)
