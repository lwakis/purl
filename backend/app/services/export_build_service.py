"""Verify exported framework projects with a real ``npm install && npm run build``.

Syntax validation (sucrase + ``node --check``) catches broken JSX, but only a
real build proves that Vite, the framework plugin and the generated imports
work together. This is opt-in for the API/CLI (``verify_build``) and used by
the CI export-build job, so normal self-hosted exports stay fast and offline.
"""

from __future__ import annotations

import io
import os
import shutil
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path

from app.services.export_service import build_export

BUILD_SCRIPTS: dict[str, str] = {
    'react': 'build',
    'vue': 'build',
    'svelte': 'build',
    'astro': 'build',
    'tailwind': 'build:css',
}


def _safe_extract(archive_bytes: bytes, destination: Path) -> None:
    root = destination.resolve()
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
        for info in archive.infolist():
            target = (root / info.filename).resolve()
            if target != root and root not in target.parents:
                raise ValueError(f'Unsafe archive path: {info.filename}')
        archive.extractall(root)


def verify_export_build(
    fmt: str,
    code: str,
    *,
    title: str = 'Purl export',
    design_system: dict | None = None,
    timeout: int = 300,
    npm: str | None = None,
) -> dict:
    """Build an export archive and run its real npm build.

    Returns ``{ok, skipped, format, duration_ms, steps, error?}``. Formats
    without a build step (html/figma) and machines without npm are reported as
    ``skipped`` rather than failing the export.
    """
    key = (fmt or 'react').lower()
    if key not in BUILD_SCRIPTS:
        return {
            'ok': True,
            'skipped': True,
            'format': key,
            'reason': 'format has no build step',
            'duration_ms': 0,
            'steps': [],
        }
    try:
        exported = build_export(code, key, title=title, design_system=design_system)
    except ValueError as exc:
        return {
            'ok': False,
            'skipped': False,
            'format': key,
            'error': str(exc),
            'duration_ms': 0,
            'steps': [],
        }
    npm_bin = shutil.which(npm) if npm else shutil.which('npm')
    if not npm_bin:
        return {
            'ok': False,
            'skipped': True,
            'format': key,
            'reason': 'npm not installed',
            'duration_ms': 0,
            'steps': [],
        }

    started = time.perf_counter()
    steps: list[dict] = []
    env = {**os.environ, 'CI': '1'}
    try:
        with tempfile.TemporaryDirectory(prefix='purl-export-build-') as tmp:
            _safe_extract(exported['content'], Path(tmp))
            commands = [
                [npm_bin, 'install', '--no-audit', '--no-fund'],
                [npm_bin, 'run', BUILD_SCRIPTS[key]],
            ]
            for command in commands:
                completed = subprocess.run(
                    command,
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    check=False,
                    env=env,
                )
                output = (completed.stdout + completed.stderr)[-2000:]
                steps.append(
                    {
                        'command': ' '.join(command[1:]),
                        'returncode': completed.returncode,
                        'output': output,
                    }
                )
                if completed.returncode != 0:
                    return {
                        'ok': False,
                        'skipped': False,
                        'format': key,
                        'duration_ms': int((time.perf_counter() - started) * 1000),
                        'steps': steps,
                        'error': f'{" ".join(command[1:])} failed with exit code {completed.returncode}',
                    }
    except subprocess.TimeoutExpired:
        return {
            'ok': False,
            'skipped': False,
            'format': key,
            'duration_ms': int((time.perf_counter() - started) * 1000),
            'steps': steps,
            'error': f'export build timed out after {timeout}s',
        }
    except Exception as exc:  # noqa: BLE001 — report build failures as data
        return {
            'ok': False,
            'skipped': False,
            'format': key,
            'duration_ms': int((time.perf_counter() - started) * 1000),
            'steps': steps,
            'error': str(exc)[:400],
        }
    return {
        'ok': True,
        'skipped': False,
        'format': key,
        'duration_ms': int((time.perf_counter() - started) * 1000),
        'steps': steps,
    }
