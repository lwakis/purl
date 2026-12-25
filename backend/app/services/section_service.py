"""Section-level operations and deterministic element patching.

Generated pages are split into top-level sections so a single section can be
regenerated without rewriting the whole document. Elements can also be patched
directly (text, attributes, inline styles) for the visual inspector — a fast,
deterministic alternative to a full LLM iteration.
"""

from __future__ import annotations

import re
from html import escape

from bs4 import BeautifulSoup, Tag

_SECTION_TAGS = ('header', 'nav', 'main', 'section', 'article', 'aside', 'footer')
_STYLE_RE = re.compile(r'([a-zA-Z-]+)\s*:\s*([^;]+)')


def _slugify(value: str, fallback: str) -> str:
    slug = re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')
    return slug[:48] or fallback


def _section_title(element: Tag) -> str:
    heading = element.find(['h1', 'h2', 'h3'])
    if heading:
        text = heading.get_text(' ', strip=True)
        if text:
            return text[:80]
    aria = element.get('aria-label')
    if aria:
        return str(aria)[:80]
    return str(element.get('id') or element.name or 'Section').replace('-', ' ').title()


def _candidate_sections(soup: BeautifulSoup) -> list[Tag]:
    marked = soup.find_all(attrs={'data-purl-section': True})
    if marked:
        return [tag for tag in marked if isinstance(tag, Tag)]
    body = soup.body or soup
    candidates: list[Tag] = []
    for child in body.children:
        if not isinstance(child, Tag):
            continue
        if child.name in _SECTION_TAGS:
            candidates.append(child)
        elif child.name == 'div' and (child.get('id') or child.get('class')):
            candidates.append(child)
    if candidates:
        return candidates
    return [child for child in body.children if isinstance(child, Tag)]


def split_sections(html: str) -> list[dict]:
    """Return top-level sections of *html* with stable ids and titles."""
    soup = BeautifulSoup(html, 'html.parser')
    sections: list[dict] = []
    used: set[str] = set()
    for index, element in enumerate(_candidate_sections(soup)):
        raw_id = element.get('data-purl-section') or element.get('id')
        base = _slugify(str(raw_id), f'section-{index + 1}') if raw_id else f'section-{index + 1}'
        section_id = base
        suffix = 2
        while section_id in used:
            section_id = f'{base}-{suffix}'
            suffix += 1
        used.add(section_id)
        sections.append(
            {
                'id': section_id,
                'tag': element.name,
                'title': _section_title(element),
                'index': index,
                'html': str(element),
            }
        )
    return sections


def _normalize_section_html(html: str) -> str:
    return re.sub(r'\s+', ' ', html or '').strip()


def semantic_diff(old_html: str, new_html: str) -> dict:
    """Compare two pages section by section.

    Returns ``{sections: [...], summary: {added, removed, changed, unchanged}}``.
    Sections are matched by their stable ``data-purl-section``/id, so a
    reordered or regenerated section is reported precisely instead of as a
    whole-document rewrite.
    """
    old_sections = split_sections(old_html or '')
    new_sections = split_sections(new_html or '')
    old_by_id = {section['id']: section for section in old_sections}
    new_by_id = {section['id']: section for section in new_sections}
    sections: list[dict] = []
    summary = {'added': 0, 'removed': 0, 'changed': 0, 'unchanged': 0}
    for section in new_sections:
        previous = old_by_id.get(section['id'])
        if previous is None:
            status = 'added'
        elif _normalize_section_html(previous['html']) == _normalize_section_html(section['html']):
            status = 'unchanged'
        else:
            status = 'changed'
        summary[status] += 1
        sections.append(
            {
                'id': section['id'],
                'title': section['title'],
                'status': status,
                'old_html': previous['html'] if previous else None,
                'new_html': section['html'],
            }
        )
    for section in old_sections:
        if section['id'] in new_by_id:
            continue
        summary['removed'] += 1
        sections.append(
            {
                'id': section['id'],
                'title': section['title'],
                'status': 'removed',
                'old_html': section['html'],
                'new_html': None,
            }
        )
    return {'sections': sections, 'summary': summary}


def ensure_section_markers(html: str) -> str:
    """Add ``data-purl-section`` attributes to top-level sections when missing."""
    soup = BeautifulSoup(html, 'html.parser')
    changed = False
    used: set[str] = set()
    for index, element in enumerate(_candidate_sections(soup)):
        existing = element.get('data-purl-section')
        if existing:
            used.add(str(existing))
            continue
        base = _slugify(str(element.get('id') or ''), f'section-{index + 1}')
        section_id = base
        suffix = 2
        while section_id in used:
            section_id = f'{base}-{suffix}'
            suffix += 1
        used.add(section_id)
        element['data-purl-section'] = section_id
        changed = True
    return str(soup) if changed else html


