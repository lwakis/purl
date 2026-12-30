"""Shared stylesheet for parametric prompt previews."""

from __future__ import annotations

from typing import Any


def root_css(t: dict[str, Any]) -> str:
    return f"""
:root{{
  --bg:{t['bg']};--surface:{t['surface']};--ink:{t['ink']};--muted:{t['muted']};--line:{t['line']};
  --accent:{t['accent']};--accent-text:{t['accent_text']};--accent2:{t['accent2']};--on-accent:{t['on_accent']};
  --display:{t['display']};--body:{t['body']};
  --fs-xs:12px;--fs-sm:13px;--fs-base:14px;--fs-md:16px;--fs-lg:18px;--fs-xl:22px;--fs-2xl:28px;--fs-3xl:38px;--fs-4xl:54px;
  --r-sm:{t['radii'][0]};--r-md:{t['radii'][1]};--r-lg:{t['radii'][2]};--r-pill:{t['radii'][3]};
  --shadow:{t['shadow']};
  --display-weight:{t['weight']};--display-transform:{t['transform']};--display-tracking:{t['tracking']};
  --card-bg:{t['card_bg']};--card-border:{t['card_border']};
  --eyebrow-transform:{t['eyebrow_transform']};--btn-transform:{t['btn_transform']};--frame:{t['frame']};
}}
"""


