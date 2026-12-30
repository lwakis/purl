"""Shared page chrome and reusable sections for parametric previews."""

from __future__ import annotations

from typing import Any

from app.services.prompt_previews.gen_core import art_img, esc
from app.services.prompt_previews.gen_css import BASE_CSS, root_css
from app.services.template_kit import document

CTA = 'cta-main'
QUIET = 'link-quiet'


def page(t: dict[str, Any], title: str, description: str, body: str) -> str:
    css = root_css(t) + BASE_CSS
    return document(
        title=title,
        description=description,
        lang='en',
        css=css,
        body=body,
        body_attrs='id="top"',
        theme_color=t['bg'],
    )


def brand_mark(brand: str) -> str:
    letters = ''.join(part[0] for part in brand.split()[:2]).upper() or 'P'
    return letters[:2]


def nav(
    t: dict[str, Any],
    brand: str,
    links: list[tuple[str, str]],
    *,
    cta_label: str = 'Get started',
    cta_href: str = '#top',
    announce: str = '',
) -> str:
    announce_html = f'<div class="announce">{esc(announce)}</div>' if announce else ''
    link_html = ''.join(f'<a href="#{esc(target)}">{esc(label)}</a>' for label, target in links)
    cta_html = (
        f'<div class="nav-actions"><a class="cta-nav" href="{esc(cta_href)}">{esc(cta_label)}</a></div>'
        if cta_label
        else ''
    )
    return (
        f'{announce_html}'
        f'<header class="nav" data-purl-section="header">'
        f'<div class="wrap nav-inner">'
        f'<a class="brand" href="#top"><span class="brand-mark" aria-hidden="true">{brand_mark(brand)}</span>{esc(brand)}</a>'
        f'<nav class="nav-links" aria-label="Primary">{link_html}</nav>'
        f'{cta_html}'
        f'</div></header>'
    )


def footer(
    t: dict[str, Any],
    brand: str,
    blurb: str,
    links: list[tuple[str, str]],
    *,
    newsletter: bool = False,
) -> str:
    explore = ''.join(f'<a href="#{esc(target)}">{esc(label)}</a>' for label, target in links)
    resource = ''.join(
        f'<a href="#top">{esc(label)}</a>' for label in ('Journal', 'Changelog', 'Status')
    )
    legal = ''.join(f'<a href="#top">{esc(label)}</a>' for label in ('Privacy', 'Terms', 'Cookies'))
    news = ''
    if newsletter:
        news = (
            '<div class="card" style="margin-bottom:24px">'
            '<h2>Stay close to the work</h2>'
            '<p>One short dispatch each month with new releases, notes and experiments.</p>'
            '<form class="inline-form" action="#top" method="post" style="margin:0;max-width:none">'
            '<label class="sr-only" for="footer-email">Email address</label>'
            '<input id="footer-email" name="email" type="email" placeholder="you@studio.com" autocomplete="email">'
            '<button class="cta-main" type="submit">Subscribe</button>'
            '</form></div>'
        )
    return (
        f'<footer class="site-footer" data-purl-section="footer">'
        f'<div class="wrap">'
        f'{news}'
        f'<div class="footer-grid">'
        f'<div><a class="brand" href="#top"><span class="brand-mark" aria-hidden="true">{brand_mark(brand)}</span>{esc(brand)}</a>'
        f'<p>{esc(blurb)}</p></div>'
        f'<div><p class="foot-title">Explore</p><div class="foot-links">{explore}</div></div>'
        f'<div><p class="foot-title">Resources</p><div class="foot-links">{resource}</div></div>'
        f'<div><p class="foot-title">Legal</p><div class="foot-links">{legal}</div></div>'
        f'</div>'
        f'<div class="footer-bottom"><span>© 2026 {esc(brand)}. All rights reserved.</span>'
        f'<span>Designed with care, built to last.</span></div>'
        f'</div></footer>'
    )


def section_head(eyebrow: str, title: str, intro: str = '') -> str:
    eyebrow_html = f'<p class="eyebrow">{esc(eyebrow)}</p>' if eyebrow else ''
    intro_html = f'<p>{esc(intro)}</p>' if intro else ''
    return f'<div class="section-head"><div>{eyebrow_html}<h2>{esc(title)}</h2></div>{intro_html}</div>'


