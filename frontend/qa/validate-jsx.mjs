#!/usr/bin/env node
/**
 * Syntax-check a JSX/TSX file with sucrase + `node --check`.
 *
 * Usage: node frontend/qa/validate-jsx.mjs <file.jsx>
 * Prints {"ok": true} or {"ok": false, "error": "..."} and exits 0.
 */
import { readFileSync, writeFileSync, unlinkSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const file = process.argv[2];
if (!file) {
  console.log(JSON.stringify({ ok: false, error: 'missing file argument' }));
  process.exit(0);
}

try {
  const { transform } = require('sucrase');
  const source = readFileSync(file, 'utf8');
  const isTs = /\.tsx?$/.test(file);
  const result = transform(source, {
    transforms: ['jsx', 'imports', ...(isTs ? ['typescript'] : [])],
    jsxRuntime: 'classic',
    production: true,
  });
  const temp = join(tmpdir(), `purl-jsx-check-${process.pid}-${Date.now()}.mjs`);
  writeFileSync(temp, result.code, 'utf8');
  try {
    const check = spawnSync(process.execPath, ['--check', temp], { encoding: 'utf8' });
    if (check.status === 0) {
      console.log(JSON.stringify({ ok: true }));
    } else {
      console.log(
        JSON.stringify({ ok: false, error: (check.stderr || 'syntax error').slice(0, 400) }),
      );
    }
  } finally {
    try {
      unlinkSync(temp);
    } catch {
      /* ignore */
    }
  }
} catch (err) {
  console.log(JSON.stringify({ ok: false, error: String(err).slice(0, 400) }));
}
