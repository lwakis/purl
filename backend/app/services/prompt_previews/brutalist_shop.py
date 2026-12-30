"""Preview for the Season 04 brutalist commerce prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'dark': '#1B0E0D',
    'beige': '#E3E2DE',
    'burnt': '#C72A09',
    'brown': '#61220F',
    'neon': '#31EF07',
    'gray': '#D9D9D9',
    'paper': '#F2F1ED',
}

CSS = """
:root{
  --dark:#1B0E0D;--beige:#E3E2DE;--burnt:#C72A09;--brown:#61220F;--neon:#31EF07;--gray:#D9D9D9;--paper:#F2F1ED;--ghost:#75736F;
  --display:"Arial Black","Helvetica Neue",Arial,sans-serif;--body:"Helvetica Neue",Arial,sans-serif;--mono:"Courier New",ui-monospace,monospace;
  --fs-xs:12px;--fs-sm:13px;--fs-base:14px;--fs-md:16px;--fs-lg:20px;--fs-xl:24px;--fs-2xl:32px;--fs-3xl:48px;--fs-4xl:168px;--fs-ribbon:140px;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--beige);color:var(--dark);font-family:var(--body);font-size:var(--fs-md);line-height:1.5;overflow-x:hidden}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none;display:inline-flex;align-items:center}
