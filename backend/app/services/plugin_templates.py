"""Rich starter templates contributed by built-in plugins.

These pages reuse the shared template kit so every plugin template ships with
the same accessibility, responsiveness and design quality as the core
templates, including inline SVG artwork and labelled forms.
"""

from __future__ import annotations

from app.services.template_kit import (
    PALETTES,
    art_abstract,
    art_avatar,
    art_calendar,
    art_casestudy,
    art_coffee,
    art_docs,
    art_faq,
    art_guide,
    art_map,
    art_product,
    art_storefront,
    art_ui,
    art_waitlist,
    art_webinar,
    base_css,
    document,
    img,
)
from app.services.template_pages import _footer, _header

_PLUGIN_CSS = """
.contact-layout, .docs-layout { display: grid; gap: 32px; grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr); align-items: start; }
.docs-layout { grid-template-columns: 220px minmax(0, 1fr); }
.info-list { list-style: none; padding: 0; margin: 0; }
.info-list li { padding: 12px 0; border-bottom: 1px solid var(--line); color: var(--muted); }
.info-list li:last-child { border-bottom: 0; }
.info-list strong { display: block; color: var(--ink); }
.avatar-lg { width: 120px; height: 120px; border-radius: 999px; }
.finish-row { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; }
.swatch { min-height: 44px; padding: 8px 14px; border: 1px solid var(--line); border-radius: 999px; background: var(--surface); color: var(--ink); font-weight: 600; cursor: pointer; }
.swatch[aria-pressed="true"] { border-color: var(--primary); background: var(--soft); }
.docs-nav { display: grid; gap: 4px; }
.docs-nav a { padding: 10px 12px; border-radius: 8px; font-size: 14px; color: var(--muted); }
.docs-nav a[aria-current="page"] { background: var(--soft); color: var(--ink); font-weight: 600; }
.docs-main h2 { margin-top: 32px; }
.docs-main h2:first-child { margin-top: 0; }
.review-grid { display: grid; gap: 20px; grid-template-columns: repeat(2, minmax(0, 1fr)); }
.review { padding: 24px; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); }
.review p { margin-bottom: 12px; }
.review cite { font-size: 14px; font-style: normal; color: var(--muted); }
.speaker-card { display: flex; flex-wrap: wrap; align-items: center; gap: 24px; }
.step-list { list-style: none; padding: 0; margin: 0; }
.step-list li { padding: 12px 0; border-bottom: 1px solid var(--line); color: var(--muted); }
.step-list strong { display: block; color: var(--ink); }
@media (max-width: 900px) {
  .contact-layout, .docs-layout { grid-template-columns: minmax(0, 1fr); }
  .review-grid { grid-template-columns: minmax(0, 1fr); }
}
"""


def _page(
    *,
    title: str,
    description: str,
    palette: dict[str, str],
    body: str,
    extra_css: str = '',
) -> str:
    css = base_css(palette) + _PLUGIN_CSS + extra_css
    return document(
        title=title,
        description=description,
        lang='en',
        css=css,
        body=body,
        theme_color=palette['bg'],
    )


def render_contact_page() -> str:
    p = PALETTES['warm']
    body = (
        _header('Northstar', 'N', [('Services', '#contact'), ('Hours', '#hours'), ('Email', 'mailto:hello@northstar.example')])
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Contact</p>'
        '<h1>Talk to a real person.</h1>'
        '<p class="lead">Questions about a project, a quote or an existing order? Send a note and we will reply within one business day.</p>'
        '<div class="hero-actions"><a class="text-link" href="mailto:hello@northstar.example">hello@northstar.example</a></div>'
        '</div>'
        f'<div class="media">{img(art_map(p), "Map showing the Northstar studio in Portland", 640, 360)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="contact" data-purl-section="contact">'
        '<div class="container contact-layout">'
        '<div class="card">'
        '<h2>Send a message</h2>'
        '<p class="small">Fields marked with an asterisk are required.</p>'
        '<form action="#contact" method="post">'
        '<div class="field"><label for="contact-name">Name *</label><input id="contact-name" name="name" type="text" autocomplete="name" required></div>'
        '<div class="field"><label for="contact-email">Email *</label><input id="contact-email" name="email" type="email" autocomplete="email" required></div>'
        '<div class="field"><label for="contact-topic">Topic</label><select id="contact-topic" name="topic"><option>New project</option><option>Existing order</option><option>Press and partnerships</option></select></div>'
        '<div class="field"><label for="contact-message">Message *</label><textarea id="contact-message" name="message" rows="5" required></textarea></div>'
        '<button class="button" type="submit">Send message</button>'
        '</form>'
        '</div>'
        '<div class="card" id="hours" data-purl-section="hours">'
        '<h2>Studio details</h2>'
        '<ul class="info-list">'
        '<li><strong>Address</strong>12 Market Street, Portland, OR 97205</li>'
        '<li><strong>Phone</strong><a class="text-link" href="tel:+15550101234">+1 (555) 010-1234</a></li>'
        '<li><strong>Email</strong><a class="text-link" href="mailto:hello@northstar.example">hello@northstar.example</a></li>'
        '<li><strong>Hours</strong>Monday to Friday, 9:00–18:00 Pacific</li>'
        '</ul>'
        f'<div class="media" style="margin-top: 20px">{img(art_calendar(p), "Illustration of the studio calendar", 640, 420)}</div>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Northstar',
            'N',
            'A small product studio in Portland, Oregon.',
            [
                ('Studio', [('Services', '#contact'), ('Hours', '#hours'), ('Email us', 'mailto:hello@northstar.example')]),
                ('Help', [('Shipping', '#hours'), ('Returns', '#hours'), ('Privacy', '#main')]),
                ('Visit', [('Portland, Oregon', '#main'), ('Market Street', '#hours'), ('Terms', '#main')]),
            ],
            '© 2026 Northstar Studio.',
        )
    )
    return _page(
        title='Contact Northstar Studio',
        description='Send a message, call or visit Northstar Studio in Portland. We reply within one business day.',
        palette=p,
        body=body,
    )


