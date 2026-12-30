"""Archetypes for mobile apps, onboarding, email and chat."""

from __future__ import annotations

from typing import Any

from app.services.prompt_previews.gen_chrome import (
    avatar_group,
    cards_grid,
    field,
    footer,
    nav,
    page,
    quote_block,
    section_head,
    select_field,
    stats_band,
)
from app.services.prompt_previews.gen_core import art_img, esc


def _phone(t: dict[str, Any], brand: str, variant: str, seed: int, alt: bool = False) -> str:
    screen_class = 'phone-screen alt' if alt else 'phone-screen'
    bar = '<div class="app-bar"><span>9:41</span><span>● ● ●</span></div>'
    content = ''
    if variant == 'music':
        cover = art_img(t, 'square', f'{brand} album artwork', seed=seed, css_class='phone-cover')
        content = (
            f'{cover}<p class="phone-title">{"Midnight Bloom" if not alt else "Paper Rooms"}</p>'
            f'<p>{"Lumen Field · 4:12" if not alt else "Aster Row · 3:48"}</p>'
            f'<div class="steps"><span class="step-dot on"></span><span class="step-dot"></span><span class="step-dot"></span><span class="step-dot"></span></div>'
            f'<div class="component-row"><span class="demo-pill">Play</span><span class="demo-pill ghost">Next</span></div>'
        )
    elif variant == 'wallet':
        content = (
            '<div class="demo-card"><strong>Total balance</strong><span>$4,820.40</span></div>'
            '<p class="phone-title">Recent activity</p>'
            '<div class="demo-card"><strong>Studio rent</strong><span>−$1,200 · Today</span></div>'
            '<div class="demo-card"><strong>Northstar invoice</strong><span>+$2,400 · Yesterday</span></div>'
            '<div class="demo-card"><strong>Figma annual</strong><span>−$144 · Monday</span></div>'
        )
    elif variant == 'habit':
        cover = art_img(
            t, 'square', f'{brand} habit illustration', seed=seed, css_class='phone-cover'
        )
        content = (
            f'{cover}<p class="phone-title">Today’s rhythm</p>'
            f'<div class="demo-card"><strong>Drink water</strong><span>6 of 8 glasses</span></div>'
            f'<div class="demo-card"><strong>Ten minute walk</strong><span>Done before lunch</span></div>'
            f'<div class="demo-card"><strong>Read twelve pages</strong><span>One chapter left</span></div>'
            f'<div class="component-row"><span class="status-pill">3 day streak</span><span class="status-pill">Calm pace</span></div>'
        )
    elif variant == 'index':
        content = (
            f'<p class="phone-title">{"Sections" if not alt else "Library"}</p>'
            f'<div class="demo-card"><strong>01 · Overview</strong><span>What changed this week</span></div>'
            f'<div class="demo-card"><strong>02 · Practice</strong><span>Notes, prompts and routines</span></div>'
            f'<div class="demo-card"><strong>03 · Studio</strong><span>People, process and tools</span></div>'
            f'<div class="demo-card"><strong>04 · Archive</strong><span>Everything from last season</span></div>'
        )
    elif variant == 'browse':
        cover = art_img(t, 'square', f'{brand} featured piece', seed=seed, css_class='phone-cover')
        content = (
            f'{cover}<p class="phone-title">{"Made for everyday" if not alt else "Saved for later"}</p>'
            f'<div class="app-row">{art_img(t, "square", f"{brand} product one", seed=seed + 1)}<div><strong>Everyday Tote</strong><p>$68</p></div></div>'
            f'<div class="app-row">{art_img(t, "square", f"{brand} product two", seed=seed + 2)}<div><strong>Studio Cap</strong><p>$34</p></div></div>'
            f'<div class="app-row">{art_img(t, "square", f"{brand} product three", seed=seed + 3)}<div><strong>Field Jacket</strong><p>$148</p></div></div>'
        )
    elif variant == 'gesture':
        content = (
            f'<p class="phone-title">{"Today" if not alt else "This week"}</p>'
            f'<div class="demo-card"><strong>Morning focus</strong><span>9:00 · 25 minutes</span></div>'
            f'<div class="demo-card"><strong>Studio review</strong><span>11:30 · 40 minutes</span></div>'
            f'<div class="demo-card"><strong>Long walk</strong><span>18:00 · No screen</span></div>'
            f'<p style="margin-top:auto;font-size:var(--fs-xs)">Swipe left to archive · swipe right to keep</p>'
        )
    elif variant == 'setup':
        content = (
            f'<p class="phone-title">{"What are you building?" if not alt else "Pick a starting pace"}</p>'
            f'<div class="choice on">A product launch</div><div class="choice">A portfolio</div>'
            f'<div class="choice">A studio site</div><div class="choice">A campaign</div>'
            f'<div class="steps" style="margin-top:auto"><span class="step-dot on"></span><span class="step-dot on"></span><span class="step-dot"></span><span class="step-dot"></span></div>'
        )
    else:
        cover = art_img(t, 'square', f'{brand} app preview', seed=seed, css_class='phone-cover')
        content = (
            f'{cover}<p class="phone-title">{"Good morning, Avery" if not alt else "This week"}</p>'
            f'<div class="demo-card"><strong>Three things today</strong><span>Focus, review and a walk</span></div>'
            f'<div class="demo-card"><strong>Weekly rhythm</strong><span>Four of five days on track</span></div>'
        )
    return f'<div class="phone"><div class="{screen_class}">{bar}{content}</div></div>'


