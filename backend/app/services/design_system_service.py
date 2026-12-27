"""Design-system tokens: extraction, validation and export formats.

A design system is a plain dict stored as JSON on the project:

    {
      "name": "Morrow Coffee",
      "source": "preset:swiss" | "url:https://..." | "code" | "manual",
      "locked": true,
      "tokens": {
        "colors": {"background": "#...", "surface": "#...", "text": "#...",
                   "muted": "#...", "primary": "#...", "accent": "#...", "border": "#..."},
        "fonts": {"display": "...", "body": "...", "google_fonts": [...]},
        "spacing": ["4px", ...],
        "radii": ["0px", ...],
        "shadows": [...],
        "type_scale": {"h1": "...", "h2": "...", "body": "..."}
      },
      "components": ["button", "card", ...],
      "notes": "..."
    }

The module is deliberately dependency-light (regex + BeautifulSoup) so it works
offline and in mock mode. Extraction is heuristic, not a browser CSS engine.
"""

from __future__ import annotations

import ipaddress
import re
import socket
from collections import Counter
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from app.config import settings
from app.presets import get_preset
from app.services.section_service import split_sections
from app.utils import squash_whitespace

_HEX_RE = re.compile(r'#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b')
_RGB_RE = re.compile(r'rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})')
_FONT_RE = re.compile(r'font-family\s*:\s*([^;}{]+)', re.IGNORECASE)
_RADIUS_RE = re.compile(r'border-radius\s*:\s*([^;}{]+)', re.IGNORECASE)
_SPACING_RE = re.compile(r'(?:padding|margin|gap)\s*:\s*([^;}{]+)', re.IGNORECASE)
_CSS_VAR_RE = re.compile(r'(--[a-zA-Z0-9_-]+)\s*:\s*([^;}{]+)')
_GOOGLE_FONT_RE = re.compile(r'fonts\.googleapis\.com/css2?\?([^"\'\s>]+)')

_DEFAULT_COLORS = {
    'background': '#F7F5F0',
    'surface': '#FFFFFF',
    'text': '#171614',
    'muted': '#6B665E',
    'primary': '#D8492F',
    'accent': '#F06A52',
    'border': '#E4DFD5',
}
_DEFAULT_FONTS = {'display': 'Space Grotesk', 'body': 'DM Sans'}
_DEFAULT_SPACING = ['4px', '8px', '16px', '24px', '32px', '48px', '64px']
_DEFAULT_RADII = ['0px', '8px', '16px']
_DEFAULT_TYPE_SCALE = {
    'h1': 'clamp(2.5rem, 6vw, 4.5rem)',
    'h2': 'clamp(1.75rem, 3.5vw, 2.75rem)',
    'h3': 'clamp(1.25rem, 2vw, 1.5rem)',
    'body': '1rem',
}


# ── Color helpers ────────────────────────────────────────────────────────────


def normalize_hex(value: str) -> str | None:
    """Return a 6-digit uppercase hex color for *value*, or None."""
    value = value.strip()
    match = _HEX_RE.search(value)
    if match:
        raw = match.group(0)[1:]
        if len(raw) == 3:
            raw = ''.join(ch * 2 for ch in raw)
        return f'#{raw.upper()}'
    rgb = _RGB_RE.search(value)
    if rgb:
        r, g, b = (max(0, min(255, int(part))) for part in rgb.groups())
        return f'#{r:02X}{g:02X}{b:02X}'
    return None


def _hex_to_rgb(color: str) -> tuple[int, int, int]:
    raw = color.lstrip('#')
    if len(raw) == 3:
        raw = ''.join(ch * 2 for ch in raw)
    return int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)


def _relative_luminance(color: str) -> float:
    def channel(value: int) -> float:
        srgb = value / 255
        return srgb / 12.92 if srgb <= 0.03928 else ((srgb + 0.055) / 1.055) ** 2.4

    r, g, b = _hex_to_rgb(color)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(first: str, second: str) -> float:
    """WCAG contrast ratio between two hex colors."""
    a = _relative_luminance(first)
    b = _relative_luminance(second)
    lighter, darker = max(a, b), min(a, b)
    return (lighter + 0.05) / (darker + 0.05)


def _saturation(color: str) -> float:
    r, g, b = (value / 255 for value in _hex_to_rgb(color))
    high, low = max(r, g, b), min(r, g, b)
    return 0.0 if high == low else (high - low) / (1 - abs(high + low - 1))


def _is_light(color: str) -> bool:
    return _relative_luminance(color) > 0.45


# ── Defaults & normalization ─────────────────────────────────────────────────