def render_booking_request() -> str:
    p = PALETTES['forest']
    body = (
        _header('Northstar', 'N', [('Services', '#booking'), ('Hours', '#booking'), ('Email', 'mailto:hello@northstar.example')])
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Book a visit</p>'
        '<h1>Book a visit that fits your week.</h1>'
        '<p class="lead">Choose a service and a preferred date. We confirm every request by email within one business day, and there is no charge until the visit is confirmed.</p>'
        '<div class="hero-actions"><a class="text-link" href="#booking">Request an appointment</a></div>'
        '</div>'
        f'<div class="media">{img(art_calendar(p), "Calendar illustration for booking a visit", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="booking" data-purl-section="booking">'
        '<div class="container contact-layout">'
        '<div class="card">'
        '<h2>Request an appointment</h2>'
        '<form action="#booking" method="post">'
        '<div class="field"><label for="booking-name">Name *</label><input id="booking-name" name="name" type="text" autocomplete="name" required></div>'
        '<div class="field"><label for="booking-email">Email *</label><input id="booking-email" name="email" type="email" autocomplete="email" required></div>'
        '<div class="field"><label for="booking-service">Service *</label><select id="booking-service" name="service" required><option>Consultation</option><option>Installation</option><option>Repair</option><option>Studio tour</option></select></div>'
        '<div class="grid grid-2">'
        '<div class="field"><label for="booking-date">Preferred date *</label><input id="booking-date" name="date" type="date" required></div>'
        '<div class="field"><label for="booking-time">Preferred time</label><select id="booking-time" name="time"><option>Morning, 9:00–12:00</option><option>Afternoon, 13:00–17:00</option><option>Flexible</option></select></div>'
        '</div>'
        '<div class="field"><label for="booking-notes">Anything we should know?</label><textarea id="booking-notes" name="notes" rows="4"></textarea></div>'
        '<button class="button" type="submit">Request booking</button>'
        '</form>'
        '</div>'
        '<div class="card">'
        '<h2>What happens next</h2>'
        '<ul class="step-list">'
        '<li><strong>1. We confirm the slot</strong>You receive an email with the exact time and location.</li>'
        '<li><strong>2. We prepare your visit</strong>Share photos or notes if the job needs special tools.</li>'
        '<li><strong>3. You meet the team</strong>Most visits take 30 to 90 minutes.</li>'
        '</ul>'
        f'<div class="media" style="margin-top: 20px">{img(art_guide(p), "Checklist illustration for preparing a visit", 640, 420)}</div>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Northstar',
            'N',
            'Friendly help for homes and small studios.',
            [
                ('Services', [('Consultation', '#booking'), ('Installation', '#booking'), ('Repair', '#booking')]),
                ('Studio', [('Email us', 'mailto:hello@northstar.example'), ('Hours', '#booking'), ('Privacy', '#main')]),
                ('Visit', [('Portland, Oregon', '#main'), ('Market Street', '#booking'), ('Terms', '#main')]),
            ],
            '© 2026 Northstar Studio.',
        )
    )
    return _page(
        title='Book a visit — Northstar Studio',
        description='Request a consultation, installation or repair visit with Northstar Studio. We confirm by email within one business day.',
        palette=p,
        body=body,
    )


