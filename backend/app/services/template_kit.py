"""Shared visual kit for built-in starter templates.

Every starter template is rendered from one small design system: two font
families, a compact palette, a fixed type scale and inline SVG artwork. That
keeps templates deterministic, offline-safe and easy to pass through the QA
and design-critique services.
"""

from __future__ import annotations

from html import escape
from urllib.parse import quote

PALETTES: dict[str, dict[str, str]] = {
    'warm': {
        'bg': '#F7F3EC',
        'surface': '#FFFFFF',
        'ink': '#1C1917',
        'muted': '#57534E',
        'line': '#D8D0C4',
        'primary': '#9A3412',
        'primary_dark': '#7C2D12',
        'accent': '#2F5D50',
        'soft': '#EFE7DA',
    },
    'forest': {
        'bg': '#F4F7F2',
        'surface': '#FFFFFF',
        'ink': '#14231C',
        'muted': '#4B5F55',
        'line': '#D3DDD5',
        'primary': '#1F5A45',
        'primary_dark': '#164234',
        'accent': '#A15C2F',
        'soft': '#E5EEE7',
    },
    'blue': {
        'bg': '#F5F7FA',
        'surface': '#FFFFFF',
        'ink': '#111827',
        'muted': '#4B5563',
        'line': '#D7DEE8',
        'primary': '#1D4ED8',
        'primary_dark': '#1E3A8A',
        'accent': '#B45309',
        'soft': '#E8EEF8',
    },
    'plum': {
        'bg': '#FBF5F2',
        'surface': '#FFFFFF',
        'ink': '#241A1C',
        'muted': '#62525A',
        'line': '#E7D9D4',
        'primary': '#9D2A4B',
        'primary_dark': '#761D37',
        'accent': '#2F5D50',
        'soft': '#F4E4DE',
    },
    'swiss': {
        'bg': '#F2F0EB',
        'surface': '#FFFFFF',
        'ink': '#111111',
        'muted': '#4A4A4A',
        'line': '#D8D5CE',
        'primary': '#C92A1D',
        'primary_dark': '#991E14',
        'accent': '#111111',
        'soft': '#E6E3DC',
    },
    'editorial': {
        'bg': '#F6F1E7',
        'surface': '#FFFDF8',
        'ink': '#1A1712',
        'muted': '#5A5147',
        'line': '#D9CDBB',
        'primary': '#7A2E2E',
        'primary_dark': '#571F1F',
        'accent': '#2F5D50',
        'soft': '#EDE3D2',
    },
    'brutalist': {
        'bg': '#F5F1E8',
        'surface': '#FFFFFF',
        'ink': '#111111',
        'muted': '#3F3A32',
        'line': '#111111',
        'primary': '#C92A1D',
        'primary_dark': '#991E14',
        'accent': '#FFE600',
        'soft': '#EDE6D6',
    },
    'minimal': {
        'bg': '#FAFAF7',
        'surface': '#FFFFFF',
        'ink': '#2B2B2B',
        'muted': '#66635C',
        'line': '#E3E1DA',
        'primary': '#2B2B2B',
        'primary_dark': '#111111',
        'accent': '#8A8F7D',
        'soft': '#F1F0EA',
    },
    'morrow-warm': {
        'bg': '#F3E9D7',
        'surface': '#FFF9EF',
        'ink': '#3E2F25',
        'muted': '#6B5646',
        'line': '#DCC9AE',
        'primary': '#A34A2B',
        'primary_dark': '#843A1F',
        'accent': '#5B6B3A',
        'soft': '#EADCC4',
    },
    'playful': {
        'bg': '#FFF3D6',
        'surface': '#FFFFFF',
        'ink': '#231F20',
        'muted': '#5B4E50',
        'line': '#231F20',
        'primary': '#D6336C',
        'primary_dark': '#A61E4D',
        'accent': '#1F6F8B',
        'soft': '#FFE0A3',
    },
    'retro': {
        'bg': '#0B0F0A',
        'surface': '#111A10',
        'ink': '#8DFF6A',
        'muted': '#5FAF4A',
        'line': '#2D5A24',
        'primary': '#8DFF6A',
        'primary_dark': '#6FCC52',
        'accent': '#FFB000',
        'soft': '#162414',
    },
}

