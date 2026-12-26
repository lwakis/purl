# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Presentation mode: a full-screen preview that steps through page sections with arrow keys/Space, shows the slide counter and closes with Esc; opened from the preview toolbar.
- Moodboard palette extraction: the Moodboard tab can derive a palette from reference images and apply it to the project brand kit and design-system tokens.
- Review comment severity and category: comments carry `severity` (`low`/`medium`/`high`) and `category` (`general`/`copy`/`visual`/`layout`/`accessibility`/`content`), editable in the review overlay, included in “Fix open” prompts and handoff exports, and prefilled when pinning QA issues.
- Custom section library: save any section from the current page into a project-scoped library (`/api/projects/{id}/sections`), list it alongside built-in templates and insert or delete it from the Section library dialog.
- CSS and Tailwind token import: `POST /api/projects/{id}/design-system/import-css` parses shadcn/ui CSS variables (hex, RGB, HSL and bare HSL triplets) and Tailwind config `colors`/`fontFamily`/`borderRadius`/`spacing` blocks; the Design system panel accepts `.css`, `.js` and `.mjs` files alongside JSON.
- Multi-page PDF deck export: `POST /api/export/presentation-deck` renders every project page section as a 1440×900 slide in one PDF, with a Deck button in the preview header.
- Accessibility overlay in the preview: a toggle highlights images without alt text, links/buttons without accessible names, unlabeled form fields and low-contrast text, with a summary badge.
- Content audit in the Content panel: `POST /api/content/audit` reports missing alt text, empty links/buttons, overly long headings, repeated CTA copy and Lorem ipsum placeholders.
- Design-system import now also accepts Purl `tokens.json` in addition to Figma Variables / Tokens Studio JSON.
- Design brief on the landing screen: the Brief panel opens directly from the prompt input before the first generation, onboarding mentions the brief, and the panel lists the moodboard references that will be included.
- Moodboard images as multimodal references: reference assets from the project moodboard are loaded into generation and iteration requests (within the existing 8-image / 5 MB limits) alongside their notes.
- Section variants in the visual editor: every section row has a variants action that opens the Section variants dialog without going through the element inspector.
- Design-critique hotspots: critique issues now carry element selectors, the QA panel can highlight the element in the preview and pin the comment at its real position instead of the page center.
- Brand lock indicator in the topbar when the project design system is locked.
- Figma Variables import: `POST /api/projects/{id}/design-system/import` merges a Figma Variables / Tokens Studio JSON document into the project design system, and the Design system panel has an import control.
- Design brief: a structured brief (audience, goal, tone, must-have sections, avoid, references) stored on the project and threaded through generation, iteration, site generation and section variants. The Brief panel edits it in the workspace, deterministic specs add must-have sections, and the brief is part of the result-cache key.
- Review → fix loop: every review comment has a “Fix in chat” action and the review overlay offers “Fix open (N)” to send all open comments to the chat; comments are resolved automatically after a successful iteration.
- Section variants: `POST /api/sections/variants` returns 2–3 alternative versions of one section, and the element inspector opens a Section variants dialog to preview and apply one.
- Presentation export: `POST /api/export/presentation` renders the current page to PNG or PDF through Playwright (`frontend/qa/export-preview.mjs`), with PNG/PDF buttons in the preview header.
- Content panel: `POST /api/content/extract` and `/api/content/apply` edit page copy as a structured list of headings, paragraphs, links and buttons without touching markup.
- Section library: eight built-in section templates (hero split, features grid, pricing tiers, testimonials, CTA band, FAQ, stats, footer) rendered with the project tokens, listed via `POST /api/sections/library` and inserted via `POST /api/sections/insert`; the visual editor panel opens the library with an “Add” button.
- Brand lock and moodboard wiring: brand-kit logo and palette are included in the design-system prompt block, locked tokens/logo are preserved during generation, and moodboard reference notes are merged into the brief sent to generation, iteration and variants.
- Component Library and Icon & Illustration Library plugins now apply deterministic postprocess steps (`components` injects reusable component CSS and classes; `icons` normalizes inline SVG stroke, fill and accessibility attributes).
- Design variants: `POST /api/variants` generates 2–4 distinct directions from one brief (mock mode rotates handcrafted presets, real providers get an explicit variant directive) and the Variants dialog lets you preview and apply one.
- Design review comments: project/page-scoped pins on the preview with author, open/resolved status and CRUD endpoints (`/api/projects/{id}/comments`). Share links can be opened with `?review=1` to inject a lightweight public comment widget backed by `/api/share/{token}/comments`, and the share dialog copies a review link in one click.
- Project asset library: upload images, list/delete assets and replace the selected image in the preview (`/api/projects/{id}/assets`), plus a Moodboard tab for reference images with notes (`kind=reference`, included in handoff exports).
- Design handoff export: `GET /api/projects/{id}/design-system/export?format=handoff` returns a zip with `HANDOFF.md`, `DESIGN.md`, tokens, Tailwind, Figma variables, Figma frames, shadcn theme, pages, comments and assets.
- Figma frames export (`format=figma-frames`): a `figma-frames.json` document with one frame per page, nested section frames and editable text layers; the Figma plugin can import it directly into editable frames.
- Focus-order editing in the element inspector (`tabindex` attribute) alongside alt-text editing.
- QA design-critique issues can be pinned as review comments directly from the QA panel, linking critique findings to preview pins.
- Design-system contrast checker, curated font pairings, logo palette extraction (dominant colors mapped to background/text/primary/accent) and a component-library editor in the design-system panel.
- Responsive element overrides: the inspector can patch mobile/tablet/desktop styles via `responsive` media-query rules, plus hover/focus pseudo-class rules (`states`), width/max-width/gap/border/shadow/opacity fields and image alt-text editing.
- Project organization: favorite toggle and comma-separated tags in the projects sidebar, backed by `tags`/`favorite` fields on projects.
- Drag-and-drop section reordering in the visual editor panel (alongside the existing preview drag-and-drop and keyboard move buttons).
- Motion Presets plugin now applies a deterministic `motion` postprocess (subtle section entrance, hover transitions and a reduced-motion override) and the design catalog adds Component Library and Icon & Illustration Library plugins.
- Visual diff mode in the version comparison modal (opacity slider over two sandboxed previews).
- Design/Launch plugin groups plus new design add-ons: Brand Kit, Typography Pairing, Palette & Contrast, Layout Grid, Motion Presets and Forms & Booking.
- Publish menu in the topbar grouping Share, Deploy and Site structure; QA panel filter for Design vs Technical checks.
- Configurable Playwright ports (`PURL_E2E_BACKEND_PORT`, `PURL_E2E_FRONTEND_PORT`) and e2e coverage for variants, review comments and the asset library.
- Deterministic offline design critique in QA (`design_critique_service.py`): hierarchy, typography, palette, layout, responsive rules, CTA and polish checks produce a score, verdict, strengths, concrete issues and suggested fixes in `report.design`, `checks.design`, the QA prompt block and the QA panel — no extra LLM call required.
- Playwright visual regression for all six shell themes (`frontend/e2e/themes.spec.ts` + snapshots) and an end-to-end plugins flow covering theme switching, connecting the SEO plugin and applying it to the project (`frontend/e2e/plugins.spec.ts`).
- Self-hosted fonts via Fontsource (`@fontsource-variable/inter-tight`, `@fontsource/jetbrains-mono`), removing the runtime Google Fonts dependency and making visual tests deterministic offline.
- Structured generation pipeline: page spec, design plan, design-system resolution, automated QA and one automatic repair pass.
- Automated design QA (static checks + Playwright/axe-core browser QA, optional vision critique) with a QA panel and "fix with AI".
- Automatic continuation for truncated model responses.
- Per-project design systems with token extraction from HTML/URL, DESIGN.md/tokens/Tailwind/Figma/shadcn exports and a design-system panel.
- Element inspector with deterministic text/style patching and section regeneration.
- Multi-format export (HTML, React, Vue, Svelte, Astro, Tailwind, Figma/DESIGN.md) and project archive import/export.
- Multi-page site generation, pages bar, page overview, persisted chat messages and deep links.
- Starter templates gallery, URL import and custom style presets (create/delete).
- Share links with public pages, expiry and view counts; Netlify and GitHub Pages deployment.
- MCP stdio server, `purl` CLI, GitHub Action for design QA and an eval harness with 50 briefs.
- New frontend UI: templates gallery, QA panel, design-system panel, share/deploy dialogs, pages bar, element inspector, code editor with version save and export menu, command palette entries for the new actions.
- QA depth: broken anchor links, failed fonts, performance budget (LCP/CLS/weight/requests/render-blocking) and visual-regression baselines (`QA_BASELINE_DIR`, `--baseline`, `--update-baseline`).
- Real export build verification: `verify_build` on `/api/export`, `purl export --verify-build`, `backend/evals/verify_exports.py` and a CI `export-build` job that runs `npm install && npm run build` for React/Vue/Svelte/Astro/Tailwind.
- Iteration precision: section-level semantic diff (`POST /api/diff`, `purl diff`, MCP `semantic_diff`, Compare modal Sections view) and undo/redo code history with keyboard shortcuts.
- Design-system contract validation: locked tokens are enforced during QA and structured iterations get the same auto-repair loop as generation.
- Whole-site sharing (`/share/{token}/{slug}` with rewritten navigation) and all-pages deployment to Netlify (zip) and GitHub Pages (atomic Git Data API commit).
- Plan/spec panel in the workspace after generation.
- Visual editing in the preview: inline text edits, drag/reorder sections, section locks, section transfer between versions and deterministic undo/redo.
- Live design-system panel with brand kit (logo upload, palette import) and one-click apply to every page; save a project's design system as a custom preset.
- Quality gate before export/deploy with configurable error, weight, LCP, CLS and request budgets, force override and deterministic QA auto-fix.
- Site structure editor: page order, home page, slug rename with automatic link rewriting, redirects, generated `sitemap.xml`, `robots.txt`, `404.html`, favicon and OG image, plus site archive download.
- Save projects as custom templates; delete custom templates from the gallery.
- Deployment rollback for Netlify and GitHub Pages, and public preview links for saved versions.
- Browser QA and visual regression in the QA panel: project-scoped baselines stored in SQLite, current/baseline/diff screenshots, baseline approval/reset, browser check summary and performance metrics (`/api/projects/{id}/qa/browser`, `/api/projects/{id}/qa/baselines`).
- Multi-page visual editing: copy a section to another page and sync a shared header/footer to every page (`/api/projects/{id}/pages/transfer-section`, `/api/projects/{id}/pages/sync-section`).
- Built-in plugin catalog with connect/disconnect toggles: SEO & Social, Structured Data, Local Business, Netlify Forms, PWA & Mobile, Accessibility Pro, Performance, RTL & Localization, Legal & Consent, Conversion & CTA, E-commerce Kit and Content Studio. Plugins add prompt guidance, presets/templates, head/body snippets and deterministic HTML post-processing, and can be applied to an existing project (`/api/plugins`, `/api/projects/{id}/plugins/apply`). Structured Data adds WebPage/Article/Product/FAQPage JSON-LD; Local Business adds LocalBusiness JSON-LD and cafe/service templates; Netlify Forms makes forms submittable on Netlify and adds contact/booking templates; PWA & Mobile injects manifest/theme-color/mobile meta tags, and generated site files now include `manifest.webmanifest` plus 192/512/apple-touch icons; Legal & Consent ships privacy/terms templates; Content Studio adds an FAQ template; Conversion & CTA adds a waitlist template.
- Installable custom plugin bundles: JSON manifests add presets, templates, prompt guidance and head/body snippets, with install/uninstall endpoints and a Plugins & themes dialog.
- Six shell themes (Darkroom, Graphite, Amber, Midnight, Daylight, Contrast) with CSS-variable tokens, persisted in the UI store and available from the command palette and plugins dialog.
- Custom domains for share links: add a domain, verify ownership via a `_purl.<domain>` TXT record, and use the verified domain in public share URLs (`/api/projects/{id}/domains`).
- Figma plugin (`figma-plugin/`) that syncs Purl design-system tokens into Figma Variables and Paint Styles.
- First-run onboarding card and a responsive mobile topbar.
- Mock mode now follows the resolved design-system tokens, emits `data-purl-section` markers and aligns preset font tokens with the handcrafted preset pages.

