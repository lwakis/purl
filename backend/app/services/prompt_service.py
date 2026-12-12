"""System prompt assembly helpers."""

from __future__ import annotations

from app.presets import preset_fragment
from app.prompts import SYSTEM_PROMPT
from app.recipes import recipe_fragment

_PLAN_INSTRUCTION = (
    'Before generating code, write a concise markdown plan of the implementation steps, '
    'then generate the code.'
)

# Reminds the model to write visible page copy in the user's language. The
# SYSTEM_PROMPT carries the same rule; this keeps the wrapper self-contained.
_LANG_INSTRUCTION = (
    'Write the visible page copy (headings, body text, buttons, labels) in the '
    "same language as the user's request."
)


def _detect_lang(text: str) -> str:
    """Return ``'ru'`` when the text is mostly Cyrillic, else ``'en'``."""
    from app.services.mock_provider import detect_lang

    return detect_lang(text)


def build_system_prompt(
    plan: bool = False,
    preset: str | None = None,
    prompt: str | None = None,
) -> str:
    """Return the system prompt with optional style and planning instructions.

    A *preset* is additive: its fragment is appended as a separate style
    direction and can never replace or weaken the base ``SYSTEM_PROMPT``
    contract. Unknown preset ids are ignored (Auto behaviour).

    When *prompt* is given (fresh generation only), a page-type recipe adds a
    proven information architecture for the detected page type. Iterations pass
    no prompt, so they keep the architecture of the existing page.
    """
    text = SYSTEM_PROMPT
    if prompt:
        text += '\n\n' + recipe_fragment(prompt)
    fragment = preset_fragment(preset)
    if fragment:
        text += (
            '\n\nSTYLE DIRECTION (apply consistently; never mention or explain it in the '
            f'response):\n{fragment}'
        )
    text += '\n\n' + _LANG_INSTRUCTION
    if plan:
        text += '\n\n' + _PLAN_INSTRUCTION
    return text


def build_generate_prompt(user_prompt: str) -> str:
    """Wrap the user prompt for a fresh generation."""
    lang = _detect_lang(user_prompt)
    instruction = (
        'Create an HTML page from the following description (in this language):\n\n'
        if lang == 'ru'
        else 'Create an HTML page from the following description:\n\n'
    )
    return (
        instruction
        + user_prompt
        + '\n\n'
        + 'Important: return only the HTML code, no explanations.'
    )


def build_iterate_prompt(
    history: list[dict[str, str]],
    current_code: str,
    user_message: str,
    selected_element: str | None = None,
) -> str:
    """Assemble the iteration context with history and current code."""
    lang = _detect_lang(user_message)
    role_label = 'Пользователь' if lang == 'ru' else 'User'
    designer_label = 'Дизайнер' if lang == 'ru' else 'Designer'

    parts: list[str] = [
        "Modify the existing HTML code according to the user's new instructions.",
        '',
        'RULES:',
        '- Change only what the request requires. Preserve the existing content,',
        '  layout, typography, palette, spacing and component styles everywhere else.',
        "- Keep the same design system and the page's existing language and copy",
        '  unless the user explicitly asks to change them.',
        '- Apply the same quality bar as a fresh generation: semantic HTML, AA',
        '  contrast, responsive reflow down to 320px, labelled controls and visible',
        '  focus states.',
        '- Return the complete updated document, not a diff or a fragment.',
        '',
        'CURRENT HTML CODE:',
        '```html',
        current_code,
        '```',
        '',
        'HISTORY OF PREVIOUS CHANGES:',
    ]

    if history:
        for msg in history[-6:]:
            role = role_label if msg.get('role') == 'user' else designer_label
            content = msg.get('content', '')
            parts.append(f'{role}: {content}')
    else:
        parts.append('(no history)')

    parts.extend(
        [
            '',
            f'NEW USER REQUEST: {user_message}',
        ]
    )
    if selected_element:
        parts.append(f'Selected element: {selected_element}')

    parts.extend(
        [
            '',
            'Important: return only the modified full HTML code (always with '
            '<!DOCTYPE html>), no explanations.',
        ]
    )

    return '\n'.join(parts)
