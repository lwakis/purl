"""Cache/pipeline versioning.

Generated HTML is cached by prompt + model + plan + preset. When the system
prompt, page recipes, style presets or the generation pipeline change, old
cached pages must not be served. ``cache_version`` hashes all of those inputs
into a short stable token that is folded into every cache key.
"""

from __future__ import annotations

import hashlib
from functools import cache

PIPELINE_VERSION = '2'


@cache
def cache_version() -> str:
    """Return a short hash of everything that shapes a generated page."""
    from app.presets import PRESETS
    from app.prompts import SYSTEM_PROMPT
    from app.recipes import _GENERIC_FRAGMENT, RECIPES

    parts = [PIPELINE_VERSION, SYSTEM_PROMPT, _GENERIC_FRAGMENT]
    parts.extend(recipe.fragment for recipe in RECIPES)
    parts.extend(preset.fragment for preset in PRESETS)
    digest = hashlib.sha256('\x1f'.join(parts).encode()).hexdigest()
    return digest[:16]
