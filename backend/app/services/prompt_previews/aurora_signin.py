"""Preview for the Aurora Glass sign-in prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'ink': '#0B0F14',
    'ink2': '#121923',
    'aqua': '#2DD4BF',
    'aqua_light': '#5EEAD4',
    'magenta': '#E879F9',
    'slate': '#A7B4C4',
    'white': '#FFFFFF',
}

CSS = """
:root{
  --ink:#0B0F14;--ink2:#121923;--aqua:#2DD4BF;--aqua-light:#5EEAD4;--magenta:#E879F9;--slate:#A7B4C4;--white:#FFFFFF;
  --display:"Space Grotesk","Avenir Next",system-ui,sans-serif;--body:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif;
  --fs-xs:12px;--fs-sm:14px;--fs-base:16px;--fs-lg:18px;--fs-xl:20px;--fs-2xl:24px;--fs-3xl:32px;--fs-4xl:46px;--fs-5xl:62px;
  --r-sm:12px;--r-md:18px;--r-lg:26px;--r-pill:999px;
  --line:rgba(255,255,255,.12);--glass:rgba(255,255,255,.07);--glass2:color-mix(in srgb, var(--white) 11%, transparent);--shadow:color-mix(in srgb, var(--ink) 45%, transparent);
  --ring:color-mix(in srgb, var(--aqua) 30%, transparent);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;color-scheme:dark}