def render_lead_magnet() -> str:
    p = PALETTES['plum']
    body = (
        _header('Northstar', 'N', [('Inside', '#inside'), ('Proof', '#proof'), ('Email', 'mailto:hello@northstar.example')])
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Free guide · 12 pages</p>'
        '<h1>Get the 7-day launch checklist.</h1>'
        '<p class="lead">A practical, no-fluff checklist for shipping a landing page that converts. One task per day, from positioning to launch day.</p>'
        '<form action="#form" method="post" id="form" data-purl-section="form">'
        '<div class="field"><label for="lead-email">Work email *</label><input id="lead-email" name="email" type="email" autocomplete="email" required></div>'
        '<button class="button" type="submit">Send me the checklist</button>'
        '</form>'
        '<p class="form-note">No spam. Unsubscribe with one click.</p>'
        '</div>'
        f'<div class="media">{img(art_guide(p), "The 7-day launch checklist guide with checkmarks", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="inside" data-purl-section="benefits">'
        '<div class="container">'
        '<p class="eyebrow">What is inside</p>'
        '<h2>Seven days, seven decisions.</h2>'
        '<div class="grid grid-3" style="margin-top: 28px">'
        f'<article class="card"><div class="media" style="margin-bottom: 16px">{img(art_abstract(p, 0), "Abstract illustration of positioning", 640, 420)}</div><h3>Day 1 · Positioning</h3><p>Clarify the promise in one sentence and choose who it is for.</p></article>'
        f'<article class="card"><div class="media" style="margin-bottom: 16px">{img(art_abstract(p, 1), "Abstract illustration of proof", 640, 420)}</div><h3>Day 3 · Proof</h3><p>Place evidence next to every call to action, not on a separate page.</p></article>'
        f'<article class="card"><div class="media" style="margin-bottom: 16px">{img(art_abstract(p, 2), "Abstract illustration of launch day", 640, 420)}</div><h3>Day 7 · Launch</h3><p>Ship, measure and plan the first iteration without waiting for perfect.</p></article>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" id="proof" data-purl-section="proof">'
        '<div class="container grid grid-2">'
        '<div>'
        '<p class="eyebrow">Proof</p>'
        '<h2>Trusted by 1,200+ founders.</h2>'
        '<p class="lead">“We shipped our new page in two days and doubled signups. The checklist kept us from polishing the wrong thing.”</p>'
        '<p class="small">Maya Chen · Founder, Northwind Studio</p>'
        '</div>'
        '<blockquote class="quote"><div class="speaker-card">' + img(art_avatar(p), 'Portrait of Maya Chen', 160, 160, 'avatar-lg') + '<div><p>“The most useful twelve pages I have read this year.”</p><cite>Maya Chen · Founder</cite></div></div></blockquote>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Northstar',
            'N',
            'Practical guides for founders who ship.',
            [
                ('Guide', [('What is inside', '#inside'), ('Proof', '#proof'), ('Email us', 'mailto:hello@northstar.example')]),
                ('More', [('Journal', '#proof'), ('Checklist', '#form'), ('Privacy', '#main')]),
                ('Legal', [('Terms', '#main'), ('Unsubscribe', '#form'), ('Status', '#main')]),
            ],
            '© 2026 Northstar Studio.',
        )
    )
    return _page(
        title='Free 7-day launch checklist — Northstar',
        description='Get a practical 12-page launch checklist for shipping a landing page that converts. Free download by email.',
        palette=p,
        body=body,
    )