def render_mobile(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    slug = item['slug']
    name = item['name'].lower()
    if 'music' in slug or 'now playing' in name:
        variant = 'music'
    elif 'wallet' in slug or 'fintech' in name:
        variant = 'wallet'
    elif 'habit' in slug or 'claymorphism' in name:
        variant = 'habit'
    elif 'sectioned-index' in slug or 'index page' in name:
        variant = 'index'
    elif 'card-grid' in slug or 'browse' in name:
        variant = 'browse'
    elif 'gesture' in slug or 'navigation' in name:
        variant = 'gesture'
    elif 'account-setup' in slug or 'setup flow' in name:
        variant = 'setup'
    else:
        variant = 'app'

    headlines = {
        'music': 'Music that feels like a room',
        'wallet': 'Your money, finally easy to read',
        'habit': 'Small habits, gently kept',
        'index': 'Everything in one calm stack',
        'browse': 'A quieter way to browse',
        'gesture': 'Swipe through the day',
        'setup': 'A first run that feels effortless',
        'app': f'{brand} fits into the way you already move',
    }
    if 'babybites' in slug:
        headlines[variant] = 'Gentle routines for growing families'
    if 'sectioned-index' in slug:
        headlines[variant] = 'A mobile index with room to breathe'
    if 'coverflow' in slug:
        headlines[variant] = 'Carousels that turn heads'
    if 'skeuomorphism' in slug:
        headlines[variant] = 'Now playing, warm and tactile'

    body = nav(
        t,
        brand,
        [('Inside', 'inside'), ('Features', 'features')],
        cta_label='Get the app',
        cta_href='#features',
    )
    body += (
        f'<section class="hero" id="hero" data-purl-section="hero"><div class="wrap hero-split">'
        f'<div><p class="eyebrow">Mobile app · {esc(fl["badge"])}</p><h1>{esc(headlines[variant])}</h1>'
        f'<p class="lede">{esc(brand)} brings {esc(fl["subject"])} into one calm screen, with {esc(fl["benefit"])} and a rhythm that respects your attention.</p>'
        f'<div class="actions"><a class="cta-main" href="#features">Download app</a><a class="link-quiet" href="#inside">See inside</a></div>'
        f'<div class="proof">{avatar_group(t, brand)}<span><strong>4.9/5</strong> from 6,200 reviews</span></div></div>'
        f'<div class="phone-row">{_phone(t, brand, variant, t["seed"])}{_phone(t, brand, variant, t["seed"] + 7, alt=True)}</div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="inside" data-purl-section="inside"><div class="wrap"><div class="work-grid">'
        f'<div>{section_head("Inside the app", f"Designed for {fl['audience']}", "Every screen starts with one clear job, then gets out of the way. The result feels fast, quiet and easy to return to.")}'
        f'<p>Thoughtful defaults, readable type and a palette that stays calm in bright light or late at night.</p>'
        f'<div class="spec-row"><span class="spec">Offline ready</span><span class="spec">One-tap capture</span><span class="spec">Accessible by default</span></div></div>'
        f'<div class="art-frame">{art_img(t, "ui", f"{brand} app interface preview")}</div>'
        f'</div></div></section>'
    )
    body += (
        f'<section class="section" id="features" data-purl-section="features"><div class="wrap">'
        f'{section_head("Features", "Small details that add up", "Built to make the daily habit feel lighter, not like another inbox.")}'
        f'{cards_grid([{"icon": "01", "title": "A calm home", "body": f"{brand} surfaces the one thing that matters now and keeps the rest one swipe away."}, {"icon": "02", "title": "Thoughtful defaults", "body": "Sensible starting points mean less setup and more time doing the thing you opened the app for."}, {"icon": "03", "title": "Made to last", "body": "Clear hierarchy, accessible contrast and motion that stays quiet when you need to focus."}])}'
        f'</div></section>'
    )
    body += stats_band(
        [
            ('4.9/5', 'App Store rating'),
            ('6.2k', 'Reviews'),
            ('120k', 'Monthly sessions'),
            ('0 ads', 'Ever'),
        ]
    )
    body += quote_block(
        f'{brand} is the first app in a long time that feels like it was designed by people who actually use it. It is calm, quick and genuinely useful.',
        'Rae Lin',
        'Product designer',
    )
    body += footer(
        t,
        brand,
        f'{brand} is a mobile app for {fl["audience"]} who want {fl["benefit"]}.',
        [('Inside', 'inside'), ('Features', 'features')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_onboarding(
    item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]
) -> str:
    slug = item['slug']
    name = item['name'].lower()
    success = 'success' in slug or 'celebration' in name
    technical = 'system-initialization' in slug or 'technical-system' in name
    setup = 'superdesign-setup' in slug or 'setup' in name
    multi = 'multi-step' in slug or 'multi step' in name

    body = nav(t, brand, [('How it works', 'how')], cta_label='Get started', cta_href='#steps')
    if success:
        modal = (
            f'<div class="modal-card"><div class="card-icon" aria-hidden="true">✓</div>'
            f'<h2>You’re in. Welcome to {esc(brand)}.</h2>'
            f'<p>Your workspace is ready with a clean canvas, shared library and one project waiting for its first note.</p>'
            f'<div class="table-row"><strong>Workspace</strong><span>Studio</span><span>Ready</span><span class="status-pill">Live</span></div>'
            f'<div class="table-row"><strong>Plan</strong><span>Studio trial</span><span>14 days</span><span class="status-pill">Active</span></div>'
            f'<div class="table-row"><strong>Team</strong><span>One seat</span><span>Invite later</span><span class="status-pill">Open</span></div>'
            f'<a class="cta-main" href="#how" style="width:100%;margin-top:14px">Open workspace</a></div>'
        )
        left = (
            f'<div><p class="eyebrow">Setup complete</p><h1>A strong start, without the busywork</h1>'
            f'<p class="lede">{esc(brand)} has everything in place. Take a breath, open the canvas and make the first mark when you are ready.</p>'
            f'<div class="spec-row"><span class="spec">Workspace ready</span><span class="spec">Library synced</span><span class="spec">No card needed</span></div>'
            f'<div class="art-frame hero-art">{art_img(t, "orb", f"{brand} success illustration")}</div></div>'
        )
        headline_how = 'What happens next'
        intro_how = 'A short path from first look to first project.'
    else:
        if technical:
            modal_title = 'Initialize your system'
            modal_copy = 'Connect the first source, choose a starting mode and watch the console confirm each step.'
            choices = ['Connect a data source', 'Start from a template']
            cta = 'Continue setup'
            left_headline = 'A serious setup for serious systems'
            left_lede = f'{brand} walks your team through the first run with clear checks, transparent status and no hidden defaults.'
            eyebrow = 'Technical onboarding'
        elif multi:
            modal_title = 'Start a new project'
            modal_copy = (
                'Pick the shape of the work, name it and move to the next step with momentum.'
            )
            choices = ['Product launch', 'Portfolio', 'Studio site', 'Campaign']
            cta = 'Continue'
            left_headline = 'A modular flow that keeps momentum'
            left_lede = f'{brand} breaks setup into small, clear steps, so every screen answers one question and points to the next.'
            eyebrow = 'Step by step'
        elif setup:
            modal_title = 'Set up your workspace'
            modal_copy = (
                'A single column, live preview and just enough feedback to keep you moving.'
            )
            choices = ['Design system', 'Landing page', 'Dashboard']
            cta = 'Continue'
            left_headline = 'A configuration wizard that shows its work'
            left_lede = f'{brand} keeps setup in one clear column with live feedback at every step.'
            eyebrow = 'Configuration'
        elif 'editorial' in slug:
            modal_title = 'Shape your first project'
            modal_copy = 'Start with a point of view, then let the structure follow.'
            choices = ['Brand system', 'Editorial site', 'Launch page']
            cta = 'Continue'
            left_headline = 'Onboarding with an editorial spine'
            left_lede = f'{brand} turns the first run into a short, considered story instead of a checklist.'
            eyebrow = 'First project'
        else:
            modal_title = f'Set up {brand}'
            modal_copy = 'A few quick choices and you are ready to make something real.'
            choices = ['Product launch', 'Portfolio', 'Campaign']
            cta = 'Continue'
            left_headline = 'A first run with real energy'
            left_lede = f'{brand} makes setup feel like the start of something, with bold choices and a clear next step.'
            eyebrow = 'Onboarding'

        choice_html = ''.join(
            f'<div class="choice{" on" if index == 0 else ""}">{esc(choice)}</div>'
            for index, choice in enumerate(choices)
        )
        modal = (
            f'<div class="modal-card">'
            f'<div class="steps"><span class="step-dot on"></span><span class="step-dot"></span><span class="step-dot"></span></div>'
            f'<h2>{esc(modal_title)}</h2><p>{esc(modal_copy)}</p>'
            f'<div class="choice-row">{choice_html}</div>'
            f'<form action="#how" method="post">'
            f'{field("ob-name", "Workspace name", placeholder="Northstar Studio", autocomplete="organization")}'
            f'{select_field("ob-role", "Your role", ["Founder", "Designer", "Developer", "Marketing"])}'
            f'<button class="cta-main" type="submit" style="width:100%">{esc(cta)}</button></form>'
            f'<p style="margin:14px 0 0;font-size:var(--fs-sm)"><a class="link-quiet" href="#how">Skip for now</a></p></div>'
        )
        left = (
            f'<div><p class="eyebrow">{esc(eyebrow)}</p><h1>{esc(left_headline)}</h1>'
            f'<p class="lede">{esc(left_lede)}</p>'
            f'<div class="spec-row"><span class="spec">Three short steps</span><span class="spec">Progress saved</span><span class="spec">Change later</span></div>'
            f'<div class="art-frame hero-art">{art_img(t, "ui" if not technical else "browser", f"{brand} onboarding preview")}</div></div>'
        )
        headline_how = 'How it works'
        intro_how = 'A short setup with a strong finish.'

    body += (
        f'<section class="hero" id="steps" data-purl-section="hero"><div class="wrap onboard-layout">'
        f'{left}{modal}'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="how" data-purl-section="how"><div class="wrap">'
        f'{section_head("How it works", headline_how, intro_how)}'
        f'{cards_grid([{"icon": "01", "title": "Pick a starting point", "body": "Choose the closest shape for the work. You can change any detail later without starting over."}, {"icon": "02", "title": "See it take shape", "body": "The workspace builds itself as you answer, with a live preview that keeps the next step obvious."}, {"icon": "03", "title": "Make the first mark", "body": "When setup ends, you land on a real canvas with a clear first action and no empty-state anxiety."}])}'
        f'</div></section>'
    )
    body += stats_band(
        [
            ('2 min', 'Average setup'),
            ('94%', 'Finish in one go'),
            ('0', 'Dead ends'),
            ('4.8/5', 'First-run rating'),
        ]
    )
    body += quote_block(
        f'{brand} turned setup from a chore into the first good moment with the product. We were making something real within two minutes.',
        'Jonas Reed',
        'Founder, Harbor Works',
    )
    body += footer(
        t,
        brand,
        f'{brand} makes the first run feel like part of the product, not paperwork.',
        [('How it works', 'how')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_email(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    slug = item['slug']
    name = item['name'].lower()
    receipt = 'receipt' in slug or 'receipt' in name
    invite = 'invite' in slug or 'invite' in name or 'premiere' in slug or 'club' in slug

    body = nav(t, brand, [], cta_label='')
    if receipt:
        label = 'Order confirmation · No. 4821'
        headline = 'Your order is on its way'
        copy = f'Thank you for choosing {brand}. We have packed your pieces with care and sent tracking details to your inbox.'
        cta = 'View receipt'
        banner_kind = 'product'
        extra = (
            '<div class="table-row"><strong>Everyday Tote</strong><span>1</span><span>$68.00</span><span>Shipped</span></div>'
            '<div class="table-row"><strong>Studio Cap</strong><span>1</span><span>$34.00</span><span>Shipped</span></div>'
            '<div class="table-row"><strong>Shipping</strong><span>—</span><span>$0.00</span><span>Free</span></div>'
            '<div class="table-row"><strong>Total</strong><span>2 items</span><span>$102.00</span><span class="status-pill">Paid</span></div>'
        )
    elif invite:
        label = 'You are invited · One night only'
        headline = 'A night of new work, in a room full of friends'
        copy = f'{brand} is opening the doors for a short evening of new pieces, quiet music and a first look before the public launch.'
        cta = 'Reserve your place'
        banner_kind = 'scene'
        extra = (
            '<div class="table-row"><strong>Date</strong><span>Friday, 24 July</span><span>19:00</span><span>Late</span></div>'
            '<div class="table-row"><strong>Place</strong><span>The Fold</span><span>Studio 4</span><span>Upstairs</span></div>'
            '<div class="table-row"><strong>Dress</strong><span>Something you like</span><span>No fuss</span><span>Bring a friend</span></div>'
        )
    else:
        label = 'Issue 014 · Monthly dispatch'
        headline = 'The quiet work behind a loud launch'
        copy = 'This month we look at the unglamorous decisions that make a launch feel effortless: the type scale, the empty states and the one sentence that keeps everyone aligned.'
        cta = 'Read the full story'
        banner_kind = 'editorial'
        extra = (
            '<div class="table-row"><strong>01</strong><span>Field notes</span><span>5 min</span><span>Read</span></div>'
            '<div class="table-row"><strong>02</strong><span>A quieter launch</span><span>7 min</span><span>Read</span></div>'
            '<div class="table-row"><strong>03</strong><span>Tools we kept</span><span>3 min</span><span>Read</span></div>'
        )

    body += (
        f'<section class="email-shell" data-purl-section="email"><div class="wrap">'
        f'<div class="email-card">'
        f'<div class="email-masthead"><h1>{esc(brand)}</h1><p>{esc(label)}</p></div>'
        f'<div class="email-body">'
        f'<h2>{esc(headline)}</h2>'
        f'<p>{esc(copy)}</p>'
        f'{art_img(t, banner_kind, f"{brand} email banner")}'
        f'<p>{"Every piece is wrapped in recycled paper and leaves the studio within two working days. If anything is not right, a real person will help you sort it." if receipt else ("Doors open at seven and the first look starts at eight. Space is limited, so reply early if you would like to bring someone." if invite else "We also share the small systems behind the work: the checklists, the type pairings and the moments we chose to leave out.")}</p>'
        f'{extra}'
        f'<p style="margin-top:18px"><a class="cta-main" href="#top">{esc(cta)}</a></p>'
        f'</div>'
        f'<div class="email-footer"><p>You are receiving this note because you joined the {esc(brand)} list.</p>'
        f'<p><a class="link-quiet" href="#top">Unsubscribe</a> · <a class="link-quiet" href="#top">Manage preferences</a></p></div>'
        f'</div></div></section>'
    )
    body += (
        f'<section class="section" id="more" data-purl-section="more"><div class="wrap">'
        f'{section_head("More from " + brand, "Recent dispatches", "A few notes worth keeping if you liked this one.")}'
        f'{cards_grid([{"icon": "01", "title": "A calmer launch", "body": "Why the best launch pages feel inevitable instead of loud, and how to edit toward that feeling."}, {"icon": "02", "title": "Type with a point of view", "body": "Choosing a display voice that carries personality without making body copy hard to read."}, {"icon": "03", "title": "The tools we kept", "body": "A short list of the small habits and tools that survived a busy season at the studio."}])}'
        f'</div></section>'
    )
    body += footer(
        t, brand, f'{brand} sends one considered dispatch each month.', [('Dispatches', 'more')]
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_chat(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    body = nav(t, brand, [('History', 'history')], cta_label='')
    body += (
        f'<section class="section" id="chat" data-purl-section="chat"><div class="wrap">'
        f'<div class="chat-layout">'
        f'<aside class="chat-side" id="history" data-purl-section="history">'
        f'<p class="foot-title">Conversations</p>'
        f'<a class="side-link on" href="#chat">Weekly planning</a>'
        f'<a class="side-link" href="#chat">Launch notes</a>'
        f'<a class="side-link" href="#chat">Studio review</a>'
        f'<a class="side-link" href="#chat">New conversation</a>'
        f'<div class="demo-card" style="margin-top:auto"><strong>Warm mode</strong><span>Short answers, plain language</span></div>'
        f'</aside>'
        f'<main class="chat-main" data-purl-section="main">'
        f'<header class="chat-head" data-purl-section="header">'
        f'<div><h1>{esc(brand)}</h1><p style="margin:0;font-size:var(--fs-sm)">A warm assistant for {esc(fl["subject"])}</p></div>'
        f'{art_img(t, "avatar", f"{brand} assistant portrait", css_class="dash-avatar")}'
        f'</header>'
        f'<h2 class="sr-only">Conversation</h2>'
        f'<section class="chat-body" data-purl-section="messages">'
        f'<div class="bubble">Morning. I pulled the three decisions from yesterday’s review and left the open questions at the top.{art_img(t, "editorial", f"{brand} shared note preview", css_class="chat-art")}</div>'
        f'<div class="bubble me">Turn those into a one-page brief for the studio, please.</div>'
        f'<div class="bubble">Done. The brief has context, the decision, an owner and the next step for each item. I kept it to one screen and marked the two things that still need a human call.</div>'
        f'<div class="bubble me">Perfect. Keep it warm.</div>'
        f'</section>'
        f'<form class="chat-form" action="#top" method="post">'
        f'<label class="sr-only" for="chat-message">Message {esc(brand)}</label>'
        f'<input class="input" id="chat-message" name="message" type="text" placeholder="Ask {esc(brand)} anything...">'
        f'<button class="cta-main" type="submit">Send message</button>'
        f'</form>'
        f'</main></div></div></section>'
    )
    body += footer(
        t,
        brand,
        f'{brand} is a warm assistant for {fl["audience"]}.',
        [('Conversations', 'history')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)
