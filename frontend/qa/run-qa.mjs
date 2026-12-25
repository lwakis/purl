#!/usr/bin/env node
/**
 * Browser QA for a generated HTML page.
 *
 * Usage: node frontend/qa/run-qa.mjs <file.html> [--screenshots]
 *        [--baseline <dir>] [--update-baseline]
 *
 * Renders the page in headless Chromium at five viewports, runs axe-core
 * (WCAG 2.0/2.1/2.2 A/AA), checks horizontal overflow, broken images, broken
 * anchor links, failed fonts, tap target sizes, heading order, runtime errors
 * and a lightweight performance budget (LCP, CLS, weight, requests, blocking
 * resources). With --baseline it also compares desktop/mobile screenshots
 * against stored PNG baselines (visual regression). Prints one JSON object to
 * stdout. Screenshots (base64 PNG) are included only with --screenshots.
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { chromium } from 'playwright';

const require = createRequire(import.meta.url);
const axeSource = readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');

const argv = process.argv.slice(2);
let file = '';
let withScreenshots = false;
let baselineDir = '';
let updateBaseline = false;
for (let i = 0; i < argv.length; i += 1) {
  const arg = argv[i];
  if (arg === '--screenshots') withScreenshots = true;
  else if (arg === '--update-baseline') updateBaseline = true;
  else if (arg === '--baseline') {
    baselineDir = argv[i + 1] || '';
    i += 1;
  } else if (!arg.startsWith('--') && !file) file = arg;
}

if (!file) {
  console.log(JSON.stringify({ ok: false, error: 'missing html file argument' }));
  process.exit(0);
}

const VIEWPORTS = [320, 375, 768, 1024, 1440];
const VISUAL_VIEWPORTS = [
  ['desktop', 1280, 900],
  ['mobile', 375, 812],
];
const VISUAL_THRESHOLD = 0.001;
const html = readFileSync(file, 'utf8');

function selectorFor(el) {
  if (!el || el.nodeType !== 1) return '';
  if (el.id) return `${el.tagName.toLowerCase()}#${el.id}`;
  const classes = Array.from(el.classList || []).slice(0, 2);
  if (classes.length) return `${el.tagName.toLowerCase()}.${classes.join('.')}`;
  return el.tagName.toLowerCase();
}

async function inspectViewport(browser, width, html) {
  const context = await browser.newContext({
    viewport: { width, height: 900 },
    deviceScaleFactor: 1,
  });
  const page = await context.newPage();
  const consoleErrors = [];
  const pageErrors = [];
  const failedRequests = [];
  page.on('console', (msg) => {
    if (msg.type() === 'error') consoleErrors.push(msg.text().slice(0, 300));
  });
  page.on('pageerror', (err) => pageErrors.push(String(err).slice(0, 300)));
  page.on('requestfailed', (req) => {
    failedRequests.push({
      url: req.url().slice(0, 200),
      error: req.failure()?.errorText || '',
      resourceType: req.resourceType(),
    });
  });

  await page.addInitScript(() => {
    window.__purlPerf = { lcp: 0, cls: 0 };
    try {
      new PerformanceObserver((list) => {
        for (const entry of list.getEntries()) {
          if (entry.startTime > window.__purlPerf.lcp) {
            window.__purlPerf.lcp = entry.startTime;
          }
        }
      }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver((list) => {
        for (const entry of list.getEntries()) {
          if (!entry.hadRecentInput) window.__purlPerf.cls += entry.value;
        }
      }).observe({ type: 'layout-shift', buffered: true });
    } catch {
      /* PerformanceObserver types are optional in older engines. */
    }
  });

  await page.setContent(html, { waitUntil: 'load', timeout: 15000 });
  await page.evaluate(() =>
    Promise.race([
      document.fonts?.ready || Promise.resolve(),
      new Promise((resolve) => setTimeout(resolve, 1500)),
    ]),
  );
  await page.waitForTimeout(150);

  const layout = await page.evaluate((viewportWidth) => {
    const doc = document.documentElement;
    const overflow = doc.scrollWidth > viewportWidth + 1;
    const offenders = [];
    if (overflow) {
      for (const el of Array.from(document.querySelectorAll('body *'))) {
        const rect = el.getBoundingClientRect();
        if (rect.width > 0 && rect.right > viewportWidth + 1) {
          offenders.push({
            selector: el.id
              ? `${el.tagName.toLowerCase()}#${el.id}`
              : el.tagName.toLowerCase() +
                (el.classList.length ? '.' + Array.from(el.classList).slice(0, 2).join('.') : ''),
            right: Math.round(rect.right),
            width: Math.round(rect.width),
          });
          if (offenders.length >= 5) break;
        }
      }
    }
    const brokenImages = Array.from(document.querySelectorAll('img'))
      .filter((img) => img.complete && img.naturalWidth === 0)
      .map((img) => ({
        src: (img.getAttribute('src') || '').slice(0, 160),
        alt: img.getAttribute('alt') || '',
      }));
    const imagesWithoutAlt = Array.from(document.querySelectorAll('img'))
      .filter((img) => !img.hasAttribute('alt'))
      .map((img) => (img.getAttribute('src') || '').slice(0, 120));
    const headings = Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6')).map((h) => ({
      level: Number(h.tagName[1]),
      text: (h.textContent || '').trim().slice(0, 80),
    }));
    const smallTargets = [];
    if (viewportWidth <= 480) {
      const interactive = document.querySelectorAll(
        'a[href], button, input, select, textarea, [role="button"]',
      );
      for (const el of Array.from(interactive)) {
        const rect = el.getBoundingClientRect();
        const style = window.getComputedStyle(el);
        if (
          rect.width === 0 ||
          rect.height === 0 ||
          style.visibility === 'hidden' ||
          style.display === 'none'
        )
          continue;
        if (rect.width < 44 || rect.height < 44) {
          smallTargets.push({
            selector: el.id
              ? `${el.tagName.toLowerCase()}#${el.id}`
              : el.tagName.toLowerCase() +
                (el.classList.length ? '.' + Array.from(el.classList).slice(0, 2).join('.') : ''),
            width: Math.round(rect.width),
            height: Math.round(rect.height),
            text: (el.textContent || '').trim().slice(0, 40),
          });
          if (smallTargets.length >= 8) break;
        }
      }
    }
    const unlabeledControls = Array.from(document.querySelectorAll('input, select, textarea'))
      .filter((el) => {
        if (el.type === 'hidden' || el.type === 'submit' || el.type === 'button') return false;
        if (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby')) return false;
        if (el.id && document.querySelector(`label[for="${CSS.escape(el.id)}"]`)) return false;
        if (el.closest('label')) return false;
        return true;
      })
      .map((el) => el.tagName.toLowerCase() + (el.id ? `#${el.id}` : ''));

    const brokenLinks = [];
    for (const anchor of Array.from(document.querySelectorAll('a[href]'))) {
      const href = (anchor.getAttribute('href') || '').trim();
      if (!href) {
        brokenLinks.push({ href: '', text: (anchor.textContent || '').trim().slice(0, 60) });
        continue;
      }
      if (href.startsWith('#') && href.length > 1) {
        const id = decodeURIComponent(href.slice(1));
        if (!document.getElementById(id)) {
          brokenLinks.push({
            href: href.slice(0, 120),
            text: (anchor.textContent || '').trim().slice(0, 60),
          });
        }
      }
      if (brokenLinks.length >= 10) break;
    }

    const nav = performance.getEntriesByType('navigation')[0];
    const resources = performance.getEntriesByType('resource');
    const transferBytes = resources.reduce(
      (sum, entry) => sum + (entry.transferSize || entry.encodedBodySize || 0),
      0,
    );
    const renderBlocking = Array.from(
      document.querySelectorAll('head script[src], head link[rel="stylesheet"]'),
    ).filter((el) => {
      if (el.tagName.toLowerCase() === 'link') return true;
      return !el.hasAttribute('async') && !el.hasAttribute('defer');
    }).length;
    const externalRequests = resources.filter((entry) => {
      if (entry.name.startsWith('data:') || entry.name.startsWith('blob:')) return false;
      try {
        return new URL(entry.name).origin !== window.location.origin;
      } catch {
        return false;
      }
    }).length;
    const perf = window.__purlPerf || { lcp: 0, cls: 0 };
    const performanceReport = {
      domContentLoadedMs: Math.round(nav?.domContentLoadedEventEnd || 0),
      loadMs: Math.round(nav?.loadEventEnd || 0),
      lcpMs: Math.round(perf.lcp || 0),
      cls: Number((perf.cls || 0).toFixed(4)),
      requests: resources.length,
      transferBytes: Math.round(transferBytes),
      domNodes: document.querySelectorAll('*').length,
      renderBlocking,
      externalRequests,
    };

    return {
      overflow,
      offenders,
      brokenImages,
      imagesWithoutAlt,
      brokenLinks,
      headings,
      smallTargets,
      unlabeledControls,
      performance: performanceReport,
      title: document.title,
      lang: document.documentElement.lang || '',
      hasViewportMeta: Boolean(document.querySelector('meta[name="viewport"]')),
      hasDoctype: /<!doctype html/i.test(document.documentElement.outerHTML.slice(0, 200)),
    };
  }, width);

  let axeViolations = [];
  try {
    await page.addScriptTag({ content: axeSource });
    const results = await page.evaluate(async () => {
      return await window.axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] },
        resultTypes: ['violations'],
      });
    });
    axeViolations = results.violations.map((violation) => ({
      id: violation.id,
      impact: violation.impact || 'moderate',
      help: violation.help,
      nodes: violation.nodes.slice(0, 5).map((node) => ({
        target: node.target,
        summary: (node.failureSummary || '').slice(0, 240),
      })),
    }));
  } catch (err) {
    axeViolations = [
      { id: 'axe-error', impact: 'moderate', help: String(err).slice(0, 200), nodes: [] },
    ];
  }

  const failedFonts = failedRequests
    .filter(
      (request) =>
        request.resourceType === 'font' ||
        /\.(woff2?|ttf|otf|eot)(\?|$)/i.test(request.url) ||
        /fonts\.(googleapis|gstatic)\.com/i.test(request.url),
    )
    .map((request) => ({ url: request.url, error: request.error }));

  await context.close();
  return {
    width,
    overflow: layout.overflow,
    offenders: layout.offenders,
    brokenImages: layout.brokenImages,
    imagesWithoutAlt: layout.imagesWithoutAlt,
    brokenLinks: layout.brokenLinks,
    headings: layout.headings,
    smallTargets: layout.smallTargets,
    unlabeledControls: layout.unlabeledControls,
    performance: layout.performance,
    title: layout.title,
    lang: layout.lang,
    hasViewportMeta: layout.hasViewportMeta,
    hasDoctype: layout.hasDoctype,
    consoleErrors,
    pageErrors,
    failedRequests,
    failedFonts,
    axeViolations,
  };
}

