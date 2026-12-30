"""Preview for the Foundry editorial SaaS landing prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'cream': '#FAF6EF',
    'ink': '#1A1714',
    'sand': '#F1E9DA',
    'line': '#E6DCCB',
    'muted': '#6E655A',
    'terra': '#D4642A',
    'terra_dark': '#A84315',
    'olive': '#6B7244',
    'olive_deep': '#565C34',
    'white': '#FFFFFF',
    'shadow': '#1A17142e',
}

CSS = """
:root{
  --cream:#FAF6EF;--ink:#1A1714;--sand:#F1E9DA;--line:#E6DCCB;--muted:#6E655A;
  --terra:#D4642A;--terra-dark:#A84315;--olive:#6B7244;--olive-deep:#565C34;--white:#FFFFFF;
  --shadow:#1A17142e;--display:Georgia,"Liberation Serif",serif;--body:system-ui,-apple-system,"Segoe UI",sans-serif;
  --fs-xs:12px;--fs-sm:14px;--fs-base:16px;--fs-lg:18px;--fs-xl:20px;--fs-2xl:24px;--fs-3xl:32px;--fs-4xl:48px;--fs-5xl:64px;
  --r-sm:10px;--r-md:16px;--r-lg:24px;--r-pill:999px;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--cream);color:var(--ink);font-family:var(--body);font-size:var(--fs-base);line-height:1.55}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none}
