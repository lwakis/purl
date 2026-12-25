"""Build every framework export with a real npm install + npm run build.

Usage (from the repository root):

    uv run --project backend python backend/evals/verify_exports.py
    uv run --project backend python backend/evals/verify_exports.py --formats react,vue

This is the CI/sandbox check behind the export promise: syntax validation alone
does not prove that Vite and the framework plugin can build the generated
project. It requires Node/npm and network access for npm install.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.export_build_service import BUILD_SCRIPTS, verify_export_build  # noqa: E402

SAMPLE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Purl export check</title>
  <style>
    :root { --color-primary: #D8492F; --color-background: #F7F5F0; --color-text: #171614; }
    body { margin: 0; font-family: 'DM Sans', sans-serif; background: var(--color-background); color: var(--color-text); }
    .hero { padding: 64px 24px; }
    .hero h1 { font-size: clamp(2rem, 6vw, 4rem); margin: 0 0 16px; }
    .cta { display: inline-block; padding: 12px 20px; border-radius: 8px; background: var(--color-primary); color: #fff; }
  </style>
</head>
<body>
  <header data-purl-section="header">
    <nav><a href="#features">Features</a> <a href="#contact">Contact</a></nav>
  </header>
  <section data-purl-section="hero" class="hero">
    <h1>Design that ships</h1>
    <p>Generate a page, check it with QA, export it as a real project.</p>
    <a class="cta" href="#contact">Start free</a>
  </section>
  <section data-purl-section="features" id="features">
    <h2>Built for quality</h2>
    <p>Accessible, responsive and ready to deploy.</p>
  </section>
  <footer data-purl-section="footer" id="contact">
    <p>© 2026 Purl</p>
  </footer>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Verify framework export builds')
    parser.add_argument(
        '--formats',
        default=','.join(BUILD_SCRIPTS),
        help=f'Comma-separated formats (default: {",".join(BUILD_SCRIPTS)})',
    )
    parser.add_argument('--timeout', type=int, default=300)
    args = parser.parse_args(argv)
    formats = [item.strip().lower() for item in args.formats.split(',') if item.strip()]
    results = []
    failed = False
    for fmt in formats:
        result = verify_export_build(fmt, SAMPLE_HTML, timeout=args.timeout)
        results.append(result)
        status = 'ok' if result['ok'] else 'FAILED'
        if result.get('skipped'):
            status = f'skipped ({result.get("reason", "unavailable")})'
        print(f'{fmt}: {status} ({result.get("duration_ms", 0)} ms)', file=sys.stderr)
        if not result['ok']:
            failed = True
    print(json.dumps({'ok': not failed, 'results': results}, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main())
