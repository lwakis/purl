"""Mock-mode HTML generation used when no LLM provider is configured.

Keeps the hardcoded landing-page template and its chunked streaming
generator out of the orchestration layer (``llm_service``).

The template speaks the prompt's language: Cyrillic prompts get the
Russian copy, everything else falls back to English — so mock mode
looks right in demos and screenshots for any audience.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator

from app.constants import (
    DEFAULT_DESIGN_COLORS,
    DEFAULT_FONTS,
    DEFAULT_RADII,
    DEFAULT_SPACING,
)
from app.services.llm_service import _sse_event
from app.services.mock_presets import render_preset_page


def detect_lang(prompt: str) -> str:
    """Return ``'ru'`` when the prompt is mostly Cyrillic, else ``'en'``."""
    cyr = sum(1 for ch in prompt if '\u0400' <= ch <= '\u04ff')
    lat = sum(1 for ch in prompt if ch.isascii() and ch.isalpha())
    return 'ru' if cyr > lat else 'en'


# ── Copy packs ───────────────────────────────────────────────────────────────

_MOCK_TEXTS: dict[str, dict] = {
    'en': {
        'lang': 'en',
        'title': 'Purl AI — Your design',
        'default_headline': 'Your design is ready',
        'default_sub': 'A professional design mockup based on your description.',
        'nav': ('Home', 'Features', 'Pricing', 'Contact'),
        'cta_primary': 'Start free →',
        'cta_secondary': 'Learn more',
        'intro': 'Generating mockup...\n',
        'plan': (
            'Analyze requirements and page structure',
            'Build the token system and layout',
            'Markup, styling and responsiveness',
        ),
        'branches': {
            'landing': (
                'Launch your product',
                'A modern landing page for your SaaS product with a conversion-focused design.',
            ),
            'dashboard': (
                'Real-time analytics',
                'Track key metrics and make data-driven decisions.',
            ),
            'signup': ('Create your account', 'Sign up and get started in minutes.'),
            'portfolio': ('My work', 'A portfolio with project filtering by category.'),
            'blog': ('Latest articles', 'A blog with useful articles and insights.'),
            'contact': ('Get in touch', 'Leave a request and we will get back to you shortly.'),
            'pricing': ('Choose your plan', 'A fitting plan for any scale.'),
        },
        'features': (
            ('🚀', 'Rapid development', 'Generate a mockup in seconds from your description.'),
            ('🎨', 'Unique design', 'Every mockup is built from scratch for your task and style.'),
            ('📱', 'Responsive layout', 'Looks right on every device from 320px to 1440px.'),
            (
                '⚡',
                'Micro-interactions',
                'Smooth animations and interactive elements for better UX.',
            ),
            ('♿', 'Accessibility', 'ARIA labels, keyboard support and prefers-reduced-motion.'),
            ('🔧', 'Production-ready code', 'Clean HTML/CSS/JS you can drop into your project.'),
        ),
    },
    'ru': {
        'lang': 'ru',
        'title': 'Purl AI — Ваш дизайн',
        'default_headline': 'Ваш дизайн — уже готов',
        'default_sub': 'Профессиональный дизайн-макет на основе вашего описания.',
        'nav': ('Главная', 'Возможности', 'Тарифы', 'Контакты'),
        'cta_primary': 'Начать бесплатно →',
        'cta_secondary': 'Узнать больше',
        'intro': 'Генерирую макет...\n',
        'plan': (
            'Анализ требований и структуры страницы',
            'Создание токен-системы и макета',
            'Вёрстка, стилизация и адаптивность',
        ),
        'branches': {
            'landing': (
                'Запустите ваш продукт',
                'Современный лендинг для вашего SaaS-продукта с конверсионным дизайном.',
            ),
            'dashboard': (
                'Аналитика в реальном времени',
                'Отслеживайте ключевые метрики и принимайте решения на основе данных.',
            ),
            'signup': ('Создайте аккаунт', 'Зарегистрируйтесь и начните работать за пару минут.'),
            'portfolio': ('Мои работы', 'Портфолио с фильтрацией проектов по категориям.'),
            'blog': ('Последние статьи', 'Блог с полезными материалами и аналитикой.'),
            'contact': ('Свяжитесь с нами', 'Оставьте заявку и мы ответим в ближайшее время.'),
            'pricing': ('Выберите ваш тариф', 'Подходящий план для любого масштаба.'),
        },
        'features': (
            (
                '🚀',
                'Быстрая разработка',
                'Создание макета за считанные секунды на основе вашего описания.',
            ),
            ('🎨', 'Уникальный дизайн', 'Каждый макет создаётся с нуля под вашу задачу и стиль.'),
            (
                '📱',
                'Адаптивная верстка',
                'Корректное отображение на всех устройствах от 320px до 1440px.',
            ),
            (
                '⚡',
                'Micro-interactions',
                'Плавные анимации и интерактивные элементы для лучшего UX.',
            ),
            ('♿', 'Доступность', 'ARIA-метки, поддержка клавиатуры и prefers-reduced-motion.'),
            (
                '🔧',
                'Готовый код',
                'Чистый HTML/CSS/JS код, готовый к использованию в вашем проекте.',
            ),
        ),
    },
}

# Shared keyword matchers: branch key -> keywords (RU and EN mixed).
_BRANCH_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ('landing', ('лендинг', 'landing', 'продукт', 'saas', 'startup')),
    ('dashboard', ('дашборд', 'dashboard', 'аналитик', 'метрик')),
    ('signup', ('регистраци', 'signup', 'форма')),
    ('portfolio', ('портфолио', 'portfolio')),
    ('blog', ('блог', 'blog', 'статья', 'article')),
    ('contact', ('контакт', 'contact', 'обратная связь')),
    ('pricing', ('тариф', 'pricing', 'price', 'подписк')),
)

# Progress messages shown by the frontend while the mock stream runs.
_STATUS: dict[str, dict[str, str]] = {
    'en': {
        'analysis': 'Analyzing your request...',
        'design': 'Designing the layout and token system...',
        'intro': 'Generating mockup...\n',
        'iter_analysis': 'Analyzing your change request...',
        'iter_design': 'Applying design changes...',
        'iter_intro': 'Updating mockup...\n',
    },
    'ru': {
        'analysis': 'Анализирую ваш запрос...',
        'design': 'Создаю дизайн и токен-систему...',
        'intro': 'Генерирую макет...\n',
        'iter_analysis': 'Анализирую запрос на доработку...',
        'iter_design': 'Вношу изменения в дизайн...',
        'iter_intro': 'Обновляю макет...\n',
    },
}


def status_texts(lang: str) -> dict[str, str]:
    """Progress messages for the mock stream in the given language."""
    return _STATUS.get(lang, _STATUS['en'])


def plan_comment(lang: str) -> str:
    """HTML comment listing the planned steps, in the given language."""
    lines = _MOCK_TEXTS.get(lang, _MOCK_TEXTS['en'])['plan']
    return '<!-- PLAN:\n' + '\n'.join(f'- {line}' for line in lines) + '\n-->'


# ── Template ─────────────────────────────────────────────────────────────────

_MOCK_TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
{font_link}
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  :root {{
    --color-background: {bg};
    --color-surface: {surface};
    --color-text: {text};
    --color-muted: {text_sec};
    --color-primary: {primary};
    --color-accent: {accent};
    --color-border: {border};
    --color-bg: var(--color-background);
    --color-text-secondary: var(--color-muted);
    --color-primary-hover: var(--color-primary);
    --font-display: '{font_display}', system-ui, -apple-system, sans-serif;
    --font-body: '{font_body}', system-ui, -apple-system, sans-serif;
    --radius: {radius};
    --space-sm: {space_sm};
    --space-md: {space_md};
    --space-lg: {space_lg};
    --space-xl: {space_xl};
    --transition: 200ms ease;
  }}
  body {{
    font-family: var(--font-body);
    background: var(--color-bg);
    color: var(--color-text);
    line-height: 1.6;
    min-height: 100vh;
  }}
  h1, h2, h3 {{ font-family: var(--font-display); }}
  .container {{ max-width: 1200px; margin: 0 auto; padding: var(--space-lg); }}
  header {{
    display: flex; justify-content: space-between; align-items: center;
    padding: var(--space-md) var(--space-lg);
    background: var(--color-surface);
    border: 1px solid var(--color-border);
    border-radius: var(--radius);
    margin-bottom: var(--space-xl);
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
  }}
  .logo {{ font-family: var(--font-display); font-weight: 800; font-size: 1.5rem; color: var(--color-primary); }}
  nav a {{
    color: var(--color-text-secondary); text-decoration: none; margin-left: var(--space-lg);
    transition: color var(--transition);
  }}
  nav a:hover {{ color: var(--color-primary); }}
  .hero {{
    text-align: center; padding: var(--space-xl) 0;
  }}
  .hero h1 {{
    font-size: clamp(2rem, 5vw, 3.5rem); font-weight: 800;
    color: var(--color-primary);
    margin-bottom: var(--space-md);
  }}
  .hero p {{
    font-size: 1.125rem; color: var(--color-text-secondary);
    max-width: 600px; margin: 0 auto var(--space-lg);
  }}
  .cta-group {{ display: flex; gap: var(--space-md); justify-content: center; flex-wrap: wrap; }}
  .btn {{
    display: inline-flex; align-items: center; gap: var(--space-sm);
    padding: 12px 28px; border-radius: 999px; font-weight: 600;
    font-size: 1rem; border: none; cursor: pointer;
    transition: all var(--transition); text-decoration: none;
  }}
  .btn-primary {{ background: var(--color-primary); color: #fff; }}
  .btn-primary:hover {{ background: var(--color-primary-hover); transform: translateY(-2px); box-shadow: 0 8px 24px rgba(0,0,0,0.18); }}
  .btn-secondary {{ background: var(--color-surface); color: var(--color-text); border: 1px solid var(--color-border); }}
  .btn-secondary:hover {{ border-color: var(--color-primary); color: var(--color-primary); }}
  .features {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: var(--space-lg); margin-top: var(--space-xl);
  }}
  .feature-card {{
    background: var(--color-surface); border-radius: var(--radius);
    padding: var(--space-lg); transition: all var(--transition);
    border: 1px solid var(--color-border);
  }}
  .feature-card:hover {{ border-color: var(--color-primary); transform: translateY(-4px); box-shadow: 0 12px 40px rgba(0,0,0,0.08); }}
  .feature-icon {{ font-size: 2rem; margin-bottom: var(--space-sm); }}
  .feature-card h3 {{ margin-bottom: var(--space-sm); }}
  .feature-card p {{ color: var(--color-text-secondary); font-size: 0.9375rem; }}
  .footer {{
    text-align: center; padding: var(--space-xl) 0;
    color: var(--color-text-secondary); font-size: 0.875rem;
    margin-top: var(--space-xl);
  }}
  @media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ transition-duration: 0s !important; }} }}
</style>
</head>
<body>
  <div class="container">
    <header data-purl-section="header">
      <div class="logo">Purl</div>
      <nav>{nav_html}</nav>
    </header>
    <section class="hero" data-purl-section="hero">
      <h1>{headline}</h1>
      <p>{subheadline}</p>
      <div class="cta-group">
        <a href="#" class="btn btn-primary">{cta_primary}</a>
        <a href="#" class="btn btn-secondary">{cta_secondary}</a>
      </div>
    </section>
    <section class="features" data-purl-section="features">
      {features_html}
    </section>
    <footer class="footer" data-purl-section="footer">
      <p>© 2026 Purl.</p>
    </footer>
  </div>
</body>
</html>"""