def render_webinar_registration() -> str:
    p = PALETTES['blue']
    body = (
        _header('Northstar', 'N', [('Agenda', '#agenda'), ('Speaker', '#speaker')], ('Save my seat', '#register'))
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Live webinar · Thursday 18:00 CET</p>'
        '<h1>Designing pages that convert.</h1>'
        '<p class="lead">A 45-minute live session on the three decisions that shape whether a visitor stays, reads and acts. Includes a recorded replay and a one-page worksheet.</p>'
        '<div class="hero-actions">'
        '<a class="button" href="#register">Save my seat</a>'
        '<a class="text-link" href="#agenda">See the agenda</a>'
        '</div>'
        '<p class="small" style="margin-top: 16px">Free to attend · Recording sent to everyone who registers</p>'
        '</div>'
        f'<div class="media">{img(art_webinar(p), "Laptop showing the live webinar presentation", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="agenda" data-purl-section="agenda">'
        '<div class="container">'
        '<p class="eyebrow">Agenda</p>'
        '<h2>Three sessions, one hour.</h2>'
        '<div class="grid grid-3" style="margin-top: 28px">'
        '<article class="card"><h3>01 · Message</h3><p>Find the one promise worth leading with and test it in a headline.</p></article>'
        '<article class="card"><h3>02 · Structure</h3><p>Order sections around the decision journey instead of a template checklist.</p></article>'
        '<article class="card"><h3>03 · Proof</h3><p>Place evidence where doubt appears and make the next step obvious.</p></article>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="speaker" data-purl-section="speaker">'
        '<div class="container grid grid-2">'
        '<div class="speaker-card">' + img(art_avatar(p), 'Portrait of host Mira Okada', 160, 160, 'avatar-lg') + '<div><p class="eyebrow">Your host</p><h2>Mira Okada</h2><p>Product designer and educator. Mira has shipped conversion programs for early-stage SaaS teams for ten years.</p></div></div>'
        '<blockquote class="quote"><p>“Good pages are not clever. They are clear about who they are for and what happens next.”</p><cite>Mira Okada</cite></blockquote>'
        '</div>'
        '</section>'
        '<section class="section" id="register" data-purl-section="register">'
        '<div class="container">'
        '<div class="cta-band">'
        '<h2>Register free</h2>'
        '<p>Enter your email and we will send the joining link plus the worksheet.</p>'
        '<form action="#register" method="post" style="max-width: 420px; margin: 0 auto; text-align: left">'
        '<div class="field"><label for="webinar-name">Name *</label><input id="webinar-name" name="name" type="text" autocomplete="name" required></div>'
        '<div class="field"><label for="webinar-email">Email *</label><input id="webinar-email" name="email" type="email" autocomplete="email" required></div>'
        '<button class="button" type="submit" style="width: 100%">Register free</button>'
        '</form>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Northstar',
            'N',
            'Live sessions and practical guides for product teams.',
            [
                ('Webinar', [('Agenda', '#agenda'), ('Speaker', '#speaker'), ('Register', '#register')]),
                ('Studio', [('Journal', '#speaker'), ('Email us', 'mailto:hello@northstar.example'), ('Privacy', '#main')]),
                ('Help', [('Terms', '#main'), ('Replay', '#register'), ('Status', '#main')]),
            ],
            '© 2026 Northstar Studio.',
        )
    )
    return _page(
        title='Webinar — Designing pages that convert',
        description='Join a free 45-minute live webinar on designing landing pages that convert, with Mira Okada. Recording included.',
        palette=p,
        body=body,
    )


def render_waitlist_landing() -> str:
    p = PALETTES['playful']
    body = (
        _header('Northstar', 'N', [('How it works', '#how'), ('Questions', '#proof')], ('Join waitlist', '#waitlist'))
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Early access · Opening in small batches</p>'
        '<h1>Be first to try the calmer workspace.</h1>'
        '<p class="lead">Northstar brings projects, notes and client feedback into one quiet place. Early access opens in small batches so every team gets a proper welcome.</p>'
        '<form action="#waitlist" method="post" id="waitlist" data-purl-section="form">'
        '<div class="field"><label for="waitlist-email">Email *</label><input id="waitlist-email" name="email" type="email" autocomplete="email" required></div>'
        '<button class="button" type="submit">Join the waitlist</button>'
        '</form>'
        '<p class="form-note">No spam. One email when your invite is ready.</p>'
        '</div>'
        f'<div class="media">{img(art_waitlist(p), "People queuing for early access with a ticket", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="how" data-purl-section="how">'
        '<div class="container">'
        '<p class="eyebrow">How it works</p>'
        '<h2>What you get on day one.</h2>'
        '<div class="grid grid-3" style="margin-top: 28px">'
        f'<article class="card"><div class="media" style="margin-bottom: 16px">{img(art_abstract(p, 0), "Abstract illustration of one shared workspace", 640, 420)}</div><h3>One shared workspace</h3><p>Projects, notes and approvals together, without another tab.</p></article>'
        f'<article class="card"><div class="media" style="margin-bottom: 16px">{img(art_abstract(p, 1), "Abstract illustration of a weekly digest", 640, 420)}</div><h3>A weekly digest</h3><p>One short Monday email with what moved and what needs a decision.</p></article>'
        f'<article class="card"><div class="media" style="margin-bottom: 16px">{img(art_abstract(p, 2), "Abstract illustration of client feedback", 640, 420)}</div><h3>Client feedback</h3><p>Collect comments in one thread instead of chasing screenshots.</p></article>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" id="proof" data-purl-section="proof">'
        '<div class="container grid grid-2">'
        '<div>'
        '<p class="eyebrow">Already in line</p>'
        '<h2>2,400+ people are waiting.</h2>'
        '<p class="lead">“I tried every project tool and always came back to a messy spreadsheet. Northstar is the first one my whole team actually opened on a Monday.”</p>'
        '<p class="small">Priya Shah · Studio lead, Fieldnote</p>'
        '</div>'
        '<blockquote class="quote"><div class="speaker-card">' + img(art_avatar(p), 'Portrait of Priya Shah', 160, 160, 'avatar-lg') + '<div><p>“Finally, a workspace that respects attention.”</p><cite>Priya Shah · Studio lead</cite></div></div></blockquote>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Northstar',
            'N',
            'A calmer workspace for small creative teams.',
            [
                ('Product', [('How it works', '#how'), ('Early access', '#waitlist'), ('Proof', '#proof')]),
                ('Studio', [('Email us', 'mailto:hello@northstar.example'), ('Journal', '#proof'), ('Privacy', '#main')]),
                ('Help', [('Terms', '#main'), ('Status', '#main'), ('Unsubscribe', '#waitlist')]),
            ],
            '© 2026 Northstar Studio.',
        )
    )
    return _page(
        title='Join the Northstar waitlist',
        description='Get early access to Northstar, a calmer workspace for small creative teams. Join 2,400+ people in line.',
        palette=p,
        body=body,
    )