_BASE_CSS = """
*, *::before, *::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
:root {
  --bg: __BG__;
  --surface: __SURFACE__;
  --ink: __INK__;
  --muted: __MUTED__;
  --line: __LINE__;
  --primary: __PRIMARY__;
  --primary-dark: __PRIMARY_DARK__;
  --accent: __ACCENT__;
  --soft: __SOFT__;
  --display: __DISPLAY_FONT__;
  --body: __BODY_FONT__;
}
body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: var(--body);
  font-size: 16px;
  line-height: 1.6;
}
img { display: block; max-width: 100%; height: auto; }
svg { display: block; max-width: 100%; }
a { color: inherit; text-decoration: none; }
button, input, select, textarea { font: inherit; }
h1, h2, h3 {
  margin: 0 0 16px;
  font-family: var(--display);
  font-weight: 700;
  line-height: 1.15;
  letter-spacing: -0.015em;
  overflow-wrap: break-word;
}
h1 { font-size: 44px; }
h2 { font-size: 32px; }
h3 { font-size: 20px; }
p { margin: 0 0 16px; color: var(--muted); overflow-wrap: break-word; }
ul, ol { margin: 0 0 16px; padding-left: 20px; color: var(--muted); }
li { margin-bottom: 8px; }
figure { margin: 0; }
figcaption { margin-top: 8px; font-size: 14px; color: var(--muted); }
strong { color: var(--ink); }
.container { width: 100%; max-width: 1120px; margin: 0 auto; padding: 0 24px; }
.section { padding: 72px 0; }
.section-tight { padding: 48px 0; }
.site-header {
  position: relative;
  z-index: 2;
  background: var(--surface);
  border-bottom: 1px solid var(--line);
}
.header-inner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding-top: 16px;
  padding-bottom: 16px;
}
.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-family: var(--display);
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -0.01em;
}
.brand-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: var(--primary);
  color: var(--surface);
  font-size: 14px;
  font-weight: 700;
}
.nav { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 20px; }
.nav a { font-size: 14px; color: var(--muted); padding: 6px 0; }
.nav a:hover, .nav a:focus-visible { color: var(--primary); }
.nav .nav-cta { color: var(--surface); background: var(--primary); padding: 10px 16px; border-radius: 8px; }
.nav .nav-cta:hover, .nav .nav-cta:focus-visible { color: var(--surface); background: var(--primary-dark); }
.button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 44px;
  padding: 12px 20px;
  border: 1px solid var(--primary);
  border-radius: 8px;
  background: var(--primary);
  color: var(--surface);
  font-size: 16px;
  font-weight: 600;
  line-height: 1.2;
  cursor: pointer;
  text-align: center;
  transition: background 160ms ease, border-color 160ms ease, color 160ms ease;
}
.button:hover, .button:focus-visible { background: var(--primary-dark); border-color: var(--primary-dark); color: var(--surface); }
.button.secondary { background: var(--surface); color: var(--ink); border-color: var(--line); }
.button.secondary:hover, .button.secondary:focus-visible { border-color: var(--primary); color: var(--primary); background: var(--surface); }
.button.ghost { background: transparent; color: var(--ink); border-color: var(--line); }
.button.ghost:hover, .button.ghost:focus-visible { border-color: var(--primary); color: var(--primary); background: var(--surface); }
.text-link { display: inline-flex; align-items: center; gap: 6px; color: var(--primary-dark); font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }
.text-link:hover, .text-link:focus-visible { color: var(--ink); }
.eyebrow { margin: 0 0 12px; font-size: 12px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: var(--primary-dark); }
.lead { font-size: 18px; line-height: 1.55; color: var(--muted); }
.small { font-size: 14px; }
.muted { color: var(--muted); }
.card {
  min-width: 0;
  padding: 24px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: var(--surface);
  box-shadow: 0 1px 2px var(--line);
}
.card h3 { margin-bottom: 8px; }
.card p:last-child { margin-bottom: 0; }
.grid { display: grid; gap: 24px; }
.grid-2 { display: grid; gap: 32px; grid-template-columns: repeat(2, minmax(0, 1fr)); }
.grid-3 { display: grid; gap: 24px; grid-template-columns: repeat(3, minmax(0, 1fr)); }
.grid-4 { display: grid; gap: 20px; grid-template-columns: repeat(4, minmax(0, 1fr)); }
.media {
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: var(--soft);
}
.media img { width: 100%; height: auto; }
.pill {
  display: inline-flex;
  align-items: center;
  padding: 4px 10px;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: var(--soft);
  color: var(--ink);
  font-size: 12px;
  font-weight: 600;
}
.tag { display: inline-block; margin-right: 8px; margin-bottom: 8px; padding: 4px 10px; border: 1px solid var(--line); border-radius: 999px; font-size: 12px; color: var(--muted); }
.check-list { list-style: none; padding: 0; margin: 0 0 20px; }
.check-list li { position: relative; padding-left: 24px; color: var(--muted); }
.check-list li::before { content: "✓"; position: absolute; left: 0; color: var(--primary); font-weight: 700; }
.hero { padding: 72px 0 56px; }
.hero-grid { display: grid; gap: 40px; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); align-items: center; }
.hero-copy h1 { margin-bottom: 20px; }
.hero-actions { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 16px; margin-top: 24px; }
.metrics { display: grid; gap: 20px; grid-template-columns: repeat(3, minmax(0, 1fr)); margin-top: 32px; padding-top: 24px; border-top: 1px solid var(--line); }
.metric strong { display: block; font-family: var(--display); font-size: 32px; line-height: 1.1; color: var(--ink); }
.metric span { font-size: 14px; color: var(--muted); }
.site-footer { margin-top: 0; padding: 48px 0 32px; border-top: 1px solid var(--line); background: var(--surface); }
.footer-grid { display: grid; gap: 32px; grid-template-columns: minmax(0, 1.4fr) repeat(3, minmax(0, 1fr)); }
.footer-grid h2 { margin-bottom: 12px; font-family: var(--body); font-size: 14px; letter-spacing: 0.04em; text-transform: uppercase; color: var(--ink); }
.footer-grid ul { list-style: none; padding: 0; margin: 0; }
.footer-grid li { margin-bottom: 4px; }
.footer-grid a { font-size: 14px; color: var(--muted); }
.footer-grid a:hover, .footer-grid a:focus-visible { color: var(--primary); }
.footer-bottom { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; margin-top: 32px; padding-top: 20px; border-top: 1px solid var(--line); font-size: 14px; color: var(--muted); }
.field { display: flex; flex-direction: column; gap: 6px; margin-bottom: 16px; }
.field label { font-size: 14px; font-weight: 600; color: var(--ink); }
.field input, .field select, .field textarea {
  width: 100%;
  min-height: 44px;
  padding: 12px 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink);
}
.field textarea { min-height: 120px; resize: vertical; }
.field input:focus-visible, .field select:focus-visible, .field textarea:focus-visible,
.button:focus-visible, a:focus-visible, summary:focus-visible {
  outline: 2px solid var(--primary);
  outline-offset: 2px;
}
.form-note { font-size: 14px; color: var(--muted); }
.error-text { font-size: 14px; color: var(--primary); }
.divider { height: 1px; margin: 24px 0; border: 0; background: var(--line); }
.sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }
.table-wrap { width: 100%; overflow-x: auto; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); }
table { width: 100%; border-collapse: collapse; min-width: 560px; }
caption { padding: 16px 20px; text-align: left; font-size: 14px; color: var(--muted); }
th, td { padding: 14px 20px; border-bottom: 1px solid var(--line); text-align: left; font-size: 14px; }
th { font-size: 12px; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); }
tr:last-child td { border-bottom: 0; }
.faq-list { display: grid; gap: 12px; }
details { border: 1px solid var(--line); border-radius: 12px; background: var(--surface); padding: 0 20px; }
summary { padding: 18px 0; font-weight: 600; cursor: pointer; }
details p { padding-bottom: 18px; margin: 0; }
.code-block { margin: 0 0 20px; padding: 20px; overflow-x: auto; border: 1px solid var(--line); border-radius: 12px; background: var(--soft); color: var(--ink); font-size: 14px; line-height: 1.6; }
.code-block code { font-family: var(--body); }
.article-body { max-width: 720px; margin: 0 auto; }
.article-body h2 { margin-top: 40px; }
.article-body p, .article-body li { font-size: 18px; line-height: 1.65; }
.quote { margin: 0; padding: 24px; border-left: 4px solid var(--primary); background: var(--soft); border-radius: 0 12px 12px 0; }
.quote p { font-family: var(--display); font-size: 20px; line-height: 1.4; color: var(--ink); }
.quote cite { font-size: 14px; font-style: normal; color: var(--muted); }
.cta-band { padding: 48px; border: 1px solid var(--line); border-radius: 12px; background: var(--soft); text-align: center; }
.cta-band .eyebrow { color: var(--primary-dark); }
.cta-band h2 { max-width: 640px; margin: 0 auto 12px; }
.cta-band p { max-width: 560px; margin: 0 auto 24px; }
.breadcrumb { display: flex; flex-wrap: wrap; gap: 8px; padding: 20px 0; font-size: 14px; color: var(--muted); }
.breadcrumb a { color: var(--muted); text-decoration: underline; text-underline-offset: 3px; }
.breadcrumb a:hover { color: var(--primary); }
@media (max-width: 900px) {
  .hero-grid, .grid-2, .grid-3, .grid-4, .metrics, .footer-grid { grid-template-columns: minmax(0, 1fr); }
  .section { padding: 56px 0; }
  .hero { padding: 48px 0 40px; }
}
@media (max-width: 720px) {
  h1 { font-size: 32px; }
  h2 { font-size: 24px; }
  .container { padding: 0 18px; }
  .section { padding: 44px 0; }
  .hero { padding: 36px 0 32px; }
  .cta-band { padding: 28px 20px; }
  .card { padding: 20px; }
  a, button, input, select, textarea { min-height: 44px; }
  a, button { min-width: 44px; }
  a { display: inline-flex; align-items: center; }
  .nav { gap: 4px 14px; }
  .header-inner { padding-top: 12px; padding-bottom: 12px; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition-duration: 0.01ms !important; scroll-behavior: auto !important; }
}
"""


