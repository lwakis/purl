"""Preview for the Editorial Waitlist prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'bg': '#181818',
    'beige': '#EBDCC4',
    'coral': '#DC9F85',
    'muted': '#B6A596',
    'line': '#35211A',
    'outline': '#66473B',
}

CSS = """
:root{
  --bg:#181818;--beige:#EBDCC4;--coral:#DC9F85;--muted:#B6A596;--line:#35211A;--outline:#66473B;
  --display:"Helvetica Neue",Arial,sans-serif;--body:system-ui,-apple-system,"Segoe UI",sans-serif;
  --fs-xs:12px;--fs-sm:13px;--fs-base:14px;--fs-md:16px;--fs-lg:18px;--fs-xl:24px;--fs-2xl:32px;--fs-3xl:48px;--fs-hero:160px;
  --r:4px;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--beige);font-family:var(--body);font-size:var(--fs-base);line-height:1.5;position:relative;overflow-x:hidden}
body::after{content:"";position:fixed;inset:0;z-index:40;pointer-events:none;opacity:.035;background-image:url("NOISE");background-size:160px 160px}
a{color:inherit;text-decoration:none;display:inline-flex;align-items:center}
button,input{font:inherit}
h1,h2,h3{margin:0;font-family:var(--display);font-weight:800;text-transform:uppercase;letter-spacing:-.04em;line-height:.88;overflow-wrap:anywhere}
h2{font-size:var(--fs-3xl);line-height:.95}
h3{font-size:var(--fs-xl);line-height:1;letter-spacing:-.02em}
p{margin:0;overflow-wrap:anywhere}
.wrap{width:100%;max-width:1440px;margin:0 auto;padding:0 32px}
.top{position:absolute;top:0;left:0;right:0;z-index:20}
.top-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:64px;padding-top:10px}
.brand-id{font-size:var(--fs-xs);letter-spacing:.18em;text-transform:uppercase;color:var(--muted);font-weight:600}
.top-line{flex:1;height:1px;background:var(--line);margin:0 10px}
.status{font-size:var(--fs-xs);letter-spacing:.18em;text-transform:uppercase;color:var(--coral);font-weight:600;white-space:nowrap}
.hero{position:relative;min-height:100vh;display:flex;flex-direction:column;justify-content:space-between;padding:120px 0 36px}
.hero-top{display:flex;flex-direction:column;align-items:center;text-align:center;position:relative}
.kicker{display:inline-flex;align-items:center;gap:12px;font-size:var(--fs-xs);letter-spacing:.22em;text-transform:uppercase;color:var(--muted);font-weight:600;margin-bottom:18px}
.kicker::before{content:"";width:24px;height:1px;background:var(--coral)}
.headline{position:relative;font-size:var(--fs-hero);line-height:.82;letter-spacing:-.06em;color:var(--beige);margin:0;white-space:nowrap}
.headline .echo{position:absolute;left:5px;top:5px;z-index:-1;color:transparent;-webkit-text-stroke:1px var(--outline);pointer-events:none;user-select:none}
.headline-sub{display:flex;align-items:center;justify-content:center;gap:14px;margin-top:22px;font-size:var(--fs-sm);letter-spacing:.18em;text-transform:uppercase;color:var(--muted)}
.headline-sub span{width:44px;height:1px;background:var(--line)}
.hero-bottom{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:64px;align-items:end;margin-top:64px;padding-top:26px;border-top:1px solid var(--line)}
.statement h2{max-width:560px;margin-bottom:18px;font-size:var(--fs-2xl);line-height:1.02}
.statement p{max-width:460px;font-size:var(--fs-md);line-height:1.55;color:var(--muted);font-weight:300}
.statement .count{display:flex;gap:28px;margin-top:26px;padding-top:18px;border-top:1px solid var(--line)}
.count div strong{display:block;font-family:var(--display);font-size:var(--fs-xl);letter-spacing:-.03em;color:var(--beige);font-weight:800}
.count div span{display:block;font-size:var(--fs-xs);letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-top:4px}
.form-block{padding:24px;border:1px solid var(--line);border-radius:var(--r);background:rgba(235,220,196,.03)}
.form-block h3{margin-bottom:8px}
.form-block > p{font-size:var(--fs-sm);color:var(--muted);margin-bottom:22px;max-width:380px}
form{display:grid;gap:16px}
.field{display:block}
.field span{display:block;font-size:var(--fs-xs);letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-bottom:6px;font-weight:600}
.field input{width:100%;min-height:48px;padding:8px 0;border:0;border-bottom:1px solid var(--muted);border-radius:0;background:transparent;color:var(--beige);font-size:var(--fs-md);outline:0}
.field input::placeholder{color:var(--outline);opacity:1}
.field input:focus{border-bottom-color:var(--coral)}
.submit-button{display:inline-flex;align-items:center;justify-content:space-between;gap:14px;width:100%;min-height:50px;padding:0 16px;border:1px solid var(--beige);border-radius:var(--r);background:var(--beige);color:var(--bg);font-size:var(--fs-sm);letter-spacing:.14em;text-transform:uppercase;font-weight:800;cursor:pointer;transition:background 160ms ease,border-color 160ms ease}
.submit-button:hover,.submit-button:focus-visible{background:var(--coral);border-color:var(--coral)}
.form-note{font-size:var(--fs-xs);color:var(--muted);line-height:1.5}
.form-note a{color:var(--coral);text-decoration:underline;text-underline-offset:3px}
.badge-wrap{position:absolute;right:28px;bottom:30px;width:72px;height:72px;display:flex;align-items:center;justify-content:center}
.badge{width:72px;height:72px;border-radius:50%;border:1px solid var(--line);display:flex;align-items:center;justify-content:center;background:var(--bg)}
.badge img{width:58px;height:58px;display:block;animation:spin 12s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.manifesto{padding:88px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.manifesto-grid{display:grid;grid-template-columns:1fr 1.4fr;gap:56px;align-items:start}
.manifesto-label{font-size:var(--fs-xs);letter-spacing:.2em;text-transform:uppercase;color:var(--coral);font-weight:600}
.manifesto h2{font-size:var(--fs-3xl);max-width:620px;margin-bottom:24px}
.manifesto p{max-width:560px;font-size:var(--fs-md);color:var(--muted);line-height:1.6;margin-bottom:14px;font-weight:300}
.principles{list-style:none;margin:34px 0 0;padding:0;border-top:1px solid var(--line)}
.principles li{display:grid;grid-template-columns:56px 1fr;gap:18px;padding:18px 0;border-bottom:1px solid var(--line);align-items:baseline}
.principles b{font-family:var(--display);font-size:var(--fs-sm);letter-spacing:.12em;color:var(--coral);font-weight:700}
.principles strong{display:block;font-size:var(--fs-md);font-weight:600;color:var(--beige);margin-bottom:4px}
.principles span{display:block;font-size:var(--fs-sm);color:var(--muted);line-height:1.5}
.ticker{overflow:hidden;border-bottom:1px solid var(--line);padding:16px 0;background:var(--bg)}
.ticker-inner{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px 30px;font-size:var(--fs-xs);letter-spacing:.18em;text-transform:uppercase;color:var(--muted)}
.ticker-inner span::before{content:"—";color:var(--coral);margin-right:10px}
footer{padding:28px 0 34px}
.footer-inner{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;font-size:var(--fs-xs);letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.footer-links{display:flex;flex-wrap:wrap;gap:10px 24px}
.footer-links a:hover,.footer-links a:focus-visible{color:var(--coral)}
@media (prefers-reduced-motion:reduce){.badge img{animation:none}}
@media (max-width:980px){
  .hero-bottom{grid-template-columns:minmax(0,1fr);gap:32px}
  .manifesto-grid{grid-template-columns:minmax(0,1fr);gap:24px}
  .badge-wrap{position:static;margin:28px auto 0}
}
@media (max-width:720px){
  :root{--fs-hero:52px;--fs-3xl:34px;--fs-2xl:26px}
  .wrap{padding:0 18px}
  .hero{min-height:auto;padding:104px 0 28px}
  .headline .echo{left:3px;top:3px}
  .headline-sub{font-size:var(--fs-xs);letter-spacing:.12em;flex-wrap:wrap;text-align:center}
  .hero-bottom{margin-top:36px}
  .statement .count{flex-wrap:wrap;gap:18px 26px}
  .form-block{padding:18px}
  .manifesto{padding:56px 0}
  .principles li{grid-template-columns:44px 1fr;gap:10px}
  .top-line{display:none}
  .top-inner{flex-wrap:wrap;gap:8px}
  a,button,input{min-height:44px}
  a,button{min-width:44px}
  .footer-links a{display:inline-flex;align-items:center}
}
"""


def _noise() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160">'
        '<filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/></filter>'
        '<rect width="160" height="160" filter="url(#n)" opacity=".8"/>'
        '</svg>'
    )


def _badge() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">'
        '<defs><path id="circ" d="M40,40 m-28,0 a28,28 0 1,1 56,0 a28,28 0 1,1 -56,0"/></defs>'
        '<text font-family="system-ui,sans-serif" font-size="12" font-weight="700" letter-spacing=".8" fill="#B6A596"><textPath href="#circ" startOffset="0%">WAITLIST • WAITLIST • </textPath></text>'
        '</svg>'
    )


def render() -> str:
    body = f"""
<header class="top" data-purl-section="header">
  <div class="wrap top-inner">
    <a class="brand-id" href="#main">PURL — PROTOCOL 01</a>
    <span class="top-line" aria-hidden="true"></span>
    <span class="status">Invite only</span>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    <div class="wrap">
      <div class="hero-top">
        <p class="kicker">Early access</p>
        <h1 class="headline">Access<span class="echo" aria-hidden="true">Access</span></h1>
        <p class="headline-sub"><span aria-hidden="true"></span>A quiet room for considered work<span aria-hidden="true"></span></p>
      </div>
      <div class="hero-bottom" id="access">
        <div class="statement">
          <h2>We are opening a small number of seats.</h2>
          <p>Not a launch. Not a countdown. A slow release of access for people who care about typography, pace and the details that make a room feel finished.</p>
          <div class="count">
            <div><strong>01</strong><span>Cohort</span></div>
            <div><strong>120</strong><span>Seats</span></div>
            <div><strong>Autumn</strong><span>Opening</span></div>
          </div>
        </div>
        <div class="form-block">
          <h3>Request an invitation</h3>
          <p>Leave an address and we will write once when a seat opens. No newsletters, no drip sequence.</p>
          <form action="#access" method="get">
            <label class="field"><span>Email address</span><input type="email" name="email" placeholder="you@studio.com" autocomplete="email" required></label>
            <button class="submit-button" type="submit"><span>Request an invite</span><span aria-hidden="true">↗</span></button>
          </form>
          <p class="form-note" style="margin-top:14px">By requesting access you agree to our <a href="#manifesto">privacy note</a>. We never share your address.</p>
        </div>
      </div>
      <div class="badge-wrap" aria-hidden="true">
        <div class="badge">{img(_badge(), "", 58, 58)}</div>
      </div>
    </div>
  </section>
  <section class="manifesto" id="manifesto" data-purl-section="manifesto">
    <div class="wrap manifesto-grid">
      <div class="manifesto-label">Manifesto — 01</div>
      <div>
        <h2>Fewer things, made with more attention.</h2>
        <p>We think the best tools feel like a well-set page: quiet enough to think in, precise enough to trust. This first release is intentionally small, so every detail can be answered for.</p>
        <ul class="principles">
          <li><b>01</b><div><strong>Invitation over urgency</strong><span>No countdown timers and no manufactured scarcity. Just a clear door and a real opening date.</span></div></li>
          <li><b>02</b><div><strong>Typography as interface</strong><span>Hierarchy carries the page. No decorative cards, no floating widgets, no noise that does not earn its place.</span></div></li>
          <li><b>03</b><div><strong>Built to be read slowly</strong><span>Warm paper tones, tight headlines and generous margins. A page that respects your attention.</span></div></li>
        </ul>
      </div>
    </div>
  </section>
  <section class="ticker" data-purl-section="details">
    <div class="wrap ticker-inner"><span>Private beta</span><span>Limited seats</span><span>By invitation</span><span>Opening autumn 2026</span></div>
  </section>
</main>
<footer data-purl-section="footer">
  <div class="wrap footer-inner"><span>© 2026 Protocol 01</span><div class="footer-links"><a href="#manifesto">Manifesto</a><a href="#access">Request access</a><a href="#manifesto">Privacy</a></div></div>
</footer>
"""
    css = CSS.replace('NOISE', _noise())
    return document(
        title='Editorial Waitlist — Quiet access',
        description='A dark matte editorial waitlist page with oversized uppercase typography, outlined echo headline and an underline email capture form.',
        lang='en',
        css=css,
        body=body,
        theme_color=P['bg'],
    )
