"""Whole-site structure helpers: redirects, link rewriting and generated site files."""

from __future__ import annotations

import html as html_lib
import json
import re
from xml.sax.saxutils import escape as xml_escape

from bs4 import BeautifulSoup

from app.config import settings
from app.services.design_system_service import normalize_design_system

_SLUG_RE = re.compile(r'^[a-z0-9][a-z0-9-]{0,79}$')
_HREF_RE = re.compile(r"href=([\"'])([^\"']+)\1", re.IGNORECASE)


def normalize_redirects(raw: object) -> list[dict[str, str]]:
    """Validate and dedupe redirect rules (old slug -> new slug)."""
    if not isinstance(raw, list):
        return []
    result: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in raw:
        if not isinstance(item, dict):
            continue
        source = str(item.get('from') or '').strip().lower()
        target = str(item.get('to') or '').strip().lower()
        if not _SLUG_RE.fullmatch(source) or not _SLUG_RE.fullmatch(target):
            continue
        if source == target or source in seen:
            continue
        seen.add(source)
        result.append({'from': source, 'to': target})
        if len(result) >= 100:
            break
    return result


def rewrite_page_links(html: str, old_slug: str, new_slug: str) -> str:
    """Rewrite internal links pointing at *old_slug* to *new_slug*."""
    if not html or old_slug == new_slug:
        return html

    def replace(match: re.Match[str]) -> str:
        quote = match.group(1)
        href = match.group(2)
        path, sep, suffix = href.partition('#')
        query = ''
        if '?' in path:
            path, query = path.split('?', 1)
            query = f'?{query}'
        prefix = ''
        if path.startswith('./'):
            prefix, path = './', path[2:]
        elif path.startswith('/'):
            prefix, path = '/', path[1:]
        if path in (f'{old_slug}.html', old_slug):
            rewritten = (
                f'{prefix}{new_slug}.html' if path.endswith('.html') else f'{prefix}{new_slug}'
            )
            return f'href={quote}{rewritten}{query}{sep}{suffix}{quote}'
        return match.group(0)

    return _HREF_RE.sub(replace, html)


def _base_url(base_url: str | None = None) -> str:
    value = (base_url or settings.site_base_url or settings.share_base_url or '').strip()
    return value.rstrip('/') if value else 'https://example.com'


def generate_favicon_svg(title: str, design_system: dict | None = None) -> str:
    ds = normalize_design_system(design_system)
    colors = ds['tokens']['colors']
    background = colors.get('primary', '#D8492F')
    foreground = colors.get('background', '#F7F5F0')
    initial = (title.strip()[:1] or 'P').upper()
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        f'<rect width="64" height="64" rx="14" fill="{xml_escape(background)}"/>'
        f'<text x="32" y="43" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="34" font-weight="700" fill="{xml_escape(foreground)}">'
        f'{xml_escape(initial)}</text></svg>'
    )


def generate_icon_svg(title: str, design_system: dict | None = None, size: int = 512) -> str:
    ds = normalize_design_system(design_system)
    colors = ds['tokens']['colors']
    background = colors.get('primary', '#D8492F')
    foreground = colors.get('background', '#F7F5F0')
    initial = (title.strip()[:1] or 'P').upper()
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        'viewBox="0 0 64 64">'
        f'<rect width="64" height="64" rx="14" fill="{xml_escape(background)}"/>'
        f'<text x="32" y="43" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="34" font-weight="700" fill="{xml_escape(foreground)}">'
        f'{xml_escape(initial)}</text></svg>'
    )


def _wrap_text(text: str, max_chars: int = 26, max_lines: int = 3) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ''
    for word in words:
        candidate = f'{current} {word}'.strip()
        if len(candidate) <= max_chars or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
        if len(lines) >= max_lines:
            break
    if current and len(lines) < max_lines:
        lines.append(current)
    return lines or [text[:max_chars]]