### Changed

- Quality gate controls were removed from the QA panel and the code export menu; QA now focuses on design critique, browser checks, visual regression and auto-fix.
- Custom domains were removed from the Share dialog; share links and review links remain.
- Launch add-ons and the custom plugin manifest editor are collapsed behind advanced sections in the Plugins dialog.
- Token usage is no longer shown in the header.
- Purl is positioned as a design platform: the topbar now exposes Share directly, while Deploy and Site structure are removed from the main UI (the dialogs remain available in the codebase for advanced/self-hosted use). The pages bar no longer links to the site structure editor.
- The command palette no longer offers Deploy, and StackBlitz only appears while the code view is active.
- Quality gate, custom domains, launch add-ons and the custom plugin manifest editor are labelled as advanced/optional surfaces so the core design loop stays primary.
- Built-in plugins are grouped into Design add-ons and Launch add-ons; the catalog now includes Brand Kit, Typography Pairing, Palette & Contrast, Layout Grid, Motion Presets and Forms & Booking.
- The QA panel can filter between Design and Technical checks while keeping all sections visible by default.

### Removed

- Netlify Forms is no longer a built-in plugin; it remains available as a custom manifest using the `netlifyforms` postprocess.

### Fixed

- Presentation export (PNG/PDF/deck) waits for `DOMContentLoaded` instead of `load`, so an unreachable external font stylesheet cannot hang the renderer.
- Primary buttons meet WCAG AA contrast in the dark and amber themes (`primary-600` darkened, hover uses `primary-700`), fixing the landing and command-palette axe scans.
- Playwright config uses 4 workers and a 90s timeout so Vite's cold start no longer trips the first navigation.
- Autosave now persists the design system, QA report and site plan, keeps the home page as the project's current code when editing other pages, and avoids redundant save loops.
- API client handles empty/204 responses on delete operations; project/page deletion cleans up share links and deployments.
- Export escaping for JSX text/attributes, custom CSS properties, Vue/Svelte/Astro templates and Tailwind config; section replacement preserves `data-purl-section` markers and unwraps nested documents.
- Structured pipeline no longer duplicates plan events; deploy validation rejects invalid site ids/repos and quotes branch paths; CLI/MCP payload guards added.