async function comparePng(browser, baselineBuffer, currentBuffer) {
  const context = await browser.newContext();
  const page = await context.newPage();
  try {
    return await page.evaluate(
      async ({ a, b }) => {
        const load = (src) =>
          new Promise((resolve, reject) => {
            const img = new Image();
            img.onload = () => resolve(img);
            img.onerror = () => reject(new Error('image decode failed'));
            img.src = src;
          });
        const [first, second] = await Promise.all([
          load(`data:image/png;base64,${a}`),
          load(`data:image/png;base64,${b}`),
        ]);
        const width = Math.max(first.width, second.width);
        const height = Math.max(first.height, second.height);
        const canvasA = document.createElement('canvas');
        const canvasB = document.createElement('canvas');
        canvasA.width = canvasB.width = width;
        canvasA.height = canvasB.height = height;
        const ctxA = canvasA.getContext('2d');
        const ctxB = canvasB.getContext('2d');
        ctxA.drawImage(first, 0, 0);
        ctxB.drawImage(second, 0, 0);
        const dataA = ctxA.getImageData(0, 0, width, height).data;
        const dataB = ctxB.getImageData(0, 0, width, height).data;
        const totalPixels = width * height;
        let changedPixels = 0;
        const changed = new Uint8Array(totalPixels);
        for (let i = 0; i < dataA.length; i += 4) {
          if (
            Math.abs(dataA[i] - dataB[i]) > 24 ||
            Math.abs(dataA[i + 1] - dataB[i + 1]) > 24 ||
            Math.abs(dataA[i + 2] - dataB[i + 2]) > 24 ||
            Math.abs(dataA[i + 3] - dataB[i + 3]) > 24
          ) {
            changedPixels += 1;
            changed[i / 4] = 1;
          }
        }
        let diffImage = '';
        if (changedPixels > 0) {
          const diffCanvas = document.createElement('canvas');
          diffCanvas.width = width;
          diffCanvas.height = height;
          const diffCtx = diffCanvas.getContext('2d');
          const out = diffCtx.createImageData(width, height);
          for (let i = 0; i < dataA.length; i += 4) {
            if (changed[i / 4]) {
              out.data[i] = 255;
              out.data[i + 1] = 60;
              out.data[i + 2] = 60;
              out.data[i + 3] = 255;
            } else {
              const gray = Math.round((dataA[i] + dataA[i + 1] + dataA[i + 2]) / 3);
              out.data[i] = gray;
              out.data[i + 1] = gray;
              out.data[i + 2] = gray;
              out.data[i + 3] = Math.round(dataA[i + 3] * 0.35);
            }
          }
          diffCtx.putImageData(out, 0, 0);
          diffImage = diffCanvas.toDataURL('image/png').split(',')[1] || '';
        }
        return {
          width,
          height,
          changedPixels,
          totalPixels,
          diffRatio: totalPixels ? changedPixels / totalPixels : 0,
          diffImage,
        };
      },
      { a: baselineBuffer.toString('base64'), b: currentBuffer.toString('base64') },
    );
  } finally {
    await context.close();
  }
}

