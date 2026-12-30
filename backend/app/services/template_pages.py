"""High-quality built-in page templates.

Each builder returns a complete, self-contained HTML page with inline SVG
artwork, semantic landmarks, accessible forms and a compact design system.
"""

from __future__ import annotations

from html import escape

from app.services.template_kit import (
    PALETTES,
    art_abstract,
    art_article,
    art_avatar,
    art_coffee,
    art_dashboard,
    art_portfolio,
    art_pricing,
    art_product,
    art_signup,
    art_ui,
    base_css,
    document,
    img,
)


def _header(
    brand: str,
    mark: str,
    nav: list[tuple[str, str]],
    cta: tuple[str, str] | None = None,
) -> str:
    links = ''.join(f'<a href="{href}">{escape(label)}</a>' for label, href in nav)
    if cta:
        links += f'<a class="nav-cta" href="{cta[1]}">{escape(cta[0])}</a>'
    return (
        '<header class="site-header" data-purl-section="header">'
        '<div class="container header-inner">'
        f'<a class="brand" href="#main"><span class="brand-mark" aria-hidden="true">{escape(mark)}</span>{escape(brand)}</a>'
        f'<nav class="nav" aria-label="Primary navigation">{links}</nav>'
        '</div>'
        '</header>'
    )


def _footer(
    brand: str,
    mark: str,
    blurb: str,
    columns: list[tuple[str, list[tuple[str, str]]]],
    bottom: str,
) -> str:
    cols = ''
    for title, links in columns:
        items = ''.join(f'<li><a href="{href}">{escape(label)}</a></li>' for label, href in links)
        cols += f'<div><h2>{escape(title)}</h2><ul>{items}</ul></div>'
    return (
        '<footer class="site-footer" data-purl-section="footer">'
        '<div class="container">'
        '<div class="footer-grid">'
        f'<div><a class="brand" href="#main"><span class="brand-mark" aria-hidden="true">{escape(mark)}</span>{escape(brand)}</a>'
        f'<p class="small" style="margin-top: 12px">{escape(blurb)}</p></div>'
        f'{cols}'
        '</div>'
        f'<div class="footer-bottom"><span>{escape(bottom)}</span><span>{escape(brand)}</span></div>'
        '</div>'
        '</footer>'
    )


def _page(
    *,
    title: str,
    description: str,
    palette: dict[str, str],
    body: str,
    extra_css: str = '',
    body_attrs: str = '',
    display_font: str = 'Georgia, "Times New Roman", serif',
    body_font: str = 'system-ui, -apple-system, "Segoe UI", sans-serif',
) -> str:
    css = base_css(palette, display_font=display_font, body_font=body_font) + extra_css
    return document(
        title=title,
        description=description,
        lang='en',
        css=css,
        body=body,
        body_attrs=body_attrs,
        theme_color=palette['bg'],
    )


# ── Page templates ───────────────────────────────────────────────────────────


def render_saas_landing() -> str:
    p = PALETTES['warm']
    css = """
    .price { margin-bottom: 12px; font-size: 44px; line-height: 1.1; }
    .price span { font-size: 14px; font-weight: 400; color: var(--muted); }
    .feature-media { margin: -24px -24px 20px; overflow: hidden; border-bottom: 1px solid var(--line); border-radius: 12px 12px 0 0; background: var(--soft); }
    .feature-media img { width: 100%; height: auto; }
    .price-card.featured { border-color: var(--primary); background: var(--soft); }
    .step-number { margin: 0 0 8px; font-family: var(--display); font-size: 32px; line-height: 1; color: var(--primary); }
    .logo-row { display: flex; flex-wrap: wrap; gap: 12px 28px; margin-top: 24px; font-size: 14px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); }
    .proof-grid { align-items: center; }
    """
    body = (
        _header(
            'Ledgerly',
            'L',
            [('Product', '#product'), ('Features', '#features'), ('Pricing', '#pricing'), ('Customers', '#proof')],
            ('Start free trial', '#signup'),
        )
        + '<main id="main">'
        '<section class="hero" id="product" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        '<p class="eyebrow">Finance operations platform</p>'
        '<h1>Close the month while the coffee is still warm.</h1>'
        '<p class="lead">Ledgerly connects your bank feeds, invoices and approvals in one calm workspace, so your team stops chasing spreadsheets and starts explaining the numbers.</p>'
        '<div class="hero-actions">'
        '<a class="button" href="#signup">Start free trial</a>'
        '<a class="text-link" href="#features">See how it works</a>'
        '</div>'
        '<div class="metrics">'
        '<div class="metric"><strong>6 hrs</strong><span>Average close time</span></div>'
        '<div class="metric"><strong>99.98%</strong><span>Platform uptime</span></div>'
        '<div class="metric"><strong>1,200+</strong><span>Finance teams onboard</span></div>'
        '</div>'
        '</div>'
        f'<div class="media">{img(art_ui(p), "Ledgerly close dashboard with reconciliation progress and cash chart", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section" id="features" data-purl-section="features">'
        '<div class="container">'
        '<p class="eyebrow">Built for modern finance</p>'
        '<h2>One source of truth for every close.</h2>'
        '<p class="lead">Replace the month-end scramble with a repeatable workflow your whole company can see.</p>'
        '<div class="grid grid-3" style="margin-top: 32px">'
        f'<article class="card"><div class="feature-media">{img(art_abstract(p, 0), "Abstract illustration of connected accounts", 640, 420)}</div><h3>Automated reconciliations</h3><p>Match transactions across banks, cards and payment processors every morning, not every quarter.</p></article>'
        f'<article class="card"><div class="feature-media">{img(art_abstract(p, 1), "Abstract illustration of an audit trail", 640, 420)}</div><h3>Audit-ready trail</h3><p>Every adjustment carries an owner, a timestamp and a note, so reviewers stop digging through inboxes.</p></article>'
        f'<article class="card"><div class="feature-media">{img(art_abstract(p, 2), "Abstract illustration of a live cash view", 640, 420)}</div><h3>Real-time cash view</h3><p>See runway, upcoming bills and overdue invoices on one screen before the board asks.</p></article>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" id="how" data-purl-section="how">'
        '<div class="container">'
        '<p class="eyebrow">How it works</p>'
        '<h2>Three steps to a calmer close.</h2>'
        '<div class="grid grid-3" style="margin-top: 32px">'
        '<div><p class="step-number">01</p><h3>Connect your accounts</h3><p>Link banks, billing tools and payroll in a guided setup that takes about ten minutes.</p></div>'
        '<div><p class="step-number">02</p><h3>Review exceptions</h3><p>Ledgerly clears the routine matches and flags only the transactions that need a human decision.</p></div>'
        '<div><p class="step-number">03</p><h3>Share the close</h3><p>Export a board-ready summary or schedule it to arrive in every stakeholder inbox.</p></div>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="proof" data-purl-section="proof">'
        '<div class="container">'
        '<div class="grid grid-2 proof-grid">'
        '<div>'
        '<p class="eyebrow">Customer story</p>'
        '<h2>“We went from a nine-day close to a single afternoon.”</h2>'
        '<p class="lead">Maya Chen, Controller at Northwind Studio, cut manual reconciliation by 78% in her first month with Ledgerly.</p>'
        '<blockquote class="quote"><p>“The team finally trusts the numbers without asking for one more spreadsheet.”</p><cite>Maya Chen · Controller, Northwind Studio</cite></blockquote>'
        '<div class="logo-row" aria-label="Trusted by finance teams"><span>Northwind</span><span>Bramble</span><span>Kiteworks</span><span>Fieldnote</span></div>'
        '</div>'
        f'<div class="media">{img(art_dashboard(p), "Ledgerly reporting view with charts and recent activity", 640, 420)}</div>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" id="pricing" data-purl-section="pricing">'
        '<div class="container">'
        '<p class="eyebrow">Pricing</p>'
        '<h2>Simple pricing for every stage.</h2>'
        '<p class="lead">Every plan includes unlimited viewers, audit history and email support.</p>'
        '<div class="grid grid-3" style="margin-top: 32px">'
        '<article class="card price-card"><h3>Starter</h3><h3 class="price">$49 <span>/ month</span></h3><ul class="check-list"><li>Up to 3 connected accounts</li><li>Monthly close checklist</li><li>CSV and PDF exports</li></ul><a class="button secondary" href="#signup">Choose Starter</a></article>'
        '<article class="card price-card featured"><p class="pill">Most popular</p><h3>Growth</h3><h3 class="price">$149 <span>/ month</span></h3><ul class="check-list"><li>Unlimited accounts</li><li>Approval workflows</li><li>Board-ready reports</li><li>Priority support</li></ul><a class="button" href="#signup">Choose Growth</a></article>'
        '<article class="card price-card"><h3>Scale</h3><h3 class="price">$399 <span>/ month</span></h3><ul class="check-list"><li>Multiple entities</li><li>Custom roles and SSO</li><li>Dedicated onboarding</li></ul><a class="button secondary" href="#signup">Choose Scale</a></article>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="signup" data-purl-section="cta">'
        '<div class="container">'
        '<div class="cta-band">'
        '<h2>Ready to close faster?</h2>'
        '<p>Start a 14-day trial with your own data. No credit card, no implementation fee.</p>'
        '<div class="hero-actions" style="justify-content: center; margin-top: 0">'
        '<a class="button" href="mailto:hello@ledgerly.example">Start free trial</a>'
        '<a class="text-link" href="mailto:hello@ledgerly.example">Talk to sales</a>'
        '</div>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Ledgerly',
            'L',
            'Calm, accurate month-end close for finance teams.',
            [
                ('Product', [('Features', '#features'), ('How it works', '#how'), ('Pricing', '#pricing')]),
                ('Company', [('Customers', '#proof'), ('Email us', 'mailto:hello@ledgerly.example'), ('Status', '#main')]),
                ('Resources', [('Close checklist', '#how'), ('Security', '#features'), ('Journal', '#proof')]),
            ],
            '© 2026 Ledgerly, Inc.',
        )
    )
    return _page(
        title='Ledgerly — Close the month in hours, not weeks',
        description='Ledgerly connects bank feeds, invoices and approvals so finance teams close the month in one calm afternoon.',
        palette=p,
        body=body,
        extra_css=css,
    )