button,input{font:inherit}
h1,h2,h3{margin:0;font-family:var(--display);font-weight:900;text-transform:uppercase;letter-spacing:-.05em;line-height:.82;overflow-wrap:anywhere}
h2{font-size:var(--fs-3xl)}
h3{font-size:var(--fs-xl);line-height:1}
p{margin:0;overflow-wrap:anywhere}
.mono{font-family:var(--mono);letter-spacing:.12em;text-transform:uppercase;font-size:var(--fs-xs)}
.grain{position:fixed;inset:0;z-index:50;pointer-events:none;opacity:.08;mix-blend-mode:multiply;background-image:url("NOISE");background-size:180px 180px}
.wrap{width:100%;max-width:1440px;margin:0 auto;padding:0 32px}
.nav{position:sticky;top:0;z-index:40;background:var(--dark);color:var(--beige);border-bottom:1px solid var(--brown)}
.nav-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:68px}
.brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-xl);font-weight:900;letter-spacing:-.04em;text-transform:uppercase;color:var(--beige);min-height:44px}
.brand span{font-family:var(--mono);font-size:var(--fs-xs);letter-spacing:.14em;color:var(--neon);font-weight:700}
.nav-links{display:flex;align-items:center;gap:28px;font-size:var(--fs-sm);font-weight:700;text-transform:uppercase;letter-spacing:.08em}
.nav-links a{min-height:44px;border-bottom:2px solid transparent;transition:border-color 140ms ease,color 140ms ease}
.nav-links a:hover,.nav-links a:focus-visible{border-bottom-color:var(--neon);color:var(--neon)}
.nav-tools{display:flex;align-items:center;gap:18px;font-size:var(--fs-sm);font-weight:700;text-transform:uppercase;letter-spacing:.08em}
.nav-tools a{min-height:44px}
.nav-tools a:hover,.nav-tools a:focus-visible{color:var(--neon)}
.hero{position:relative;min-height:100vh;display:flex;flex-direction:column;justify-content:flex-end;background:var(--dark);color:var(--beige);overflow:hidden;padding:96px 0 0}
.hero-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.6;z-index:0}
.hero::after{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(27,14,13,.25) 0%,rgba(27,14,13,.82) 72%,var(--dark) 100%)}
.hero-inner{position:relative;z-index:2;width:100%}
.hero-meta{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;padding:16px 0;border-top:1px solid var(--beige);color:var(--beige)}
.hero-title{margin:8px 0 0;font-size:var(--fs-4xl);line-height:.78;letter-spacing:-.06em}
.hero-title .line{display:block}
.hero-title .line.two{color:var(--burnt);padding-left:20vw}
.hero-bottom{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:20px;padding:26px 0 34px;border-top:1px solid var(--brown);margin-top:24px}
.hero-bottom p{max-width:360px;font-size:var(--fs-base);line-height:1.55;color:var(--beige)}
.hero-cta{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:54px;padding:0 28px;border:0;background:var(--burnt);color:var(--beige);font-family:var(--display);font-size:var(--fs-base);font-weight:900;text-transform:uppercase;letter-spacing:-.02em;transition:background 160ms ease,color 160ms ease}
.hero-cta:hover,.hero-cta:focus-visible{background:var(--beige);color:var(--dark)}
.manifesto{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:24px;padding:76px 0 84px;background:var(--beige)}
.manifesto-label{grid-column:1 / span 4;border-top:2px solid var(--dark);padding-top:12px;align-self:start}
.manifesto-copy{grid-column:5 / span 8}
.manifesto-copy h2{font-size:var(--fs-2xl);line-height:1.18;letter-spacing:-.03em;font-weight:900;margin-bottom:18px;max-width:760px}
.manifesto-copy p{font-size:var(--fs-xl);line-height:1.35;letter-spacing:-.015em;font-weight:500;text-transform:uppercase;max-width:840px;padding-left:48px;color:var(--dark)}
.manifesto-copy em{font-style:normal;color:var(--brown)}
.ribbon{border-top:1px solid var(--gray);border-bottom:1px solid var(--gray);overflow:hidden;padding:6px 0}
.ribbon h2{font-size:var(--fs-ribbon);line-height:.8;letter-spacing:-.06em;color:var(--brown);white-space:nowrap;text-align:center}
.products{padding:64px 0 88px;background:var(--beige)}
.products-head{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:20px;margin-bottom:36px}
.products-head h2{font-size:var(--fs-2xl);line-height:1}
.products-head p{max-width:340px;font-size:var(--fs-base);color:var(--brown);font-weight:600}
.product-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:24px 28px;align-items:start}
.product{display:block;position:relative;min-width:0}
.product.a{grid-column:1 / span 7}
.product.b{grid-column:8 / span 5;margin-top:128px}
.product.c{grid-column:1 / span 5}
.product.d{grid-column:6 / span 7;margin-top:64px}
.product-media{position:relative;overflow:hidden;background:var(--dark);border:1px solid var(--dark)}
.product.a .product-media{aspect-ratio:4/5}
.product.b .product-media{aspect-ratio:3/4}
.product.c .product-media{aspect-ratio:3/4}
.product.d .product-media{aspect-ratio:4/5}
.product-media img{width:100%;height:100%;object-fit:cover;transition:transform 500ms ease}
.product:hover .product-media img,.product:focus-visible .product-media img{transform:scale(1.04)}
.quick-view{position:absolute;top:0;right:0;padding:9px 12px;background:var(--neon);color:var(--dark);font-family:var(--mono);font-size:var(--fs-xs);font-weight:700;letter-spacing:.08em;text-transform:uppercase;opacity:0;transition:opacity 300ms ease}
.product:hover .quick-view,.product:focus-visible .quick-view{opacity:1}
.product-info{display:flex;align-items:baseline;justify-content:space-between;gap:12px;padding:12px 0;border-bottom:1px solid var(--dark);transition:border-color 200ms ease}
.product:hover .product-info,.product:focus-visible .product-info{border-bottom-color:var(--burnt)}
.product-info h3{font-size:var(--fs-lg);letter-spacing:-.03em}
.product-info .price{font-family:var(--mono);font-size:var(--fs-sm);letter-spacing:.04em;white-space:nowrap}
footer{background:var(--beige);border-top:1px solid var(--dark);padding:56px 0 0;overflow:hidden}
.footer-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:32px;padding-bottom:40px}
.footer-col h3{font-family:var(--display);font-size:var(--fs-lg);letter-spacing:-.03em;margin-bottom:14px}
.footer-col a{display:flex;align-items:center;min-height:40px;font-size:var(--fs-base);font-weight:600;text-transform:uppercase;letter-spacing:.04em;border-bottom:1px solid transparent;width:fit-content}
.footer-col a:hover,.footer-col a:focus-visible{border-bottom-color:var(--burnt);color:var(--brown)}
.newsletter{grid-column:span 1;background:var(--dark);color:var(--beige);padding:22px;align-self:start}
.newsletter h3{font-family:var(--display);font-size:var(--fs-lg);color:var(--beige);margin-bottom:8px}
.newsletter p{font-size:var(--fs-sm);color:var(--beige);opacity:.85;margin-bottom:18px;line-height:1.5}
.newsletter label{display:block;font-family:var(--mono);font-size:var(--fs-xs);letter-spacing:.12em;text-transform:uppercase;color:var(--neon);margin-bottom:6px}
.newsletter input{width:100%;min-height:44px;padding:6px 0;border:0;border-bottom:1px solid var(--beige);background:transparent;color:var(--beige);font-size:var(--fs-base);outline:0}
.newsletter input::placeholder{color:var(--gray);opacity:.75}
.newsletter input:focus{border-bottom-color:var(--neon)}
.send-button{display:inline-flex;align-items:center;justify-content:center;width:100%;min-height:46px;margin-top:16px;border:0;background:var(--neon);color:var(--dark);font-family:var(--mono);font-size:var(--fs-sm);font-weight:700;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;transition:background 150ms ease}
.send-button:hover,.send-button:focus-visible{background:var(--beige)}
.ghost-title{font-family:var(--display);font-size:var(--fs-ribbon);font-weight:900;line-height:.78;letter-spacing:-.07em;text-transform:uppercase;color:var(--ghost);white-space:nowrap;padding:0 0 8px;margin:0;user-select:none;overflow:hidden}
@media (max-width:980px){
  .manifesto-label{grid-column:1 / -1;border-top:0;padding-top:0}
  .manifesto-copy{grid-column:1 / -1}
  .manifesto-copy p{padding-left:0}
  .product.a,.product.b,.product.c,.product.d{grid-column:span 6;margin-top:0}
  .footer-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .newsletter{grid-column:1 / -1}
  .nav-links{display:none}
}
@media (max-width:720px){
  :root{--fs-4xl:52px;--fs-ribbon:48px;--fs-3xl:34px;--fs-2xl:26px}
  .wrap{padding:0 18px}
  .hero{min-height:92vh;padding-top:84px}
  .hero-title .line.two{padding-left:16vw}
  .hero-bottom{padding:20px 0 26px}
  .manifesto{padding:48px 0 54px;gap:14px}
  .manifesto-copy p{font-size:var(--fs-lg);line-height:1.4}
  .ribbon h2{text-align:left;padding-left:2px}
  .products{padding:48px 0 56px}
  .product-grid{grid-template-columns:minmax(0,1fr);gap:30px}
  .product.a,.product.b,.product.c,.product.d{grid-column:auto}
  .quick-view{opacity:1}
  .footer-grid{grid-template-columns:minmax(0,1fr);gap:28px}
  .footer-col a{min-height:44px}
  a,button,input{min-height:44px}
  a,button{min-width:44px}
}
"""


def _noise() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="180" height="180" viewBox="0 0 180 180">'
        '<filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" stitchTiles="stitch"/></filter>'
        '<rect width="180" height="180" filter="url(#n)"/>'
        '</svg>'
    )


def _hero_bg() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000">'
        '<rect width="1600" height="1000" fill="#1B0E0D"/>'
        '<rect x="0" y="0" width="1600" height="1000" fill="#2A1C1A"/>'
        '<path d="M1050 120 C1180 180 1260 360 1210 560 C1170 720 1060 820 930 860 L900 1000 L1350 1000 C1460 820 1490 520 1420 300 C1370 150 1250 60 1120 40 Z" fill="#D9D9D9" opacity=".55"/>'
        '<path d="M760 260 C880 320 930 480 890 620 C850 760 760 850 640 900 L640 1000 L860 1000 C1000 840 1040 560 980 380 C940 250 860 180 760 150 Z" fill="#E3E2DE" opacity=".25"/>'
        '<circle cx="1220" cy="380" r="120" fill="#1B0E0D" opacity=".65"/>'
        '<path d="M0 760 L1600 620 L1600 1000 L0 1000 Z" fill="#1B0E0D" opacity=".55"/>'
        '<path d="M120 180 L620 120 L520 320 L80 340 Z" fill="#E3E2DE" opacity=".14"/>'
        '<path d="M1320 80 L1520 140 L1480 420 L1280 360 Z" fill="#C72A09" opacity=".35"/>'
        '</svg>'
    )


def _garment(kind: int) -> str:
    if kind == 0:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1000" viewBox="0 0 800 1000">'
            '<rect width="800" height="1000" fill="#D9D9D9"/>'
            '<rect x="80" y="80" width="640" height="840" fill="#E3E2DE"/>'
            '<path d="M300 150 L500 150 L560 280 L640 340 L590 470 L540 430 L540 860 L260 860 L260 430 L210 470 L160 340 L240 280 Z" fill="#1B0E0D"/>'
            '<path d="M300 150 L400 260 L500 150" fill="none" stroke="#E3E2DE" stroke-width="8"/>'
            '<path d="M400 260 L400 860" stroke="#C72A09" stroke-width="10"/>'
            '<circle cx="400" cy="340" r="14" fill="#31EF07"/>'
            '<circle cx="400" cy="430" r="14" fill="#31EF07"/>'
            '<rect x="270" y="880" width="260" height="14" fill="#1B0E0D"/>'
            '</svg>'
        )
    if kind == 1:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1000" viewBox="0 0 800 1000">'
            '<rect width="800" height="1000" fill="#1B0E0D"/>'
            '<rect x="70" y="70" width="660" height="860" fill="#D9D9D9"/>'
            '<path d="M250 260 L550 260 L590 700 L500 700 L480 520 L470 860 L330 860 L320 520 L300 700 L210 700 Z" fill="#1B0E0D"/>'
            '<path d="M260 260 L400 200 L540 260" fill="none" stroke="#C72A09" stroke-width="12"/>'
            '<rect x="320" y="760" width="160" height="18" fill="#31EF07"/>'
            '<path d="M250 360 L550 360" stroke="#E3E2DE" stroke-width="6" stroke-dasharray="18 12"/>'
            '</svg>'
        )
    if kind == 2:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1000" viewBox="0 0 800 1000">'
            '<rect width="800" height="1000" fill="#E3E2DE"/>'
            '<circle cx="400" cy="470" r="250" fill="#D9D9D9"/>'
            '<path d="M290 300 L510 300 L560 520 L530 780 L270 780 L240 520 Z" fill="#1B0E0D"/>'
            '<path d="M290 300 C350 240 450 240 510 300" fill="none" stroke="#1B0E0D" stroke-width="22"/>'
            '<rect x="330" y="460" width="140" height="160" fill="#C72A09"/>'
            '<path d="M330 540 L470 540" stroke="#E3E2DE" stroke-width="8"/>'
            '<rect x="360" y="800" width="80" height="30" fill="#31EF07"/>'
            '</svg>'
        )
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1000" viewBox="0 0 800 1000">'
        '<rect width="800" height="1000" fill="#1B0E0D"/>'
        '<rect x="80" y="80" width="640" height="840" fill="#D9D9D9"/>'
        '<path d="M180 280 L620 220 L640 420 L560 720 L240 780 L160 500 Z" fill="#1B0E0D"/>'
        '<path d="M180 280 L400 360 L620 220" fill="none" stroke="#E3E2DE" stroke-width="8"/>'
        '<path d="M400 360 L360 760" stroke="#C72A09" stroke-width="14"/>'
        '<path d="M240 780 L220 900 M560 720 L580 880" stroke="#1B0E0D" stroke-width="18"/>'
        '<circle cx="400" cy="520" r="18" fill="#31EF07"/>'
        '</svg>'
    )


def render() -> str:
    body = f"""
