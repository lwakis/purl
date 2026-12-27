"""Shared request limits.

Keeping these values in one module prevents drift between Pydantic schemas,
service guards, upload checks and the frontend contract.
"""

# Prompt, instruction and review text fields.
MAX_TEXT_LENGTH = 2000
# Generated HTML/CSS payloads accepted by transform and export endpoints.
MAX_CODE_LENGTH = 200_000
# Page slugs, section ids and template ids.
MAX_SLUG_LENGTH = 80
# CSS selector fields for visual edits and review pins.
MAX_SELECTOR_LENGTH = 500
MAX_PATCH_SELECTOR_LENGTH = 300
# Reviewer display names: signed-in comments allow longer names than guest links.
MAX_AUTHOR_LENGTH = 120
MAX_GUEST_AUTHOR_LENGTH = 80
# Image attachments per request and per-image byte cap.
MAX_IMAGES = 8
MAX_IMAGE_BYTES = 5 * 1024 * 1024
# Single uploaded file cap (design-system logo, CSS, etc.).
MAX_UPLOAD_BYTES = 2 * 1024 * 1024
# Project archive upload cap.
MAX_ARCHIVE_BYTES = 20 * 1024 * 1024
