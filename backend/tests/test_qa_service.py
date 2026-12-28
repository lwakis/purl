"""Unit tests for static, browser and vision QA helpers."""

import json
import subprocess

from app.config import settings
from app.services import qa_service
from app.services.qa_service import (
    _browser_issues,
    _dedupe,
    _run_browser_qa,
    _score,
    _static_checks,
    auto_fix_html,
    qa_prompt_block,
    run_qa,
)

_BAD_HTML = (
    '<html><head>'
    '<meta name="viewport" content="width=device-width, user-scalable=no">'
    '<script src="https://cdn.example.com/app.js"></script>'
    '<link rel="stylesheet" href="https://cdn.example.com/app.css">'
    '</head><body>'
    '<h1>Title</h1><h1>Second</h1><h3>Skipped</h3>'
    '<img src="https://cdn.example.com/a.png">'
    '<input type="text">'
    '<div id="dup"></div><div id="dup"></div>'
    '<a>No href</a><a href="#missing">Broken</a>'
    '<a href="javascript:alert(1)" target="_blank">Bad</a>'
    '<iframe src="https://example.com"></iframe>'
    '<div tabindex="3">Focus</div>'
    '<p>Lorem ipsum dolor sit amet.</p>'
    '</body></html>'
)


def test_static_checks_report_common_issues():
    issues, summary = _static_checks(_BAD_HTML, None)
    messages = [issue['message'] for issue in issues]

    assert 'Missing <!DOCTYPE html>' in messages
    assert 'Missing lang attribute on <html>' in messages
    assert 'Viewport disables user scaling' in messages
    assert 'Missing <title>' in messages
    assert 'Missing meta description' in messages
    assert 'Multiple <h1> elements (2)' in messages
    assert any('Heading level skipped' in message for message in messages)
    assert 'Image without alt attribute' in messages
    assert any('Form control without label' in message for message in messages)
    assert any('Duplicate id' in message for message in messages)
    assert 'Link without href' in messages
    assert 'Broken anchor link: #missing' in messages
    assert 'javascript: link URL' in messages
    assert 'target="_blank" without rel="noopener"' in messages
    assert 'iframe without title' in messages
    assert 'Positive tabindex breaks focus order' in messages
    assert any('Placeholder copy detected' in message for message in messages)
    assert any('external script' in message for message in messages)
    assert any('external image' in message for message in messages)
    assert any('external stylesheet' in message for message in messages)
    assert any('render-blocking script' in message for message in messages)
    assert any('No data-purl-section markers' in message for message in messages)
    assert summary['h1_count'] == 2
    assert summary['images'] == 1
    assert summary['forms'] == 1
    assert summary['broken_links'] == 1
    assert summary['render_blocking_scripts'] == 1


def test_static_checks_accept_clean_page():
    html = (
        '<!DOCTYPE html><html lang="en"><head>'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta name="description" content="A real description">'
        '<title>Clean page</title></head><body>'
        '<section data-purl-section="hero"><h1>Hello</h1>'
        '<img src="a.png" alt="A" width="10" height="10">'
        '<label for="email">Email</label><input id="email" type="email">'
        '<a href="#hero">Jump</a></section></body></html>'
    )
    issues, summary = _static_checks(html, None)

    assert not [issue for issue in issues if issue['severity'] == 'error']
    assert summary['title'] == 'Clean page'
    assert summary['lang'] == 'en'
    assert summary['sections'] == 1


def test_static_checks_include_design_system_contract_issues():
    html = '<!DOCTYPE html><html lang="en"><head><title>T</title></head><body><h1>Hi</h1></body></html>'
    ds = {
        'tokens': {
            'colors': {
                'background': '#FFFFFF',
                'surface': '#FFFFFF',
                'text': '#FFFFFF',
                'muted': '#EEEEEE',
                'primary': '#FFFFFE',
                'accent': '#FFFFFD',
                'border': '#FFFFFF',
            },
            'fonts': {'display': 'A', 'body': 'B'},
            'spacing': ['4px'],
            'radii': ['0px'],
        }
    }
    issues, _ = _static_checks(html, ds)
    assert any(issue['category'] == 'design-system' for issue in issues)


