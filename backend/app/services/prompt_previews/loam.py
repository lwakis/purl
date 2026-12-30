"""Preview for the Loam warm organic studio prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'sand': '#EFE7D8',
    'sand2': '#E6DAC5',
    'sandhi': '#F6F0E4',
    'terra': '#C4633F',
    'terra_dark': '#A64F30',
    'olive': '#6B7048',
    'olive_dark': '#565A39',
    'clay': '#CF9A6F',
    'ink': '#2B251D',
    'soft': '#5C5345',
}

CSS = """
:root{
  --sand:#EFE7D8;--sand2:#E6DAC5;--sandhi:#F6F0E4;--terra:#C4633F;--terra-dark:#A64F30;--olive:#6B7048;--olive-dark:#565A39;--clay:#CF9A6F;--ink:#2B251D;--soft:#5C5345;
  --display:Georgia,"Liberation Serif",serif;--body:system-ui,-apple-system,"Segoe UI",sans-serif;
  --fs-xs:12px;--fs-sm:13px;--fs-base:14px;--fs-md:16px;--fs-lg:18px;--fs-xl:22px;--fs-2xl:28px;--fs-3xl:38px;--fs-4xl:56px;
  --r-sm:12px;--r-mid:20px;--r-card:28px;--r-pill:999px;--blob1:58% 42% 55% 45% / 46% 55% 45% 54%;--blob2:44% 56% 38% 62% / 52% 42% 58% 48%;
  --shadow:color-mix(in srgb, var(--ink) 12%, transparent);--grain:rgba(43,37,29,.035);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--sand);color:var(--ink);font-family:var(--body);font-size:var(--fs-md);line-height:1.55;overflow-x:hidden}
