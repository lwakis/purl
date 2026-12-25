# Security Policy

## Supported versions

Purl is pre-1.0. Security fixes land on the default branch and ship with the next release; the latest tagged release and the default branch are supported.

## Reporting a vulnerability

Please report security issues **privately**. Do not open a public issue for a vulnerability.

How to report:

1. Open a **GitHub Security Advisory** on the repository (the "Security" tab, then "Report a vulnerability"), or
2. Send a **private notification to the maintainers** through GitHub.

Include as much of the following as you can:

- The affected component (backend, frontend, preview iframe, rate limiting, and so on)
- Steps to reproduce
- The impact you observed
- A suggested fix, if you have one

You should receive an acknowledgment within a few days. We will keep you informed as the issue is triaged and fixed. Please give us a reasonable window to fix the issue before disclosing it publicly.

## Note on generated code execution

Purl renders LLM-generated HTML and JavaScript in the browser. We treat code-execution issues seriously, because a malicious or buggy generation could otherwise run in a user's session.

The preview iframe is sandboxed with `sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"` and **without** `allow-same-origin`. That keeps generated code in a unique, opaque origin with no access to the parent page, its cookies, or its storage. Any change that weakens this isolation is a security regression and will be rejected in review.

## Instance access and transport

By default an instance is open: anyone who can reach it can use it. Set `INSTANCE_TOKEN` to require an `Authorization: Bearer <token>` header on every `/api/*` route. Only `/health` and `/api/instance` stay public, so liveness checks and the UI's token screen keep working. The web UI prompts for the token, stores it in the browser, and sends it on every API and SSE request.

- Use a long, random token (for example `openssl rand -hex 32`); never reuse a password or an API key.
- Treat the token as a bearer secret: it authenticates a session but does **not** encrypt traffic. Anyone who holds it has full access, so serve the instance over HTTPS (a reverse proxy or platform TLS) whenever it is exposed to the internet.
- Rotating the token invalidates every stored copy — the UI re-prompts and old values stop matching.

## Threat model

| Area | Current posture |
|---|---|
| Generated code | Rendered in an iframe with `sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"`. No `allow-same-origin`, no `allow-top-navigation`, no `allow-forms`. |
| Rate limiting | In-memory sliding window: `RATE_LIMIT_PER_HOUR` (default 100 requests/hour) per client IP. Note: in-memory means limits reset on restart and apply per process. |
| Accounts | None. The app is anonymous-only and self-hosted; projects are scoped by a client-generated browser session id, which is not a security boundary. |
| Secrets | Never commit `.env` files or API keys. The repo's `.gitignore` excludes `.env`; all API keys are read from the environment only. Each provider key is scoped to that provider, and `LLM_API_KEY` is only sent to the provider selected by `LLM_PROVIDER`. |
| CORS | Restricted to the origins in `CORS_ORIGINS` (default `["http://localhost:5173","http://localhost:5174","http://127.0.0.1:5173","http://127.0.0.1:5174"]`). |
| Cache | In-memory TTL cache keyed by a SHA-256 hash of prompt + model + plan + preset. No user data is stored in cache keys. |
| LLM provider | Each provider-specific API key is passed only to that provider's endpoint over HTTPS; `LLM_API_KEY` is never forwarded to a different provider. The system prompt instructs the model not to generate malicious JavaScript. |
| URL import / token extraction | Only `http(s)` URLs are accepted. Every DNS answer and redirect hop is validated to be a public global address, the connected peer address is re-checked to mitigate DNS rebinding, redirects are capped, and response bodies are size-limited. |
| Uploads and archives | Project archive imports are size-limited; page slugs are validated and sanitized, duplicate slugs are rejected, and export/import paths are confined to the archive root (no zip slip). |
| Share links | `/share/{token}` pages are intentionally public and bypass `INSTANCE_TOKEN`; tokens are random and links can be revoked or given an expiry. Do not share pages containing secrets. |
| Deployments | Netlify and GitHub tokens are read from environment settings only, never stored in the database or returned by the API. |
| MCP / CLI | The stdio MCP server and `purl` CLI run with the local user's privileges and share the configured database; protect local access and pass tokens through environment variables. |

## Reporting expectations

- We aim to acknowledge reports within 3 business days.
- We aim to ship a fix for confirmed issues in the next release.
- We will credit reporters in the changelog unless they prefer to stay anonymous.

## Security-related configuration checklist

Before deploying Purl anywhere public:

- [ ] Set `CORS_ORIGINS` to your real frontend origin(s)
- [ ] Set `INSTANCE_TOKEN` before exposing the instance to untrusted networks
- [ ] Keep `LLM_API_KEY` and every provider-specific `*_API_KEY` in the environment, never in the repo
- [ ] Run behind HTTPS (reverse proxy or platform TLS)
- [ ] Review the rate limits (`RATE_LIMIT_PER_HOUR`) for your expected load
- [ ] Confirm the preview iframe still uses `sandbox="allow-scripts"` without `allow-same-origin`