def replace_section(html: str, section_id: str, new_html: str) -> str:
    """Replace the section identified by *section_id* with *new_html*.

    *new_html* may be a full ``<section>`` element or a fragment; the fragment
    is parsed and inserted in place. Raises ``ValueError`` when the section is
    not found.
    """
    soup = BeautifulSoup(html, 'html.parser')
    target: Tag | None = None
    for index, element in enumerate(_candidate_sections(soup)):
        raw_id = element.get('data-purl-section') or element.get('id')
        candidate = (
            _slugify(str(raw_id), f'section-{index + 1}') if raw_id else f'section-{index + 1}'
        )
        if candidate == section_id or str(raw_id) == section_id:
            target = element
            break
    if target is None:
        raise ValueError(f'Section not found: {section_id}')

    fragment = BeautifulSoup(new_html.strip(), 'html.parser')
    nodes = [node for node in fragment.contents if isinstance(node, Tag)]
    if not nodes:
        raise ValueError('Replacement section is empty')
    replacement = nodes[0]
    while replacement.name in ('html', 'body'):
        inner = [node for node in replacement.contents if isinstance(node, Tag)]
        if not inner:
            raise ValueError('Replacement section is empty')
        replacement = inner[0]
    replacement['data-purl-section'] = section_id
    target.replace_with(replacement)
    return str(soup)


def _parse_style(style: str) -> dict[str, str]:
    return {
        key.strip().lower(): value.strip()
        for key, value in _STYLE_RE.findall(style or '')
        if key.strip()
    }


def _format_style(styles: dict[str, str]) -> str:
    return '; '.join(f'{key}: {value}' for key, value in styles.items() if value)


def patch_element(html: str, selector: str, changes: dict) -> str:
    """Apply deterministic edits to the first element matching *selector*.

    Supported keys in *changes*:
    - ``text``: replace the element's text content
    - ``attributes``: set (or remove with ``None``) HTML attributes
    - ``styles``: merge inline CSS declarations
    - ``html``: replace inner HTML
    """
    soup = BeautifulSoup(html, 'html.parser')
    try:
        element = soup.select_one(selector)
    except Exception as exc:  # noqa: BLE001 — invalid selector from the client
        raise ValueError(f'Invalid selector: {selector}') from exc
    if element is None:
        raise ValueError(f'Element not found: {selector}')

    if 'text' in changes and changes['text'] is not None:
        element.clear()
        element.append(str(changes['text']))
    if 'html' in changes and changes['html'] is not None:
        fragment = BeautifulSoup(str(changes['html']), 'html.parser')
        element.clear()
        for node in list(fragment.contents):
            element.append(node)
    attributes = changes.get('attributes')
    if isinstance(attributes, dict):
        for key, value in attributes.items():
            if value is None:
                element.attrs.pop(str(key), None)
            else:
                element[str(key)] = str(value)
    styles = changes.get('styles')
    if isinstance(styles, dict):
        merged = _parse_style(str(element.get('style', '')))
        for key, value in styles.items():
            if value is None or str(value).strip() == '':
                merged.pop(str(key).lower(), None)
            else:
                merged[str(key).lower()] = str(value).strip()
        if merged:
            element['style'] = _format_style(merged)
        else:
            element.attrs.pop('style', None)
    return str(soup)


def extract_element_info(html: str, selector: str) -> dict:
    """Return outerHTML, text, attributes and inline styles for an element."""
    soup = BeautifulSoup(html, 'html.parser')
    try:
        element = soup.select_one(selector)
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f'Invalid selector: {selector}') from exc
    if element is None:
        raise ValueError(f'Element not found: {selector}')
    return {
        'tag': element.name,
        'outerHTML': str(element),
        'text': element.get_text(' ', strip=True)[:500],
        'attributes': {str(key): str(value) for key, value in element.attrs.items()},
        'styles': _parse_style(str(element.get('style', ''))),
    }


def section_prompt_context(html: str, section_id: str) -> dict:
    """Return the target section plus neighbouring titles for regeneration."""
    sections = split_sections(html)
    target = next((section for section in sections if section['id'] == section_id), None)
    if target is None:
        raise ValueError(f'Section not found: {section_id}')
    index = target['index']
    return {
        'section': target,
        'previous': sections[index - 1]['title'] if index > 0 else None,
        'next': sections[index + 1]['title'] if index + 1 < len(sections) else None,
        'total': len(sections),
    }


def escape_text(value: str) -> str:
    return escape(value, quote=False)