def base_css(
    palette: dict[str, str],
    *,
    display_font: str = 'Georgia, "Times New Roman", serif',
    body_font: str = 'system-ui, -apple-system, "Segoe UI", sans-serif',
) -> str:
    css = _BASE_CSS
    replacements = {
        '__BG__': palette['bg'],
        '__SURFACE__': palette['surface'],
        '__INK__': palette['ink'],
        '__MUTED__': palette['muted'],
        '__LINE__': palette['line'],
        '__PRIMARY__': palette['primary'],
        '__PRIMARY_DARK__': palette['primary_dark'],
        '__ACCENT__': palette['accent'],
        '__SOFT__': palette['soft'],
        '__DISPLAY_FONT__': display_font,
        '__BODY_FONT__': body_font,
    }
    for key, value in replacements.items():
        css = css.replace(key, value)
    return css


def svg_uri(svg: str) -> str:
    compact = ' '.join(svg.split())
    return 'data:image/svg+xml,' + quote(compact, safe='')


def _palette_svg(p: dict[str, str], body: str, width: int = 640, height: int = 420) -> str:
    return svg_uri(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">{body}</svg>'
    )


def art_ui(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="56" y="48" width="528" height="324" rx="14" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="56" y="48" width="528" height="44" rx="14" fill="{p["ink"]}"/>'
        f'<circle cx="82" cy="70" r="6" fill="{p["primary"]}"/><circle cx="102" cy="70" r="6" fill="{p["accent"]}"/><circle cx="122" cy="70" r="6" fill="{p["soft"]}"/>'
        f'<rect x="84" y="116" width="160" height="16" rx="8" fill="{p["line"]}"/>'
        f'<rect x="84" y="148" width="112" height="12" rx="6" fill="{p["soft"]}"/>'
        f'<rect x="84" y="188" width="196" height="152" rx="10" fill="{p["soft"]}"/>'
        f'<path d="M104 304 L140 262 L174 280 L214 228 L256 246" fill="none" stroke="{p["primary"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="214" cy="228" r="8" fill="{p["primary"]}"/>'
        f'<rect x="312" y="116" width="232" height="80" rx="10" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="330" y="136" width="76" height="12" rx="6" fill="{p["muted"]}"/><rect x="330" y="160" width="132" height="18" rx="9" fill="{p["primary"]}"/>'
        f'<rect x="312" y="216" width="108" height="124" rx="10" fill="{p["accent"]}"/>'
        f'<rect x="436" y="216" width="108" height="124" rx="10" fill="{p["soft"]}"/>'
        f'<rect x="456" y="244" width="68" height="10" rx="5" fill="{p["muted"]}"/>'
        f'<rect x="456" y="270" width="48" height="24" rx="6" fill="{p["primary"]}"/>',
    )


