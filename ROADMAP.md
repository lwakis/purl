# Roadmap

Legend: `[x]` shipped, `[ ]` planned. This roadmap reflects what is actually in the repository today, separated from what is still on the drawing board. The product spec lives in `PRODUCT.md`; Purl is open-source and self-hostable, so it has no paid gating or SaaS-only features.

## Shipped (MVP)

What's in the repo right now:

### Core generation

- [x] Text prompt to HTML generation (self-contained HTML with inline CSS and JS)
- [x] Design quality contract — explicit composition, typography, contrast, copy and responsive/a11y rules in the system prompt, page-type recipes for fresh generations, and clean-document normalisation of the model output
- [x] Streaming output over SSE (`analysis` → `design` → `plan` → `spec` → `design_system` → `code` → `qa` → `repair` → `complete`)
- [x] Sandboxed iframe preview (`sandbox="allow-scripts"`, no `allow-same-origin`)
- [x] Copy and download HTML
- [x] React export — download the finished page as a ready-to-run Vite + React project (zip)
- [x] Open in StackBlitz — post the current page to a throwaway StackBlitz project from the code toolbar (and from the command palette while the code view is active; client-side form POST, no backend call)
- [x] Iterative chat on existing designs (history + current code sent with each request)
- [x] Plan mode — a design-planning pass before code generation
- [x] Style presets — seven curated visual directions (`swiss`, `editorial`, `brutalist`, `minimal`, `warm`, `playful`, `retro`; Auto by default) via `GET /api/presets` and the `preset` request field on generate/iterate, stored per project and included in the result-cache key
- [x] Element selection — click a preview element to iterate on it directly
- [x] Reference image attachments — multimodal input (OpenAI and Anthropic wire formats; cache is skipped when images are present)
- [x] Local-first: projects and versions stored in SQLite via the backend (no accounts, no signup)
- [x] Prompt enhancement (`POST /api/enhance-prompt`; deterministic in mock mode)
- [x] Preview runtime-error reporting with a one-click fix through chat
- [x] Find-in-code in the code panel (match counter/navigation, CSS Custom Highlight API; Ctrl/Cmd+F from the keyboard or the command palette)
- [x] Command palette (Ctrl/Cmd+K) for navigation and quick actions

### Models and providers

- [x] Multi-provider LLM layer (OpenAI, OpenRouter, Groq, DeepSeek, Gemini, Ollama, Anthropic, custom OpenAI-compatible endpoint)
- [x] Model selector in the chat UI with a provider catalog (`GET /api/models`), per-request `provider:model` override, and a fallback to the configured default
- [x] Per-provider API keys (`OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `GROQ_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `CUSTOM_API_KEY`): each provider is ready only with its own key, and `provider:model` overrides use the selected provider's key. `LLM_API_KEY` stays scoped to `LLM_PROVIDER` for existing installs.
- [x] Self-hosted LLM support (Ollama is always ready; `custom` preset for any OpenAI-compatible local endpoint)
- [x] Provider connection test from the model picker (`POST /api/models/test`; mock-aware)
- [x] Optional fallback provider — one retry on network/timeout, 408, 429 or 5xx before any content is streamed (`LLM_FALLBACK_MODEL="provider:model"`)

### Projects

- [x] Project CRUD (`/api/projects`)
- [x] Project search and pagination (server-side `q` search over name/prompt; `page`/`page_size` with a total count and paging controls in the sidebar)
- [x] Version history per project (`/api/projects/{id}/versions`) with restore / download / bookmark from the chat
- [x] Automatic project autosave (no manual Save button)
- [x] Inline project rename
- [x] Version comparison from the snapshots list (side-by-side preview + line diff; restore from the compare view)
- [x] ± diff stats on version cards (against the previous snapshot)
- [x] Project duplication and branching from a version snapshot

### Platform

- [x] In-memory rate limiting (100 req/h per client IP)
- [x] In-memory TTL result cache (prompt hash, 24 h default)
- [x] Persistent result cache (memory + SQLite, survives restarts)
- [x] Mock mode: full end-to-end flow without an LLM API key
- [x] Docker Compose setup, CI workflow, test suites, pre-commit hooks
- [x] All-in-one Docker image published to GHCR (amd64 + arm64 on version tags) — `docker run ghcr.io/lwakis/purl` with no local build
- [x] Optional instance token (`INSTANCE_TOKEN`) — bearer-token gate for `/api/*` with a token screen in the UI; `/health` and `/api/instance` stay public
- [x] Extended health check (`/health`: version, database, mock mode, provider)
- [x] Bundle splitting (react/ui/markdown vendor chunks; none over the 500 kB warning threshold)
- [x] Versioned releases and changelogs (release workflow; tags `v0.1.0`–`v0.9.0` published)
- [x] Open-source documentation (README, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY)
- [x] Automated WCAG 2.1 A/AA scans (axe-core + Playwright) and keyboard/focus regression tests for the landing, workspace, command palette and mobile chat dialog
- [x] Visual regression for all six shell themes and end-to-end flows for plugins, variants, review comments and the asset library
- [x] Configurable Playwright ports so e2e can run beside existing dev servers
- [x] Self-hosted UI fonts (Inter Tight, JetBrains Mono) via Fontsource — no runtime Google Fonts dependency
- [x] Token usage display (`GET /api/usage` keyed by session; in-memory per-session token counts shown in the header — purely informational for self-hosted users who pay for their own LLM API; mock mode reports zero)

