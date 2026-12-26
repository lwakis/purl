# Purl Design QA GitHub Action

Runs the same automated QA suite as the app on generated HTML files in CI:
static checks (doctype, lang, viewport, headings, labels, alt text, placeholder
copy, broken anchor links, render-blocking scripts) plus headless Chromium checks
(horizontal overflow at 320/375/768/1024/1440, axe-core WCAG A/AA, broken
images, failed fonts, tap targets, runtime errors, performance budget and
optional visual-regression baselines). Reports also include a deterministic
offline design critique (score, verdict, strengths, issues and suggested fixes)
under `design`.

## Usage

```yaml
name: Design QA
on: [pull_request]

jobs:
  qa:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: lwakis/purl/.github/actions/design-qa@main
        with:
          path: site/            # file or directory with *.html
          fail-on: error         # error | warning | none
          browser: 'true'        # set false for static-only, fast checks
```

Reports are written to `qa-reports/` and uploaded as the `purl-qa-reports`
artifact. The action installs the backend with `uv` and, when `browser: true`,
installs the frontend dependencies and Playwright Chromium. Set `browser: 'false'`
for fast static-only checks. Inside this repository, use the local action with
`uses: ./.github/actions/design-qa`.

## Local equivalent

```bash
cd backend
uv run purl qa ../index.html --fail-on error --report qa.json
uv run purl qa ../index.html --no-browser --json
```

`purl qa` runs locally without a server, so the same command works in any CI
or pre-commit hook.
