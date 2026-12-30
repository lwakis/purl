"""Archetypes for landing, pricing, auth, forms, waitlists and settings."""

from __future__ import annotations

from typing import Any

from app.services.prompt_previews.gen_chrome import (
    avatar_group,
    cards_grid,
    faq_list,
    field,
    footer,
    hero_art,
    nav,
    page,
    pricing_grid,
    quote_block,
    section_head,
    select_field,
    stats_band,
    textarea_field,
    tier_card,
)
from app.services.prompt_previews.gen_core import art_img, esc


def _headline(item: dict[str, Any], brand: str, fl: dict[str, str], options: list[str]) -> str:
    seed = int(item.get('seed') or 0)
    return options[seed % len(options)]


def render_landing(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    slug = item['slug']
    if 'real-estate' in slug:
        headline = 'Find a home that fits the way you live'
        lede = f'{brand} pairs clear listings with calm, human tours so {fl["audience"]} can move with confidence.'
    elif 'local-small-business' in slug:
        headline = 'Your neighborhood favorite, now easy to book'
        lede = f'{brand} brings {fl["subject"]} online with a warm, simple page that turns a quick look into a visit.'
    elif 'chrome-extension' in slug:
        headline = f'{brand} turns any browser tab into a workspace'
        lede = 'A dense, technical landing page for a side panel that stays out of the way until you need it.'
    elif 'developer-tool' in slug:
        headline = 'Infrastructure that tells the truth'
        lede = f'{brand} gives {fl["audience"]} a reality-first toolkit with fewer dashboards, clearer logs and predictable releases.'
    elif 'comparison' in slug:
        headline = 'A clear comparison, set like a poster'
        lede = f'{brand} lays out the tradeoffs in bold type and plain numbers so {fl["audience"]} can decide in one read.'
    elif 'announcement' in slug:
        headline = f'A new chapter for {brand}'
        lede = f'{brand} introduces a faster way to work on {fl["subject"]}, with technical notes and a clear upgrade path.'
    elif 'ledgerline' in slug:
        headline = 'Finance that feels calm from the first screen'
        lede = f'{brand} brings {fl["subject"]} into one deep-teal workspace with a mint accent and numbers you can trust.'
    elif 'validar' in slug:
        headline = 'Forms that catch mistakes before they cost you'
        lede = f'{brand} validates every field inline, so {fl["audience"]} send clean data the first time.'
    else:
        headline = _headline(
            item,
            brand,
            fl,
            [
                f'{brand} turns {fl["subject"]} into a clear advantage',
                f'A sharper way to run {fl["subject"]}',
                f'{brand}: {fl["benefit"]}, built into every screen',
            ],
        )
        lede = f'{brand} gives {fl["audience"]} one calm place to handle {fl["subject"]} — with {fl["benefit"]} baked into every screen.'

    art_kind = (
        'browser'
        if 'chrome-extension' in slug
        else (
            'chart'
            if 'comparison' in slug
            else ('scene' if ('real-estate' in slug or 'local-small-business' in slug) else 'ui')
        )
    )
    body = nav(
        t,
        brand,
        [('Features', 'features'), ('Pricing', 'pricing'), ('FAQ', 'faq')],
        cta_label='Get started',
        cta_href='#pricing',
    )
    body += (
        f'<section class="hero" id="hero" data-purl-section="hero">'
        f'<div class="wrap hero-split">'
        f'<div>'
        f'<p class="eyebrow">{esc(fl["badge"])} · {esc(brand)}</p>'
        f'<h1>{esc(headline)}</h1>'
        f'<p class="lede">{esc(lede)}</p>'
        f'<div class="actions"><a class="cta-main" href="#pricing">Get started</a>'
        f'<a class="link-quiet" href="#features">Explore features</a></div>'
        f'<div class="proof">{avatar_group(t, brand)}<span><strong>4.9/5</strong> from 2,400+ teams</span></div>'
        f'</div>'
        f'<div class="hero-art">{hero_art(t, art_kind, f"{brand} interface preview")}</div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="features" data-purl-section="features">'
        f'<div class="wrap">'
        f'{section_head("Why " + brand, f"Built for {fl['benefit']}", f"Every detail is tuned for {fl['audience']}: fast to scan, easy to edit and ready for the real world.")}'
        f'{cards_grid([{"icon": "↗", "title": "Start in seconds", "body": f"Skip the blank page. {brand} turns a short brief into a structured start with sensible defaults."}, {"icon": "◈", "title": "Stay in control", "body": f"Every section is editable, responsive and ready to ship, so {fl['audience']} can move without breaking the system."}, {"icon": "✦", "title": "Built to last", "body": "A compact design language, clear type and accessible contrast keep the work coherent as it grows."}])}'
        f'</div></section>'
    )
    body += stats_band(
        [
            ('4.9/5', 'Average rating'),
            ('12k+', 'Teams onboarded'),
            ('38%', 'Faster first draft'),
            ('99.9%', 'Uptime'),
        ]
    )
    tiers = [
        {
            'name': 'Starter',
            'price': '$0',
            'note': '/month',
            'blurb': 'For a first project and a quick test drive.',
            'features': ['One workspace', 'Core components', 'Community support', 'Export to HTML'],
            'cta': 'Start free',
        },
        {
            'name': 'Studio',
            'price': '$29',
            'note': '/month',
            'blurb': 'For teams shipping a steady stream of work.',
            'badge': 'Most popular',
            'features': [
                'Unlimited projects',
                'Shared library',
                'Version history',
                'Priority support',
            ],
            'cta': 'Start free',
        },
        {
            'name': 'Scale',
            'price': '$79',
            'note': '/month',
            'blurb': 'For larger teams with a shared design system.',
            'features': ['Custom domain', 'Role permissions', 'Audit log', 'Dedicated onboarding'],
            'cta': 'Get started',
        },
    ]
    body += (
        f'<section class="section" id="pricing" data-purl-section="pricing">'
        f'<div class="wrap">'
        f'{section_head("Pricing", "Simple plans that grow with the work", "Start free, upgrade when the team is ready. No setup fees and no surprise renewals.")}'
        f'{pricing_grid(tiers, featured_index=1)}'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="faq" data-purl-section="faq">'
        f'<div class="wrap">'
        f'{section_head("FAQ", "A few useful answers", "Still deciding? These are the questions teams ask before their first project.")}'
        f'{faq_list([("Can I try it before paying?", "Yes. The Starter plan is free and includes one workspace, core components and HTML export."), ("How does the team plan work?", "Studio and Scale both include shared libraries, roles and version history, so everyone works from the same source."), ("Do I own the output?", "Every page you create is yours to edit, export and host wherever you like.")])}'
        f'</div></section>'
    )
    body += quote_block(
        f'We replaced three tools with {brand} and shipped our first release in a week. The team finally has one source of truth.',
        'Maya Chen',
        'Head of Product, Northstar',
    )
    body += footer(
        t,
        brand,
        f'{brand} helps {fl["audience"]} turn {fl["subject"]} into work they are proud to share.',
        [('Features', 'features'), ('Pricing', 'pricing'), ('FAQ', 'faq')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_pricing(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    slug = item['slug']
    name = item['name'].lower()
    variant = 'standard'
    if 'paywall' in slug or 'paywall' in name:
        variant = 'paywall'
    elif 'calculator' in slug or 'calculator' in name:
        variant = 'calculator'
    elif 'single-plan' in slug or 'single plan' in name:
        variant = 'single'
    elif 'two-path' in slug or 'two path' in name:
        variant = 'two'
    elif '4-tier' in slug or '4 tier' in name:
        variant = 'four'

    links = [('Plans', 'plans'), ('Compare', 'compare'), ('FAQ', 'faq')]
    body = nav(t, brand, links, cta_label='Start free', cta_href='#plans')
    headline = 'Simple pricing for ' + fl['subject']
    if variant == 'paywall':
        headline = f'Unlock the full {brand} experience'
    elif variant == 'calculator':
        headline = 'Pricing that scales with the work'
    elif variant == 'single':
        headline = 'One plan. Everything included.'
    elif variant == 'two':
        headline = 'Two clear paths. No hidden math.'
    elif variant == 'four':
        headline = 'Four plans, one transparent ladder'
    lede = f'Choose the plan that matches how {fl["audience"]} work today, then move up when the team grows. Every tier includes the core library and a 14-day trial.'

    if variant == 'paywall':
        plan = {
            'name': 'Champagne Circle',
            'price': '$9',
            'note': '/month',
            'blurb': 'A premium pass to every template, theme and future drop.',
            'badge': 'Premium access',
            'features': [
                'Every template and theme',
                'Unlimited exports',
                'Early access to new drops',
                'Priority support',
                'Cancel anytime',
            ],
            'billing': 'Billed monthly · cancel in two taps',
            'cta': 'Start free trial',
        }
        body += (
            f'<section class="hero" id="plans" data-purl-section="hero">'
            f'<div class="wrap hero-split">'
            f'<div><p class="eyebrow">Premium</p><h1>{esc(headline)}</h1>'
            f'<h2 class="sr-only">Membership plan</h2>'
            f'<p class="lede">{esc(lede)}</p>'
            f'<div class="actions"><a class="link-quiet" href="#compare">See what is included</a></div>'
            f'<div class="proof"><span><strong>4.8/5</strong> from 1,900+ members</span></div></div>'
            f'<div>{tier_card(plan, featured=True)}</div>'
            f'</div></section>'
        )
    elif variant == 'calculator':
        body += (
            f'<section class="hero" id="hero" data-purl-section="hero">'
            f'<div class="wrap hero-split">'
            f'<div><p class="eyebrow">Pricing</p><h1>{esc(headline)}</h1>'
            f'<p class="lede">{esc(lede)}</p>'
            f'<div class="actions"><a class="cta-main" href="#plans">See the plans</a></div>'
            f'<div class="proof"><span><strong>No seat minimums</strong> · switch plans any month</span></div></div>'
            f'<div class="auth-card">'
            f'<h2>Estimate your month</h2><p>Move the two inputs to see a realistic starting point.</p>'
            f'<form action="#plans" method="post">'
            f'{field("calc-seats", "Team seats", placeholder="6", input_type="number")}'
            f'{select_field("calc-usage", "Monthly usage", ["Light · 10k runs", "Steady · 50k runs", "Heavy · 200k runs"])}'
            f'<div class="price">$48<small>/month</small></div>'
            f'<p class="bill-note">Estimated from 6 seats on the Studio plan.</p>'
            f'<button class="cta-main" type="submit">Calculate estimate</button>'
            f'</form></div>'
            f'</div></section>'
        )
    else:
        body += (
            f'<section class="hero" id="hero" data-purl-section="hero">'
            f'<div class="wrap hero-center">'
            f'<p class="eyebrow">Pricing</p><h1>{esc(headline)}</h1>'
            f'<p class="lede">{esc(lede)}</p>'
            f'<div class="actions"><a class="link-quiet" href="#plans">Compare plans</a></div>'
            f'<div class="proof"><span><strong>14-day trial</strong> · no credit card required</span></div>'
            f'</div></section>'
        )

    tiers = [
        {
            'name': 'Starter',
            'price': '$0',
            'note': '/month',
            'blurb': 'For trying the workflow on one project.',
            'features': ['One workspace', 'Core library', 'Community support', 'HTML export'],
            'cta': 'Start free',
        },
        {
            'name': 'Studio',
            'price': '$29',
            'note': '/month',
            'blurb': 'For teams shipping work every week.',
            'badge': 'Most popular',
            'features': [
                'Unlimited projects',
                'Shared library',
                'Version history',
                'Priority support',
            ],
            'cta': 'Get started',
        },
        {
            'name': 'Scale',
            'price': '$79',
            'note': '/month',
            'blurb': 'For larger teams with shared standards.',
            'features': [
                'Custom domain',
                'Roles and permissions',
                'Audit log',
                'Dedicated onboarding',
            ],
            'cta': 'Get started',
        },
    ]
    if variant == 'four':
        tiers = [
            {
                'name': 'Free',
                'price': '$0',
                'note': '/month',
                'blurb': 'For a first look.',
                'features': ['One project', 'Core components', 'Community help'],
                'cta': 'Start free',
            },
            {
                'name': 'Team',
                'price': '$24',
                'note': '/month',
                'blurb': 'For small teams.',
                'features': ['Five projects', 'Shared library', 'Email support'],
                'cta': 'Start free',
            },
            {
                'name': 'Studio',
                'price': '$59',
                'note': '/month',
                'blurb': 'For growing studios.',
                'badge': 'Most popular',
                'features': ['Unlimited projects', 'Roles', 'Version history', 'Priority support'],
                'cta': 'Get started',
            },
            {
                'name': 'Scale',
                'price': '$119',
                'note': '/month',
                'blurb': 'For larger organizations.',
                'features': ['SSO', 'Audit log', 'Custom domain', 'Dedicated onboarding'],
                'cta': 'Get started',
            },
        ]
    elif variant == 'two':
        tiers = [
            {
                'name': 'Self-serve',
                'price': '$29',
                'note': '/month',
                'blurb': 'For designers who want to move fast on their own.',
                'features': [
                    'Unlimited projects',
                    'Full template library',
                    'Version history',
                    'Email support',
                ],
                'cta': 'Start free',
            },
            {
                'name': 'Studio',
                'price': '$79',
                'note': '/month',
                'blurb': 'For teams who want shared systems and review.',
                'badge': 'Best for teams',
                'features': [
                    'Shared workspace',
                    'Roles and permissions',
                    'Review notes',
                    'Priority support',
                ],
                'cta': 'Get started',
            },
        ]
    elif variant == 'single':
        tiers = [
            {
                'name': 'Studio',
                'price': '$29',
                'note': '/month',
                'blurb': 'One plan with every template, theme and export.',
                'badge': 'Everything included',
                'features': [
                    'Every template and component',
                    'Unlimited projects',
                    'Shared workspace',
                    'Version history',
                    'Priority support',
                    'Cancel anytime',
                ],
                'cta': 'Start free',
            },
        ]
    if variant in ('standard', 'four', 'two', 'single'):
        grid = (
            pricing_grid(tiers, featured_index=(2 if variant == 'four' else 1))
            if len(tiers) > 1
            else f'<div class="single-plan">{tier_card(tiers[0], featured=True)}</div>'
        )
        body += (
            f'<section class="section" id="plans" data-purl-section="pricing">'
            f'<div class="wrap">'
            f'{section_head("Plans", "Pick a lane and start building", "Every plan includes the full component library, responsive defaults and accessible color tokens.")}'
            f'{grid}'
            f'</div></section>'
        )
    elif variant == 'calculator':
        body += (
            f'<section class="section" id="plans" data-purl-section="pricing">'
            f'<div class="wrap">'
            f'{section_head("Plans", "A plan for every stage", "Switch at any time. Usage is billed monthly and you only pay for what the team actually runs.")}'
            f'{pricing_grid(tiers, featured_index=1)}'
            f'</div></section>'
        )
    body += (
        f'<section class="section" id="compare" data-purl-section="compare">'
        f'<div class="wrap"><div class="work-grid">'
        f'<div>{section_head("Compare", "The details, without the fine print", "Every plan is built on the same foundation: fast pages, clear type and a library that stays in sync.")}'
        f'<p>Start with the free tier, move to Studio when the team needs shared history, and choose Scale when governance and onboarding matter.</p>'
        f'<div class="code-chips"><span class="code-chip">14-day trial</span><span class="code-chip">No setup fee</span><span class="code-chip">Cancel anytime</span><span class="code-chip">HTML export</span></div></div>'
        f'<div class="art-frame">{art_img(t, "chart" if variant != "paywall" else "orb", f"{brand} plan comparison visual")}</div>'
        f'</div></div></section>'
    )
    body += (
        f'<section class="section" id="faq" data-purl-section="faq">'
        f'<div class="wrap">'
        f'{section_head("FAQ", "Questions before you choose", "Short answers to the things teams usually ask about billing and access.")}'
        f'{faq_list([("Can I change plans later?", "Yes. Upgrades apply immediately and downgrades take effect at the next billing date."), ("Is there a free trial?", "Every paid plan includes a 14-day trial with the full library and no card required to begin."), ("Do you offer team billing?", "Studio and Scale can be billed once per workspace with a single invoice.")])}'
        f'</div></section>'
    )
    body += footer(
        t,
        brand,
        f'Transparent pricing from {brand}, built to keep {fl["audience"]} moving.',
        [('Plans', 'plans'), ('Compare', 'compare'), ('FAQ', 'faq')],
    )
    return page(t, f'{brand} — Pricing', item['description'], body)


def render_auth(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    slug = item['slug']
    name = item['name'].lower()
    variant = 'split'
    if 'otp' in slug or '2fa' in slug or 'verify' in slug or 'verification' in name:
        variant = 'otp'
    elif 'centered' in slug or 'centered' in name:
        variant = 'centered'
    signup = any(
        word in (slug + ' ' + name)
        for word in ['sign up', 'sign-up', 'create', 'account', 'onboarding', 'step one']
    )
    action_label = 'Create account' if signup else 'Sign in'
    body = nav(t, brand, [('Why ' + brand, 'why')], cta_label='', announce='')
    art_kind = 'orb' if variant != 'split' else 'ui'
    why_cards = cards_grid(
        [
            {
                'icon': '↗',
                'title': 'A calm first minute',
                'body': f'{brand} keeps the first screen focused on one clear action, so new teammates are not hunting for the next step.',
            },
            {
                'icon': '◈',
                'title': 'Security without friction',
                'body': 'Clear labels, sensible defaults and a short path to recovery keep account access safe and predictable.',
            },
            {
                'icon': '✦',
                'title': 'Ready for the whole team',
                'body': 'Invite collaborators later without changing the flow or re-entering the details you already shared.',
            },
        ]
    )
    why_section = (
        f'<section class="section" id="why" data-purl-section="why"><div class="wrap">'
        f'<div class="work-grid"><div>{section_head("Why " + brand, "A calmer way to get started", "Every step is written to be understood at a glance, with the right amount of reassurance and none of the noise.")}'
        f'<p>One short form, a clear next step and a workspace that is ready the moment you arrive.</p>'
        f'<div class="spec-row"><span class="spec">Single sign-on ready</span><span class="spec">Accessible labels</span><span class="spec">Recovery built in</span></div></div>'
        f'<div class="art-frame">{art_img(t, art_kind, f"{brand} sign-in preview")}</div></div>'
        f'<div style="margin-top:24px">{why_cards}</div>'
        f'</div></section>'
    )

    if variant == 'otp':
        body += (
            f'<section class="section" data-purl-section="hero"><div class="wrap auth-layout">'
            f'<div><p class="eyebrow">Two-step verification</p><h1>Verify it’s you</h1>'
            f'<p class="lede">Enter the six-digit code sent to your inbox to finish signing in to {esc(brand)}. The code expires after ten minutes.</p>'
            f'<div class="art-frame hero-art">{art_img(t, "orb", f"{brand} security illustration")}</div></div>'
            f'<div class="auth-card"><h2>Enter your code</h2><p>We sent a code to your account email. Check the latest message if an older one is still open.</p>'
            f'<form action="#top" method="post">'
            f'{field("otp-code", "Six-digit verification code", placeholder="000000", autocomplete="one-time-code")}'
            f'<button class="cta-main" type="submit">Verify and continue</button></form>'
            f'<p style="margin:16px 0 0"><a class="link-quiet" href="#top">Send a new code</a></p></div>'
            f'</div></section>'
        )
    elif variant == 'centered':
        body += (
            f'<section class="section" data-purl-section="hero"><div class="wrap">'
            f'<div class="auth-card narrow">'
            f'<p class="eyebrow">{esc(fl["badge"])}</p>'
            f'<h1>{"Create your " + esc(brand) + " account" if signup else "Welcome back to " + esc(brand)}</h1>'
            f'<p>{"Start with one clear form and a workspace that is ready as soon as you arrive." if signup else "Sign in to pick up where you left off. Your projects are exactly where you left them."}</p>'
            f'<div class="socials"><a class="social" href="#top">Continue with Google</a><a class="social" href="#top">Continue with GitHub</a></div>'
            f'<p class="divider">or use email</p>'
            f'<form action="#top" method="post">'
            + (
                field('auth-name', 'Full name', placeholder='Avery Lane', autocomplete='name')
                if signup
                else ''
            )
            + field(
                'auth-email',
                'Work email',
                input_type='email',
                placeholder='you@studio.com',
                autocomplete='email',
            )
            + field(
                'auth-password',
                'Password',
                input_type='password',
                placeholder='At least 8 characters',
                autocomplete='new-password' if signup else 'current-password',
            )
            + f'<button class="cta-main" type="submit">{esc(action_label)}</button></form>'
            f'<p style="margin:16px 0 0;font-size:var(--fs-sm)">{"Already have an account? " if signup else "New to " + esc(brand) + "? "}<a class="link-quiet" href="#top">{"Sign in" if signup else "Create an account"}</a></p>'
            f'</div></div></section>'
        )
    else:
        body += (
            f'<section class="section" data-purl-section="hero"><div class="wrap auth-layout">'
            f'<div><p class="eyebrow">{esc(fl["badge"])}</p>'
            f'<h1>{"Design at the speed of thought" if "speed-of-thought" in slug else ("Create your " + esc(brand) + " account" if signup else "Welcome back to " + esc(brand))}</h1>'
            f'<p class="lede">{esc(fl["badge"])} for {esc(fl["audience"])}: {esc(brand)} gives you a clear place to work on {esc(fl["subject"])} with {esc(fl["benefit"])} from the first screen.</p>'
            f'<div class="spec-row"><span class="spec">Free 14-day trial</span><span class="spec">No card needed</span><span class="spec">Cancel anytime</span></div>'
            f'<div class="art-frame hero-art">{art_img(t, "ui", f"{brand} workspace preview")}</div></div>'
            f'<div class="auth-card"><h2>{"Create your account" if signup else "Sign in to your workspace"}</h2>'
            f'<p>{"A few details and you are in." if signup else "Use your work email to continue."}</p>'
            f'<div class="socials"><a class="social" href="#top">Continue with Google</a><a class="social" href="#top">Continue with GitHub</a></div>'
            f'<p class="divider">or use email</p>'
            f'<form action="#top" method="post">'
            + (
                field('auth-name', 'Full name', placeholder='Avery Lane', autocomplete='name')
                if signup
                else ''
            )
            + field(
                'auth-email',
                'Work email',
                input_type='email',
                placeholder='you@studio.com',
                autocomplete='email',
            )
            + field(
                'auth-password',
                'Password',
                input_type='password',
                placeholder='At least 8 characters',
                autocomplete='new-password' if signup else 'current-password',
            )
            + f'<button class="cta-main" type="submit">{esc(action_label)}</button></form>'
            f'<p style="margin:16px 0 0;font-size:var(--fs-sm)">{"Already have an account? " if signup else "New to " + esc(brand) + "? "}<a class="link-quiet" href="#top">{"Sign in" if signup else "Create an account"}</a></p>'
            f'</div></div></section>'
        )
    body += why_section
    body += footer(
        t,
        brand,
        f'{brand} makes {fl["subject"]} feel simple from the first click.',
        [('Why ' + brand, 'why')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_mega_footer(
    item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]
) -> str:
    slug = item['slug']
    body = nav(
        t,
        brand,
        [('Studio', 'studio'), ('Dispatch', 'dispatch')],
        cta_label='Start a project',
        cta_href='#dispatch',
    )
    body += (
        f'<section class="hero" id="studio" data-purl-section="hero"><div class="wrap hero-split">'
        f'<div><p class="eyebrow">Studio · {esc(brand)}</p>'
        f'<h1>{esc(brand)} makes the last screen as memorable as the first</h1>'
        f'<p class="lede">A bold closing statement for a studio that cares about every pixel, every word and the handoff to the next idea.</p>'
        f'<div class="actions"><a class="cta-main" href="#dispatch">Start a project</a><a class="link-quiet" href="#studio">See the studio</a></div>'
        f'<div class="proof"><span><strong>Open for Q3</strong> · two project slots</span></div></div>'
        f'<div class="art-frame">{art_img(t, "scene" if "sunset" in slug or "cream" in slug else "editorial", f"{brand} studio artwork")}</div>'
        f'</div></section>'
    )
    brand_upper = brand.upper()
    body += (
        f'<footer class="mega-footer" data-purl-section="footer"><div class="wrap">'
        f'<h2 class="sr-only">Explore {esc(brand)}</h2>'
        f'<p class="mega-word" aria-hidden="true">{esc(brand_upper)}</p>'
        f'<div class="mega-marquee"><span>Strategy</span><span>Identity</span><span>Digital</span><span>Motion</span><span>Editorial</span></div>'
        f'<div class="mega-cols">'
        f'<div><p class="foot-title">Studio</p><p>{esc(brand)} is an independent studio for teams who want work with a point of view that lasts longer than a trend.</p></div>'
        f'<div><p class="foot-title">Explore</p><div class="foot-links"><a href="#studio">Studio</a><a href="#dispatch">Dispatch</a><a href="#top">Selected work</a><a href="#top">Journal</a></div></div>'
        f'<div><p class="foot-title">Elsewhere</p><div class="foot-links"><a href="#top">Instagram</a><a href="#top">Are.na</a><a href="#top">LinkedIn</a></div></div>'
        f'<div class="news-card" id="dispatch"><h2>Join the dispatch</h2><p>One short note each month with new work, studio notes and open roles.</p>'
        f'<form class="inline-form" action="#top" method="post" style="max-width:none">'
        f'<label class="sr-only" for="mega-email">Email address</label>'
        f'<input id="mega-email" name="email" type="email" placeholder="you@studio.com" autocomplete="email">'
        f'<button class="cta-main" type="submit">Subscribe</button></form></div>'
        f'</div>'
        f'<div class="legal-bar"><span>© 2026 {esc(brand)}. All rights reserved.</span><span>Made with care in the open.</span></div>'
        f'</div></footer>'
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_form(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    slug = item['slug']
    if 'footer' in slug or 'footer' in item['name'].lower():
        return render_mega_footer(item, t, brand, fl)
    if 'spoken-into-being' in slug:
        body = nav(
            t,
            brand,
            [('Studio', 'studio'), ('Brief', 'brief')],
            cta_label='Start a conversation',
            cta_href='#brief',
        )
        body += (
            f'<section class="hero" id="studio" data-purl-section="hero"><div class="wrap hero-center">'
            f'<p class="eyebrow">Atelier · By correspondence</p>'
            f'<h1>Design, spoken into being.</h1>'
            f'<p class="lede">{esc(brand)} turns a careful conversation into a considered identity, built slowly and made to last.</p>'
            f'<div class="actions"><a class="cta-main" href="#brief">Start a conversation</a></div>'
            f'<div class="art-frame hero-art">{art_img(t, "editorial", f"{brand} editorial artwork")}</div>'
            f'</div></section>'
        )
        body += (
            f'<section class="section" id="brief" data-purl-section="brief"><div class="wrap">'
            f'<div class="work-grid"><div>{section_head("The brief", "Tell us what you are imagining", "A few sentences are enough. We read every note ourselves and reply within two working days.")}'
            f'<p>Share the shape of the work, the people it serves and the feeling you want to leave behind. No decks required.</p>'
            f'<div class="spec-row"><span class="spec">Replies in two days</span><span class="spec">Two projects per quarter</span><span class="spec">By correspondence</span></div></div>'
            f'<div class="auth-card"><h2>Send a note</h2>'
            f'<form action="#top" method="post">'
            f'{field("brief-name", "Your name", placeholder="Avery Lane", autocomplete="name")}'
            f'{field("brief-email", "Email", input_type="email", placeholder="you@studio.com", autocomplete="email")}'
            f'{textarea_field("brief-note", "What are you making?", "A new identity, a site, a launch...")}'
            f'<button class="cta-main" type="submit">Send a note</button></form></div></div></div></section>'
        )
        body += (
            f'<section class="section" data-purl-section="process"><div class="wrap">'
            f'{section_head("Process", "A studio rhythm, not a conveyor belt", "Three deliberate stages that keep the work honest and the collaboration calm.")}'
            f'{cards_grid([{"icon": "01", "title": "Listen", "body": "We read the brief closely, ask a handful of useful questions and agree on the feeling before the form."}, {"icon": "02", "title": "Shape", "body": "Type, color and motion are explored together until the system feels inevitable rather than decorated."}, {"icon": "03", "title": "Hand over", "body": "You receive clear files, a short guide and a walkthrough so the work keeps its voice after launch."}])}'
            f'</div></section>'
        )
        body += footer(
            t,
            brand,
            f'{brand} is a by-correspondence studio for identities with a long life.',
            [('Studio', 'studio'), ('Brief', 'brief')],
        )
        return page(t, f'{brand} — {item["name"]}', item['description'], body)

    headline = f'Tell {brand} what you are making'
    if 'brutalist' in slug:
        headline = 'No small talk. Just the brief.'
    elif 'loop' in slug:
        headline = 'Say hello — we don’t bite'
    lede = f'A short, direct form for {fl["audience"]}. Share the essentials and {brand} will reply with a clear next step.'
    body = nav(
        t,
        brand,
        [('Brief', 'brief'), ('Process', 'process'), ('FAQ', 'faq')],
        cta_label='Send a brief',
        cta_href='#brief',
    )
    body += (
        f'<section class="hero" id="brief" data-purl-section="hero"><div class="wrap hero-split">'
        f'<div><p class="eyebrow">{esc(fl["badge"])}</p><h1>{esc(headline)}</h1>'
        f'<p class="lede">{esc(lede)}</p>'
        f'<div class="spec-row"><span class="spec">Reply in two working days</span><span class="spec">No decks required</span><span class="spec">One clear next step</span></div>'
        f'<div class="art-frame hero-art">{art_img(t, "scene" if "loop" in slug else "editorial", f"{brand} studio illustration")}</div></div>'
        f'<div class="auth-card"><h2>Send the brief</h2><p>Everything goes to a small team that reads carefully.</p>'
        f'<form action="#top" method="post">'
        f'{field("brief-name", "Your name", placeholder="Avery Lane", autocomplete="name")}'
        f'{field("brief-email", "Email", input_type="email", placeholder="you@studio.com", autocomplete="email")}'
        f'{field("brief-studio", "Studio or team", placeholder="Northstar Studio", autocomplete="organization")}'
        f'{select_field("brief-type", "What do you need?", ["A new identity", "A website", "A launch campaign", "Something else"])}'
        f'{textarea_field("brief-note", "The short version", "What are you making, and when does it need to exist?")}'
        f'<button class="cta-main" type="submit">Send the brief</button></form></div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="process" data-purl-section="process"><div class="wrap">'
        f'{section_head("Process", "What happens after you press send", "A simple rhythm that respects your time and keeps the work moving.")}'
        f'{cards_grid([{"icon": "01", "title": "A real reply", "body": "A person reads the brief, checks fit and writes back with a clear yes, no or a better question."}, {"icon": "02", "title": "A short call", "body": "If it feels right, we book twenty minutes to agree on scope, timing and the shape of the collaboration."}, {"icon": "03", "title": "A first sketch", "body": "You see a first direction quickly, then we refine it together without dragging the process out."}])}'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="faq" data-purl-section="faq"><div class="wrap">'
        f'{section_head("FAQ", "A few things to know", "Short answers before you send the note.")}'
        f'{faq_list([("How fast do you reply?", "Every brief gets a reply within two working days, usually sooner."), ("Do you work with small teams?", "Yes. Many projects start with a founder and one designer and grow from there."), ("What if we are not sure yet?", "Send what you have. A useful first note can be three sentences long.")])}'
        f'</div></section>'
    )
    body += footer(
        t,
        brand,
        f'{brand} turns a clear brief into work with a point of view.',
        [('Brief', 'brief'), ('Process', 'process'), ('FAQ', 'faq')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_waitlist(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    slug = item['slug']
    countdown = 'countdown' in slug
    headline = _headline(
        item,
        brand,
        fl,
        [
            f'Be first inside {brand}',
            f'{brand} opens soon. Get the first key.',
            f'Early access to {fl["subject"]}, before the doors open.',
        ],
    )
    if 'gen-z' in slug:
        headline = 'The group chat is opening early.'
    elif 'momentum' in slug:
        headline = 'Ship your launch before the idea cools.'
    elif 'forge' in slug:
        headline = 'Forge your launch while the embers are hot.'
    elif 'architectural' in slug:
        headline = 'A waitlist set on a strict grid.'
    lede = f'{brand} is building a calmer way to handle {fl["subject"]} for {fl["audience"]}. Leave your email and we will save your place in line.'
    body = nav(
        t,
        brand,
        [('Perks', 'perks'), ('Manifesto', 'manifesto')],
        cta_label='Join waitlist',
        cta_href='#join',
    )
    body += (
        f'<section class="hero" id="join" data-purl-section="hero"><div class="wrap hero-center">'
        f'<p class="eyebrow">{esc(fl["badge"])} · {esc(brand)}</p>'
        f'<h1>{esc(headline)}</h1>'
        f'<p class="lede">{esc(lede)}</p>'
        f'<form class="inline-form" action="#top" method="post">'
        f'<label class="sr-only" for="wl-email">Email address</label>'
        f'<input id="wl-email" name="email" type="email" placeholder="you@studio.com" autocomplete="email">'
        f'<button class="cta-main" type="submit">Join waitlist</button></form>'
        f'<div class="proof" style="justify-content:center;margin-top:18px">{avatar_group(t, brand)}<span><strong>2,140 people</strong> already in line</span></div>'
        + (
            '<div class="stats" style="margin-top:30px">'
            '<div class="stat"><strong>14</strong><span>Days</span></div>'
            '<div class="stat"><strong>08</strong><span>Hours</span></div>'
            '<div class="stat"><strong>32</strong><span>Minutes</span></div>'
            '<div class="stat"><strong>11</strong><span>Seconds</span></div></div>'
            if countdown
            else ''
        )
        + f'<div class="art-frame hero-art">{art_img(t, "scene" if t["playful"] else "orb", f"{brand} early access preview")}</div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="perks" data-purl-section="perks"><div class="wrap">'
        f'{section_head("Perks", "What early access unlocks", "A head start for the people who raise their hand first.")}'
        f'{cards_grid([{"icon": "01", "title": "First invite", "body": "Your key arrives before the public launch, with a short guided tour of the core workflow."}, {"icon": "02", "title": "Shape the product", "body": "Early members get a direct line to the team and a vote on the next set of features."}, {"icon": "03", "title": "Founding price", "body": "Lock in the launch plan for as long as you stay, with no surprise increases later."}])}'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="manifesto" data-purl-section="manifesto"><div class="wrap"><div class="work-grid">'
        f'<div>{section_head("Manifesto", f"Built for {fl['audience']} who want {fl['benefit']}", "We are starting with one promise: fewer screens, clearer decisions and a tool that respects the work.")}'
        f'<p>{esc(brand)} is being built in the open with a small group of early testers. Every release is shaped by the people who actually use it.</p>'
        f'<div class="spec-row"><span class="spec">Built in the open</span><span class="spec">Weekly notes</span><span class="spec">No spam, ever</span></div></div>'
        f'<div class="art-frame">{art_img(t, "editorial" if t["editorial"] else "ui", f"{brand} product preview")}</div>'
        f'</div></div></section>'
    )
    body += quote_block(
        f'{brand} feels like it was designed around the way our week actually works. We joined the waitlist on a whim and stayed for the calm.',
        'Jonas Reed',
        'Founder, Fieldnote',
    )
    body += footer(
        t,
        brand,
        f'{brand} is opening early access for {fl["audience"]}.',
        [('Perks', 'perks'), ('Manifesto', 'manifesto')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_settings(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    body = nav(
        t, brand, [('Workspace', 'workspace')], cta_label='Invite teammate', cta_href='#members'
    )
    body += (
        f'<div class="dash">'
        f'<aside class="dash-side" data-purl-section="sidebar">'
        f'<a class="brand" href="#top"><span class="brand-mark" aria-hidden="true">{brand[:2].upper()}</span>{esc(brand)}</a>'
        f'<a class="side-link on" href="#workspace">Workspace</a>'
        f'<a class="side-link" href="#settings">Notifications</a>'
        f'<a class="side-link" href="#members">Team access</a>'
        f'<a class="side-link" href="#top">Billing</a>'
        f'</aside>'
        f'<main class="dash-main" data-purl-section="main">'
        f'<header class="dash-top" data-purl-section="header"><div><p class="eyebrow">Workspace</p><h1>Workspace settings</h1>'
        f'<p>Keep the essentials tidy so everyone on the team starts from the same place.</p></div>'
        f'{art_img(t, "avatar", f"{brand} workspace owner portrait", css_class="dash-avatar")}'
        f'</header>'
        f'<h2 class="sr-only">Settings panels</h2>'
        f'<section class="panel" id="workspace" data-purl-section="workspace" style="margin-bottom:14px">'
        f'<h3>Workspace profile</h3>'
        f'<form action="#top" method="post">'
        f'<div class="form-row">'
        f'{field("ws-name", "Workspace name", placeholder="Northstar Studio", autocomplete="organization")}'
        f'{field("ws-email", "Billing email", input_type="email", placeholder="team@northstar.studio", autocomplete="email")}'
        f'</div>'
        f'<div class="form-row">'
        f'{field("ws-slug", "Workspace URL", placeholder="northstar")}'
        f'{select_field("ws-timezone", "Time zone", ["Europe / Moscow", "Europe / London", "America / New York", "Asia / Tokyo"])}'
        f'</div>'
        f'{field("ws-name-pref", "Display name", placeholder="Northstar", autocomplete="name")}'
        f'<button class="cta-main" type="submit">Save changes</button>'
        f'</form></section>'
        f'<section class="panel" id="settings" data-purl-section="notifications" style="margin-bottom:14px">'
        f'<h3>Notifications</h3>'
        f'<div class="comp-grid">'
        f'<div class="demo-stage"><h3>Weekly digest</h3><p>One summary each Monday with what changed across the workspace.</p><span class="demo-toggle" aria-hidden="true"><i></i></span></div>'
        f'<div class="demo-stage"><h3>Review mentions</h3><p>A short note whenever someone tags you on a comment or a handoff.</p><span class="demo-toggle" aria-hidden="true"><i></i></span></div>'
        f'</div></section>'
        f'<section class="panel" id="members" data-purl-section="members">'
        f'<h3>Team access</h3>'
        f'<div class="table-row"><strong>Avery Lane</strong><span>Owner</span><span>Editor</span><span class="status-pill">Active</span></div>'
        f'<div class="table-row"><strong>Mina Park</strong><span>Designer</span><span>Editor</span><span class="status-pill">Active</span></div>'
        f'<div class="table-row"><strong>Jonas Reed</strong><span>Developer</span><span>Viewer</span><span class="status-pill">Invited</span></div>'
        f'</section>'
        f'</main></div>'
    )
    return page(t, f'{brand} — Workspace settings', item['description'], body)