def cards_grid(cards: list[dict[str, str]], cols: int = 3) -> str:
    html = []
    for card in cards:
        icon = f'<span class="card-icon" aria-hidden="true">{esc(card.get("icon", "•"))}</span>'
        html.append(
            f'<article class="card">{icon}<h3>{esc(card["title"])}</h3><p>{esc(card["body"])}</p></article>'
        )
    return f'<div class="grid-{cols}">{"".join(html)}</div>'


def stats_band(stats: list[tuple[str, str]]) -> str:
    cells = ''.join(
        f'<div class="stat"><strong>{esc(value)}</strong><span>{esc(label)}</span></div>'
        for value, label in stats
    )
    return f'<div class="band" data-purl-section="stats"><div class="wrap"><div class="stats">{cells}</div></div></div>'


def quote_block(quote: str, name: str, role: str) -> str:
    return (
        f'<section class="section" data-purl-section="quote">'
        f'<div class="wrap"><div class="quote">'
        f'<h2 class="sr-only">A note from a customer</h2>'
        f'<blockquote>“{esc(quote)}”</blockquote>'
        f'<p><strong>{esc(name)}</strong> · {esc(role)}</p>'
        f'</div></div></section>'
    )


def tier_card(tier: dict[str, Any], featured: bool = False) -> str:
    badge = f'<span class="badge">{esc(tier["badge"])}</span>' if tier.get('badge') else ''
    features = ''.join(f'<li>{esc(item)}</li>' for item in tier['features'])
    return (
        f'<div class="tier{" featured" if featured else ""}">'
        f'{badge}'
        f'<h3>{esc(tier["name"])}</h3>'
        f'<p>{esc(tier["blurb"])}</p>'
        f'<div class="price">{esc(tier["price"])}<small>{esc(tier.get("note", "/month"))}</small></div>'
        f'<p class="bill-note">{esc(tier.get("billing", "Billed monthly · cancel anytime"))}</p>'
        f'<ul>{features}</ul>'
        f'<a class="tier-cta" href="#top">{esc(tier.get("cta", "Get started"))}</a>'
        f'</div>'
    )


def pricing_grid(tiers: list[dict[str, Any]], featured_index: int = 1) -> str:
    cells = ''.join(
        tier_card(tier, featured=(index == featured_index)) for index, tier in enumerate(tiers)
    )
    wrapper = 'pricing-grid' if len(tiers) == 3 else 'grid-4'
    return f'<div class="{wrapper}">{cells}</div>'


def faq_list(items: list[tuple[str, str]]) -> str:
    rows = ''.join(
        f'<details><summary>{esc(question)}</summary><div class="faq-body"><p>{esc(answer)}</p></div></details>'
        for question, answer in items
    )
    return f'<div class="faq">{rows}</div>'


def field(
    input_id: str,
    label: str,
    *,
    input_type: str = 'text',
    placeholder: str = '',
    autocomplete: str = '',
) -> str:
    auto = f' autocomplete="{esc(autocomplete)}"' if autocomplete else ''
    ph = f' placeholder="{esc(placeholder)}"' if placeholder else ''
    return (
        f'<div class="field"><label for="{esc(input_id)}">{esc(label)}</label>'
        f'<input id="{esc(input_id)}" name="{esc(input_id)}" type="{esc(input_type)}"{ph}{auto}></div>'
    )


def textarea_field(input_id: str, label: str, placeholder: str = '') -> str:
    ph = f' placeholder="{esc(placeholder)}"' if placeholder else ''
    return (
        f'<div class="field"><label for="{esc(input_id)}">{esc(label)}</label>'
        f'<textarea id="{esc(input_id)}" name="{esc(input_id)}"{ph}></textarea></div>'
    )


def select_field(input_id: str, label: str, options: list[str]) -> str:
    opts = ''.join(f'<option>{esc(option)}</option>' for option in options)
    return (
        f'<div class="field"><label for="{esc(input_id)}">{esc(label)}</label>'
        f'<select id="{esc(input_id)}" name="{esc(input_id)}">{opts}</select></div>'
    )


def hero_art(t: dict[str, Any], kind: str, alt: str, css_class: str = 'art-frame') -> str:
    return art_img(t, kind, alt, css_class=css_class)


def avatar_group(t: dict[str, Any], brand: str, count: int = 3) -> str:
    images = ''.join(
        art_img(
            t,
            'avatar',
            f'{brand} community member {index + 1}',
            seed=t['seed'] + index,
            css_class='',
        )
        for index in range(count)
    )
    return f'<span class="avatars" aria-hidden="true">{images}</span>'
