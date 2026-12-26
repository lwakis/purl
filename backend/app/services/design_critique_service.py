"""Deterministic design critique for generated pages.

The critique works offline and in mock mode: it inspects the document structure
and CSS declarations for hierarchy, typography, palette, spacing, responsive
layout and CTA clarity. It complements the technical QA checks with a
design-focused score and concrete, fixable observations.
"""

from __future__ import annotations

import re
from typing import Any

from bs4 import BeautifulSoup

_HEX_RE = re.compile(r'#[0-9a-fA-F]{3,8}\b')
_RGB_RE = re.compile(r'rgba?\([^)]+\)', re.IGNORECASE)
_HSL_RE = re.compile(r'hsla?\([^)]+\)', re.IGNORECASE)
_FONT_FAMILY_RE = re.compile(r'font-family\s*:\s*([^;}{]+)', re.IGNORECASE)
_FONT_SIZE_RE = re.compile(r'font-size\s*:\s*([^;}{]+)', re.IGNORECASE)
_LINE_HEIGHT_RE = re.compile(r'line-height\s*:\s*([^;}{]+)', re.IGNORECASE)
_MAX_WIDTH_RE = re.compile(r'max-width\s*:\s*([^;}{]+)', re.IGNORECASE)
_MEDIA_RE = re.compile(r'@media\b', re.IGNORECASE)
_LAYOUT_RE = re.compile(r'display\s*:\s*(?:grid|flex|inline-grid|inline-flex)', re.IGNORECASE)
_RADIUS_RE = re.compile(r'border-radius\s*:\s*([^;}{]+)', re.IGNORECASE)
_SHADOW_RE = re.compile(r'box-shadow\s*:\s*([^;}{]+)', re.IGNORECASE)
_GRADIENT_RE = re.compile(r'(?:linear|radial|conic)-gradient\(', re.IGNORECASE)
_ANIMATION_RE = re.compile(r'@keyframes\b|animation\s*:', re.IGNORECASE)
_VAR_RE = re.compile(r'var\(\s*(--[\w-]+)\s*\)')
_CUSTOM_PROP_RE = re.compile(r'(--[\w-]+)\s*:\s*([^;}{]+)')
_CTA_RE = re.compile(
    r'\b(get started|start free|start|sign up|try|buy|shop|book|contact|join|subscribe|'
    r'request|call|order|reserve|download|learn more|see pricing|get a quote|send)\b',
    re.IGNORECASE,
)
_CTA_CLASS_RE = re.compile(r'\b(btn|button|cta|primary|action)\b', re.IGNORECASE)
_PX_RE = re.compile(r'(\d+(?:\.\d+)?)px', re.IGNORECASE)
_REM_RE = re.compile(r'(\d+(?:\.\d+)?)rem', re.IGNORECASE)


def _issue(
    severity: str, category: str, message: str, fix: str = '', selector: str = ''
) -> dict[str, str]:
    issue = {
        'severity': severity,
        'category': category,
        'message': message,
        'fix': fix,
    }
    if selector:
        issue['selector'] = selector
    return issue


def _selector(element: Any) -> str:
    if element is None or not getattr(element, 'name', None):
        return ''
    if element.get('id'):
        return f'{element.name}#{element["id"]}'
    classes = [str(item) for item in (element.get('class') or []) if str(item).strip()]
    if classes:
        return f'{element.name}.{classes[0]}'
    parent = element.parent
    if parent is not None and getattr(parent, 'children', None):
        same = [child for child in parent.children if getattr(child, 'name', None) == element.name]
        if len(same) > 1:
            return f'{element.name}:nth-of-type({same.index(element) + 1})'
    return element.name


def _resolve_vars(value: str, variables: dict[str, str]) -> str:
    resolved = value
    for _ in range(3):
        updated = _VAR_RE.sub(lambda match: variables.get(match.group(1), match.group(0)), resolved)
        if updated == resolved:
            break
        resolved = updated
    return resolved


def _first_family(value: str) -> str:
    family = value.split(',')[0].strip().strip('"').strip("'")
    return family.lower()


def _font_size_px(value: str) -> float | None:
    px = _PX_RE.search(value)
    if px:
        return float(px.group(1))
    rem = _REM_RE.search(value)
    if rem:
        return float(rem.group(1)) * 16
    return None