button,input{font:inherit}
h1,h2,h3{font-family:var(--display);font-weight:600;line-height:1.02;letter-spacing:-.025em;margin:0 0 16px;overflow-wrap:anywhere}
h1{font-size:var(--fs-5xl)}
h2{font-size:var(--fs-4xl)}
h3{font-size:var(--fs-2xl);line-height:1.15}
p{margin:0 0 16px;color:var(--muted);overflow-wrap:anywhere}
em{font-style:italic;color:var(--terra-dark)}
.wrap{width:100%;max-width:1200px;margin:0 auto;padding:0 28px}
.announce{background:var(--olive);color:var(--cream);font-size:var(--fs-sm);text-align:center;padding:10px 16px}
.announce a{text-decoration:underline;text-underline-offset:3px}
.nav{position:sticky;top:0;z-index:20;background:var(--cream);border-bottom:1px solid var(--line)}
.nav-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:72px}
.brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-2xl);font-weight:700}
.mark{display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:var(--r-sm);background:var(--ink);color:var(--cream);font-family:var(--body);font-size:var(--fs-lg)}
.nav-links{display:flex;align-items:center;gap:28px;font-size:var(--fs-sm);color:var(--muted)}
.nav-links a:hover,.nav-links a:focus-visible{color:var(--terra-dark)}
.nav-actions{display:flex;align-items:center;gap:16px;font-size:var(--fs-sm)}
.pill-btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:12px 22px;border-radius:var(--r-pill);background:var(--terra-dark);color:var(--white);font-weight:600;font-size:var(--fs-sm);transition:filter 160ms ease}
.pill-btn:hover,.pill-btn:focus-visible{filter:brightness(.92)}
.pill-btn.light{background:var(--cream);color:var(--ink);box-shadow:inset 0 0 0 1px var(--line)}
.pill-btn.light:hover{background:var(--sand)}
.eyebrow{display:inline-flex;align-items:center;gap:8px;margin:0 0 18px;padding:7px 14px;border-radius:var(--r-pill);background:var(--cream);border:1px solid var(--line);font-size:var(--fs-sm);color:var(--muted)}
.dot{width:8px;height:8px;border-radius:var(--r-pill);background:var(--terra);display:inline-block}
.hero{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);min-height:620px}
.hero-copy{padding:64px 0 56px;position:relative}
.hero-copy .wrap{padding-right:24px}
.hero h1{max-width:620px;margin-bottom:22px}
.lede{font-size:var(--fs-lg);line-height:1.55;max-width:540px}
.actions{display:flex;flex-wrap:wrap;gap:12px;margin:26px 0 22px}
.proof{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:var(--fs-sm);color:var(--muted)}
.stars{color:var(--terra-dark);letter-spacing:2px}
.hero-right{position:relative;background:var(--ink);padding:64px 32px;display:flex;align-items:center;justify-content:center;overflow:hidden}
.canvas{position:relative;width:100%;max-width:430px;background:var(--cream);border-radius:var(--r-md);box-shadow:0 30px 60px var(--shadow);overflow:hidden}
.canvas-bar{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;font-size:var(--fs-xs);color:var(--muted);border-bottom:1px solid var(--line)}
.canvas-body{padding:18px;background:var(--sand)}
.mini-hero{background:var(--ink);color:var(--cream);border-radius:var(--r-sm);padding:22px;margin-bottom:14px}
.mini-hero p{margin:0 0 6px;color:var(--cream);font-family:var(--display);font-size:var(--fs-2xl);line-height:1.1}
.mini-hero em{color:var(--terra)}
.mini-bar{height:6px;border-radius:var(--r-pill);background:var(--muted);opacity:.5;margin:10px 0;max-width:130px}
.mini-cta{display:inline-block;margin-top:10px;padding:8px 14px;border-radius:var(--r-pill);background:var(--terra-dark);color:var(--white);font-size:var(--fs-xs);font-weight:600}
.mini-row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.mini-card{padding:14px;background:var(--cream);border:1px solid var(--line);border-radius:var(--r-sm)}
.mini-icon{width:28px;height:28px;border-radius:var(--r-sm);background:var(--sand);display:flex;align-items:center;justify-content:center;color:var(--terra-dark);font-size:var(--fs-sm);margin-bottom:10px}
.prompt-chip{position:absolute;left:20px;bottom:24px;max-width:240px;padding:14px 16px;border-radius:var(--r-md);background:var(--cream);box-shadow:0 18px 40px var(--shadow);font-size:var(--fs-sm);color:var(--muted)}
.prompt-chip strong{display:block;color:var(--ink);font-weight:600;margin-bottom:2px}
.trust{background:var(--sand);border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:24px 0;text-align:center}
.trust p{font-size:var(--fs-xs);letter-spacing:.16em;text-transform:uppercase;margin-bottom:14px}
.logos{display:flex;flex-wrap:wrap;justify-content:center;gap:12px 34px;color:var(--muted);font-size:var(--fs-lg);font-weight:600}
.logos span:nth-child(even){font-family:var(--display);font-style:italic}
.section{padding:76px 0}
.why{display:grid;grid-template-columns:.8fr 1.2fr;gap:48px;align-items:start}
.sticky-intro{position:sticky;top:100px}
.eyebrow-line{display:block;font-size:var(--fs-xs);letter-spacing:.18em;text-transform:uppercase;color:var(--terra-dark);font-weight:700;margin-bottom:14px}
.text-link{display:inline-flex;align-items:center;gap:6px;color:var(--terra-dark);font-weight:600;text-decoration:underline;text-underline-offset:4px}
.feature-grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.feature{padding:24px;border-radius:var(--r-md);background:var(--cream);border:1px solid var(--line)}
.feature:nth-child(2){transform:translateY(16px);background:var(--ink);border-color:var(--ink);color:var(--cream)}
.feature:nth-child(2) p{color:var(--line)}
.feature:nth-child(3){transform:translateY(-6px)}
.feature:nth-child(4){transform:translateY(10px);background:var(--olive);border-color:var(--olive);color:var(--cream)}
.feature:nth-child(4) p{color:var(--cream)}
.feature-icon{width:38px;height:38px;border-radius:var(--r-sm);display:flex;align-items:center;justify-content:center;background:var(--sand);color:var(--terra-dark);font-size:var(--fs-lg);margin-bottom:16px}
.feature:nth-child(2) .feature-icon{background:var(--terra-dark);color:var(--white)}
.feature:nth-child(4) .feature-icon{background:var(--cream);color:var(--olive-deep)}
.feature h3{font-size:var(--fs-xl);margin-bottom:8px}
.feature p{font-size:var(--fs-sm);margin:0}
.library{background:var(--sand);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.section-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:20px;margin-bottom:28px}
.section-head h2{margin:0;max-width:520px}
.section-head p{max-width:360px;margin:0;font-size:var(--fs-sm)}
.lib-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.lib-card{padding:14px;border-radius:var(--r-md);background:var(--cream);border:1px solid var(--line)}
.lib-card .thumb{border-radius:var(--r-sm);overflow:hidden;margin-bottom:14px;border:1px solid var(--line)}
.lib-card h3{font-size:var(--fs-xl);margin-bottom:4px}
.lib-meta{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px}
.chip{padding:4px 9px;border-radius:var(--r-pill);background:var(--sand);border:1px solid var(--line);font-size:var(--fs-xs);color:var(--muted)}
.lib-card p{font-size:var(--fs-sm);margin:0}
.quote-section{text-align:center;padding:84px 0}
.quote-mark{font-family:var(--display);font-size:var(--fs-5xl);line-height:.6;color:var(--terra-dark);margin-bottom:20px}
blockquote{margin:0 auto;max-width:840px}
blockquote p{font-family:var(--display);font-size:var(--fs-4xl);line-height:1.12;color:var(--ink);margin-bottom:22px}
.quote-author{display:inline-flex;align-items:center;gap:10px;font-size:var(--fs-sm);color:var(--muted)}
.monogram{width:34px;height:34px;border-radius:var(--r-pill);background:var(--olive);color:var(--cream);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-xs);font-weight:700}
.craft{background:var(--ink);color:var(--cream);padding:76px 0}
.craft-grid{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center}
.craft p{color:var(--line)}
.craft .eyebrow-line{color:var(--terra)}
.checks{list-style:none;padding:0;margin:24px 0 0}
.checks li{display:flex;gap:10px;margin-bottom:12px;font-size:var(--fs-sm);color:var(--line)}
.checks b{color:var(--cream);font-weight:600}
.specimen{padding:26px;border-radius:var(--r-md);background:var(--sand);color:var(--ink);box-shadow:0 30px 60px var(--shadow)}
.swatches{display:flex;gap:10px;margin-bottom:22px}
.swatch{width:44px;height:44px;border-radius:var(--r-sm);border:1px solid var(--line)}
.specimen h3{font-size:var(--fs-3xl);margin-bottom:14px}
.tags{display:flex;flex-wrap:wrap;gap:8px}
.pricing-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;align-items:stretch;max-width:1000px;margin:32px auto 0}
.tier{padding:26px;border-radius:var(--r-md);background:var(--cream);border:1px solid var(--line);display:flex;flex-direction:column}
.tier.featured{background:var(--ink);color:var(--cream);transform:translateY(-12px);position:relative;border-color:var(--ink)}
.tier.featured p{color:var(--line)}
.ribbon{position:absolute;top:-13px;left:26px;padding:4px 12px;border-radius:var(--r-pill);background:var(--terra-dark);color:var(--white);font-size:var(--fs-xs);font-weight:700}
.tier h3{font-size:var(--fs-2xl);margin-bottom:4px}
.tier .price{font-family:var(--display);font-size:var(--fs-4xl);line-height:1.1;color:var(--ink);margin:12px 0}
.tier.featured .price{color:var(--cream)}
.tier .price span{font-family:var(--body);font-size:var(--fs-sm);color:var(--muted);font-weight:400}
.tier.featured .price span{color:var(--line)}
.tier ul{list-style:none;padding:0;margin:0 0 24px;flex:1}
.tier li{font-size:var(--fs-sm);margin-bottom:10px;color:var(--muted)}
.tier.featured li{color:var(--line)}
.tier li::before{content:"✓";color:var(--olive-deep);font-weight:700;margin-right:8px}
.tier.featured li::before{color:var(--terra)}
.cta-band{background:var(--olive);color:var(--cream);border-radius:var(--r-lg);padding:52px 40px;text-align:center;position:relative;overflow:hidden}
.cta-band h2{max-width:620px;margin:0 auto 12px}
.cta-band p{color:var(--cream);max-width:520px;margin:0 auto 24px}
.cta-band .actions{justify-content:center;margin:0}
footer{padding:56px 0 24px;background:var(--cream);border-top:1px solid var(--line)}
.footer-grid{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:32px;margin-bottom:36px}
.footer-grid p{font-size:var(--fs-sm);max-width:280px;margin-top:14px}
.footer-col h3{font-family:var(--body);font-size:var(--fs-xs);letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin-bottom:14px}
.footer-col a{display:block;font-size:var(--fs-sm);color:var(--muted);padding:4px 0}
.footer-col a:hover{color:var(--terra-dark)}
.footer-bottom{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;padding-top:18px;border-top:1px solid var(--line);font-size:var(--fs-sm);color:var(--muted)}
@media (max-width:980px){
  .hero,.why,.craft-grid,.footer-grid{grid-template-columns:minmax(0,1fr)}
  .hero-right{padding:40px 24px}
  .prompt-chip{left:12px;bottom:12px}
  .sticky-intro{position:static}
  .lib-grid,.pricing-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .feature:nth-child(2),.feature:nth-child(3),.feature:nth-child(4),.tier.featured{transform:none}
}
@media (max-width:720px){
  :root{--fs-5xl:44px;--fs-4xl:32px}
  .wrap{padding:0 18px}
  .nav-links{display:none}
  .section,.quote-section,.craft{padding:52px 0}
  .hero-copy{padding:40px 0 32px}
  .feature-grid,.lib-grid,.pricing-grid{grid-template-columns:minmax(0,1fr)}
  .footer-grid{grid-template-columns:1fr 1fr}
  a,button,input{min-height:44px}
  a,button{min-width:44px}
  a{display:inline-flex;align-items:center}
  .footer-col a,.nav-links a{display:flex}
}
"""


def _art_canvas() -> str:
    p = P
    return svg_uri(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="420" viewBox="0 0 640 420">'
        f'<rect width="640" height="420" fill="{p["ink"]}"/>'
        f'<rect x="44" y="44" width="552" height="332" rx="18" fill="{p["cream"]}"/>'
        f'<rect x="72" y="72" width="150" height="12" rx="6" fill="{p["line"]}"/>'
        f'<rect x="72" y="108" width="260" height="96" rx="12" fill="{p["ink"]}"/>'
        f'<rect x="96" y="132" width="110" height="12" rx="6" fill="{p["cream"]}"/>'
        f'<rect x="96" y="156" width="70" height="12" rx="6" fill="{p["terra"]}"/>'
        f'<rect x="96" y="180" width="86" height="8" rx="4" fill="{p["muted"]}"/>'
        f'<rect x="360" y="108" width="208" height="96" rx="12" fill="{p["sand"]}"/>'
        f'<rect x="384" y="132" width="96" height="10" rx="5" fill="{p["muted"]}"/>'
        f'<rect x="384" y="154" width="140" height="26" rx="8" fill="{p["terra"]}"/>'
        f'<rect x="72" y="228" width="148" height="112" rx="12" fill="{p["sand"]}"/>'
        f'<rect x="246" y="228" width="148" height="112" rx="12" fill="{p["olive"]}"/>'
        f'<rect x="420" y="228" width="148" height="112" rx="12" fill="{p["sand"]}"/>'
        f'<circle cx="116" cy="264" r="18" fill="{p["terra"]}"/>'
        f'<rect x="96" y="300" width="90" height="8" rx="4" fill="{p["line"]}"/>'
        f'<rect x="270" y="260" width="100" height="10" rx="5" fill="{p["cream"]}"/>'
        f'<rect x="270" y="282" width="74" height="8" rx="4" fill="{p["cream"]}"/>'
        f'<circle cx="470" cy="264" r="18" fill="{p["line"]}"/>'
        f'<rect x="444" y="300" width="90" height="8" rx="4" fill="{p["line"]}"/>'
        f'</svg>'
    )


def _art_thumb(kind: int) -> str:
    p = P
    if kind == 0:
        return svg_uri(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360">'
            f'<rect width="640" height="360" fill="{p["ink"]}"/>'
            f'<rect x="40" y="40" width="190" height="16" rx="8" fill="{p["cream"]}"/>'
            f'<rect x="40" y="78" width="280" height="12" rx="6" fill="{p["muted"]}"/>'
            f'<rect x="40" y="112" width="130" height="40" rx="20" fill="{p["terra"]}"/>'
            f'<rect x="384" y="48" width="216" height="112" rx="14" fill="{p["cream"]}"/>'
            f'<rect x="408" y="72" width="90" height="10" rx="5" fill="{p["line"]}"/>'
            f'<rect x="408" y="96" width="150" height="32" rx="8" fill="{p["sand"]}"/>'
            f'<rect x="40" y="208" width="160" height="104" rx="14" fill="{p["sand"]}"/>'
            f'<rect x="240" y="208" width="160" height="104" rx="14" fill="{p["olive"]}"/>'
            f'<rect x="440" y="208" width="160" height="104" rx="14" fill="{p["sand"]}"/>'
            f'</svg>'
        )
    if kind == 1:
        return svg_uri(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360">'
            f'<rect width="640" height="360" fill="{p["olive"]}"/>'
            f'<rect x="48" y="48" width="250" height="120" rx="14" fill="{p["cream"]}"/>'
            f'<rect x="48" y="192" width="250" height="120" rx="14" fill="{p["cream"]}"/>'
            f'<rect x="342" y="48" width="250" height="120" rx="14" fill="{p["sand"]}"/>'
            f'<rect x="342" y="192" width="250" height="120" rx="14" fill="{p["ink"]}"/>'
            f'<circle cx="100" cy="108" r="24" fill="{p["terra"]}"/>'
            f'<circle cx="394" cy="108" r="24" fill="{p["olive"]}"/>'
            f'<circle cx="394" cy="252" r="24" fill="{p["terra"]}"/>'
            f'<rect x="88" y="238" width="140" height="12" rx="6" fill="{p["line"]}"/>'
            f'<rect x="88" y="262" width="100" height="10" rx="5" fill="{p["line"]}"/>'
            f'</svg>'
        )
    return svg_uri(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360">'
        f'<rect width="640" height="360" fill="{p["sand"]}"/>'
        f'<rect x="56" y="56" width="166" height="248" rx="16" fill="{p["cream"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="238" y="36" width="166" height="288" rx="16" fill="{p["cream"]}" stroke="{p["terra"]}" stroke-width="3"/>'
        f'<rect x="420" y="56" width="166" height="248" rx="16" fill="{p["cream"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="80" y="88" width="72" height="12" rx="6" fill="{p["muted"]}"/>'
        f'<rect x="262" y="72" width="72" height="12" rx="6" fill="{p["muted"]}"/>'
        f'<rect x="444" y="88" width="72" height="12" rx="6" fill="{p["muted"]}"/>'
        f'<rect x="80" y="118" width="98" height="26" rx="8" fill="{p["ink"]}"/>'
        f'<rect x="262" y="102" width="98" height="26" rx="8" fill="{p["ink"]}"/>'
        f'<rect x="444" y="118" width="98" height="26" rx="8" fill="{p["ink"]}"/>'
        f'<rect x="80" y="244" width="118" height="34" rx="17" fill="{p["terra"]}"/>'
        f'<rect x="262" y="258" width="118" height="34" rx="17" fill="{p["terra"]}"/>'
        f'<rect x="444" y="244" width="118" height="34" rx="17" fill="{p["sand"]}"/>'
        f'</svg>'
    )


def render() -> str:
    p = P
    body = f"""