_VARIANT_PRESETS = ['swiss', 'editorial', 'brutalist', 'minimal', 'warm', 'playful', 'retro']


def _variant_preset(preset: str | None, variant: int) -> str | None:
    """Pick a distinct handcrafted preset for each design direction."""
    if variant <= 0:
        return preset
    if preset and preset in _VARIANT_PRESETS:
        index = (_VARIANT_PRESETS.index(preset) + variant) % len(_VARIANT_PRESETS)
        return _VARIANT_PRESETS[index]
    return _VARIANT_PRESETS[(variant - 1) % len(_VARIANT_PRESETS)]


def _mock_generate_html(
    prompt: str,
    plan: bool = False,
    preset: str | None = None,
    design_system: dict | None = None,
    variant: int = 0,
) -> str:
    """Return a hardcoded HTML page for the prompt and optional style preset.

    Known presets get a handcrafted Morrow Coffee page; Auto (``None``) and
    unknown ids keep the branch-aware generic template, which follows the
    resolved design-system tokens and carries section markers for visual editing.
    """
    lang = detect_lang(prompt)

    effective_preset = _variant_preset(preset, variant)
    if effective_preset:
        preset_html = render_preset_page(effective_preset, lang)
        if preset_html is not None:
            if plan:
                preset_html = plan_comment(lang) + '\n' + preset_html
            return preset_html

    from app.services.design_system_service import normalize_design_system

    ds = normalize_design_system(design_system)
    tokens = ds['tokens']
    colors = tokens['colors']
    fonts = tokens['fonts']
    bg = colors.get('background', DEFAULT_DESIGN_COLORS['background'])
    surface = colors.get('surface', DEFAULT_DESIGN_COLORS['surface'])
    text = colors.get('text', DEFAULT_DESIGN_COLORS['text'])
    text_sec = colors.get('muted', DEFAULT_DESIGN_COLORS['muted'])
    primary = colors.get('primary', DEFAULT_DESIGN_COLORS['primary'])
    accent = colors.get('accent', DEFAULT_DESIGN_COLORS['accent'])
    border = colors.get('border', DEFAULT_DESIGN_COLORS['border'])
    font_display = fonts.get('display') or DEFAULT_FONTS['display']
    font_body = fonts.get('body') or DEFAULT_FONTS['body']
    radii = tokens.get('radii') or DEFAULT_RADII
    spacing = tokens.get('spacing') or DEFAULT_SPACING

    families: list[str] = []
    for name in (font_display, font_body):
        if name and name not in families:
            families.append(name)
    font_link = ''
    if families:
        query = '&family='.join(name.replace(' ', '+') for name in families)
        font_link = (
            f'<link href="https://fonts.googleapis.com/css2?family={query}&display=swap" '
            'rel="stylesheet">'
        )

    t = _MOCK_TEXTS[lang]
    title = t['title']
    headline = t['default_headline']
    subheadline = t['default_sub']

    # Extract keywords from prompt
    lower = prompt.lower()
    for key, keywords in _BRANCH_KEYWORDS:
        if any(w in lower for w in keywords):
            headline, subheadline = t['branches'][key]
            break

    features_html = ''
    for icon, feat_title, desc in t['features']:
        features_html += f"""
      <div class="feature-card" tabindex="0" role="article" aria-label="{feat_title}">
        <div class="feature-icon" aria-hidden="true">{icon}</div>
        <h3>{feat_title}</h3>
        <p>{desc}</p>
      </div>"""

    nav_html = ''.join(f'<a href="#">{label}</a>' for label in t['nav'])

    html = _MOCK_TEMPLATE.format(
        lang=t['lang'],
        title=title,
        font_link=font_link,
        bg=bg,
        surface=surface,
        text=text,
        text_sec=text_sec,
        primary=primary,
        accent=accent,
        border=border,
        font_display=font_display,
        font_body=font_body,
        radius=radii[-1] if radii else '12px',
        space_sm=spacing[1] if len(spacing) > 1 else '8px',
        space_md=spacing[2] if len(spacing) > 2 else '16px',
        space_lg=spacing[3] if len(spacing) > 3 else '24px',
        space_xl=spacing[5] if len(spacing) > 5 else '48px',
        headline=headline,
        subheadline=subheadline,
        cta_primary=t['cta_primary'],
        cta_secondary=t['cta_secondary'],
        nav_html=nav_html,
        features_html=features_html,
    )
    if plan:
        html = plan_comment(t['lang']) + '\n' + html
    return html


async def _stream_mock(full_html: str, intro: str | None = None) -> AsyncGenerator[str]:
    """Yield an existing HTML string in small chunks for a realistic stream."""
    yield _sse_event('code', intro if intro is not None else 'Generating mockup...\n')
    await asyncio.sleep(0.2)
    chunk_size = 50
    for i in range(0, len(full_html), chunk_size):
        yield _sse_event('code', full_html[i : i + chunk_size])
        await asyncio.sleep(0.01)