def generate_og_svg(title: str, design_system: dict | None = None, brand: str = '') -> str:
    ds = normalize_design_system(design_system)
    colors = ds['tokens']['colors']
    background = colors.get('background', '#F7F5F0')
    surface = colors.get('surface', '#FFFFFF')
    text = colors.get('text', '#171614')
    primary = colors.get('primary', '#D8492F')
    accent = colors.get('accent', '#F06A52')
    lines = _wrap_text(title or brand or 'Purl site')
    tspans = ''.join(
        f'<tspan x="80" dy="{0 if index == 0 else 84}">{xml_escape(line)}</tspan>'
        for index, line in enumerate(lines)
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">'
        f'<rect width="1200" height="630" fill="{xml_escape(background)}"/>'
        f'<rect x="48" y="48" width="1104" height="534" rx="28" fill="{xml_escape(surface)}"/>'
        f'<circle cx="1030" cy="140" r="150" fill="{xml_escape(primary)}" opacity="0.16"/>'
        f'<circle cx="1110" cy="470" r="110" fill="{xml_escape(accent)}" opacity="0.22"/>'
        f'<rect x="80" y="92" width="72" height="8" rx="4" fill="{xml_escape(primary)}"/>'
        f'<text x="80" y="230" font-family="system-ui,sans-serif" font-size="68" '
        f'font-weight="700" fill="{xml_escape(text)}">{tspans}</text>'
        f'<text x="80" y="540" font-family="system-ui,sans-serif" font-size="30" '
        f'font-weight="600" fill="{xml_escape(primary)}">{xml_escape(brand or title)}</text>'
        '</svg>'
    )


def generate_404_html(title: str, design_system: dict | None = None) -> str:
    ds = normalize_design_system(design_system)
    colors = ds['tokens']['colors']
    background = colors.get('background', '#F7F5F0')
    surface = colors.get('surface', '#FFFFFF')
    text = colors.get('text', '#171614')
    muted = colors.get('muted', '#6B665E')
    primary = colors.get('primary', '#D8492F')
    safe_title = html_lib.escape(title or 'Page not found')
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Page not found</title>'
        '<style>'
        f'body{{margin:0;min-height:100vh;display:grid;place-items:center;background:{background};'
        f'color:{text};font-family:system-ui,sans-serif;padding:24px}}'
        f'.card{{max-width:520px;background:{surface};border-radius:20px;padding:40px;'
        'box-shadow:0 18px 50px rgba(0,0,0,.12);text-align:center}'
        f'h1{{font-size:clamp(2rem,6vw,3.5rem);margin:0 0 12px}}'
        f'p{{color:{muted};line-height:1.6;margin:0 0 24px}}'
        f'a{{display:inline-block;padding:12px 20px;border-radius:10px;background:{primary};'
        'color:#fff;text-decoration:none;font-weight:600}'
        '</style></head><body><main class="card"><h1>404</h1>'
        f'<p>This page is not part of {safe_title}.</p>'
        '<a href="index.html">Back to home</a></main></body></html>'
    )


def _inject_site_meta(html: str, title: str, base_url: str) -> str:
    if not html.strip():
        return html
    soup = BeautifulSoup(html, 'html.parser')
    head = soup.head
    if head is None:
        head = soup.new_tag('head')
        if soup.html is not None:
            soup.html.insert(0, head)
        else:
            soup.insert(0, head)
    if soup.find('link', attrs={'rel': 'icon'}) is None:
        link = soup.new_tag('link', rel='icon', href='favicon.svg', type='image/svg+xml')
        head.append(link)
    if soup.find('meta', attrs={'property': 'og:title'}) is None:
        meta = soup.new_tag('meta', property='og:title')
        meta['content'] = title
        head.append(meta)
    if soup.find('meta', attrs={'property': 'og:image'}) is None:
        meta = soup.new_tag('meta', property='og:image')
        meta['content'] = f'{base_url}/og-image.svg'
        head.append(meta)
    return str(soup)