def default_tokens(preset_id: str | None = None) -> dict:
    """Return a coherent token set, seeded from a style preset when given."""
    colors = dict(_DEFAULT_COLORS)
    fonts = dict(_DEFAULT_FONTS)
    radii = list(_DEFAULT_RADII)
    preset = get_preset(preset_id)
    if preset is not None:
        swatch = list(preset.swatch)
        if len(swatch) >= 3:
            colors['background'] = swatch[0]
            colors['text'] = swatch[1]
            colors['primary'] = swatch[2]
            colors['accent'] = swatch[2]
            colors['surface'] = swatch[0] if _is_light(swatch[0]) else swatch[1]
            colors['border'] = swatch[1] if _is_light(swatch[0]) else swatch[0]
            colors['muted'] = swatch[1] if _is_light(swatch[0]) else swatch[0]
        if preset.id == 'swiss':
            fonts = {'display': 'Archivo', 'body': 'Archivo'}
            radii = ['0px', '2px']
        elif preset.id == 'editorial':
            fonts = {'display': 'Bodoni Moda', 'body': 'Newsreader'}
            radii = ['0px', '4px']
        elif preset.id == 'brutalist':
            fonts = {'display': 'Anton', 'body': 'Space Mono'}
            radii = ['0px', '4px']
        elif preset.id == 'minimal':
            fonts = {'display': 'Hanken Grotesk', 'body': 'Hanken Grotesk'}
            radii = ['4px', '8px']
        elif preset.id == 'warm':
            fonts = {'display': 'Fraunces', 'body': 'Karla'}
            radii = ['12px', '20px']
        elif preset.id == 'playful':
            fonts = {'display': 'Fredoka', 'body': 'Nunito'}
            radii = ['16px', '24px']
        elif preset.id == 'retro':
            fonts = {'display': 'IBM Plex Mono', 'body': 'IBM Plex Mono'}
            radii = ['0px']
    fonts['google_fonts'] = [fonts['display'], fonts['body']]
    return {
        'colors': colors,
        'fonts': fonts,
        'spacing': list(_DEFAULT_SPACING),
        'radii': radii,
        'shadows': ['0 1px 2px rgba(0,0,0,0.06)', '0 12px 32px rgba(0,0,0,0.12)'],
        'type_scale': dict(_DEFAULT_TYPE_SCALE),
    }


def _normalize_brand_kit(raw: object) -> dict:
    kit = raw if isinstance(raw, dict) else {}
    logo = kit.get('logo_data_url')
    logo_data_url = ''
    if isinstance(logo, str) and logo.startswith('data:image/') and len(logo) <= 2_000_000:
        logo_data_url = logo
    palette: list[str] = []
    raw_palette = kit.get('palette')
    if isinstance(raw_palette, list):
        for item in raw_palette:
            hex_value = normalize_hex(str(item))
            if hex_value and hex_value not in palette:
                palette.append(hex_value)
    return {
        'logo_data_url': logo_data_url,
        'logo_alt': str(kit.get('logo_alt') or '')[:120],
        'palette': palette[:12],
    }


def normalize_design_system(raw: dict | None, *, preset_id: str | None = None) -> dict:
    """Merge *raw* over defaults and coerce every token to a safe shape."""
    base = default_tokens(preset_id)
    if not isinstance(raw, dict):
        return {
            'name': 'Brand',
            'source': f'preset:{preset_id}' if preset_id else 'default',
            'locked': False,
            'tokens': base,
            'components': [],
            'notes': '',
            'brand_kit': _normalize_brand_kit(None),
        }
    tokens = raw.get('tokens') if isinstance(raw.get('tokens'), dict) else {}
    colors = dict(base['colors'])
    if isinstance(tokens.get('colors'), dict):
        for key, value in tokens['colors'].items():
            hex_value = normalize_hex(str(value))
            if hex_value and key in colors:
                colors[key] = hex_value
    fonts = dict(base['fonts'])
    if isinstance(tokens.get('fonts'), dict):
        for key in ('display', 'body'):
            value = tokens['fonts'].get(key)
            if isinstance(value, str) and value.strip():
                fonts[key] = value.strip()
        google = tokens['fonts'].get('google_fonts')
        if isinstance(google, list):
            fonts['google_fonts'] = [str(item) for item in google if str(item).strip()]
        else:
            fonts['google_fonts'] = list(dict.fromkeys([fonts['display'], fonts['body']]))
    spacing = tokens.get('spacing') if isinstance(tokens.get('spacing'), list) else base['spacing']
    radii = tokens.get('radii') if isinstance(tokens.get('radii'), list) else base['radii']
    shadows = tokens.get('shadows') if isinstance(tokens.get('shadows'), list) else base['shadows']
    type_scale = dict(base['type_scale'])
    if isinstance(tokens.get('type_scale'), dict):
        for key, value in tokens['type_scale'].items():
            if isinstance(value, str) and value.strip():
                type_scale[str(key)] = value.strip()
    return {
        'name': str(raw.get('name') or 'Brand'),
        'source': str(raw.get('source') or 'manual'),
        'locked': bool(raw.get('locked', False)),
        'tokens': {
            'colors': colors,
            'fonts': fonts,
            'spacing': [str(item) for item in spacing][:12],
            'radii': [str(item) for item in radii][:8],
            'shadows': [str(item) for item in shadows][:8],
            'type_scale': type_scale,
        },
        'components': [str(item) for item in raw.get('components', [])][:40]
        if isinstance(raw.get('components'), list)
        else [],
        'notes': str(raw.get('notes') or ''),
        'brand_kit': _normalize_brand_kit(raw.get('brand_kit')),
    }


# ── Extraction from HTML/CSS ─────────────────────────────────────────────────