body::before{content:"";position:fixed;inset:0;z-index:40;pointer-events:none;background-image:radial-gradient(var(--grain) 1px,transparent 1px);background-size:4px 4px}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none;display:inline-flex;align-items:center}
button,input,textarea{font:inherit}
h1,h2,h3{margin:0;font-family:var(--display);font-weight:700;letter-spacing:-.025em;line-height:1.04;overflow-wrap:anywhere}
h1{font-size:var(--fs-4xl)}
h2{font-size:var(--fs-3xl)}
h3{font-size:var(--fs-xl);line-height:1.15}
p{margin:0;overflow-wrap:anywhere}
em{font-style:italic;color:var(--terra-dark)}
.wrap{width:100%;max-width:1200px;margin:0 auto;padding:0 28px}
.nav{position:sticky;top:0;z-index:30;background:rgba(239,231,216,.86);backdrop-filter:blur(14px) saturate(130%);border-bottom:1px solid rgba(43,37,29,.1)}
.nav-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:72px}
.brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-xl);font-weight:700;letter-spacing:-.02em}
.brand-badge{width:36px;height:36px;border-radius:var(--r-pill);background:var(--terra-dark);color:var(--sandhi);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-md);font-family:var(--body)}
.brand i{font-style:normal;color:var(--terra-dark)}
.nav-links{display:flex;align-items:center;gap:26px;font-size:var(--fs-base);color:var(--soft)}
.nav-links a{min-height:44px;font-weight:500}
.nav-links a:hover,.nav-links a:focus-visible{color:var(--terra-dark)}
.pill-cta{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:0 20px;border-radius:var(--r-pill);background:var(--ink);color:var(--sandhi);font-size:var(--fs-base);font-weight:600;transition:background 160ms ease}
.pill-cta:hover,.pill-cta:focus-visible{background:var(--terra-dark)}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:var(--fs-xs);letter-spacing:.2em;text-transform:uppercase;font-weight:700;color:var(--terra-dark);margin-bottom:14px}
.eyebrow.olive{color:var(--olive-dark)}
.hero{position:relative;padding:64px 0 72px;overflow:hidden}
.hero::before{content:"";position:absolute;width:520px;height:520px;border-radius:var(--blob1);background:var(--clay);opacity:.28;filter:blur(70px);top:-160px;right:-120px;pointer-events:none}
.hero::after{content:"";position:absolute;width:420px;height:420px;border-radius:var(--blob2);background:var(--olive);opacity:.16;filter:blur(80px);bottom:-180px;left:-160px;pointer-events:none}
.hero-grid{position:relative;z-index:1;display:grid;grid-template-columns:minmax(0,1.02fr) minmax(0,.98fr);gap:56px;align-items:center}
.hero h1{margin-bottom:20px;max-width:560px}
.squiggle{display:block;width:190px;height:14px;margin:8px 0 0}
.hero .lede{font-size:var(--fs-lg);color:var(--soft);max-width:500px;margin-bottom:26px}
.hero-actions{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:30px}
.cta-main{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 22px;border-radius:var(--r-pill);background:var(--terra-dark);color:var(--sandhi);font-size:var(--fs-base);font-weight:600;transition:background 160ms ease}
.cta-main:hover,.cta-main:focus-visible{background:var(--ink)}
.ghost-cta{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 22px;border-radius:var(--r-pill);border:1px solid color-mix(in srgb, var(--ink) 28%, transparent);color:var(--ink);font-size:var(--fs-base);font-weight:600;transition:border-color 160ms ease,background 160ms ease}
.ghost-cta:hover,.ghost-cta:focus-visible{border-color:var(--ink);background:var(--sandhi)}
.hero-note{display:flex;align-items:center;gap:10px;font-size:var(--fs-sm);color:var(--soft)}
.hero-note b{color:var(--ink)}
.avatar-stack{display:flex}
.avatar-stack span{width:30px;height:30px;border-radius:var(--r-pill);border:2px solid var(--sand);margin-left:-8px;display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-xs);font-weight:700;color:var(--ink);background:var(--clay)}
.avatar-stack span:first-child{margin-left:0;background:var(--olive);color:var(--sandhi)}
.hero-visual{position:relative}
.hero-photo{width:100%;aspect-ratio:4/4.4;object-fit:cover;border-radius:var(--blob1);border:6px solid var(--sandhi);box-shadow:0 24px 60px var(--shadow)}
.prompt-chip{position:absolute;left:-18px;bottom:64px;max-width:230px;padding:14px 16px;border-radius:var(--r-mid);background:var(--sandhi);box-shadow:0 18px 44px var(--shadow);font-size:var(--fs-sm);color:var(--soft);line-height:1.45}
.prompt-chip strong{display:block;font-family:var(--display);font-size:var(--fs-base);color:var(--ink);margin-bottom:3px}
.gen-pill{position:absolute;right:6px;top:26px;display:inline-flex;align-items:center;gap:7px;padding:9px 14px;border-radius:var(--r-pill);background:var(--olive-dark);color:var(--sandhi);font-size:var(--fs-xs);font-weight:700;letter-spacing:.04em;box-shadow:0 12px 28px var(--shadow)}
.gen-pill i{width:8px;height:8px;border-radius:var(--r-pill);background:var(--clay);display:inline-block}
.stats{background:var(--ink);color:var(--sand);padding:34px 0}
.stats-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}
.stat{padding:0 20px;border-left:1px solid color-mix(in srgb, var(--sand) 18%, transparent)}
.stat:first-child{border-left:0;padding-left:0}
.stat strong{display:block;font-family:var(--display);font-size:var(--fs-3xl);font-weight:700;color:var(--clay);line-height:1;letter-spacing:-.03em;margin-bottom:8px}
.stat span{display:block;font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.16em;color:var(--sand);opacity:.8}
.section{padding:84px 0;position:relative}
.work{background:var(--sand);overflow:hidden}
.work::before{content:"";position:absolute;width:460px;height:460px;border-radius:var(--blob2);background:var(--terra);opacity:.12;filter:blur(80px);top:80px;right:-160px;pointer-events:none}
.section-head{position:relative;z-index:1;display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:20px;margin-bottom:34px}
.section-head h2{max-width:560px}
.arrow-link{display:inline-flex;align-items:center;gap:8px;min-height:44px;color:var(--olive-dark);font-weight:600;font-size:var(--fs-base);border-bottom:1px solid transparent}
.arrow-link:hover,.arrow-link:focus-visible{border-bottom-color:var(--olive-dark)}
.work-grid{position:relative;z-index:1;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}
.project{display:flex;flex-direction:column;background:var(--sandhi);border:1px solid color-mix(in srgb, var(--ink) 7%, transparent);border-radius:var(--r-card);overflow:hidden;transition:transform 180ms ease}
.project:hover,.project:focus-visible{transform:translateY(-4px)}
.project-img{position:relative;height:170px;overflow:hidden}
.project-img img{width:100%;height:100%;object-fit:cover}
.tag{position:absolute;top:12px;left:12px;padding:5px 10px;border-radius:var(--r-pill);background:var(--sandhi);color:var(--ink);font-size:var(--fs-xs);font-weight:700;letter-spacing:.04em}
.project-body{padding:18px;display:flex;flex-direction:column;gap:8px;flex:1}
.project-body h3{font-size:var(--fs-xl)}
.project-body p{font-size:var(--fs-sm);color:var(--soft);line-height:1.5;flex:1}
.project-meta{font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.12em;color:var(--terra-dark);font-weight:700}
.services{background:var(--sandhi);border-top:1px solid color-mix(in srgb, var(--ink) 8%, transparent);border-bottom:1px solid color-mix(in srgb, var(--ink) 8%, transparent)}
.services-grid{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:56px;align-items:start}
.services-intro h2{margin-bottom:16px;max-width:420px}
.services-intro p{color:var(--soft);font-size:var(--fs-md);line-height:1.65;margin-bottom:24px;max-width:400px}
.pill-olive{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:0 20px;border-radius:var(--r-pill);background:var(--olive-dark);color:var(--sandhi);font-size:var(--fs-base);font-weight:600;transition:background 160ms ease}
.pill-olive:hover,.pill-olive:focus-visible{background:var(--ink)}
.service-list{border-top:1px solid color-mix(in srgb, var(--ink) 14%, transparent)}
.service-row{display:grid;grid-template-columns:48px 46px 1fr auto;gap:16px;align-items:center;padding:20px 0;border-bottom:1px solid color-mix(in srgb, var(--ink) 14%, transparent)}
.serial{font-family:var(--display);font-size:var(--fs-md);color:var(--terra-dark);font-weight:700}
.service-icon{width:46px;height:46px;border-radius:var(--r-sm);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-lg);background:var(--clay);color:var(--ink)}
.service-icon.olive{background:var(--olive);color:var(--sandhi)}
.service-icon.terra{background:var(--terra);color:var(--sandhi)}
.service-copy h3{font-size:var(--fs-lg);margin-bottom:4px}
.service-copy p{font-size:var(--fs-sm);color:var(--soft);line-height:1.5}
.service-arrow{font-size:var(--fs-lg);color:var(--olive-dark);width:36px;height:36px;border-radius:var(--r-pill);border:1px solid color-mix(in srgb, var(--ink) 16%, transparent);display:inline-flex;align-items:center;justify-content:center}
.studio{background:var(--sand);overflow:hidden}
.studio::before{content:"";position:absolute;width:520px;height:520px;border-radius:var(--blob1);background:var(--olive);opacity:.13;filter:blur(90px);bottom:-200px;left:-160px;pointer-events:none}
.studio-grid{position:relative;z-index:1;display:grid;grid-template-columns:minmax(0,.88fr) minmax(0,1.12fr);gap:56px;align-items:center}
.studio-photo-wrap{position:relative}
.studio-photo{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:var(--blob2);border:6px solid var(--sandhi);box-shadow:0 24px 60px var(--shadow)}
.est-card{position:absolute;right:-12px;bottom:24px;padding:16px 18px;border-radius:var(--r-mid);background:var(--terra-dark);color:var(--sandhi);box-shadow:0 18px 44px var(--shadow);max-width:180px}
.est-card strong{display:block;font-family:var(--display);font-size:var(--fs-xl);line-height:1;margin-bottom:4px}
.est-card span{font-size:var(--fs-xs);letter-spacing:.12em;text-transform:uppercase;opacity:.9}
.studio-copy h2{margin-bottom:18px;max-width:540px}
.studio-copy > p{color:var(--soft);font-size:var(--fs-md);line-height:1.65;max-width:500px;margin-bottom:26px}
.values{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.value{padding:18px;border-radius:var(--r-mid);background:var(--sandhi);border:1px solid color-mix(in srgb, var(--ink) 7%, transparent)}
.value-icon{width:38px;height:38px;border-radius:var(--r-pill);background:var(--clay);color:var(--ink);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-md);margin-bottom:12px}
.value:nth-child(2) .value-icon{background:var(--olive);color:var(--sandhi)}
.value:nth-child(3) .value-icon{background:var(--terra);color:var(--sandhi)}
.value h3{font-size:var(--fs-md);margin-bottom:6px}
.value p{font-size:var(--fs-sm);color:var(--soft);line-height:1.5}
.contact{background:var(--terra-dark);color:var(--sandhi);padding:76px 0;position:relative;overflow:hidden}
.contact::before{content:"";position:absolute;width:420px;height:420px;border-radius:var(--blob1);background:var(--sandhi);opacity:.12;filter:blur(80px);top:-160px;right:-100px;pointer-events:none}
.contact::after{content:"";position:absolute;width:360px;height:360px;border-radius:var(--blob2);background:var(--ink);opacity:.22;filter:blur(80px);bottom:-160px;left:-80px;pointer-events:none}
.contact-grid{position:relative;z-index:1;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:52px;align-items:center}
.contact .eyebrow{color:var(--sandhi);opacity:.85}
.contact h2{color:var(--sandhi);margin-bottom:16px;max-width:460px}
.contact-copy p{font-size:var(--fs-md);line-height:1.65;color:var(--sandhi);opacity:.92;max-width:440px;margin-bottom:24px}
.contact-line{display:flex;flex-wrap:wrap;gap:10px 24px;font-size:var(--fs-sm);color:var(--sandhi)}
.contact-line span{display:inline-flex;align-items:center;gap:8px}
.form-card{padding:24px;border-radius:var(--r-card);background:var(--sandhi);color:var(--ink);box-shadow:0 28px 64px var(--shadow)}
.form-row{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px}
.field{display:block;margin-bottom:12px}
.field span{display:block;font-size:var(--fs-xs);letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:var(--soft);margin-bottom:6px}
.field input,.field textarea{width:100%;min-height:46px;padding:11px 14px;border-radius:var(--r-sm);border:1px solid color-mix(in srgb, var(--ink) 12%, transparent);background:var(--sand);color:var(--ink);font-size:var(--fs-base);outline:0}
.field textarea{min-height:110px;resize:vertical}
.field input:focus,.field textarea:focus{border-color:var(--terra-dark)}
.submit-button{display:inline-flex;align-items:center;justify-content:center;gap:8px;width:100%;min-height:48px;border:0;border-radius:var(--r-pill);background:var(--ink);color:var(--sandhi);font-size:var(--fs-base);font-weight:600;cursor:pointer;transition:background 160ms ease}
.submit-button:hover,.submit-button:focus-visible{background:var(--terra-dark)}
footer{background:var(--ink);color:var(--sand);padding:56px 0 26px}
.footer-grid{display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr;gap:32px;padding-bottom:36px}
.footer-brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-xl);font-weight:700;margin-bottom:14px}
.footer-brand i{font-style:normal;color:var(--clay)}
.footer-grid p{font-size:var(--fs-sm);color:var(--sand);opacity:.85;max-width:280px;line-height:1.6;margin-bottom:16px}
.socials{display:flex;gap:8px}
.socials a{width:38px;height:38px;border-radius:var(--r-pill);border:1px solid color-mix(in srgb, var(--sand) 28%, transparent);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-xs);font-weight:700;color:var(--sand)}
.socials a:hover,.socials a:focus-visible{background:var(--terra-dark);border-color:var(--terra-dark);color:var(--sandhi)}
.footer-col h3{font-family:var(--body);font-size:var(--fs-xs);letter-spacing:.18em;text-transform:uppercase;color:var(--clay);margin-bottom:14px}
.footer-col a{display:flex;align-items:center;min-height:40px;font-size:var(--fs-sm);color:var(--sand)}
.footer-col a:hover,.footer-col a:focus-visible{color:var(--clay)}
.footer-bottom{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding-top:20px;border-top:1px solid color-mix(in srgb, var(--sand) 16%, transparent);font-size:var(--fs-xs);color:var(--sand)}
.footer-bottom a{display:inline-flex;align-items:center;min-height:44px;color:var(--sand)}
@media (max-width:980px){
  .hero-grid,.services-grid,.studio-grid,.contact-grid{grid-template-columns:minmax(0,1fr);gap:36px}
  .work-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .nav-links{display:none}
  .footer-grid{grid-template-columns:1fr 1fr}
  .hero-visual{max-width:520px;margin:0 auto;width:100%}
  .studio-photo-wrap{max-width:460px}
}
@media (max-width:720px){
  :root{--fs-4xl:38px;--fs-3xl:28px}
  .wrap{padding:0 18px}
  .hero{padding:40px 0 48px}
  .hero .lede{font-size:var(--fs-md)}
  .section{padding:56px 0}
  .work-grid{grid-template-columns:minmax(0,1fr)}
  .stats-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
  .stat{border-left:0;padding:0}
  .service-row{grid-template-columns:36px 42px 1fr;gap:12px}
  .service-arrow{display:none}
  .values{grid-template-columns:minmax(0,1fr)}
  .form-row{grid-template-columns:minmax(0,1fr)}
  .contact{padding:52px 0}
  .footer-grid{grid-template-columns:minmax(0,1fr)}
  a,button,input,textarea{min-height:44px}
  a,button{min-width:44px}
  .prompt-chip{left:8px;bottom:20px}
  .est-card{right:4px}
  .footer-col a{min-height:44px}
}
"""


def _scene(kind: int) -> str:
    if kind == 0:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="900" viewBox="0 0 760 900">'
            '<rect width="760" height="900" fill="#E6DAC5"/>'
            '<rect x="0" y="560" width="760" height="340" fill="#CF9A6F"/>'
            '<path d="M0 560 C190 520 300 590 460 560 S650 510 760 550 L760 640 L0 640 Z" fill="#A64F30"/>'
            '<rect x="120" y="130" width="300" height="360" rx="150" fill="#F6F0E4"/>'
            '<circle cx="270" cy="280" r="96" fill="#C4633F"/>'
            '<path d="M270 330 C250 260 280 220 330 210 C330 270 310 320 270 330 Z" fill="#565A39"/>'
            '<path d="M270 330 C230 290 210 250 210 200 C260 230 275 280 270 330 Z" fill="#6B7048"/>'
            '<rect x="470" y="380" width="160" height="220" rx="22" fill="#EFE7D8"/>'
            '<rect x="500" y="420" width="100" height="12" rx="6" fill="#C4633F"/>'
            '<rect x="500" y="450" width="70" height="10" rx="5" fill="#5C5345"/>'
            '<circle cx="550" cy="520" r="34" fill="#6B7048"/>'
            '<path d="M520 660 H640 M540 700 H620" stroke="#2B251D" stroke-width="8" stroke-linecap="round" opacity=".55"/>'
            '<circle cx="90" cy="720" r="42" fill="#6B7048"/>'
            '<path d="M40 760 C120 720 180 790 250 760" stroke="#2B251D" stroke-width="4" fill="none" opacity=".3"/>'
            '</svg>'
        )
    if kind == 1:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="480" viewBox="0 0 640 480">'
            '<rect width="640" height="480" fill="#E6DAC5"/>'
            '<circle cx="420" cy="170" r="150" fill="#C4633F"/>'
            '<path d="M0 360 C140 300 260 390 400 340 S560 300 640 330 L640 480 L0 480 Z" fill="#565A39"/>'
            '<rect x="80" y="90" width="170" height="220" rx="24" fill="#F6F0E4"/>'
            '<rect x="110" y="130" width="110" height="16" rx="8" fill="#2B251D"/>'
            '<rect x="110" y="166" width="80" height="12" rx="6" fill="#CF9A6F"/>'
            '<rect x="110" y="206" width="110" height="60" rx="12" fill="#E6DAC5"/>'
            '</svg>'
        )
    if kind == 2:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="480" viewBox="0 0 640 480">'
            '<rect width="640" height="480" fill="#565A39"/>'
            '<circle cx="300" cy="230" r="150" fill="#EFE7D8"/>'
            '<path d="M300 360 C240 260 300 190 390 160 C390 270 350 340 300 360 Z" fill="#C4633F"/>'
            '<path d="M300 360 C200 310 170 250 170 170 C260 220 300 300 300 360 Z" fill="#6B7048"/>'
            '<rect x="440" y="80" width="130" height="170" rx="20" fill="#CF9A6F"/>'
            '<circle cx="505" cy="150" r="34" fill="#2B251D"/>'
            '</svg>'
        )
    if kind == 3:
        return svg_uri(
            '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="480" viewBox="0 0 640 480">'
            '<rect width="640" height="480" fill="#EFE7D8"/>'
            '<rect x="60" y="70" width="240" height="320" rx="40" fill="#A64F30"/>'
            '<rect x="340" y="110" width="230" height="240" rx="110" fill="#6B7048"/>'
            '<circle cx="455" cy="230" r="70" fill="#F6F0E4"/>'
            '<path d="M110 340 C170 260 240 300 260 190" stroke="#F6F0E4" stroke-width="10" fill="none" stroke-linecap="round"/>'
            '<circle cx="110" cy="340" r="16" fill="#CF9A6F"/>'
            '</svg>'
        )
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="800" viewBox="0 0 640 800">'
        '<rect width="640" height="800" fill="#E6DAC5"/>'
        '<circle cx="480" cy="180" r="150" fill="#CF9A6F"/>'
        '<rect x="70" y="250" width="310" height="390" rx="155" fill="#F6F0E4"/>'
        '<circle cx="225" cy="430" r="86" fill="#C4633F"/>'
        '<path d="M225 470 C180 400 220 340 300 320 C300 420 275 460 225 470 Z" fill="#565A39"/>'
        '<path d="M225 470 C170 430 140 370 140 320 C220 360 240 420 225 470 Z" fill="#6B7048"/>'
        '<rect x="430" y="420" width="140" height="190" rx="20" fill="#2B251D"/>'
        '<circle cx="500" cy="490" r="34" fill="#EFE7D8"/>'
        '<path d="M20 700 C180 640 360 720 620 650" stroke="#A64F30" stroke-width="8" fill="none" opacity=".45"/>'
        '</svg>'
    )


def render() -> str:
    body = f"""
