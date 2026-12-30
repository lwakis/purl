"""Preview for the Midnight Navy fintech pricing prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'navy': '#06152B',
    'navy2': '#0B1F3A',
    'navy3': '#0F2747',
    'navy4': '#143055',
    'mist': '#EAF1F8',
    'slate': '#9FB2C9',
    'teal': '#2DD4BF',
    'teal_dark': '#0D9488',
    'white': '#FFFFFF',
}

CSS = """
:root{
  --navy:#06152B;--navy2:#0B1F3A;--navy3:#0F2747;--navy4:#143055;--mist:#EAF1F8;--slate:#9FB2C9;
  --teal:#2DD4BF;--teal-dark:#0D9488;--white:#FFFFFF;
  --display:"Sora","Avenir Next",system-ui,sans-serif;--body:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif;
  --fs-xs:12px;--fs-sm:14px;--fs-base:16px;--fs-lg:18px;--fs-xl:20px;--fs-2xl:24px;--fs-3xl:32px;--fs-4xl:44px;--fs-5xl:60px;
  --r-sm:12px;--r-md:18px;--r-lg:28px;--r-pill:999px;
  --line:rgba(255,255,255,.08);--tint:rgba(45,212,191,.12);--shadow:rgba(0,0,0,.35);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;color-scheme:dark}
