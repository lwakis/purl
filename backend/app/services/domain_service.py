"""Custom-domain validation and DNS ownership verification."""

from __future__ import annotations

import re

_DOMAIN_RE = re.compile(r'^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$')


def normalize_domain(value: str) -> str:
    """Return a lowercase hostname without scheme, path or trailing dot."""
    raw = (value or '').strip().lower()
    raw = re.sub(r'^https?://', '', raw)
    raw = raw.split('/', 1)[0].split('?', 1)[0].split('#', 1)[0]
    raw = raw.split(':', 1)[0].rstrip('.')
    if not _DOMAIN_RE.fullmatch(raw):
        raise ValueError('Enter a valid domain like shop.example.com')
    return raw


def verification_record(domain: str, token: str) -> dict:
    return {
        'txt_name': f'_purl.{domain}',
        'txt_value': f'purl-verify={token}',
    }


def verify_domain_dns(domain: str, token: str) -> tuple[bool, str]:
    """Check the ``_purl.<domain>`` TXT record for the project token."""
    try:
        import dns.resolver  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001 — optional dependency
        return False, 'dns_unavailable'
    try:
        answers = dns.resolver.resolve(f'_purl.{domain}', 'TXT', lifetime=5)
    except Exception:  # noqa: BLE001 — NXDOMAIN, timeout, no nameservers
        return False, 'txt_not_found'
    expected = f'purl-verify={token}'
    for answer in answers:
        try:
            text = b''.join(answer.strings).decode('utf-8', errors='ignore')
        except Exception:  # noqa: BLE001
            text = str(answer)
        if expected in text:
            return True, 'verified'
    return False, 'token_mismatch'