def render_storefront_home() -> str:
    p = PALETTES['morrow-warm']
    body = (
        _header('Atelier', 'A', [('Shop', '#shop'), ('Story', '#story')], ('Cart · 0', '#shop'))
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Small-batch goods · Portland</p>'
        '<h1>Objects for slower mornings.</h1>'
        '<p class="lead">Ceramics, linen and coffee tools made in small batches to be used every day. Every piece is finished by hand, so no two are quite alike.</p>'
        '<div class="hero-actions">'
        '<a class="button" href="#shop">Browse the collection</a>'
        '<a class="text-link" href="#story">Read our story</a>'
        '</div>'
        '</div>'
        f'<div class="media">{img(art_storefront(p), "Atelier shop shelves with ceramics and textiles", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="shop" data-purl-section="products">'
        '<div class="container">'
        '<p class="eyebrow">Featured this week</p>'
        '<h2>Made to be used.</h2>'
        '<div class="grid grid-3" style="margin-top: 28px">'
        f'<article class="card"><div class="media" style="margin-bottom: 16px">{img(art_product(p, "mug"), "Rust stoneware mug", 640, 480)}</div><h3>Stoneware mug</h3><p class="small">$38 · In stock</p><a class="text-link" href="#shop">View mug</a></article>'
        f'<article class="card"><div class="media" style="margin-bottom: 16px">{img(art_product(p, "tumbler"), "Insulated travel tumbler", 640, 480)}</div><h3>Travel tumbler</h3><p class="small">$42 · In stock</p><a class="text-link" href="#shop">View tumbler</a></article>'
        f'<article class="card"><div class="media" style="margin-bottom: 16px">{img(art_product(p, "dripper"), "Ceramic pour-over dripper", 640, 480)}</div><h3>Pour-over set</h3><p class="small">$92 · Low stock</p><a class="text-link" href="#shop">View set</a></article>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" id="story" data-purl-section="story">'
        '<div class="container grid grid-2">'
        f'<div class="media">{img(art_coffee(p, "bag"), "Atelier coffee bag and ceramics", 480, 520)}</div>'
        '<div>'
        '<p class="eyebrow">Our story</p>'
        '<h2>Made slowly, in small batches.</h2>'
        '<p class="lead">We work with two ceramicists and one linen mill within an hour of the studio. Every order is packed by hand and shipped within two business days.</p>'
        '<p>Free shipping over $80 · 30-day returns · Secure checkout · Ships in 2 business days.</p>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" data-purl-section="trust">'
        '<div class="container grid grid-3">'
        '<div class="card"><h3>Free shipping over $80</h3><p>Carbon-neutral delivery on every order across the US.</p></div>'
        '<div class="card"><h3>30-day returns</h3><p>Try it at home. If it does not fit your morning, send it back.</p></div>'
        '<div class="card"><h3>Packed by hand</h3><p>Plastic-free packaging and a handwritten note in every box.</p></div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Atelier',
            'A',
            'Small-batch ceramics, linen and coffee tools from Portland.',
            [
                ('Collection', [('Ceramics', '#shop'), ('Coffee tools', '#shop'), ('Story', '#story')]),
                ('Help', [('Shipping', '#shop'), ('Returns', '#story'), ('Email us', 'mailto:hello@atelier.example')]),
                ('Studio', [('Portland, Oregon', '#main'), ('Privacy', '#main'), ('Terms', '#main')]),
            ],
            '© 2026 Atelier.',
        )
    )
    return _page(
        title='Atelier — Objects for slower mornings',
        description='Small-batch ceramics, linen and coffee tools from Portland. Free shipping over $80 and 30-day returns.',
        palette=p,
        body=body,
    )


