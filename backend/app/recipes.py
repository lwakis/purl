"""Page-type recipes appended to the generation prompt.

A brief like "landing page for an HR SaaS" can still produce a generic page if
the model invents its own section list. A recipe supplies a proven information
architecture for the detected page type while leaving the visual direction to
the model (and to the optional style preset). Detection is deliberately simple
keyword matching: it only decides which skeleton to suggest, never the design.

Recipes are additive and never replace the base contract in :mod:`app.prompts`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True)
class Recipe:
    """A single page-type information architecture."""

    id: str
    keywords: tuple[str, ...]
    fragment: str


# Order matters: the first recipe with a keyword hit wins, so specific page
# types are checked before the broad landing default.
RECIPES: tuple[Recipe, ...] = (
    Recipe(
        id='auth',
        keywords=(
            'sign up',
            'signup',
            'sign-up',
            'log in',
            'login',
            'log-in',
            'register',
            'registration',
            'auth',
            'authentication',
            'authorization',
            'password',
            'регистрац',
            'вход',
            'авторизац',
            'пароль',
        ),
        fragment=(
            'Page type: authentication / signup.\n'
            'Information architecture: a split or centered card layout with the brand, one '
            'clear heading and short supporting line, 2-4 labelled fields, a primary submit '
            'button, secondary provider buttons, inline validation/error states, a link to '
            'the opposite flow, and legal/footer links.\n'
            'Must-haves: labelled inputs with autocomplete hints, a password visibility '
            'toggle, visible focus states, clear error styling, and 44px tap targets.\n'
            'Avoid: marketing hero copy, long feature lists, and decorative distractions '
            'around the form.'
        ),
    ),
    Recipe(
        id='dashboard',
        keywords=(
            'dashboard',
            'дашборд',
            'admin panel',
            'admin',
            'админ',
            'analytics',
            'аналитик',
            'crm',
            'metrics',
            'статистик',
            'monitoring',
            'мониторинг',
        ),
        fragment=(
            'Page type: application dashboard.\n'
            'Information architecture: a persistent sidebar with grouped navigation; a top '
            'bar with search, notifications and a user menu; 3-5 KPI cards with trend '
            'indicators; one primary chart area and one secondary chart; a data table with '
            'realistic rows, status badges and pagination.\n'
            'Must-haves: a dense but readable 8px grid, monochrome neutrals with one data '
            'accent, tabular numbers, chart labels/tooltips, and a sidebar that collapses '
            'cleanly on mobile.\n'
            'Avoid: marketing hero sections, promotional copy, giant mostly-empty cards, and '
            'fake browser chrome.'
        ),
    ),
    Recipe(
        id='ecommerce',
        keywords=(
            'ecommerce',
            'e-commerce',
            'online store',
            'shop',
            'shopping',
            'storefront',
            'магазин',
            'product page',
            'карточка товара',
            'товар',
            'catalog',
            'каталог',
            'cart',
            'корзин',
        ),
        fragment=(
            'Page type: ecommerce / product page.\n'
            'Information architecture: a header with search and cart; a product gallery '
            '(CSS/SVG or one image) with thumbnails; title, price, variants, quantity and '
            'add-to-cart; trust and delivery info; details/specs; reviews; related products; '
            'a footer.\n'
            'Must-haves: a clear price and stock status, labelled variants, a visible cart '
            'control, image space reserved with aspect-ratio, and a mobile layout where '
            'gallery and buy box stack.\n'
            'Avoid: fake urgency timers, broken image placeholders, and a cramped mobile '
            'buy box.'
        ),
    ),
    Recipe(
        id='pricing',
        keywords=('pricing', 'price', 'plans', 'цены', 'цена', 'тариф', 'стоимость'),
        fragment=(
            'Page type: pricing page.\n'
            'Information architecture: a value-oriented header, a billing-period toggle, '
            '2-4 tiers with one highlighted recommendation, what is included per tier, a '
            'feature comparison table, an FAQ, a closing CTA and trust signals.\n'
            'Must-haves: an honest visual hierarchy, clear per-period pricing, an accessible '
            'toggle and table, and cards that stack cleanly on mobile.\n'
            'Avoid: nine-column tables, fake discounts, and cramped comparison grids.'
        ),
    ),
    Recipe(
        id='editorial',
        keywords=(
            'portfolio',
            'портфолио',
            'blog',
            'блог',
            'article',
            'статья',
            'magazine',
            'журнал',
            'editorial',
            'редакц',
            'news',
            'новост',
            'publication',
        ),
        fragment=(
            'Page type: editorial / portfolio.\n'
            'Information architecture: a masthead or author header, an index of entries with '
            'dates and tags, one featured item, an article/project detail with a 60-75ch '
            'reading measure, captions, related items and a footer.\n'
            'Must-haves: a strong type hierarchy, generous whitespace, real project or '
            'article names, readable line length, and metadata that looks authored.\n'
            'Avoid: a card grid with no content, centered lorem ipsum, and low-contrast '
            'captions.'
        ),
    ),
    Recipe(
        id='landing',
        keywords=(
            'landing',
            'лендинг',
            'saas',
            'startup',
            'стартап',
            'product',
            'продукт',
            'service',
            'сервис',
            'website',
            'сайт',
            'homepage',
            'главная',
            'platform',
            'платформ',
        ),
        fragment=(
            'Page type: marketing landing page.\n'
            'Information architecture: a sticky header/nav; a hero with one clear value '
            'proposition and a primary CTA; a social-proof strip; 3-5 benefit sections that '
            'each use a different layout; a product or visual demo; testimonial(s); a '
            'pricing or plan teaser when relevant; an FAQ; a final CTA; a footer with real '
            'links.\n'
            'Must-haves: one dominant CTA repeated in the header, hero and footer; concrete '
            'numbers or proof; one accent color; specific copy.\n'
            'Avoid: three identical icon cards, a stock-photo hero with no product, and '
            'generic "empower your team" filler.'
        ),
    ),
)

_GENERIC_FRAGMENT = (
    'Page type: content page.\n'
    'Information architecture: a header/nav; a clear page intro; 3-5 sections with '
    'distinct layouts; a closing CTA; a footer. Choose only the sections the content '
    'actually needs.\n'
    'Must-haves: a clear focal hierarchy, real copy, and a responsive layout that holds '
    'from 320px upward.\n'
    'Avoid: boilerplate section stacks and placeholder content.'
)

RECIPE_BY_ID: dict[str, Recipe] = {recipe.id: recipe for recipe in RECIPES}


@cache
def _keyword_pattern(keyword: str) -> re.Pattern[str]:
    """Match *keyword* without false positives on longer ASCII words.

    ASCII keywords such as ``auth`` or ``store`` would otherwise match inside
    ``author`` or ``restore``. Keywords with non-ASCII stems (for example
    ``регистрац``) keep plain substring matching so they still match inflected
    forms.
    """
    escaped = re.escape(keyword)
    if re.fullmatch(r'[a-z0-9 -]+', keyword):
        return re.compile(rf'(?<![a-z0-9]){escaped}(?![a-z0-9])')
    return re.compile(escaped)


def detect_recipe(prompt: str) -> Recipe | None:
    """Return the first recipe whose keyword appears in *prompt*, else ``None``."""
    lowered = prompt.lower()
    for recipe in RECIPES:
        if any(_keyword_pattern(keyword).search(lowered) for keyword in recipe.keywords):
            return recipe
    return None


def recipe_fragment(prompt: str) -> str:
    """Return the information-architecture section for *prompt*.

    The generic recipe is the fallback, so every fresh generation gets an
    explicit section list rather than an open-ended brief.
    """
    recipe = detect_recipe(prompt)
    fragment = recipe.fragment if recipe is not None else _GENERIC_FRAGMENT
    return (
        'PAGE RECIPE (follow this information architecture; keep the visual direction '
        f'your own):\n{fragment}'
    )