def render_analytics_dashboard() -> str:
    p = PALETTES['blue']
    css = """
    .app-shell { display: grid; grid-template-columns: 240px minmax(0, 1fr); min-height: 100vh; }
    .app-sidebar { padding: 24px; background: var(--ink); color: var(--surface); }
    .app-sidebar .brand { color: var(--surface); margin-bottom: 28px; }
    .app-sidebar .brand-mark { background: var(--primary); color: var(--surface); }
    .side-nav { display: grid; gap: 4px; }
    .side-nav a { padding: 10px 12px; border-radius: 8px; font-size: 14px; color: var(--soft); }
    .side-nav a:hover, .side-nav a:focus-visible, .side-nav a[aria-current="page"] { background: var(--primary); color: var(--surface); }
    .app-main { min-width: 0; padding: 24px 32px 48px; }
    .topbar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; margin-bottom: 24px; }
    .topbar h1 { margin: 0; font-size: 32px; }
    .topbar-actions { display: flex; flex-wrap: wrap; gap: 12px; }
    .kpi { display: grid; gap: 16px; grid-template-columns: repeat(4, minmax(0, 1fr)); margin-bottom: 24px; }
    .kpi .card { padding: 20px; }
    .kpi strong { display: block; margin: 4px 0; font-family: var(--display); font-size: 32px; line-height: 1.1; color: var(--ink); }
    .dashboard-grid { display: grid; gap: 20px; grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); align-items: start; }
    .chart-card img { width: 100%; height: auto; border-radius: 8px; }
    .feed { list-style: none; padding: 0; margin: 0; }
    .feed li { display: flex; gap: 12px; padding: 12px 0; border-bottom: 1px solid var(--line); color: var(--muted); }
    .feed li:last-child { border-bottom: 0; }
    .feed strong { display: block; color: var(--ink); }
    .table-card { margin-top: 20px; }
    .status { display: inline-flex; padding: 2px 8px; border-radius: 999px; background: var(--soft); color: var(--ink); font-size: 12px; font-weight: 600; }
    .filter-row { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
    .filter-row a { padding: 6px 12px; border: 1px solid var(--line); border-radius: 999px; font-size: 14px; color: var(--muted); }
    .filter-row a[aria-current="true"] { border-color: var(--primary); background: var(--soft); color: var(--ink); }
    @media (max-width: 900px) {
      .app-shell { grid-template-columns: minmax(0, 1fr); }
      .app-sidebar { padding: 16px 18px; }
      .app-sidebar .brand { margin-bottom: 12px; }
      .side-nav { display: flex; flex-wrap: wrap; gap: 6px; }
      .kpi { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .dashboard-grid { grid-template-columns: minmax(0, 1fr); }
    }
    @media (max-width: 480px) {
      .app-main { padding: 18px 18px 36px; }
      .kpi { grid-template-columns: minmax(0, 1fr); }
    }
    """
    rows = [
        ('Northwind Studio', 'Growth', '$4,820', 'Paid', 'Mar 12'),
        ('Bramble Labs', 'Scale', '$12,400', 'Paid', 'Mar 11'),
        ('Kiteworks', 'Growth', '$4,820', 'Pending', 'Mar 10'),
        ('Fieldnote', 'Starter', '$1,240', 'Paid', 'Mar 09'),
        ('Morrow Coffee', 'Growth', '$4,820', 'Overdue', 'Mar 07'),
    ]
    table_rows = ''.join(
        f'<tr><td><strong>{name}</strong></td><td>{plan}</td><td>{amount}</td><td><span class="status">{status}</span></td><td>{date}</td></tr>'
        for name, plan, amount, status, date in rows
    )
    body = (
        '<div class="app-shell">'
        '<aside class="app-sidebar" data-purl-section="sidebar">'
        '<a class="brand" href="#main"><span class="brand-mark" aria-hidden="true">P</span>Pulseboard</a>'
        '<nav class="side-nav" aria-label="Dashboard navigation">'
        '<a href="#overview" aria-current="page">Overview</a>'
        '<a href="#revenue">Revenue</a>'
        '<a href="#activity">Activity</a>'
        '<a href="#customers">Customers</a>'
        '<a href="#reports">Reports</a>'
        '</nav>'
        '</aside>'
        '<div class="app-main">'
        '<header class="topbar" data-purl-section="header">'
        '<div><p class="eyebrow">Workspace / Overview</p><h1 id="overview">Good morning, Ana</h1></div>'
        '<div class="topbar-actions">'
        '<label class="sr-only" for="period">Reporting period</label>'
        '<select id="period"><option>Last 30 days</option><option>Last 90 days</option><option>This year</option></select>'
        '<a class="button" href="#reports">Export report</a>'
        '</div>'
        '</header>'
        '<main id="main">'
        '<section id="revenue" data-purl-section="kpis" aria-label="Key metrics">'
        '<div class="kpi">'
        '<div class="card"><p class="small">Monthly recurring revenue</p><strong>$48,290</strong><p class="small">+12.4% vs last month</p></div>'
        '<div class="card"><p class="small">Active customers</p><strong>1,284</strong><p class="small">+86 this month</p></div>'
        '<div class="card"><p class="small">Net revenue retention</p><strong>112%</strong><p class="small">Target 108%</p></div>'
        '<div class="card"><p class="small">Average deal size</p><strong>$620</strong><p class="small">+4.1% vs last month</p></div>'
        '</div>'
        '</section>'
        '<section class="dashboard-grid" id="activity" data-purl-section="charts">'
        f'<div class="card chart-card"><h2>Revenue trend</h2><p class="small">Recurring revenue by week</p>{img(art_dashboard(p), "Bar chart showing weekly recurring revenue growth", 640, 420)}</div>'
        '<div class="card"><h2>Recent activity</h2>'
        '<ul class="feed">'
        '<li><span aria-hidden="true">●</span><div><strong>Bramble Labs upgraded to Scale</strong><span class="small">12 minutes ago</span></div></li>'
        '<li><span aria-hidden="true">●</span><div><strong>Invoice #1042 was paid</strong><span class="small">48 minutes ago</span></div></li>'
        '<li><span aria-hidden="true">●</span><div><strong>Kiteworks added 3 seats</strong><span class="small">2 hours ago</span></div></li>'
        '<li><span aria-hidden="true">●</span><div><strong>Weekly digest sent to 6 admins</strong><span class="small">Yesterday</span></div></li>'
        '</ul>'
        '</div>'
        '</section>'
        '<section class="card table-card" id="customers" data-purl-section="table">'
        '<h2>Customer accounts</h2>'
        '<div class="filter-row" aria-label="Account filters"><a href="#customers" aria-current="true">All accounts</a><a href="#customers">Paid</a><a href="#customers">Pending</a><a href="#customers">Overdue</a></div>'
        '<div class="table-wrap" tabindex="0" role="region" aria-label="Customer accounts table"><table><caption>Recent customer invoices and payment status</caption>'
        '<thead><tr><th scope="col">Customer</th><th scope="col">Plan</th><th scope="col">Amount</th><th scope="col">Status</th><th scope="col">Due</th></tr></thead>'
        f'<tbody>{table_rows}</tbody></table></div>'
        '</section>'
        '<section class="section-tight" id="reports" data-purl-section="cta">'
        '<div class="cta-band"><h2>Share the weekly numbers automatically.</h2><p>Schedule a report for every Monday at 8:00 and keep the whole team aligned.</p><a class="button" href="mailto:team@pulseboard.example">Export report</a></div>'
        '</section>'
        '</main>'
        '</div>'
        '</div>'
    )
    return _page(
        title='Pulseboard — Revenue analytics dashboard',
        description='A clear analytics workspace with recurring revenue, customer activity and exportable reports.',
        palette=p,
        body=body,
        extra_css=css,
    )