### Security

- Frontend dependencies updated to clear `npm audit` findings (Vite dev-server RCE, parse5 DoS, semver ReDoS and postcss-selector-parser complexity); `npm audit` now reports 0 vulnerabilities.
- URL import and design-system extraction validate every redirect hop and the connected peer address (SSRF and DNS-rebinding protection) and cap response bodies.
- Project archive import/export sanitizes page slugs and prevents path traversal; duplicate slugs return 409.
- MCP share-link creation resolves page slugs and validates content and expiry.

## [0.10.0] - 2026-12-12

### Added

- Open in StackBlitz: the code toolbar and the command palette can post the current page to a throwaway StackBlitz project in a new tab. The page travels as a client-side form POST (no backend call, no SDK), and the `javascript` template renders the self-contained HTML immediately.
- Automated WCAG 2.1 A/AA scans with `@axe-core/playwright` for the landing, workspace preview and code view, command palette, model and preset pickers, and the mobile workspace, plus Playwright keyboard tests for the palette, preset chips and the mobile chat dialog.

### Changed

- Generation quality: the system prompt now states a concrete design bar — deliberate composition and typography, a restrained palette with AA contrast, specific domain copy instead of lorem ipsum, and responsive/accessibility self-checks — and steers away from the default "centered hero + two buttons + three cards" template. It also asks for a committed layout archetype, a type pairing from a set of proven options, and CSS custom-property tokens. Iterations preserve the existing design system, language and copy and change only what the request asks for, and prompt enhancement asks for the same specificity.
- Page-type recipes: fresh generations detect landing, dashboard, auth, pricing, ecommerce or editorial pages and append a proven information architecture (sections, must-haves and pitfalls) before the optional style direction. Iterations keep the architecture of the existing page.
- Generated output is normalised to a clean document: model prose or a markdown plan before `<!DOCTYPE html>`, code fences and remarks after `</html>` are stripped, a missing doctype is added, and the live preview no longer renders preamble text above the page.