<header class="nav" data-purl-section="header">
  <div class="wrap nav-inner">
    <a class="brand" href="#main"><span class="brand-badge" aria-hidden="true">❧</span>Loam<i>.</i></a>
    <nav class="nav-links" aria-label="Primary navigation"><a href="#work">Work</a><a href="#services">Services</a><a href="#studio">Studio</a><a href="#contact">Contact</a></nav>
    <a class="pill-cta" href="#contact">Start a project ↗</a>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    <div class="wrap hero-grid">
      <div>
        <p class="eyebrow olive"><span aria-hidden="true">✦</span>Agency websites, grown by prompt</p>
        <h1>Warm, living websites <em>made by hand,</em><svg class="squiggle" viewBox="0 0 190 14" role="presentation" aria-hidden="true"><path d="M2 9 C28 2 44 13 68 7 S104 2 126 8 S162 12 188 5" fill="none" stroke="#A64F30" stroke-width="3" stroke-linecap="round"/></svg> grown from a single idea.</h1>
        <p class="lede">Loam is a small studio making considered sites for founders who want their work to feel planted, not templated. We design the story, the rhythm and every detail around it.</p>
        <div class="hero-actions"><a class="cta-main" href="#contact">Grow your site →</a><a class="ghost-cta" href="#work">See our work</a></div>
        <div class="hero-note"><div class="avatar-stack" aria-hidden="true"><span>MC</span><span>JL</span><span>AK</span></div><span><b>48 studios</b> grew with Loam this year</span></div>
      </div>
      <div class="hero-visual">
        {img(_scene(0), 'Warm studio still life with ceramic vase and plant', 760, 900, css_class='hero-photo')}
        <div class="prompt-chip"><strong>Prompt</strong>“A calm studio site with clay tones, big serif type and room to breathe.”</div>
        <span class="gen-pill"><i aria-hidden="true"></i>Generated in 40s</span>
      </div>
    </div>
  </section>
  <section class="stats" data-purl-section="stats">
    <div class="wrap stats-grid">
      <div class="stat"><strong>1,240</strong><span>Prompts grown</span></div>
      <div class="stat"><strong>94%</strong><span>Clients return</span></div>
      <div class="stat"><strong>40s</strong><span>First draft</span></div>
      <div class="stat"><strong>9k+</strong><span>Pages shipped</span></div>
    </div>
  </section>
  <section class="section work" id="work" data-purl-section="work">
    <div class="wrap">
      <div class="section-head"><div><p class="eyebrow">Selected work</p><h2>Studios we grew from a single prompt</h2></div><a class="arrow-link" href="#services">View the full library →</a></div>
      <div class="work-grid">
        <article class="project"><div class="project-img">{img(_scene(1), 'Northwind studio project preview', 640, 480)}<span class="tag">Brand site</span></div><div class="project-body"><span class="project-meta">Northwind · 6 pages</span><h3>Northwind</h3><p>A quiet portfolio for an architecture practice, built around light and long captions.</p></div></article>
        <article class="project"><div class="project-img">{img(_scene(2), 'Verdant goods project preview', 640, 480)}<span class="tag">Shop</span></div><div class="project-body"><span class="project-meta">Verdant · 4 pages</span><h3>Verdant Goods</h3><p>A small-batch shop with a plant-filled palette and a story-led product page.</p></div></article>
        <article class="project"><div class="project-img">{img(_scene(3), 'Field Notes project preview', 640, 480)}<span class="tag">Editorial</span></div><div class="project-body"><span class="project-meta">Field Notes · 8 pages</span><h3>Field Notes</h3><p>A slow newsletter turned into a warm, readable home for essays and letters.</p></div></article>
        <article class="project"><div class="project-img">{img(_scene(4), 'Casa Lucia project preview', 640, 480)}<span class="tag">Hospitality</span></div><div class="project-body"><span class="project-meta">Casa Lucía · 5 pages</span><h3>Casa Lucía</h3><p>A guesthouse site with sun-washed photography, soft type and a simple booking flow.</p></div></article>
      </div>
    </div>
  </section>
  <section class="section services" id="services" data-purl-section="services">
    <div class="wrap services-grid">
      <div class="services-intro"><p class="eyebrow">What we do</p><h2>From a prompt to a whole studio site.</h2><p>We pair a library of grown layouts with a designer's eye, so every page feels specific to your work and ready to ship.</p><a class="pill-olive" href="#work">Browse all prompts</a></div>
      <div class="service-list">
        <div class="service-row"><span class="serial">01</span><span class="service-icon" aria-hidden="true">▦</span><div class="service-copy"><h3>Layout &amp; story</h3><p>Editorial page structures that lead the eye from first line to final ask.</p></div><span class="service-arrow" aria-hidden="true">↗</span></div>
        <div class="service-row"><span class="serial">02</span><span class="service-icon olive" aria-hidden="true">◫</span><div class="service-copy"><h3>Design system</h3><p>Palette, type scale and components tuned to feel grown rather than assembled.</p></div><span class="service-arrow" aria-hidden="true">↗</span></div>
        <div class="service-row"><span class="serial">03</span><span class="service-icon terra" aria-hidden="true">✎</span><div class="service-copy"><h3>Copy &amp; voice</h3><p>Words that sound like a person, not a pitch deck, written alongside the layout.</p></div><span class="service-arrow" aria-hidden="true">↗</span></div>
        <div class="service-row"><span class="serial">04</span><span class="service-icon" aria-hidden="true">↗</span><div class="service-copy"><h3>Build &amp; launch</h3><p>Clean, responsive code handed over ready to edit, host and grow.</p></div><span class="service-arrow" aria-hidden="true">↗</span></div>
      </div>
    </div>
  </section>
  <section class="section studio" id="studio" data-purl-section="studio">
    <div class="wrap studio-grid">
      <div class="studio-photo-wrap">{img(_scene(5), 'Loam studio workspace with warm light and ceramics', 640, 800, css_class='studio-photo')}<div class="est-card"><strong>est. 2026</strong><span>a quiet studio</span></div></div>
      <div class="studio-copy">
        <p class="eyebrow">The studio</p>
        <h2>We believe good design should feel <em>grown</em>, not generated.</h2>
        <p>Loam is two designers and a writer working slowly on purpose. We keep our client list short, our palettes warm and our layouts generous, so the work feels like it belongs to you.</p>
        <div class="values">
          <article class="value"><span class="value-icon" aria-hidden="true">❧</span><h3>Rooted</h3><p>Every choice ties back to your story, your materials and the people you serve.</p></article>
          <article class="value"><span class="value-icon" aria-hidden="true">◌</span><h3>Unhurried</h3><p>Room to breathe, generous margins and copy that is not afraid of a pause.</p></article>
          <article class="value"><span class="value-icon" aria-hidden="true">✦</span><h3>Hand-finished</h3><p>The last ten percent is ours: the squiggle, the caption, the little overlap.</p></article>
        </div>
      </div>
    </div>
  </section>
  <section class="contact" id="contact" data-purl-section="contact">
    <div class="wrap contact-grid">
      <div class="contact-copy">
        <p class="eyebrow">Plant the seed</p>
        <h2>Let's grow something that feels like you.</h2>
        <p>Tell us about your studio and the site you have in mind. We answer every note within two working days, usually with a few ideas already attached.</p>
        <div class="contact-line"><span>✉ hello@loam.studio</span><span>⌖ Lisbon &amp; remote</span></div>
      </div>
      <form class="form-card" action="#contact" method="get">
        <div class="form-row">
          <label class="field"><span>Your name</span><input type="text" name="name" placeholder="Maya Chen" autocomplete="name" required></label>
          <label class="field"><span>Email</span><input type="email" name="email" placeholder="maya@studio.com" autocomplete="email" required></label>
        </div>
        <label class="field"><span>Describe your site</span><textarea name="brief" placeholder="A calm portfolio for a small architecture studio..."></textarea></label>
        <button class="submit-button" type="submit">Send the brief ↗</button>
      </form>
    </div>
  </section>
