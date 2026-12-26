# Purl Design System Sync — Figma plugin

A small development plugin that pulls a Purl project's design system into Figma as Variables and Paint Styles, and can also build editable page frames from the project's HTML.

## Install

1. Open Figma desktop.
2. Go to **Plugins → Development → Import plugin from manifest…**
3. Pick `figma-plugin/manifest.json`.

## Use

1. In Purl, open a project with a design system and note its project ID (the number in `/api/projects/<id>` or the project URL).
2. In Figma, run **Plugins → Development → Purl Design System Sync**.
3. Enter the Purl URL (for example `http://localhost:8000`), the project ID and, if the instance is protected, the `INSTANCE_TOKEN`.
4. Click **Load tokens** or **Load page frames**, then **Import to Figma**.

Token import creates or updates a variable collection named `Purl — <design system name>` with:

- `color/*` variables and matching `Purl/color/*` paint styles,
- `font/display` and `font/body` string variables,
- `spacing/*` and `radius/*` float variables.

Frame import (`figma-frames.json`) creates one Figma frame per project page, with a nested frame per section and editable text layers for headings, body copy and buttons. You can also paste either `figma-variables.json` or `figma-frames.json` directly (both are exported from the Design system panel and included in the handoff zip) and import without network access.

## CORS note

The plugin UI runs in an opaque-origin iframe. Purl's default `CORS_ORIGINS` includes `null` so the plugin can fetch from a local or self-hosted instance. If you run Purl behind a custom `CORS_ORIGINS`, add `null` there or use the paste-JSON path.