def render_pricing_page() -> str:
    p = PALETTES['forest']
    css = """
    .price { margin-bottom: 12px; font-size: 44px; line-height: 1.1; }
    .price span { font-size: 14px; font-weight: 400; color: var(--muted); }
    .price-card.featured { border-color: var(--primary); background: var(--soft); }
    .billing-toggle { display: inline-flex; flex-wrap: wrap; gap: 8px; padding: 4px; border: 1px solid var(--line); border-radius: 999px; background: var(--surface); }
    .billing-toggle button { min-height: 44px; padding: 8px 16px; border: 0; border-radius: 999px; background: transparent; color: var(--muted); cursor: pointer; }
    .billing-toggle button[aria-pressed="true"] { background: var(--primary); color: var(--surface); }
    .hero-center { max-width: 720px; margin: 0 auto; text-align: center; }
    .hero-center .hero-actions { justify-content: center; }
    .faq-layout { display: grid; gap: 32px; grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr); align-items: start; }
    .comparison { margin-top: 24px; }
    @media (max-width: 900px) { .faq-layout { grid-template-columns: minmax(0, 1fr); } }
    """
    body = (
        _header(
            'Ledgerly',
            'L',
            [('Product', '#plans'), ('Compare', '#compare'), ('Questions', '#faq')],
            ('Start free', '#plans'),
        )
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container">'
        '<div class="hero-center">'
        '<p class="eyebrow">Pricing</p>'
        '<h1>Plans that grow with your close.</h1>'
        '<p class="lead">Start with the essentials, upgrade when your team needs approvals and multi-entity reporting. Every plan includes a 14-day trial.</p>'
        '<div class="hero-actions">'
        '<a class="button" href="#plans">Start free</a>'
        '<a class="text-link" href="#compare">Compare plans</a>'
        '</div>'
        '<div class="billing-toggle" role="group" aria-label="Billing period" style="margin-top: 20px">'
        '<button type="button" aria-pressed="true">Monthly</button>'
        '<button type="button" aria-pressed="false">Annual · save 20%</button>'
        '</div>'
        '</div>'
        f'<div class="media" style="max-width: 640px; margin: 32px auto 0">{img(art_pricing(p), "Illustration of three pricing tiers", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="plans" data-purl-section="pricing">'
        '<div class="container">'
        '<div class="grid grid-3">'
        '<article class="card price-card"><h2>Starter</h2><h3 class="price">$29 <span>/ month</span></h3><p class="small">For solo bookkeepers and small studios.</p><ul class="check-list"><li>3 connected accounts</li><li>Monthly close checklist</li><li>CSV and PDF exports</li><li>Email support</li></ul><a class="button secondary" href="#compare">Choose Starter</a></article>'
        '<article class="card price-card featured"><p class="pill">Best value</p><h2>Growth</h2><h3 class="price">$89 <span>/ month</span></h3><p class="small">For teams closing every month together.</p><ul class="check-list"><li>Unlimited accounts</li><li>Approval workflows</li><li>Board-ready reports</li><li>Priority support</li></ul><a class="button" href="#compare">Choose Growth</a></article>'
        '<article class="card price-card"><h2>Scale</h2><h3 class="price">$249 <span>/ month</span></h3><p class="small">For finance teams with multiple entities.</p><ul class="check-list"><li>Multi-entity consolidation</li><li>Custom roles and SSO</li><li>Dedicated onboarding</li><li>99.9% uptime agreement</li></ul><a class="button secondary" href="#compare">Choose Scale</a></article>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" id="compare" data-purl-section="comparison">'
        '<div class="container">'
        '<p class="eyebrow">Compare</p>'
        '<h2>Everything side by side.</h2>'
        '<div class="table-wrap comparison" tabindex="0" role="region" aria-label="Plan comparison table"><table><caption>Feature comparison across Starter, Growth and Scale plans</caption>'
        '<thead><tr><th scope="col">Feature</th><th scope="col">Starter</th><th scope="col">Growth</th><th scope="col">Scale</th></tr></thead>'
        '<tbody>'
        '<tr><td>Connected accounts</td><td>3</td><td>Unlimited</td><td>Unlimited</td></tr>'
        '<tr><td>Approval workflows</td><td>—</td><td>Included</td><td>Custom</td></tr>'
        '<tr><td>Board reports</td><td>Basic</td><td>Included</td><td>White-label</td></tr>'
        '<tr><td>SSO and roles</td><td>—</td><td>—</td><td>Included</td></tr>'
        '<tr><td>Support</td><td>Email</td><td>Priority</td><td>Dedicated</td></tr>'
        '</tbody></table></div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="faq" data-purl-section="faq">'
        '<div class="container faq-layout">'
        '<div><p class="eyebrow">Questions</p><h2>Answers before you commit.</h2><p class="lead">Still deciding? Write to <a class="text-link" href="mailto:hello@ledgerly.example">hello@ledgerly.example</a> and a real person will reply.</p></div>'
        '<div class="faq-list">'
        '<details><summary>Can I switch plans later?</summary><p>Yes. Upgrades take effect immediately and downgrades apply at the next billing date.</p></details>'
        '<details><summary>Is there a setup fee?</summary><p>No. Guided onboarding is included on Growth and Scale, and Starter has a self-serve checklist.</p></details>'
        '<details><summary>What happens after the trial?</summary><p>You choose a plan or cancel from billing settings. We never charge without confirmation.</p></details>'
        '<details><summary>Do you offer annual billing?</summary><p>Annual billing saves 20% and can be paid by card or invoice.</p></details>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Ledgerly',
            'L',
            'Simple pricing for accurate month-end close.',
            [
                ('Plans', [('Starter', '#plans'), ('Growth', '#plans'), ('Scale', '#plans')]),
                ('Product', [('Compare', '#compare'), ('Questions', '#faq'), ('Email us', 'mailto:hello@ledgerly.example')]),
                ('Company', [('Privacy', '#main'), ('Terms', '#main'), ('Status', '#main')]),
            ],
            '© 2026 Ledgerly, Inc.',
        )
    )
    return _page(
        title='Ledgerly — Pricing and plans',
        description='Compare Ledgerly plans for month-end close, approvals and multi-entity reporting. Start a 14-day trial.',
        palette=p,
        body=body,
        extra_css=css,
    )