</main>
<footer data-purl-section="footer">
  <div class="wrap">
    <div class="footer-grid">
      <div><a class="footer-brand" href="#main"><span class="brand-badge" aria-hidden="true">❧</span>Loam<i>.</i></a><p>A small studio making warm, considered websites for people who care about the details.</p><div class="socials"><a href="#contact" aria-label="X — X">X</a><a href="#contact" aria-label="Dr — Dribbble">Dr</a><a href="#contact" aria-label="Ig — Instagram">Ig</a></div></div>
      <div class="footer-col"><h3>Library</h3><a href="#work">Work</a><a href="#services">Services</a><a href="#studio">Studio</a></div>
      <div class="footer-col"><h3>Studio</h3><a href="#studio">About</a><a href="#contact">Journal</a><a href="#contact">Careers</a></div>
      <div class="footer-col"><h3>Get in touch</h3><a href="#contact">hello@loam.studio</a><a href="#contact">Lisbon, Portugal</a><a href="#contact">Start a project</a></div>
    </div>
    <div class="footer-bottom"><span>© 2026 Loam Studio. Grown with care.</span><a href="#main">Privacy &amp; terms</a></div>
  </div>
</footer>
"""
    return document(
        title='Loam — Warm organic studio',
        description='A warm organic studio website with sand and terracotta tones, serif display type, organic photo shapes, work cards and a contact form.',
        lang='en',
        css=CSS,
        body=body,
        theme_color=P['sand'],
    )
