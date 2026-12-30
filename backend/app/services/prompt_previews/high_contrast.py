"""Preview for the Super Travel high-contrast landing prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'bg': '#F2F2F2',
    'ink': '#111111',
    'muted': '#5E5E5E',
    'gray1': '#BFBFBF',
    'gray2': '#C9C9C9',
    'gray3': '#D1D1D1',
    'gray4': '#D9D9D9',
    'line': '#DEDEDE',
}

CSS = """
:root{
  --bg:#F2F2F2;--ink:#111111;--muted:#5E5E5E;--gray1:#BFBFBF;--gray2:#C9C9C9;--gray3:#D1D1D1;--gray4:#D9D9D9;--line:#DEDEDE;
  --display:"Arial Black","Helvetica Neue",Arial,sans-serif;--body:system-ui,-apple-system,"Segoe UI",sans-serif;
  --fs-xs:12px;--fs-sm:13px;--fs-base:14px;--fs-md:16px;--fs-lg:18px;--fs-xl:24px;--fs-2xl:32px;--fs-3xl:48px;--fs-hero:168px;
  --r-pill:999px;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--body);font-size:var(--fs-md);line-height:1.55}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none;display:inline-flex;align-items:center}
button{font:inherit}
h1,h2,h3{margin:0;font-family:var(--display);font-weight:900;letter-spacing:-.05em;line-height:.9;text-transform:uppercase;overflow-wrap:anywhere}
h2{font-size:var(--fs-3xl)}
h3{font-size:var(--fs-xl);line-height:1;letter-spacing:-.03em}
p{margin:0;overflow-wrap:anywhere}
.wrap{width:100%;max-width:1320px;margin:0 auto;padding:0 32px}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.nav{position:sticky;top:0;z-index:30;height:80px;background:rgba(242,242,242,.9);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.nav-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;height:80px}
.brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-md);font-weight:900;letter-spacing:-.04em;text-transform:uppercase}
.brand-mark{width:28px;height:28px;border-radius:var(--r-pill);border:1px solid var(--ink);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-xs);font-family:var(--body);font-weight:700}
.nav-links{display:flex;align-items:center;gap:28px;font-size:var(--fs-sm);font-weight:600;text-transform:uppercase;letter-spacing:.08em}
.nav-links a{min-height:44px;transition:color 120ms ease}
.nav-links a:hover,.nav-links a:focus-visible{color:var(--muted)}
.nav-cta{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 20px;border-radius:var(--r-pill);border:1px solid var(--ink);background:transparent;color:var(--ink);font-size:var(--fs-xs);font-weight:700;text-transform:uppercase;letter-spacing:.1em;transition:background 140ms ease,color 140ms ease}
.nav-cta:hover,.nav-cta:focus-visible{background:var(--ink);color:var(--bg)}
.hero{position:relative;min-height:78vh;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:80px 0 64px;overflow:hidden;border-bottom:1px solid var(--line)}
.eyebrow{font-size:var(--fs-xs);letter-spacing:.2em;text-transform:uppercase;color:var(--muted);font-weight:700;margin-bottom:22px}
.echo-wrap{position:relative;display:inline-block;max-width:100%}
.headline{position:relative;z-index:5;font-size:var(--fs-hero);line-height:.8;letter-spacing:-.07em;margin:0;white-space:nowrap}
.echo-layer{position:absolute;left:0;top:0;z-index:1;font-family:var(--display);font-weight:900;font-size:var(--fs-hero);line-height:.8;letter-spacing:-.07em;text-transform:uppercase;white-space:nowrap;pointer-events:none;user-select:none}
.echo-1{color:var(--gray4);transform:translate(-.04em,-.04em)}
.echo-2{color:var(--gray3);transform:translate(-.08em,-.08em)}
.echo-3{color:var(--gray2);transform:translate(-.12em,-.12em)}
.echo-4{color:var(--gray1);transform:translate(-.16em,-.16em)}
.hero-copy{max-width:520px;margin:26px auto 26px;font-size:var(--fs-lg);color:var(--muted);line-height:1.5}
.hero-actions{display:flex;flex-wrap:wrap;justify-content:center;gap:12px}
.cta-main{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:48px;padding:0 24px;border-radius:var(--r-pill);border:1px solid var(--ink);background:var(--ink);color:var(--bg);font-size:var(--fs-xs);font-weight:700;text-transform:uppercase;letter-spacing:.12em;transition:background 140ms ease,color 140ms ease}
.cta-main:hover,.cta-main:focus-visible{background:transparent;color:var(--ink)}
.ghost-link{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 22px;border-radius:var(--r-pill);border:1px solid var(--gray1);color:var(--ink);font-size:var(--fs-xs);font-weight:700;text-transform:uppercase;letter-spacing:.12em;transition:border-color 140ms ease}
.ghost-link:hover,.ghost-link:focus-visible{border-color:var(--ink)}
.info{padding:72px 0;border-bottom:1px solid var(--line)}
.info-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px}
.info-item{padding-top:18px;border-top:2px solid var(--ink)}
.info-num{display:block;font-family:var(--display);font-size:var(--fs-sm);letter-spacing:.04em;margin-bottom:26px}
.info-item h3{margin-bottom:12px}
.info-item p{font-size:var(--fs-base);color:var(--muted);line-height:1.6}
.showcase{padding:80px 0 96px;border-bottom:1px solid var(--line);overflow:hidden}
.showcase-head{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:20px;margin-bottom:36px}
.showcase-head h2{max-width:680px}
.showcase-head p{max-width:320px;font-size:var(--fs-base);color:var(--muted);line-height:1.55}
.showcase-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;align-items:start}
.trip{display:block}
.trip:nth-child(2){margin-top:56px}
.pill-frame{position:relative;height:500px;border-radius:var(--r-pill);overflow:hidden;background:var(--gray4);border:1px solid var(--gray1)}
.pill-frame img{width:100%;height:100%;object-fit:cover;transition:transform 400ms ease}
.trip:hover .pill-frame img,.trip:focus-visible .pill-frame img{transform:scale(1.04)}
.pill-overlay{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);min-width:112px;min-height:112px;border-radius:var(--r-pill);border:1px solid var(--ink);background:rgba(242,242,242,.88);display:flex;align-items:center;justify-content:center;text-align:center;font-size:var(--fs-xs);font-weight:700;text-transform:uppercase;letter-spacing:.1em;padding:14px;opacity:0;transition:opacity 180ms ease}
.trip:hover .pill-overlay,.trip:focus-visible .pill-overlay{opacity:1}
.trip-meta{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-top:18px;padding:0 8px}
.trip-meta h3{font-size:var(--fs-lg);letter-spacing:-.03em}
.trip-meta span{font-size:var(--fs-xs);letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:700}
.ticker{border-bottom:1px solid var(--line);padding:18px 0;overflow:hidden}
.ticker-inner{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px 26px;font-family:var(--display);font-size:var(--fs-base);letter-spacing:-.02em;text-transform:uppercase}
.ticker-inner span{color:var(--muted)}
.ticker-inner span:nth-child(odd){color:var(--ink)}
.closing{padding:88px 0;text-align:center}
.closing h2{font-size:var(--fs-3xl);max-width:900px;margin:0 auto 26px;line-height:.94}
.closing .actions{display:flex;justify-content:center;flex-wrap:wrap;gap:12px}
footer{padding:56px 0 30px;border-top:1px solid var(--line)}
.footer-grid{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:32px;padding-bottom:40px}
.footer-brand{font-family:var(--display);font-size:var(--fs-2xl);font-weight:900;letter-spacing:-.05em;text-transform:uppercase;line-height:.95;margin-bottom:14px}
.footer-grid p{max-width:280px;font-size:var(--fs-sm);color:var(--muted);line-height:1.6}
.footer-col h3{font-family:var(--body);font-size:var(--fs-xs);font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-bottom:12px}
.footer-col a{display:flex;align-items:center;min-height:44px;font-size:var(--fs-sm);font-weight:600}
.footer-col a:hover,.footer-col a:focus-visible{color:var(--muted)}
.footer-bottom{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding-top:20px;border-top:1px solid var(--line);font-size:var(--fs-xs);letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
@media (max-width:980px){
  .info-grid{grid-template-columns:minmax(0,1fr);gap:24px}
  .showcase-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .trip:nth-child(2){margin-top:0}
  .pill-frame{height:420px}
  .footer-grid{grid-template-columns:1fr 1fr}
  .nav-links{display:none}
}
@media (max-width:720px){
  :root{--fs-hero:56px;--fs-3xl:32px;--fs-2xl:24px}
  .wrap{padding:0 18px}
  .nav{height:68px}
  .nav-inner{height:68px}
  .hero{min-height:auto;padding:56px 0 48px}
  .hero-copy{font-size:var(--fs-md);margin:20px auto}
  .showcase{padding:56px 0 64px}
  .showcase-grid{grid-template-columns:minmax(0,1fr);gap:30px}
  .pill-frame{height:440px}
  .pill-overlay{opacity:1}
  .closing{padding:60px 0}
  .footer-grid{grid-template-columns:minmax(0,1fr)}
  a,button{min-height:44px}
  a{min-width:44px}
}
"""


def _scene(kind: int) -> str:
    if kind == 0:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="900" viewBox="0 0 640 900">'
            '<rect width="640" height="900" fill="#D9D9D9"/>'
            '<rect x="0" y="470" width="640" height="430" fill="#BFBFBF"/>'
            '<circle cx="430" cy="230" r="110" fill="#F2F2F2"/>'
            '<path d="M0 560 L150 430 L300 540 L430 400 L640 570 L640 900 L0 900 Z" fill="#111111"/>'
            '<path d="M0 680 L190 560 L360 670 L520 540 L640 650 L640 900 L0 900 Z" fill="#5E5E5E"/>'
            '<rect x="96" y="150" width="90" height="260" fill="#F2F2F2"/>'
            '<rect x="110" y="170" width="62" height="60" fill="#BFBFBF"/>'
            '<rect x="110" y="246" width="62" height="60" fill="#BFBFBF"/>'
            '<rect x="110" y="322" width="62" height="60" fill="#BFBFBF"/>'
            '<path d="M0 760 H640" stroke="#D9D9D9" stroke-width="3"/>'
            '<path d="M0 800 H640" stroke="#D9D9D9" stroke-width="3"/>'
            '</svg>'
        )
    if kind == 1:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="900" viewBox="0 0 640 900">'
            '<rect width="640" height="900" fill="#C9C9C9"/>'
            '<circle cx="320" cy="320" r="200" fill="#F2F2F2"/>'
            '<circle cx="320" cy="320" r="120" fill="#D1D1D1"/>'
            '<rect x="0" y="560" width="640" height="340" fill="#111111"/>'
            '<path d="M0 620 L120 560 L240 620 L360 560 L480 620 L600 560 L640 585 L640 900 L0 900 Z" fill="#5E5E5E"/>'
            '<rect x="250" y="470" width="140" height="240" fill="#F2F2F2"/>'
            '<rect x="280" y="520" width="80" height="150" fill="#111111"/>'
            '<rect x="310" y="520" width="20" height="150" fill="#D9D9D9"/>'
            '<path d="M60 160 L250 90 L250 190 Z" fill="#111111"/>'
            '<path d="M580 220 L420 140 L420 260 Z" fill="#BFBFBF"/>'
            '</svg>'
        )
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="900" viewBox="0 0 640 900">'
        '<rect width="640" height="900" fill="#D1D1D1"/>'
        '<rect x="0" y="0" width="640" height="430" fill="#F2F2F2"/>'
        '<circle cx="170" cy="180" r="88" fill="#BFBFBF"/>'
        '<path d="M0 500 C140 420 220 460 320 520 S520 620 640 520 L640 900 L0 900 Z" fill="#111111"/>'
        '<path d="M0 650 C130 590 230 620 330 670 S520 740 640 660 L640 900 L0 900 Z" fill="#5E5E5E"/>'
        '<path d="M110 700 L110 430 M160 700 L160 380 M210 700 L210 450 M260 700 L260 420" stroke="#D9D9D9" stroke-width="10"/>'
        '<rect x="80" y="690" width="220" height="22" fill="#D9D9D9"/>'
        '<path d="M420 560 C460 510 520 510 560 560" stroke="#F2F2F2" stroke-width="6" fill="none"/>'
        '</svg>'
    )


def render() -> str:
    body = f"""
<header class="nav" data-purl-section="header">
  <div class="wrap nav-inner">
    <a class="brand" href="#main"><span class="brand-mark" aria-hidden="true">ST</span>Super Travel</a>
    <nav class="nav-links" aria-label="Primary navigation"><a href="#routes">Destinations</a><a href="#journal">Journal</a><a href="#about">About</a></nav>
    <a class="nav-cta" href="#book">Book a trip</a>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    <div class="wrap">
      <p class="eyebrow">Issue 04 — Summer routes</p>
      <div class="echo-wrap">
        <span class="echo-layer echo-4" aria-hidden="true">Roam</span>
        <span class="echo-layer echo-3" aria-hidden="true">Roam</span>
        <span class="echo-layer echo-2" aria-hidden="true">Roam</span>
        <span class="echo-layer echo-1" aria-hidden="true">Roam</span>
        <h1 class="headline">Roam</h1>
      </div>
      <p class="hero-copy">Slow travel for people who like to look closer. Small routes, long lunches and places that reward a second visit.</p>
      <div class="hero-actions"><a class="cta-main" href="#routes">Explore trips →</a><a class="ghost-link" href="#journal">Read the journal</a></div>
    </div>
  </section>
  <section class="info" id="about" data-purl-section="info">
    <div class="wrap"><h2 class="sr-only">How we travel</h2><div class="info-grid">
      <article class="info-item"><span class="info-num">01</span><h3>Go slow</h3><p>Routes built around fewer stops, longer stays and the kind of morning that does not need a schedule. We plan the train, you take the window seat.</p></article>
      <article class="info-item"><span class="info-num">02</span><h3>Stay close</h3><p>Independent inns, family kitchens and neighbourhood guides. Every place on a Super Travel route is visited by our team before it earns a line.</p></article>
      <article class="info-item"><span class="info-num">03</span><h3>Look again</h3><p>No checklist itineraries. Each trip leaves room for the detour, the second coffee and the view you did not plan for but will remember.</p></article>
    </div></div>
  </section>
  <section class="showcase" id="routes" data-purl-section="showcase">
    <div class="wrap">
      <div class="showcase-head"><h2>Three places worth the pause</h2><p>New routes for late summer, chosen for their pace as much as their postcode.</p></div>
      <div class="showcase-grid">
        <a class="trip" href="#book"><div class="pill-frame">{img(_scene(0), 'Lisbon rooftops and hills at golden hour', 640, 900)}<span class="pill-overlay">View route</span></div><div class="trip-meta"><h3>Lisbon</h3><span>Portugal · 5 days</span></div></a>
        <a class="trip" href="#book"><div class="pill-frame">{img(_scene(1), 'Kyoto temple gate framed by trees', 640, 900)}<span class="pill-overlay">View route</span></div><div class="trip-meta"><h3>Kyoto</h3><span>Japan · 7 days</span></div></a>
        <a class="trip" href="#book"><div class="pill-frame">{img(_scene(2), 'Oslo harbour and mountains at dusk', 640, 900)}<span class="pill-overlay">View route</span></div><div class="trip-meta"><h3>Oslo</h3><span>Norway · 6 days</span></div></a>
      </div>
    </div>
  </section>
  <section class="ticker" id="journal" data-purl-section="journal">
    <div class="wrap ticker-inner"><span>Lisbon</span><span>Kyoto</span><span>Oslo</span><span>Oaxaca</span><span>Marrakech</span><span>Reykjavik</span></div>
  </section>
  <section class="closing" id="book" data-purl-section="cta">
    <div class="wrap">
      <h2>Ready when you are.</h2>
      <div class="actions"><a class="cta-main" href="#main">Start planning</a><a class="ghost-link" href="#routes">See all routes</a></div>
    </div>
  </section>
</main>
<footer data-purl-section="footer">
  <div class="wrap">
    <div class="footer-grid">
      <div><div class="footer-brand">Super<br>Travel</div><p>Small-group routes and quietly excellent places. Independent since 2018.</p></div>
      <div class="footer-col"><h3>Travel</h3><a href="#routes">Destinations</a><a href="#routes">New routes</a><a href="#journal">Journal</a></div>
      <div class="footer-col"><h3>Company</h3><a href="#about">About</a><a href="#about">Our guides</a><a href="#book">Book a trip</a></div>
      <div class="footer-col"><h3>Help</h3><a href="#about">FAQ</a><a href="#about">Privacy</a><a href="#about">Terms</a></div>
    </div>
    <div class="footer-bottom"><span>© 2026 Super Travel</span><span>Designed for the long way round.</span></div>
  </div>
</footer>
"""
    return document(
        title='Super Travel — High-contrast landing',
        description='A high-contrast typographic travel landing page with an echo-stack headline, three-column info grid and pill-shaped showcase imagery.',
        lang='en',
        css=CSS,
        body=body,
        theme_color=P['bg'],
    )