def art_dashboard(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="40" y="36" width="560" height="348" rx="16" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="40" y="36" width="128" height="348" rx="16" fill="{p["ink"]}"/>'
        f'<rect x="64" y="72" width="80" height="14" rx="7" fill="{p["primary"]}"/>'
        f'<rect x="64" y="120" width="64" height="10" rx="5" fill="{p["soft"]}"/>'
        f'<rect x="64" y="150" width="80" height="10" rx="5" fill="{p["soft"]}"/>'
        f'<rect x="64" y="180" width="56" height="10" rx="5" fill="{p["soft"]}"/>'
        f'<rect x="64" y="210" width="72" height="10" rx="5" fill="{p["soft"]}"/>'
        f'<rect x="196" y="64" width="120" height="14" rx="7" fill="{p["ink"]}"/>'
        f'<rect x="196" y="104" width="112" height="70" rx="10" fill="{p["soft"]}"/>'
        f'<rect x="324" y="104" width="112" height="70" rx="10" fill="{p["soft"]}"/>'
        f'<rect x="452" y="104" width="112" height="70" rx="10" fill="{p["soft"]}"/>'
        f'<rect x="212" y="122" width="48" height="10" rx="5" fill="{p["muted"]}"/><rect x="212" y="142" width="64" height="18" rx="6" fill="{p["primary"]}"/>'
        f'<rect x="340" y="122" width="48" height="10" rx="5" fill="{p["muted"]}"/><rect x="340" y="142" width="52" height="18" rx="6" fill="{p["accent"]}"/>'
        f'<rect x="468" y="122" width="48" height="10" rx="5" fill="{p["muted"]}"/><rect x="468" y="142" width="60" height="18" rx="6" fill="{p["ink"]}"/>'
        f'<rect x="196" y="196" width="368" height="160" rx="10" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="216" y="292" width="28" height="44" rx="4" fill="{p["soft"]}"/>'
        f'<rect x="260" y="268" width="28" height="68" rx="4" fill="{p["soft"]}"/>'
        f'<rect x="304" y="244" width="28" height="92" rx="4" fill="{p["primary"]}"/>'
        f'<rect x="348" y="276" width="28" height="60" rx="4" fill="{p["soft"]}"/>'
        f'<rect x="392" y="228" width="28" height="108" rx="4" fill="{p["accent"]}"/>'
        f'<rect x="436" y="252" width="28" height="84" rx="4" fill="{p["soft"]}"/>'
        f'<rect x="480" y="212" width="28" height="124" rx="4" fill="{p["primary"]}"/>',
    )


def art_pricing(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<circle cx="530" cy="96" r="72" fill="{p["accent"]}"/>'
        f'<circle cx="110" cy="332" r="90" fill="{p["surface"]}"/>'
        f'<rect x="86" y="112" width="148" height="220" rx="14" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="110" y="140" width="72" height="12" rx="6" fill="{p["muted"]}"/><rect x="110" y="168" width="92" height="26" rx="6" fill="{p["ink"]}"/>'
        f'<rect x="110" y="220" width="100" height="8" rx="4" fill="{p["soft"]}"/><rect x="110" y="240" width="84" height="8" rx="4" fill="{p["soft"]}"/><rect x="110" y="284" width="100" height="28" rx="8" fill="{p["primary"]}"/>'
        f'<rect x="246" y="74" width="148" height="278" rx="14" fill="{p["ink"]}"/>'
        f'<rect x="270" y="104" width="72" height="12" rx="6" fill="{p["soft"]}"/><rect x="270" y="132" width="100" height="30" rx="6" fill="{p["accent"]}"/>'
        f'<rect x="270" y="190" width="100" height="8" rx="4" fill="{p["muted"]}"/><rect x="270" y="210" width="84" height="8" rx="4" fill="{p["muted"]}"/><rect x="270" y="230" width="92" height="8" rx="4" fill="{p["muted"]}"/>'
        f'<rect x="270" y="286" width="100" height="32" rx="8" fill="{p["primary"]}"/>'
        f'<rect x="406" y="112" width="148" height="220" rx="14" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="430" y="140" width="72" height="12" rx="6" fill="{p["muted"]}"/><rect x="430" y="168" width="92" height="26" rx="6" fill="{p["ink"]}"/>'
        f'<rect x="430" y="220" width="100" height="8" rx="4" fill="{p["soft"]}"/><rect x="430" y="240" width="84" height="8" rx="4" fill="{p["soft"]}"/><rect x="430" y="284" width="100" height="28" rx="8" fill="{p["accent"]}"/>',
    )