<div class="announce">✦ New: 240 editorial layouts for SaaS landing pages <a href="#library">Browse the library ↗</a></div>
<header class="nav" data-purl-section="header">
  <div class="wrap nav-inner">
    <a class="brand" href="#main"><span class="mark" aria-hidden="true">✳</span>Foundry</a>
    <nav class="nav-links" aria-label="Primary navigation">
      <a href="#library">Library</a><a href="#how">How it works</a><a href="#craft">Craft</a><a href="#pricing">Pricing</a>
    </nav>
    <div class="nav-actions"><a href="#pricing">Sign in</a><a class="pill-btn" href="#pricing">Start designing</a></div>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    <div class="hero-copy"><div class="wrap">
      <p class="eyebrow"><span class="dot" aria-hidden="true"></span>The prompt library for product designers</p>
      <h1>Your SaaS site, designed before you <em>write a line.</em></h1>
      <p class="lede">Foundry turns a sentence into a finished marketing page. Pick a layout, describe your product, and the design agent lays out hero, story, pricing, and footer on an infinite canvas. No blank page, no template smell.</p>
      <div class="actions"><a class="pill-btn" href="#library">Design my page →</a><a class="pill-btn light" href="#how">▷ See it generate</a></div>
      <div class="proof"><span class="stars" aria-hidden="true">★★★★★</span><strong>4.8 / 5</strong><span>from 1,200+ founders &amp; design teams</span></div>
    </div></div>
    <div class="hero-right" data-purl-section="canvas-preview">
      <div class="canvas">
        <div class="canvas-bar"><span>⌘ Infinite canvas</span><span>Generating</span></div>
        <div class="canvas-body">
          <div class="mini-hero"><p>Ship faster with <em>Beacon.</em></p><div class="mini-bar"></div><div class="mini-bar" style="max-width:88px"></div><span class="mini-cta">Start free →</span></div>
          <div class="mini-row"><div class="mini-card"><span class="mini-icon" aria-hidden="true">ϟ</span><strong>Instant pages</strong><div class="mini-bar" style="max-width:90px"></div></div><div class="mini-card"><span class="mini-icon" aria-hidden="true">▤</span><strong>Real layouts</strong><div class="mini-bar" style="max-width:70px"></div></div></div>
        </div>
      </div>
      <div class="prompt-chip"><strong>Prompt</strong>“A warm editorial landing page for a dev tool, terracotta accent.”</div>
    </div>
  </section>
  <section class="trust" data-purl-section="trust">
    <div class="wrap"><p>Trusted by design-led teams shipping in public</p><div class="logos"><span>Northwind</span><span>beacon</span><span>Cobalt</span><span>Atlas</span><span>Mercato</span><span>Loop</span><span>Verde</span></div></div>
  </section>
  <section class="section" id="how" data-purl-section="features">
    <div class="wrap why">
      <div class="sticky-intro"><span class="eyebrow-line">Why Foundry</span><h2>Designed like a magazine, generated like a tool.</h2><p>Start with a real layout library instead of a blank canvas. Every page is composed from editorial rhythm, warm materials and a restrained palette.</p><a class="text-link" href="#library">Explore 240 layouts →</a></div>
      <div class="feature-grid">
        <article class="feature"><div class="feature-icon" aria-hidden="true">✦</div><h3>Prompt to page</h3><p>Describe the product in a sentence. Foundry picks the layout, palette and type scale for you.</p></article>
        <article class="feature"><div class="feature-icon" aria-hidden="true">◫</div><h3>Real layouts</h3><p>Hero, story, proof and pricing blocks composed by designers, not random cards.</p></article>
        <article class="feature"><div class="feature-icon" aria-hidden="true">✎</div><h3>Your taste</h3><p>Swap palette, type and imagery without losing the editorial backbone.</p></article>
        <article class="feature"><div class="feature-icon" aria-hidden="true">↗</div><h3>Ship it</h3><p>Clean HTML and CSS you can drop into your stack or export as a zip.</p></article>
      </div>
    </div>
  </section>
  <section class="section library" id="library" data-purl-section="library">
    <div class="wrap">
      <div class="section-head"><div><span class="eyebrow-line">The library</span><h2>Layouts worth shipping</h2></div><p>Each layout is a complete design spec with real copy, responsive rules and a palette that holds together.</p></div>
      <div class="lib-grid">
        <article class="lib-card"><div class="thumb">{img(_art_thumb(0), 'Dark hero layout preview', 640, 360)}</div><h3>Launch dark</h3><div class="lib-meta"><span class="chip">Hero</span><span class="chip">01</span></div><p>A high-contrast hero for products that need to feel immediate.</p></article>
        <article class="lib-card"><div class="thumb">{img(_art_thumb(1), 'Olive feature grid layout preview', 640, 360)}</div><h3>Olive grid</h3><div class="lib-meta"><span class="chip">Features</span><span class="chip">02</span></div><p>A calm feature section with staggered cards and generous air.</p></article>
        <article class="lib-card"><div class="thumb">{img(_art_thumb(2), 'Cream pricing layout preview', 640, 360)}</div><h3>Three tiers</h3><div class="lib-meta"><span class="chip">Pricing</span><span class="chip">03</span></div><p>A clear pricing block with one plan that earns the spotlight.</p></article>
      </div>
    </div>
  </section>
  <section class="quote-section" data-purl-section="testimonial">
    <div class="wrap">
      <div class="quote-mark" aria-hidden="true">“</div>
      <blockquote><p>Foundry gave us a site that feels <em>considered</em>, without a month of design reviews.</p></blockquote>
      <div class="quote-author"><span class="monogram" aria-hidden="true">MC</span><span><strong>Maya Chen</strong> · Founder, Northwind Studio</span></div>
    </div>
  </section>
  <section class="craft" id="craft" data-purl-section="craft">
    <div class="wrap craft-grid">
      <div><span class="eyebrow-line">The craft</span><h2>Every page starts with a point of view.</h2><p>We keep the palette tight, the type opinionated and the layout generous. The result feels designed by a person, not assembled by a default.</p>
        <ul class="checks"><li><b>✓</b><span><b>Editorial type pairing.</b> A serif display voice with a quiet sans for UI.</span></li><li><b>✓</b><span><b>Warm material palette.</b> Cream paper, terracotta accent, olive calm.</span></li><li><b>✓</b><span><b>Responsive by default.</b> Reflows cleanly at 1280, 768 and 390.</span></li></ul>
      </div>
      <div class="specimen"><div class="swatches"><span class="swatch" style="background:#FAF6EF"></span><span class="swatch" style="background:#D4642A"></span><span class="swatch" style="background:#6B7244"></span><span class="swatch" style="background:#1A1714"></span></div><h3>Foundry <em>display.</em></h3><p style="font-size:14px;color:#6E655A">A warm editorial system for SaaS teams who care about the details.</p><div class="tags"><span class="chip">Editorial</span><span class="chip">Warm</span><span class="chip">Magazine</span></div></div>
    </div>
  </section>
  <section class="section" id="pricing" data-purl-section="pricing">
    <div class="wrap">
      <div style="text-align:center;max-width:620px;margin:0 auto"><span class="eyebrow-line">Pricing</span><h2>Simple, like a good layout</h2><p>Start free, upgrade when the library becomes part of your workflow.</p></div>
      <div class="pricing-grid">
        <article class="tier"><h3>Sketch</h3><p style="font-size:14px">For trying ideas out loud.</p><div class="price">$0 <span>/ forever</span></div><ul><li>Three layouts per month</li><li>Core palette library</li><li>Export HTML &amp; CSS</li></ul><a class="pill-btn light" href="#main">Start with Sketch</a></article>
        <article class="tier featured"><span class="ribbon">Most popular</span><h3>Studio</h3><p style="font-size:14px">For designers shipping every week.</p><div class="price">$24 <span>/ month</span></div><ul><li>Unlimited layouts</li><li>All 240 editorial prompts</li><li>Brand palette memory</li><li>Priority generation</li></ul><a class="pill-btn" href="#main">Start with Studio</a></article>
        <article class="tier"><h3>Atelier</h3><p style="font-size:14px">For teams with a shared brand.</p><div class="price">$79 <span>/ month</span></div><ul><li>Five team seats</li><li>Shared design system</li><li>Custom layout requests</li></ul><a class="pill-btn light" href="#main">Start with Atelier</a></article>
      </div>
    </div>
  </section>
  <section class="section" data-purl-section="cta">
    <div class="wrap"><div class="cta-band"><h2>Ready to skip the blank page?</h2><p>Describe your product once. See a real page in under a minute.</p><div class="actions"><a class="pill-btn" href="#library">Design my page →</a><a class="pill-btn light" href="#library">Browse the library</a></div></div></div>
  </section>
</main>
<footer data-purl-section="footer">
  <div class="wrap">
    <div class="footer-grid">
      <div><a class="brand" href="#main"><span class="mark" aria-hidden="true">✳</span>Foundry</a><p>Editorial layouts for SaaS teams who care about the details.</p></div>
      <div class="footer-col"><h3>Product</h3><a href="#library">Library</a><a href="#how">How it works</a><a href="#pricing">Pricing</a></div>
      <div class="footer-col"><h3>Resources</h3><a href="#craft">Craft notes</a><a href="#library">Layouts</a><a href="#how">Guides</a></div>
      <div class="footer-col"><h3>Company</h3><a href="#main">About</a><a href="#main">Privacy</a><a href="#main">Terms</a></div>
    </div>
    <div class="footer-bottom"><span>© 2026 Foundry Design Labs. Crafted, not generated.</span><span>Made on an infinite canvas.</span></div>
  </div>
</footer>
"""
    css = CSS
    return document(
        title='Foundry — Editorial SaaS landing',
        description='A warm editorial SaaS landing page with a serif display headline, dark canvas preview, library showcase and pricing.',
        lang='en',
        css=css,
        body=body,
        theme_color=p['cream'],
    )
