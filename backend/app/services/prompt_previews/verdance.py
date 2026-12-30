"""Preview for the Verdance dark emerald studio prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'forest': '#0D1F17',
    'deep': '#0A1711',
    'cream': '#F1EDE3',
    'dim': '#B8B3A6',
    'emerald': '#1F5C45',
    'soft': '#7FC8A9',
    'brass': '#C9A227',
}

CSS = """
:root{
  --forest:#0D1F17;--deep:#0A1711;--cream:#F1EDE3;--dim:#B8B3A6;--emerald:#1F5C45;--soft:#7FC8A9;--brass:#C9A227;
  --display:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif;--script:Georgia,"Liberation Serif",serif;
  --fs-xs:12px;--fs-sm:14px;--fs-base:16px;--fs-lg:18px;--fs-xl:22px;--fs-2xl:28px;--fs-3xl:40px;--fs-4xl:64px;--fs-5xl:128px;
  --r-sm:2px;--r-pill:999px;
  --hairline:rgba(201,162,39,.28);--shadow:rgba(0,0,0,.4);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--forest);color:var(--cream);font-family:var(--display);font-size:var(--fs-base);line-height:1.6;overflow-x:hidden}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none;display:inline-flex;align-items:center}
button,input{font:inherit}
h1,h2,h3{margin:0;font-family:var(--display);font-weight:700;letter-spacing:-.045em;line-height:.92;overflow-wrap:anywhere}
h1{font-size:var(--fs-5xl)}
h2{font-size:var(--fs-4xl)}
h3{font-size:var(--fs-xl);line-height:1.2;letter-spacing:-.02em}
p{margin:0;overflow-wrap:anywhere}
.script{font-family:var(--script);font-style:italic;font-weight:400;letter-spacing:-.01em;color:var(--soft)}
.eyebrow{display:inline-block;font-size:var(--fs-xs);letter-spacing:.22em;text-transform:uppercase;color:var(--brass);font-weight:600;margin-bottom:16px}
.wrap{width:100%;max-width:1240px;margin:0 auto;padding:0 32px}
.brass-line{height:1px;background:var(--hairline);border:0;margin:0}
.nav{position:fixed;top:0;left:0;right:0;z-index:40;background:rgba(10,23,17,.72);backdrop-filter:blur(14px);border-bottom:1px solid var(--hairline)}
.nav-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:68px}
.brand{display:inline-flex;align-items:center;gap:10px;font-size:var(--fs-lg);font-weight:600;letter-spacing:-.02em}
.brand-mark{width:32px;height:32px;border-radius:var(--r-pill);border:1px solid var(--brass);display:inline-flex;align-items:center;justify-content:center;color:var(--brass);font-size:var(--fs-base)}
.brand sup{font-size:var(--fs-xs);color:var(--brass);margin-left:1px}
.nav-links{display:flex;align-items:center;gap:34px;font-size:var(--fs-sm);letter-spacing:.02em;color:var(--dim)}
.nav-links a{min-height:44px;transition:color 140ms ease}
.nav-links a:hover,.nav-links a:focus-visible{color:var(--cream)}
.nav-cta{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 20px;border-radius:var(--r-pill);background:var(--brass);color:var(--deep);font-size:var(--fs-sm);font-weight:700;transition:filter 140ms ease}
.nav-cta:hover,.nav-cta:focus-visible{filter:brightness(1.08)}
.hero{position:relative;padding:120px 0 0;overflow:hidden}
.hero::before{content:"";position:absolute;width:640px;height:640px;border-radius:var(--r-pill);background:radial-gradient(circle,var(--emerald) 0%,transparent 68%);opacity:.55;top:-180px;right:-180px;pointer-events:none}
.hero::after{content:"";position:absolute;width:520px;height:520px;border-radius:var(--r-pill);background:radial-gradient(circle,var(--emerald) 0%,transparent 70%);opacity:.35;top:140px;left:-240px;pointer-events:none}
.hero-inner{position:relative;z-index:1}
.meta-row{display:flex;justify-content:space-between;gap:20px;font-size:var(--fs-xs);letter-spacing:.2em;text-transform:uppercase;color:var(--dim)}
.meta-row .dot{display:inline-block;width:7px;height:7px;border-radius:var(--r-pill);background:var(--soft);margin-right:8px}
.hero-copy{padding:56px 0 44px}
.hero h1{margin:0;color:var(--cream)}
.hero-line{display:block}
.hero-line.second{display:flex;flex-wrap:wrap;align-items:flex-end;gap:0 18px}
.hero .script{font-size:var(--fs-4xl);line-height:.86;margin-bottom:6px}
.hero-sub{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:24px;margin-top:34px;max-width:1000px}
.hero-sub p{max-width:520px;color:var(--dim);font-size:var(--fs-lg);line-height:1.6}
.hero-sub .arrow{font-size:var(--fs-2xl);color:var(--brass)}
.feature{position:relative;z-index:1}
.feature-img{width:100%;height:520px;object-fit:cover;display:block}
.feature-caption{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:16px 0 0}
.feature-caption span{font-size:var(--fs-xs);letter-spacing:.16em;text-transform:uppercase;color:var(--dim)}
.feature-caption .script{font-size:var(--fs-xl);letter-spacing:0}
.marquee{border-top:1px solid var(--hairline);border-bottom:1px solid var(--hairline);background:var(--deep);overflow:hidden;margin-top:26px}
.marquee-track{display:flex;width:max-content;animation:marquee 32s linear infinite;padding:18px 0}
.marquee-group{display:flex;align-items:center;gap:42px;padding-right:42px;font-size:var(--fs-sm);letter-spacing:.22em;text-transform:uppercase;color:var(--dim);white-space:nowrap}
.marquee-group i{font-style:normal;color:var(--brass)}
@keyframes marquee{to{transform:translateX(-50%)}}
.section{position:relative;padding:96px 0}
.studio-grid{display:grid;grid-template-columns:3fr 9fr;gap:56px;align-items:start}
.statement{font-family:var(--display);font-size:var(--fs-3xl);line-height:1.25;letter-spacing:-.03em;font-weight:600;color:var(--cream);max-width:860px;margin-bottom:40px}
.statement .script{font-size:var(--fs-3xl)}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;background:var(--hairline);border:1px solid var(--hairline)}
.stat{background:var(--forest);padding:24px 22px}
.stat strong{display:block;font-size:var(--fs-3xl);font-weight:700;letter-spacing:-.04em;color:var(--cream);line-height:1;margin-bottom:10px}
.stat span{font-size:var(--fs-xs);letter-spacing:.16em;text-transform:uppercase;color:var(--dim)}
.work{background:var(--deep);border-top:1px solid var(--hairline);border-bottom:1px solid var(--hairline)}
.section-head{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:24px;margin-bottom:44px}
.section-head h2{color:var(--cream)}
.section-head h2 .script{font-size:var(--fs-4xl)}
.section-head p{max-width:320px;color:var(--dim);font-size:var(--fs-sm);line-height:1.7}
.work-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
.work-card{position:relative;display:block;overflow:hidden;border:1px solid var(--hairline);background:var(--forest);border-radius:var(--r-sm)}
.work-card.tall{grid-row:span 2}
.work-card.wide{grid-column:span 2}
.work-media{position:relative;overflow:hidden}
.work-card.tall .work-media{height:640px}
.work-card:not(.tall):not(.wide) .work-media{height:300px}
.work-card.wide .work-media{height:360px}
.work-media img{width:100%;height:100%;object-fit:cover;transition:transform 500ms ease}
.work-card:hover .work-media img,.work-card:focus-visible .work-media img{transform:scale(1.04)}
.work-label{position:absolute;top:16px;left:16px;padding:5px 10px;border:1px solid var(--hairline);background:rgba(10,23,17,.72);color:var(--brass);font-size:var(--fs-xs);letter-spacing:.16em;text-transform:uppercase}
.work-body{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:18px 20px}
.work-body h3{font-size:var(--fs-xl)}
.work-body span{font-size:var(--fs-xs);letter-spacing:.14em;text-transform:uppercase;color:var(--dim)}
.work-body .arrow{color:var(--brass);font-size:var(--fs-lg)}
.services-grid{display:grid;grid-template-columns:5fr 7fr;gap:56px;align-items:start}
.services-head h2{color:var(--cream);margin-bottom:18px}
.services-head h2 .script{font-size:var(--fs-4xl)}
.services-head p{color:var(--dim);font-size:var(--fs-sm);line-height:1.7;max-width:340px}
.service-list{border-top:1px solid var(--hairline)}
.service-row{display:grid;grid-template-columns:52px 1fr auto;gap:18px;align-items:center;padding:22px 4px;border-bottom:1px solid var(--hairline)}
.service-row .num{font-size:var(--fs-sm);letter-spacing:.12em;color:var(--brass)}
.service-row h3{font-size:var(--fs-xl);margin-bottom:4px;color:var(--cream)}
.service-row p{font-size:var(--fs-sm);color:var(--dim);line-height:1.6;max-width:480px}
.service-row .arrow{font-size:var(--fs-xl);color:var(--brass);width:40px;height:40px;border-radius:var(--r-pill);border:1px solid var(--hairline);display:inline-flex;align-items:center;justify-content:center;transition:background 160ms ease,color 160ms ease}
.service-row:hover .arrow{background:var(--brass);color:var(--deep)}
.recognition{background:var(--deep);border-top:1px solid var(--hairline);border-bottom:1px solid var(--hairline);padding:80px 0}
.rec-head{display:flex;align-items:center;gap:16px;margin-bottom:36px}
.rec-head .eyebrow{margin:0;white-space:nowrap}
.rec-head .brass-line{flex:1}
.awards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:var(--hairline);border:1px solid var(--hairline)}
.award{background:var(--forest);padding:32px 28px}
.award .ico{color:var(--brass);font-size:var(--fs-2xl);display:block;margin-bottom:20px}
.award h3{font-family:var(--script);font-style:italic;font-weight:400;font-size:var(--fs-2xl);letter-spacing:-.01em;color:var(--cream);margin-bottom:8px}
.award p{font-size:var(--fs-sm);color:var(--dim)}
.press{display:flex;flex-wrap:wrap;justify-content:center;gap:14px 40px;margin-top:36px;font-size:var(--fs-sm);letter-spacing:.2em;text-transform:uppercase;color:var(--dim)}
.contact{position:relative;overflow:hidden;text-align:center;padding:110px 0}
.contact::before{content:"";position:absolute;width:760px;height:460px;left:50%;bottom:-300px;transform:translateX(-50%);border-radius:var(--r-pill);background:radial-gradient(circle,var(--emerald) 0%,transparent 70%);opacity:.65;pointer-events:none}
.contact .wrap{position:relative;z-index:1}
.contact h2{color:var(--cream);margin-bottom:20px}
.contact h2 .script{display:block;font-size:var(--fs-5xl);line-height:.85;margin-top:6px}
.contact p{max-width:520px;margin:0 auto 32px;color:var(--dim);font-size:var(--fs-lg)}
.contact-actions{display:flex;flex-wrap:wrap;justify-content:center;gap:12px}
.brass-cta{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 24px;border-radius:var(--r-pill);background:var(--brass);color:var(--deep);font-size:var(--fs-sm);font-weight:700;letter-spacing:.04em;transition:filter 140ms ease}
.brass-cta:hover,.brass-cta:focus-visible{filter:brightness(1.08)}
.ghost-cta{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 24px;border-radius:var(--r-pill);border:1px solid var(--hairline);color:var(--cream);font-size:var(--fs-sm);font-weight:600;letter-spacing:.04em;transition:background 140ms ease}
.ghost-cta:hover,.ghost-cta:focus-visible{background:var(--emerald)}
footer{background:var(--deep);border-top:1px solid var(--hairline);padding:56px 0 28px}
.footer-grid{display:grid;grid-template-columns:5fr 3fr 3fr;gap:40px;padding-bottom:36px}
.footer-brand{display:inline-flex;align-items:center;gap:10px;font-size:var(--fs-lg);font-weight:600;margin-bottom:16px}
.footer-grid p{max-width:320px;color:var(--dim);font-size:var(--fs-sm);line-height:1.7;margin-bottom:14px}
.footer-col h3{font-size:var(--fs-xs);letter-spacing:.2em;text-transform:uppercase;color:var(--brass);margin-bottom:14px;font-weight:600}
.footer-col a{display:flex;align-items:center;min-height:40px;font-size:var(--fs-sm);color:var(--dim)}
.footer-col a:hover,.footer-col a:focus-visible{color:var(--cream)}
.footer-bottom{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;padding-top:20px;border-top:1px solid var(--hairline);font-size:var(--fs-xs);letter-spacing:.08em;color:var(--dim)}
@media (max-width:1023px){
  .studio-grid,.services-grid{grid-template-columns:minmax(0,1fr);gap:32px}
  .work-card.tall .work-media{height:480px}
  .nav-links{display:none}
  .footer-grid{grid-template-columns:1fr 1fr}
  .footer-grid > :first-child{grid-column:1 / -1}
}
@media (max-width:720px){
  :root{--fs-5xl:52px;--fs-4xl:38px;--fs-3xl:28px}
  .wrap{padding:0 18px}
  .hero{padding:100px 0 0}
  .hero-copy{padding:36px 0 30px}
  .hero-line.second{gap:0 10px}
  .hero .script{font-size:var(--fs-2xl)}
  .hero-sub p{font-size:var(--fs-base)}
  .feature-img{height:340px}
  .section{padding:60px 0}
  .studio-grid{gap:24px}
  .statement{font-size:var(--fs-2xl)}
  .statement .script{font-size:var(--fs-2xl)}
  .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
  .work-grid{grid-template-columns:minmax(0,1fr)}
  .work-card.tall{grid-row:auto}
  .work-card.wide{grid-column:auto}
  .work-card.tall .work-media,.work-card:not(.tall):not(.wide) .work-media,.work-card.wide .work-media{height:320px}
  .section-head h2 .script,.services-head h2 .script{font-size:var(--fs-3xl)}
  .awards{grid-template-columns:minmax(0,1fr)}
  .service-row{grid-template-columns:36px 1fr;gap:12px}
  .service-row .arrow{display:none}
  .contact{padding:64px 0}
  .contact h2 .script{font-size:var(--fs-4xl)}
  .contact p{font-size:var(--fs-base)}
  .footer-grid{grid-template-columns:minmax(0,1fr)}
  a,button,input{min-height:44px}
  a,button{min-width:44px}
  .footer-col a{min-height:44px}
  .rec-head{gap:10px}
}
@media (prefers-reduced-motion:reduce){.marquee-track{animation:none}}
"""


def _art(kind: int) -> str:
    if kind == 0:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="620" viewBox="0 0 1400 620">'
            '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1F5C45"/><stop offset="1" stop-color="#0D1F17"/></linearGradient></defs>'
            '<rect width="1400" height="620" fill="url(#g)"/>'
            '<circle cx="1080" cy="150" r="190" fill="#7FC8A9" opacity=".16"/>'
            '<rect x="120" y="120" width="500" height="400" rx="8" fill="#0A1711" opacity=".75"/>'
            '<rect x="160" y="170" width="260" height="16" fill="#C9A227" opacity=".7"/>'
            '<rect x="160" y="214" width="360" height="10" fill="#B8B3A6" opacity=".45"/>'
            '<rect x="160" y="248" width="300" height="10" fill="#B8B3A6" opacity=".35"/>'
            '<rect x="160" y="320" width="180" height="140" rx="4" fill="#1F5C45"/>'
            '<rect x="370" y="320" width="180" height="140" rx="4" fill="#7FC8A9" opacity=".22"/>'
            '<path d="M700 560 C780 400 860 380 930 440 S1040 500 1120 380 S1260 260 1340 300 L1340 620 L700 620 Z" fill="#0A1711"/>'
            '<path d="M760 620 C850 470 930 460 1010 520 S1160 540 1260 400 L1400 430 L1400 620 Z" fill="#1F5C45"/>'
            '<circle cx="860" cy="210" r="64" fill="none" stroke="#C9A227" stroke-width="2"/>'
            '<path d="M860 170 C840 196 840 224 860 250 C880 224 880 196 860 170 Z" fill="#C9A227"/>'
            '</svg>'
        )
    if kind == 1:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="900" viewBox="0 0 800 900">'
            '<rect width="800" height="900" fill="#0A1711"/>'
            '<rect x="90" y="110" width="620" height="680" rx="12" fill="#1F5C45" opacity=".55"/>'
            '<circle cx="520" cy="280" r="170" fill="#7FC8A9" opacity=".28"/>'
            '<rect x="150" y="220" width="270" height="380" rx="6" fill="#0D1F17"/>'
            '<rect x="185" y="260" width="150" height="14" fill="#C9A227"/>'
            '<rect x="185" y="300" width="200" height="8" fill="#B8B3A6" opacity=".5"/>'
            '<rect x="185" y="324" width="160" height="8" fill="#B8B3A6" opacity=".35"/>'
            '<rect x="470" y="480" width="220" height="250" rx="6" fill="#0D1F17"/>'
            '<path d="M120 760 C260 640 380 720 500 640 S700 600 780 680 L800 900 L0 900 Z" fill="#0D1F17"/>'
            '<path d="M470 560 C510 510 570 510 610 560" stroke="#C9A227" stroke-width="3" fill="none"/>'
            '</svg>'
        )
    if kind == 2:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">'
            '<rect width="800" height="800" fill="#1F5C45"/>'
            '<circle cx="400" cy="360" r="240" fill="#7FC8A9" opacity=".2"/>'
            '<circle cx="400" cy="360" r="150" fill="none" stroke="#C9A227" stroke-width="3"/>'
            '<circle cx="400" cy="360" r="70" fill="#C9A227"/>'
            '<path d="M0 620 C180 540 300 660 440 590 S660 520 800 580 L800 800 L0 800 Z" fill="#0D1F17"/>'
            '<rect x="90" y="90" width="120" height="12" fill="#C9A227" opacity=".7"/>'
            '<rect x="90" y="120" width="80" height="8" fill="#B8B3A6" opacity=".45"/>'
            '</svg>'
        )
    if kind == 3:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">'
            '<rect width="800" height="800" fill="#0D1F17"/>'
            '<path d="M120 680 L400 140 L680 680 Z" fill="#1F5C45"/>'
            '<path d="M230 680 L400 340 L570 680 Z" fill="#7FC8A9" opacity=".25"/>'
            '<rect x="360" y="390" width="80" height="290" fill="#C9A227" opacity=".65"/>'
            '<circle cx="610" cy="180" r="74" fill="none" stroke="#C9A227" stroke-width="3"/>'
            '<path d="M0 700 H800" stroke="#B8B3A6" stroke-opacity=".3" stroke-width="2"/>'
            '</svg>'
        )
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="520" viewBox="0 0 1400 520">'
        '<rect width="1400" height="520" fill="#1F5C45"/>'
        '<rect x="0" y="0" width="700" height="520" fill="#0D1F17"/>'
        '<circle cx="1050" cy="260" r="180" fill="#7FC8A9" opacity=".22"/>'
        '<rect x="110" y="120" width="360" height="280" rx="6" fill="#1F5C45"/>'
        '<rect x="150" y="160" width="190" height="14" fill="#C9A227"/>'
        '<rect x="150" y="200" width="260" height="9" fill="#B8B3A6" opacity=".5"/>'
        '<rect x="150" y="226" width="220" height="9" fill="#B8B3A6" opacity=".35"/>'
        '<rect x="150" y="290" width="120" height="70" fill="#C9A227" opacity=".55"/>'
        '<path d="M640 430 C780 330 900 420 1040 330 S1250 240 1400 300 L1400 520 L640 520 Z" fill="#0D1F17"/>'
        '<path d="M900 520 C1000 420 1120 430 1220 360 S1340 310 1400 340 L1400 520 Z" fill="#0A1711"/>'
        '</svg>'
    )


def render() -> str:
    body = f"""