### Fixed

- Accessibility: the mobile chat overlay now exposes dialog semantics only while it is open, moves focus into the dialog, traps Tab, closes on Escape and returns focus to its trigger. The command palette restores focus to its trigger on close.
- Accessibility: the preview/code switcher is a labeled toggle group, language and model buttons include their visible text in the accessible name, and the scrollable code and project lists are keyboard reachable.
- Contrast: muted `surface-500` text is lighter (`#948E83`) and the mock page's primary CTA is darker (`#4f46e5`), so captions and buttons clear the 4.5:1 AA threshold on the darkroom surfaces.

## [0.9.0] - 2026-12-04

### Added

- Handcrafted mock pages for all seven presets: mock mode now serves a complete Morrow Coffee Roasters landing page per preset, with English and Russian copy and a distinct layout, palette and typography for each direction. Every page is self-contained and works offline without an LLM call; Auto and unknown presets keep the generic mock.
- Curated style presets: seven visual directions — `swiss`, `editorial`, `brutalist`, `minimal`, `warm`, `playful` and `retro` — append a visual-direction fragment to the fixed system prompt without replacing the base generation contract; `preset=null` is Auto (no fragment). `GET /api/presets` returns localized `id`, `name` and `description` plus a 3-color `swatch` per preset, while the internal prompt fragment stays private. `preset` is accepted by `POST /api/generate` and `POST /api/iterate`, is part of the result-cache key, and is stored on projects (`preset` on project JSON/create/update). The landing prompt input gains preset chips and the workspace chat a compact picker; selection applies per generation/iteration.