body{margin:0;min-height:100vh;background:var(--ink);color:var(--white);font-family:var(--body);font-size:var(--fs-base);line-height:1.55}
.bg{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;z-index:-1;pointer-events:none}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none}
button,input{font:inherit}
h1,h2,h3{margin:0 0 14px;font-family:var(--display);font-weight:700;letter-spacing:-.03em;line-height:1.06;overflow-wrap:anywhere}
h1{font-size:var(--fs-5xl)}
h2{font-size:var(--fs-3xl)}
h3{font-size:var(--fs-base);line-height:1.3}
p{margin:0 0 16px;color:var(--slate);overflow-wrap:anywhere}
.wrap{width:100%;max-width:1200px;margin:0 auto;padding:0 24px}
.nav{position:sticky;top:0;z-index:30;background:rgba(11,15,20,.66);backdrop-filter:blur(18px) saturate(140%);border-bottom:1px solid var(--line)}
.nav-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:68px}
.brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-lg);font-weight:700}
.mark{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,var(--aqua),var(--magenta));color:var(--ink);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-lg);font-weight:800}
.nav-links{display:flex;align-items:center;gap:26px;font-size:var(--fs-sm);color:var(--slate)}
.nav-links a:hover,.nav-links a:focus-visible{color:var(--white)}
.nav-right{display:flex;align-items:center;gap:14px;font-size:var(--fs-sm)}
.nav-cta{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;border-radius:var(--r-pill);background:var(--white);color:var(--ink);font-weight:700;font-size:var(--fs-sm);transition:background 160ms ease}
.nav-cta:hover,.nav-cta:focus-visible{background:var(--aqua)}
.hero{padding:64px 0 56px}
.hero-grid{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:56px;align-items:center}
.eyebrow{display:inline-flex;align-items:center;gap:8px;padding:7px 13px;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--glass);font-size:var(--fs-sm);color:var(--aqua-light);margin-bottom:22px}
.hero h1{max-width:600px;margin-bottom:20px}
.grad-text{background:linear-gradient(95deg,var(--aqua-light),var(--magenta));-webkit-background-clip:text;background-clip:text;color:transparent}
.hero .lede{font-size:var(--fs-lg);max-width:520px;margin-bottom:26px}
.perks{list-style:none;margin:0 0 30px;padding:0;display:grid;gap:12px}
.perks li{display:flex;gap:11px;align-items:flex-start;font-size:var(--fs-sm);color:var(--white)}
.perks b{flex:none;width:22px;height:22px;border-radius:var(--r-pill);display:inline-flex;align-items:center;justify-content:center;background:color-mix(in srgb, var(--aqua) 16%, transparent);color:var(--aqua);font-size:var(--fs-xs);margin-top:1px}
.proof{display:flex;align-items:center;gap:12px}
.avatars{display:flex}
.avatars img{width:34px;height:34px;border-radius:var(--r-pill);border:2px solid var(--ink);margin-left:-8px}
.avatars img:first-child{margin-left:0}
.proof p{font-size:var(--fs-sm);margin:0}
.proof strong{color:var(--white);font-weight:600}
.card{position:relative;padding:30px;border-radius:var(--r-lg);background:var(--glass);border:1px solid var(--line);box-shadow:0 30px 80px var(--shadow);backdrop-filter:blur(34px) saturate(140%);-webkit-backdrop-filter:blur(34px) saturate(140%);overflow:hidden}
.card::before{content:"";position:absolute;top:-90px;right:-70px;width:220px;height:220px;border-radius:var(--r-pill);background:radial-gradient(circle,color-mix(in srgb, var(--magenta) 30%, transparent),transparent 68%);pointer-events:none}
.card > *{position:relative;z-index:1}
.card-head{text-align:center;margin-bottom:22px}
.card-head .mark{margin:0 auto 14px;width:42px;height:42px;border-radius:12px}
.card-head h2{margin-bottom:6px;font-size:var(--fs-2xl)}
.card-head p{font-size:var(--fs-sm);margin:0}
.socials{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:18px}
.social{display:inline-flex;align-items:center;justify-content:center;gap:9px;min-height:46px;padding:0 12px;border-radius:var(--r-sm);border:1px solid var(--line);background:var(--glass);color:var(--white);font-size:var(--fs-sm);font-weight:600;cursor:pointer;transition:background 160ms ease,border-color 160ms ease}
.social:hover,.social:focus-visible{background:var(--glass2);border-color:color-mix(in srgb, var(--white) 30%, transparent)}
.social img{width:18px;height:18px}
.divider{display:flex;align-items:center;gap:12px;margin:0 0 18px;font-size:var(--fs-xs);color:var(--slate);text-transform:uppercase;letter-spacing:.12em}
.divider::before,.divider::after{content:"";height:1px;flex:1;background:var(--line)}
.field{display:block;margin-bottom:14px}
.field span.label{display:block;font-size:var(--fs-sm);color:var(--white);font-weight:600;margin-bottom:6px}
.input-wrap{display:flex;align-items:center;gap:10px;min-height:48px;padding:0 14px;border-radius:var(--r-sm);border:1px solid var(--line);background:var(--glass);transition:border-color 160ms ease,box-shadow 160ms ease}
.input-wrap input{width:100%;min-height:46px;border:0;outline:0;background:transparent;color:var(--white);font-size:var(--fs-base)}
.input-wrap input::placeholder{color:var(--slate)}
.input-wrap .ico{color:var(--slate);font-size:var(--fs-base);width:18px;text-align:center}
.field.focused .input-wrap{border-color:var(--aqua);background:color-mix(in srgb, var(--aqua) 8%, transparent);box-shadow:0 0 0 4px var(--ring),0 0 26px color-mix(in srgb, var(--aqua) 35%, transparent)}
.field.focused .ico{color:var(--aqua)}
.field-row{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:4px 0 20px;font-size:var(--fs-sm)}
.check{position:relative;display:inline-flex;align-items:center;gap:9px;min-height:44px;color:var(--slate);cursor:pointer}
.check input{position:absolute;left:0;top:0;width:44px;height:44px;opacity:0;margin:0;cursor:pointer}
.check .box{width:18px;height:18px;border-radius:6px;border:1px solid color-mix(in srgb, var(--white) 28%, transparent);background:color-mix(in srgb, var(--aqua) 18%, transparent);display:inline-flex;align-items:center;justify-content:center;color:var(--aqua);font-size:var(--fs-xs);font-weight:800}
.forgot{display:inline-flex;align-items:center;min-height:44px;color:var(--aqua-light);font-weight:600}
.forgot:hover,.forgot:focus-visible{text-decoration:underline}
.cta-main{display:flex;align-items:center;justify-content:center;width:100%;min-height:50px;border:0;border-radius:var(--r-pill);background:linear-gradient(100deg,var(--aqua-light),var(--aqua) 45%,var(--magenta));color:var(--ink);font-weight:800;font-size:var(--fs-base);cursor:pointer;box-shadow:0 12px 30px color-mix(in srgb, var(--aqua) 22%, transparent);transition:filter 160ms ease}
.cta-main:hover,.cta-main:focus-visible{filter:brightness(1.06)}
.card-foot{text-align:center;margin:16px 0 0;font-size:var(--fs-sm);color:var(--slate)}
.card-foot a{display:inline-flex;align-items:center;min-height:44px;color:var(--white);font-weight:600;text-decoration:underline;text-underline-offset:3px}
.trust{padding:0 0 42px}
.trust-box{border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:22px 0;text-align:center}
.trust-box p{font-size:var(--fs-xs);letter-spacing:.14em;text-transform:uppercase;margin-bottom:12px}
.logos{display:flex;flex-wrap:wrap;justify-content:center;gap:10px 32px;font-family:var(--display);font-size:var(--fs-base);font-weight:600;color:var(--slate)}
footer{padding:26px 0 30px}
.footer-inner{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;font-size:var(--fs-sm);color:var(--slate)}
.footer-links{display:flex;flex-wrap:wrap;gap:8px 22px}
.footer-links a:hover,.footer-links a:focus-visible{color:var(--white)}
@media (max-width:980px){
  .hero-grid{grid-template-columns:minmax(0,1fr);gap:34px}
  .card{order:-1;max-width:540px;margin:0 auto;width:100%}
  .nav-links{display:none}
}
@media (max-width:720px){
  :root{--fs-5xl:40px;--fs-3xl:26px}
  .wrap{padding:0 18px}
  .hero{padding:36px 0 40px}
  .hero .lede{font-size:var(--fs-base)}
  .card{padding:22px}
  .socials{grid-template-columns:minmax(0,1fr)}
  .field-row{flex-wrap:wrap}
  a,button,input{min-height:44px}
  a,button{min-width:44px}
  .nav-right a:not(.nav-cta),.footer-links a{display:inline-flex;align-items:center}
}
"""


def _bg() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1100" viewBox="0 0 1600 1100">'
        '<defs>'
        '<radialGradient id="a" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#CCFBF1"/><stop offset=".3" stop-color="#5EEAD4"/><stop offset=".62" stop-color="#2DD4BF"/><stop offset="1" stop-color="#0F766E" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="b" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FBE9FF"/><stop offset=".35" stop-color="#F0ABFC"/><stop offset=".68" stop-color="#E879F9"/><stop offset="1" stop-color="#A21CAF" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="c" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#38BDF8"/><stop offset=".5" stop-color="#6366F1"/><stop offset="1" stop-color="#312E81" stop-opacity="0"/></radialGradient>'
        '<pattern id="grid" width="56" height="56" patternUnits="userSpaceOnUse"><path d="M56 0H0V56" fill="none" stroke="#FFFFFF" stroke-opacity=".06"/></pattern>'
        '<radialGradient id="mask" cx="50%" cy="42%" r="62%"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#000000"/></radialGradient>'
        '<mask id="fade"><rect width="1600" height="1100" fill="url(#mask)"/></mask>'
        '</defs>'
        '<rect width="1600" height="1100" fill="#0B0F14"/>'
        '<rect width="1600" height="1100" fill="url(#grid)" mask="url(#fade)"/>'
        '<circle cx="260" cy="170" r="310" fill="url(#a)" opacity=".55"/>'
        '<circle cx="1300" cy="120" r="290" fill="url(#b)" opacity=".38"/>'
        '<circle cx="1180" cy="820" r="320" fill="url(#c)" opacity=".5"/>'
        '<circle cx="180" cy="880" r="290" fill="url(#b)" opacity=".26"/>'
        '<circle cx="760" cy="520" r="260" fill="url(#a)" opacity=".16"/>'
        '</svg>'
    )


def _avatar(initials: str, bg: str, fg: str) -> str:
    return svg_uri(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">'
        f'<rect width="80" height="80" fill="{bg}"/>'
        f'<text x="40" y="51" font-family="system-ui,sans-serif" font-size="28" font-weight="700" fill="{fg}" text-anchor="middle">{initials}</text>'
        f'</svg>'
    )


def _google() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40">'
        '<path fill="#4285F4" d="M36 20.4c0-1.3-.1-2.5-.4-3.6H20v6.8h9c-.4 2-1.6 3.8-3.3 4.9v4.1h5.4C34.4 29.5 36 25.4 36 20.4z"/>'
        '<path fill="#34A853" d="M20 37c4.3 0 7.9-1.4 10.5-3.8l-5.4-4.1c-1.5 1-3.4 1.6-5.1 1.6-4.1 0-7.6-2.8-8.9-6.5H5.6v4.2C8.2 33.9 13.7 37 20 37z"/>'
        '<path fill="#FBBC05" d="M11.1 24.2c-.3-1-.5-2-.5-3.2s.2-2.2.5-3.2v-4.2H5.6C4.6 15.6 4 17.7 4 21s.6 5.4 1.6 7.4z"/>'
        '<path fill="#EA4335" d="M20 11.3c2.3 0 4.4.8 6 2.3l4.5-4.5C27.9 6.6 24.3 5 20 5 13.7 5 8.2 8.1 5.6 13.6l5.5 4.2c1.3-3.7 4.8-6.5 8.9-6.5z"/>'
        '</svg>'
    )


def _github() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40">'
        '<circle cx="20" cy="20" r="17" fill="#FFFFFF"/>'
        '<path fill="#0B0F14" d="M20 7a13 13 0 00-4.1 25.3c.6.1.9-.3.9-.7v-2.4c-3.6.8-4.4-1.5-4.4-1.5-.6-1.5-1.4-1.9-1.4-1.9-1.2-.8.1-.8.1-.8 1.3.1 2 1.3 2 1.3 1.2 2 3.1 1.4 3.8 1.1.1-.8.5-1.4.8-1.7-2.9-.3-5.9-1.4-5.9-6.4 0-1.4.5-2.6 1.3-3.5-.1-.3-.6-1.6.1-3.4 0 0 1.1-.3 3.5 1.3a12 12 0 016.4 0c2.4-1.6 3.5-1.3 3.5-1.3.7 1.8.2 3.1.1 3.4.8.9 1.3 2.1 1.3 3.5 0 5-3 6.1-5.9 6.4.5.4.9 1.2.9 2.4v3.5c0 .4.3.8.9.7A13 13 0 0020 7z"/>'
        '</svg>'
    )


def render() -> str:
    body = f"""
