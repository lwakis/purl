"""Archetypes for dashboards, commerce and editorial pages."""

from __future__ import annotations

from typing import Any

from app.services.prompt_previews.gen_chrome import (
    avatar_group,
    cards_grid,
    faq_list,
    footer,
    nav,
    page,
    quote_block,
    section_head,
    stats_band,
)
from app.services.prompt_previews.gen_core import art_img, esc


def _chart_svg() -> str:
    return (
        '<svg viewBox="0 0 520 200" role="img" aria-label="Weekly performance trend">'
        '<path class="chart-grid" d="M0 40 H520 M0 100 H520 M0 160 H520"/>'
        '<rect class="chart-bar" x="24" y="112" width="38" height="88" rx="6"/>'
        '<rect class="chart-soft" x="112" y="86" width="38" height="114" rx="6"/>'
        '<rect class="chart-bar-alt" x="200" y="132" width="38" height="68" rx="6"/>'
        '<rect class="chart-soft" x="288" y="70" width="38" height="130" rx="6"/>'
        '<rect class="chart-bar" x="376" y="98" width="38" height="102" rx="6"/>'
        '<rect class="chart-soft" x="464" y="54" width="38" height="146" rx="6"/>'
        '<path class="chart-line" d="M43 86 L131 62 L219 108 L307 48 L395 76 L483 32"/>'
        '<circle class="chart-ink" cx="483" cy="32" r="7"/>'
        '</svg>'
    )