def art_signup(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="70" y="54" width="500" height="312" rx="16" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="70" y="54" width="210" height="312" rx="16" fill="{p["primary"]}"/>'
        f'<circle cx="175" cy="150" r="44" fill="{p["surface"]}"/>'
        f'<path d="M152 152 L170 170 L202 132" fill="none" stroke="{p["primary"]}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="112" y="224" width="126" height="12" rx="6" fill="{p["soft"]}"/>'
        f'<rect x="112" y="250" width="96" height="10" rx="5" fill="{p["soft"]}"/>'
        f'<rect x="316" y="98" width="150" height="16" rx="8" fill="{p["ink"]}"/>'
        f'<rect x="316" y="140" width="212" height="36" rx="8" fill="{p["bg"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="316" y="192" width="212" height="36" rx="8" fill="{p["bg"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="316" y="252" width="212" height="38" rx="8" fill="{p["primary"]}"/>'
        f'<rect x="342" y="267" width="160" height="10" rx="5" fill="{p["surface"]}"/>'
        f'<rect x="316" y="312" width="128" height="10" rx="5" fill="{p["soft"]}"/>',
    )


def art_portfolio(p: dict[str, str], variant: int = 0) -> str:
    accents = (p['primary'], p['accent'], p['ink'], p['muted'])
    a = accents[variant % len(accents)]
    b = accents[(variant + 1) % len(accents)]
    return _palette_svg(
        p,
        f'<rect width="640" height="440" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="56" y="56" width="300" height="328" rx="14" fill="{a}"/>'
        f'<circle cx="426" cy="160" r="112" fill="{b}"/>'
        f'<rect x="338" y="264" width="246" height="120" rx="14" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="86" y="96" width="140" height="14" rx="7" fill="{p["surface"]}"/>'
        f'<rect x="86" y="126" width="96" height="10" rx="5" fill="{p["surface"]}"/>'
        f'<rect x="86" y="300" width="180" height="44" rx="8" fill="{p["surface"]}"/>'
        f'<rect x="364" y="292" width="120" height="12" rx="6" fill="{p["ink"]}"/>'
        f'<rect x="364" y="318" width="190" height="10" rx="5" fill="{p["muted"]}"/>'
        f'<rect x="364" y="340" width="150" height="10" rx="5" fill="{p["line"]}"/>',
        height=440,
    )


def art_product(p: dict[str, str], kind: str = 'mug') -> str:
    if kind == 'mug':
        return _palette_svg(
            p,
            f'<rect width="640" height="480" rx="18" fill="{p["soft"]}"/>'
            f'<ellipse cx="320" cy="392" rx="190" ry="34" fill="{p["line"]}"/>'
            f'<rect x="196" y="176" width="226" height="184" rx="28" fill="{p["primary"]}"/>'
            f'<path d="M422 218 C504 218 504 318 422 318" fill="none" stroke="{p["primary"]}" stroke-width="28"/>'
            f'<ellipse cx="309" cy="176" rx="113" ry="28" fill="{p["surface"]}"/>'
            f'<ellipse cx="309" cy="176" rx="86" ry="18" fill="{p["ink"]}"/>'
            f'<circle cx="270" cy="140" r="14" fill="{p["surface"]}"/>'
            f'<circle cx="310" cy="118" r="18" fill="{p["surface"]}"/>'
            f'<circle cx="352" cy="140" r="12" fill="{p["surface"]}"/>',
            height=480,
        )
    if kind == 'tumbler':
        return _palette_svg(
            p,
            f'<rect width="640" height="480" rx="18" fill="{p["soft"]}"/>'
            f'<ellipse cx="320" cy="410" rx="160" ry="28" fill="{p["line"]}"/>'
            f'<rect x="256" y="96" width="128" height="304" rx="34" fill="{p["primary"]}"/>'
            f'<rect x="272" y="72" width="96" height="40" rx="16" fill="{p["ink"]}"/>'
            f'<rect x="286" y="52" width="68" height="24" rx="10" fill="{p["accent"]}"/>'
            f'<rect x="256" y="208" width="128" height="18" fill="{p["surface"]}"/>'
            f'<circle cx="320" cy="292" r="24" fill="{p["surface"]}"/>'
            f'<path d="M306 292 L318 304 L336 282" fill="none" stroke="{p["primary"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>',
            height=480,
        )
    return _palette_svg(
        p,
        f'<rect width="640" height="480" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="170" y="150" width="300" height="230" rx="20" fill="{p["primary"]}"/>'
        f'<rect x="198" y="112" width="244" height="56" rx="14" fill="{p["ink"]}"/>'
        f'<circle cx="320" cy="262" r="58" fill="{p["surface"]}"/>'
        f'<path d="M292 262 C310 224 350 224 350 262 C350 292 310 300 292 262 Z" fill="{p["accent"]}"/>',
        height=480,
    )