def _collect_css(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    chunks: list[str] = []
    for style in soup.find_all('style'):
        chunks.append(style.get_text(' ', strip=True))
    for tag in soup.find_all(style=True):
        chunks.append(str(tag.get('style', '')))
    return '\n'.join(chunks)


def extract_from_html(html: str, *, name: str = 'Extracted', source: str = 'code') -> dict:
    """Heuristically derive a design system from an HTML document."""
    css = _collect_css(html)
    soup = BeautifulSoup(html, 'html.parser')

    colors: Counter[str] = Counter()
    for match in _HEX_RE.finditer(css):
        color = normalize_hex(match.group(0))
        if color:
            colors[color] += 1
    for match in _RGB_RE.finditer(css):
        color = normalize_hex(match.group(0))
        if color:
            colors[color] += 1

    css_vars = {key: value.strip() for key, value in _CSS_VAR_RE.findall(css)}
    picked: dict[str, str] = {}
    for key, value in css_vars.items():
        lowered = key.lower()
        color = normalize_hex(value)
        if not color:
            continue
        if any(token in lowered for token in ('bg', 'background', 'surface', 'paper')):
            picked.setdefault('background', color)
        elif any(token in lowered for token in ('text', 'ink', 'fg', 'foreground')):
            picked.setdefault('text', color)
        elif any(token in lowered for token in ('primary', 'accent', 'brand', 'signal')):
            picked.setdefault('primary', color)
        elif any(token in lowered for token in ('muted', 'secondary', 'subtle')):
            picked.setdefault('muted', color)
        elif any(token in lowered for token in ('border', 'line', 'rule')):
            picked.setdefault('border', color)

    ranked = [color for color, _count in colors.most_common(24)]
    light = [color for color in ranked if _is_light(color)]
    dark = [color for color in ranked if not _is_light(color)]
    saturated = sorted(ranked, key=_saturation, reverse=True)

    picked.setdefault('background', light[0] if light else _DEFAULT_COLORS['background'])
    picked.setdefault('surface', light[1] if len(light) > 1 else picked['background'])
    picked.setdefault('text', dark[0] if dark else _DEFAULT_COLORS['text'])
    picked.setdefault('muted', dark[1] if len(dark) > 1 else _DEFAULT_COLORS['muted'])
    picked.setdefault('primary', saturated[0] if saturated else _DEFAULT_COLORS['primary'])
    picked.setdefault('accent', saturated[1] if len(saturated) > 1 else picked['primary'])
    picked.setdefault('border', dark[-1] if dark else _DEFAULT_COLORS['border'])

    font_families: Counter[str] = Counter()
    for match in _FONT_RE.finditer(css):
        for family in match.group(1).split(','):
            cleaned = family.strip().strip('"\'')
            if cleaned and not cleaned.startswith(
                ('var(', 'inherit', 'sans-serif', 'serif', 'monospace')
            ):
                font_families[cleaned] += 1
    google_fonts: list[str] = []
    for match in _GOOGLE_FONT_RE.finditer(html):
        query = match.group(1)
        for family in re.findall(r'family=([^&:]+)', query):
            name_value = family.replace('+', ' ').strip()
            if name_value and name_value not in google_fonts:
                google_fonts.append(name_value)
    fonts_ranked = [family for family, _count in font_families.most_common(6)]
    for family in google_fonts:
        if family not in fonts_ranked:
            fonts_ranked.append(family)
    display = fonts_ranked[0] if fonts_ranked else _DEFAULT_FONTS['display']
    body = fonts_ranked[1] if len(fonts_ranked) > 1 else display

    radii: list[str] = []
    for match in _RADIUS_RE.finditer(css):
        for part in match.group(1).split():
            if re.fullmatch(r'\d+(?:\.\d+)?(?:px|rem|em|%)', part) and part not in radii:
                radii.append(part)
    if not radii:
        radii = list(_DEFAULT_RADII)

    spacing: list[str] = []
    for match in _SPACING_RE.finditer(css):
        for part in match.group(1).split():
            if re.fullmatch(r'\d+(?:\.\d+)?(?:px|rem|em)', part) and part not in spacing:
                spacing.append(part)
    spacing = sorted(spacing, key=lambda item: float(re.sub(r'[a-z%]+', '', item)))[:12]
    if not spacing:
        spacing = list(_DEFAULT_SPACING)

    components: list[str] = []
    for selector in (
        'button',
        'a',
        'input',
        'select',
        'textarea',
        'nav',
        'header',
        'footer',
        'table',
        'form',
    ):
        if soup.find(selector):
            components.append(selector)
    if soup.select('[class*="card"], article'):
        components.append('card')

    title = soup.title.get_text(strip=True) if soup.title else ''
    return normalize_design_system(
        {
            'name': name or title or 'Extracted',
            'source': source,
            'locked': False,
            'tokens': {
                'colors': picked,
                'fonts': {
                    'display': display,
                    'body': body,
                    'google_fonts': google_fonts or [display, body],
                },
                'spacing': spacing,
                'radii': radii,
            },
            'components': components,
        }
    )


# ── URL extraction (SSRF-safe) ───────────────────────────────────────────────


class UrlExtractionError(Exception):
    """Raised when a URL cannot be fetched or is not allowed."""


def _assert_public_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname:
        raise UrlExtractionError('Only http(s) URLs are supported')
    try:
        infos = socket.getaddrinfo(
            parsed.hostname, parsed.port or (443 if parsed.scheme == 'https' else 80)
        )
    except socket.gaierror as exc:
        raise UrlExtractionError('Host could not be resolved') from exc
    for info in infos:
        address = ipaddress.ip_address(info[4][0])
        if not address.is_global:
            raise UrlExtractionError('Private or local addresses are not allowed')


def _assert_public_peer(response: httpx.Response) -> None:
    """Reject a response whose connected peer is not a public address.

    ``_assert_public_url`` validates the DNS answer before the request, but a
    second lookup during connection could be rebound to a private address. The
    actual peer address is available on the network stream for real transports;
    mock transports do not expose one, so they are skipped.
    """
    stream = response.extensions.get('network_stream')
    if stream is None:
        return
    try:
        peer = stream.get_extra_info('server_addr')
    except Exception:  # noqa: BLE001 — best-effort peer inspection
        return
    if not peer:
        return
    host = peer[0] if isinstance(peer, (tuple, list)) else peer
    if isinstance(host, bytes):
        host = host.decode('ascii', 'ignore')
    try:
        address = ipaddress.ip_address(str(host).split('%')[0])
    except ValueError as exc:
        raise UrlExtractionError('Could not verify remote address') from exc
    if not address.is_global:
        raise UrlExtractionError('Private or local addresses are not allowed')


async def _fetch_public(client: httpx.AsyncClient, url: str, limit: int) -> tuple[str, bytes]:
    """Fetch a public URL, validating every redirect hop and capping the body."""
    current = url
    for _ in range(5):
        _assert_public_url(current)
        async with client.stream('GET', current) as response:
            _assert_public_peer(response)
            if response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get('location')
                if not location:
                    raise UrlExtractionError('Redirect without a location')
                current = urljoin(current, location)
                continue
            if response.status_code >= 400:
                raise UrlExtractionError(f'Could not fetch URL: HTTP {response.status_code}')
            chunks: list[bytes] = []
            total = 0
            async for chunk in response.aiter_bytes():
                total += len(chunk)
                if total > limit:
                    raise UrlExtractionError('Page is too large')
                chunks.append(chunk)
            return str(response.url), b''.join(chunks)
    raise UrlExtractionError('Too many redirects')


async def extract_from_url(url: str) -> dict:
    """Fetch a public URL and derive a design system + content brief."""
    _assert_public_url(url)
    limit = settings.max_upload_bytes
    headers = {'User-Agent': 'Purl-Design-Extractor/1.0'}
    try:
        async with httpx.AsyncClient(
            timeout=15.0, follow_redirects=False, headers=headers
        ) as client:
            final_url, content = await _fetch_public(client, url, limit)
            html = content.decode('utf-8', errors='replace')
            css_chunks: list[str] = []
            soup = BeautifulSoup(html, 'html.parser')
            stylesheet_urls: list[str] = []
            for link in soup.find_all('link', rel=lambda value: value and 'stylesheet' in value):
                href = link.get('href')
                if not href:
                    continue
                absolute = urljoin(final_url, str(href))
                if urlparse(absolute).netloc == urlparse(final_url).netloc:
                    stylesheet_urls.append(absolute)
            for sheet_url in stylesheet_urls[:3]:
                try:
                    _, sheet_bytes = await _fetch_public(client, sheet_url, limit)
                    css_chunks.append(sheet_bytes.decode('utf-8', errors='replace'))
                except (UrlExtractionError, httpx.HTTPError):
                    continue
    except UrlExtractionError:
        raise
    except httpx.HTTPError as exc:
        raise UrlExtractionError(f'Could not fetch URL: {exc}') from exc

    combined = html + '\n<style>' + '\n'.join(css_chunks) + '</style>'
    soup = BeautifulSoup(html, 'html.parser')
    title = soup.title.get_text(strip=True) if soup.title else ''
    description = ''
    meta = soup.find('meta', attrs={'name': 'description'})
    if meta and meta.get('content'):
        description = str(meta.get('content'))
    headings = [tag.get_text(' ', strip=True) for tag in soup.find_all(['h1', 'h2', 'h3'])][:20]
    nav_links: list[str] = []
    for anchor in soup.find_all('a', href=True)[:40]:
        text = anchor.get_text(' ', strip=True)
        if text and text not in nav_links:
            nav_links.append(text[:60])
    for tag in soup(['script', 'style', 'noscript']):
        tag.decompose()
    text_excerpt = squash_whitespace(soup.get_text(' ', strip=True))[:1500]

    design_system = extract_from_html(
        combined,
        name=title or urlparse(final_url).hostname or 'Extracted',
        source=f'url:{final_url}',
    )
    return {
        'url': final_url,
        'design_system': design_system,
        'meta': {
            'title': title,
            'description': description,
            'headings': headings,
            'nav': nav_links,
            'text_excerpt': text_excerpt,
        },
    }


# ── Prompt block & validation ────────────────────────────────────────────────


def design_system_prompt_block(design_system: dict | None) -> str:
    """Render a design system as an additive prompt section."""
    if not design_system:
        return ''
    ds = normalize_design_system(design_system)
    tokens = ds['tokens']
    colors = tokens['colors']
    fonts = tokens['fonts']
    color_lines = ', '.join(f'{key}: {value}' for key, value in colors.items())
    lines = [
        'DESIGN SYSTEM (apply consistently; define these as CSS custom properties in :root):',
        f'- Colors: {color_lines}',
        f"- Typography: display '{fonts['display']}', body '{fonts['body']}'",
        f'- Spacing scale: {", ".join(tokens["spacing"])}',
        f'- Radii: {", ".join(tokens["radii"])}',
    ]
    if ds.get('components'):
        lines.append(f'- Components in use: {", ".join(ds["components"])}')
    if ds.get('notes'):
        lines.append(f'- Notes: {ds["notes"]}')
    kit = ds.get('brand_kit') or {}
    if kit.get('palette'):
        lines.append(f'- Brand palette: {", ".join(kit["palette"])}')
    if kit.get('logo_data_url'):
        alt = kit.get('logo_alt') or ds['name']
        lines.append(
            f'- Brand logo is provided (alt: "{alt}"): keep an <img data-purl-logo="true"> '
            'in the header and do not replace it with a text wordmark.'
        )
    if ds.get('locked'):
        lines.append(
            '- These tokens are locked: do not replace the palette, fonts, spacing scale or logo.'
        )
    return '\n'.join(lines)


def extract_css_variables(html: str) -> dict[str, str]:
    """Return CSS custom properties declared in *html* (lowercased names)."""
    return {
        name.lower(): value.strip()
        for name, value in _CSS_VAR_RE.findall(html or '')
        if name.strip()
    }


def validate_design_system_contract(html: str, design_system: dict | None) -> list[dict[str, str]]:
    """Check that *html* honours the project's design-system tokens.

    Missing tokens and silently changed ``--color-*`` / ``--font-*`` custom
    properties are reported. Locked systems escalate issues to ``error`` so an
    iteration cannot quietly drift away from the brand contract.
    """
    if not design_system:
        return []
    ds = normalize_design_system(design_system)
    severity = 'error' if ds.get('locked') else 'warning'
    css = (html or '').lower()
    variables = extract_css_variables(html or '')
    issues: list[dict[str, str]] = []

    missing_colors: list[str] = []
    for key, expected in ds['tokens']['colors'].items():
        var_name = f'--color-{key}'
        actual = variables.get(var_name)
        if actual:
            normalized = normalize_hex(actual)
            if normalized and normalized != expected.upper():
                issues.append(
                    {
                        'severity': severity,
                        'message': (
                            f'Design-system token {var_name} changed from {expected} to {normalized}'
                        ),
                    }
                )
        elif expected.lower() not in css:
            missing_colors.append(key)
    if missing_colors:
        issues.append(
            {
                'severity': severity,
                'message': f'Design-system colors not found in the page: {", ".join(missing_colors)}',
            }
        )

    for key in ('display', 'body'):
        font = ds['tokens']['fonts'][key]
        if not font:
            continue
        var_name = f'--font-{key}'
        actual = variables.get(var_name)
        if actual:
            if font.lower() not in actual.lower():
                issues.append(
                    {
                        'severity': severity,
                        'message': f'Design-system token {var_name} no longer references {font}',
                    }
                )
        elif font.lower() not in css:
            issues.append(
                {
                    'severity': severity,
                    'message': f'Design-system font not referenced: {font}',
                }
            )
    return issues


def validate_contrast(design_system: dict | None) -> list[str]:
    """Return WCAG AA contrast issues for the core token pairs."""
    if not design_system:
        return []
    ds = normalize_design_system(design_system)
    colors = ds['tokens']['colors']
    issues: list[str] = []
    pairs = [
        ('text', 'background', 4.5, 'body text on background'),
        ('text', 'surface', 4.5, 'body text on surface'),
        ('muted', 'background', 4.5, 'muted text on background'),
        ('primary', 'background', 3.0, 'primary accent on background'),
    ]
    for fg, bg, minimum, label in pairs:
        if fg in colors and bg in colors:
            ratio = contrast_ratio(colors[fg], colors[bg])
            if ratio < minimum:
                issues.append(f'{label}: contrast {ratio:.2f}:1 is below {minimum}:1')
    return issues


def apply_design_system_to_html(
    html: str,
    design_system: dict | None,
    *,
    previous: dict | None = None,
) -> str:
    """Apply design-system tokens and brand kit to an HTML document deterministically."""
    if not html or not design_system:
        return html
    ds = normalize_design_system(design_system)
    result = html
    if previous:
        old = normalize_design_system(previous)
        for key, new_value in ds['tokens']['colors'].items():
            old_value = old['tokens']['colors'].get(key)
            if old_value and old_value.lower() != new_value.lower():
                result = re.sub(re.escape(old_value), new_value, result, flags=re.IGNORECASE)
        for key in ('display', 'body'):
            old_font = old['tokens']['fonts'].get(key)
            new_font = ds['tokens']['fonts'].get(key)
            if old_font and new_font and old_font != new_font:
                result = result.replace(old_font, new_font)
    soup = BeautifulSoup(result, 'html.parser')
    head = soup.head
    if head is None:
        head = soup.new_tag('head')
        if soup.html is not None:
            soup.html.insert(0, head)
        else:
            soup.insert(0, head)
    style = soup.find('style', attrs={'id': 'purl-design-tokens'})
    if style is None:
        style = soup.new_tag('style', id='purl-design-tokens')
        head.append(style)
    style.string = tokens_to_css_vars(ds)
    kit = ds.get('brand_kit') or {}
    logo = kit.get('logo_data_url')
    if logo:
        logo_img = soup.find('img', attrs={'data-purl-logo': True})
        if logo_img is None:
            header = soup.find(['header', 'nav'])
            if header is not None:
                logo_img = header.find('img')
        if logo_img is not None:
            logo_img['src'] = logo
            if kit.get('logo_alt'):
                logo_img['alt'] = kit['logo_alt']
            logo_img['data-purl-logo'] = 'true'
    return str(soup)


def tokens_to_css_vars(design_system: dict | None) -> str:
    """Return a ``:root { ... }`` block for the design system."""
    if not design_system:
        return ''
    ds = normalize_design_system(design_system)
    tokens = ds['tokens']
    lines = [':root {']
    for key, value in tokens['colors'].items():
        lines.append(f'  --color-{key}: {value};')
    lines.append(f"  --font-display: '{tokens['fonts']['display']}', sans-serif;")
    lines.append(f"  --font-body: '{tokens['fonts']['body']}', sans-serif;")
    for index, value in enumerate(tokens['spacing']):
        lines.append(f'  --space-{index + 1}: {value};')
    for index, value in enumerate(tokens['radii']):
        lines.append(f'  --radius-{index + 1}: {value};')
    lines.append('}')
    return '\n'.join(lines)


# ── Export formats ───────────────────────────────────────────────────────────


def design_system_markdown(design_system: dict | None) -> str:
    """Render DESIGN.md — agent-friendly tokens + rationale."""
    ds = normalize_design_system(design_system)
    tokens = ds['tokens']
    colors = tokens['colors']
    fonts = tokens['fonts']
    lines = [
        f'# {ds["name"]} — Design System',
        '',
        '<!-- purl:design-system 1 -->',
        '',
        '## Tokens',
        '',
        '```yaml',
        'colors:',
    ]
    for key, value in colors.items():
        lines.append(f'  {key}: "{value}"')
    lines.extend(
        [
            'fonts:',
            f'  display: "{fonts["display"]}"',
            f'  body: "{fonts["body"]}"',
            'spacing:',
        ]
    )
    lines.extend(f'  - "{value}"' for value in tokens['spacing'])
    lines.append('radii:')
    lines.extend(f'  - "{value}"' for value in tokens['radii'])
    lines.extend(['type_scale:'])
    for key, value in tokens['type_scale'].items():
        lines.append(f'  {key}: "{value}"')
    lines.extend(['```', '', '## Rationale', ''])
    lines.append(f'- Source: {ds["source"]}')
    lines.append(f'- Locked: {"yes" if ds["locked"] else "no"}')
    if ds.get('components'):
        lines.append(f'- Components: {", ".join(ds["components"])}')
    if ds.get('notes'):
        lines.append(f'- Notes: {ds["notes"]}')
    lines.extend(
        [
            '',
            '## Usage rules',
            '',
            '- Define every color, font, spacing step and radius as CSS custom properties in `:root`.',
            '- Use the primary color only for actions and emphasis; keep surfaces neutral.',
            '- Body text must meet WCAG AA contrast (4.5:1) on its background.',
            '- Keep the type scale fluid with `clamp()` and the spacing scale consistent.',
            '',
        ]
    )
    return '\n'.join(lines)


def tailwind_config(design_system: dict | None) -> str:
    """Render a Tailwind config extending the design tokens."""
    ds = normalize_design_system(design_system)
    tokens = ds['tokens']
    colors = tokens['colors']
    color_lines = ',\n'.join(f"        {key}: '{value}'" for key, value in colors.items())
    spacing_lines = ',\n'.join(
        f"        '{index + 1}': '{value}'" for index, value in enumerate(tokens['spacing'])
    )
    radius_lines = ',\n'.join(
        f"        '{index + 1}': '{value}'" for index, value in enumerate(tokens['radii'])
    )
    return (
        "/** @type {import('tailwindcss').Config} */\n"
        'export default {\n'
        '  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],\n'
        '  theme: {\n'
        '    extend: {\n'
        '      colors: {\n'
        f'{color_lines}\n'
        '      },\n'
        '      fontFamily: {\n'
        f"        display: ['{tokens['fonts']['display']}', 'sans-serif'],\n"
        f"        body: ['{tokens['fonts']['body']}', 'sans-serif'],\n"
        '      },\n'
        '      spacing: {\n'
        f'{spacing_lines}\n'
        '      },\n'
        '      borderRadius: {\n'
        f'{radius_lines}\n'
        '      },\n'
        '    },\n'
        '  },\n'
        '  plugins: [],\n'
        '};\n'
    )


def import_figma_variables(payload: dict, base: dict | None = None) -> dict:
    """Merge a Figma Variables / Tokens Studio JSON document into a design system."""
    if not isinstance(payload, dict):
        raise ValueError('Expected a JSON object with variables')
    if 'variables' in payload:
        variables = payload.get('variables')
        if not isinstance(variables, dict):
            raise ValueError('Expected a variables object')
    elif isinstance(payload.get('tokens'), dict):
        variables = payload['tokens']
    else:
        variables = payload
    ds = normalize_design_system(base)
    if isinstance(variables, dict) and any(
        key in variables for key in ('colors', 'fonts', 'spacing', 'radii')
    ):
        tokens = variables
        merged = {
            **ds,
            'name': str(payload.get('name') or ds['name']),
            'tokens': {
                **ds['tokens'],
                **{
                    key: tokens[key]
                    for key in ('colors', 'fonts', 'spacing', 'radii')
                    if key in tokens
                },
            },
        }
        return normalize_design_system(merged)
    colors = dict(ds['tokens']['colors'])
    fonts = dict(ds['tokens']['fonts'])
    spacing = list(ds['tokens']['spacing'])
    radii = list(ds['tokens']['radii'])
    spacing_map: dict[int, str] = {}
    radii_map: dict[int, str] = {}
    for key, raw in variables.items():
        value = raw.get('value') if isinstance(raw, dict) else raw
        if not isinstance(value, str) or not value.strip():
            continue
        value = value.strip()
        name = str(key).strip().lower()
        if name.startswith('color/'):
            color_key = name.split('/', 1)[1]
            hex_value = normalize_hex(value)
            if color_key in colors and hex_value:
                colors[color_key] = hex_value
        elif name in ('font/display', 'font/body'):
            fonts[name.split('/', 1)[1]] = value
        elif name.startswith('spacing/'):
            suffix = name.split('/', 1)[1]
            if suffix.isdigit():
                spacing_map[int(suffix)] = value
        elif name.startswith('radius/'):
            suffix = name.split('/', 1)[1]
            if suffix.isdigit():
                radii_map[int(suffix)] = value
    if spacing_map:
        spacing = [spacing_map[index] for index in sorted(spacing_map)]
    if radii_map:
        radii = [radii_map[index] for index in sorted(radii_map)]
    fonts['google_fonts'] = list(dict.fromkeys([fonts['display'], fonts['body']]))
    merged = {
        **ds,
        'name': str(payload.get('name') or ds['name']),
        'tokens': {
            **ds['tokens'],
            'colors': colors,
            'fonts': fonts,
            'spacing': spacing,
            'radii': radii,
        },
    }
    return normalize_design_system(merged)


def _hsl_to_hex(hue: float, saturation: float, lightness: float) -> str:
    h = (hue % 360) / 360
    s = max(0.0, min(100.0, saturation)) / 100
    light = max(0.0, min(100.0, lightness)) / 100
    if s == 0:
        value = round(light * 255)
        return f'#{value:02X}{value:02X}{value:02X}'

    def channel(p: float, q: float, t: float) -> float:
        if t < 0:
            t += 1
        if t > 1:
            t -= 1
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    q = light * (1 + s) if light < 0.5 else light + s - light * s
    p = 2 * light - q
    r = round(channel(p, q, h + 1 / 3) * 255)
    g = round(channel(p, q, h) * 255)
    b = round(channel(p, q, h - 1 / 3) * 255)
    return f'#{r:02X}{g:02X}{b:02X}'


def _parse_css_color(value: str) -> str | None:
    raw = value.strip().strip('"\'')
    hex_value = normalize_hex(raw)
    if hex_value:
        return hex_value
    hsl = re.search(
        r'hsl\(\s*([\d.]+)(?:deg)?\s*[,\s]\s*([\d.]+)%\s*[,\s]\s*([\d.]+)%\s*\)',
        raw,
        re.IGNORECASE,
    )
    if hsl:
        return _hsl_to_hex(float(hsl.group(1)), float(hsl.group(2)), float(hsl.group(3)))
    triplet = re.fullmatch(r'([\d.]+)\s+([\d.]+)%\s+([\d.]+)%', raw)
    if triplet:
        return _hsl_to_hex(
            float(triplet.group(1)), float(triplet.group(2)), float(triplet.group(3))
        )
    return None


def _first_font_family(value: str) -> str:
    first = value.split(',', 1)[0].strip().strip('"\'')
    return first if first and not first.startswith('var(') else ''


def import_design_system_css(text: str, base: dict | None = None) -> dict:
    """Merge shadcn/ui CSS variables or a Tailwind config into a design system."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError('Expected CSS or Tailwind config text')
    ds = normalize_design_system(base)
    colors = dict(ds['tokens']['colors'])
    fonts = dict(ds['tokens']['fonts'])
    spacing = list(ds['tokens']['spacing'])
    radii = list(ds['tokens']['radii'])
    found = False

    variables = {
        name.lower(): re.sub(r'\s*!important\s*$', '', value.strip(), flags=re.IGNORECASE)
        for name, value in _CSS_VAR_RE.findall(text)
    }
    color_aliases = {
        '--background': 'background',
        '--bg': 'background',
        '--foreground': 'text',
        '--fg': 'text',
        '--card': 'surface',
        '--surface': 'surface',
        '--primary': 'primary',
        '--accent': 'accent',
        '--border': 'border',
    }
    for name, value in variables.items():
        if name in color_aliases:
            color = _parse_css_color(value)
            if color:
                colors[color_aliases[name]] = color
                found = True
        elif name == '--muted-foreground':
            color = _parse_css_color(value)
            if color:
                colors['muted'] = color
                found = True
        elif name == '--muted':
            color = _parse_css_color(value)
            if color and '--muted-foreground' not in variables:
                colors['muted'] = color
                found = True
        elif name.startswith('--color-'):
            key = name[len('--color-') :]
            color = _parse_css_color(value)
            if color and key in colors:
                colors[key] = color
                found = True
        elif name in ('--font-display', '--font-heading'):
            family = _first_font_family(value)
            if family:
                fonts['display'] = family
                found = True
        elif name in ('--font-body', '--font-sans'):
            family = _first_font_family(value)
            if family:
                fonts['body'] = family
                found = True
        elif name == '--radius':
            if value:
                radii[0] = value
                found = True
        elif name.startswith('--radius-'):
            suffix = name[len('--radius-') :]
            if suffix.isdigit() and value:
                index = int(suffix) - 1
                while len(radii) <= index:
                    radii.append(value)
                radii[index] = value
                found = True
        elif name.startswith('--space-'):
            suffix = name[len('--space-') :]
            if suffix.isdigit() and value:
                index = int(suffix) - 1
                while len(spacing) <= index:
                    spacing.append(value)
                spacing[index] = value
                found = True

    colors_block = re.search(r'colors\s*:\s*\{([^}]*)\}', text, re.DOTALL)
    if colors_block:
        for key, value in re.findall(
            r'([A-Za-z0-9_-]+)\s*:\s*[\'"]([^\'"]+)[\'"]', colors_block.group(1)
        ):
            color = _parse_css_color(value)
            if color and key in colors:
                colors[key] = color
                found = True
    font_block = re.search(r'fontFamily\s*:\s*\{([^}]*)\}', text, re.DOTALL)
    if font_block:
        for key, value in re.findall(
            r'(display|body|sans|heading)\s*:\s*\[\s*[\'"]([^\'"]+)[\'"]',
            font_block.group(1),
        ):
            family = _first_font_family(value)
            if not family:
                continue
            if key in ('display', 'heading'):
                fonts['display'] = family
            else:
                fonts['body'] = family
            found = True
    radius_block = re.search(r'borderRadius\s*:\s*\{([^}]*)\}', text, re.DOTALL)
    if radius_block:
        values = re.findall(r'[\'"]([^\'"]+)[\'"]', radius_block.group(1))
        if values:
            radii = values[:12]
            found = True
    spacing_block = re.search(r'spacing\s*:\s*\{([^}]*)\}', text, re.DOTALL)
    if spacing_block:
        values = re.findall(r'[\'"]([^\'"]+)[\'"]', spacing_block.group(1))
        if values:
            spacing = values[:16]
            found = True

    if not found:
        raise ValueError('No design tokens found in CSS or Tailwind config')
    fonts['google_fonts'] = list(dict.fromkeys([fonts['display'], fonts['body']]))
    merged = {
        **ds,
        'tokens': {
            **ds['tokens'],
            'colors': colors,
            'fonts': fonts,
            'spacing': spacing,
            'radii': radii,
        },
    }
    return normalize_design_system(merged)


def figma_variables(design_system: dict | None) -> dict:
    """Return a Figma Variables-compatible JSON document (Tokens Studio style)."""
    ds = normalize_design_system(design_system)
    tokens = ds['tokens']
    variables: dict[str, dict] = {}
    for key, value in tokens['colors'].items():
        variables[f'color/{key}'] = {'type': 'color', 'value': value}
    variables['font/display'] = {'type': 'fontFamilies', 'value': tokens['fonts']['display']}
    variables['font/body'] = {'type': 'fontFamilies', 'value': tokens['fonts']['body']}
    for index, value in enumerate(tokens['spacing']):
        variables[f'spacing/{index + 1}'] = {'type': 'spacing', 'value': value}
    for index, value in enumerate(tokens['radii']):
        variables[f'radius/{index + 1}'] = {'type': 'borderRadius', 'value': value}
    return {
        'name': ds['name'],
        'source': ds['source'],
        'variables': variables,
    }


def _section_text_items(html: str) -> list[dict]:
    soup = BeautifulSoup(html or '', 'html.parser')
    items: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for tag in soup.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'li', 'a', 'button', 'blockquote']):
        text = tag.get_text(' ', strip=True)
        if not text or len(text) > 180:
            continue
        key = (tag.name, text)
        if key in seen:
            continue
        seen.add(key)
        if tag.name in ('h1', 'h2', 'h3', 'h4'):
            role = 'heading'
        elif tag.name in ('a', 'button'):
            role = 'button'
        else:
            role = 'body'
        items.append({'tag': tag.name, 'role': role, 'text': text[:180]})
        if len(items) >= 14:
            break
    return items


def figma_frames(
    project_name: str | None,
    pages: list,
    design_system: dict | None,
) -> dict:
    """Return a Figma plugin-friendly frame tree for every project page."""
    ds = normalize_design_system(design_system)
    colors = ds['tokens']['colors']
    frames: list[dict] = []
    for page_index, page in enumerate(pages):
        html = getattr(page, 'html', None) or ''
        title = (
            getattr(page, 'title', None) or getattr(page, 'slug', None) or f'Page {page_index + 1}'
        )
        slug = getattr(page, 'slug', None) or f'page-{page_index + 1}'
        sections = split_sections(html)
        if not sections:
            sections = [{'id': 'page', 'tag': 'section', 'title': title, 'index': 0, 'html': html}]
        y = 0
        section_frames: list[dict] = []
        for index, section in enumerate(sections):
            texts = _section_text_items(section.get('html') or '')
            tag = section.get('tag') or 'section'
            if tag == 'nav':
                height = 96
            elif tag == 'header':
                height = 120
            elif tag == 'footer':
                height = 240
            elif index == 0:
                height = 560
            else:
                height = max(260, 140 + len(texts) * 64)
            background = colors['background'] if index % 2 == 0 else colors['surface']
            section_frames.append(
                {
                    'name': section.get('title') or section.get('id') or f'Section {index + 1}',
                    'id': section.get('id') or f'section-{index + 1}',
                    'x': 0,
                    'y': y,
                    'width': 1440,
                    'height': height,
                    'background': background,
                    'textColor': colors['text'],
                    'mutedColor': colors['muted'],
                    'primaryColor': colors['primary'],
                    'texts': texts,
                }
            )
            y += height
        frames.append(
            {
                'name': title,
                'slug': slug,
                'width': 1440,
                'height': max(y, 400),
                'background': colors['background'],
                'sections': section_frames,
            }
        )
    return {
        'name': project_name or ds['name'],
        'source': 'purl',
        'width': 1440,
        'frames': frames,
    }


def shadcn_css(design_system: dict | None) -> str:
    """Return CSS variables in shadcn/ui naming for easy theme adoption."""
    ds = normalize_design_system(design_system)
    colors = ds['tokens']['colors']
    return (
        ':root {\n'
        f'  --background: {colors["background"]};\n'
        f'  --foreground: {colors["text"]};\n'
        f'  --card: {colors["surface"]};\n'
        f'  --card-foreground: {colors["text"]};\n'
        f'  --primary: {colors["primary"]};\n'
        f'  --primary-foreground: #FFFFFF;\n'
        f'  --muted: {colors["muted"]};\n'
        f'  --border: {colors["border"]};\n'
        f'  --radius: {ds["tokens"]["radii"][0] if ds["tokens"]["radii"] else "8px"};\n'
        '}\n'
    )
