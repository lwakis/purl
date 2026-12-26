import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

import { defineConfig, devices } from '@playwright/test';

// E2E smoke tests for the core user flow.
//
// Starts both servers automatically:
//   - backend: FastAPI on :8000 in MOCK mode (every provider key is forced
//     empty, so no external LLM calls — deterministic, works without credentials)
//   - frontend: Vite dev server on :5173 (proxies /api → :8000)
//
// Run locally with `npm run test:e2e`. In CI, Playwright installs its own
// Chromium via `npx playwright install --with-deps chromium`.

// A fresh database per run keeps the result cache and projects isolated, so a
// cached real-provider page from an earlier run can never leak into mock tests.
const e2eDatabaseUrl = `sqlite+aiosqlite:///${path.join(
  fs.mkdtempSync(path.join(os.tmpdir(), 'purl-e2e-')),
  'purl.db',
)}`;

// Allow running the suite beside a developer's own dev servers by overriding
// the ports (for example PURL_E2E_BACKEND_PORT=8001 PURL_E2E_FRONTEND_PORT=5174).
const backendPort = process.env.PURL_E2E_BACKEND_PORT ?? '8000';
const frontendPort = process.env.PURL_E2E_FRONTEND_PORT ?? '5173';

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  // Vite's dev server compiles on demand; too many parallel workers can starve
  // the first navigation and trip the page-load timeout.
  workers: process.env.CI ? 1 : 4,
  reporter: [['list'], ['html', { open: 'never' }]],
  timeout: 90_000,
  expect: { timeout: 15_000 },

  use: {
    baseURL: `http://localhost:${frontendPort}`,
    trace: 'on-first-retry',
    // Keep entrance animations from skewing contrast measurements mid-fade.
    reducedMotion: 'reduce',
  },

  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],

  webServer: [
    {
      // Mock mode: every provider key is forced empty so no real LLM call can
      // escape, even when backend/.env defines provider-specific keys.
      command: `uv run --no-sync uvicorn app.main:app --port ${backendPort}`,
      cwd: '../backend',
      url: `http://localhost:${backendPort}/health`,
      // Never reuse a dev backend: it may have real provider keys configured.
      reuseExistingServer: false,
      timeout: 60_000,
      env: {
        DATABASE_URL: e2eDatabaseUrl,
        LLM_API_KEY: '',
        OPENAI_API_KEY: '',
        OPENROUTER_API_KEY: '',
        GROQ_API_KEY: '',
        DEEPSEEK_API_KEY: '',
        GEMINI_API_KEY: '',
        ANTHROPIC_API_KEY: '',
        CUSTOM_API_KEY: '',
        LLM_FALLBACK_API_KEY: '',
      },
    },
    {
      command: 'npm run dev',
      url: `http://localhost:${frontendPort}`,
      reuseExistingServer: !process.env.CI,
      timeout: 60_000,
      env: {
        PURL_E2E_BACKEND_PORT: backendPort,
        PURL_E2E_FRONTEND_PORT: frontendPort,
      },
    },
  ],
});