def art_article(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="76" y="70" width="310" height="280" rx="12" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="108" y="106" width="176" height="18" rx="9" fill="{p["ink"]}"/>'
        f'<rect x="108" y="140" width="244" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="108" y="164" width="222" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="108" y="188" width="236" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="108" y="212" width="160" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="108" y="262" width="110" height="44" rx="8" fill="{p["primary"]}"/>'
        f'<circle cx="492" cy="178" r="82" fill="{p["accent"]}"/>'
        f'<rect x="430" y="278" width="180" height="66" rx="12" fill="{p["ink"]}"/>'
        f'<rect x="454" y="298" width="100" height="10" rx="5" fill="{p["surface"]}"/>'
        f'<rect x="454" y="318" width="132" height="8" rx="4" fill="{p["muted"]}"/>',
    )


def art_abstract(p: dict[str, str], variant: int = 0) -> str:
    shapes = [
        f'<circle cx="210" cy="190" r="120" fill="{p["primary"]}"/><rect x="300" y="110" width="240" height="220" rx="24" fill="{p["accent"]}"/><circle cx="450" cy="170" r="56" fill="{p["surface"]}"/>',
        f'<rect x="80" y="80" width="220" height="260" rx="18" fill="{p["primary"]}"/><circle cx="430" cy="180" r="130" fill="{p["soft"]}"/><rect x="330" y="210" width="220" height="130" rx="18" fill="{p["ink"]}"/>',
        f'<path d="M90 330 L230 90 L370 330 Z" fill="{p["accent"]}"/><circle cx="440" cy="170" r="100" fill="{p["primary"]}"/><rect x="130" y="270" width="380" height="60" rx="14" fill="{p["ink"]}"/>',
    ]
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>' + shapes[variant % len(shapes)],
    )


def art_map(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="360" rx="18" fill="{p["soft"]}"/>'
        f'<path d="M0 250 L160 190 L300 230 L460 150 L640 210 L640 360 L0 360 Z" fill="{p["line"]}"/>'
        f'<path d="M0 290 L180 240 L360 280 L520 220 L640 260 L640 360 L0 360 Z" fill="{p["surface"]}"/>'
        f'<path d="M80 310 C200 240 340 340 560 240" fill="none" stroke="{p["primary"]}" stroke-width="6" stroke-dasharray="12 10"/>'
        f'<circle cx="308" cy="170" r="30" fill="{p["primary"]}"/><circle cx="308" cy="170" r="12" fill="{p["surface"]}"/>'
        f'<rect x="210" y="56" width="196" height="64" rx="12" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="234" y="78" width="112" height="12" rx="6" fill="{p["ink"]}"/>'
        f'<rect x="234" y="98" width="72" height="8" rx="4" fill="{p["muted"]}"/>',
        height=360,
    )


def art_calendar(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="120" y="70" width="400" height="290" rx="16" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="120" y="70" width="400" height="64" rx="16" fill="{p["primary"]}"/>'
        f'<rect x="152" y="96" width="120" height="14" rx="7" fill="{p["surface"]}"/>'
        f'<rect x="152" y="164" width="56" height="44" rx="8" fill="{p["soft"]}"/>'
        f'<rect x="224" y="164" width="56" height="44" rx="8" fill="{p["soft"]}"/>'
        f'<rect x="296" y="164" width="56" height="44" rx="8" fill="{p["primary"]}"/>'
        f'<rect x="368" y="164" width="56" height="44" rx="8" fill="{p["soft"]}"/>'
        f'<rect x="440" y="164" width="48" height="44" rx="8" fill="{p["soft"]}"/>'
        f'<rect x="152" y="228" width="56" height="44" rx="8" fill="{p["soft"]}"/>'
        f'<rect x="224" y="228" width="56" height="44" rx="8" fill="{p["soft"]}"/>'
        f'<rect x="296" y="228" width="56" height="44" rx="8" fill="{p["soft"]}"/>'
        f'<rect x="368" y="228" width="56" height="44" rx="8" fill="{p["soft"]}"/>'
        f'<rect x="440" y="228" width="48" height="44" rx="8" fill="{p["soft"]}"/>'
        f'<rect x="152" y="292" width="160" height="16" rx="8" fill="{p["accent"]}"/>',
    )


def art_guide(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="170" y="56" width="300" height="320" rx="14" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="170" y="56" width="300" height="86" rx="14" fill="{p["primary"]}"/>'
        f'<rect x="204" y="86" width="160" height="16" rx="8" fill="{p["surface"]}"/>'
        f'<rect x="204" y="112" width="104" height="10" rx="5" fill="{p["soft"]}"/>'
        f'<circle cx="216" cy="196" r="12" fill="{p["accent"]}"/><rect x="244" y="188" width="180" height="12" rx="6" fill="{p["ink"]}"/>'
        f'<circle cx="216" cy="246" r="12" fill="{p["accent"]}"/><rect x="244" y="238" width="150" height="12" rx="6" fill="{p["ink"]}"/>'
        f'<circle cx="216" cy="296" r="12" fill="{p["accent"]}"/><rect x="244" y="288" width="170" height="12" rx="6" fill="{p["ink"]}"/>'
        f'<rect x="204" y="330" width="110" height="10" rx="5" fill="{p["line"]}"/>'
        f'<circle cx="512" cy="120" r="48" fill="{p["accent"]}"/><path d="M492 120 L506 134 L534 104" fill="none" stroke="{p["surface"]}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>',
    )


