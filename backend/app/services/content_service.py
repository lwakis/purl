"""Extract and apply page copy for the content panel."""

from __future__ import annotations

from bs4 import BeautifulSoup, NavigableString, Tag

from app.utils import squash_whitespace

_TEXT_TAGS = (
    'h1',
    'h2',
    'h3',
    'h4',
    'h5',
    'h6',
    'p',
    'li',
    'a',
    'button',
    'label',
    'blockquote',
    'figcaption',
    'td',
    'th',
)


def _selector(element: Tag) -> str:
    parts: list[str] = []
    node: Tag | None = element
    while node is not None and isinstance(node, Tag):
        if node.name in ('html', '[document]'):
            break
        if node.name == 'body':
            parts.append('body')
            break
        parent = node.parent
        if isinstance(parent, Tag) and parent.name not in ('html', '[document]'):
            siblings = parent.find_all(node.name, recursive=False)
            index = siblings.index(node) + 1 if node in siblings else 1
            parts.append(f'{node.name}:nth-of-type({index})')
        else:
            parts.append(node.name)
        node = parent if isinstance(parent, Tag) else None
    return ' > '.join(reversed(parts))


def _direct_text(element: Tag) -> str:
    return ''.join(
        str(child) for child in element.children if isinstance(child, NavigableString)
    ).strip()


def _section_id(element: Tag) -> str:
    parent = element.find_parent(attrs={'data-purl-section': True})
    if parent is not None:
        return str(parent.get('data-purl-section') or '')
    parent = element.find_parent(id=True)
    if parent is not None:
        return str(parent.get('id') or '')
    return ''


def extract_content(html: str) -> list[dict]:
    """Return editable leaf text elements with stable CSS selectors."""
    soup = BeautifulSoup(html or '', 'html.parser')
    items: list[dict] = []
    seen: set[str] = set()
    for element in soup.find_all(_TEXT_TAGS):
        if element.find(True) is not None:
            continue
        text = _direct_text(element)
        if not text:
            continue
        selector = _selector(element)
        if not selector or selector in seen:
            continue
        seen.add(selector)
        items.append(
            {
                'selector': selector,
                'tag': element.name,
                'text': text,
                'section_id': _section_id(element),
            }
        )
        if len(items) >= 250:
            break
    return items


def audit_content(html: str) -> list[dict]:
    """Return deterministic copy/accessibility issues for the content panel."""
    soup = BeautifulSoup(html or '', 'html.parser')
    issues: list[dict] = []
    for image in soup.find_all('img'):
        if not image.has_attr('alt') or not str(image.get('alt') or '').strip():
            issues.append(
                {
                    'severity': 'warning',
                    'category': 'accessibility',
                    'message': 'Image is missing alt text',
                    'selector': _selector(image),
                }
            )
    for link in soup.find_all('a'):
        text = link.get_text(' ', strip=True)
        if not text and not link.get('aria-label') and not link.get('title'):
            issues.append(
                {
                    'severity': 'warning',
                    'category': 'accessibility',
                    'message': 'Link has no accessible text',
                    'selector': _selector(link),
                }
            )
    for button in soup.find_all('button'):
        text = button.get_text(' ', strip=True)
        if not text and not button.get('aria-label') and not button.get('title'):
            issues.append(
                {
                    'severity': 'warning',
                    'category': 'accessibility',
                    'message': 'Button has no accessible text',
                    'selector': _selector(button),
                }
            )
    for heading in soup.find_all(['h1', 'h2']):
        text = heading.get_text(' ', strip=True)
        if len(text) > 90:
            issues.append(
                {
                    'severity': 'info',
                    'category': 'copy',
                    'message': f'Heading is very long ({len(text)} chars)',
                    'selector': _selector(heading),
                }
            )
    cta_counts: dict[str, int] = {}
    for element in soup.find_all(['a', 'button']):
        text = squash_whitespace(element.get_text(' ', strip=True)).lower()
        if text:
            cta_counts[text] = cta_counts.get(text, 0) + 1
    for text, count in cta_counts.items():
        if count > 2 and len(text) <= 40:
            issues.append(
                {
                    'severity': 'info',
                    'category': 'copy',
                    'message': f'Repeated CTA text “{text}” ({count} times)',
                    'selector': '',
                }
            )
    if 'lorem ipsum' in (soup.get_text(' ', strip=True) or '').lower():
        issues.append(
            {
                'severity': 'warning',
                'category': 'copy',
                'message': 'Placeholder Lorem ipsum copy found',
                'selector': '',
            }
        )
    return issues[:40]


def apply_content(html: str, edits: list[dict]) -> tuple[str, int]:
    """Apply text edits by selector; returns ``(html, updated_count)``."""
    soup = BeautifulSoup(html or '', 'html.parser')
    updated = 0
    for edit in edits:
        selector = str(edit.get('selector') or '').strip()
        text = edit.get('text')
        if not selector or not isinstance(text, str):
            continue
        try:
            element = soup.select_one(selector)
        except Exception:  # noqa: BLE001 — invalid selector from client
            continue
        if element is None or element.find(True) is not None:
            continue
        if _direct_text(element) == text.strip():
            continue
        element.clear()
        element.append(text.strip())
        updated += 1
    return str(soup), updated