### Design platform

- [x] Design brief — structured audience/goal/tone/must-have/avoid/references stored on the project, edited from the landing prompt and the workspace Brief panel, and threaded through generation, iteration, site generation and section variants
- [x] Moodboard wiring — reference notes are merged into the brief and reference images are sent as multimodal inputs within the attachment limits
- [x] Design-critique hotspots — critique issues carry element selectors, highlight in the preview and pin comments at the real element position
- [x] Brand lock indicator in the topbar when the project design system is locked
- [x] Figma Variables import — `POST /api/projects/{id}/design-system/import` merges Figma Variables / Tokens Studio JSON and Purl `tokens.json` into the project design system
- [x] CSS and Tailwind token import — `POST /api/projects/{id}/design-system/import-css` parses shadcn/ui CSS variables and Tailwind config blocks
- [x] Moodboard palette — derive a palette from moodboard reference images and apply it to the brand kit and tokens
- [x] Review comment severity and category — editable metadata on review comments, included in fix prompts and handoff exports
- [x] Custom section library — save sections from the current page, list them with built-in templates and insert or delete them
- [x] Multi-page PDF deck — render every page section as a slide in one PDF from the preview header
- [x] Presentation mode — full-screen section-by-section preview with keyboard navigation
- [x] Accessibility overlay in the preview — highlights missing alt text, unlabeled controls, empty links/buttons and low-contrast text
- [x] Content audit — missing alt text, empty links/buttons, long headings, repeated CTA copy and Lorem ipsum placeholders
- [x] Review → fix loop — “Fix in chat” per review comment and “Fix open (N)” for all open comments; comments resolve automatically after a successful iteration
- [x] Section variants — `POST /api/sections/variants` plus a dialog to preview and apply 2–3 alternatives for one section
- [x] Section library — eight built-in section templates rendered with project tokens, listed and inserted from the visual editor panel
- [x] Content panel — extract and apply headings, paragraphs, links and buttons as structured content
- [x] Presentation export — render the current page to PNG or PDF from the preview header
- [x] Brand lock and moodboard wiring — brand-kit logo/palette in the design-system prompt, locked tokens/logo preserved, moodboard reference notes merged into the brief
- [x] Component Library and Icon & Illustration Library deterministic postprocess steps
- [x] Main UI repositioned around the design loop — Share is direct in the topbar; Deploy, Site structure, custom domains, quality gate, launch add-ons and custom plugin manifests are advanced/optional surfaces

### P0 — generation quality and control

