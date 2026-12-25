"""Backend version resolved from installed package metadata."""

import tomllib
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

try:
    __version__ = version('purl-backend')
except PackageNotFoundError:  # pragma: no cover - source checkout without install
    try:
        _pyproject = Path(__file__).resolve().parents[1] / 'pyproject.toml'
        __version__ = tomllib.loads(_pyproject.read_text(encoding='utf-8'))['project']['version']
    except Exception:
        __version__ = '0.0.0'