body{margin:0;background:var(--navy);color:var(--mist);font-family:var(--body);font-size:var(--fs-base);line-height:1.55}
.bg{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;z-index:-1;pointer-events:none}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none}
button,summary{font:inherit}
h1,h2,h3{margin:0 0 14px;font-family:var(--display);font-weight:700;line-height:1.08;letter-spacing:-.03em;overflow-wrap:anywhere}
h1{font-size:var(--fs-5xl)}
h2{font-size:var(--fs-4xl)}
h3{font-size:var(--fs-xl);line-height:1.25}
p{margin:0 0 16px;color:var(--slate);overflow-wrap:anywhere}
.wrap{width:100%;max-width:1200px;margin:0 auto;padding:0 24px}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.nav{position:sticky;top:0;z-index:30;background:rgba(6,21,43,.86);backdrop-filter:blur(18px);border-bottom:1px solid var(--line)}
.nav-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:68px}
.brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-lg);font-weight:700;color:var(--white)}
.mark{width:34px;height:34px;border-radius:10px;background:var(--teal);color:var(--navy);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-base);font-weight:700}
.nav-links{display:flex;align-items:center;gap:26px;font-size:var(--fs-sm);color:var(--slate)}
.nav-links a:hover,.nav-links a:focus-visible{color:var(--white)}
.nav-right{display:flex;align-items:center;gap:14px;font-size:var(--fs-sm)}
.nav-cta{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;border-radius:var(--r-pill);background:var(--teal);color:var(--navy);font-weight:700;font-size:var(--fs-sm);transition:background 160ms ease}
.nav-cta:hover,.nav-cta:focus-visible{background:var(--white)}
.hero{padding:72px 0 40px;text-align:center;position:relative}
.pill{display:inline-flex;align-items:center;gap:8px;padding:7px 14px;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--tint);color:var(--teal);font-size:var(--fs-sm);font-weight:600;margin-bottom:22px}
.hero h1{max-width:840px;margin:0 auto 18px;color:var(--white)}
.hero h1 span{color:var(--teal)}
.hero .lede{max-width:620px;margin:0 auto 26px;font-size:var(--fs-lg);color:var(--slate)}
.billing{display:inline-flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px;margin-bottom:12px}
.billing-label{font-size:var(--fs-sm);color:var(--slate);font-weight:600}
.billing-label.active{color:var(--white)}
.toggle{position:relative;width:54px;height:30px;padding:0;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--navy4);cursor:pointer;min-width:54px;min-height:44px;display:inline-flex;align-items:center;justify-content:center}
.toggle i{display:block;width:22px;height:22px;border-radius:var(--r-pill);background:var(--teal);transform:translateX(11px);transition:transform 180ms ease}
.save{padding:4px 10px;border-radius:var(--r-pill);background:var(--tint);color:var(--teal);font-size:var(--fs-xs);font-weight:700}
.billing-note{font-size:var(--fs-xs);color:var(--slate)}
.pricing{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;align-items:stretch;max-width:1080px;margin:40px auto 0;padding-bottom:20px}
.tier{position:relative;display:flex;flex-direction:column;padding:28px;border-radius:var(--r-lg);background:var(--navy2);border:1px solid var(--line);min-width:0}
.tier.popular{background:var(--navy3);border-color:var(--teal-dark);box-shadow:0 0 0 1px var(--teal-dark),0 24px 60px var(--shadow);transform:translateY(-12px)}
.badge{position:absolute;top:-14px;left:28px;padding:5px 12px;border-radius:var(--r-pill);background:var(--teal);color:var(--navy);font-size:var(--fs-xs);font-weight:800;letter-spacing:.02em}
.tier-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:6px}
.tier h3{margin:0;color:var(--white);font-size:var(--fs-2xl)}
.tier-icon{width:36px;height:36px;border-radius:var(--r-sm);background:var(--navy4);color:var(--teal);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-base)}
.tier.popular .tier-icon{background:var(--tint)}
.tier-desc{font-size:var(--fs-sm);margin-bottom:18px;min-height:44px}
.price-row{display:flex;align-items:baseline;gap:6px;margin-bottom:4px}
.price{font-family:var(--display);font-size:var(--fs-4xl);font-weight:700;letter-spacing:-.04em;color:var(--white);line-height:1.05}
.price small{font-family:var(--body);font-size:var(--fs-sm);color:var(--slate);font-weight:500;letter-spacing:0}
.bill-note{font-size:var(--fs-xs);color:var(--slate);margin-bottom:22px}
.features{list-style:none;padding:0;margin:0 0 26px;flex:1;display:grid;gap:11px}
.features li{display:flex;gap:10px;font-size:var(--fs-sm);color:var(--mist)}
.features li::before{content:"✓";flex:none;width:20px;height:20px;border-radius:var(--r-pill);background:var(--tint);color:var(--teal);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-xs);font-weight:800;margin-top:1px}
.tier-cta{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:0 18px;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--navy4);color:var(--white);font-weight:700;font-size:var(--fs-sm);transition:background 160ms ease,border-color 160ms ease}
.tier-cta:hover,.tier-cta:focus-visible{border-color:var(--teal);background:var(--navy3)}
.tier.popular .tier-cta{background:var(--teal);border-color:var(--teal);color:var(--navy)}
.tier.popular .tier-cta:hover,.tier.popular .tier-cta:focus-visible{background:var(--white);border-color:var(--white)}
.trust{padding:34px 0 10px}
.trust-inner{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;padding:20px;border-radius:var(--r-md);border:1px solid var(--line);background:var(--navy2)}
.trust-item{display:flex;align-items:center;gap:12px;min-width:0}
.trust-item img{width:36px;height:36px;border-radius:var(--r-sm);flex:none}
.trust-item strong{display:block;font-family:var(--display);font-size:var(--fs-sm);color:var(--white);line-height:1.3}
.trust-item span{display:block;font-size:var(--fs-xs);color:var(--slate)}
.faq{padding:64px 0 56px}
.faq-wrap{max-width:780px;margin:0 auto}
.faq-head{text-align:center;margin-bottom:28px}
.faq-head h2{font-size:var(--fs-3xl);color:var(--white)}
.faq-head p{font-size:var(--fs-base);margin:0}
details{border:1px solid var(--line);border-radius:var(--r-md);background:var(--navy2);margin-bottom:12px;overflow:hidden}
details[open]{border-color:var(--navy4);background:var(--navy3)}
summary{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:56px;padding:14px 18px;cursor:pointer;list-style:none;color:var(--white);font-family:var(--display);font-size:var(--fs-base);font-weight:600}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";color:var(--teal);font-size:var(--fs-2xl);line-height:1;font-weight:400}
details[open] summary::after{content:"−"}
.faq-body{padding:0 18px 18px}
.faq-body p{margin:0;font-size:var(--fs-sm);max-width:660px}
.cta-band{padding:0 0 72px}
.cta-card{position:relative;overflow:hidden;text-align:center;padding:48px 28px;border-radius:var(--r-lg);border:1px solid var(--teal-dark);background:var(--navy3);box-shadow:0 24px 60px var(--shadow)}
.cta-card h2{font-size:var(--fs-3xl);color:var(--white);max-width:560px;margin:0 auto 12px}
.cta-card p{max-width:520px;margin:0 auto 24px}
.cta-main{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 24px;border-radius:var(--r-pill);background:var(--teal);color:var(--navy);font-weight:800;font-size:var(--fs-base);transition:background 160ms ease}
.cta-main:hover,.cta-main:focus-visible{background:var(--white)}
footer{border-top:1px solid var(--line);background:var(--navy);padding:52px 0 28px}
.footer-grid{display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr;gap:32px;margin-bottom:32px}
.footer-grid p{font-size:var(--fs-sm);max-width:300px;margin-top:14px}
.footer-col h3{font-family:var(--body);font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.14em;color:var(--slate);margin-bottom:12px}
.footer-col a{display:block;padding:5px 0;font-size:var(--fs-sm);color:var(--mist)}
.footer-col a:hover,.footer-col a:focus-visible{color:var(--teal)}
.legal{padding-top:22px;border-top:1px solid var(--line);font-size:var(--fs-xs);color:var(--slate)}
.legal p{font-size:var(--fs-xs);margin:0 0 10px}
.footer-bottom{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;margin-top:16px;font-size:var(--fs-xs);color:var(--slate)}
@media (max-width:980px){
  .nav-links{display:none}
  .pricing{grid-template-columns:minmax(0,1fr);max-width:560px}
  .tier.popular{transform:none}
  .trust-inner{grid-template-columns:repeat(2,minmax(0,1fr))}
  .footer-grid{grid-template-columns:1fr 1fr}
}
@media (max-width:720px){
  :root{--fs-5xl:40px;--fs-4xl:32px;--fs-3xl:26px}
  .wrap{padding:0 18px}
  .hero{padding:44px 0 28px}
  .hero .lede{font-size:var(--fs-base)}
  .tier{padding:22px}
  .trust-inner{grid-template-columns:minmax(0,1fr)}
  a,button,summary,input{min-height:44px}
  a,button{min-width:44px}
  .footer-col a{display:flex;align-items:center}
}
"""


def _bg() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1200" viewBox="0 0 1600 1200">'
        '<defs>'
        '<radialGradient id="g1" cx="50%" cy="0%" r="60%"><stop offset="0" stop-color="#0D9488" stop-opacity=".35"/><stop offset="1" stop-color="#0D9488" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="g2" cx="85%" cy="42%" r="42%"><stop offset="0" stop-color="#2DD4BF" stop-opacity=".14"/><stop offset="1" stop-color="#2DD4BF" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="g3" cx="8%" cy="70%" r="40%"><stop offset="0" stop-color="#143055" stop-opacity=".9"/><stop offset="1" stop-color="#143055" stop-opacity="0"/></radialGradient>'
        '<pattern id="grid" width="44" height="44" patternUnits="userSpaceOnUse"><path d="M44 0H0V44" fill="none" stroke="#9FB2C9" stroke-opacity=".07" stroke-width="1"/></pattern>'
        '</defs>'
        '<rect width="1600" height="1200" fill="#06152B"/>'
        '<rect width="1600" height="1200" fill="url(#grid)"/>'
        '<rect width="1600" height="1200" fill="url(#g3)"/>'
        '<rect width="1600" height="1200" fill="url(#g1)"/>'
        '<rect width="1600" height="1200" fill="url(#g2)"/>'
        '</svg>'
    )


def _badge_icon(kind: str) -> str:
    if kind == 'soc':
        return svg_uri('<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" viewBox="0 0 72 72"><rect width="72" height="72" rx="14" fill="#0F2747"/><path d="M36 16l14 6v12c0 10-6 17-14 21-8-4-14-11-14-21V22z" fill="none" stroke="#2DD4BF" stroke-width="3"/><path d="M29 36l5 5 9-10" fill="none" stroke="#2DD4BF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    if kind == 'pci':
        return svg_uri('<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" viewBox="0 0 72 72"><rect width="72" height="72" rx="14" fill="#0F2747"/><rect x="16" y="22" width="40" height="28" rx="5" fill="none" stroke="#2DD4BF" stroke-width="3"/><path d="M16 31h40" stroke="#2DD4BF" stroke-width="3"/><path d="M22 40h12" stroke="#2DD4BF" stroke-width="3" stroke-linecap="round"/></svg>')
    if kind == 'iso':
        return svg_uri('<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" viewBox="0 0 72 72"><rect width="72" height="72" rx="14" fill="#0F2747"/><circle cx="36" cy="36" r="17" fill="none" stroke="#2DD4BF" stroke-width="3"/><path d="M22 36h28M36 19c7 9 7 25 0 34M36 19c-7 9-7 25 0 34" fill="none" stroke="#2DD4BF" stroke-width="2.5"/></svg>')
    return svg_uri('<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" viewBox="0 0 72 72"><rect width="72" height="72" rx="14" fill="#0F2747"/><path d="M20 38l10-10 8 8 14-14" fill="none" stroke="#2DD4BF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><path d="M20 48h32" stroke="#2DD4BF" stroke-width="3" stroke-linecap="round"/></svg>')


def render() -> str:
    body = f"""