def build_site_files(
    pages: list[dict],
    *,
    title: str,
    design_system: dict | None = None,
    redirects: list[dict] | None = None,
    base_url: str | None = None,
    current_code: str = '',
) -> dict[str, str]:
    """Build the deployable static site: pages, redirects, 404, sitemap, robots, icons."""
    base = _base_url(base_url)
    ds = normalize_design_system(design_system)
    files: dict[str, str] = {}
    ordered = sorted(pages, key=lambda page: int(page.get('order') or 0))
    home = next((page for page in ordered if page.get('is_home')), ordered[0] if ordered else None)
    page_urls: list[str] = []
    for page in ordered:
        slug = str(page.get('slug') or '').strip()
        content = str(page.get('html') or '')
        if not slug or not content.strip():
            continue
        name = 'index.html' if page is home else f'{slug}.html'
        page_title = str(page.get('title') or title or slug)
        files[name] = _inject_site_meta(content, page_title, base)
        page_urls.append(f'{base}/' if name == 'index.html' else f'{base}/{slug}.html')
    if 'index.html' not in files:
        files['index.html'] = _inject_site_meta(current_code, title, base)
        page_urls.append(f'{base}/')
    for rule in normalize_redirects(redirects):
        source = rule['from']
        target = rule['to']
        if source in ('index', 'home'):
            continue
        name = f'{source}.html'
        if name in files:
            continue
        target_name = 'index.html' if target in ('index', 'home') else f'{target}.html'
        files[name] = (
            '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<meta http-equiv="refresh" content="0; url={html_lib.escape(target_name)}">'
            f'<link rel="canonical" href="{html_lib.escape(base)}/{html_lib.escape(target_name)}">'
            f'<title>Redirecting…</title></head><body><p>Moved to '
            f'<a href="{html_lib.escape(target_name)}">{html_lib.escape(target_name)}</a>.</p>'
            '</body></html>'
        )
    files['404.html'] = generate_404_html(title, ds)
    files['favicon.svg'] = generate_favicon_svg(title, ds)
    files['og-image.svg'] = generate_og_svg(title, ds, brand=ds.get('name') or title)
    files['icon-192.svg'] = generate_icon_svg(title, ds, 192)
    files['icon-512.svg'] = generate_icon_svg(title, ds, 512)
    files['apple-touch-icon.svg'] = generate_icon_svg(title, ds, 180)
    colors = ds['tokens']['colors']
    files['manifest.webmanifest'] = json.dumps(
        {
            'name': title,
            'short_name': title[:12],
            'start_url': './',
            'display': 'standalone',
            'background_color': colors.get('background', '#F7F5F0'),
            'theme_color': colors.get('primary', '#D8492F'),
            'icons': [
                {
                    'src': 'icon-192.svg',
                    'sizes': '192x192',
                    'type': 'image/svg+xml',
                    'purpose': 'any',
                },
                {
                    'src': 'icon-512.svg',
                    'sizes': '512x512',
                    'type': 'image/svg+xml',
                    'purpose': 'any maskable',
                },
            ],
        },
        ensure_ascii=False,
        indent=2,
    )
    sitemap_urls = ''.join(f'<url><loc>{xml_escape(url)}</loc></url>' for url in page_urls)
    files['sitemap.xml'] = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f'{sitemap_urls}</urlset>'
    )
    files['robots.txt'] = f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n'
    return files


def site_structure_payload(
    pages: list[dict],
    *,
    redirects: list[dict] | None = None,
    locked_sections: list[str] | None = None,
    quality_gate: dict | None = None,
) -> dict:
    return {
        'pages': [
            {
                'id': page.get('id'),
                'slug': page.get('slug'),
                'title': page.get('title'),
                'order': page.get('order', 0),
                'is_home': bool(page.get('is_home')),
            }
            for page in pages
        ],
        'redirects': normalize_redirects(redirects),
        'locked_sections': list(locked_sections or []),
        'quality_gate': quality_gate,
    }