def render_signup_form() -> str:
    p = PALETTES['plum']
    css = """
    .auth-shell { display: grid; grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr); min-height: calc(100vh - 73px); }
    .auth-aside { padding: 48px; background: var(--primary); color: var(--surface); display: flex; flex-direction: column; justify-content: space-between; gap: 32px; }
    .auth-aside h2 { color: var(--surface); }
    .auth-aside p { color: var(--soft); }
    .auth-aside .media { border-color: var(--soft); background: var(--primary-dark); }
    .auth-aside .quote { border-left-color: var(--surface); background: var(--primary-dark); }
    .auth-aside .quote p { color: var(--surface); }
    .auth-aside .quote cite { color: var(--soft); }
    .auth-main { display: flex; align-items: center; padding: 48px 24px; }
    .auth-card { width: 100%; max-width: 480px; margin: 0 auto; padding: 32px; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); box-shadow: 0 1px 2px var(--line); }
    .provider-row { display: grid; gap: 12px; grid-template-columns: repeat(2, minmax(0, 1fr)); margin-bottom: 20px; }
    .provider { display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 44px; padding: 10px 14px; border: 1px solid var(--line); border-radius: 8px; background: var(--surface); color: var(--ink); font-weight: 600; cursor: pointer; }
    .provider:hover, .provider:focus-visible { border-color: var(--primary); color: var(--primary); }
    .form-row { display: grid; gap: 16px; grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .error-field input { border-color: var(--primary); }
    .auth-footer { margin-top: 20px; text-align: center; }
    @media (max-width: 900px) {
      .auth-shell { grid-template-columns: minmax(0, 1fr); }
      .auth-aside { padding: 32px 24px; }
      .auth-main { padding: 32px 18px 48px; }
    }
    @media (max-width: 480px) { .form-row, .provider-row { grid-template-columns: minmax(0, 1fr); } }
    """
    body = (
        _header('Ledgerly', 'L', [('Pricing', '#main'), ('Security', '#main'), ('Help', 'mailto:hello@ledgerly.example')])
        + '<main id="main" class="auth-shell">'
        '<aside class="auth-aside" data-purl-section="brand-panel">'
        '<div>'
        '<p class="eyebrow" style="color: var(--soft)">Start your trial</p>'
        '<h2>Close the books with a team that stays calm.</h2>'
        '<p>Join 1,200+ finance teams who replaced month-end spreadsheets with one shared workspace.</p>'
        f'<div class="media">{img(art_signup(p), "Illustration of a secure account setup", 640, 420)}</div>'
        '</div>'
        '<blockquote class="quote"><p>“We were live before lunch and closed our first month in six hours.”</p><cite>Maya Chen · Northwind Studio</cite></blockquote>'
        '</aside>'
        '<div class="auth-main">'
        '<section class="auth-card" data-purl-section="signup-form" aria-labelledby="signup-title">'
        '<p class="eyebrow">Create account</p>'
        '<h1 id="signup-title" style="font-size: 32px">Start your 14-day trial</h1>'
        '<p>No credit card required. Invite your team later.</p>'
        '<div class="provider-row">'
        '<button class="provider" type="button">Continue with Google</button>'
        '<button class="provider" type="button">Continue with GitHub</button>'
        '</div>'
        '<hr class="divider">'
        '<form action="#signup-title" method="post" novalidate>'
        '<div class="form-row">'
        '<div class="field"><label for="first-name">First name</label><input id="first-name" name="first-name" type="text" autocomplete="given-name" required></div>'
        '<div class="field"><label for="last-name">Last name</label><input id="last-name" name="last-name" type="text" autocomplete="family-name" required></div>'
        '</div>'
        '<div class="field error-field"><label for="work-email">Work email</label><input id="work-email" name="email" type="email" autocomplete="email" aria-describedby="email-help email-error" required><span id="email-help" class="form-note">We use this only for your trial receipt.</span><span id="email-error" class="error-text">Enter a valid work email address.</span></div>'
        '<div class="field"><label for="password">Password</label><input id="password" name="password" type="password" autocomplete="new-password" aria-describedby="password-help" required><span id="password-help" class="form-note">At least 10 characters with a number.</span></div>'
        '<button class="button" type="submit" style="width: 100%">Create account</button>'
        '</form>'
        '<p class="form-note" style="margin-top: 16px">By continuing you agree to our terms and privacy policy.</p>'
        '<p class="auth-footer small">Already have an account? <a class="text-link" href="mailto:hello@ledgerly.example">Sign in</a></p>'
        '</section>'
        '</div>'
        '</main>'
        + _footer(
            'Ledgerly',
            'L',
            'Calm, accurate month-end close for finance teams.',
            [
                ('Product', [('Pricing', '#main'), ('Security', '#main'), ('Status', '#main')]),
                ('Support', [('Help', 'mailto:hello@ledgerly.example'), ('Privacy', '#main'), ('Terms', '#main')]),
            ],
            '© 2026 Ledgerly, Inc.',
        )
    )
    return _page(
        title='Create your Ledgerly account',
        description='Start a 14-day Ledgerly trial with email or single sign-on. No credit card required.',
        palette=p,
        body=body,
        extra_css=css,
    )


def render_portfolio() -> str:
    p = PALETTES['plum']
    css = """
    .intro-grid { display: grid; gap: 40px; grid-template-columns: minmax(0, 1.2fr) minmax(0, 0.8fr); align-items: end; }
    .intro-note { padding-left: 24px; border-left: 2px solid var(--primary); }
    .work-grid { display: grid; gap: 28px; grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .work-card { overflow: hidden; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); box-shadow: 0 1px 2px var(--line); }
    .work-card .media { border: 0; border-radius: 0; border-bottom: 1px solid var(--line); }
    .work-card-body { padding: 24px; }
    .work-card-body h3 { margin-bottom: 8px; }
    .work-meta { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; margin-top: 16px; font-size: 14px; color: var(--muted); }
    .services { display: grid; gap: 20px; grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .service { padding-top: 20px; border-top: 1px solid var(--line); }
    .author { display: flex; align-items: center; gap: 16px; }
    .author img { width: 64px; height: 64px; border-radius: 999px; }
    @media (max-width: 900px) { .intro-grid, .work-grid, .services { grid-template-columns: minmax(0, 1fr); } }
    """
    body = (
        _header(
            'Mira Okada',
            'MO',
            [('Work', '#work'), ('About', '#about'), ('Services', '#services')],
            ('Email studio', 'mailto:mira@okada.example'),
        )
        + '<main id="main">'
        '<section class="hero" data-purl-section="intro">'
        '<div class="container intro-grid">'
        '<div>'
        '<p class="eyebrow">Product designer · Portland</p>'
        '<h1>Calm interfaces for products people use every day.</h1>'
        '<p class="lead">I help early teams turn complicated workflows into clear, welcoming software. Ten years of product design, from first sketch to shipped system.</p>'
        '<div class="hero-actions">'
        '<a class="button" href="mailto:mira@okada.example">Start a project</a>'
        '<a class="text-link" href="#work">View selected work</a>'
        '</div>'
        '</div>'
        '<div class="intro-note"><p class="small" style="margin-bottom: 8px">Currently booking</p><p style="margin: 0">Q3 2026 · two project slots open for product teams in fintech, health and creative tools.</p></div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="work" data-purl-section="work">'
        '<div class="container">'
        '<p class="eyebrow">Selected work</p>'
        '<h2>Recent projects.</h2>'
        '<div class="work-grid" style="margin-top: 28px">'
        f'<article class="work-card"><div class="media">{img(art_portfolio(p, 0), "Ledgerly finance workspace project preview", 640, 440)}</div><div class="work-card-body"><h3>Ledgerly — Close workspace</h3><p>Rebuilt month-end close around exceptions instead of spreadsheets. Reduced setup time from days to minutes.</p><div class="work-meta"><span>Product strategy · UX · UI</span><span>2026</span></div></div></article>'
        f'<article class="work-card"><div class="media">{img(art_portfolio(p, 1), "Fieldnote research app project preview", 640, 440)}</div><div class="work-card-body"><h3>Fieldnote — Research app</h3><p>A mobile-first research journal with offline capture and gentle synthesis prompts for small teams.</p><div class="work-meta"><span>Research · Mobile · Design system</span><span>2025</span></div></div></article>'
        f'<article class="work-card"><div class="media">{img(art_portfolio(p, 2), "Kiteworks onboarding project preview", 640, 440)}</div><div class="work-card-body"><h3>Kiteworks — Onboarding</h3><p>Replaced a fourteen-step setup with one guided path. Activation rose 18% in the first quarter.</p><div class="work-meta"><span>Service design · Prototyping</span><span>2025</span></div></div></article>'
        f'<article class="work-card"><div class="media">{img(art_portfolio(p, 3), "Morrow Coffee subscription project preview", 640, 440)}</div><div class="work-card-body"><h3>Morrow — Subscription flow</h3><p>A warm, editorial ecommerce flow for a small-batch roastery, from first visit to recurring delivery.</p><div class="work-meta"><span>Ecommerce · Art direction</span><span>2024</span></div></div></article>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" id="services" data-purl-section="services">'
        '<div class="container">'
        '<div class="services">'
        '<div class="service"><h3>Product discovery</h3><p>Short, focused research to find the one workflow worth fixing first.</p></div>'
        '<div class="service"><h3>Interface design</h3><p>Flows, prototypes and polished UI that engineers can build without guesswork.</p></div>'
        '<div class="service"><h3>Design systems</h3><p>Reusable tokens and components that keep a growing product coherent.</p></div>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="about" data-purl-section="about">'
        '<div class="container">'
        '<div class="grid grid-2">'
        '<div><p class="eyebrow">About</p><h2>Design that respects attention.</h2><p class="lead">I work best with small teams who care about craft and have a real problem to solve. Every engagement starts with a conversation and ends with something your team can maintain.</p><a class="button secondary" href="mailto:mira@okada.example">Email Mira</a></div>'
        '<blockquote class="quote"><div class="author">' + img(art_avatar(p), 'Portrait of Mira Okada', 160, 160) + '<div><p>“Mira turned a messy admin tool into the calmest part of our day.”</p><cite>Jon Bell · Founder, Fieldnote</cite></div></div></blockquote>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Mira Okada',
            'MO',
            'Product design for calm, useful software.',
            [
                ('Work', [('Ledgerly', '#work'), ('Fieldnote', '#work'), ('Kiteworks', '#work')]),
                ('Studio', [('About', '#about'), ('Services', '#services'), ('Email', 'mailto:mira@okada.example')]),
                ('Elsewhere', [('Journal', '#about'), ('Privacy', '#main'), ('Terms', '#main')]),
            ],
            '© 2026 Mira Okada Studio.',
        )
    )
    return _page(
        title='Mira Okada — Product designer',
        description='Portfolio of Mira Okada, a product designer creating calm interfaces for everyday software.',
        palette=p,
        body=body,
        extra_css=css,
    )