<img class="bg" src="{_bg()}" alt="" width="1600" height="1200" aria-hidden="true">
<header class="nav" data-purl-section="header">
  <div class="wrap nav-inner">
    <a class="brand" href="#main"><span class="mark" aria-hidden="true">▣</span>Vaultline</a>
    <nav class="nav-links" aria-label="Primary navigation"><a href="#pricing">Products</a><a href="#trust">Solutions</a><a href="#faq">Resources</a><a href="#pricing">Pricing</a></nav>
    <div class="nav-right"><a href="#faq">Sign in</a><a class="nav-cta" href="#pricing">Start free</a></div>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    <div class="wrap">
      <p class="pill"><span aria-hidden="true">✦</span>New: Instant payouts in 32 currencies</p>
      <h1>Banking infrastructure with <span>pricing that scales</span> with you.</h1>
      <p class="lede">Open accounts, move money and reconcile every transaction from one API. Start free, then pay only for the volume you run.</p>
      <div class="billing" aria-label="Billing period">
        <span class="billing-label">Monthly</span>
        <button class="toggle" type="button" role="switch" aria-checked="true" aria-label="Annual billing"><i aria-hidden="true"></i></button>
        <span class="billing-label active">Annual</span>
        <span class="save">Save 18%</span>
      </div>
      <p class="billing-note">Prices shown are billed annually. Switch to monthly at any time.</p>
      <h2 class="sr-only">Plans and pricing</h2>
      <div class="pricing" id="pricing">
        <article class="tier">
          <div class="tier-head"><h3>Starter</h3><span class="tier-icon" aria-hidden="true">◇</span></div>
          <p class="tier-desc">For founders validating a new money product.</p>
          <div class="price-row"><span class="price">$0<small>/ month</small></span></div>
          <p class="bill-note">Free forever. No card required.</p>
          <ul class="features"><li>1 live account</li><li>500 transactions / month</li><li>Standard payouts</li><li>Community support</li></ul>
          <a class="tier-cta" href="#main">Open a free account</a>
        </article>
        <article class="tier popular">
          <span class="badge">Most popular</span>
          <div class="tier-head"><h3>Growth</h3><span class="tier-icon" aria-hidden="true">◆</span></div>
          <p class="tier-desc">For teams shipping payments to real customers.</p>
          <div class="price-row"><span class="price">$40<small>/ month</small></span></div>
          <p class="bill-note">Billed annually. $49 billed monthly.</p>
          <ul class="features"><li>Unlimited accounts</li><li>25,000 transactions / month</li><li>Instant payouts in 32 currencies</li><li>Smart reconciliation</li><li>Priority support</li></ul>
          <a class="tier-cta" href="#main">Start with Growth</a>
        </article>
        <article class="tier">
          <div class="tier-head"><h3>Scale</h3><span class="tier-icon" aria-hidden="true">◈</span></div>
          <p class="tier-desc">For platforms with high volume and custom needs.</p>
          <div class="price-row"><span class="price">$245<small>/ month</small></span></div>
          <p class="bill-note">Billed annually. $299 billed monthly.</p>
          <ul class="features"><li>Everything in Growth</li><li>Unlimited transactions</li><li>Dedicated success manager</li><li>Custom compliance workflows</li></ul>
          <a class="tier-cta" href="#main">Talk to our team</a>
        </article>
      </div>
    </div>
  </section>
  <section class="trust" id="trust" data-purl-section="trust">
    <div class="wrap"><div class="trust-inner">
      <div class="trust-item">{img(_badge_icon('soc'), 'SOC 2 badge', 36, 36)}<div><strong>SOC 2 Type II</strong><span>Audited annually</span></div></div>
      <div class="trust-item">{img(_badge_icon('pci'), 'PCI DSS badge', 36, 36)}<div><strong>PCI DSS Level 1</strong><span>Card data secured</span></div></div>
      <div class="trust-item">{img(_badge_icon('iso'), 'ISO 27001 badge', 36, 36)}<div><strong>ISO 27001</strong><span>Certified since 2024</span></div></div>
      <div class="trust-item">{img(_badge_icon('up'), 'Uptime badge', 36, 36)}<div><strong>99.99% uptime</strong><span>Status page public</span></div></div>
    </div></div>
  </section>
  <section class="faq" id="faq" data-purl-section="faq">
    <div class="wrap faq-wrap">
      <div class="faq-head"><h2>Questions, answered</h2><p>Everything you need to know about plans, billing and switching.</p></div>
      <details open><summary>Can I switch plans later?</summary><div class="faq-body"><p>Yes. Change plans from your dashboard at any time. Annual plans are prorated automatically, and you keep access to every feature until the end of the period.</p></div></details>
      <details><summary>What counts as a transaction?</summary><div class="faq-body"><p>Any successful payment, payout or transfer that moves money through your Vaultline account. Failed attempts and internal transfers between your own balances are free.</p></div></details>
      <details><summary>Are there hidden FX or setup fees?</summary><div class="faq-body"><p>No setup fees and no monthly platform fee beyond your plan. Currency conversion uses a transparent mid-market rate with a single fee shown before every transfer.</p></div></details>
      <details><summary>Do you support teams in multiple countries?</summary><div class="faq-body"><p>Growth and Scale include multi-entity workspaces, role-based access and local compliance documents for 32 currencies across Europe, the UK and the US.</p></div></details>
    </div>
  </section>
  <section class="cta-band" data-purl-section="cta">
    <div class="wrap"><div class="cta-card"><h2>Move money with confidence</h2><p>Create a sandbox account in minutes. No sales call, no card, no setup fee.</p><a class="cta-main" href="#pricing">Start free</a></div></div>
  </section>