BASE_CSS = """
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--body);font-size:var(--fs-md);line-height:1.55;overflow-x:hidden}
.bg-art{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;z-index:-1;pointer-events:none}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none;display:inline-flex;align-items:center}
button{font:inherit;cursor:pointer;display:inline-flex;align-items:center;justify-content:center}
input,select,textarea{font:inherit}
h1,h2,h3{margin:0 0 14px;font-family:var(--display);font-weight:var(--display-weight);letter-spacing:var(--display-tracking);line-height:1.05;text-transform:var(--display-transform);overflow-wrap:anywhere}
h1{font-size:var(--fs-4xl);line-height:1.02}
h2{font-size:var(--fs-3xl)}
h3{font-size:var(--fs-xl);line-height:1.2;letter-spacing:-.01em;text-transform:none}
p{margin:0 0 14px;color:var(--muted);overflow-wrap:anywhere}
.wrap{width:100%;max-width:1180px;margin:0 auto;padding:0 28px}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.muted{color:var(--muted)}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-family:var(--body);font-size:var(--fs-xs);letter-spacing:.16em;text-transform:var(--eyebrow-transform);color:var(--accent-text);font-weight:700;margin:0 0 14px}
.announce{background:var(--accent-text);color:var(--on-accent);font-size:var(--fs-sm);text-align:center;padding:8px 14px}
.nav{position:sticky;top:0;z-index:30;background:color-mix(in srgb,var(--bg) 88%, transparent);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.nav-inner{display:flex;align-items:center;justify-content:space-between;gap:18px;min-height:68px}
.brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-lg);font-weight:700;letter-spacing:-.02em;color:var(--ink);text-transform:none;min-height:44px}
.brand-mark{width:34px;height:34px;border-radius:var(--r-sm);background:var(--accent-text);color:var(--on-accent);display:inline-flex;align-items:center;justify-content:center;font-family:var(--body);font-size:var(--fs-base);font-weight:800}
.nav-links{display:flex;align-items:center;gap:24px;font-size:var(--fs-sm);color:var(--muted)}
.nav-links a{min-height:44px;color:var(--muted);font-weight:600}
.nav-links a:hover,.nav-links a:focus-visible{color:var(--ink)}
.nav-actions{display:flex;align-items:center;gap:10px}
.cta-main,.cta-nav,.tier-cta{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 22px;border-radius:var(--r-pill);border:1px solid var(--accent-text);background:var(--accent-text);color:var(--on-accent);font-family:var(--body);font-size:var(--fs-sm);font-weight:700;letter-spacing:.02em;text-transform:var(--btn-transform);transition:filter 160ms ease}
.cta-nav{min-height:44px;padding:0 18px}
.cta-main:hover,.cta-nav:hover,.tier-cta:hover,.cta-main:focus-visible,.cta-nav:focus-visible,.tier-cta:focus-visible{filter:brightness(.94)}
.link-quiet{display:inline-flex;align-items:center;gap:8px;min-height:44px;color:var(--ink);font-size:var(--fs-sm);font-weight:700;border-bottom:1px solid var(--line);padding-bottom:2px}
.link-quiet:hover,.link-quiet:focus-visible{color:var(--accent-text);border-color:var(--accent-text)}
.hero{padding:60px 0 64px;position:relative}
.hero-split{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:44px;align-items:center}
.hero-center{max-width:840px;margin:0 auto;text-align:center}
.hero h1{margin-bottom:18px}
.lede{font-size:var(--fs-lg);line-height:1.6;max-width:540px;margin:0 0 24px}
.hero-center .lede{margin-left:auto;margin-right:auto}
.actions{display:flex;flex-wrap:wrap;gap:12px;margin:0 0 22px}
.hero-center .actions{justify-content:center}
.proof{display:flex;flex-wrap:wrap;align-items:center;gap:10px;font-size:var(--fs-sm);color:var(--muted)}
.proof strong{color:var(--ink)}
.avatars{display:flex}
.avatars img{width:32px;height:32px;border-radius:var(--r-pill);border:2px solid var(--bg);margin-left:-8px}
.avatars img:first-child{margin-left:0}
.art-frame{border-radius:var(--r-lg);overflow:hidden;border:1px solid var(--line);background:var(--surface)}
.art-frame img{width:100%;height:auto}
.spec-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.spec{display:inline-flex;align-items:center;min-height:28px;padding:3px 10px;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--surface);font-size:var(--fs-xs);color:var(--muted);font-weight:600}
.section{padding:72px 0}
.section-head{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:18px;margin-bottom:30px}
.section-head h2{margin:0;max-width:620px}
.section-head p{max-width:360px;margin:0;font-size:var(--fs-sm);line-height:1.6}
.grid-2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.grid-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.grid-4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}
.card{background:var(--card-bg);border:var(--card-border);border-radius:var(--r-md);padding:22px;min-width:0}
.card-icon{width:42px;height:42px;border-radius:var(--r-sm);background:color-mix(in srgb,var(--accent) 16%, var(--bg));color:var(--ink);display:inline-flex;align-items:center;justify-content:center;font-family:var(--display);font-size:var(--fs-lg);font-weight:700;margin-bottom:14px}
.card h3{margin-bottom:8px}
.card p{font-size:var(--fs-sm);line-height:1.6;margin:0}
.band{background:var(--surface);border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:30px 0}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}
.stat strong{display:block;font-family:var(--display);font-size:var(--fs-3xl);line-height:1;color:var(--ink);margin-bottom:6px}
.stat span{font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.12em;color:var(--muted);font-weight:600}
.quote{max-width:800px;margin:0 auto;text-align:center}
.quote blockquote{margin:0 0 18px;font-family:var(--display);font-size:var(--fs-2xl);line-height:1.28;color:var(--ink);font-weight:var(--display-weight);letter-spacing:var(--display-tracking)}
.quote p{font-size:var(--fs-sm)}
.pricing-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;align-items:stretch;max-width:1040px;margin:0 auto}
.tier{display:flex;flex-direction:column;padding:24px;border-radius:var(--r-md);background:var(--card-bg);border:var(--card-border);min-width:0}
.single-plan{max-width:520px;margin:0 auto}
.tier.featured{background:var(--ink);border-color:var(--ink);color:var(--bg);transform:translateY(-10px)}
.tier.featured h3,.tier.featured .price{color:var(--bg)}
.tier.featured p,.tier.featured li{color:color-mix(in srgb,var(--bg) 84%,var(--ink))}
.tier.featured .tier-cta{background:var(--bg);border-color:var(--bg);color:var(--ink);box-shadow:none}
.tier h3{font-size:var(--fs-xl);margin-bottom:6px}
.tier p{font-size:var(--fs-sm);margin-bottom:14px}
.price{font-family:var(--display);font-size:var(--fs-3xl);line-height:1;color:var(--ink);margin:8px 0 4px;font-weight:var(--display-weight)}
.price small{font-family:var(--body);font-size:var(--fs-sm);color:var(--muted);font-weight:500}
.tier.featured .price small{color:color-mix(in srgb,var(--bg) 82%, var(--ink))}
.bill-note{font-size:var(--fs-xs);color:var(--muted);margin-bottom:18px}
.tier ul{list-style:none;padding:0;margin:0 0 22px;display:grid;gap:9px;flex:1}
.tier li{display:flex;gap:8px;font-size:var(--fs-sm);color:var(--muted)}
.tier li::before{content:"✓";color:var(--accent-text);font-weight:800}
.tier.featured li::before{color:var(--bg)}
.tier-cta{width:100%;margin-top:auto}
.badge{display:inline-flex;align-items:center;min-height:24px;padding:3px 9px;border-radius:var(--r-pill);background:color-mix(in srgb,var(--accent) 16%, var(--bg));color:var(--ink);font-size:var(--fs-xs);font-weight:700;margin-bottom:10px}
.faq{max-width:760px;margin:0 auto;display:grid;gap:10px}
details{border:1px solid var(--line);border-radius:var(--r-md);background:var(--card-bg);overflow:hidden}
summary{display:flex;align-items:center;justify-content:space-between;gap:14px;min-height:54px;padding:14px 18px;cursor:pointer;list-style:none;font-size:var(--fs-base);font-weight:600;color:var(--ink)}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font-size:var(--fs-xl);color:var(--accent-text);line-height:1}
details[open] summary::after{content:"−"}
.faq-body{padding:0 18px 18px}
.faq-body p{font-size:var(--fs-sm);margin:0;line-height:1.65}
.field{display:block;margin-bottom:14px}
.field label{display:block;font-size:var(--fs-sm);font-weight:600;color:var(--ink);margin-bottom:6px}
.field input,.field select,.field textarea,.input{width:100%;min-height:48px;padding:10px 14px;border:1px solid var(--line);border-radius:var(--r-sm);background:var(--bg);color:var(--ink);font-family:var(--body);font-size:var(--fs-md);outline:0}
.field textarea{min-height:110px;resize:vertical}
.field input::placeholder,.field textarea::placeholder,.input::placeholder{color:var(--muted);opacity:1}
.field input:focus,.field select:focus,.field textarea:focus,.input:focus{outline:2px solid var(--accent-text);outline-offset:2px;border-color:var(--accent-text)}
.form-row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.auth-layout{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:44px;align-items:center}
.auth-card{background:var(--card-bg);border:var(--card-border);border-radius:var(--r-lg);padding:28px}
.auth-card.narrow{max-width:480px;margin:0 auto}
.auth-card h2{font-size:var(--fs-2xl);margin-bottom:6px}
.auth-card > p{font-size:var(--fs-sm);margin-bottom:18px}
.socials{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:16px}
.social{display:inline-flex;align-items:center;justify-content:center;min-height:46px;border:1px solid var(--line);border-radius:var(--r-sm);background:var(--bg);color:var(--ink);font-size:var(--fs-sm);font-weight:600}
.divider{display:flex;align-items:center;gap:12px;font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.12em;color:var(--muted);margin:0 0 16px}
.divider::before,.divider::after{content:"";height:1px;flex:1;background:var(--line)}
.inline-form{display:flex;flex-wrap:wrap;gap:10px;max-width:540px;margin:0 auto}
.inline-form input{flex:1 1 240px;min-width:0;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:var(--r-sm);padding:10px 14px;min-height:48px;font:inherit}
.inline-form input::placeholder{color:var(--muted);opacity:1}
.inline-form input:focus{outline:2px solid var(--accent-text);outline-offset:2px;border-color:var(--accent-text)}
.inline-form .cta-main{flex:none}
.dash{display:grid;grid-template-columns:220px minmax(0,1fr);min-height:100vh;background:var(--bg)}
.dash-side{background:var(--surface);border-right:1px solid var(--line);padding:22px 16px;display:flex;flex-direction:column;gap:18px}
.side-link{display:flex;align-items:center;min-height:42px;padding:0 12px;border-radius:var(--r-sm);font-size:var(--fs-sm);color:var(--muted);font-weight:600}
.side-link.on{background:color-mix(in srgb,var(--accent) 15%, var(--bg));color:var(--ink)}
.dash-main{padding:22px;min-width:0}
.dash-top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;margin-bottom:20px}
.dash-top h1{font-size:var(--fs-2xl);margin:0}
.dash-top p{font-size:var(--fs-sm);margin:4px 0 0}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:16px}
.kpi{background:var(--surface);border:var(--card-border);border-radius:var(--r-md);padding:16px;min-width:0}
.kpi span{font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.1em;color:var(--muted);font-weight:600}
.kpi strong{display:block;font-family:var(--display);font-size:var(--fs-2xl);line-height:1.1;color:var(--ink);margin:8px 0 4px}
.kpi p{font-size:var(--fs-xs);margin:0}
.dash-row{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:14px;margin-bottom:14px}
.panel{background:var(--surface);border:var(--card-border);border-radius:var(--r-md);padding:18px;min-width:0}
.panel h3{font-size:var(--fs-md);margin-bottom:12px}
.panel svg{width:100%;height:auto;display:block}
.table-row{display:grid;grid-template-columns:1.4fr .8fr .8fr auto;gap:10px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line);font-size:var(--fs-sm);color:var(--ink)}
.table-row:last-child{border-bottom:0}
.table-row span{color:var(--muted)}
.table-row strong{font-weight:600}
.status-pill{display:inline-flex;align-items:center;min-height:24px;padding:2px 9px;border-radius:var(--r-pill);background:color-mix(in srgb,var(--accent) 15%, var(--bg));color:var(--ink);font-size:var(--fs-xs);font-weight:700;justify-self:start}
.product-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}
.product{display:flex;flex-direction:column;gap:10px;min-width:0}
.product-media{border-radius:var(--r-md);overflow:hidden;background:var(--surface);border:var(--card-border)}
.product h3{font-size:var(--fs-lg);margin:0}
.product .price{font-size:var(--fs-md);margin:0}
.product p{font-size:var(--fs-sm);margin:0}
.work-grid{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:26px;align-items:center}
.project-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.phone-row{display:flex;flex-wrap:wrap;justify-content:center;align-items:flex-start;gap:20px}
.phone{width:270px;max-width:100%;background:var(--frame);border-radius:34px;padding:8px}
.phone-screen{background:var(--bg);border-radius:26px;padding:18px;min-height:480px;display:flex;flex-direction:column;gap:12px}
.phone-screen.alt{background:var(--surface)}
.app-bar{display:flex;justify-content:space-between;font-size:var(--fs-xs);color:var(--muted)}
.phone-title{font-family:var(--display);font-size:var(--fs-lg);font-weight:700;margin:0;color:var(--ink);letter-spacing:var(--display-tracking);line-height:1.2}
.phone h3{font-size:var(--fs-lg);margin:0}
.phone p{font-size:var(--fs-sm);margin:0}
.phone-cta{display:flex;align-items:center;justify-content:center;min-height:44px;border-radius:var(--r-pill);background:var(--accent-text);color:var(--on-accent);font-size:var(--fs-sm);font-weight:700;margin-top:auto}
.app-row{display:flex;align-items:center;gap:12px}
.app-row img{width:44px;height:44px;border-radius:var(--r-sm)}
.email-shell{padding:44px 0;background:var(--surface)}
.email-body img{width:100%;border-radius:var(--r-md);border:1px solid var(--line);margin-bottom:16px}
.email-card{max-width:640px;margin:0 auto;background:var(--bg);border:var(--card-border);border-radius:var(--r-md);overflow:hidden}
.email-masthead{padding:22px 24px;border-bottom:1px solid var(--line);text-align:center}
.email-masthead h1{font-size:var(--fs-2xl);margin:0 0 6px}
.email-masthead p{font-size:var(--fs-xs);letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin:0}
.email-body{padding:24px}
.email-body h2{font-size:var(--fs-2xl);margin-bottom:10px}
.email-body p{font-size:var(--fs-sm);line-height:1.65}
.email-footer{padding:20px 24px;border-top:1px solid var(--line);text-align:center;font-size:var(--fs-xs);color:var(--muted)}
.style-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.swatches{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
.swatch{height:74px;border-radius:var(--r-sm);border:1px solid var(--line)}
.swatch-name{font-size:var(--fs-xs);color:var(--muted);margin-top:6px;font-weight:600}
.type-specimen{font-family:var(--display);font-size:var(--fs-3xl);line-height:1.05;color:var(--ink);margin:0 0 8px;font-weight:var(--display-weight);letter-spacing:var(--display-tracking);text-transform:var(--display-transform)}
.component-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.chip{display:inline-flex;align-items:center;min-height:28px;padding:3px 10px;border-radius:var(--r-pill);background:var(--surface);border:1px solid var(--line);font-size:var(--fs-xs);color:var(--muted);font-weight:600}
.comp-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.demo-stage{padding:22px;border-radius:var(--r-md);background:var(--surface);border:var(--card-border);display:flex;flex-direction:column;gap:14px;min-width:0}
.demo-stage h3{margin:0;font-size:var(--fs-md)}
.demo-pill{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;border-radius:var(--r-pill);background:var(--accent-text);color:var(--on-accent);font-size:var(--fs-sm);font-weight:700;align-self:flex-start}
.demo-pill.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}
.demo-toggle{width:56px;height:30px;border-radius:var(--r-pill);background:var(--accent-text);position:relative}
.demo-toggle i{position:absolute;top:4px;right:4px;width:22px;height:22px;border-radius:var(--r-pill);background:var(--on-accent);display:block}
.demo-input{min-height:46px;border:1px solid var(--line);border-radius:var(--r-sm);background:var(--bg);display:flex;align-items:center;padding:0 14px;font-size:var(--fs-sm);color:var(--muted)}
.demo-card{border:1px solid var(--line);border-radius:var(--r-md);padding:14px;background:var(--bg)}
.demo-card strong{display:block;font-size:var(--fs-sm);color:var(--ink);margin-bottom:4px}
.demo-card span{font-size:var(--fs-xs);color:var(--muted)}
.code-chips{display:flex;flex-wrap:wrap;gap:8px}
.code-chip{font-size:var(--fs-xs);padding:5px 10px;border-radius:var(--r-pill);background:var(--bg);border:1px solid var(--line);color:var(--muted);font-weight:600}
.hero-art{max-width:760px;margin:24px auto 0}
.dash-avatar{width:44px;height:44px;border-radius:var(--r-pill);border:1px solid var(--line)}
.phone-cover{width:100%;border-radius:var(--r-md);border:1px solid var(--line)}
.chat-art{width:100%;max-width:320px;border-radius:var(--r-md);border:1px solid var(--line);margin-top:8px}
.swatch-1{background:var(--bg)}.swatch-2{background:var(--surface)}.swatch-3{background:var(--ink)}.swatch-4{background:var(--accent-text)}.swatch-5{background:var(--accent2)}
.chart-bar{fill:var(--accent)}.chart-bar-alt{fill:var(--accent2)}.chart-line{fill:none;stroke:var(--accent-text);stroke-width:5;stroke-linecap:round;stroke-linejoin:round}.chart-grid{fill:none;stroke:var(--line);stroke-width:2}.chart-soft{fill:var(--line)}.chart-ink{fill:var(--ink)}.chart-surface{fill:var(--surface)}
.motion-stage{position:relative;min-height:420px;border-radius:var(--r-lg);overflow:hidden;background:var(--surface);border:var(--card-border)}
.orb{position:absolute;border-radius:var(--r-pill);background:var(--accent);animation:float 9s ease-in-out infinite}
.orb.alt{background:var(--accent2);animation-duration:12s;animation-delay:-3s}
.orb.soft{background:color-mix(in srgb,var(--accent) 32%, var(--surface));animation-duration:14s;animation-delay:-6s}
.motion-title{position:absolute;left:24px;bottom:22px;z-index:2;max-width:360px}
.motion-title h2{font-size:var(--fs-2xl);margin-bottom:6px}
.motion-title p{font-size:var(--fs-sm);margin:0}
.motion-stage .orb:nth-of-type(1){width:220px;height:220px;left:8%;top:12%}
.motion-stage .orb:nth-of-type(2){width:160px;height:160px;right:12%;top:18%}
.motion-stage .orb:nth-of-type(3){width:120px;height:120px;left:34%;bottom:10%}
.motion-card{position:absolute;width:44%;max-width:240px;padding:16px;border-radius:var(--r-md);background:var(--bg);border:1px solid var(--line);box-shadow:var(--shadow);font-size:var(--fs-sm);color:var(--ink);font-weight:600}
.motion-card.c1{left:8%;top:18%;transform:rotate(-5deg)}
.motion-card.c2{left:30%;top:30%;transform:rotate(2deg)}
.motion-card.c3{left:52%;top:42%;transform:rotate(7deg)}
@keyframes float{0%,100%{transform:translate3d(0,0,0)}50%{transform:translate3d(18px,-22px,0)}}
.chat-layout{display:grid;grid-template-columns:240px minmax(0,1fr);min-height:640px;border:var(--card-border);border-radius:var(--r-lg);overflow:hidden;background:var(--bg)}
.chat-side{background:var(--surface);border-right:1px solid var(--line);padding:20px;display:flex;flex-direction:column;gap:14px}
.chat-main{display:flex;flex-direction:column;min-width:0}
.chat-head{padding:16px 20px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:12px}
.chat-head h1{font-size:var(--fs-xl);margin:0}
.chat-body{padding:20px;display:flex;flex-direction:column;gap:12px;flex:1}
.bubble{max-width:78%;padding:12px 14px;border-radius:var(--r-md);background:var(--surface);border:1px solid var(--line);font-size:var(--fs-sm);color:var(--ink);line-height:1.55}
.bubble.me{margin-left:auto;background:var(--accent-text);color:var(--on-accent);border-color:var(--accent-text)}
.chat-form{display:flex;gap:10px;padding:14px 20px;border-top:1px solid var(--line)}
.chat-form input{flex:1;min-width:0}
.onboard-layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;align-items:center}
.modal-card{background:var(--card-bg);border:var(--card-border);border-radius:var(--r-lg);padding:26px}
.steps{display:flex;gap:8px;margin-bottom:18px}
.step-dot{flex:1;height:6px;border-radius:var(--r-pill);background:var(--line)}
.step-dot.on{background:var(--accent-text)}
.choice-row{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:16px}
.choice{padding:14px;border:1px solid var(--line);border-radius:var(--r-sm);font-size:var(--fs-sm);font-weight:600;color:var(--ink)}
.choice.on{border-color:var(--accent-text);background:color-mix(in srgb,var(--accent) 12%, var(--bg))}
.mega-footer{background:var(--bg);padding:60px 0 0;border-top:1px solid var(--line)}
.mega-word{font-family:var(--display);font-size:var(--fs-4xl);line-height:.86;text-transform:uppercase;letter-spacing:-.05em;margin:0 0 24px;color:var(--ink)}
.mega-marquee{display:flex;flex-wrap:wrap;gap:10px 24px;border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:14px 0;font-size:var(--fs-sm);color:var(--muted);text-transform:uppercase;letter-spacing:.12em;margin-bottom:30px;font-weight:600}
.mega-cols{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:28px;padding-bottom:30px}
.news-card{background:var(--surface);border:var(--card-border);border-radius:var(--r-md);padding:18px}
.news-card h2{font-size:var(--fs-xl);margin-bottom:8px}
.news-card p{font-size:var(--fs-sm);margin-bottom:14px}
.legal-bar{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;border-top:1px solid var(--line);padding:18px 0;font-size:var(--fs-xs);color:var(--muted)}
.site-footer{background:var(--surface);border-top:1px solid var(--line);padding:40px 0 24px}
.footer-grid{display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr;gap:28px;padding-bottom:26px}
.footer-grid p{font-size:var(--fs-sm);max-width:300px;margin:12px 0 0;line-height:1.6}
.foot-title{font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.14em;color:var(--muted);font-weight:700;margin:0 0 10px}
.foot-links{display:grid;gap:2px}
.foot-links a{display:flex;align-items:center;min-height:38px;font-size:var(--fs-sm);color:var(--ink);font-weight:500}
.foot-links a:hover,.foot-links a:focus-visible{color:var(--accent-text)}
.footer-bottom{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;border-top:1px solid var(--line);padding-top:16px;font-size:var(--fs-xs);color:var(--muted)}
.card,.art-frame,.auth-card,.phone,.motion-stage,.chat-layout,.modal-card,.cta-main,.cta-nav,.tier-cta,.tier.featured{box-shadow:var(--shadow)}
@media (max-width:960px){
  .hero-split,.auth-layout,.dash-row,.style-grid,.onboard-layout,.work-grid,.chat-layout{grid-template-columns:minmax(0,1fr)}
  .dash{grid-template-columns:minmax(0,1fr)}
  .dash-side,.chat-side{display:none}
  .grid-4,.kpis,.product-grid,.project-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .pricing-grid{grid-template-columns:minmax(0,1fr);max-width:520px}
  .tier.featured{transform:none}
  .footer-grid,.mega-cols{grid-template-columns:1fr 1fr}
}
@media (max-width:720px){
  :root{--fs-4xl:36px;--fs-3xl:28px;--fs-2xl:24px}
  .wrap{padding:0 18px}
  .section{padding:52px 0}
  .hero{padding:38px 0 46px}
  .nav-links{display:none}
  .grid-2,.grid-3,.grid-4,.kpis,.product-grid,.project-grid,.comp-grid,.swatches{grid-template-columns:minmax(0,1fr)}
  .form-row,.socials,.choice-row{grid-template-columns:minmax(0,1fr)}
  .footer-grid,.mega-cols{grid-template-columns:minmax(0,1fr)}
  .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
  .inline-form{flex-direction:column;align-items:stretch}
  .inline-form input,.inline-form .cta-main{width:100%}
  .table-row{grid-template-columns:1fr 1fr}
  a,button,input,select,textarea{min-height:44px}
  a,button{min-width:44px}
  .hero-art{max-width:520px;margin:0 auto}
  .motion-card{position:relative;left:auto;top:auto;width:100%;max-width:none;transform:none}
  .phone{width:100%;max-width:300px}
  .email-shell{padding:24px 0}
  .email-masthead,.email-body,.email-footer{padding-left:18px;padding-right:18px}
  .chat-form{flex-wrap:wrap}
  .chat-form .cta-main{width:100%}
  .foot-links a{min-height:44px}
  .motion-stage{min-height:340px;display:flex;flex-direction:column;justify-content:flex-end;gap:12px;padding:18px}
  .motion-title{position:relative;left:auto;bottom:auto;padding:0;margin-top:12px}
  .orb{opacity:.85}
  .nav-inner{flex-wrap:wrap;gap:6px 12px;padding-top:8px;padding-bottom:8px}
  .brand{font-size:var(--fs-md);min-width:0}
}
@media (prefers-reduced-motion:reduce){.orb{animation:none}}
"""
