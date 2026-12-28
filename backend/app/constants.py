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
# Display names, descriptions and short labels stored in the database.
MAX_NAME_LENGTH = 255
MAX_DISPLAY_NAME_LENGTH = 120
MAX_DESCRIPTION_LENGTH = 300
MAX_MESSAGE_LENGTH = 500
MAX_MIME_LENGTH = 120
MAX_CATEGORY_LENGTH = 64
MAX_SHORT_CATEGORY_LENGTH = 32
MAX_PRESET_ID_LENGTH = 32
MAX_FORMAT_LENGTH = 32
MAX_NOTE_LENGTH = 500
MAX_TAG_LENGTH = 32
MAX_TAGS = 10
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

# Default design-system tokens shared by extraction, mock pages and exports.
DEFAULT_DESIGN_COLORS = {
    'background': '#F7F5F0',
    'surface': '#FFFFFF',
    'text': '#171614',
    'muted': '#6B665E',
    'primary': '#D8492F',
    'accent': '#F06A52',
    'border': '#E4DFD5',
}
DEFAULT_FONTS = {'display': 'Space Grotesk', 'body': 'DM Sans'}
DEFAULT_SPACING = ['4px', '8px', '16px', '24px', '32px', '48px', '64px']
DEFAULT_RADII = ['0px', '8px', '16px']

# Dark chrome surface used for preset swatch fallbacks.
BRAND_SURFACE = '#1A1917'
