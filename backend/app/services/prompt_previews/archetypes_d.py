"""Archetypes for style systems, motion backgrounds and components."""

from __future__ import annotations

from typing import Any

from app.services.prompt_previews.gen_chrome import (
    cards_grid,
    footer,
    nav,
    page,
    section_head,
    stats_band,
)
from app.services.prompt_previews.gen_core import art_img, esc, style_name


def render_style(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    style = style_name(item)
    body = nav(
        t,
        brand,
        [('Palette', 'palette'), ('Type', 'type'), ('Components', 'components')],
        cta_label='Get the system',
        cta_href='#components',
    )
    body += (
        f'<section class="hero" id="hero" data-purl-section="hero"><div class="wrap hero-split">'
        f'<div><p class="eyebrow">Design system · {esc(style)}</p>'
        f'<h1>{esc(style)} in practice</h1>'
        f'<p class="lede">{esc(brand)} pairs {esc(fl["benefit"])} with a compact set of tokens, type styles and components that stay coherent across every screen.</p>'
        f'<div class="actions"><a class="cta-main" href="#components">Explore the system</a>'
        f'<a class="link-quiet" href="#palette">See the palette</a></div>'
        f'<div class="spec-row"><span class="spec">9 color tokens</span><span class="spec">2 font families</span><span class="spec">Responsive by default</span></div>'
        f'</div><div class="art-frame">{art_img(t, "editorial" if t["editorial"] else "orb", f"{brand} visual language")}</div>'
        f'</div></section>'
    )
    swatches = ''.join(
        f'<div><div class="swatch swatch-{index}"></div><p class="swatch-name">{esc(label)}</p></div>'
        for index, label in enumerate(['Canvas', 'Surface', 'Ink', 'Accent', 'Accent two'], start=1)
    )
    body += (
        f'<section class="section" id="palette" data-purl-section="palette"><div class="wrap">'
        f'{section_head("Palette", "A compact set of colors", "Nine tokens cover canvas, surface, ink, accents and actions, so every screen stays in family.")}'
        f'<div class="swatches">{swatches}</div>'
        f'<p style="margin-top:18px">Every accent is paired with a readable text token and a clear on-accent color, so buttons and labels keep their contrast on light and dark surfaces.</p>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="type" data-purl-section="type"><div class="wrap">'
        f'{section_head("Typography", "Two voices, one clear hierarchy", "A display face carries the personality; a steady reading face keeps long copy comfortable.")}'
        f'<div class="style-grid">'
        f'<div class="card"><p class="type-specimen">Aa Bb Cc</p><h3>Display</h3><p>Large, confident and tightly tracked. Used for the first impression and section openings, never for body copy.</p></div>'
        f'<div class="card"><p class="type-specimen">Aa</p><h3>Reading</h3><p>Calm, open and easy at small sizes. Carries paragraphs, labels and interface text without competing with the headline.</p></div>'
        f'</div></div></section>'
    )
    body += (
        f'<section class="section" id="components" data-purl-section="components"><div class="wrap">'
        f'{section_head("Components", "Pieces that stay in sync", "Buttons, fields, cards and toggles share the same tokens and states.")}'
        f'<div class="comp-grid">'
        f'<div class="demo-stage"><h3>Actions</h3><p>One primary action per view, with a quiet secondary when a choice needs a companion.</p><div class="component-row"><span class="demo-pill">Start building</span><span class="demo-pill ghost">View details</span></div></div>'
        f'<div class="demo-stage"><h3>Fields</h3><p>Labels sit above the control, helper text stays close and focus is always visible.</p><div class="demo-input">you@studio.com</div></div>'
        f'<div class="demo-stage"><h3>Cards</h3><p>A single surface, one border and a clear title make dense information easy to scan.</p><div class="demo-card"><strong>Weekly summary</strong><span>12 updates · 3 owners</span></div></div>'
        f'<div class="demo-stage"><h3>Toggles</h3><p>Small states with clear contrast and enough target area for a comfortable tap.</p><span class="demo-toggle" aria-hidden="true"><i></i></span></div>'
        f'</div></div></section>'
    )
    body += (
        f'<section class="section" id="principles" data-purl-section="principles"><div class="wrap">'
        f'{section_head("Principles", "Rules that keep it coherent", "Three habits that make the system feel like one product as it grows.")}'
        f'{cards_grid([{"icon": "01", "title": "Contrast first", "body": "Every text token is checked against the surface it sits on, so accessibility is part of the palette."}, {"icon": "02", "title": "One accent at a time", "body": "A single accent carries attention. Secondary colors support the hierarchy instead of competing."}, {"icon": "03", "title": "Space is a material", "body": "Generous rhythm and a small type scale keep the interface calm even when the content is dense."}])}'
        f'</div></section>'
    )
    body += footer(
        t,
        brand,
        f'{brand} is a complete visual language for {fl["audience"]}.',
        [('Palette', 'palette'), ('Type', 'type'), ('Components', 'components')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_animation(
    item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]
) -> str:
    slug = item['slug']
    if 'force-field' in slug:
        headline = 'A force field that follows your cursor'
        lede = f'{brand} is an interactive particle field that bends around the pointer and settles back into a calm grid.'
    elif 'lightning' in slug:
        headline = 'Electric discharge, live in the browser'
        lede = f'{brand} draws a branching bolt with adjustable intensity, hue and afterglow.'
    elif 'hyperspeed' in slug:
        headline = 'Warp speed without the weight'
        lede = f'{brand} turns a simple scroll into a deep, fast star field with a few lightweight controls.'
    elif 'tubes' in slug:
        headline = 'Neon tubes that follow the cursor'
        lede = f'{brand} bends a glowing bundle of light toward the pointer, with a soft afterimage that lingers.'
    elif 'gooey' in slug:
        headline = 'A liquid gradient with a mind of its own'
        lede = f'{brand} blends slow-moving blobs into a gooey field that leans toward the cursor.'
    elif 'light-rays' in slug:
        headline = 'Soft rays, sharp control'
        lede = f'{brand} layers warm beams and haze into a quiet background that still feels alive.'
    elif 'stacking-cards' in slug:
        headline = 'Cards that stack as you scroll'
        lede = f'{brand} pins a deck of cards at the top of the viewport, revealing each one as the previous settles behind it.'
    elif 'hover-reveal' in slug:
        headline = 'Hover, reveal, breathe'
        lede = f'{brand} turns a simple hover into a considered reveal, with motion that feels tactile instead of busy.'
    elif 'horizontal-gallery' in slug:
        headline = 'A gallery that turns scroll into sideways motion'
        lede = f'{brand} locks a section in place and translates vertical scroll into a smooth horizontal walk.'
    elif 'exploded-view' in slug:
        headline = 'Watch the whole thing come apart'
        lede = f'{brand} pulls a single object into its parts as you scroll, then brings it back together with a satisfying click.'
    elif 'parallax-stars' in slug:
        headline = 'A field of stars that moves with you'
        lede = f'{brand} layers pixel stars at different depths for a calm, responsive parallax atmosphere.'
    elif 'scroll-journey' in slug:
        headline = 'A line that draws itself as you travel'
        lede = f'{brand} connects sections with a single SVG path that fills in as the reader moves down the page.'
    else:
        headline = f'{brand} adds depth without the drag'
        lede = f'{brand} is a lightweight motion study built for real interfaces, with a calm default and a clear off switch.'

    body = nav(
        t,
        brand,
        [('Demo', 'demo'), ('How', 'how'), ('Use cases', 'use')],
        cta_label='Get the effect',
        cta_href='#demo',
    )
    motion_cards = ''
    if any(word in slug for word in ['stacking', 'horizontal', 'hover', 'exploded', 'journey']):
        motion_cards = (
            '<div class="motion-card c1">01 · Discover</div>'
            '<div class="motion-card c2">02 · Design</div>'
            '<div class="motion-card c3">03 · Ship</div>'
        )
    body += (
        f'<section class="hero" id="hero" data-purl-section="hero"><div class="wrap hero-split">'
        f'<div><p class="eyebrow">Motion study · {esc(item["name"].split(" — ")[0])}</p><h1>{esc(headline)}</h1>'
        f'<p class="lede">{esc(lede)}</p>'
        f'<div class="actions"><a class="cta-main" href="#demo">View live demo</a><a class="link-quiet" href="#how">How it works</a></div>'
        f'<div class="spec-row"><span class="spec">60fps target</span><span class="spec">Reduced-motion safe</span><span class="spec">Responsive canvas</span></div></div>'
        f'<div class="motion-stage" id="demo" data-purl-section="demo">'
        f'<span class="orb"></span><span class="orb alt"></span><span class="orb soft"></span>'
        f'{motion_cards}'
        f'<div class="motion-title"><h2>Live preview</h2><p>{esc(item["name"].split(" — ")[0])} reacts to scroll, cursor and time.</p></div>'
        f'</div></div></section>'
    )
    body += (
        f'<section class="section" id="how" data-purl-section="how"><div class="wrap">'
        f'{section_head("How it works", "Built for real interfaces", "Three deliberate layers keep the effect smooth, legible and easy to switch off.")}'
        f'{cards_grid([{"icon": "01", "title": "One clear trigger", "body": "Motion starts from a single input — scroll, pointer or time — so the behavior is easy to predict and tune."}, {"icon": "02", "title": "A quiet default", "body": "The resting state already looks composed. Movement adds depth without hiding the content underneath."}, {"icon": "03", "title": "A clean exit", "body": "When reduced motion is requested, the effect falls back to a calm static frame with the same hierarchy."}])}'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="use" data-purl-section="use"><div class="wrap"><div class="work-grid">'
        f'<div>{section_head("Use cases", f"Where {fl['audience']} use it", "A background or transition that supports the story instead of stealing the scene.")}'
        f'<p>Use {esc(brand)} on launch pages, portfolio covers and product moments where a little atmosphere makes the first screen feel alive.</p>'
        f'<div class="spec-row"><span class="spec">Landing pages</span><span class="spec">Portfolio covers</span><span class="spec">Launch moments</span></div></div>'
        f'<div class="art-frame">{art_img(t, "scene" if t["editorial"] else "orb", f"{brand} atmosphere preview")}</div>'
        f'</div></div></section>'
    )
    body += stats_band(
        [
            ('60fps', 'Target frame rate'),
            ('<16kb', 'Core payload'),
            ('3', 'Tunable inputs'),
            ('0', 'Blocking scripts'),
        ]
    )
    body += footer(
        t,
        brand,
        f'{brand} is a motion study for {fl["audience"]} who care about atmosphere and speed.',
        [('Demo', 'demo'), ('How', 'how'), ('Use cases', 'use')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_component(
    item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]
) -> str:
    slug = item['slug']
    if 'light-beam-button' in slug:
        headline = 'A button worth pressing'
        lede = f'{brand} wraps a rotating light beam around a crisp action, adding a little ceremony to the primary click.'
        demo = '<div class="demo-stage"><h3>Button states</h3><p>Hover to see the beam travel around the edge while the label stays still.</p><div class="component-row"><span class="demo-pill">Start building</span><span class="demo-pill ghost">View code</span></div></div>'
    elif 'glow-cursor-button' in slug:
        headline = 'Light that follows the cursor'
        lede = f'{brand} pulls a soft glow toward the pointer, giving a simple button a tactile, responsive surface.'
        demo = '<div class="demo-stage"><h3>Pointer glow</h3><p>A warm halo tracks the cursor and settles when the pointer leaves.</p><div class="component-row"><span class="demo-pill">Start building</span><span class="demo-pill ghost">View code</span></div></div>'
    elif 'ghost-cursor' in slug:
        headline = 'A cursor with a little atmosphere'
        lede = f'{brand} leaves a smoky trail behind the pointer, built for hero sections that want a memorable first second.'
        demo = '<div class="motion-stage"><span class="orb"></span><span class="orb alt"></span><span class="orb soft"></span><div class="motion-title"><p class="type-specimen">Glow</p><p>Smoke follows the pointer and fades on its own.</p></div></div>'
    elif 'interactive-folder' in slug:
        headline = 'A folder that invites a click'
        lede = f'{brand} opens with a playful lift and lets a few paper cards drift out, then tucks them back when closed.'
        demo = '<div class="demo-stage"><h3>Folder preview</h3><p>Open state with two paper cards peeking out.</p><div class="comp-grid"><div class="demo-card"><strong>Brand assets</strong><span>24 files · 18 MB</span></div><div class="demo-card"><strong>Motion studies</strong><span>8 files · 42 MB</span></div></div></div>'
    elif 'pill-nav' in slug:
        headline = 'Navigation that stays out of the way'
        lede = f'{brand} condenses the main links into a compact pill with a soft hover indicator and a rotating mark.'
        demo = '<div class="demo-stage"><h3>Navigation pill</h3><p>A compact bar that stays readable over any background.</p><div class="component-row"><span class="chip">Home</span><span class="chip">Work</span><span class="chip">Studio</span><span class="chip">Hello</span></div></div>'
    elif 'rolodex' in slug:
        headline = 'Words that flip like a card file'
        lede = f'{brand} cycles through a short list of words with a physical rolodex flip, one character at a time.'
        demo = '<div class="demo-stage"><h3>Word cycle</h3><p>Each word lands with a soft mechanical snap.</p><p class="type-specimen">Design · Build · Ship</p></div>'
    elif 'typing' in slug:
        headline = 'Type that arrives at its own pace'
        lede = f'{brand} reveals a headline one character at a time, with a caret that keeps the rhythm honest.'
        demo = '<div class="demo-stage"><h3>Typing rhythm</h3><p>A calm reveal for a single line of copy.</p><p class="type-specimen">Make the first mark.</p><div class="code-chips"><span class="code-chip">50ms per character</span><span class="code-chip">Caret included</span></div></div>'
    elif 'shiny-text' in slug:
        headline = 'A little shine across the headline'
        lede = f'{brand} sweeps a soft highlight across display text, adding polish without turning the page into a light show.'
        demo = '<div class="demo-stage"><h3>Shine sweep</h3><p>A slow highlight crosses the letters and disappears.</p><p class="type-specimen">Quietly brilliant.</p></div>'
    elif 'loading' in slug:
        headline = 'A loading state with personality'
        lede = f'{brand} turns the wait into a short, characterful sequence of shapes and lines that still finishes fast.'
        demo = '<div class="demo-stage"><h3>Loading sequence</h3><p>A character-like loader with a clear finish line.</p><div class="steps"><span class="step-dot on"></span><span class="step-dot on"></span><span class="step-dot"></span><span class="step-dot"></span></div><div class="price">72%<small>loaded</small></div></div>'
    elif 'counter' in slug:
        headline = 'Numbers that land with weight'
        lede = f'{brand} rolls a figure into place with mechanical ease, so a key number feels worth pausing for.'
        demo = '<div class="demo-stage"><h3>Rolling counter</h3><p>A smooth mechanical transition from zero to the final figure.</p><div class="price">12,480<small>happy teams</small></div></div>'
    elif 'card-swap' in slug or 'card-stack' in slug:
        headline = 'Cards that trade places with grace'
        lede = f'{brand} cycles a small stack of cards with depth and perspective, keeping each one readable as it comes forward.'
        demo = '<div class="demo-stage"><h3>Card stack</h3><p>Three cards take turns at the front with a soft sense of depth.</p><div class="comp-grid"><div class="demo-card"><strong>Card one</strong><span>12 notes · 3 owners</span></div><div class="demo-card"><strong>Card two</strong><span>Review · 24 July</span></div></div></div>'
    else:
        headline = f'{brand}, ready for your interface'
        lede = f'{brand} is a small interface piece with sensible defaults, clear states and motion that respects the reader.'
        demo = '<div class="demo-stage"><h3>Live preview</h3><p>A focused interaction with room to breathe.</p><div class="component-row"><span class="demo-pill">Start building</span><span class="demo-pill ghost">View code</span></div></div>'

    body = nav(
        t,
        brand,
        [('Demo', 'demo'), ('API', 'api'), ('Examples', 'examples')],
        cta_label='Get the component',
        cta_href='#api',
    )
    body += (
        f'<section class="hero" id="hero" data-purl-section="hero"><div class="wrap hero-center">'
        f'<p class="eyebrow">Component · {esc(item["name"].split(" — ")[0])}</p><h1>{esc(headline)}</h1>'
        f'<p class="lede">{esc(lede)}</p>'
        f'<div class="actions"><a class="cta-main" href="#demo">Try the demo</a><a class="link-quiet" href="#api">Read the API</a></div>'
        f'<div class="spec-row" style="justify-content:center"><span class="spec">Zero dependencies</span><span class="spec">Keyboard ready</span><span class="spec">Reduced-motion safe</span></div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="demo" data-purl-section="demo"><div class="wrap">'
        f'{section_head("Live demo", "See it in motion", "A focused preview of the interaction, with the details that make it feel finished.")}'
        f'{demo}</div></section>'
    )
    body += (
        f'<section class="section" id="api" data-purl-section="api"><div class="wrap">'
        f'{section_head("API", "Drop-in and production ready", "Small surface area, sensible defaults and motion that respects user settings.")}'
        f'{cards_grid([{"icon": "01", "title": "One clear prop", "body": "Configure the main behavior with a single option and leave the rest to thoughtful defaults."}, {"icon": "02", "title": "Accessible by default", "body": "Focus states, labels and reduced-motion fallbacks are built in from the first render."}, {"icon": "03", "title": "Themed with tokens", "body": "Every color, radius and shadow reads from your existing design tokens."}])}'
        f'<div class="code-chips" style="margin-top:18px"><span class="code-chip">Zero dependencies</span><span class="code-chip">Reduced motion</span><span class="code-chip">Keyboard ready</span><span class="code-chip">Themed with tokens</span></div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="examples" data-purl-section="examples"><div class="wrap"><div class="work-grid">'
        f'<div>{section_head("Examples", "Made to fit real interfaces", f"{brand} looks at home in {fl['subject']}, from a first landing screen to a dense workspace.")}'
        f'<p>Use it as the one memorable moment in an otherwise quiet page, or repeat it across a set of related components with the same tokens.</p>'
        f'<div class="spec-row"><span class="spec">Landing pages</span><span class="spec">Product UI</span><span class="spec">Portfolios</span></div></div>'
        f'<div class="art-frame">{art_img(t, "browser" if "button" in slug else "ui", f"{brand} component example")}</div>'
        f'</div></div></section>'
    )
    body += footer(
        t,
        brand,
        f'{brand} is a small interface piece for {fl["audience"]} who want {fl["benefit"]}.',
        [('Demo', 'demo'), ('API', 'api'), ('Examples', 'examples')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)