def critique_design(html: str, design_system: dict | None = None) -> dict[str, Any]:
    """Return a deterministic design critique for *html*."""
    soup = BeautifulSoup(html, 'html.parser')
    styles = '\n'.join(tag.get_text(' ', strip=True) for tag in soup.find_all('style'))
    inline = '\n'.join(str(tag.get('style') or '') for tag in soup.find_all(style=True))
    css = styles + '\n' + inline
    variables = {name: value.strip() for name, value in _CUSTOM_PROP_RE.findall(css)}

    body = soup.body or soup
    body_text = body.get_text(' ', strip=True)
    words = len(re.findall(r'\w+', body_text))

    sections = soup.find_all(['section', 'header', 'footer', 'main', 'article', 'aside'])
    headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
    h1_count = sum(1 for heading in headings if heading.name == 'h1')
    h2_count = sum(1 for heading in headings if heading.name == 'h2')

    cta_count = 0
    cta_elements: list[Any] = []
    for element in soup.find_all(['button', 'a']):
        text = element.get_text(' ', strip=True)
        classes = ' '.join(element.get('class') or [])
        if _CTA_RE.search(text) or _CTA_CLASS_RE.search(classes):
            cta_count += 1
            cta_elements.append(element)
    first_section = sections[0] if sections else body
    h1_elements = [heading for heading in headings if heading.name == 'h1']

    font_families: set[str] = set()
    for raw in _FONT_FAMILY_RE.findall(css):
        value = _resolve_vars(raw, variables)
        family = _first_family(value)
        if family and not family.startswith('var('):
            font_families.add(family)

    font_sizes: set[str] = set()
    small_text = False
    for raw in _FONT_SIZE_RE.findall(css):
        value = _resolve_vars(raw, variables).strip().lower()
        font_sizes.add(value)
        size = _font_size_px(value)
        if size is not None and size < 12:
            small_text = True

    line_height = bool(_LINE_HEIGHT_RE.search(css))
    max_width = bool(_MAX_WIDTH_RE.search(css))
    media_queries = len(_MEDIA_RE.findall(css))
    layout = len(_LAYOUT_RE.findall(css))
    radii = {value.strip().lower() for value in _RADIUS_RE.findall(css)}
    shadows = len(_SHADOW_RE.findall(css))
    gradients = len(_GRADIENT_RE.findall(css))
    animations = len(_ANIMATION_RE.findall(css))

    colors = {match.lower() for match in _HEX_RE.findall(css)}
    colors |= {match.lower() for match in _RGB_RE.findall(css)}
    colors |= {match.lower() for match in _HSL_RE.findall(css)}

    issues: list[dict[str, str]] = []
    strengths: list[str] = []

    if h1_count == 0:
        issues.append(
            _issue(
                'error',
                'hierarchy',
                'No H1 heading found',
                'Add one clear H1 that states the offer.',
                _selector(first_section),
            )
        )
    elif h1_count > 1:
        issues.append(
            _issue(
                'warning',
                'hierarchy',
                f'Multiple H1 headings ({h1_count})',
                'Keep one H1 and use H2/H3 for sections.',
                _selector(h1_elements[1] if len(h1_elements) > 1 else first_section),
            )
        )
    else:
        strengths.append('Clear H1 heading')

    if h2_count == 0:
        issues.append(
            _issue(
                'warning',
                'hierarchy',
                'No H2 section headings',
                'Break the page into named sections.',
                _selector(first_section),
            )
        )
    elif h1_count == 1:
        strengths.append('Section headings create a clear hierarchy')

    if len(sections) < 3:
        issues.append(
            _issue(
                'warning',
                'structure',
                f'Only {len(sections)} structural sections found',
                'Use header, main sections and a footer to give the page a clear rhythm.',
            )
        )
    else:
        strengths.append('Clear page structure with multiple sections')

    if words < 60:
        issues.append(
            _issue(
                'warning',
                'copy',
                f'Very little copy ({words} words)',
                'Add concrete value proposition, benefits and proof so the page explains itself.',
            )
        )
    elif words > 2000:
        issues.append(
            _issue(
                'info',
                'copy',
                f'Long page ({words} words)',
                'Consider tightening sections or splitting content across pages.',
            )
        )
    else:
        strengths.append('Enough copy to explain the offer')

    if cta_count == 0:
        issues.append(
            _issue(
                'warning',
                'conversion',
                'No clear call to action found',
                'Add a primary button or link with an action verb.',
                _selector(first_section),
            )
        )
    elif cta_count > 8:
        issues.append(
            _issue(
                'info',
                'conversion',
                f'Many competing calls to action ({cta_count})',
                'Keep one primary action per section and demote secondary links.',
                _selector(cta_elements[0] if cta_elements else first_section),
            )
        )
    else:
        strengths.append('Clear call to action present')

    if len(font_families) > 3:
        issues.append(
            _issue(
                'warning',
                'typography',
                f'Too many font families ({len(font_families)})',
                'Limit the page to one display and one body family.',
            )
        )
    elif font_families and len(font_families) <= 2:
        strengths.append('Restrained typography with at most two font families')

    if len(font_sizes) > 10:
        issues.append(
            _issue(
                'warning',
                'typography',
                f'Too many font sizes ({len(font_sizes)})',
                'Use a small type scale (4-6 sizes) for consistency.',
            )
        )
    if small_text:
        issues.append(
            _issue(
                'warning',
                'typography',
                'Text smaller than 12px detected',
                'Raise small text to at least 12px, ideally 14px for body copy.',
            )
        )
    if not line_height:
        issues.append(
            _issue(
                'warning',
                'typography',
                'No explicit line-height',
                'Set line-height around 1.5-1.7 for readable body copy.',
                _selector(body),
            )
        )
    else:
        strengths.append('Explicit line-height improves readability')

    if len(colors) > 16:
        issues.append(
            _issue(
                'warning',
                'color',
                f'Large color palette ({len(colors)} colors)',
                'Reduce to a primary, accent, neutral and surface palette.',
                _selector(body),
            )
        )
    elif colors and len(colors) <= 10:
        strengths.append('Compact color palette')

    if not max_width:
        issues.append(
            _issue(
                'warning',
                'layout',
                'No max-width container detected',
                'Constrain content width so lines and sections stay readable on wide screens.',
                _selector(body),
            )
        )
    else:
        strengths.append('Content width is constrained for readability')

    if media_queries == 0:
        issues.append(
            _issue(
                'warning',
                'responsive',
                'No responsive media queries detected',
                'Add breakpoints for mobile and tablet layouts.',
                _selector(body),
            )
        )
    else:
        strengths.append('Responsive media queries present')

    if layout == 0:
        issues.append(
            _issue(
                'info',
                'layout',
                'No grid or flex layout detected',
                'Use grid or flex for predictable alignment and spacing.',
            )
        )
    else:
        strengths.append('Uses grid or flex for layout')

    if len(radii) > 6:
        issues.append(
            _issue(
                'info',
                'polish',
                f'Many border-radius values ({len(radii)})',
                'Use a small radius scale for consistent corners.',
            )
        )
    if shadows > 6:
        issues.append(
            _issue(
                'info',
                'polish',
                f'Many box shadows ({shadows})',
                'Keep one or two elevation levels.',
            )
        )
    if gradients > 4:
        issues.append(
            _issue(
                'info',
                'polish',
                f'Many gradients ({gradients})',
                'Use gradients sparingly so the primary action stays dominant.',
            )
        )
    if animations > 6:
        issues.append(
            _issue(
                'info',
                'motion',
                f'Many animations ({animations})',
                'Keep motion purposeful and respect prefers-reduced-motion.',
            )
        )

    penalty = sum(
        {'error': 18, 'warning': 8, 'info': 3}.get(item['severity'], 3) for item in issues
    )
    score = max(0, 100 - penalty)
    verdict = 'strong' if score >= 85 else 'solid' if score >= 70 else 'needs-work'

    return {
        'score': score,
        'verdict': verdict,
        'strengths': strengths,
        'issues': issues,
        'metrics': {
            'sections': len(sections),
            'headings': len(headings),
            'h1': h1_count,
            'h2': h2_count,
            'cta': cta_count,
            'words': words,
            'font_families': len(font_families),
            'font_sizes': len(font_sizes),
            'colors': len(colors),
            'media_queries': media_queries,
            'layout_rules': layout,
            'radii': len(radii),
            'shadows': shadows,
            'gradients': gradients,
            'animations': animations,
        },
    }