def render_dashboard(
    item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]
) -> str:
    slug = item['slug']
    name = item['name'].lower()
    console = 'console' in slug or 'configuration' in name
    table_variant = 'tablekit' in slug or 'table' in name
    fitness = 'fitness' in slug or 'volt' in slug

    side_links = (
        [('Console', 'overview'), ('Models', 'activity'), ('Logs', 'table'), ('Settings', 'top')]
        if console
        else [
            ('Overview', 'overview'),
            ('Activity', 'activity'),
            ('Reports', 'table'),
            ('Settings', 'top'),
        ]
    )
    side_html = ''.join(
        f'<a class="side-link{" on" if index == 0 else ""}" href="#{target}">{esc(label)}</a>'
        for index, (label, target) in enumerate(side_links)
    )
    if fitness:
        title = 'Training overview'
        subtitle = 'Your week at a glance: movement, recovery and the streak you are protecting.'
        kpis = [
            ('8,420', 'Steps today', 'Up 12% from yesterday'),
            ('412', 'Active minutes', 'Four sessions this week'),
            ('7h 20m', 'Sleep average', 'Twelve minutes above target'),
            ('68 bpm', 'Resting heart rate', 'Steady and calm'),
        ]
        chart_title = 'Movement this week'
        rows = [
            ('Morning run', '4.2 km', '32 min', 'Done'),
            ('Strength block', '45 min', 'Upper body', 'Done'),
            ('Evening walk', '2.8 km', '26 min', 'Done'),
            ('Recovery stretch', '12 min', 'Mobility', 'Next'),
        ]
        table_title = 'Recent sessions'
        table_rows = [
            ('Mon', 'Morning run', '4.2 km', 'Done'),
            ('Tue', 'Strength block', '45 min', 'Done'),
            ('Wed', 'Evening walk', '2.8 km', 'Done'),
            ('Thu', 'Recovery stretch', '12 min', 'Next'),
        ]
    elif console:
        title = 'System configuration'
        subtitle = 'A high-contrast console for model routes, limits and the signals that keep runs predictable.'
        kpis = [
            ('99.98%', 'Uptime', 'Rolling 30-day window'),
            ('42ms', 'Median latency', 'Across all routes'),
            ('128', 'Runs today', '94% completed'),
            ('12', 'Active models', 'Three on standby'),
        ]
        chart_title = 'Requests over time'
        rows = [
            ('Route A · vision', '84%', '128 runs', 'Live'),
            ('Route B · drafting', '71%', '96 runs', 'Live'),
            ('Route C · review', '52%', '44 runs', 'Warm'),
            ('Route D · archive', '18%', '12 runs', 'Idle'),
        ]
        table_title = 'Configuration log'
        table_rows = [
            ('09:42', 'Route A', 'Limit raised to 120', 'Applied'),
            ('10:15', 'Route B', 'Fallback model added', 'Applied'),
            ('11:08', 'Route C', 'Cache window extended', 'Applied'),
            ('11:46', 'Route D', 'Paused for review', 'Queued'),
        ]
    elif table_variant:
        title = 'Team accounts'
        subtitle = 'A dense, light-mode table for the rows your team actually opens every morning.'
        kpis = [
            ('1,284', 'Active rows', 'Synced four minutes ago'),
            ('86', 'Needs review', 'Down 14 since Monday'),
            ('24', 'Saved views', 'Shared across the team'),
            ('4.8%', 'Conversion', 'Up 0.6 points'),
        ]
        chart_title = 'Rows added this week'
        rows = [
            ('Northstar Studio', 'Studio', 'Active', 'Renewed'),
            ('Fieldnote Labs', 'Scale', 'Active', 'Renewed'),
            ('Cedar & Co.', 'Studio', 'Trial', 'Review'),
            ('Paper Kite', 'Starter', 'Active', 'New'),
        ]
        table_title = 'Account table'
        table_rows = [
            ('Northstar Studio', 'Studio', 'Avery Lane', 'Active'),
            ('Fieldnote Labs', 'Scale', 'Mina Park', 'Active'),
            ('Cedar & Co.', 'Studio', 'Jonas Reed', 'Trial'),
            ('Paper Kite', 'Starter', 'Sam Ortiz', 'New'),
            ('Harbor Works', 'Studio', 'Rae Lin', 'Active'),
        ]
    else:
        title = 'Revenue overview'
        subtitle = (
            'A clear read on what changed this week, with the numbers that deserve a second look.'
        )
        kpis = [
            ('$48.2k', 'Monthly revenue', 'Up 8.4% from last month'),
            ('1,284', 'Active accounts', '64 joined this week'),
            ('4.8%', 'Conversion rate', 'Up 0.6 points'),
            ('312', 'New signups', '22% from referrals'),
        ]
        chart_title = 'Revenue this week'
        rows = [
            ('Studio plan', '$12.4k', '+14%', 'Growing'),
            ('Team plan', '$8.9k', '+9%', 'Growing'),
            ('Starter plan', '$2.1k', '−3%', 'Steady'),
            ('Add-ons', '$1.8k', '+6%', 'Growing'),
        ]
        table_title = 'Accounts'
        table_rows = [
            ('Northstar Studio', 'Studio', '$249/mo', 'Active'),
            ('Fieldnote Labs', 'Scale', '$590/mo', 'Active'),
            ('Cedar & Co.', 'Studio', '$249/mo', 'Trial'),
            ('Paper Kite', 'Starter', '$0/mo', 'New'),
            ('Harbor Works', 'Studio', '$249/mo', 'Active'),
        ]

    kpi_html = ''.join(
        f'<div class="kpi"><span>{esc(label)}</span><strong>{esc(value)}</strong><p>{esc(note)}</p></div>'
        for value, label, note in kpis
    )
    row_html = ''.join(
        f'<div class="table-row"><strong>{esc(a)}</strong><span>{esc(b)}</span><span>{esc(c)}</span><span class="status-pill">{esc(d)}</span></div>'
        for a, b, c, d in rows
    )
    table_html = ''.join(
        f'<div class="table-row"><strong>{esc(a)}</strong><span>{esc(b)}</span><span>{esc(c)}</span><span class="status-pill">{esc(d)}</span></div>'
        for a, b, c, d in table_rows
    )
    body = (
        f'<div class="dash">'
        f'<aside class="dash-side" data-purl-section="sidebar">'
        f'<a class="brand" href="#top"><span class="brand-mark" aria-hidden="true">{brand[:2].upper()}</span>{esc(brand)}</a>'
        f'{side_html}'
        f'</aside>'
        f'<main class="dash-main" data-purl-section="main">'
        f'<header class="dash-top" data-purl-section="header">'
        f'<div><p class="eyebrow">{esc(fl["badge"])}</p><h1>{esc(title)}</h1><p>{esc(subtitle)}</p></div>'
        f'<div class="component-row">{art_img(t, "avatar", f"{brand} account owner portrait", css_class="dash-avatar")}<a class="cta-nav" href="#overview">Open report</a></div>'
        f'</header>'
        f'<h2 class="sr-only">Performance overview</h2>'
        f'<section class="kpis" id="overview" data-purl-section="overview">{kpi_html}</section>'
        f'<section class="dash-row" id="activity" data-purl-section="activity">'
        f'<div class="panel"><h3>{esc(chart_title)}</h3>{_chart_svg()}</div>'
        f'<div class="panel"><h3>Recent activity</h3>{row_html}</div>'
        f'</section>'
        f'<section class="panel" id="table" data-purl-section="table">'
        f'<h3>{esc(table_title)}</h3>{table_html}'
        f'</section>'
        f'</main></div>'
    )
    return page(t, f'{brand} — {title}', item['description'], body)