def render_product_launch() -> str:
    p = PALETTES['warm']
    body = (
        _header('Atelier', 'A', [('Details', '#details'), ('Reviews', '#reviews')], ('Buy now', '#buy'))
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">New release · Free shipping</p>'
        '<h1>The everyday carry tumbler.</h1>'
        '<p class="lead">Keeps drinks hot for 8 hours and cold for 16. Leak-proof lid, dishwasher-safe body and a shape that fits every cup holder.</p>'
        '<div class="price-row" style="margin: 16px 0"><p style="margin: 0; font-family: var(--display); font-size: 32px; color: var(--ink)"><strong>$42</strong></p><span class="pill">In stock</span></div>'
        '<div class="hero-actions">'
        '<a class="button" href="#buy">Buy now — $42</a>'
        '<a class="text-link" href="#reviews">Read reviews</a>'
        '</div>'
        '</div>'
        f'<div class="media">{img(art_product(p, "tumbler"), "Matte clay everyday carry tumbler", 640, 480)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="details" data-purl-section="details">'
        '<div class="container">'
        '<p class="eyebrow">Details</p>'
        '<h2>Built for the long commute.</h2>'
        '<div class="grid grid-3" style="margin-top: 28px">'
        '<div class="card"><h3>Leak-proof lid</h3><p>A silicone seal tested on commutes, trails and the bottom of a tote bag.</p></div>'
        '<div class="card"><h3>Easy care</h3><p>Rinse or run the whole tumbler through the dishwasher.</p></div>'
        '<div class="card"><h3>Keeps heat 8 hours</h3><p>Double-wall stainless steel with a matte powder coat that grips well.</p></div>'
        '</div>'
        f'<div class="media" style="margin-top: 28px">{img(art_coffee(p, "cup"), "Hot coffee ready for the morning commute", 560, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="buy" data-purl-section="buybox">'
        '<div class="container contact-layout">'
        '<div class="card">'
        '<h2>Choose a finish</h2>'
        '<div class="finish-row" role="group" aria-label="Choose a finish">'
        '<button class="swatch" type="button" aria-pressed="true">Matte clay</button>'
        '<button class="swatch" type="button" aria-pressed="false">Deep ink</button>'
        '<button class="swatch" type="button" aria-pressed="false">Sand</button>'
        '</div>'
        '<div class="field" style="max-width: 180px"><label for="launch-quantity">Quantity</label><select id="launch-quantity" name="quantity"><option>1</option><option>2</option><option>3</option></select></div>'
        '<button class="button" type="button">Add to bag</button>'
        '<p class="form-note" style="margin-top: 12px">Free shipping over $80 · 30-day returns.</p>'
        '</div>'
        '<div class="card"><h2>In the box</h2><ul class="info-list"><li><strong>Tumbler</strong>16 oz double-wall stainless steel</li><li><strong>Lid</strong>Leak-proof screw lid with carry loop</li><li><strong>Care card</strong>Lifetime warranty and care notes</li></ul></div>'
        '</div>'
        '</section>'
        '<section class="section" id="reviews" data-purl-section="reviews">'
        '<div class="container">'
        '<p class="eyebrow">Reviews</p>'
        '<h2>Why people keep it.</h2>'
        '<div class="review-grid" style="margin-top: 24px">'
        '<article class="review"><p>“The only bottle I have not lost or replaced in a year. The matte finish still looks new.”</p><cite>Alex R. · Verified buyer</cite></article>'
        '<article class="review"><p>“It fits the cup holder, never leaks and keeps tea hot through a full morning.”</p><cite>Samira K. · Verified buyer</cite></article>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Atelier',
            'A',
            'Small-batch goods made to be used every day.',
            [
                ('Product', [('Details', '#details'), ('Finishes', '#buy'), ('Reviews', '#reviews')]),
                ('Help', [('Shipping', '#buy'), ('Returns', '#buy'), ('Email us', 'mailto:hello@atelier.example')]),
                ('Studio', [('Portland, Oregon', '#main'), ('Privacy', '#main'), ('Terms', '#main')]),
            ],
            '© 2026 Atelier.',
        )
    )
    return _page(
        title='Atelier — Everyday carry tumbler',
        description='Leak-proof 16 oz tumbler that keeps drinks hot for 8 hours. Matte clay, deep ink and sand finishes. Free shipping over $80.',
        palette=p,
        body=body,
    )