### Changed

- Per-provider API keys: `OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `GROQ_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY` and `CUSTOM_API_KEY` enable their own provider in the model picker, and a `provider:model` override uses the selected provider's key. `LLM_API_KEY` remains the key for `LLM_PROVIDER` and is never forwarded to a different provider; existing single-key installs keep working. A fallback to another provider also needs that provider's key or an explicit `LLM_FALLBACK_API_KEY`.
- `custom:<model>` model-picker overrides now resolve against `LLM_BASE_URL` and `CUSTOM_API_KEY` (or the configured custom provider's key) instead of silently falling back to the default provider.

### Fixed

- The model picker no longer marks every provider ready when only `LLM_API_KEY` is set, and selecting a different provider can no longer send the configured provider's key to it.
- Playwright now forces every provider key empty and starts the backend on a fresh temporary database per run, so the e2e suite always runs in mock mode and can never reuse cached real-provider output.

### Security

- Updated `certifi` to 2026.10.23, and the transitive frontend dev dependencies `undici` to 8.12.3 and `zod` to 4.6.7, closing Dependabot critical/high advisories (GHSA-6q48-6c7w-9gw2, GHSA-xjj6-f33q-929c, GHSA-mrhx-c7xc-m3w5).
- Added an npm override pinning `postcss-selector-parser` to 6.1.5 under the build-time `@tailwindcss/typography` plugin, closing the remaining moderate PostCSS advisory (GHSA-rj75-hqrm-r3gf).
- Updated the transitive frontend dev dependencies `cross-spawn` to 7.1.2, `minimatch` to 11.0.10 and `brace-expansion` to 5.1.2, closing a critical command-injection advisory (GHSA-ghv9-86vm-4v8m, GHSA-m6qr-m48x-3xhh) and moderate denial-of-service advisories (GHSA-g3hv-75wg-m249, GHSA-c859-jr93-m5j4).
- Updated `dnspython` to 2.9.2 (transitive via `email-validator`) to close CVE-2026-128089, with a `uv` constraint keeping the security floor for future lock refreshes.

## [0.8.0] - 2026-10-21

### Added

- Instance token: `INSTANCE_TOKEN` requires `Authorization: Bearer <token>` on every `/api/*` route (constant-time compare), while `GET /health` and the new public `GET /api/instance` bootstrap (`{auth_required, authenticated, version}`) stay open. The web UI shows a Darkroom token screen, stores the token in the browser and sends it with every API and SSE request; any 401 locks the workspace again.
- Fallback provider: `LLM_FALLBACK_MODEL="provider:model"` (with `LLM_FALLBACK_API_KEY` and `LLM_FALLBACK_BASE_URL`) retries once with a secondary endpoint when the primary fails before any content is streamed — network/timeout errors and HTTP 408, 429, 500, 502, 503 or 504. Auth errors, other 4xx and mid-stream failures surface unchanged, and the fallback is skipped when it resolves to the same endpoint. It applies to generate, iterate, prompt enhancement and React export.
- Single all-in-one Docker image: `ghcr.io/lwakis/purl` builds the SPA and serves it from FastAPI on port 8000 with SQLite in `/app/data`, so `docker run` needs no local build. A `Docker` workflow publishes `linux/amd64` + `linux/arm64` images on `v*` tags (semver and `latest`).

### Changed

- `docker-compose.yml` now runs the single `purl` service (published image or a local build from the same Dockerfile); the documented quick start uses the GHCR image on port 8000.

### Removed

- The split `backend/Dockerfile` / `frontend/Dockerfile` images and the frontend nginx config, replaced by the all-in-one image.

## [0.7.0] - 2026-10-21

### Changed

- React export now ships a runnable project: `POST /api/export-react` returns an `application/zip` attachment with a ready-to-run Vite + React project — `package.json`, `index.html`, `vite.config.js`, `src/main.jsx`, `src/App.jsx`, `README.md` and `.gitignore` — instead of JSON with a single component, and the code-panel button downloads `<project>.zip`. Archives are byte-for-byte deterministic, the source page `<title>` is carried into `index.html`, and mock mode embeds the page verbatim so the project builds without a provider.

## [0.6.0] - 2026-10-19

### Added

- React export: `POST /api/export-react` converts the current page into a single `.jsx` component — CSS embedded as a template literal, scripts as hooks — and the code-panel button downloads it as `<project>.jsx` (mock mode returns a deterministic wrapper).

### Removed

- The `theme`/`style` generation parameters: styling is now driven entirely by the prompt — the frontend sends neither, the backend no longer injects theme/style instructions into the system prompt, and projects no longer store them.
- The unused `/api/templates` endpoint, the `PromptTemplate` table/model and the `TemplateResponse` schema (the frontend never called the endpoint).

## [0.5.0] - 2026-10-19

### Added

- Command palette: `Ctrl`/`Cmd`+`K` opens a keyboard-driven palette — switch between preview and code, find in code, copy or download the HTML, switch the language, open the projects sidebar, or cancel a running generation.
- Project duplication and branching: `POST /api/projects/{id}/duplicate` copies a project with its full version history; `POST /api/projects/{id}/versions/{version_id}/branch` starts a new project from any snapshot.
- Provider connection test: `POST /api/models/test` probes the resolved provider (mock-aware); the model picker gains a "Test connection" action.
- Extended `GET /health`: reports `version`, `database`, `mock_mode` and the resolved `provider` (still backwards compatible).
- Compare-flow polish: restore a snapshot straight from the comparison view; version cards show `+added / −removed` stats against the previous snapshot.
- Quick find: `Ctrl`/`Cmd`+`F` opens find-in-code from the keyboard.

### Changed

- Bundle splitting: vendor code ships in cacheable chunks (`vendor-react`, `vendor-ui`, `vendor-markdown`); no chunk exceeds the 500 kB warning threshold anymore (largest ≈ 211 kB).

## [0.4.0] - 2026-10-18

### Added

- Persistent result cache: generated pages are cached in memory and SQLite, so results survive backend restarts; database failures degrade to memory-only.
- Prompt enhancement: `POST /api/enhance-prompt` rewrites a short brief into a richer, concrete spec before generating (deterministic in mock mode); the hero input gains an "Improve prompt" action.
- Find in code: a search bar in the code panel with a match counter, Enter/Shift+Enter navigation, Escape to close, and CSS Custom Highlight API highlighting with a graceful fallback.
- Version comparison: compare any two snapshots — or a snapshot against the current code — from the snapshots list, with side-by-side sandboxed previews and a line diff with added/removed stats.
- Preview error reporting: uncaught runtime errors in the sandboxed preview surface a banner with a one-click fix that starts a normal chat iteration.

## [0.3.0] - 2026-08-20

### Added

- Model picker: a `GET /api/models` endpoint returns the provider catalog; the frontend lets you choose a model (or reset to auto).
- Plan mode: ask for a plan before code (`plan: true` on generate/iterate).
- Image attachments: up to 8 images / 5 MB each, sent to the LLM as multimodal content.
- Element selection: click an element in the preview iframe to iterate on it directly (`selected_element`).
- Simplified top bar: the omnibox and settings/help placeholders were removed.

### Changed

- Rate limiting is now a single per-IP limit (`RATE_LIMIT_PER_HOUR`) instead of two tiers keyed by browser session id (`RATE_LIMIT_ANON` / `RATE_LIMIT_SESSION`).

## [0.2.0] - 2026-08-10

### Changed

- Projects are now saved automatically as you work (debounced, like chats in AI assistants); the manual Save button and the Save dialog were removed.
- Fixed the gray row background in the code panel: the syntax-highlighter override no longer paints every code line gray.
- `POST /api/projects/{id}/versions` now accepts `code` and `message` in the JSON body instead of URL query parameters (generated HTML can exceed URL length limits).
- Split `llm_service.py` into orchestration, mock-mode HTML generation, and provider wire protocols; a single shared `httpx.AsyncClient` is reused across requests instead of one per request.
- Prompt templates are cached in memory (TTL 24 h) instead of being re-read from the database on every request.

### Removed

- User accounts, email registration/login, and JWT authentication (the `/api/auth` endpoints and users table) were removed: Purl is now a fully anonymous, self-hostable tool. Projects are scoped per browser via a client-generated session id.

## [0.1.0] - 2026-08-06

### Added

- Prompt-to-HTML design generation with SSE streaming (`analysis` → `design` → `code` → `complete`)
- Sandboxed iframe preview (`sandbox="allow-scripts"`, no `allow-same-origin`)
- Iterative chat on existing designs with history and current code
- Multi-provider LLM client: OpenAI-compatible presets (OpenAI, OpenRouter, Groq, DeepSeek, Gemini, Ollama) + Anthropic, streaming, with mock fallback
- Projects with CRUD and version history
- Starter template gallery (8 templates, auto-seeded on first access)
- In-memory rate limiting (100 req/h without a browser session id, 500 req/h with one)
- In-memory TTL result cache keyed by prompt hash
- Mock mode: the backend runs end to end without an LLM API key
- Docker Compose setup for one-command startup
- CI workflow (lint, tests, coverage upload)
- Test suites for backend (pytest + pytest-asyncio) and frontend (vitest)
- Pre-commit hooks (ruff, formatting, YAML/JSON checks, large-file guard)
- Open-source documentation: README, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, ROADMAP, CHANGELOG

### Changed

- Project renamed from Stitch to Purl.

### Security

- Generated code is isolated in a sandboxed iframe without same-origin access.
- Secrets are excluded from version control (`.env` is gitignored).
- See [SECURITY.md](SECURITY.md) for the full threat model and reporting process.