def render_product_page() -> str:
    p = PALETTES['warm']
    css = """
    .product-layout { display: grid; gap: 40px; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); align-items: start; }
    .gallery { display: grid; gap: 12px; }
    .gallery-main { border: 1px solid var(--line); border-radius: 12px; overflow: hidden; background: var(--soft); }
    .gallery-main img { width: 100%; height: auto; }
    .thumbs { display: grid; gap: 12px; grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .thumb { overflow: hidden; border: 1px solid var(--line); border-radius: 8px; background: var(--soft); }
    .thumb img { width: 100%; height: auto; }
    .buy-box h1 { margin-bottom: 12px; }
    .price-row { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; margin: 16px 0; }
    .price-row strong { font-family: var(--display); font-size: 32px; color: var(--ink); }
    .rating { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 20px; font-size: 14px; color: var(--muted); }
    .swatches { display: flex; flex-wrap: wrap; gap: 10px; margin: 8px 0 20px; }
    .swatch { min-height: 44px; padding: 8px 14px; border: 1px solid var(--line); border-radius: 999px; background: var(--surface); color: var(--ink); font-weight: 600; cursor: pointer; }
    .swatch[aria-pressed="true"] { border-color: var(--primary); background: var(--soft); }
    .buy-actions { display: flex; flex-wrap: wrap; gap: 12px; margin: 20px 0; }
    .buy-actions .button { flex: 1 1 180px; }
    .detail-list { margin: 0; padding: 0; list-style: none; }
    .detail-list li { display: flex; justify-content: space-between; gap: 16px; padding: 12px 0; border-bottom: 1px solid var(--line); font-size: 14px; color: var(--muted); }
    .detail-list strong { color: var(--ink); }
    .review-grid { display: grid; gap: 20px; grid-template-columns: repeat(2, minmax(0, 1fr)); margin-top: 24px; }
    .review { padding: 24px; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); }
    .review p { margin-bottom: 12px; }
    .review cite { font-size: 14px; font-style: normal; color: var(--muted); }
    .related { display: grid; gap: 20px; grid-template-columns: repeat(3, minmax(0, 1fr)); margin-top: 24px; }
    .related .card { padding: 0; overflow: hidden; }
    .related .media { border: 0; border-radius: 0; border-bottom: 1px solid var(--line); }
    .related .card-body { padding: 20px; }
    @media (max-width: 900px) { .product-layout, .review-grid, .related { grid-template-columns: minmax(0, 1fr); } }
    """
    body = (
        _header(
            'Morrow',
            'M',
            [('Shop', '#main'), ('Story', '#details'), ('Reviews', '#reviews')],
            ('Cart · 0', '#buy'),
        )
        + '<main id="main">'
        '<div class="container"><nav class="breadcrumb" aria-label="Breadcrumb"><a href="#main">Home</a><span aria-hidden="true">/</span><a href="#main">Shop</a><span aria-hidden="true">/</span><span>Stoneware mug</span></nav></div>'
        '<section class="section-tight" data-purl-section="product">'
        '<div class="container product-layout">'
        '<div class="gallery">'
        f'<div class="gallery-main">{img(art_product(p, "mug"), "Rust-colored stoneware mug with a cream glaze interior", 640, 480)}</div>'
        '<div class="thumbs">'
        f'<div class="thumb">{img(art_product(p, "mug"), "Stoneware mug front view", 640, 480)}</div>'
        f'<div class="thumb">{img(art_product(p, "bag"), "Morrow coffee bag beside the mug", 480, 520)}</div>'
        f'<div class="thumb">{img(art_coffee(p, "cup"), "Fresh pour-over coffee in the mug", 560, 420)}</div>'
        '</div>'
        '</div>'
        '<div class="buy-box" id="buy" data-purl-section="buybox">'
        '<p class="eyebrow">Small-batch ceramics</p>'
        '<h1>Stoneware mug, 12 oz</h1>'
        '<div class="rating"><span aria-hidden="true">★★★★★</span><span>4.9 · 128 reviews</span></div>'
        '<div class="price-row"><strong>$38</strong><span class="pill">In stock</span></div>'
        '<p>Wheel-thrown in small batches with a satin glaze that feels good in the hand. Holds 12 oz and keeps coffee warm through the second cup.</p>'
        '<p class="small" style="margin-bottom: 4px"><strong>Finish</strong></p>'
        '<div class="swatches" role="group" aria-label="Choose a finish">'
        '<button class="swatch" type="button" aria-pressed="true">Clay</button>'
        '<button class="swatch" type="button" aria-pressed="false">Ink</button>'
        '<button class="swatch" type="button" aria-pressed="false">Cream</button>'
        '</div>'
        '<div class="field" style="max-width: 180px"><label for="quantity">Quantity</label><select id="quantity" name="quantity"><option>1</option><option>2</option><option>3</option><option>4</option></select></div>'
        '<div class="buy-actions">'
        '<button class="button" type="button">Add to cart</button>'
        '<button class="button secondary" type="button">Save for later</button>'
        '</div>'
        '<p class="form-note">Free shipping over $40 · 30-day returns · Ships in 2 business days.</p>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="details" data-purl-section="details">'
        '<div class="container">'
        '<div class="grid grid-2">'
        '<div><p class="eyebrow">Details</p><h2>Made to be used every morning.</h2><p class="lead">Each mug is thrown, trimmed and glazed by hand in Portland. Small variations in tone are part of the process.</p></div>'
        '<ul class="detail-list">'
        '<li><span>Capacity</span><strong>12 oz / 355 ml</strong></li>'
        '<li><span>Material</span><strong>Stoneware, lead-free glaze</strong></li>'
        '<li><span>Care</span><strong>Dishwasher and microwave safe</strong></li>'
        '<li><span>Dimensions</span><strong>3.5 in tall · 3.2 in wide</strong></li>'
        '<li><span>Made in</span><strong>Portland, Oregon</strong></li>'
        '</ul>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="reviews" data-purl-section="reviews">'
        '<div class="container">'
        '<p class="eyebrow">Reviews</p><h2>What customers say.</h2>'
        '<div class="review-grid">'
        '<article class="review"><p>“The weight is perfect and the glaze looks even better in person. I bought two more as gifts.”</p><cite>Alex R. · Verified buyer</cite></article>'
        '<article class="review"><p>“My daily pour-over finally has a mug that keeps it warm. It survived the dishwasher for six months.”</p><cite>Priya S. · Verified buyer</cite></article>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" data-purl-section="related">'
        '<div class="container">'
        '<p class="eyebrow">Pairs well with</p><h2>Complete the morning.</h2>'
        '<div class="related">'
        f'<article class="card"><div class="media">{img(art_product(p, "bag"), "Morrow coffee bag", 480, 520)}</div><div class="card-body"><h3>Morrow blend, 12 oz</h3><p class="small">$22 · Whole bean</p><a class="text-link" href="#main">View coffee</a></div></article>'
        f'<article class="card"><div class="media">{img(art_product(p, "tumbler"), "Insulated travel tumbler", 640, 480)}</div><div class="card-body"><h3>Travel tumbler</h3><p class="small">$42 · Matte clay</p><a class="text-link" href="#main">View tumbler</a></div></article>'
        f'<article class="card"><div class="media">{img(art_product(p, "dripper"), "Ceramic pour-over dripper", 640, 480)}</div><div class="card-body"><h3>Pour-over dripper</h3><p class="small">$52 · Cream</p><a class="text-link" href="#main">View dripper</a></div></article>'
        '</div>'
        '</div>'
        '</section>'
        '</main>'
        + _footer(
            'Morrow',
            'M',
            'Small-batch coffee and ceramics from Portland, Oregon.',
            [
                ('Shop', [('Ceramics', '#main'), ('Coffee', '#details'), ('Reviews', '#reviews')]),
                ('Studio', [('Story', '#details'), ('Shipping', '#buy'), ('Returns', '#buy')]),
                ('Help', [('Email us', 'mailto:hello@morrow.example'), ('Privacy', '#main'), ('Terms', '#main')]),
            ],
            '© 2026 Morrow Coffee Roasters.',
        )
    )
    return _page(
        title='Morrow — Stoneware mug, 12 oz',
        description='Wheel-thrown stoneware mug in a satin clay glaze. Holds 12 oz, dishwasher safe, free shipping over $40.',
        palette=p,
        body=body,
        extra_css=css,
    )


