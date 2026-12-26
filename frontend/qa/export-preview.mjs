#!/usr/bin/env node
/**
 * Render a generated HTML page to a presentation PNG or PDF.
 *
 * Usage: node frontend/qa/export-preview.mjs <file.html> <out.png|out.pdf> [png|pdf] [fullPage]
 * Prints one JSON object to stdout.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { chromium } from 'playwright';

const [file, out, formatArg = 'png', fullPageArg = 'true'] = process.argv.slice(2);
const format = formatArg === 'deck' ? 'deck' : formatArg === 'pdf' ? 'pdf' : 'png';
const fullPage = fullPageArg !== 'false';

if (!file || !out) {
  console.log(
    JSON.stringify({
      ok: false,
      error: 'usage: export-preview.mjs <file.html> <out> [png|pdf] [fullPage]',
    }),
  );
  process.exit(0);
}

let browser;
try {
  const html = readFileSync(file, 'utf8');
  browser = await chromium.launch();
  const page = await browser.newPage({
    viewport: { width: 1440, height: 900 },
    deviceScaleFactor: 1,
  });
  await page.setContent(html, { waitUntil: 'domcontentloaded', timeout: 15000 });
  await page.evaluate(() =>
    Promise.race([
      document.fonts?.ready || Promise.resolve(),
      new Promise((resolve) => setTimeout(resolve, 1500)),
    ]),
  );
  await page.waitForTimeout(150);
  if (format === 'deck') {
    await page.pdf({
      path: out,
      width: '1440px',
      height: '900px',
      printBackground: true,
      margin: { top: '0', bottom: '0', left: '0', right: '0' },
      preferCSSPageSize: true,
    });
  } else if (format === 'pdf') {
    await page.pdf({
      path: out,
      format: 'A4',
      printBackground: true,
      margin: { top: '12mm', bottom: '12mm', left: '12mm', right: '12mm' },
    });
  } else {
    await page.screenshot({ path: out, fullPage });
  }
  const bytes = readFileSync(out).length;
  console.log(JSON.stringify({ ok: true, format, bytes }));
} catch (error) {
  console.log(JSON.stringify({ ok: false, error: String(error?.message || error).slice(0, 400) }));
} finally {
  if (browser) await browser.close().catch(() => {});
}
