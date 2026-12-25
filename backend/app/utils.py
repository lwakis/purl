"""Utility functions for the Purl backend."""

import hashlib
import uuid
from html.parser import HTMLParser


def generate_session_id() -> str:
    """Generate a short unique session identifier."""
    return uuid.uuid4().hex[:16]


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