def render_case_study() -> str:
    p = PALETTES['editorial']
    body = (
        _header('Northstar', 'N', [('Results', '#results'), ('Method', '#method')], ('Email the team', 'mailto:hello@northstar.example'))
        + '<main id="main">'
        '<article>'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Case study · 6 min read</p>'
        '<h1>How Lumen cut onboarding time by 42%.</h1>'
        '<p class="lead">Lumen’s new customers took nine days to reach their first meaningful result. We rebuilt the first-run flow around one guided path, and activation rose in a single quarter.</p>'
        '<p class="small">Published March 2026 · Northstar Studio</p>'
        '</div>'
        f'<div class="media">{img(art_casestudy(p), "Chart showing onboarding time dropping by 42 percent", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="method" data-purl-section="story">'
        '<div class="container grid grid-2">'
        '<div><h2>Challenge</h2><p>New customers had to connect data, invite a teammate and build a first report before seeing any value. Most dropped off at step three, and support tickets piled up.</p><h2>Solution</h2><p>We replaced fourteen setup screens with three milestones, added a sample workspace and moved every optional choice to a later settings page.</p></div>'
        f'<div class="media">{img(art_ui(p), "The simplified Lumen onboarding workspace", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="results" data-purl-section="results">'
        '<div class="container">'
        '<p class="eyebrow">Results</p>'
        '<h2>Measured after one quarter.</h2>'
        '<div class="grid grid-3" style="margin-top: 28px">'
        '<div class="card"><p class="eyebrow">Activation</p><h3 style="font-size: 32px">+18%</h3><p>More new accounts reached their first report.</p></div>'
        '<div class="card"><p class="eyebrow">Time to value</p><h3 style="font-size: 32px">9 → 5 days</h3><p>Median time to first meaningful result.</p></div>'
        '<div class="card"><p class="eyebrow">Support load</p><h3 style="font-size: 32px">−31%</h3><p>Fewer setup questions in the first week.</p></div>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" data-purl-section="quote">'
        '<div class="container grid grid-2">'
        '<blockquote class="quote"><div class="speaker-card">' + img(art_avatar(p), 'Portrait of Jordan Lee', 160, 160, 'avatar-lg') + '<div><p>“The new flow finally explains the value in the first minute.”</p><cite>Jordan Lee · Head of Product, Lumen</cite></div></div></blockquote>'
        '<div><h2>More stories</h2><p class="lead">Read how other teams shipped a calmer onboarding flow in one quarter.</p><a class="button" href="mailto:hello@northstar.example">Read more stories</a></div>'
        '</div>'
        '</section>'
        '</article>'
        '</main>'
        + _footer(
            'Northstar',
            'N',
            'Case studies and product design for growing SaaS teams.',
            [
                ('Work', [('Lumen', '#results'), ('Method', '#method'), ('Email us', 'mailto:hello@northstar.example')]),
                ('Studio', [('Journal', '#results'), ('Privacy', '#main'), ('Terms', '#main')]),
                ('Contact', [('Email', 'mailto:hello@northstar.example'), ('Portland, Oregon', '#main'), ('Status', '#main')]),
            ],
            '© 2026 Northstar Studio.',
        )
    )
    return _page(
        title='How Lumen cut onboarding time by 42% — Northstar',
        description='A customer case study on rebuilding onboarding around three milestones, raising activation by 18% in one quarter.',
        palette=p,
        body=body,
    )


def render_docs_page() -> str:
    p = PALETTES['blue']
    body = (
        _header('Northstar Docs', 'N', [('Guide', '#guide'), ('API', '#api')], ('Start building', '#install'))
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Documentation</p>'
        '<h1>Getting started in five minutes.</h1>'
        '<p class="lead">Install the package, render your first page and publish it with one command. No build configuration required.</p>'
        '<div class="hero-actions"><a class="button" href="#install">Start building</a><a class="text-link" href="#api">Read the API guide</a></div>'
        '</div>'
        f'<div class="media">{img(art_docs(p), "Code editor showing a Northstar page example", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="guide" data-purl-section="guide">'
        '<div class="container docs-layout">'
        '<aside class="card" data-purl-section="docs-nav">'
        '<h2 style="font-size: 20px">On this page</h2>'
        '<nav class="docs-nav" aria-label="Documentation navigation">'
        '<a href="#guide" aria-current="page">Getting started</a>'
        '<a href="#install">Install</a>'
        '<a href="#usage">Render a page</a>'
        '<a href="#api">API guide</a>'
        '</nav>'
        '</aside>'
        '<div class="docs-main">'
        '<h2 id="install">Install</h2>'
        '<p>Add the package to an existing project with your favorite package manager.</p>'
        '<pre class="code-block" tabindex="0"><code>npm install @northstar/ui</code></pre>'
        '<h2 id="usage">Render your first page</h2>'
        '<p>Import the page component, pass your content and publish. The default layout already includes responsive typography and accessible landmarks.</p>'
        '<pre class="code-block" tabindex="0"><code>import { Page } from "@northstar/ui";\n\nexport default function Home() {\n  return &lt;Page title="Hello"&gt;Welcome&lt;/Page&gt;;\n}</code></pre>'
        f'<div class="media" style="margin: 24px 0">{img(art_ui(p), "Preview of a rendered Northstar page", 640, 420)}</div>'
        '<h2 id="api">API guide</h2>'
        '<p>The Page component accepts title, description, theme and children. Theme tokens are CSS custom properties, so you can override any color without a build step.</p>'
        '<ul class="check-list"><li>Pass a unique title for every route.</li><li>Provide a meta description of 120–160 characters.</li><li>Use the built-in sections for consistent spacing.</li></ul>'
        '<a class="button secondary" href="#install">Read the API guide</a>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Northstar Docs',
            'N',
            'Documentation for the Northstar UI library.',
            [
                ('Docs', [('Getting started', '#guide'), ('Install', '#install'), ('API guide', '#api')]),
                ('Community', [('Examples', '#usage'), ('Email us', 'mailto:hello@northstar.example'), ('Status', '#main')]),
                ('Legal', [('Privacy', '#main'), ('Terms', '#main'), ('Licenses', '#main')]),
            ],
            '© 2026 Northstar Labs.',
        )
    )
    return _page(
        title='Getting started — Northstar Docs',
        description='Install @northstar/ui and render your first accessible, responsive page in under five minutes.',
        palette=p,
        body=body,
    )


