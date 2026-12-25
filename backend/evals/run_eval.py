"""Purl design benchmark harness.

Runs a fixed set of briefs through the structured pipeline, scores every page
with the automated QA suite, and optionally compares against competitor HTML
files (for example Stitch exports) with the same QA checks and a blind LLM
pairwise judge.

Usage (from the repository root):

    uv run --project backend python backend/evals/run_eval.py --mock --limit 5
    uv run --project backend python backend/evals/run_eval.py --html-dir /tmp/purl-eval
    uv run --project backend python backend/evals/run_eval.py \
        --compare-dir /path/to/stitch-exports --judge-model openai:gpt-4o

Competitor files must be named ``<brief-id>.html`` (see ``briefs.json``).
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import settings  # noqa: E402
from app.services.llm_service import _stream_llm_complete, resolve_provider  # noqa: E402
from app.services.pipeline_service import generate_structured  # noqa: E402
from app.services.qa_service import run_qa  # noqa: E402

BRIEFS_PATH = Path(__file__).resolve().parent / 'briefs.json'

_PROVIDER_FIELDS = (
    'llm_api_key',
    'openai_api_key',
    'openrouter_api_key',
    'groq_api_key',
    'deepseek_api_key',
    'gemini_api_key',
    'anthropic_api_key',
    'custom_api_key',
    'llm_fallback_model',
    'llm_fallback_api_key',
)


def load_briefs(path: Path | None = None) -> list[dict]:
    return json.loads((path or BRIEFS_PATH).read_text(encoding='utf-8'))


def _force_mock() -> dict:
    saved = {field: getattr(settings, field) for field in _PROVIDER_FIELDS}
    saved['llm_provider'] = settings.llm_provider
    for field in _PROVIDER_FIELDS:
        setattr(settings, field, '')
    settings.llm_provider = 'openai'
    return saved


def _restore(saved: dict) -> None:
    for field, value in saved.items():
        setattr(settings, field, value)


async def _collect(generator) -> dict:
    result: dict = {'events': []}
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
        if event_type == 'complete':
            result['html'] = content
        elif event_type in ('spec', 'design_system', 'qa', 'plan'):
            try:
                result[event_type] = json.loads(content)
            except (json.JSONDecodeError, TypeError):
                result[event_type] = content
        elif event_type == 'error':
            result['error'] = content
    return result


_JUDGE_PROMPT = (
    'You are a senior design director judging two web page designs for the same brief. '
    'Compare visual hierarchy, typography, layout, originality, copy specificity, '
    'responsiveness and accessibility. Return ONLY JSON: '
    '{"winner": "A"|"B"|"tie", "reason": "one sentence"}.'
)


async def judge_pair(
    brief: str,
    purl_html: str,
    competitor_html: str,
    *,
    model: str | None = None,
    brief_id: str = '',
) -> dict | None:
    """Blind pairwise comparison; returns ``{winner, reason}`` or None."""
    provider = resolve_provider(model)
    if not provider.ready:
        return None
    order = 'AB' if int(hashlib.sha256(brief_id.encode()).hexdigest(), 16) % 2 == 0 else 'BA'
    first, second = (purl_html, competitor_html) if order == 'AB' else (competitor_html, purl_html)
    user_message = (
        f'Brief:\n{brief}\n\n'
        f'Design A:\n```html\n{first[:6000]}\n```\n\n'
        f'Design B:\n```html\n{second[:6000]}\n```\n\n'
        'Which design is better? Return JSON only.'
    )
    chunks: list[str] = []
    try:
        async for sse in _stream_llm_complete(provider, _JUDGE_PROMPT, user_message):
            if not sse.startswith('data: '):
                continue
            try:
                payload = json.loads(sse[6:])
            except (json.JSONDecodeError, IndexError):
                continue
            if payload.get('type') == 'code':
                chunks.append(payload.get('content', ''))
            elif payload.get('type') == 'error':
                return None
    except Exception:  # noqa: BLE001 — judging is best-effort
        return None
    raw = ''.join(chunks).strip()
    start = raw.find('{')
    end = raw.rfind('}')
    if start == -1 or end == -1:
        return None
    try:
        parsed = json.loads(raw[start : end + 1])
    except json.JSONDecodeError:
        return None
    if not isinstance(parsed, dict):
        return None
    winner = str(parsed.get('winner') or 'tie').upper()
    if winner not in ('A', 'B', 'TIE'):
        winner = 'TIE'
    if winner == 'TIE':
        mapped = 'tie'
    else:
        purl_letter = 'A' if order == 'AB' else 'B'
        mapped = 'purl' if winner == purl_letter else 'competitor'
    return {'winner': mapped, 'reason': str(parsed.get('reason') or '')[:300]}


def _issue_counts(report: dict) -> dict:
    counts = {'error': 0, 'warning': 0, 'info': 0}
    for issue in report.get('issues', []):
        severity = issue.get('severity', 'info')
        counts[severity] = counts.get(severity, 0) + 1
    return counts


def _aggregate(results: list[dict]) -> dict:
    if not results:
        return {}
    count = len(results)
    scores = [item['purl']['score'] for item in results]
    passed = sum(1 for item in results if item['purl']['passed'])
    issues = sum(len(item['purl']['issues']) for item in results)
    durations = [item['duration_ms'] for item in results]
    summary = {
        'count': count,
        'avg_score': round(sum(scores) / count, 1),
        'pass_rate': round(passed / count, 3),
        'avg_issues': round(issues / count, 2),
        'avg_duration_ms': round(sum(durations) / count, 1),
    }
    compared = [item for item in results if item.get('competitor')]
    if compared:
        summary['competitor_avg_score'] = round(
            sum(item['competitor']['score'] for item in compared) / len(compared), 1
        )
        summary['competitor_pass_rate'] = round(
            sum(1 for item in compared if item['competitor']['passed']) / len(compared), 3
        )
    judged = [item for item in compared if item.get('judge')]
    if judged:
        wins = sum(1 for item in judged if item['judge']['winner'] == 'purl')
        losses = sum(1 for item in judged if item['judge']['winner'] == 'competitor')
        ties = sum(1 for item in judged if item['judge']['winner'] == 'tie')
        summary['judge'] = {
            'count': len(judged),
            'purl_wins': wins,
            'competitor_wins': losses,
            'ties': ties,
            'purl_win_rate': round(wins / len(judged), 3),
        }
    return summary


def render_markdown(results: list[dict], summary: dict) -> str:
    lines = [
        '# Purl design benchmark',
        '',
        'Automated QA scores from `backend/evals/run_eval.py`.',
        '',
        '## Summary',
        '',
        f'- Briefs: {summary.get("count", 0)}',
        f'- Average QA score: {summary.get("avg_score", 0)}',
        f'- Pass rate: {summary.get("pass_rate", 0)}',
        f'- Average issues per page: {summary.get("avg_issues", 0)}',
        f'- Average duration: {summary.get("avg_duration_ms", 0)} ms',
    ]
    if 'competitor_avg_score' in summary:
        lines.append(f'- Competitor average QA score: {summary["competitor_avg_score"]}')
        lines.append(f'- Competitor pass rate: {summary["competitor_pass_rate"]}')
    if 'judge' in summary:
        judge = summary['judge']
        lines.append(
            f'- Blind pairwise judge: Purl {judge["purl_wins"]} / competitor '
            f'{judge["competitor_wins"]} / ties {judge["ties"]} '
            f'(win rate {judge["purl_win_rate"]})'
        )
    lines.extend(
        [
            '',
            '## Results',
            '',
            '| Brief | Category | QA score | Passed | Errors | Warnings | Bytes | ms | Competitor | Judge |',
            '|---|---|---:|---|---:|---:|---:|---:|---:|---|',
        ]
    )
    for item in results:
        purl = item['purl']
        competitor = item.get('competitor')
        judge = item.get('judge')
        lines.append(
            f'| {item["id"]} | {item["category"]} | {purl["score"]} | '
            f'{"yes" if purl["passed"] else "no"} | {purl["counts"]["error"]} | '
            f'{purl["counts"]["warning"]} | {item["html_bytes"]} | {item["duration_ms"]} | '
            f'{competitor["score"] if competitor else "—"} | '
            f'{judge["winner"] if judge else "—"} |'
        )
    lines.extend(
        [
            '',
            '## Method',
            '',
            '- Every page is generated by the structured pipeline (spec → design system → code → QA).',
            '- QA combines static checks (structure, headings, labels, contrast tokens, copy) with',
            '  headless Chromium checks (overflow at 320/375/768/1024/1440, axe-core WCAG A/AA,',
            '  broken images, tap targets, runtime errors) when `--browser` is enabled.',
            '- Competitor pages are scored with the same QA suite; the pairwise judge is blind',
            '  (A/B order is derived from the brief id) and uses HTML context.',
            '- Scores are a proxy for quality, not a substitute for human review.',
            '',
        ]
    )
    return '\n'.join(lines)


async def evaluate(
    briefs: list[dict],
    *,
    mock: bool = False,
    browser: bool = False,
    compare_dir: Path | None = None,
    judge_model: str | None = None,
    html_dir: Path | None = None,
) -> tuple[list[dict], dict]:
    saved = _force_mock() if mock else None
    results: list[dict] = []
    try:
        for brief in briefs:
            started = time.perf_counter()
            collected = await _collect(
                generate_structured(
                    brief['prompt'],
                    preset=brief.get('preset'),
                    auto_qa=True,
                    use_browser=browser,
                    use_vision=False,
                )
            )
            duration_ms = int((time.perf_counter() - started) * 1000)
            html = collected.get('html', '')
            report = collected.get('qa') or await run_qa(
                html, use_browser=browser, use_vision=False
            )
            if html_dir:
                html_dir.mkdir(parents=True, exist_ok=True)
                (html_dir / f'{brief["id"]}.html').write_text(html, encoding='utf-8')
            entry = {
                'id': brief['id'],
                'category': brief.get('category', 'content'),
                'language': brief.get('language', 'en'),
                'prompt': brief['prompt'],
                'html_bytes': len(html.encode()),
                'sections': len(report.get('checks', {}).get('static', {}).get('sections', []))
                if isinstance(report.get('checks', {}).get('static', {}).get('sections'), list)
                else report.get('checks', {}).get('static', {}).get('sections', 0),
                'duration_ms': duration_ms,
                'purl': {
                    'score': report.get('score', 0),
                    'passed': bool(report.get('passed')),
                    'issues': report.get('issues', []),
                    'counts': _issue_counts(report),
                },
                'spec': collected.get('spec'),
                'design_system': collected.get('design_system'),
            }
            if compare_dir:
                competitor_path = compare_dir / f'{brief["id"]}.html'
                if competitor_path.is_file():
                    competitor_html = competitor_path.read_text(encoding='utf-8')
                    competitor_report = await run_qa(
                        competitor_html, use_browser=browser, use_vision=False
                    )
                    entry['competitor'] = {
                        'score': competitor_report.get('score', 0),
                        'passed': bool(competitor_report.get('passed')),
                        'issues': competitor_report.get('issues', []),
                        'counts': _issue_counts(competitor_report),
                    }
                    if judge_model:
                        entry['judge'] = await judge_pair(
                            brief['prompt'],
                            html,
                            competitor_html,
                            model=judge_model,
                            brief_id=brief['id'],
                        )
            results.append(entry)
    finally:
        if saved is not None:
            _restore(saved)
    return results, _aggregate(results)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Purl design benchmark')
    parser.add_argument('--briefs', type=Path, default=BRIEFS_PATH)
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--mock', action='store_true', help='Force mock mode (no provider calls)')
    parser.add_argument('--browser', action='store_true', help='Enable headless browser QA')
    parser.add_argument(
        '--compare-dir', type=Path, help='Directory with competitor <id>.html files'
    )
    parser.add_argument('--judge-model', help='provider:model for blind pairwise judging')
    parser.add_argument('--html-dir', type=Path, help='Write generated HTML files here')
    parser.add_argument('--out', type=Path, default=Path('eval-results.json'))
    parser.add_argument('--report', type=Path, default=Path('eval-report.md'))
    args = parser.parse_args(argv)

    briefs = load_briefs(args.briefs)
    if args.limit:
        briefs = briefs[: args.limit]
    results, summary = asyncio.run(
        evaluate(
            briefs,
            mock=args.mock,
            browser=args.browser,
            compare_dir=args.compare_dir,
            judge_model=args.judge_model,
            html_dir=args.html_dir,
        )
    )
    args.out.write_text(
        json.dumps({'summary': summary, 'results': results}, ensure_ascii=False, indent=2),
        encoding='utf-8',
    )
    args.report.write_text(render_markdown(results, summary), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