def test_dedupe_and_score():
    issues = [
        {'severity': 'error', 'category': 'a', 'message': 'x'},
        {'severity': 'error', 'category': 'a', 'message': 'x'},
        {'severity': 'warning', 'category': 'b', 'message': 'y'},
        {'severity': 'info', 'category': 'c', 'message': 'z'},
    ]
    deduped = _dedupe(issues)
    assert len(deduped) == 3
    assert _score(deduped) == 100 - 8 - 3 - 1
    assert _score([{'severity': 'error'}] * 20) == 0


def test_auto_fix_html_applies_low_risk_fixes():
    html = (
        '<html><body>'
        '<img src="a.png">'
        '<iframe src="https://example.com"></iframe>'
        '<a href="javascript:alert(1)" target="_blank">Bad</a>'
        '</body></html>'
    )
    fixed, fixes = auto_fix_html(html)

    assert fixed.startswith('<!DOCTYPE html>')
    assert 'lang="en"' in fixed
    assert 'name="viewport"' in fixed
    assert '<title>Page</title>' in fixed
    assert 'alt=""' in fixed
    assert 'title="Embedded content"' in fixed
    assert 'href="#"' in fixed
    assert 'noopener' in fixed
    assert len(fixes) == len(set(fixes))


def test_auto_fix_html_keeps_existing_document_intact():
    html = (
        '<!DOCTYPE html><html lang="ru"><head><title>Ok</title></head><body><p>Hi</p></body></html>'
    )
    fixed, fixes = auto_fix_html(html)
    assert fixed.startswith('<!DOCTYPE html>')
    assert 'lang="ru"' in fixed
    assert fixes == ['Added viewport meta tag']


def test_qa_prompt_block_renders_issues_and_design_critique():
    assert qa_prompt_block({'issues': []}) == ''
    block = qa_prompt_block(
        {
            'issues': [
                {
                    'severity': 'error',
                    'category': 'a11y',
                    'message': 'Missing alt',
                    'selector': 'img',
                },
                {'severity': 'info', 'category': 'seo', 'message': 'Ignored'},
            ],
            'design': {
                'issues': [
                    {
                        'severity': 'warning',
                        'category': 'visual',
                        'message': 'Flat',
                        'fix': 'Add depth',
                    }
                ]
            },
        }
    )
    assert 'AUTOMATED QA FOUND THESE ISSUES' in block
    assert 'Missing alt' in block
    assert '[img]' in block
    assert 'Ignored' not in block
    assert 'DESIGN CRITIQUE' in block
    assert 'Fix: Add depth' in block


def test_browser_issues_maps_payload():
    payload = {
        'ok': True,
        'viewports': [
            {
                'width': 390,
                'brokenLinks': [{'href': 'https://x.test/missing'}],
                'failedFonts': [{'url': 'https://x.test/font.woff2'}],
                'performance': {
                    'lcpMs': 3000,
                    'cls': 0.2,
                    'transferBytes': 2_000_000,
                    'requests': 70,
                    'renderBlocking': 2,
                },
                'overflow': True,
                'offenders': [{'selector': '.wide'}],
                'brokenImages': [{'src': 'https://x.test/a.png'}],
                'smallTargets': [{'width': 20, 'height': 20, 'selector': 'button'}],
                'unlabeledControls': ['input'],
                'pageErrors': ['boom'],
                'consoleErrors': ['warn'],
                'axeViolations': [
                    {
                        'id': 'color-contrast',
                        'help': 'Contrast',
                        'impact': 'serious',
                        'nodes': [{'target': ['h1']}],
                    },
                    {'id': 'region', 'help': 'Landmarks', 'impact': 'moderate'},
                    {'id': 'minor', 'help': 'Minor', 'impact': 'minor'},
                ],
            }
        ],
        'visual': [
            {'status': 'mismatch', 'name': 'desktop', 'diffRatio': 0.05},
            {'status': 'missing', 'name': 'mobile'},
        ],
    }
    issues = _browser_issues(payload)
    messages = [issue['message'] for issue in issues]

    assert any('Broken link' in message for message in messages)
    assert any('Font failed to load' in message for message in messages)
    assert any('LCP is 3000 ms' in message for message in messages)
    assert any('CLS is 0.200' in message for message in messages)
    assert any('Page weight' in message for message in messages)
    assert any('70 network requests' in message for message in messages)
    assert any('render-blocking' in message for message in messages)
    assert any('Horizontal overflow at 390px' in message for message in messages)
    assert any('Broken image' in message for message in messages)
    assert any('Tap target smaller than 44px' in message for message in messages)
    assert any('Unlabeled form control' in message for message in messages)
    assert any('Runtime error: boom' in message for message in messages)
    assert any('Console error: warn' in message for message in messages)
    assert any('axe color-contrast' in message for message in messages)
    assert any('Visual regression on desktop' in message for message in messages)
    assert any('No visual baseline for mobile' in message for message in messages)
    assert _browser_issues({'ok': False, 'viewports': [{}]}) == []