- [x] Structured pipeline — deterministic page spec, design plan, design-system resolution, code generation and automated QA with one automatic repair pass
- [x] Automated design QA — static checks (a11y, responsive, SEO, structure, contrast) plus Playwright + axe-core browser QA, optional vision critique, scoring and a QA panel with "fix with AI"
- [x] Deterministic offline design critique — hierarchy, typography, palette, layout, responsive, CTA and polish checks with score, verdict, strengths, issues and suggested fixes in the QA panel
- [x] Design variants — generate 2–4 distinct directions from one brief, preview them side-by-side and apply the chosen one
- [x] Design review comments — pin comments on the preview, track open/resolved status, collect comments on public share links (`?review=1`) and include them in handoff exports
- [x] Project asset library — upload images, reuse them and replace the selected image in the preview, plus a moodboard tab for references with notes
- [x] Design handoff zip — HANDOFF.md, DESIGN.md, tokens, Tailwind, Figma variables, Figma frames, shadcn theme, pages, comments and assets
- [x] Figma frames export + plugin import (editable page/section frames and text layers) and focus-order (`tabindex`) editing in the inspector
- [x] Design-system contrast checker and curated font pairings
- [x] Responsive element overrides for mobile/tablet/desktop and a visual-diff slider in version comparison
- [x] Design/Launch plugin groups with Brand Kit, Typography Pairing, Palette & Contrast, Layout Grid, Motion Presets (with deterministic motion postprocess), Component Library, Icon & Illustration Library and Forms & Booking add-ons
- [x] Project favorites and tags in the sidebar, drag-and-drop section reordering in the visual editor, hover/focus state editing, image alt-text editing and logo palette extraction
- [x] Component-library editor in the design-system panel
- [x] Streaming continuation — truncated model responses are continued automatically instead of being cut off
- [x] Design system per project — tokens (colors, fonts, spacing, radii), extraction from HTML or URL, DESIGN.md / tokens.json / Tailwind / Figma variables / shadcn exports, contrast validation and a design-system panel
- [x] Section-level editing — section markers, deterministic element patching (text/styles) via the element inspector, and section regeneration
- [x] Multi-format export — HTML, React, Vue, Svelte, Astro, Tailwind and Figma/DESIGN.md bundles with JSX validation
- [x] Project archive export/import (`.zip`)
- [x] Persisted chat messages and multi-page site generation with a pages bar and page overview
- [x] Starter templates gallery (7 page types + 7 preset variants) and URL import
- [x] Custom style presets — create and delete user-defined presets from the UI or API
- [x] Share links with public `/share/{token}` pages, expiry and view counts
- [x] One-click deploy to Netlify and GitHub Pages with deployment history
- [x] Deep links (`?project=&page=&version=`) and URL sync
- [x] MCP server (stdio JSON-RPC) exposing templates, presets, generation, iteration, section regeneration, patching, QA, design-system export, URL import, share links and project reads
- [x] `purl` CLI — generate, iterate, qa, export, templates, share, deploy, enhance, models, presets
- [x] GitHub Action for design QA (`.github/actions/design-qa`) and workflow
- [x] Eval harness — 50 briefs, mock/real runs, QA scoring, competitor comparison directory, blind LLM judge and markdown report
- [x] QA depth — broken anchor links, failed fonts, performance budget (LCP/CLS/weight/requests/render-blocking) and visual-regression baselines (`QA_BASELINE_DIR`, `--baseline`, `--update-baseline`)
- [x] Browser QA and visual regression in the UI — project-scoped baselines in SQLite, current/baseline/diff screenshots, baseline approval/reset and browser check summary
- [x] Real export build verification — `verify_build` on `/api/export`, `purl export --verify-build`, `backend/evals/verify_exports.py` and a CI `export-build` job running `npm install && npm run build` for every framework export
- [x] Iteration precision — section-level semantic diff (`POST /api/diff`, `purl diff`, MCP `semantic_diff`, Compare modal Sections view) and undo/redo code history with keyboard shortcuts
- [x] Design-system contract validation — locked tokens enforced during QA and structured iterations get the same auto-repair loop as generation
- [x] Whole-site sharing (`/share/{token}/{slug}` with rewritten navigation) and all-pages deployment to Netlify and GitHub Pages
- [x] Plan/spec panel in the workspace after generation
- [x] Visual editing — inline text edits, drag/reorder sections, section locks, section transfer between versions and deterministic undo/redo
- [x] Multi-page visual editing — copy sections between pages and sync shared header/footer sections across the site
- [x] Live design system + brand kit — logo upload, palette import and one-click apply to every page; save as custom preset
- [x] Quality gate before export/deploy — configurable error/weight/LCP/CLS/request budgets, force override and deterministic QA auto-fix
- [x] Site structure editor — page order, home page, slug rename with link rewriting, redirects, generated sitemap/robots/404/favicon/OG image and site archive
- [x] Figma plugin — sync design-system tokens into Figma Variables and Paint Styles (`figma-plugin/`)
- [x] Plugin and theme system — built-in connectable plugins for SEO, structured data, local business, forms, PWA/mobile, accessibility, performance, RTL, legal/consent, conversion, e-commerce and content; installable JSON bundles; six shell themes (Darkroom, Graphite, Amber, Midnight, Daylight, Contrast)
- [x] Custom domains for shares — add a domain, verify ownership via DNS TXT and use it in public share links
- [x] First-run onboarding card and responsive mobile topbar
- [x] Custom templates from projects; deployment rollback and version preview links

## Possible (not committed)

Ideas that may or may not be worth building. Nothing here is a promise.

| Item | Notes |
|---|---|
| [ ] Community plugin registry | Plugins are installed from local JSON manifests today; a hosted registry and discovery UI remain future work |
| [ ] More shell themes | Six themes ship today; additional themes can be added as CSS-variable token sets |
| [ ] Per-link custom domains | Domains are verified per project and used for its share links; per-link domain selection is not planned yet |

## Out of scope

Deliberately not planned. Purl stays a self-hostable single-user tool.

| Item | Notes |
|---|---|
| Team workspaces | Multi-user projects and shared access — the product is personal by design |
| Queued generation | Task queue for peak load — a single self-hosted instance does not need it |
| SaaS monetization / paid tiers | No paid gating, no paywalls, no subscriptions — open-source core is the whole product |
| Usage metrics beyond token counts | No analytics, no tracking, no activation/retention/conversion instrumentation |

## How to help

Anything unchecked above is fair game. The best entry points for new contributors are the possible items, plus extending the backend unit suites, the frontend Vitest suites, the Playwright end-to-end and accessibility specs, the eval briefs, and documentation/translations. See [CONTRIBUTING.md](CONTRIBUTING.md) before starting.