<div class="grain" aria-hidden="true"></div>
<header class="nav" data-purl-section="header">
  <div class="wrap nav-inner">
    <a class="brand" href="#main">Season 04 <span>AW/26</span></a>
    <nav class="nav-links" aria-label="Primary navigation"><a href="#products">Shop</a><a href="#manifesto">Editorial</a><a href="#products">Lookbook</a></nav>
    <div class="nav-tools"><a href="#newsletter">Search</a><a href="#newsletter">Cart (0)</a></div>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    {img(_hero_bg(), 'High-contrast grayscale editorial fashion backdrop', 1600, 1000, css_class='hero-bg')}
    <div class="hero-inner">
      <div class="wrap">
        <div class="hero-meta mono"><span>Season 04 — Autumn / Winter</span><span>Lookbook 01 / 04</span></div>
        <h1 class="hero-title"><span class="line">Season</span><span class="line two">04</span></h1>
        <div class="hero-bottom">
          <p>Raw silhouettes, honest materials and outerwear built to be worn hard. A wardrobe for the in-between months.</p>
          <a class="hero-cta" href="#products">Shop the drop ↗</a>
        </div>
      </div>
    </div>
  </section>
  <section class="manifesto" id="manifesto" data-purl-section="manifesto">
    <div class="wrap" style="display:contents">
      <div class="manifesto-label mono">Manifesto</div>
      <div class="manifesto-copy">
        <h2>Clothes for the weather you did not check.</h2>
        <p>We design in <em>small runs</em> with mills we can visit. No seasonal noise, no logo overload. Just <em>heavy cotton, honest seams</em> and shapes that get better with wear.</p>
      </div>
    </div>
  </section>
  <section class="ribbon" data-purl-section="category" aria-label="Outerwear collection">
    <h2>Outerwear</h2>
  </section>
  <section class="products" id="products" data-purl-section="products">
    <div class="wrap">
      <div class="products-head"><h2>The edit — 04 pieces</h2><p>Limited run. Restocked once, never repeated.</p></div>
      <div class="product-grid">
        <a class="product a" href="#newsletter"><div class="product-media">{img(_garment(0), 'Season 04 heavy cotton coat in charcoal', 800, 1000)}<span class="quick-view">Quick view</span></div><div class="product-info"><h3>Shell Coat 01</h3><span class="price">$420</span></div></a>
        <a class="product b" href="#newsletter"><div class="product-media">{img(_garment(1), 'Season 04 cargo trouser in black', 800, 1000)}<span class="quick-view">Quick view</span></div><div class="product-info"><h3>Cargo Pant 02</h3><span class="price">$210</span></div></a>
        <a class="product c" href="#newsletter"><div class="product-media">{img(_garment(2), 'Season 04 structured bag in black and rust', 800, 1000)}<span class="quick-view">Quick view</span></div><div class="product-info"><h3>Utility Bag 03</h3><span class="price">$180</span></div></a>
        <a class="product d" href="#newsletter"><div class="product-media">{img(_garment(3), 'Season 04 cropped field jacket in black', 800, 1000)}<span class="quick-view">Quick view</span></div><div class="product-info"><h3>Field Jacket 04</h3><span class="price">$360</span></div></a>
      </div>
    </div>
  </section>