def render_blog_article() -> str:
    p = PALETTES['editorial']
    css = """
    .article-header { max-width: 760px; margin: 0 auto; text-align: center; }
    .article-meta { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px 16px; margin: 16px 0 28px; font-size: 14px; color: var(--muted); }
    .article-hero { max-width: 960px; margin: 0 auto 40px; }
    .article-layout { display: grid; gap: 40px; grid-template-columns: minmax(0, 1fr) 280px; align-items: start; }
    .article-body figure { margin: 32px 0; }
    .article-body figure img { width: 100%; height: auto; border-radius: 12px; border: 1px solid var(--line); }
    .author-box { display: flex; align-items: center; gap: 16px; margin-top: 40px; padding-top: 24px; border-top: 1px solid var(--line); }
    .author-box img { width: 64px; height: 64px; border-radius: 999px; }
    .sidebar { display: grid; gap: 24px; }
    .sidebar .card { padding: 20px; }
    .related-list { display: grid; gap: 16px; }
    .related-item { display: grid; gap: 12px; grid-template-columns: 88px minmax(0, 1fr); align-items: center; }
    .related-item .media { border-radius: 8px; }
    .related-item h3 { margin-bottom: 4px; font-size: 20px; }
    .newsletter .field { margin-bottom: 12px; }
    @media (max-width: 900px) { .article-layout { grid-template-columns: minmax(0, 1fr); } }
    """
    body = (
        _header(
            'Fieldnote',
            'F',
            [('Journal', '#main'), ('Topics', '#related'), ('About', '#author')],
            ('Subscribe', '#newsletter'),
        )
        + '<main id="main">'
        '<article>'
        '<header class="section-tight" data-purl-section="article-header">'
        '<div class="container article-header">'
        '<p class="eyebrow">Design systems · 6 min read</p>'
        '<h1>Why your design system needs fewer tokens, not more.</h1>'
        '<p class="lead">A small, opinionated set of decisions beats a sprawling library every time. Here is how to prune without losing flexibility.</p>'
        '<div class="article-meta"><span>By Mira Okada</span><span>March 12, 2026</span><span>Fieldnote Journal</span></div>'
        '</div>'
        '</header>'
        f'<div class="container article-hero" data-purl-section="article-hero">{img(art_article(p), "Open notebook with design tokens and a coffee cup on a desk", 640, 420)}</div>'
        '<div class="container article-layout">'
        '<div class="article-body">'
        '<p>Most design systems fail quietly. They do not break; they grow. A spacing token is added for one campaign, a second red appears for a sale banner, and six months later every new screen starts with a meeting about which button to use.</p>'
        '<p>The fix is not a bigger library. It is a smaller set of decisions that everyone can remember. When we audited our own system, we found 38 color tokens and 14 font sizes. Only nine colors and seven sizes were doing real work.</p>'
        '<h2>Start with the decisions you repeat</h2>'
        '<p>List the choices a designer makes on every screen: background, surface, text, muted text, border, primary action, accent, and one soft fill. If a color cannot be explained in that list, it probably belongs to a one-off illustration or a marketing asset.</p>'
        '<blockquote class="quote"><p>“A design system is not a warehouse of options. It is a shared memory of decisions already made.”</p><cite>Mira Okada · Design lead</cite></blockquote>'
        '<h2>Constrain type, then let layout breathe</h2>'
        '<p>We moved from fourteen font sizes to a scale of seven, all at 12px or larger. Headings became one display family; body copy stayed in the system sans. The surprise was not that pages looked more consistent. It was how much faster reviews became.</p>'
        '<figure>'
        f'{img(art_dashboard(p), "Charts showing fewer tokens and faster design reviews", 640, 420)}'
        '<figcaption>After pruning, average review time dropped from four rounds to two.</figcaption>'
        '</figure>'
        '<h2>Make the default the accessible choice</h2>'
        '<p>Every token in our palette now passes contrast on both light and dark surfaces. Buttons have a minimum height of 44px. Focus rings are part of the component, not an afterthought. Accessibility stopped being a checklist because the easy path was already compliant.</p>'
        '<p>Fewer tokens also make handoff clearer. Engineers map one token to one CSS custom property, and new pages inherit the same rhythm without a new design review.</p>'
        '<h2>What to keep</h2>'
        '<ul><li>One display family and one body family.</li><li>A palette of nine colors with documented contrast.</li><li>Seven type sizes, never below 12px.</li><li>One spacing scale and three corner radii.</li></ul>'
        '<p>The goal is not minimalism for its own sake. It is a system that helps a team ship calm, coherent work without re-litigating the basics every sprint.</p>'
        '<div class="author-box" id="author"><div>' + img(art_avatar(p), 'Portrait of Mira Okada', 160, 160) + '</div><div><h3 style="margin-bottom: 4px">Mira Okada</h3><p class="small" style="margin: 0">Design lead at Fieldnote. Writes about design systems, research and calm software.</p></div></div>'
        '</div>'
        '<aside class="sidebar" data-purl-section="sidebar">'
        '<div class="card newsletter" id="newsletter">'
        '<h2 style="font-size: 24px">The Friday note</h2>'
        '<p class="small">One practical essay on design and product, every other Friday.</p>'
        '<form action="#newsletter" method="post">'
        '<div class="field"><label for="newsletter-email">Email address</label><input id="newsletter-email" name="email" type="email" autocomplete="email" required></div>'
        '<button class="button" type="submit" style="width: 100%">Subscribe</button>'
        '</form>'
        '</div>'
        '<div class="card" id="related">'
        '<h2 style="font-size: 24px">More from the journal</h2>'
        '<div class="related-list">'
        f'<article class="related-item"><div class="media">{img(art_portfolio(p, 1), "Article about onboarding flows", 640, 440)}</div><div><h3>Onboarding is a product, not a checklist</h3><p class="small" style="margin: 0">5 min read</p></div></article>'
        f'<article class="related-item"><div class="media">{img(art_portfolio(p, 2), "Article about research notes", 640, 440)}</div><div><h3>Write research notes people actually read</h3><p class="small" style="margin: 0">4 min read</p></div></article>'
        f'<article class="related-item"><div class="media">{img(art_portfolio(p, 3), "Article about interface motion", 640, 440)}</div><div><h3>Motion that helps instead of distracts</h3><p class="small" style="margin: 0">6 min read</p></div></article>'
        '</div>'
        '</div>'
        '</aside>'
        '</div>'
        '</article>'
        '</main>'
        + _footer(
            'Fieldnote',
            'F',
            'Essays on design systems, research and calm software.',
            [
                ('Journal', [('Essays', '#main'), ('Topics', '#related'), ('About', '#author')]),
                ('Newsletter', [('The Friday note', '#newsletter'), ('Archive', '#related'), ('Privacy', '#main')]),
                ('Contact', [('Email us', 'mailto:editor@fieldnote.example'), ('Terms', '#main'), ('Status', '#main')]),
            ],
            '© 2026 Fieldnote Journal.',
        )
    )
    return _page(
        title='Why your design system needs fewer tokens, not more — Fieldnote',
        description='A practical essay on pruning design tokens, type scales and accessibility defaults for calmer product teams.',
        palette=p,
        body=body,
        extra_css=css,
    )



