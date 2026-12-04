"""Shared copy, coffee facts and page scaffold for the Morrow mock presets.

Every preset renders from this module so the seven pages tell one consistent
story. Only presentation and layout change between them.

Pure stdlib: this module is imported by the mock renderers, never by request
handling.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape

BRAND = 'Morrow Coffee Roasters'
WORDMARK = 'MORROW'

# Localized preset names used in <title> and small page labels.
PRESET_NAMES: dict[str, dict[str, str]] = {
    'swiss': {'en': 'Swiss', 'ru': 'Швейцарский'},
    'editorial': {'en': 'Editorial', 'ru': 'Редакционный'},
    'brutalist': {'en': 'Brutalist', 'ru': 'Брутализм'},
    'minimal': {'en': 'Minimal', 'ru': 'Минимализм'},
    'warm': {'en': 'Warm', 'ru': 'Тёплый'},
    'playful': {'en': 'Playful', 'ru': 'Игровой'},
    'retro': {'en': 'Retro terminal', 'ru': 'Ретро-терминал'},
}


@dataclass(frozen=True)
class Coffee:
    """One small-lot coffee from the current harvest."""

    index: str
    name: str
    country: str
    notes: str
    roast: str
    price: str
    process: str
    altitude: str
    lot: str
    blurb: str

    @property
    def place(self) -> str:
        return f'{self.name}, {self.country}'


@dataclass(frozen=True)
class Copy:
    """All visible copy for one language."""

    lang: str
    skip: str
    nav_label: str
    nav: tuple[str, ...]
    eyebrow: str
    headline: str
    headline_lines: tuple[str, str]
    subhead: str
    cta_primary: str
    cta_secondary: str
    harvest_title: str
    harvest_kicker: str
    harvest_label: str
    brew_title: str
    brew_kicker: str
    brew_label: str
    brew_intro: str
    brew_steps: tuple[tuple[str, str], ...]
    subscription_title: str
    subscription_body: str
    subscription_cta: str
    subscription_label: str
    season_label: str
    footer_brand: str
    footer_city: str
    footer_roasted: str
    intro_note: str
    journal_note: str
    shipping_note: str
    hero_meta: tuple[str, ...]
    notes_label: str
    roast_label: str
    price_label: str
    coffee_label: str
    process_label: str
    altitude_label: str
    lot_label: str
    coffees: tuple[Coffee, ...]

    def title(self, preset_id: str) -> str:
        name = PRESET_NAMES[preset_id][self.lang]
        return f'{BRAND} — {name}'


_COFFEES_EN = (
    Coffee(
        index='01',
        name='Kochere',
        country='Ethiopia',
        notes='Jasmine · apricot · bergamot',
        roast='Light roast',
        price='$22',
        process='Washed',
        altitude='1,950 m',
        lot='04-A',
        blurb='A washed heirloom from the hills above Kochere. Bright, floral, tea-like.',
    ),
    Coffee(
        index='02',
        name='La Palma',
        country='Colombia',
        notes='Red apple · cacao · caramel',
        roast='Medium roast',
        price='$20',
        process='Washed',
        altitude='1,700 m',
        lot='04-B',
        blurb='A rounded daily cup from one family farm in Huila. Sweet and dependable.',
    ),
    Coffee(
        index='03',
        name='Gedeb',
        country='Ethiopia',
        notes='Black tea · peach · honey',
        roast='Light roast',
        price='$24',
        process='Natural',
        altitude='2,050 m',
        lot='04-C',
        blurb='Dried slowly on raised beds in Gedeb. Syrupy peach and black tea.',
    ),
)

_COFFEES_RU = (
    Coffee(
        index='01',
        name='Кочере',
        country='Эфиопия',
        notes='Жасмин · абрикос · бергамот',
        roast='Светлая обжарка',
        price='$22',
        process='Мытая',
        altitude='1 950 м',
        lot='04-A',
        blurb='Мытая разновидность с холмов над Кочере. Яркая, цветочная, чайная.',
    ),
    Coffee(
        index='02',
        name='Ла-Пальма',
        country='Колумбия',
        notes='Красное яблоко · какао · карамель',
        roast='Средняя обжарка',
        price='$20',
        process='Мытая',
        altitude='1 700 м',
        lot='04-B',
        blurb='Округлый кофе на каждый день с семейной фермы в Уиле. Сладкий и надёжный.',
    ),
    Coffee(
        index='03',
        name='Гедеб',
        country='Эфиопия',
        notes='Чёрный чай · персик · мёд',
        roast='Светлая обжарка',
        price='$24',
        process='Натуральная',
        altitude='2 050 м',
        lot='04-C',
        blurb='Медленная сушка на приподнятых столах в Гедебе. Густой персик и чёрный чай.',
    ),
)

COPY: dict[str, Copy] = {
    'en': Copy(
        lang='en',
        skip='Skip to content',
        nav_label='Primary navigation',
        nav=('Shop', 'Our story', 'Brew guide', 'Journal'),
        eyebrow='SPECIALTY COFFEE · SEASON 04',
        headline='Coffee with a sense of place.',
        headline_lines=('Coffee with a', 'sense of place.'),
        subhead=("Small-lot beans, roasted in small batches and shipped the week they're roasted."),
        cta_primary='Shop the harvest.',
        cta_secondary='Join the subscription.',
        harvest_title="This month's harvest",
        harvest_kicker='SEASON 04 · THREE LOTS',
        harvest_label='Harvest',
        brew_title='The 2:30 pour-over',
        brew_kicker='BREW GUIDE · ONE CUP',
        brew_label='Brew guide',
        brew_intro='One cup, 2:30, no fuss. A recipe we come back to every morning.',
        brew_steps=(
            ('Dose', '15 g coffee, medium grind'),
            ('Water', '250 g water at 94 °C'),
            ('Bloom', 'Bloom with 40 g, wait 40 s'),
            ('Pour', 'Pour in three stages'),
        ),
        subscription_title='Fresh coffee, on your rhythm.',
        subscription_body='Every two weeks. Pause or cancel anytime.',
        subscription_cta='Start a subscription',
        subscription_label='Subscription',
        season_label='Season 04',
        footer_brand='Morrow Coffee Roasters',
        footer_city='Portland, Oregon',
        footer_roasted='Roasted on Tuesdays',
        intro_note=(
            'We buy whole lots from growers we know, roast them on Tuesdays and ship them '
            'the same week. Nothing waits in a warehouse for a season to turn.'
        ),
        journal_note='Notes from the roastery, new every other Friday.',
        shipping_note='Free shipping over $40',
        hero_meta=('Small lots', 'Roasted Tuesdays', 'Portland, Oregon'),
        notes_label='Tasting notes',
        roast_label='Roast',
        price_label='Price',
        coffee_label='Coffee',
        process_label='Process',
        altitude_label='Altitude',
        lot_label='Lot',
        coffees=_COFFEES_EN,
    ),
    'ru': Copy(
        lang='ru',
        skip='Перейти к содержанию',
        nav_label='Основная навигация',
        nav=('Кофе', 'История', 'Гайд', 'Журнал'),
        eyebrow='СПЕШЕЛТИ-КОФЕ · СЕЗОН 04',
        headline='Кофе с характером места.',
        headline_lines=('Кофе с характером', 'места.'),
        subhead='Микролоты, обжаренные малыми партиями и отправленные на той же неделе.',
        cta_primary='Купить урожай.',
        cta_secondary='Оформить подписку.',
        harvest_title='Урожай этого месяца',
        harvest_kicker='СЕЗОН 04 · ТРИ ЛОТА',
        harvest_label='Урожай',
        brew_title='Пуровер за 2:30',
        brew_kicker='ГАЙД · ОДНА ЧАШКА',
        brew_label='Гайд',
        brew_intro='Одна чашка, 2:30, без суеты. Рецепт, к которому возвращаемся каждое утро.',
        brew_steps=(
            ('Доза', '15 г кофе, средний помол'),
            ('Вода', '250 г воды, 94 °C'),
            ('Блум', 'Блум 40 г, пауза 40 с'),
            ('Пролив', 'В три этапа'),
        ),
        subscription_title='Свежий кофе — в вашем ритме.',
        subscription_body='Раз в две недели. Пауза или отмена в любой момент.',
        subscription_cta='Начать подписку',
        subscription_label='Подписка',
        season_label='Сезон 04',
        footer_brand='Morrow Coffee Roasters',
        footer_city='Портленд, Орегон',
        footer_roasted='Обжарка по вторникам',
        intro_note=(
            'Мы покупаем целые лоты у знакомых фермеров, обжариваем по вторникам и '
            'отправляем на той же неделе. Ничего не ждёт на складе следующего сезона.'
        ),
        journal_note='Заметки с обжарки — каждую вторую пятницу.',
        shipping_note='Бесплатная доставка от $40',
        hero_meta=('Микролоты', 'Обжарка по вторникам', 'Портленд, Орегон'),
        notes_label='Дегустационные ноты',
        roast_label='Обжарка',
        price_label='Цена',
        coffee_label='Кофе',
        process_label='Обработка',
        altitude_label='Высота',
        lot_label='Лот',
        coffees=_COFFEES_RU,
    ),
}


def copy_for(lang: str) -> Copy:
    """Return the copy pack for *lang* (``ru`` prefix or English fallback)."""
    code = 'ru' if str(lang or '').strip().lower().startswith('ru') else 'en'
    return COPY[code]


def wordmark_html(tag: str = 'span', class_name: str = '') -> str:
    """The brand wordmark, optionally wrapped in a tag with a class."""
    cls = f' class="{class_name}"' if class_name else ''
    return f'<{tag}{cls}>Morrow</{tag}>'


def document(
    *,
    preset_id: str,
    copy: Copy,
    css: str,
    body: str,
    fonts: str,
    meta_extra: str = '',
    theme_color: str = '#F2F0EB',
) -> str:
    """Wrap a preset body in a complete, standalone HTML document."""
    title = escape(copy.title(preset_id))
    description = escape(copy.subhead)
    return f"""<!DOCTYPE html>
<html lang="{copy.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="{theme_color}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fonts}
{meta_extra}<style>
*, *::before, *::after {{ box-sizing: border-box; }}
html {{ -webkit-text-size-adjust: 100%; }}
body {{ margin: 0; }}
img, svg {{ display: block; max-width: 100%; }}
a {{ color: inherit; }}
button, input {{ font: inherit; }}
::selection {{ background: rgba(17, 17, 17, 0.16); }}
.skip {{
  position: fixed; top: 12px; left: 12px; z-index: 100;
  padding: 10px 16px; background: #fff; color: #111;
  font-family: system-ui, sans-serif; font-size: 14px;
  transform: translateY(-200%); transition: transform 160ms ease;
}}
.skip:focus {{ transform: none; }}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }}
}}
{css}
</style>
</head>
<body data-mock-theme="morrow" data-preset="{preset_id}">
{body}
</body>
</html>
"""
