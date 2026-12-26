# Purl

**🌐 Language:** English | [Русский](README.ru.md)

Open-source AI design generator. Type a prompt, get a complete HTML/CSS/JS page, streamed live and previewed in a sandboxed iframe. Iterate on it in a chat until it's right. Similar in spirit to Vercel v0 and Lovable, but self-hostable.

[![CI](https://img.shields.io/github/actions/workflow/status/lwakis/purl/ci.yml)](https://github.com/lwakis/purl/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/lwakis/purl?sort=semver)](https://github.com/lwakis/purl/releases)
[![Stars](https://img.shields.io/github/stars/lwakis/purl)](https://github.com/lwakis/purl/stargazers)
[![Last commit](https://img.shields.io/github/last-commit/lwakis/purl)](https://github.com/lwakis/purl/commits/main)
![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-%3E%3D3.13-3776AB)
![React](https://img.shields.io/badge/react-19-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![Docker](https://img.shields.io/badge/docker-compose-2496ED)
![Mock mode](https://img.shields.io/badge/mock%20mode-runs%20without%20API%20key-6B7280)

## Contents

[Screenshots](#screenshots) · [Quickstart](#quickstart) · [How it works](#how-it-works) · [Architecture](#architecture) · [Tech stack](#tech-stack) · [Project structure](#project-structure) · [Environment variables](#environment-variables) · [API overview](#api-overview) · [CLI](#cli) · [MCP server](#mcp-server) · [GitHub Action](#github-action) · [Eval harness](#eval-harness) · [Testing](#testing-and-linting) · [Troubleshooting](#troubleshooting) · [FAQ](#faq) · [Contributing](#contributing) · [Roadmap](#roadmap) · [Security](#security) · [License](#license)

Design at the speed of thought. Purl turns a plain-text description into a working web page: a landing page, a dashboard, a signup form, a pricing page. The backend assembles a system prompt, streams the generation to the browser over Server-Sent Events, and the frontend renders the result in a sandboxed iframe. Keep refining it in a chat — projects autosave as you work, and every iteration is stored in a version history.

<p align="center">
  <img src="docs/screenshots/workspace-preview.png" alt="Purl workspace: prompt to live preview with chat iterations" width="820">
</p>

Flagship features:

- **Prompt to page.** Describe what you want and get complete, self-contained HTML with inline CSS and JS. A page-type recipe (landing, dashboard, auth, pricing, ecommerce, editorial) gives the model a proven section architecture, while an explicit quality bar keeps typography, contrast and copy specific. Live preview, syntax-highlighted source, copy and download.
- **Design brief and art direction.** A structured brief — audience, goal, tone, must-have sections, avoid list and references — is stored on the project and sent with every generation, iteration, site generation and section variant. The Brief panel opens from the landing prompt and the workspace, must-have sections are added to deterministic specs, moodboard reference notes are merged into the brief, and moodboard images are sent as multimodal references within the attachment limits.
- **Iterate by chat and review → fix.** "Make the buttons bigger", "switch to a dark theme". Purl rewrites the page and the preview updates. Pin review comments on the preview (or on a public `?review=1` share link), then use “Fix in chat” per comment or “Fix open (N)” to send all open comments to the chat; resolved comments clear automatically after a successful iteration.
- **Structured pipeline with QA.** Generation runs plan → spec → design system → code → automated QA (static checks plus Playwright/axe-core browser checks, broken links/fonts, performance budget and project-scoped visual-regression baselines) → optional auto-repair, with every stage streamed over SSE. The QA panel runs browser checks, shows baseline/current/diff screenshots and lets you approve baselines; deterministic auto-fix resolves common accessibility/security findings.
- **Design critique.** QA includes a deterministic, offline design critique — hierarchy, typography, palette, layout, responsive rules, CTA and polish — with a score, verdict, strengths, concrete issues and suggested fixes shown in the QA panel. Issues carry element selectors, can be highlighted in the preview and pinned as review comments at their real position. It needs no extra LLM call and works in mock mode. The design-system panel also checks WCAG contrast pairs, suggests curated font pairings and imports Figma Variables JSON.
- **Section variants and section library.** Generate 2–3 alternative versions of one section and apply the strongest from the element inspector or the visual editor section list. The visual editor panel also opens a library of eight ready-made sections (hero split, features grid, pricing tiers, testimonials, CTA band, FAQ, stats, footer) rendered with the project tokens and inserted into the page.
- **Content panel and audit.** Edit page copy as a structured list of headings, paragraphs, links and buttons — extract the current content, change it, and apply it back without touching markup. A content audit flags missing alt text, empty links/buttons, overly long headings, repeated CTA copy and Lorem ipsum placeholders.
- **Presentation export and accessibility overlay.** Render the current page to PNG or PDF, export every page section as a 1440×900 slide in one multi-page PDF deck, or step through sections in full-screen presentation mode with the keyboard, from the preview header. An accessibility overlay highlights missing alt text, unlabeled controls, empty links/buttons and low-contrast text directly in the preview.
- **Brand kit, review and section library.** Extract a palette from moodboard references into the brand kit, tag review comments with severity and category, and save sections from the current page into the project section library. Design-system import accepts Figma Variables, `tokens.json`, shadcn CSS variables and Tailwind configs.
- **Multi-page sites and design systems.** Generate a small multi-page site, edit pages individually, copy sections between pages or sync a shared header/footer to every page, extract tokens from HTML or a public URL, lock a project's design system and brand kit, and export Tailwind/shadcn/Figma variable bundles. The bundled Figma plugin (`figma-plugin/`) syncs tokens into Figma Variables and Paint Styles.
- **Templates, custom presets and element inspector.** Start from starter templates, save custom style presets, click an element in the preview to patch its text/style (including mobile/tablet overrides, hover/focus states and image alt text), regenerate a single section, and undo/redo code changes with a section-level semantic diff. Projects can be favorited and tagged in the sidebar.
- **Design variants, review and assets.** Generate 2–4 distinct directions from one brief and pick the strongest, keep a project asset library with one-click image replacement and a moodboard tab for reference images with notes, compare versions with a visual-diff slider, and export a handoff zip (`HANDOFF.md`, `DESIGN.md`, tokens, Tailwind, Figma variables, Figma frames, shadcn theme, pages, comments and assets). The Figma plugin imports both variables and editable page frames.
- **Multi-format export and sharing.** Export HTML, React, Vue, Svelte, Astro, Tailwind or a Figma/DESIGN.md bundle (optionally verified with a real `npm run build`); share a whole site or a single page, and import/export project archives. Deploy, custom domains, quality gate and site-structure tooling remain available as advanced/self-hosted surfaces but are not part of the main design loop.
- **Visual editing and precise iteration.** Click text in the preview to edit inline, drag or reorder sections (in the preview or the visual editor panel), lock sections from iteration, transfer sections between versions or across pages, and undo/redo deterministic patches. A live design-system panel edits tokens, brand kit (logo, palette extraction from the logo) and the component library across all pages.
- **Projects with autosave.** Work is saved automatically, like chats in AI assistants — no Save button. Projects keep a version history you can roll back, duplicate a project, or branch a new one from any snapshot.
- **Your model, your context.** Pick a provider and model from a catalog (`GET /api/models`); each provider is enabled by its own `*_API_KEY`. Test the connection right from the picker, ask for a plan before code, attach up to 8 images (5 MB each), or click an element in the preview to iterate on it.
- **Style presets.** Choose a visual direction — Swiss, editorial, brutalist, minimal, warm, playful or retro — from chips on the landing input or the compact picker in the workspace chat. A preset appends a curated style fragment to the fixed system prompt; Auto is the default, and the base generation contract is never replaced. In mock mode each preset renders a handcrafted page, shown in the [gallery below](#style-presets).
- **Command palette, plugins and themes.** Press Ctrl/Cmd+K to switch views, find in code, copy, download, switch the language, switch the shell theme (Darkroom, Graphite, Amber, Midnight, Daylight, Contrast), open plugins, or cancel a running generation. Built-in plugins are grouped into Design add-ons (Brand Kit, Typography Pairing, Palette & Contrast, Layout Grid, Motion Presets, Component Library, Icon & Illustration Library, Forms & Booking, Accessibility Pro, Conversion & CTA, E-commerce Kit, Content Studio) and optional Launch add-ons (SEO & Social, Structured Data, Local Business, PWA & Mobile, Performance, RTL & Localization, Legal & Consent), and can be applied to the current project; custom JSON bundles add presets, templates, prompt guidance and head/body snippets. Hosting-specific Netlify Forms is no longer a built-in plugin — it remains available as a custom manifest with the `netlifyforms` postprocess. A first-run onboarding card helps new users start.
- **Developer tools.** The `purl` CLI, stdio MCP server, GitHub Action for Design QA and eval harness live alongside the design platform for self-hosted and CI workflows.
- **Mock mode.** With no LLM provider keys configured, Purl still works end to end. Great for local development, CI, and demos.

## Screenshots

| Landing | Code view |
|---|---|
| ![Landing page with hero prompt](docs/screenshots/landing.png) | ![Generated source with syntax highlighting](docs/screenshots/workspace-code.png) |

Iterate by chat — every change becomes a restorable version snapshot:

![Chat iteration with version snapshots](docs/screenshots/chat-iteration.png)

### Visual editing, design system and QA

| Visual editor | Design system and brand kit |
|---|---|
| ![Visual editor with section list, lock and transfer controls](docs/screenshots/visual-editor.png) | ![Design system panel with tokens, brand kit and exports](docs/screenshots/design-system.png) |

| Quality gate and auto-fix | Templates and custom presets |
|---|---|
| ![QA panel with score, quality gate and findings](docs/screenshots/qa-panel.png) | ![Templates gallery with starter and custom templates](docs/screenshots/templates.png) |

### Multi-page sites

![Multi-page site workspace with page tabs](docs/screenshots/site-workspace.png)

![Site structure editor with pages, redirects and generated site files](docs/screenshots/site-structure.png)

All screenshots are captured in mock mode — no external LLM calls.

### Style presets

Seven visual directions, one content brief. Mock mode renders these pages offline — the same fictional coffee roastery, rebuilt with each preset's layout, palette and typography. Every page is a single self-contained HTML document.

| [![Swiss preset](docs/screenshots/preset-swiss.png)](docs/screenshots/preset-swiss.png) | [![Editorial preset](docs/screenshots/preset-editorial.png)](docs/screenshots/preset-editorial.png) | [![Brutalist preset](docs/screenshots/preset-brutalist.png)](docs/screenshots/preset-brutalist.png) |
|:---:|:---:|:---:|
| **Swiss** | **Editorial** | **Brutalist** |

| [![Minimal preset](docs/screenshots/preset-minimal.png)](docs/screenshots/preset-minimal.png) | [![Warm preset](docs/screenshots/preset-warm.png)](docs/screenshots/preset-warm.png) | [![Playful preset](docs/screenshots/preset-playful.png)](docs/screenshots/preset-playful.png) |
|:---:|:---:|:---:|
| **Minimal** | **Warm** | **Playful** |

**Retro terminal**

[![Retro terminal preset](docs/screenshots/preset-retro.png)](docs/screenshots/preset-retro.png)

## Quickstart

### Docker

Purl runs as a single all-in-one container: FastAPI serves the built SPA on port 8000, with SQLite persisted in a volume at `/app/data`. A prebuilt image is published to GitHub Container Registry, so you can run it without a local build:

```bash
docker run -d --name purl -p 8000:8000 \
  -v purl-data:/app/data \
  -e LLM_PROVIDER=openai -e OPENAI_API_KEY=sk-... \
  ghcr.io/lwakis/purl:latest
```

Then open http://localhost:8000 (health check at `/health`, Swagger docs at `/docs`).

To run from source instead, clone the repo and build the same image locally with Docker Compose (a single `purl` service):

```bash
git clone https://github.com/lwakis/purl.git && cd purl
docker compose up --build
```

Protect a publicly reachable instance with a bearer token by passing `INSTANCE_TOKEN`, a long random value (see [Environment variables](#environment-variables)):

```bash
docker run -d --name purl -p 8000:8000 \
  -v purl-data:/app/data \
  -e LLM_PROVIDER=openai -e OPENAI_API_KEY=sk-... \
  -e INSTANCE_TOKEN=$(openssl rand -hex 32) \
  ghcr.io/lwakis/purl:latest
```

No API key required. Leave all provider keys empty (including `LLM_API_KEY`) and the backend runs in mock mode, generating a local HTML design without any external calls.

> The image is published on version tags for `linux/amd64` and `linux/arm64`, tagged `latest` plus the semver tag. GHCR packages are **private by default** — to allow anonymous pulls, open the `purl` package under GitHub → your profile → **Packages** and make it public (or run `docker login ghcr.io` first).

### Local development

Backend (Python >= 3.13 and [uv](https://docs.astral.sh/uv/)):

```bash
cd backend
cp .env.example .env
uv sync --extra dev
uv run uvicorn app.main:app --reload --port 8000
```

Frontend (Node.js >= 22 with npm):

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server runs on port 5173 and proxies `/api` to http://localhost:8000, so the frontend works as-is. See [backend/.env.example](backend/.env.example) for all configuration options.

> On Windows, use PowerShell or Git Bash (both handle these commands as-is); in cmd.exe, replace `cp` with `copy`.

## How it works

You type a prompt. The backend wraps the prompt in a curated system prompt, optionally extended with a style fragment when a preset is selected (Auto adds none — the base generation contract is never replaced), streams the request to a configured LLM provider (OpenAI-compatible endpoints or Anthropic — see the provider presets below), and relays the response to the browser as Server-Sent Events. The system prompt sets an explicit design quality bar — composition, typography pairing, a restrained palette with WCAG AA contrast, real copy, and responsive/accessibility checks — and the streamed output is normalised to a clean HTML document (model chatter before the doctype and remarks after `</html>` are stripped). The frontend accumulates the streamed HTML and renders it in a sandboxed iframe (`sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"`, no `allow-same-origin`), so generated code can never touch the host page. When you ask for changes, the chat history and current code are sent back and the cycle repeats.

## Architecture

```
┌──────────────────────────────┐
│        Frontend (React)      │
│ prompt · preview iframe ·    │
│ chat · code · projects       │
└──────────────┬───────────────┘
               │ HTTP + SSE (JSON)
┌──────────────▼────────────────┐
│      Backend (FastAPI)        │
│ /api/generate · /api/iterate  │
│ /api/projects · /api/export   │
│ /api/qa · /api/templates      │
└───┬────────────────────┬──────┘
    │                    │
┌───▼────────┐  ┌────────▼─────────┐
│   SQLite   │  │     LLM          │
│ (aiosqlite)│  │   provider:      │
│   projects │  │  OpenAI-compl. · │
│  versions  │  │   Anthropic      │
└────────────┘  └──────────────────┘
in-memory: rate limiter · TTL cache
```

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript 7, Vite 8, Tailwind CSS, zustand, react-syntax-highlighter, self-hosted Inter Tight / JetBrains Mono via Fontsource |
| Backend | Python >= 3.13, FastAPI, SQLAlchemy 2 (async), uvicorn |
| Database | SQLite via aiosqlite |
| Streaming | Server-Sent Events (SSE) |
| LLM | Multi-provider: OpenAI-compatible presets (OpenAI, OpenRouter, Groq, DeepSeek, Gemini, Ollama) + Anthropic, with mock-mode fallback |
| Tooling | ruff, pytest, vitest, pre-commit, Docker Compose |

## Project structure

```
purl/
├── backend/                 # FastAPI service
│   ├── app/
│   │   ├── main.py          # entry point, CORS, health checks
│   │   ├── config.py        # pydantic-settings configuration
│   │   ├── database.py      # async SQLAlchemy engine + ORM models
│   │   ├── models.py        # request/response schemas
│   │   ├── prompts.py       # LLM system prompt
│   │   ├── cli.py           # `purl` command-line interface
│   │   ├── mcp_server.py    # stdio MCP server for coding agents
│   │   ├── routers/         # generate, projects, export, qa, share, deploy, templates
│   │   └── services/        # LLM client, pipeline, QA, design systems, exports,
│   │                        #   sections, deploy, templates, mock_presets/
│   ├── evals/               # benchmark briefs and eval harness
│   ├── tests/               # pytest + pytest-asyncio
│   ├── .env.example         # environment template
│   └── pyproject.toml       # deps, `purl` script, ruff and pytest config
├── frontend/                # React SPA (Vite)
│   ├── src/
│   │   ├── components/      # workspace, preview, code, chat, panels, dialogs
│   │   ├── hooks/           # generation, project and deep-link hooks
│   │   ├── i18n/            # ru/en translations
│   │   ├── services/        # API client, SSE reader and project loader
│   │   ├── store/           # zustand state
│   │   ├── styles/          # global CSS
│   │   ├── test/            # vitest setup and helpers
│   │   └── types/           # shared TypeScript types
│   ├── e2e/                 # Playwright smoke, keyboard, axe a11y, theme visual regression, plugin, variants, review and asset tests
│   ├── qa/                  # browser QA and JSX validation scripts
│   └── package.json
├── figma-plugin/            # Figma plugin: Purl design-system sync
├── docs/                    # screenshots and Design QA Action guide
├── .github/actions/         # composite Design QA action
├── .github/workflows/       # CI, Docker, release and Design QA workflows
├── LICENSE                  # MIT
├── docker-compose.yml       # one-command startup
└── .pre-commit-config.yaml  # lint and format hooks
```

## Environment variables

All variables are optional; defaults live in `backend/app/config.py`. Copy `backend/.env.example` to `backend/.env` and adjust.

| Variable | Default | Description |
|---|---|---|
| `LLM_API_KEY` | *(empty)* | Legacy key for the provider selected by `LLM_PROVIDER`; never sent to another provider. Empty (with no per-provider key) enables mock mode. |
| `OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `GROQ_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `CUSTOM_API_KEY` | *(empty)* | Per-provider keys. A provider is enabled in the picker only when its own key is set; each key is sent only to that provider. `CUSTOM_API_KEY` also needs `LLM_BASE_URL`. |
| `LLM_PROVIDER` | `openai` | Preset: `openai`, `openrouter`, `groq`, `deepseek`, `gemini`, `ollama`, `anthropic`, or `custom` |
| `LLM_BASE_URL` | *(preset)* | Override provider base URL (required for `custom`) |
| `LLM_MODEL` | *(preset)* | Override model (required for `custom`) |
| `LLM_TEMPERATURE` | `0.7` | Sampling temperature |
| `LLM_MAX_TOKENS` | `8192` | Max tokens per response |
| `DATABASE_URL` | `sqlite+aiosqlite:///./purl.db` | Async SQLAlchemy database URL |
| `RATE_LIMIT_PER_HOUR` | `100` | Requests per hour per client IP |
| `CORS_ORIGINS` | `["http://localhost:5173","http://localhost:5174","http://127.0.0.1:5173","http://127.0.0.1:5174","null"]` | Allowed CORS origins (JSON array); `null` lets the Figma plugin UI fetch tokens |
| `MAX_PROMPT_LENGTH` | `2000` | Maximum prompt length in characters |
| `CACHE_TTL_SECONDS` | `86400` | Result cache TTL in seconds |
| `INSTANCE_TOKEN` | *(empty)* | Optional bearer token; when set, every `/api/*` route requires `Authorization: Bearer <token>` (empty = open instance) |
| `LLM_FALLBACK_MODEL` | *(empty)* | Optional fallback LLM as `provider:model`, e.g. `openrouter:openai/gpt-4o`, `ollama:llama3.2`, `custom:my-model` |
| `LLM_FALLBACK_API_KEY` | *(empty)* | Explicit fallback key; when empty, the fallback provider's own `*_API_KEY` is used (`LLM_API_KEY` only when the fallback targets `LLM_PROVIDER`; Ollama needs none) |
| `LLM_FALLBACK_BASE_URL` | *(empty)* | Fallback base URL; required for `custom` unless `LLM_BASE_URL` is set, optional override otherwise |
| `STRUCTURED_PIPELINE` | `true` | Use the structured spec → design system → code → QA pipeline |
| `QA_ENABLED` | `true` | Run automated design QA after generation |
| `QA_USE_BROWSER` | `true` | Use Playwright + axe-core browser QA when available |
| `QA_USE_VISION` | `false` | Optional vision-model critique of rendered screenshots |
| `QA_AUTO_FIX` | `true` | Automatically repair QA findings with one extra model pass |
| `QA_MAX_FIX_ROUNDS` | `1` | Maximum automatic repair rounds |
| `QA_BROWSER_TIMEOUT_SECONDS` | `45` | Browser QA timeout |
| `QA_BASELINE_DIR` | *(empty)* | Directory with `desktop.png`/`mobile.png` baselines for visual regression |
| `SITE_BASE_URL` | *(empty)* | Public base URL used in generated `sitemap.xml`, `robots.txt` and OG metadata |
| `QA_UPDATE_BASELINE` | `false` | Write current screenshots as baselines instead of comparing |
| `VERIFY_EXPORT_BUILD` | `false` | Run `npm install && npm run build` for framework exports (also per-request `verify_build`) |
| `MAX_CONTINUATIONS` | `2` | Continuation passes when a model response is truncated |
| `MAX_UPLOAD_BYTES` | `2097152` | Maximum project archive upload size |
| `STATIC_DIR` | *(auto)* | Directory with built frontend assets served at `/` (auto-detects repo/Docker layout) |
| `SHARE_BASE_URL` | *(empty)* | Public base URL for share links (defaults to the request host) |
| `NETLIFY_AUTH_TOKEN` | *(empty)* | Netlify token for one-click deploys |
| `GITHUB_TOKEN`, `GITHUB_REPO`, `GITHUB_PAGES_BRANCH` | *(empty)*, *(empty)*, `gh-pages` | GitHub Pages deploy target |
| `TRUST_PROXY_HEADERS` | `false` | Trust `X-Forwarded-For` / `X-Real-IP` behind a reverse proxy |

**Per-provider keys.** `LLM_API_KEY` stays the key for `LLM_PROVIDER`, so existing single-key installs keep working. To switch providers in the picker, set that provider's own `<PROVIDER>_API_KEY`; providers without a key are shown disabled. If you previously used `LLM_API_KEY` for a non-default provider, move it to the matching variable — Purl will not forward it to another provider. A fallback to a different provider also needs that provider's key or an explicit `LLM_FALLBACK_API_KEY`.

**Instance token.** `INSTANCE_TOKEN` is optional and empty by default (open instance). When set, every `/api/*` route requires an `Authorization: Bearer <token>` header; only `GET /health` and `GET /api/instance` stay public. The web UI shows a token screen, stores the token in the browser, and sends it on every API and SSE request. Use a long random value (for example `openssl rand -hex 32`) and serve the instance over HTTPS whenever it is reachable from the internet. The token is a bearer secret, not encryption — anyone who holds it has full access.

**Fallback provider.** When the primary provider fails before any content is streamed, Purl retries once with `LLM_FALLBACK_MODEL`. The retry happens only for network/timeout errors and HTTP 408, 429, 500, 502, 503, 504; authentication and other 4xx errors, and failures after streaming has started, surface exactly as before. The fallback is skipped when it resolves to the same endpoint as the primary. It applies to generate, iterate, prompt enhancement, and React export.

### Frontend

Frontend env vars are read at build time (`.env` in `frontend/`, see [frontend/.env.example](frontend/.env.example)).

| Variable | Default | Description |
|---|---|---|
| `VITE_API_BASE_URL` | *(empty)* | API base URL for fetch/SSE calls. Empty = same origin as the frontend (Vite dev proxy or reverse proxy in production). Set it only when frontend and backend live on different origins. |

## API overview

Interactive docs are served at `/docs` when the backend is running (FastAPI Swagger UI).

| Method | Path | Description |
|---|---|---|
| GET | `/api/instance` | Public bootstrap: `{auth_required, authenticated, version}` |
| GET | `/api/models` | List available LLM providers and their models |
| POST | `/api/models/test` | Test the resolved provider connection (mock-aware) |
| GET | `/api/usage` | Token usage for a session (`session_id` query) |
| GET | `/api/presets` | List curated + custom style presets: `id`, localized `name`/`description` and a 3-color `swatch` (built-in fragments are not exposed) |
| GET/POST | `/api/presets/custom` | List or create custom style presets |
| DELETE | `/api/presets/custom/{slug}` | Delete a custom style preset |
| POST | `/api/generate` | Generate a design; returns an SSE stream (plan, spec, design system, code, QA, repair) |
| POST | `/api/generate-site` | Generate a multi-page site; SSE stream with page events |
| POST | `/api/iterate` | Iterate on existing code via chat; SSE stream |
| POST | `/api/sections/regenerate` | Regenerate one section of a page; SSE stream |
| POST | `/api/sections/variants` | Generate 2–3 alternative versions of one section |
| POST | `/api/sections/library` | List built-in section templates rendered with the project tokens |
| POST | `/api/sections/insert` | Insert a section template into the page |
| POST | `/api/content/extract` | Extract headings, paragraphs, links and buttons as structured content |
| POST | `/api/content/apply` | Apply edited structured content back to the page |
| POST | `/api/patch` | Apply a deterministic text/style patch to a selected element |
| POST | `/api/sections/reorder` | Reorder top-level sections deterministically |
| POST | `/api/sections/transfer` | Copy a section from one version into another |
| POST | `/api/diff` | Compare two pages section by section (semantic diff) |
| POST | `/api/qa` | Run automated design QA on HTML and return a report |
| POST | `/api/qa/autofix` | Apply deterministic accessibility/security fixes |
| POST | `/api/design-system/extract` | Extract design tokens from HTML or a URL |
| POST | `/api/import/url` | Import a public page as a starting point |
| POST | `/api/enhance-prompt` | Rewrite a short brief into a richer, concrete spec; returns `{prompt}` |
| POST | `/api/export-react` | Download the current page as a ready-to-run Vite + React project (`.zip`) |
| POST | `/api/export` | Export as HTML, React, Vue, Svelte, Astro, Tailwind or Figma/DESIGN.md bundle |
| POST | `/api/export/presentation` | Render the current page to PNG or PDF (Playwright) |
| GET | `/api/templates` | List starter templates; `GET /api/templates/{slug}` returns one with HTML; `POST /api/templates/{slug}/use` creates a project |
| GET/PUT | `/api/projects/{id}/design-system` | Read or update a project's design system |
| POST | `/api/projects/{id}/design-system/extract` | Extract tokens from HTML or a URL and save them on the project |
| POST | `/api/projects/{id}/design-system/import` | Import Figma Variables / Tokens Studio JSON into the project design system |
| POST | `/api/projects/{id}/design-system/apply` | Apply tokens and brand kit to every page |
| GET/PUT | `/api/projects/{id}/quality-gate` | Read or update the project quality budget |
| POST | `/api/projects/{id}/quality-gate/evaluate` | Evaluate a page against the quality gate |
| GET/PUT | `/api/projects/{id}/site-structure` | Read or update pages order, home page and redirects |
| GET | `/api/projects/{id}/site-files` | Generated site files (`sitemap.xml`, `robots.txt`, `404.html`, favicon, OG image, PWA manifest and icons) |
| GET | `/api/projects/{id}/site-files.zip` | Download the generated site archive |
| POST | `/api/projects/{id}/pages/reorder` | Reorder pages |
| POST | `/api/projects/{id}/pages/transfer-section` | Copy a section from one page to another page of the same site |
| POST | `/api/projects/{id}/pages/sync-section` | Copy a shared section (for example header/footer) to every page |
| GET | `/api/projects/{id}/qa/baselines` | List stored browser-QA baselines for the project |
| POST | `/api/projects/{id}/qa/browser` | Run browser QA and visual regression; `update_baseline` approves new baselines |
| DELETE | `/api/projects/{id}/qa/baselines` | Reset browser-QA baselines for the project or one page |
| GET/POST | `/api/projects/{id}/domains` | List or add custom domains for share links |
| POST | `/api/projects/{id}/domains/{domain_id}/verify` | Verify domain ownership via a `_purl.<domain>` TXT record |
| DELETE | `/api/projects/{id}/domains/{domain_id}` | Remove a custom domain |
| GET | `/api/plugins` | List custom plugins and the built-in plugin catalog with enabled state |
| GET | `/api/plugins/example` | Return an example plugin manifest |
| POST | `/api/plugins/install` | Install a custom plugin bundle (presets, templates, prompt guidance, head/body snippets) |
| POST | `/api/plugins/{slug}/enable` | Connect a built-in or custom plugin |
| POST | `/api/plugins/{slug}/disable` | Disconnect a plugin and remove its presets/templates |
| DELETE | `/api/plugins/{slug}` | Uninstall a custom plugin and its presets/templates |
| POST | `/api/projects/{id}/plugins/apply` | Apply enabled plugins to every page of a project |
| GET | `/api/projects/{id}/design-system/export` | Export design system as `design-md`, `tokens`, `tailwind`, `figma` or `shadcn` |
| GET/POST/DELETE | `/api/projects/{id}/messages` | Persisted chat messages |
| GET/POST | `/api/projects/{id}/pages` | List or create multi-page site pages; `PUT`/`DELETE /api/projects/{id}/pages/{page_id}` updates or removes one |
| POST | `/api/projects/{id}/share` | Create a share link; public page at `/share/{token}` (site-wide links also serve `/share/{token}/{slug}`) |
| POST | `/api/projects/{id}/versions/{version_id}/preview` | Create a public preview link for a saved version |
| GET | `/api/projects/{id}/shares` | List share links |
| DELETE | `/api/share/{share_id}` | Revoke a share link |
| POST | `/api/projects/{id}/deploy` | Deploy one page or all pages (`all_pages`) to Netlify or GitHub Pages; `force` bypasses the quality gate |
| POST | `/api/projects/{id}/deployments/{deployment_id}/rollback` | Roll back a deployment to its recorded release/commit |
| POST | `/api/templates/from-project/{project_id}` | Save a project page as a custom template |
| POST | `/api/projects/{id}/save-as-preset` | Save a project's design system as a custom style preset |
| GET | `/api/projects/{id}/deployments` | Deployment history |
| GET | `/api/projects/{id}/export` | Download a project archive (`.zip`) |
| POST | `/api/projects/import` | Import a project archive |
| GET | `/api/projects` | List projects for a session — supports `q` (name/prompt search), `page`, `page_size`; returns `{items, total, page, page_size}` |
| POST | `/api/projects` | Create a project |
| GET | `/api/projects/{id}` | Get a project |
| PUT | `/api/projects/{id}` | Update a project |
| DELETE | `/api/projects/{id}` | Delete a project and its versions |
| POST | `/api/projects/{id}/duplicate` | Duplicate a project together with all of its versions |
| GET | `/api/projects/{id}/versions` | List versions, newest first |
| POST | `/api/projects/{id}/versions` | Save a new version |
| GET | `/api/projects/{id}/versions/{version_id}` | Get one version |
| POST | `/api/projects/{id}/versions/{version_id}/branch` | Create a new project branched from a version |
| GET | `/health` | Health check — `status`, `version`, `database`, `mock_mode`, `provider` |

### SSE event flow

`/api/generate` streams `data:` frames of JSON:

```
analysis → design → plan → spec → design_system → code → qa → repair → complete
```

- `analysis` and `design`: progress messages.
- `plan`, `spec`, `design_system`: structured planning events.
- `code`: chunks of the generated HTML as they arrive.
- `qa`: automated QA report; `repair` marks an automatic fix pass.
- `page`: multi-page site progress (`/api/generate-site`).
- `complete`: the final full HTML document.
- `error`: something went wrong.

## CLI

The backend package installs a `purl` command (`uv sync` in `backend/`). Local commands work without a server; HTTP commands talk to a running instance (`PURL_URL`, default `http://localhost:8000`, and optional `PURL_TOKEN`).

```bash
cd backend
uv run purl generate "Landing page for a coffee roastery" --preset warm --out index.html
uv run purl generate "Site for a design studio" --site --out-dir ./site
uv run purl iterate index.html "Make the buttons larger" --out index.html
uv run purl qa index.html --fail-on error --report qa.json
uv run purl qa index.html --baseline ./qa-baselines --update-baseline
uv run purl export index.html --format react --out react.zip --verify-build
uv run purl diff old.html new.html --json
uv run purl autofix index.html --out fixed.html
uv run purl site-files 12
uv run purl templates --json
uv run purl share 12 --expires 24
uv run purl deploy 12 --provider netlify --site-id <site-id> --all-pages
```

`purl qa` and `purl export` run locally without a server. `purl templates`, `share`, `deploy`, `enhance`, `models` and `presets` call the API. Run `purl <command> --help` for all options.

## MCP server

Purl ships a dependency-free stdio MCP server for coding agents such as Claude Code, Cursor or Antigravity:

```json
{
  "mcpServers": {
    "purl": {
      "command": "uv",
      "args": ["run", "--project", "/path/to/purl/backend", "python", "-m", "app.mcp_server"],
      "env": {
        "DATABASE_URL": "sqlite+aiosqlite:////path/to/purl/backend/purl.db"
      }
    }
  }
}
```

Tools: `list_templates`, `list_presets`, `generate_page`, `iterate_page`, `regenerate_section`, `patch_element`, `semantic_diff`, `run_qa`, `export_design_system`, `import_url`, `create_share_link` and `get_project`. The server uses the same SQLite database and provider settings as the backend; pass provider keys in the `env` block (or run from `backend/` so its `.env` is loaded).

## GitHub Action

The composite action in `.github/actions/design-qa` runs the same QA suite on HTML files in CI. See [docs/design-qa-action.md](docs/design-qa-action.md) for inputs and a full workflow example.

```yaml
- uses: lwakis/purl/.github/actions/design-qa@main
  with:
    path: site/
    fail-on: error
    browser: 'true'
```

## Eval harness

`backend/evals/run_eval.py` runs a fixed set of briefs through the structured pipeline, scores every page with QA, and can compare against competitor HTML exports with a blind LLM judge.

```bash
uv run --project backend python backend/evals/run_eval.py --mock --limit 5
uv run --project backend python backend/evals/run_eval.py --html-dir /tmp/purl-eval
uv run --project backend python backend/evals/run_eval.py \
  --compare-dir /path/to/stitch-exports --judge-model openai:gpt-4o
```

Outputs `eval-results.json` and `eval-report.md` (override with `--out` / `--report`); both are gitignored. Competitor files must be named `<brief-id>.html` (see `backend/evals/briefs.json`).

`backend/evals/verify_exports.py` builds every framework export with a real `npm install && npm run build`; CI runs it in the `export-build` job.

## Testing and linting

```bash
# Backend (from backend/)
uv run pytest           # run the test suite
uv run ruff check .     # lint
uv run ruff format .    # format

# Frontend (from frontend/)
npx vitest run          # run the test suite
npm run build           # type-check (tsc -b) and build
npm run test:e2e        # end-to-end smoke, keyboard, WCAG A/AA scans,
                        # theme visual regressions, plugin flow and
                        # variants/review/assets (Playwright + axe), auto-starts
                        # backend (mock mode) and Vite on :8000/:5173
                        #   first run: npx playwright install chromium
npx playwright test e2e/themes.spec.ts --update-snapshots
                        # regenerate theme screenshots after an intentional UI change
PURL_E2E_BACKEND_PORT=8001 PURL_E2E_FRONTEND_PORT=5174 npm run test:e2e
                        # run beside existing dev servers on alternate ports

# Repo root
pre-commit install             # once, to enable hooks
pre-commit run --all-files     # run all hooks
```

Browser QA (`frontend/qa/run-qa.mjs`) and JSX validation (`frontend/qa/validate-jsx.mjs`) need Node plus the frontend dependencies (`npm ci`). When the backend is installed outside the repository, point `PURL_QA_SCRIPT` / `PURL_JSX_VALIDATOR` at those scripts; otherwise browser QA and JSX validation are skipped gracefully. The slim Docker image has no Node/Playwright, so browser QA and JSX validation are skipped there; static QA still runs.

## Troubleshooting

**Opening the app from another device on your network fails.**
By default CORS only allows `localhost` origins. Add the origin you open the app from to `CORS_ORIGINS` in `backend/.env` (for example `["http://192.168.1.10:5173"]`) and restart the backend.

**Port 5173 or 8000 is already in use.**
Free the port or pick another one: Vite — `npm run dev -- --port 5174` (then update CORS), backend — `--port 8001` (then set `VITE_API_BASE_URL=http://localhost:8001`). With Docker, remap ports in `docker-compose.yml`.

**I want to reset everything and start fresh.**
Local dev: stop the backend and delete `backend/purl.db`. Docker: `docker compose down -v` removes the `purl-data` volume along with the database.

**Generation fails instantly even though the backend is up.**
Check the backend log. A 429 response means you hit the rate limit (`RATE_LIMIT_PER_HOUR`, default 100 requests/hour per IP). With a real API key configured, provider errors surface as an error message in the chat.

## FAQ

**Do I need an LLM API key?**
No. Without any provider key Purl runs in mock mode and still generates real pages locally — great for trying it out, demos, and CI. Add a key when you want production-quality results from a live model.

**Where does my data go?**
Only where you point it. Purl is self-hosted: projects and versions live in your local SQLite file, and prompts are sent exclusively to the LLM provider you configure. No telemetry.

**Can I use it commercially?**
Yes — Purl is MIT licensed, and the pages it generates are yours.

**How is this different from Vercel v0 or Lovable?**
Those are hosted services; Purl is the self-hosted take: run it on your own machine, bring your own provider and keys, keep your data. The trade-off is that there is no hosted convenience.

**Which providers and models are supported?**
Any OpenAI-compatible endpoint through presets (OpenAI, OpenRouter, Groq, DeepSeek, Gemini, Ollama), plus Anthropic, plus a `custom` preset for arbitrary OpenAI-compatible base URLs. Each provider is enabled by its own `*_API_KEY`; see the environment variables table above.

## Contributing

Bug reports, feature ideas, and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first: it covers setup, commit conventions, and the PR checklist. All community interactions follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Roadmap

The P0–P2 roadmap is shipped: structured generation with QA and auto-repair, multi-page sites, design systems, templates, custom presets, element inspector, multi-format exports, sharing, deployment, MCP server, CLI, GitHub Action and an eval harness. See [ROADMAP.md](ROADMAP.md) for the full plan. Release history lives in [CHANGELOG.md](CHANGELOG.md).

## Security

We take security seriously, especially because generated JavaScript is executed in the browser. Please report vulnerabilities privately, never in a public issue. See [SECURITY.md](SECURITY.md) for details.

## License

[MIT](LICENSE) © 2026 Purl AI contributors.