def test_run_browser_qa_handles_disabled_missing_and_success(monkeypatch):
    monkeypatch.setattr(settings, 'qa_use_browser', False)
    assert _run_browser_qa('<html/>') == {'available': False, 'reason': 'disabled'}

    monkeypatch.setattr(settings, 'qa_use_browser', True)
    monkeypatch.setattr(qa_service, '_QA_SCRIPT', qa_service.Path('/missing/qa.mjs'))
    assert _run_browser_qa('<html/>')['reason'] == 'qa script missing'

    monkeypatch.setattr(qa_service, '_QA_SCRIPT', qa_service.Path(__file__))
    monkeypatch.setattr(qa_service, 'shutil_which', lambda name: None)
    assert _run_browser_qa('<html/>')['reason'] == 'node not installed'

    monkeypatch.setattr(qa_service, 'shutil_which', lambda name: '/usr/bin/node')

    class Completed:
        stdout = json.dumps({'ok': True, 'viewports': []})
        stderr = ''

    monkeypatch.setattr(qa_service.subprocess, 'run', lambda *args, **kwargs: Completed())
    result = _run_browser_qa(
        '<html/>', screenshots=True, baseline_dir='/tmp/b', update_baseline=True
    )
    assert result['available'] is True
    assert result['ok'] is True

    class Empty:
        stdout = ''
        stderr = 'failed'

    monkeypatch.setattr(qa_service.subprocess, 'run', lambda *args, **kwargs: Empty())
    assert _run_browser_qa('<html/>')['error'] == 'failed'

    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired('node', 1)

    monkeypatch.setattr(qa_service.subprocess, 'run', timeout)
    assert _run_browser_qa('<html/>')['error'] == 'browser QA timed out'


async def test_run_qa_combines_browser_and_vision(monkeypatch):
    browser_payload = {
        'available': True,
        'ok': True,
        'viewports': [
            {
                'width': 1280,
                'overflow': False,
                'axeViolations': [],
                'brokenLinks': [],
                'failedFonts': [],
                'performance': {'lcpMs': 1000},
            }
        ],
        'screenshots': {'desktop': 'base64'},
    }

    async def fake_to_thread(func, *args, **kwargs):
        return browser_payload

    async def fake_vision(shot, html, model):
        return [{'severity': 'warning', 'category': 'visual', 'message': 'Flat'}]

    monkeypatch.setattr(qa_service.asyncio, 'to_thread', fake_to_thread)
    monkeypatch.setattr(qa_service, '_vision_critique', fake_vision)

    report = await run_qa(
        '<!DOCTYPE html><html lang="en"><head><title>T</title></head><body><h1>Hi</h1></body></html>',
        use_browser=True,
        use_vision=True,
        screenshots=True,
    )

    assert report['checks']['browser']['available'] is True
    assert report['checks']['vision'] == {'enabled': True, 'issues': 1}
    assert report['screenshots'] == {'desktop': 'base64'}
    assert any(issue['message'] == 'Flat' for issue in report['issues'])