async function main() {
  const browser = await chromium.launch({ headless: true, args: ['--no-sandbox'] });
  try {
    const viewports = [];
    for (const width of VIEWPORTS) {
      viewports.push(await inspectViewport(browser, width, html));
    }

    const screenshots = {};
    const visual = [];
    const capture = withScreenshots || Boolean(baselineDir);
    if (capture) {
      if (baselineDir) mkdirSync(baselineDir, { recursive: true });
      for (const [name, width, height] of VISUAL_VIEWPORTS) {
        const context = await browser.newContext({
          viewport: { width, height },
          deviceScaleFactor: 1,
        });
        const page = await context.newPage();
        await page.setContent(html, { waitUntil: 'load', timeout: 15000 });
        await page.waitForTimeout(250);
        const buffer = await page.screenshot({ fullPage: true, type: 'png' });
        if (withScreenshots) screenshots[name] = buffer.toString('base64');
        await context.close();

        if (baselineDir) {
          const baselinePath = join(baselineDir, `${name}.png`);
          const currentImage = withScreenshots ? buffer.toString('base64') : undefined;
          if (updateBaseline || !existsSync(baselinePath)) {
            if (updateBaseline) {
              writeFileSync(baselinePath, buffer);
              visual.push({
                name,
                width,
                status: 'updated',
                baseline: baselinePath,
                diffRatio: 0,
                changedPixels: 0,
                ...(currentImage ? { currentImage } : {}),
              });
            } else {
              visual.push({
                name,
                width,
                status: 'missing',
                baseline: baselinePath,
                diffRatio: 0,
                changedPixels: 0,
                ...(currentImage ? { currentImage } : {}),
              });
            }
          } else {
            const baselineBuffer = readFileSync(baselinePath);
            const diff = await comparePng(browser, baselineBuffer, buffer);
            visual.push({
              name,
              width,
              status: diff.diffRatio > VISUAL_THRESHOLD ? 'mismatch' : 'match',
              baseline: baselinePath,
              diffRatio: Number(diff.diffRatio.toFixed(5)),
              changedPixels: diff.changedPixels,
              totalPixels: diff.totalPixels,
              ...(withScreenshots
                ? {
                    currentImage,
                    baselineImage: baselineBuffer.toString('base64'),
                    ...(diff.diffImage ? { diffImage: diff.diffImage } : {}),
                  }
                : {}),
            });
          }
        }
      }
    }

    console.log(JSON.stringify({ ok: true, viewports, screenshots, visual }));
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.log(JSON.stringify({ ok: false, error: String(err).slice(0, 500) }));
  process.exit(0);
});