</main>
<footer data-purl-section="footer">
  <div class="wrap">
    <div class="footer-grid">
      <div><a class="brand" href="#main"><span class="mark" aria-hidden="true">▣</span>Vaultline</a><p>Banking infrastructure for modern teams. Move money, reconcile faster and stay compliant.</p></div>
      <div class="footer-col"><h3>Product</h3><a href="#pricing">Accounts</a><a href="#pricing">Payments</a><a href="#pricing">Cards</a><a href="#pricing">Reconciliation</a></div>
      <div class="footer-col"><h3>Developers</h3><a href="#faq">Documentation</a><a href="#faq">API reference</a><a href="#faq">Status</a><a href="#faq">Changelog</a></div>
      <div class="footer-col"><h3>Company</h3><a href="#main">About</a><a href="#faq">Careers</a><a href="#faq">Security</a><a href="#faq">Legal</a></div>
    </div>
    <div class="legal"><p>Vaultline is a financial technology company, not a bank. Banking services are provided by partner institutions. All accounts are subject to eligibility and verification. Pricing is shown in USD and excludes applicable taxes.</p><div class="footer-bottom"><span>© 2026 Vaultline Technologies Inc.</span><span>Built for modern finance teams.</span></div></div>
  </div>
</footer>
"""
    return document(
        title='Midnight Navy — Fintech pricing',
        description='A deep navy fintech pricing page with teal accents, three tiers, annual billing toggle, trust badges and FAQ.',
        lang='en',
        css=CSS,
        body=body,
        theme_color=P['navy'],
    )