<header class="nav" data-purl-section="header">
  <div class="wrap nav-inner">
    <a class="brand" href="#main"><span class="brand-mark" aria-hidden="true">❧</span>Verdance<sup>®</sup></a>
    <nav class="nav-links" aria-label="Primary navigation"><a href="#studio">Studio</a><a href="#work">Work</a><a href="#services">Services</a><a href="#contact">Contact</a></nav>
    <a class="nav-cta" href="#contact">Start a project</a>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    <div class="wrap hero-inner">
      <div class="meta-row"><span><i class="dot" aria-hidden="true"></i>Studio est. 2019</span><span>Design — Strategy — Build</span></div>
      <div class="hero-copy">
        <h1><span class="hero-line">Agency</span><span class="hero-line second">Websites <em class="script">that win</em></span></h1>
        <div class="hero-sub"><p>We build quiet, confident digital homes for studios, hotels and independent brands. Considered strategy, editorial craft and sites that feel inevitable.</p><span class="arrow" aria-hidden="true">↓</span></div>
      </div>
    </div>
    <div class="feature">
      <hr class="brass-line">
      {img(_art(0), 'Emerald-tinted studio workspace with architecture and plants', 1400, 620, css_class='feature-img')}
      <div class="wrap feature-caption"><span>Recent collaboration — Casa Verde, Lisbon</span><span class="script">built with care, launched in spring</span></div>
    </div>
    <div class="marquee" aria-label="Awards and recognition">
      <div class="marquee-track">
        <div class="marquee-group"><span>Awwwards Honors</span><i>◆</i><span>CSS Design Awards</span><i>◆</i><span>FWA of the Day</span><i>◆</i><span>Webby Nominee</span><i>◆</i><span>Site Inspire Featured</span><i>◆</i></div>
        <div class="marquee-group" aria-hidden="true"><span>Awwwards Honors</span><i>◆</i><span>CSS Design Awards</span><i>◆</i><span>FWA of the Day</span><i>◆</i><span>Webby Nominee</span><i>◆</i><span>Site Inspire Featured</span><i>◆</i></div>
      </div>
    </div>
  </section>
  <section class="section" id="studio" data-purl-section="studio">
    <div class="wrap studio-grid">
      <span class="eyebrow">[ The Studio ]</span>
      <div>
        <p class="statement">We make websites that feel <em class="script">considered</em> from the first line to the last pixel. Small team, senior hands, no hand-offs.</p>
        <div class="stats">
          <div class="stat"><strong>48</strong><span>Projects shipped</span></div>
          <div class="stat"><strong>14</strong><span>Awards won</span></div>
          <div class="stat"><strong>9</strong><span>Countries</span></div>
          <div class="stat"><strong>100%</strong><span>Referral-led</span></div>
        </div>
      </div>
    </div>
  </section>
  <section class="section work" id="work" data-purl-section="work">
    <div class="wrap">
      <div class="section-head"><div><span class="eyebrow">[ Selected Work ]</span><h2>Recent <em class="script">projects</em></h2></div><p>Four recent launches across hospitality, architecture and independent retail. Each one built from scratch, none from a template.</p></div>
      <div class="work-grid">
        <a class="work-card tall" href="#contact"><div class="work-media">{img(_art(1), 'Casa Verde hospitality website preview', 800, 900)}<span class="work-label">Hospitality</span></div><div class="work-body"><h3>Casa Verde</h3><span>Lisbon · 2026</span><span class="arrow" aria-hidden="true">↗</span></div></a>
        <a class="work-card" href="#contact"><div class="work-media">{img(_art(2), 'Atelier North architecture website preview', 800, 800)}<span class="work-label">Architecture</span></div><div class="work-body"><h3>Atelier North</h3><span class="arrow" aria-hidden="true">↗</span></div></a>
        <a class="work-card" href="#contact"><div class="work-media">{img(_art(3), 'Maren retail website preview', 800, 800)}<span class="work-label">Retail</span></div><div class="work-body"><h3>Maren</h3><span class="arrow" aria-hidden="true">↗</span></div></a>
        <a class="work-card wide" href="#contact"><div class="work-media">{img(_art(4), 'Verdant journal editorial website preview', 1400, 520)}<span class="work-label">Editorial</span></div><div class="work-body"><h3>Verdant Journal</h3><span>Editorial platform · 2025</span><span class="arrow" aria-hidden="true">↗</span></div></a>
      </div>
    </div>
  </section>
  <section class="section" id="services" data-purl-section="services">
    <div class="wrap services-grid">
      <div class="services-head"><span class="eyebrow">[ What we do ]</span><h2>Services, <em class="script">end to end</em></h2><p>From the first conversation to launch day, one senior team carries the work through.</p></div>
      <div class="service-list">
        <div class="service-row"><span class="num">01</span><div><h3>Strategy &amp; positioning</h3><p>Audience, narrative and a clear point of view before a single layout is drawn.</p></div><span class="arrow" aria-hidden="true">↗</span></div>
        <div class="service-row"><span class="num">02</span><div><h3>Art direction</h3><p>Type, palette, image treatment and motion that feel unmistakably yours.</p></div><span class="arrow" aria-hidden="true">↗</span></div>
        <div class="service-row"><span class="num">03</span><div><h3>Web design</h3><p>Editorial layouts, responsive systems and prototypes built to be lived in.</p></div><span class="arrow" aria-hidden="true">↗</span></div>
        <div class="service-row"><span class="num">04</span><div><h3>Build &amp; launch</h3><p>Clean front-end code, considered interactions and a calm handover.</p></div><span class="arrow" aria-hidden="true">↗</span></div>
      </div>
    </div>
  </section>
  <section class="recognition" id="recognition" data-purl-section="recognition">
    <div class="wrap">
      <div class="rec-head"><span class="eyebrow">[ Recognition ]</span><hr class="brass-line"></div>
      <div class="awards">
        <article class="award"><span class="ico" aria-hidden="true">✦</span><h3>Site of the Day</h3><p>Awwwards · Casa Verde · 2026</p></article>
        <article class="award"><span class="ico" aria-hidden="true">❖</span><h3>Best UI, Gold</h3><p>CSS Design Awards · Maren · 2025</p></article>
        <article class="award"><span class="ico" aria-hidden="true">◆</span><h3>FWA of the Day</h3><p>Verdant Journal · 2025</p></article>
      </div>
      <div class="press"><span>Design Week</span><span>Monocle</span><span>It's Nice That</span><span>Dezeen</span><span>Creative Review</span></div>
    </div>
  </section>
  <section class="contact" id="contact" data-purl-section="cta">
    <div class="wrap">
      <span class="eyebrow">[ Let's begin ]</span>
      <h2>Have a project<em class="script">in mind?</em></h2>
      <p>We take on a small number of projects each season. Tell us what you are building and we will reply with a clear next step.</p>
      <div class="contact-actions"><a class="brass-cta" href="mailto:hello@verdance.studio">hello@verdance.studio</a><a class="ghost-cta" href="#studio">Book a call</a></div>
    </div>
  </section>
</main>
<footer data-purl-section="footer">
  <div class="wrap">
    <div class="footer-grid">
      <div><a class="footer-brand" href="#main"><span class="brand-mark" aria-hidden="true">❧</span>Verdance<sup>®</sup></a><p>A design studio for considered brands. We work in the open, keep our promises and make websites that last longer than a trend.</p><p>Lisbon — Remote worldwide</p></div>
      <div class="footer-col"><h3>Navigate</h3><a href="#studio">Studio</a><a href="#work">Work</a><a href="#services">Services</a><a href="#contact">Contact</a></div>
      <div class="footer-col"><h3>Elsewhere</h3><a href="#recognition">Awards</a><a href="#work">Journal</a><a href="#contact">Instagram</a><a href="#contact">LinkedIn</a></div>
    </div>
    <div class="footer-bottom"><span>© 2026 Verdance Studio</span><span>Made with care in Lisbon</span></div>
  </div>
</footer>
"""
    return document(
        title='Verdance — Dark emerald studio',
        description='A dark emerald design studio website with brass hairlines, giant display typography, italic serif accents and an asymmetric work grid.',
        lang='en',
        css=CSS,
        body=body,
        theme_color=P['forest'],
    )