def art_webinar(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="80" y="64" width="480" height="276" rx="16" fill="{p["ink"]}"/>'
        f'<rect x="112" y="96" width="416" height="212" rx="10" fill="{p["surface"]}"/>'
        f'<rect x="144" y="128" width="180" height="18" rx="9" fill="{p["ink"]}"/>'
        f'<rect x="144" y="160" width="240" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="144" y="184" width="200" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="144" y="220" width="140" height="48" rx="8" fill="{p["primary"]}"/>'
        f'<circle cx="430" cy="192" r="58" fill="{p["accent"]}"/>'
        f'<circle cx="430" cy="176" r="20" fill="{p["surface"]}"/>'
        f'<path d="M396 230 C400 198 460 198 464 230 Z" fill="{p["surface"]}"/>'
        f'<rect x="280" y="340" width="80" height="28" rx="6" fill="{p["ink"]}"/>'
        f'<rect x="230" y="366" width="180" height="12" rx="6" fill="{p["ink"]}"/>',
    )


def art_waitlist(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<circle cx="170" cy="150" r="72" fill="{p["primary"]}"/>'
        f'<circle cx="240" cy="210" r="56" fill="{p["accent"]}"/>'
        f'<circle cx="320" cy="260" r="44" fill="{p["ink"]}"/>'
        f'<rect x="390" y="92" width="180" height="238" rx="14" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="418" y="124" width="96" height="14" rx="7" fill="{p["ink"]}"/>'
        f'<rect x="418" y="154" width="124" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="418" y="178" width="110" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="418" y="220" width="124" height="44" rx="8" fill="{p["primary"]}"/>'
        f'<rect x="440" y="238" width="80" height="8" rx="4" fill="{p["surface"]}"/>'
        f'<rect x="418" y="290" width="72" height="10" rx="5" fill="{p["muted"]}"/>',
    )


def art_storefront(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="64" y="80" width="512" height="264" rx="16" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="64" y="80" width="512" height="54" rx="16" fill="{p["ink"]}"/>'
        f'<rect x="96" y="100" width="120" height="14" rx="7" fill="{p["surface"]}"/>'
        f'<rect x="96" y="166" width="132" height="142" rx="10" fill="{p["primary"]}"/>'
        f'<rect x="254" y="166" width="132" height="142" rx="10" fill="{p["accent"]}"/>'
        f'<rect x="412" y="166" width="132" height="142" rx="10" fill="{p["soft"]}"/>'
        f'<circle cx="162" cy="226" r="34" fill="{p["surface"]}"/>'
        f'<rect x="300" y="210" width="40" height="54" rx="8" fill="{p["surface"]}"/>'
        f'<rect x="450" y="204" width="56" height="42" rx="8" fill="{p["ink"]}"/>'
        f'<rect x="96" y="326" width="180" height="10" rx="5" fill="{p["muted"]}"/>',
    )


def art_casestudy(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="64" y="64" width="512" height="292" rx="16" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="96" y="96" width="140" height="14" rx="7" fill="{p["muted"]}"/>'
        f'<rect x="96" y="140" width="60" height="164" rx="6" fill="{p["line"]}"/>'
        f'<rect x="176" y="196" width="60" height="108" rx="6" fill="{p["line"]}"/>'
        f'<rect x="256" y="160" width="60" height="144" rx="6" fill="{p["primary"]}"/>'
        f'<rect x="336" y="120" width="60" height="184" rx="6" fill="{p["primary"]}"/>'
        f'<circle cx="478" cy="166" r="58" fill="{p["accent"]}"/>'
        f'<path d="M452 166 L470 184 L506 144" fill="none" stroke="{p["surface"]}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="420" y="252" width="116" height="12" rx="6" fill="{p["ink"]}"/>'
        f'<rect x="420" y="276" width="88" height="10" rx="5" fill="{p["muted"]}"/>',
    )


def art_docs(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="64" y="58" width="512" height="304" rx="16" fill="{p["ink"]}"/>'
        f'<rect x="64" y="58" width="512" height="44" rx="16" fill="{p["soft"]}"/>'
        f'<circle cx="92" cy="80" r="6" fill="{p["primary"]}"/><circle cx="112" cy="80" r="6" fill="{p["accent"]}"/><circle cx="132" cy="80" r="6" fill="{p["muted"]}"/>'
        f'<rect x="96" y="136" width="90" height="12" rx="6" fill="{p["accent"]}"/>'
        f'<rect x="96" y="168" width="190" height="12" rx="6" fill="{p["soft"]}"/>'
        f'<rect x="96" y="196" width="150" height="12" rx="6" fill="{p["soft"]}"/>'
        f'<rect x="96" y="224" width="210" height="12" rx="6" fill="{p["soft"]}"/>'
        f'<rect x="96" y="252" width="120" height="12" rx="6" fill="{p["primary"]}"/>'
        f'<rect x="96" y="292" width="180" height="12" rx="6" fill="{p["soft"]}"/>'
        f'<rect x="350" y="132" width="190" height="180" rx="12" fill="{p["surface"]}"/>'
        f'<rect x="374" y="160" width="120" height="14" rx="7" fill="{p["primary"]}"/>'
        f'<rect x="374" y="190" width="140" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="374" y="214" width="110" height="10" rx="5" fill="{p["line"]}"/>'
        f'<rect x="374" y="250" width="140" height="36" rx="8" fill="{p["soft"]}"/>',
    )