</main>
<footer id="newsletter" data-purl-section="footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-col"><h3>Collection</h3><a href="#products">Outerwear</a><a href="#products">Trousers</a><a href="#products">Accessories</a><a href="#products">Archive</a></div>
      <div class="footer-col"><h3>Editorial</h3><a href="#manifesto">Manifesto</a><a href="#products">Lookbook</a><a href="#manifesto">Materials</a></div>
      <div class="footer-col"><h3>Support</h3><a href="#newsletter">Sizing</a><a href="#newsletter">Shipping</a><a href="#newsletter">Returns</a></div>
      <div class="newsletter">
        <h3>Join the dispatch</h3>
        <p>One note when a new run lands. No noise in between.</p>
        <form action="#newsletter" method="get">
          <label for="dispatch-email">Email address</label>
          <input id="dispatch-email" type="email" name="email" placeholder="you@example.com" autocomplete="email" required>
          <button class="send-button" type="submit">Send</button>
        </form>
      </div>
    </div>
    <div class="ghost-title" aria-hidden="true">Season 04</div>
  </div>
</footer>
"""
    css = CSS.replace('NOISE', _noise())
    return document(
        title='Season 04 — Brutalist commerce',
        description='A high-fashion brutalist ecommerce page with massive split typography, raw noise texture, asymmetric product grid and neon quick-view badges.',
        lang='en',
        css=css,
        body=body,
        theme_color=P['dark'],
    )
