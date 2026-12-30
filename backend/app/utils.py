"""Utility functions for the Purl backend."""

import hashlib
import json
import re
import uuid
from html.parser import HTMLParser

from app.constants import MAX_SLUG_LENGTH

_SLUG_RE = re.compile(r'[^a-z0-9]+')
_WHITESPACE_RE = re.compile(r'\s+')


def generate_session_id() -> str:
    """Generate a short unique session identifier."""
    return uuid.uuid4().hex[:16]


def slugify(value: str, *, fallback: str = '', max_length: int = MAX_SLUG_LENGTH) -> str:
    """Turn arbitrary text into a lowercase ASCII slug.

    Used for page slugs, section ids, template and preset ids. *fallback* is
    returned when the input has no usable characters; *max_length* caps the
    result before the final trim so a trailing hyphen is never kept.
    """
    slug = _SLUG_RE.sub('-', value.lower()).strip('-')
    return slug[:max_length].strip('-') or fallback


def squash_whitespace(value: str) -> str:
    """Collapse runs of whitespace into single spaces and trim the ends."""
    return _WHITESPACE_RE.sub(' ', value or '').strip()


def unique_slug(base: str, used: set[str]) -> str:
    """Return *base* or the first free ``base-2``, ``base-3``… variant."""
    slug = base
    suffix = 2
    while slug in used:
        slug = f'{base}-{suffix}'
        suffix += 1
    return slug


def parse_json(value: str | None):
    """Decode a JSON column value, returning ``None`` on empty or corrupt data."""
    if not value:
        return None
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return None


def parse_json_dict(value: str | None) -> dict | None:
    """Decode a JSON object column, returning ``None`` for other shapes."""
    parsed = parse_json(value)
    return parsed if isinstance(parsed, dict) else None


def parse_json_list(value: str | None) -> list:
    """Decode a JSON array column, returning an empty list for other shapes."""
    parsed = parse_json(value)
    return parsed if isinstance(parsed, list) else []


def sse_data_payload(line: str) -> str | None:
    """Return the payload of one SSE ``data:`` line, or ``None`` for other lines.

    Per the SSE spec the space after the colon is optional (``data:{...}`` is
    as valid as ``data: {...}``) and a stream may start with a UTF-8 BOM, so
    neither may cause a frame to be dropped. Exactly one leading space is
    stripped, matching how browsers parse the field value.
    """
    line = line.removeprefix('\ufeff')
    if not line.startswith('data:'):
        return None
    payload = line[5:]
    return payload[1:] if payload.startswith(' ') else payload


def parse_sse_event(line: str) -> dict | None:
    """Parse one SSE ``data: {...}`` line into a dict.

    Returns ``None`` for non-data lines, malformed JSON, or non-object payloads
    so streaming callers can share one guard instead of repeating try/except.
    """
    payload = sse_data_payload(line)
    if payload is None:
        return None
    try:
        parsed = json.loads(payload)
    except (json.JSONDecodeError, IndexError):
        return None
    return parsed if isinstance(parsed, dict) else None


def hash_prompt(
    prompt: str,
    model: str = '',
    plan: bool = False,
    preset: str = '',
    version: str = '',
) -> str:
    """Return SHA-256 hex digest of prompt + model + plan + preset + version.

    *version* folds the prompt/recipe/preset/pipeline revision into the key so
    changing the generation contract invalidates stale cached pages.
    """
    if not version:
        from app.versioning import cache_version

        version = cache_version()
    raw = f'{prompt}||{model}||{plan}||{preset}||{version}'
    return hashlib.sha256(raw.encode()).hexdigest()


def client_ip_from_request(request) -> str:
    """Return the client IP, honouring proxy headers only when configured.

    Behind a reverse proxy every request arrives from the proxy address, so
    per-IP rate limiting would collapse into one bucket. ``TRUST_PROXY_HEADERS``
    opts into reading the left-most ``X-Forwarded-For`` entry (or ``X-Real-IP``).
    """
    from app.config import settings

    if settings.trust_proxy_headers:
        forwarded = request.headers.get('x-forwarded-for', '')
        if forwarded:
            first = forwarded.split(',')[0].strip()
            if first:
                return first
        real_ip = request.headers.get('x-real-ip', '').strip()
        if real_ip:
            return real_ip
    return request.client.host if request.client else 'unknown'


class _HTMLValidator(HTMLParser):
    """Minimal HTML structural validator."""

    def __init__(self) -> None:
        super().__init__()
        self.has_doctype = False
        self.has_html = False
        self.tag_stack: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ('html', 'head', 'body', 'script', 'style'):
            self.tag_stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in ('html', 'head', 'body', 'script', 'style'):
            if self.tag_stack and self.tag_stack[-1] == tag:
                self.tag_stack.pop()

    def check(self, html: str) -> list[str]:
        self.feed(html)
        self.has_doctype = html.strip().startswith('<!DOCTYPE html>') or html.strip().startswith(
            '<!doctype html>'
        )
        self.has_html = '<html' in html.lower() and '</html>' in html.lower()
        if not self.has_doctype:
            self.errors.append('Missing <!DOCTYPE html>')
        if not self.has_html:
            self.errors.append('Missing <html> tag')
        return self.errors


def validate_html(html: str) -> list[str]:
    """Basic HTML validation; returns a list of issues (empty = valid)."""
    validator = _HTMLValidator()
    return validator.check(html)