def render_faq_page() -> str:
    p = PALETTES['forest']
    body = (
        _header('Northstar', 'N', [('Questions', '#faq'), ('Setup', '#setup'), ('Email', 'mailto:hello@northstar.example')])
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Help center</p>'
        '<h1>Frequently asked questions.</h1>'
        '<p class="lead">Short answers to the questions we hear most often. If yours is not here, write to us and a real person will reply within one business day.</p>'
        '<div class="hero-actions"><a class="text-link" href="mailto:hello@northstar.example">hello@northstar.example</a></div>'
        '</div>'
        f'<div class="media">{img(art_faq(p), "Illustration of common questions and answers", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="faq" data-purl-section="faq">'
        '<div class="container">'
        '<h2>Common questions</h2>'
        '<div class="faq-list" style="margin-top: 20px">'
        '<details><summary>How long does setup take?</summary><p>Most teams are live in under ten minutes. You connect your workspace, invite a teammate and pick a first project.</p></details>'
        '<details><summary>Can I cancel anytime?</summary><p>Yes. Cancel from billing settings with no penalty, and export your work at any time.</p></details>'
        '<details><summary>Do you offer support?</summary><p>Email support is included on every plan. Growth and Scale plans also include priority response times.</p></details>'
        '<details><summary>Is my data secure?</summary><p>All data is encrypted in transit and at rest. We never sell customer data or train models on it.</p></details>'
        '<details><summary>Can I invite clients?</summary><p>Yes. Guests can view projects and leave comments without a paid seat.</p></details>'
        '<details><summary>Do you have a free trial?</summary><p>Every plan starts with a 14-day trial and no credit card is required.</p></details>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" id="setup" data-purl-section="setup">'
        '<div class="container grid grid-2">'
        f'<div class="media">{img(art_docs(p), "Setup guide open on a laptop", 640, 420)}</div>'
        '<div>'
        '<p class="eyebrow">Still setting up?</p>'
        '<h2>We can walk you through it.</h2>'
        '<p class="lead">Book a 20-minute setup call or send a note with your question. We reply within one business day and never use a scripted bot.</p>'
        '<a class="button" href="mailto:hello@northstar.example">Email support</a>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Northstar',
            'N',
            'Help and answers for Northstar customers.',
            [
                ('Help', [('Questions', '#faq'), ('Setup', '#setup'), ('Email us', 'mailto:hello@northstar.example')]),
                ('Product', [('Features', '#setup'), ('Pricing', '#main'), ('Status', '#main')]),
                ('Legal', [('Privacy', '#main'), ('Terms', '#main'), ('Security', '#faq')]),
            ],
            '© 2026 Northstar Studio.',
        )
    )
    return _page(
        title='FAQ — Northstar',
        description='Answers about Northstar setup, billing, support, security and inviting clients.',
        palette=p,
        body=body,
    )


PLUGIN_TEMPLATE_BUILDERS = {
    'contact': render_contact_page,
    'booking': render_booking_request,
    'lead-magnet': render_lead_magnet,
    'webinar': render_webinar_registration,
    'waitlist': render_waitlist_landing,
    'storefront': render_storefront_home,
    'product-launch': render_product_launch,
    'case-study': render_case_study,
    'docs': render_docs_page,
    'faq': render_faq_page,
}


def render_plugin_template(slug: str) -> str | None:
    builder = PLUGIN_TEMPLATE_BUILDERS.get(slug)
    return builder() if builder else None
