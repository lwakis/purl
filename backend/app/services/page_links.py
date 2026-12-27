"""Internal page link rewriting helpers."""

from __future__ import annotations

import re

_HREF_RE = re.compile(r"href=([\"'])([^\"']+)\1", re.IGNORECASE)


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