<img class="bg" src="{_bg()}" alt="" width="1600" height="1100" aria-hidden="true">
<header class="nav" data-purl-section="header">
  <div class="wrap nav-inner">
    <a class="brand" href="#main"><span class="mark" aria-hidden="true">✦</span>Lumina</a>
    <nav class="nav-links" aria-label="Primary navigation"><a href="#main">Product</a><a href="#main">Library</a><a href="#main">Pricing</a><a href="#main">Docs</a></nav>
    <div class="nav-right"><a href="#main">Sign in</a><a class="nav-cta" href="#main">Start free</a></div>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    <div class="wrap hero-grid">
      <div>
        <p class="eyebrow"><span aria-hidden="true">✦</span>Your canvas is waiting</p>
        <h1>Sign in to the <span class="grad-text">canvas.</span></h1>
        <p class="lede">Pick up every board, prompt and prototype exactly where you left it. Lumina keeps your design memory in sync across the whole team.</p>
        <ul class="perks">
          <li><b aria-hidden="true">✓</b><span>Infinite canvas with live multiplayer editing</span></li>
          <li><b aria-hidden="true">✓</b><span>Prompt library and reusable design systems</span></li>
          <li><b aria-hidden="true">✓</b><span>One-click export to clean HTML, CSS and React</span></li>
        </ul>
        <div class="proof">
          <div class="avatars">{img(_avatar('MC', '#2DD4BF', '#0B0F14'), 'Maya Chen avatar', 34, 34)}{img(_avatar('JL', '#E879F9', '#0B0F14'), 'Jordan Lee avatar', 34, 34)}{img(_avatar('AK', '#5EEAD4', '#0B0F14'), 'Alex Kim avatar', 34, 34)}</div>
          <p><strong>12,400+ designers</strong> already thinking on Lumina.</p>
        </div>
      </div>
      <section class="card" aria-labelledby="signin-title">
        <div class="card-head"><span class="mark" aria-hidden="true">✦</span><h2 id="signin-title">Welcome back</h2><p>Sign in to continue to your workspace.</p></div>
        <div class="socials">
          <button class="social" type="button">{img(_google(), 'Google logo', 18, 18)}Continue with Google</button>
          <button class="social" type="button">{img(_github(), 'GitHub logo', 18, 18)}Continue with GitHub</button>
        </div>
        <p class="divider">or with email</p>
        <form action="#main" method="get">
          <label class="field"><span class="label">Email address</span><span class="input-wrap"><span class="ico" aria-hidden="true">✉</span><input type="email" name="email" placeholder="you@studio.com" autocomplete="email" required></span></label>
          <label class="field focused"><span class="label">Password</span><span class="input-wrap"><span class="ico" aria-hidden="true">◆</span><input type="password" name="password" value="lumina-canvas" autocomplete="current-password" required></span></label>
          <div class="field-row">
            <label class="check"><input type="checkbox" name="remember" checked><span class="box" aria-hidden="true">✓</span><span>Remember me</span></label>
            <a class="forgot" href="#main">Forgot password?</a>
          </div>
          <button class="cta-main" type="submit">Sign in to Lumina</button>
        </form>
        <p class="card-foot">New to Lumina? <a href="#main">Create an account</a></p>
      </section>
    </div>
  </section>
  <section class="trust" data-purl-section="trust">
    <div class="wrap"><div class="trust-box"><p>Trusted by design teams at</p><div class="logos"><span>Northwind</span><span>beacon</span><span>Cobalt</span><span>Atlas</span><span>Mercato</span><span>Loop</span></div></div></div>
  </section>
</main>
<footer data-purl-section="footer">
  <div class="wrap footer-inner"><span>© 2026 Lumina Design Tools</span><div class="footer-links"><a href="#main">Privacy</a><a href="#main">Terms</a><a href="#main">Security</a><a href="#main">Status</a></div></div>
</footer>
"""
    return document(
        title='Aurora Glass — Sign in to the canvas',
        description='A dark aurora-glass sign-in screen for Lumina with a frosted auth card, social buttons and a glowing focused field.',
        lang='en',
        css=CSS,
        body=body,
        theme_color=P['ink'],
    )
