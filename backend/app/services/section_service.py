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


def _section_elements(soup: BeautifulSoup) -> list[tuple[str, Tag]]:
    """Return ``(section_id, element)`` pairs using the same ids as split_sections."""
    result: list[tuple[str, Tag]] = []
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
        result.append((section_id, element))
    return result


def section_ids(html: str) -> list[str]:
    soup = BeautifulSoup(html, 'html.parser')
    return [section_id for section_id, _element in _section_elements(soup)]


def reorder_sections(html: str, order: list[str]) -> str:
    """Reorder top-level sections according to *order* (unknown ids are ignored)."""
    soup = BeautifulSoup(html, 'html.parser')
    pairs = _section_elements(soup)
    if not pairs:
        return html
    elements = [element for _section_id, element in pairs]
    parent = elements[0].parent
    if parent is None or any(element.parent is not parent for element in elements):
        raise ValueError('Sections must share a parent to be reordered')
    by_id = {section_id: element for section_id, element in pairs}
    ordered: list[Tag] = []
    seen: set[str] = set()
    for section_id in order:
        element = by_id.get(section_id)
        if element is not None and section_id not in seen:
            ordered.append(element)
            seen.add(section_id)
    for section_id, element in pairs:
        if section_id not in seen:
            ordered.append(element)
    anchor_index = list(parent.contents).index(elements[0])
    for element in elements:
        element.extract()
    for offset, element in enumerate(ordered):
        parent.insert(anchor_index + offset, element)
    return str(soup)


def extract_section(html: str, section_id: str) -> str:
    """Return the outer HTML of one section."""
    soup = BeautifulSoup(html, 'html.parser')
    for candidate_id, element in _section_elements(soup):
        if candidate_id == section_id or str(element.get('data-purl-section') or '') == section_id:
            return str(element)
    raise ValueError(f'Section not found: {section_id}')


def insert_section(html: str, section_html: str, index: int | None = None) -> str:
    """Insert *section_html* into the page at *index* (or before the footer)."""
    soup = BeautifulSoup(html, 'html.parser')
    fragment = BeautifulSoup(section_html.strip(), 'html.parser')
    nodes = [node for node in fragment.contents if isinstance(node, Tag)]
    if not nodes:
        raise ValueError('Section is empty')
    replacement = nodes[0]
    while replacement.name in ('html', 'body'):
        inner = [node for node in replacement.contents if isinstance(node, Tag)]
        if not inner:
            raise ValueError('Section is empty')
        replacement = inner[0]
    pairs = _section_elements(soup)
    if pairs:
        elements = [element for _section_id, element in pairs]
        parent = elements[0].parent
        if parent is None or any(element.parent is not parent for element in elements):
            raise ValueError('Sections must share a parent to insert')
        position = len(elements) if index is None else max(0, min(index, len(elements)))
        if index is None:
            footer = next((el for el in elements if el.name == 'footer'), None)
            if footer is not None:
                footer.insert_before(replacement)
                return str(soup)
        else:
            elements[position].insert_before(replacement)
            return str(soup)
        elements[-1].insert_after(replacement)
        return str(soup)
    body = soup.body or soup
    body.append(replacement)
    return str(soup)


def transfer_section(
    source_html: str,
    target_html: str,
    section_id: str,
    target_index: int | None = None,
) -> str:
    """Copy a section from *source_html* into *target_html*."""
    section_html = extract_section(source_html, section_id)
    target_ids = section_ids(target_html)
    if section_id in target_ids:
        return replace_section(target_html, section_id, section_html)
    return insert_section(target_html, section_html, target_index)


def preserve_locked_sections(
    old_html: str,
    new_html: str,
    locked_ids: list[str] | tuple[str, ...] | set[str],
) -> str:
    """Restore locked sections from *old_html* into *new_html*."""
    if not locked_ids:
        return new_html
    old_soup = BeautifulSoup(old_html or '', 'html.parser')
    old_pairs = _section_elements(old_soup)
    old_by_id = {section_id: element for section_id, element in old_pairs}
    result = new_html
    for section_id in locked_ids:
        old_element = old_by_id.get(section_id)
        if old_element is None:
            continue
        old_index = next(
            (index for index, (candidate, _el) in enumerate(old_pairs) if candidate == section_id),
            0,
        )
        try:
            if section_id in section_ids(result):
                result = replace_section(result, section_id, str(old_element))
            else:
                result = insert_section(result, str(old_element), old_index)
        except ValueError:
            continue
    return result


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
    - ``responsive``: per-breakpoint CSS overrides
    - ``states``: ``hover`` / ``focus`` pseudo-class CSS rules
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
    responsive = changes.get('responsive')
    if isinstance(responsive, dict):
        breakpoints = {
            'mobile': 'max-width: 640px',
            'tablet': 'max-width: 1024px',
            'desktop': 'min-width: 1025px',
        }
        rules: list[str] = []
        for name, declarations in responsive.items():
            query = breakpoints.get(str(name))
            if not query or not isinstance(declarations, dict):
                continue
            body = _format_style(
                {
                    str(key).lower(): str(value).strip()
                    for key, value in declarations.items()
                    if value is not None and str(value).strip()
                }
            )
            if body:
                rules.append(f'@media ({query}) {{ {selector} {{ {body} }} }}')
        if rules:
            for existing in soup.find_all('style', attrs={'data-purl-responsive': selector}):
                existing.decompose()
            style_tag = soup.new_tag('style')
            style_tag['data-purl-responsive'] = selector
            style_tag.string = '\n'.join(rules)
            head = soup.head
            if head is None:
                head = soup.new_tag('head')
                soup.insert(0, head)
            head.append(style_tag)
    states = changes.get('states')
    if isinstance(states, dict):
        pseudos = {'hover': ':hover', 'focus': ':focus-visible'}
        state_rules: list[str] = []
        for name, declarations in states.items():
            pseudo = pseudos.get(str(name))
            if not pseudo or not isinstance(declarations, dict):
                continue
            body = _format_style(
                {
                    str(key).lower(): str(value).strip()
                    for key, value in declarations.items()
                    if value is not None and str(value).strip()
                }
            )
            if body:
                state_rules.append(f'{selector}{pseudo} {{ {body} }}')
        if state_rules:
            for existing in soup.find_all('style', attrs={'data-purl-states': selector}):
                existing.decompose()
            style_tag = soup.new_tag('style')
            style_tag['data-purl-states'] = selector
            style_tag.string = '\n'.join(state_rules)
            head = soup.head
            if head is None:
                head = soup.new_tag('head')
                soup.insert(0, head)
            head.append(style_tag)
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