# ── Morrow Coffee preset pages ───────────────────────────────────────────────

_MORROW_STYLE: dict[str, dict] = {
    'swiss': {
        'palette': 'swiss',
        'display': '"Helvetica Neue", Arial, sans-serif',
        'body': 'system-ui, -apple-system, sans-serif',
        'css': """
        .hero { border-top: 4px solid var(--primary); }
        .hero-grid { grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr); }
        h1 { text-transform: uppercase; letter-spacing: -0.03em; }
        .card, .media, .button, .nav .nav-cta, .brand-mark, .pill, .field input, .field select, .field textarea { border-radius: 0; }
        .card { box-shadow: none; border-top: 2px solid var(--ink); }
        .eyebrow { letter-spacing: 0.18em; }
        """,
    },
    'editorial': {
        'palette': 'editorial',
        'display': 'Georgia, "Times New Roman", serif',
        'body': 'system-ui, -apple-system, "Segoe UI", sans-serif',
        'css': """
        .hero { padding-bottom: 64px; border-bottom: 1px solid var(--line); }
        .hero-copy h1 { letter-spacing: -0.025em; }
        .hero-grid { grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr); }
        .card, .media, .button, .nav .nav-cta, .brand-mark, .pill { border-radius: 0; }
        .card { box-shadow: none; border: 0; border-top: 2px solid var(--primary); background: transparent; padding: 20px 0; }
        .quote { border-left-width: 2px; }
        """,
    },
    'brutalist': {
        'palette': 'brutalist',
        'display': '"Arial Black", "Helvetica Neue", sans-serif',
        'body': 'ui-monospace, "Courier New", monospace',
        'css': """
        .hero { border-bottom: 3px solid var(--ink); }
        .card { border: 3px solid var(--ink); border-radius: 0; box-shadow: 6px 6px 0 var(--ink); }
        .media { border: 3px solid var(--ink); border-radius: 0; }
        .button { border: 3px solid var(--ink); border-radius: 0; box-shadow: 4px 4px 0 var(--ink); background: var(--accent); color: var(--ink); }
        .button:hover, .button:focus-visible { background: var(--primary); color: var(--surface); border-color: var(--ink); }
        .button.secondary { background: var(--surface); color: var(--ink); }
        .nav .nav-cta { border: 2px solid var(--ink); border-radius: 0; background: var(--accent); color: var(--ink); }
        .brand-mark { border: 2px solid var(--ink); border-radius: 0; background: var(--accent); color: var(--ink); }
        .eyebrow { display: inline-block; padding: 4px 8px; background: var(--accent); color: var(--ink); }
        .pill, .tag { border-radius: 0; border: 2px solid var(--ink); }
        """,
    },
    'minimal': {
        'palette': 'minimal',
        'display': '"Helvetica Neue", Arial, sans-serif',
        'body': 'system-ui, -apple-system, sans-serif',
        'css': """
        .hero { padding: 88px 0 64px; }
        .hero-copy h1 { max-width: 720px; }
        .card { border: 0; border-top: 1px solid var(--line); border-radius: 0; box-shadow: none; background: transparent; padding: 20px 0; }
        .media { border-radius: 8px; }
        .button { border-radius: 999px; }
        .nav .nav-cta { border-radius: 999px; }
        .eyebrow { color: var(--ink); letter-spacing: 0.16em; }
        """,
    },
    'warm': {
        'palette': 'morrow-warm',
        'display': 'Georgia, "Times New Roman", serif',
        'body': 'system-ui, -apple-system, "Segoe UI", sans-serif',
        'css': """
        .card { border-radius: 20px; box-shadow: 0 2px 0 var(--line); }
        .media { border-radius: 20px; }
        .button, .nav .nav-cta, .brand-mark { border-radius: 999px; }
        .hero { padding-top: 64px; }
        """,
    },
    'playful': {
        'palette': 'playful',
        'display': '"Trebuchet MS", "Arial Rounded MT Bold", sans-serif',
        'body': 'system-ui, -apple-system, sans-serif',
        'css': """
        .hero { padding-top: 56px; }
        h1 { letter-spacing: -0.02em; }
        .card { border: 2px solid var(--ink); border-radius: 24px; box-shadow: 4px 4px 0 var(--ink); }
        .media { border: 2px solid var(--ink); border-radius: 24px; }
        .button { border: 2px solid var(--ink); border-radius: 999px; box-shadow: 3px 3px 0 var(--ink); }
        .nav .nav-cta { border: 2px solid var(--ink); border-radius: 999px; }
        .brand-mark { border: 2px solid var(--ink); border-radius: 999px; background: var(--accent); color: var(--surface); }
        .eyebrow, .cta-band .eyebrow { display: inline-block; padding: 4px 10px; border-radius: 999px; background: var(--accent); color: var(--surface); }
        .pill, .tag { border: 2px solid var(--ink); border-radius: 999px; }
        """,
    },
    'retro': {
        'palette': 'retro',
        'display': 'ui-monospace, "Courier New", monospace',
        'body': 'ui-monospace, "Courier New", monospace',
        'css': """
        body { background-image: repeating-linear-gradient(0deg, transparent, transparent 3px, var(--line) 3px, var(--line) 4px); }
        .card { border-radius: 0; box-shadow: 0 0 0 1px var(--line); background: var(--surface); }
        .media { border-radius: 0; }
        .button { border-radius: 0; background: var(--primary); color: var(--bg); }
        .button:hover, .button:focus-visible { background: var(--accent); color: var(--bg); }
        .nav .nav-cta { border-radius: 0; color: var(--bg); }
        .nav .nav-cta:hover, .nav .nav-cta:focus-visible { background: var(--accent); color: var(--bg); }
        .brand-mark { border-radius: 0; color: var(--bg); }
        .eyebrow { color: var(--accent); }
        .pill, .tag { border-radius: 0; }
        .hero { border-bottom: 1px dashed var(--line); }
        """,
    },
}

_MORROW_LAYOUT_CSS = """
.story-grid, .brew-grid { display: grid; gap: 40px; grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: center; }
.journal-list { display: grid; gap: 32px; grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr); align-items: start; }
.lot-card .media { margin-bottom: 16px; }
.lot-card .pill { margin-bottom: 12px; }
.lot-meta { list-style: none; padding: 0; margin: 16px 0; }
.lot-meta li { display: flex; justify-content: space-between; gap: 12px; padding: 8px 0; border-bottom: 1px solid var(--line); font-size: 14px; color: var(--muted); }
.lot-meta strong { color: var(--ink); }
.brew-steps { list-style: none; padding: 0; margin: 24px 0 0; }
.brew-steps li { display: flex; gap: 16px; padding: 12px 0; border-top: 1px solid var(--line); font-size: 16px; color: var(--muted); }
.brew-steps strong { min-width: 84px; color: var(--ink); }
.journal-card { padding-top: 16px; border-top: 1px solid var(--line); }
@media (max-width: 900px) {
  .story-grid, .brew-grid, .journal-list { grid-template-columns: minmax(0, 1fr); }
}
"""