def render_ecommerce(
    item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]
) -> str:
    slug = item['slug']
    name = item['name'].lower()
    product = 'shampoo' in slug or 'skincare' in slug or 'laboratory' in slug
    showroom = 'aura' in slug or 'showroom' in name

    if 'skincare' in slug or 'laboratory' in slug:
        products = [
            ('Barrier Cream', '$38', 'Ceramide-rich moisturiser for a calm, comfortable finish.'),
            ('Gentle Cleanser', '$24', 'A low-foam wash that leaves the barrier intact.'),
            ('Night Serum', '$46', 'A slow, steady dose of renewal while you sleep.'),
        ]
    elif product:
        products = [
            ('Daily Cleanse', '$22', 'A clear, low-foam wash for everyday scalp care.'),
            ('Volume Mask', '$28', 'Five minutes of body and bounce, twice a week.'),
            ('Finish Mist', '$18', 'A light mist that sets the shape without weight.'),
        ]
    elif showroom:
        products = [
            (
                'Aria Speaker',
                '$340',
                'A room-filling speaker wrapped in woven wool and warm brass.',
            ),
            ('Halo Headphones', '$420', 'Open-back listening with a quiet, tactile frame.'),
            ('Field Mic', '$210', 'A desktop microphone with a soft, honest pickup.'),
        ]
    else:
        products = [
            ('Everyday Tote', '$68', 'Heavy canvas, reinforced seams and a pocket for everything.'),
            ('Studio Cap', '$34', 'A structured six-panel cap in washed cotton.'),
            ('Field Jacket', '$148', 'A boxy layer built for long days and short notices.'),
            ('Desk Tray', '$42', 'A solid tray that finally gives small objects a home.'),
        ]

    if product:
        headline = (
            'Clinical care, bottled with intent'
            if 'skincare' in slug or 'laboratory' in slug
            else 'Strong hair, without the noise'
        )
        lede = f'{brand} pairs a short, effective formula with clear instructions, so {fl["audience"]} can build a routine that actually lasts.'
        cta_label = 'Add to cart'
        cta_href = '#shop'
        nav_cta = 'Shop the ritual'
        art_kind = 'product'
    elif showroom:
        headline = 'Objects that sound as good as they look'
        lede = f'{brand} makes audio pieces with honest materials, calm controls and a sound that fills the room without shouting.'
        cta_label = 'Book a listen'
        cta_href = '#shop'
        nav_cta = 'Explore the collection'
        art_kind = 'scene'
    elif 'brutalist' in slug:
        headline = 'Raw goods for a louder shelf'
        lede = f'{brand} is a high-contrast collection of everyday objects with heavy type, hard edges and nowhere to hide.'
        cta_label = 'Shop collection'
        cta_href = '#shop'
        nav_cta = 'Shop the drop'
        art_kind = 'editorial'
    else:
        headline = f'{brand}: objects with a point of view'
        lede = f'{brand} makes considered pieces for {fl["audience"]} — small runs, honest materials and a clear reason to keep them.'
        cta_label = 'Shop collection'
        cta_href = '#shop'
        nav_cta = 'Shop the drop'
        art_kind = 'editorial'

    body = nav(
        t,
        brand,
        [('Shop', 'shop'), ('Story', 'story'), ('FAQ', 'faq')],
        cta_label=nav_cta,
        cta_href='#shop',
    )
    body += (
        f'<section class="hero" id="hero" data-purl-section="hero"><div class="wrap hero-split">'
        f'<div><p class="eyebrow">{esc(fl["badge"])} · Small run</p><h1>{esc(headline)}</h1>'
        f'<p class="lede">{esc(lede)}</p>'
        f'<div class="actions"><a class="cta-main" href="{cta_href}">{esc(cta_label)}</a>'
        f'<a class="link-quiet" href="#story">{"Read the formula" if product else "Our story"}</a></div>'
        f'<div class="proof">{avatar_group(t, brand)}<span><strong>4.8/5</strong> from 3,200+ happy customers</span></div>'
        f'</div>'
        f'<div class="art-frame hero-art">{art_img(t, art_kind, f"{brand} featured product")}</div>'
        f'</div></section>'
    )
    if product:
        body += (
            f'<section class="section" id="story" data-purl-section="story"><div class="wrap">'
            f'{section_head("Formula", "A short list of things that earn their place", "No mystery blends and no ten-step routine. Just the ingredients that do a job, in amounts that matter.")}'
            f'{cards_grid([{"icon": "01", "title": "Gentle by default", "body": "A balanced base that respects the barrier and works for daily use."}, {"icon": "02", "title": "Clinically minded", "body": "Each active is chosen for a clear purpose and tested at a sensible dose."}, {"icon": "03", "title": "Easy to keep up", "body": "Clear directions, honest packaging and a routine that fits a real morning."}])}'
            f'</div></section>'
        )
    elif showroom:
        body += (
            f'<section class="section" id="story" data-purl-section="story"><div class="wrap"><div class="work-grid">'
            f'<div>{section_head("Materials", "Made to be touched, not just heard", "Woven wool, warm brass and a quiet frame give every piece a reason to stay on the shelf.")}'
            f'<p>{esc(brand)} works with a small circle of makers to keep each run deliberate. The result is a collection that feels at home in a room and easy to live with.</p>'
            f'<div class="spec-row"><span class="spec">Woven wool</span><span class="spec">Solid brass</span><span class="spec">Repairable parts</span></div></div>'
            f'<div class="art-frame">{art_img(t, "scene", f"{brand} listening room")}</div>'
            f'</div></div></section>'
        )
    else:
        body += (
            f'<section class="section" id="story" data-purl-section="story"><div class="wrap"><div class="work-grid">'
            f'<div>{section_head("Story", f"Made for {fl['audience']}", "We design in small runs, choose materials that age well and keep every detail visible.")}'
            f'<p>{esc(brand)} started with one simple rule: make the thing you would want to use every day, then remove everything that does not help it last.</p>'
            f'<div class="spec-row"><span class="spec">Small-batch production</span><span class="spec">Repairable design</span><span class="spec">Plastic-free packaging</span></div></div>'
            f'<div class="art-frame">{art_img(t, "editorial", f"{brand} studio still life")}</div>'
            f'</div></div></section>'
        )

    product_cards = ''.join(
        f'<article class="product">'
        f'<div class="product-media">{art_img(t, "product", f"{name} product", seed=t["seed"] + index)}</div>'
        f'<h3>{esc(name)}</h3><p class="price">{esc(price)}</p><p>{esc(desc)}</p>'
        f'<button class="demo-pill" type="button">Add to bag</button></article>'
        for index, (name, price, desc) in enumerate(products)
    )
    grid_class = 'grid-3' if len(products) == 3 else 'product-grid'
    shop_title = 'The ritual' if product else 'Pieces made to be kept'
    shop_intro = (
        'Three steps, zero guesswork.'
        if product
        else 'Small runs, honest materials and details that reward a closer look.'
    )
    body += (
        f'<section class="section" id="shop" data-purl-section="shop"><div class="wrap">'
        f'{section_head("Collection", shop_title, shop_intro)}'
        f'<div class="{grid_class}">{product_cards}</div>'
        f'</div></section>'
    )
    if product:
        body += stats_band(
            [
                ('$45+', 'Free shipping'),
                ('30 days', 'Easy returns'),
                ('3,200+', 'Five-star reviews'),
                ('0', 'Mystery blends'),
            ]
        )
    else:
        body += stats_band(
            [
                ('48h', 'Dispatch time'),
                ('30 days', 'Easy returns'),
                ('4.8/5', 'Customer rating'),
                ('100%', 'Recyclable packaging'),
            ]
        )
    body += quote_block(
        f'{brand} makes the kind of piece you reach for without thinking. It looks good, it wears in beautifully and it feels like it was made by people who care.',
        'Elena Ward',
        'Customer since 2024',
    )
    body += (
        f'<section class="section" id="faq" data-purl-section="faq"><div class="wrap">'
        f'{section_head("FAQ", "Good to know before you order", "Shipping, returns and the small details that make a purchase feel easy.")}'
        f'{faq_list([("How fast do orders ship?", "In-stock pieces leave the studio within 48 hours, with tracking sent as soon as the parcel moves."), ("What if it is not right?", "You have 30 days to return or exchange anything that does not feel like a keeper."), ("How do I care for it?", "Every order includes a short care card with simple instructions that help the piece age well.")])}'
        f'</div></section>'
    )
    body += footer(
        t,
        brand,
        f'{brand} makes small-run pieces for {fl["audience"]} who care how things are made.',
        [('Shop', 'shop'), ('Story', 'story'), ('FAQ', 'faq')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def render_editorial(
    item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]
) -> str:
    slug = item['slug']
    name = item['name'].lower()
    if 'faq' in slug or 'faq' in name or 'questions-set-in-serif' in slug:
        return _editorial_faq(item, t, brand, fl)
    if 'quote' in slug or 'quote' in name:
        return _editorial_quote(item, t, brand, fl)
    if 'lightbox' in slug or 'lightbox' in name:
        return _editorial_lightbox(item, t, brand, fl)

    body = nav(
        t,
        brand,
        [('Work', 'work'), ('Services', 'services'), ('Say hello', 'contact')],
        cta_label='Start a project',
        cta_href='#contact',
    )
    body += (
        f'<section class="hero" id="hero" data-purl-section="hero"><div class="wrap hero-split">'
        f'<div><p class="eyebrow">Independent studio</p>'
        f'<h1>{esc(brand)} makes identities that refuse to blend in</h1>'
        f'<p class="lede">We partner with {esc(fl["audience"])} on brand systems, digital homes and launches that feel inevitable from the first look.</p>'
        f'<div class="actions"><a class="cta-main" href="#contact">Start a project</a>'
        f'<a class="link-quiet" href="#work">See selected work</a></div>'
        f'<div class="proof">{avatar_group(t, brand)}<span><strong>40+ teams</strong> trusted us with their next chapter</span></div>'
        f'</div><div class="art-frame">{art_img(t, "editorial", f"{brand} editorial artwork")}</div>'
        f'</div></section>'
    )
    projects = [
        ('Northstar', 'Identity · Digital', 'A calm fintech brand with a sharper point of view.'),
        ('Fieldnote', 'Naming · Editorial', 'A field journal for teams who think in public.'),
        (
            'Harbor Works',
            'Strategy · Website',
            'A studio site that finally sounds like its makers.',
        ),
    ]
    project_cards = ''.join(
        f'<article class="card">'
        f'<div class="product-media">{art_img(t, "product", f"{title} project artwork", seed=t["seed"] + index)}</div>'
        f'<h3>{esc(title)}</h3><p><strong>{esc(meta)}</strong></p><p>{esc(desc)}</p></article>'
        for index, (title, meta, desc) in enumerate(projects)
    )
    body += (
        f'<section class="section" id="work" data-purl-section="work"><div class="wrap">'
        f'{section_head("Selected work", "Recent identities and digital homes", "A few projects that show how strategy, type and motion come together.")}'
        f'<div class="project-grid">{project_cards}</div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="services" data-purl-section="services"><div class="wrap">'
        f'{section_head("Services", "What we do best", "Small senior team, clear process and work that holds up after launch.")}'
        f'{cards_grid([{"icon": "01", "title": "Brand strategy", "body": "Positioning, naming and a voice that gives every design decision a reason."}, {"icon": "02", "title": "Visual identity", "body": "Type, color, art direction and a flexible system built to be used, not framed."}, {"icon": "03", "title": "Digital design", "body": "Editorial sites and product surfaces with motion that supports the story."}])}'
        f'</div></section>'
    )
    body += quote_block(
        f'{brand} found the one idea we had been circling for years, then built a system our whole team can actually use.',
        'Mina Park',
        'Founder, Fieldnote',
    )
    body += (
        '<section class="section" id="contact" data-purl-section="contact"><div class="wrap">'
        '<div class="card" style="text-align:center;padding:44px">'
        '<p class="eyebrow">Next project</p><h2>Have something worth making?</h2>'
        '<p style="max-width:560px;margin:0 auto 22px">Tell us what you are building and where it feels stuck. We reply to every serious note within two working days.</p>'
        '<a class="cta-main" href="#top">Start a project</a>'
        '</div></div></section>'
    )
    body += footer(
        t,
        brand,
        f'{brand} is an independent studio for {fl["audience"]}.',
        [('Work', 'work'), ('Services', 'services'), ('Say hello', 'contact')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def _editorial_quote(
    item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]
) -> str:
    body = nav(
        t,
        brand,
        [('Notes', 'notes'), ('Say hello', 'contact')],
        cta_label='Start a project',
        cta_href='#contact',
    )
    body += (
        f'<section class="hero" data-purl-section="hero"><div class="wrap">'
        f'<div class="quote"><p class="eyebrow">A note from a founder</p>'
        f'<h1>“They gave us the courage to say less, and the system to say it beautifully.”</h1>'
        f'<p><strong>Mina Park</strong> · Founder, Fieldnote</p></div>'
        f'<div class="art-frame hero-art">{art_img(t, "editorial", f"{brand} editorial portrait")}</div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="notes" data-purl-section="notes"><div class="wrap">'
        f'{section_head("Notes", "What changed after the rebrand", "A short look at the decisions behind the work, not just the finished screens.")}'
        f'{cards_grid([{"icon": "01", "title": "A quieter voice", "body": "We removed the adjectives and let the product speak through plain, confident sentences."}, {"icon": "02", "title": "One clear accent", "body": "A single burgundy carries every action, so the eye always knows where to go next."}, {"icon": "03", "title": "Room to breathe", "body": "Wider margins and a slower rhythm make the work feel considered instead of crowded."}])}'
        f'</div></section>'
    )
    body += stats_band(
        [
            ('2 weeks', 'To first direction'),
            ('3 rounds', 'Of focused review'),
            ('48%', 'More qualified leads'),
            ('1 system', 'Across every channel'),
        ]
    )
    body += (
        f'<section class="section" id="contact" data-purl-section="contact"><div class="wrap"><div class="quote">'
        f'<h2>Bring {esc(brand)} into your next chapter</h2>'
        f'<p style="max-width:540px;margin:0 auto 22px">A short note is enough. Tell us what is changing and when it needs to be live.</p>'
        f'<a class="cta-main" href="#top">Start a project</a>'
        f'</div></div></section>'
    )
    body += footer(
        t,
        brand,
        f'{brand} is an independent studio for {fl["audience"]}.',
        [('Notes', 'notes'), ('Say hello', 'contact')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def _editorial_faq(item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]) -> str:
    body = nav(
        t,
        brand,
        [('Questions', 'faq'), ('Studio', 'studio'), ('Say hello', 'contact')],
        cta_label='Start a project',
        cta_href='#contact',
    )
    body += (
        f'<section class="hero" id="studio" data-purl-section="hero"><div class="wrap hero-split">'
        f'<div><p class="eyebrow">An editorial FAQ</p><h1>Questions, set in serif</h1>'
        f'<p class="lede">Everything clients usually ask before we begin, written plainly and set with room to breathe.</p>'
        f'<div class="actions"><a class="cta-main" href="#contact">Start a project</a></div>'
        f'<div class="art-frame hero-art">{art_img(t, "editorial", f"{brand} editorial still life")}</div></div>'
        f'<div class="card"><h2>At a glance</h2><p>Projects usually run four to eight weeks. We take on two at a time, work directly with founders and keep the process light.</p>'
        f'<div class="spec-row"><span class="spec">4–8 weeks</span><span class="spec">Two slots per quarter</span><span class="spec">Senior team only</span></div></div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="faq" data-purl-section="faq"><div class="wrap">'
        f'{section_head("FAQ", "Frequently asked, plainly answered", "The short version of how we work, what we need and what you receive.")}'
        f'{faq_list([("How do we start?", "Send a short note with what is changing and when it needs to launch. We reply within two working days with a clear next step."), ("What does a project include?", "Strategy, identity and the core digital surfaces, plus a short guide that helps your team keep the system coherent."), ("How long does it take?", "Most projects run four to eight weeks depending on scope. We agree the rhythm before anything begins."), ("Do you work with in-house teams?", "Often. We pair with designers and developers early so the handoff is a continuation, not a cliff."), ("What do you need from us?", "A decision-maker in the room, honest feedback and enough access to understand the real work.")])}'
        f'</div></section>'
    )
    body += (
        '<section class="section" id="contact" data-purl-section="contact"><div class="wrap"><div class="card" style="text-align:center;padding:44px">'
        '<p class="eyebrow">Still curious?</p><h2>Ask us anything else</h2>'
        '<p style="max-width:520px;margin:0 auto 22px">If your question is not here, send it over. We would rather answer honestly than pitch quickly.</p>'
        '<a class="cta-main" href="#top">Start a project</a>'
        '</div></div></section>'
    )
    body += footer(
        t,
        brand,
        f'{brand} is an independent studio for {fl["audience"]}.',
        [('Questions', 'faq'), ('Studio', 'studio'), ('Say hello', 'contact')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)


def _editorial_lightbox(
    item: dict[str, Any], t: dict[str, Any], brand: str, fl: dict[str, str]
) -> str:
    body = nav(
        t,
        brand,
        [('Work', 'work'), ('Details', 'details'), ('Say hello', 'contact')],
        cta_label='Start a project',
        cta_href='#contact',
    )
    body += (
        f'<section class="hero" data-purl-section="hero"><div class="wrap hero-split">'
        f'<div><p class="eyebrow">Editorial product page</p><h1>A closer look at {esc(brand)}</h1>'
        f'<p class="lede">An image-led story with a lightbox moment built into the hero, so the work gets the room it deserves.</p>'
        f'<div class="actions"><a class="cta-main" href="#contact">Start a project</a>'
        f'<a class="link-quiet" href="#work">See selected work</a></div>'
        f'<div class="spec-row"><span class="spec">Art direction</span><span class="spec">Editorial layout</span><span class="spec">Lightbox detail</span></div>'
        f'</div>'
        f'<div class="modal-card"><div class="art-frame">{art_img(t, "editorial", f"{brand} featured frame")}</div>'
        f'<p style="margin:14px 0 0;font-size:var(--fs-sm)"><strong>Frame 04</strong> · A quiet room, one strong gesture and a palette that lets the work speak.</p></div>'
        f'</div></section>'
    )
    cards = ''.join(
        f'<article class="card"><div class="product-media">{art_img(t, "product", f"{brand} frame {index + 1}", seed=t["seed"] + index)}</div>'
        f'<h3>{esc(title)}</h3><p>{esc(desc)}</p></article>'
        for index, (title, desc) in enumerate(
            [
                ('Frame 01', 'A still life that sets the tone before a word is read.'),
                ('Frame 02', 'Close detail, honest material and a calm crop.'),
                ('Frame 03', 'A final wide shot that leaves room to imagine the rest.'),
            ]
        )
    )
    body += (
        f'<section class="section" id="work" data-purl-section="work"><div class="wrap">'
        f'{section_head("Selected frames", "A story told in three looks", "Each image carries one idea, with captions that add context without stealing the scene.")}'
        f'<div class="project-grid">{cards}</div>'
        f'</div></section>'
    )
    body += (
        f'<section class="section" id="details" data-purl-section="details"><div class="wrap">'
        f'{section_head("Details", "The small decisions behind the frame", "Lighting, crop and pacing are chosen together so the sequence feels inevitable.")}'
        f'{cards_grid([{"icon": "01", "title": "One gesture", "body": "Each frame has a single focal point, so the eye lands before it wanders."}, {"icon": "02", "title": "Room around it", "body": "Generous margins let the subject breathe and make the page feel editorial."}, {"icon": "03", "title": "A quiet caption", "body": "Short notes add context and never compete with the image they describe."}])}'
        f'</div></section>'
    )
    body += (
        '<section class="section" id="contact" data-purl-section="contact"><div class="wrap"><div class="card" style="text-align:center;padding:44px">'
        '<p class="eyebrow">Next frame</p><h2>Have a story worth framing?</h2>'
        '<p style="max-width:540px;margin:0 auto 22px">Tell us what you are launching and the feeling you want people to keep.</p>'
        '<a class="cta-main" href="#top">Start a project</a>'
        '</div></div></section>'
    )
    body += footer(
        t,
        brand,
        f'{brand} is an independent studio for {fl["audience"]}.',
        [('Work', 'work'), ('Details', 'details'), ('Say hello', 'contact')],
    )
    return page(t, f'{brand} — {item["name"]}', item['description'], body)