def art_faq(p: dict[str, str]) -> str:
    return _palette_svg(
        p,
        f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
        f'<circle cx="118" cy="118" r="70" fill="{p["primary"]}"/>'
        f'<circle cx="118" cy="118" r="30" fill="{p["surface"]}"/>'
        f'<rect x="196" y="82" width="356" height="82" rx="14" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="224" y="112" width="180" height="14" rx="7" fill="{p["ink"]}"/>'
        f'<rect x="196" y="184" width="356" height="82" rx="14" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="224" y="214" width="220" height="14" rx="7" fill="{p["ink"]}"/>'
        f'<rect x="196" y="286" width="356" height="82" rx="14" fill="{p["accent"]}"/>'
        f'<rect x="224" y="316" width="160" height="14" rx="7" fill="{p["surface"]}"/>'
        f'<rect x="510" y="100" width="16" height="16" rx="4" fill="{p["primary"]}"/>'
        f'<rect x="510" y="202" width="16" height="16" rx="4" fill="{p["primary"]}"/>',
    )


def art_coffee(p: dict[str, str], kind: str = 'bag') -> str:
    if kind == 'cup':
        return _palette_svg(
            p,
            f'<rect width="560" height="420" rx="18" fill="{p["soft"]}"/>'
            f'<ellipse cx="280" cy="334" rx="170" ry="30" fill="{p["line"]}"/>'
            f'<rect x="146" y="166" width="228" height="148" rx="22" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="3"/>'
            f'<path d="M374 196 C452 196 452 286 374 286" fill="none" stroke="{p["surface"]}" stroke-width="24"/>'
            f'<ellipse cx="260" cy="166" rx="114" ry="26" fill="{p["ink"]}"/>'
            f'<ellipse cx="260" cy="166" rx="84" ry="16" fill="{p["primary"]}"/>'
            f'<circle cx="216" cy="128" r="14" fill="{p["surface"]}"/>'
            f'<circle cx="260" cy="106" r="20" fill="{p["surface"]}"/>'
            f'<circle cx="306" cy="128" r="12" fill="{p["surface"]}"/>',
            width=560,
            height=420,
        )
    if kind == 'farm':
        return _palette_svg(
            p,
            f'<rect width="640" height="420" rx="18" fill="{p["soft"]}"/>'
            f'<circle cx="500" cy="104" r="58" fill="{p["accent"]}"/>'
            f'<path d="M0 286 L140 196 L260 258 L400 170 L640 264 L640 420 L0 420 Z" fill="{p["line"]}"/>'
            f'<path d="M0 330 L180 250 L340 310 L500 238 L640 300 L640 420 L0 420 Z" fill="{p["primary"]}"/>'
            f'<path d="M0 372 L200 312 L420 364 L640 318 L640 420 L0 420 Z" fill="{p["ink"]}"/>'
            f'<rect x="92" y="88" width="12" height="116" rx="6" fill="{p["ink"]}"/>'
            f'<rect x="134" y="112" width="12" height="92" rx="6" fill="{p["ink"]}"/>'
            f'<path d="M98 88 C60 64 44 88 74 106 C102 112 120 96 98 88 Z" fill="{p["accent"]}"/>'
            f'<path d="M140 112 C170 92 190 116 160 132 C138 138 122 122 140 112 Z" fill="{p["accent"]}"/>',
        )
    return _palette_svg(
        p,
        f'<rect width="480" height="520" rx="18" fill="{p["soft"]}"/>'
        f'<rect x="128" y="94" width="224" height="352" rx="18" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="3"/>'
        f'<rect x="128" y="94" width="224" height="64" rx="18" fill="{p["ink"]}"/>'
        f'<rect x="158" y="116" width="98" height="18" rx="9" fill="{p["primary"]}"/>'
        f'<circle cx="240" cy="252" r="64" fill="{p["primary"]}"/>'
        f'<path d="M204 252 C224 210 258 210 276 252 C258 286 224 286 204 252 Z" fill="{p["surface"]}"/>'
        f'<rect x="170" y="356" width="140" height="12" rx="6" fill="{p["ink"]}"/>'
        f'<rect x="170" y="382" width="94" height="10" rx="5" fill="{p["muted"]}"/>'
        f'<rect x="170" y="408" width="120" height="10" rx="5" fill="{p["line"]}"/>',
        width=480,
        height=520,
    )


def art_avatar(p: dict[str, str], initials: str = 'AM') -> str:
    return _palette_svg(
        p,
        f'<rect width="160" height="160" rx="80" fill="{p["soft"]}"/>'
        f'<circle cx="80" cy="80" r="76" fill="{p["primary"]}"/>'
        f'<circle cx="80" cy="64" r="26" fill="{p["surface"]}"/>'
        f'<path d="M34 132 C40 96 120 96 126 132 Z" fill="{p["surface"]}"/>',
        width=160,
        height=160,
    )


def img(src: str, alt: str, width: int, height: int, css_class: str = '') -> str:
    cls = f' class="{css_class}"' if css_class else ''
    return (
        f'<img src="{src}" alt="{escape(alt, quote=True)}" '
        f'width="{width}" height="{height}"{cls}>'
    )


def document(
    *,
    title: str,
    description: str,
    lang: str,
    css: str,
    body: str,
    body_attrs: str = '',
    theme_color: str = '#F7F3EC',
) -> str:
    attrs = f' {body_attrs}' if body_attrs else ''
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description, quote=True)}">
<meta name="theme-color" content="{theme_color}">
<style>{css}</style>
</head>
<body{attrs}>
{body}
</body>
</html>
"""