_MORROW_FOOTER: dict[str, list[tuple[str, list[tuple[str, str]]]]] = {
    'en': [
        ('Coffee', [('Harvest', '#harvest'), ('Brew guide', '#brew'), ('Subscription', '#subscribe')]),
        ('Roastery', [('Our story', '#story'), ('Journal', '#journal'), ('Email us', 'mailto:hello@morrow.example')]),
        ('Visit', [('Portland, Oregon', '#main'), ('Roasted Tuesdays', '#story'), ('Privacy', '#main')]),
    ],
    'ru': [
        ('Кофе', [('Урожай', '#harvest'), ('Гайд', '#brew'), ('Подписка', '#subscribe')]),
        ('Обжарка', [('История', '#story'), ('Журнал', '#journal'), ('Написать нам', 'mailto:hello@morrow.example')]),
        ('Визит', [('Портленд, Орегон', '#main'), ('Обжарка по вторникам', '#story'), ('Конфиденциальность', '#main')]),
    ],
}


def render_morrow_page(preset_id: str, lang: str = 'en') -> str | None:
    style = _MORROW_STYLE.get(preset_id)
    if style is None:
        return None
    from app.services.mock_presets.content import copy_for

    copy = copy_for(lang)
    p = PALETTES[style['palette']]
    lang_code = copy.lang
    nav_targets = ['#harvest', '#story', '#brew', '#journal']
    nav_html = ''.join(
        f'<a href="{href}">{escape(label)}</a>'
        for label, href in zip(copy.nav, nav_targets, strict=False)
    )
    nav_html += f'<a class="nav-cta" href="#subscribe">{escape(copy.subscription_label)}</a>'

    header = (
        '<header class="site-header" data-purl-section="header">'
        '<div class="container header-inner">'
        f'<a class="brand" href="#main"><span class="brand-mark" aria-hidden="true">M</span>{escape(copy.footer_brand)}</a>'
        f'<nav class="nav" aria-label="{escape(copy.nav_label, quote=True)}">{nav_html}</nav>'
        '</div>'
        '</header>'
    )

    lot_cards = ''
    for coffee in copy.coffees:
        lot_cards += (
            '<article class="card lot-card">'
            f'<div class="media">{img(art_coffee(p, "bag"), f"{coffee.name} coffee bag", 480, 520)}</div>'
            f'<p class="pill">{escape(copy.lot_label)} {escape(coffee.lot)}</p>'
            f'<h3>{escape(coffee.name)}</h3>'
            f'<p class="small">{escape(coffee.country)} · {escape(coffee.roast)}</p>'
            f'<p>{escape(coffee.notes)}</p>'
            '<ul class="lot-meta">'
            f'<li><span>{escape(copy.process_label)}</span><strong>{escape(coffee.process)}</strong></li>'
            f'<li><span>{escape(copy.altitude_label)}</span><strong>{escape(coffee.altitude)}</strong></li>'
            f'<li><span>{escape(copy.price_label)}</span><strong>{escape(coffee.price)}</strong></li>'
            '</ul>'
            '<a class="text-link" href="#subscribe">View lot</a>'
            '</article>'
        )

    brew_steps = ''.join(
        f'<li><strong>{escape(label)}</strong><span>{escape(detail)}</span></li>'
        for label, detail in copy.brew_steps
    )

    journal_titles = (
        ('Roasting notes: what changes on Tuesdays', 'A short look at how we set the roast curve for each new lot.'),
        ('A morning at the Kochere washing station', 'Notes from harvest, from cherry sorting to raised beds.'),
    ) if lang_code == 'en' else (
        ('Заметки обжарки: что меняется по вторникам', 'Коротко о том, как мы настраиваем профиль для каждого лота.'),
        ('Утро на мытой станции Кочере', 'Заметки с урожая: от сортировки ягод до приподнятых столов.'),
    )
    journal_cards = ''.join(
        f'<article class="journal-card"><h3>{escape(title)}</h3><p class="small">{escape(desc)}</p><a class="text-link" href="#journal">Read note</a></article>'
        for title, desc in journal_titles
    )

    footer = _footer(
        copy.footer_brand,
        'M',
        f'{copy.footer_city} · {copy.footer_roasted}',
        _MORROW_FOOTER[lang_code],
        f'© 2026 {copy.footer_brand}. {copy.shipping_note}.',
    )

    body = (
        header
        + '<main id="main">'
        '<section class="hero" data-purl-section="hero">'
        '<div class="container hero-grid">'
        '<div class="hero-copy">'
        f'<p class="eyebrow">{escape(copy.eyebrow)}</p>'
        f'<h1>{escape(copy.headline)}</h1>'
        f'<p class="lead">{escape(copy.subhead)}</p>'
        '<div class="hero-actions">'
        f'<a class="button" href="#harvest">{escape(copy.cta_primary)}</a>'
        f'<a class="button secondary" href="#subscribe">{escape(copy.cta_secondary)}</a>'
        '</div>'
        '<div class="metrics">'
        f'<div class="metric"><strong>04</strong><span>{escape(copy.hero_meta[0])}</span></div>'
        f'<div class="metric"><strong>48h</strong><span>{escape(copy.hero_meta[1])}</span></div>'
        f'<div class="metric"><strong>12</strong><span>{escape(copy.hero_meta[2])}</span></div>'
        '</div>'
        '</div>'
        f'<div class="media">{img(art_coffee(p, "farm"), "Coffee farm at harvest with terraced hills", 640, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="story" data-purl-section="story">'
        '<div class="container story-grid">'
        f'<div><p class="eyebrow">{escape(copy.season_label)} · {escape(copy.footer_city)}</p><h2>{escape(copy.harvest_kicker)}</h2><p class="lead">{escape(copy.intro_note)}</p></div>'
        f'<div class="media">{img(art_coffee(p, "cup"), "Pour-over coffee in a ceramic cup", 560, 420)}</div>'
        '</div>'
        '</section>'
        '<section class="section" id="harvest" data-purl-section="harvest">'
        '<div class="container">'
        f'<p class="eyebrow">{escape(copy.harvest_kicker)}</p>'
        f'<h2>{escape(copy.harvest_title)}</h2>'
        '<div class="grid grid-3" style="margin-top: 28px">'
        f'{lot_cards}'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="brew" data-purl-section="brew">'
        '<div class="container brew-grid">'
        f'<div class="media">{img(art_coffee(p, "bag"), "Morrow coffee bag ready for brewing", 480, 520)}</div>'
        '<div>'
        f'<p class="eyebrow">{escape(copy.brew_kicker)}</p>'
        f'<h2>{escape(copy.brew_title)}</h2>'
        f'<p class="lead">{escape(copy.brew_intro)}</p>'
        f'<ol class="brew-steps">{brew_steps}</ol>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section" id="subscribe" data-purl-section="subscribe">'
        '<div class="container">'
        '<div class="cta-band">'
        f'<p class="eyebrow">{escape(copy.subscription_label)}</p>'
        f'<h2>{escape(copy.subscription_title)}</h2>'
        f'<p>{escape(copy.subscription_body)} {escape(copy.shipping_note)}.</p>'
        f'<a class="button" href="mailto:hello@morrow.example">{escape(copy.subscription_cta)}</a>'
        '</div>'
        '</div>'
        '</section>'
        '<section class="section-tight" id="journal" data-purl-section="journal">'
        '<div class="container journal-list">'
        f'<div><p class="eyebrow">{escape(copy.journal_note)}</p><h2>Notes from the roastery</h2><p class="lead">{escape(copy.intro_note)}</p></div>'
        f'<div class="grid grid-2">{journal_cards}</div>'
        '</div>'
        '</section>'
        '</main>'
        + footer
    )
    css = base_css(p, display_font=style['display'], body_font=style['body']) + _MORROW_LAYOUT_CSS + style['css']
    return document(
        title=copy.title(preset_id),
        description=copy.subhead,
        lang=lang_code,
        css=css,
        body=body,
        body_attrs=f'data-mock-theme="morrow" data-preset="{preset_id}"',
        theme_color=p['bg'],
    )


PAGE_BUILDERS = {
    'saas-landing': render_saas_landing,
    'analytics-dashboard': render_analytics_dashboard,
    'pricing-page': render_pricing_page,
    'signup-form': render_signup_form,
    'portfolio': render_portfolio,
    'product-page': render_product_page,
    'blog-article': render_blog_article,
}


def render_page_template(slug: str) -> str | None:
    builder = PAGE_BUILDERS.get(slug)
    return builder() if builder else None
