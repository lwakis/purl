"""Preview for The Atelier Brief editorial form prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'cream': '#FAF6EF',
    'deep': '#F3ECDF',
    'ink': '#1C1815',
    'soft': '#54493F',
    'burgundy': '#7B2D3B',
    'burgundy_deep': '#5E1F2B',
    'burgundy_lt': '#C98A93',
    'burgundy_bright': '#E3AAB2',
}

CSS = """
:root{
  --cream:#FAF6EF;--deep:#F3ECDF;--ink:#1C1815;--soft:#54493F;--burgundy:#7B2D3B;--burgundy-deep:#5E1F2B;--burgundy-lt:#C98A93;--burgundy-bright:#E3AAB2;
  --display:Georgia,"Liberation Serif",serif;--body:system-ui,-apple-system,"Segoe UI",sans-serif;
  --fs-xs:12px;--fs-sm:13px;--fs-base:14px;--fs-md:16px;--fs-lg:18px;--fs-xl:22px;--fs-2xl:28px;--fs-3xl:38px;--fs-4xl:52px;
  --r-sm:2px;
  --shadow:rgba(123,45,59,.55);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--cream);color:var(--ink);font-family:var(--body);font-size:var(--fs-md);line-height:1.6;position:relative}
body::before{content:"";position:fixed;inset:0;z-index:40;pointer-events:none;background-image:radial-gradient(rgba(28,24,21,.025) 1px,transparent 1px);background-size:4px 4px}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none;display:inline-flex;align-items:center}
button,input,textarea{font:inherit}
h1,h2,h3{margin:0;font-family:var(--display);font-weight:400;letter-spacing:-.012em;line-height:1.06;overflow-wrap:anywhere}
h1{font-size:var(--fs-4xl)}
h2{font-size:var(--fs-3xl)}
h3{font-size:var(--fs-xl);line-height:1.2}
p{margin:0;color:var(--soft);overflow-wrap:anywhere}
em{font-style:italic;color:var(--burgundy)}
.wrap{width:100%;max-width:1120px;margin:0 auto;padding:0 28px}
.nav{position:sticky;top:0;z-index:30;background:rgba(250,246,239,.88);backdrop-filter:blur(14px);border-bottom:1px solid color-mix(in srgb,var(--ink) 12%,transparent)}
.nav-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:68px}
.brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-xl);letter-spacing:-.01em;min-height:44px}
.brand img{width:32px;height:32px}
.nav-links{display:flex;align-items:center;gap:28px;font-size:var(--fs-xs);letter-spacing:.22em;text-transform:uppercase;color:var(--soft);font-weight:600}
.nav-links a{min-height:44px}
.nav-links a:hover,.nav-links a:focus-visible{color:var(--burgundy)}
.start-link{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding-bottom:3px;border-bottom:1px solid var(--ink);font-size:var(--fs-xs);letter-spacing:.22em;text-transform:uppercase;font-weight:700;transition:color 160ms ease,border-color 160ms ease}
.start-link:hover,.start-link:focus-visible{color:var(--burgundy);border-color:var(--burgundy)}
.hero{padding:92px 0 68px;position:relative}
.hero-top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;margin-bottom:30px}
.eyebrow{font-size:var(--fs-xs);letter-spacing:.24em;text-transform:uppercase;color:var(--burgundy);font-weight:700}
.hero-meta{font-size:var(--fs-xs);letter-spacing:.18em;text-transform:uppercase;color:var(--soft)}
.hero h1{max-width:880px;margin-bottom:24px}
.hero-copy{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:24px}
.hero-copy p{max-width:520px;font-size:var(--fs-lg);line-height:1.6}
.begin-link{display:inline-flex;align-items:center;gap:10px;min-height:44px;border-bottom:1px solid color-mix(in srgb,var(--ink) 42%,transparent);font-family:var(--display);font-size:var(--fs-lg);font-style:italic;padding-bottom:3px;transition:border-color 160ms ease,color 160ms ease}
.begin-link:hover,.begin-link:focus-visible{color:var(--burgundy);border-color:var(--burgundy)}
.trust{border-top:1px solid color-mix(in srgb,var(--ink) 14%,transparent);border-bottom:1px solid color-mix(in srgb,var(--ink) 14%,transparent);background:var(--deep);padding:22px 0}
.trust-inner{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px 28px}
.trust p{font-size:var(--fs-xs);letter-spacing:.2em;text-transform:uppercase;color:var(--soft)}
.logos{display:flex;flex-wrap:wrap;gap:10px 32px;font-family:var(--display);font-size:var(--fs-lg);color:var(--ink)}
.logos span:nth-child(even){font-style:italic;color:var(--burgundy)}
.brief{padding:78px 0 86px}
.brief-grid{max-width:1024px;margin:0 auto;display:grid;grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr);gap:64px;align-items:start}
.brief-intro h2{margin-bottom:18px;max-width:360px}
.brief-intro p{font-size:var(--fs-base);line-height:1.7;max-width:340px;margin-bottom:24px}
.rule{height:1px;background:color-mix(in srgb,var(--ink) 18%,transparent);border:0;margin:0 0 22px}
.contact-lines{display:grid;gap:8px;font-size:var(--fs-sm);color:var(--soft)}
.contact-lines strong{display:block;font-weight:600;color:var(--ink)}
.contact-lines a{display:inline-flex;align-items:center;min-height:44px;border-bottom:1px solid color-mix(in srgb,var(--ink) 24%,transparent);width:fit-content}
.contact-lines a:hover,.contact-lines a:focus-visible{color:var(--burgundy);border-color:var(--burgundy)}
.note{font-family:var(--display);font-style:italic;font-size:var(--fs-md);color:var(--soft);margin-top:22px;line-height:1.5}
.form{display:grid;gap:26px}
.field-row{display:grid;grid-template-columns:1fr 1fr;gap:28px}
.field{display:block}
.field label{display:block;font-family:var(--display);font-size:var(--fs-lg);color:var(--ink);margin-bottom:4px}
.field input,.field textarea{width:100%;min-height:46px;padding:6px 0 10px;border:0;border-bottom:1px solid color-mix(in srgb,var(--ink) 42%,transparent);border-radius:0;background:transparent;color:var(--ink);font-family:var(--body);font-size:var(--fs-md);font-weight:300;outline:0;transition:border-color 350ms ease,box-shadow 350ms ease}
.field textarea{min-height:118px;resize:vertical;line-height:1.6}
.field input::placeholder,.field textarea::placeholder{color:var(--soft);opacity:1;font-weight:300}
.field input:focus,.field textarea:focus{border-bottom-color:var(--burgundy);box-shadow:0 1px 0 0 var(--shadow)}
.form-foot{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:18px;padding-top:4px}
.privacy{font-size:var(--fs-xs);color:var(--soft);max-width:320px;line-height:1.6}
.privacy a{display:inline-flex;align-items:center;min-height:44px;color:var(--burgundy);text-decoration:underline;text-underline-offset:3px}
.submit-button{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:50px;padding:0 26px;border:0;border-radius:var(--r-sm);background:var(--ink);color:var(--cream);font-size:var(--fs-xs);letter-spacing:.22em;text-transform:uppercase;font-weight:700;cursor:pointer;transition:background 260ms ease,letter-spacing 260ms ease,transform 260ms ease}
.submit-button:hover,.submit-button:focus-visible{background:var(--burgundy);letter-spacing:.26em;transform:translateY(-2px)}
.work{background:var(--ink);color:var(--cream);padding:76px 0 70px}
.work-head{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:18px;margin-bottom:34px}
.work-head .eyebrow{color:var(--burgundy-bright)}
.work-head h2{color:var(--cream);font-size:var(--fs-3xl)}
.work-head p{color:var(--cream);opacity:.8;font-size:var(--fs-sm);max-width:280px;text-align:right}
.work-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;border-top:1px solid color-mix(in srgb,var(--cream) 20%,transparent)}
.work-item{padding:24px 24px 8px 0;border-right:1px solid color-mix(in srgb,var(--cream) 16%,transparent)}
.work-item:last-child{border-right:0;padding-right:0}
.work-item:nth-child(2){padding-left:24px}
.work-item:nth-child(3){padding-left:24px}
.work-num{display:block;font-family:var(--display);font-size:var(--fs-sm);color:var(--burgundy-bright);letter-spacing:.14em;margin-bottom:26px}
.work-item h3{font-size:var(--fs-2xl);color:var(--cream);margin-bottom:10px;line-height:1.12}
.work-item p{color:var(--cream);opacity:.78;font-size:var(--fs-sm);line-height:1.65;margin-bottom:16px}
.work-meta{font-size:var(--fs-xs);letter-spacing:.18em;text-transform:uppercase;color:var(--burgundy-bright)}
.process{background:var(--deep);padding:76px 0 84px}
.process-head{max-width:620px;margin-bottom:38px}
.process-head h2{margin-bottom:14px}
.process-head p{font-size:var(--fs-md);line-height:1.65}
.process-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px}
.step{padding-top:18px;border-top:1px solid color-mix(in srgb,var(--ink) 22%,transparent)}
.step .roman{display:block;font-family:var(--display);font-style:italic;font-size:var(--fs-xl);color:var(--burgundy);margin-bottom:18px}
.step h3{margin-bottom:10px}
.step p{font-size:var(--fs-sm);line-height:1.7}
footer{background:var(--cream);padding:48px 0 30px}
.footer-grid{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:36px;padding-bottom:34px}
.footer-brand{display:inline-flex;align-items:center;gap:10px;font-family:var(--display);font-size:var(--fs-xl);margin-bottom:14px}
.footer-brand img{width:30px;height:30px}
.footer-grid p{font-size:var(--fs-sm);max-width:300px;line-height:1.65}
.footer-col h3{font-family:var(--body);font-size:var(--fs-xs);letter-spacing:.22em;text-transform:uppercase;color:var(--burgundy);margin-bottom:14px;font-weight:700}
.footer-col a{display:flex;align-items:center;min-height:44px;font-size:var(--fs-sm);color:var(--soft)}
.footer-col a:hover,.footer-col a:focus-visible{color:var(--burgundy)}
.footer-bottom{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding-top:20px;border-top:1px solid color-mix(in srgb,var(--ink) 14%,transparent);font-size:var(--fs-xs);letter-spacing:.12em;text-transform:uppercase;color:var(--soft)}
@media (max-width:900px){
  .brief-grid{grid-template-columns:minmax(0,1fr);gap:36px}
  .work-grid,.process-grid{grid-template-columns:minmax(0,1fr)}
  .work-item{border-right:0;border-bottom:1px solid color-mix(in srgb,var(--cream) 16%,transparent);padding:22px 0 22px}
  .work-item:nth-child(2),.work-item:nth-child(3){padding-left:0}
  .work-item:last-child{border-bottom:0;padding-bottom:8px}
  .work-head p{text-align:left}
  .footer-grid{grid-template-columns:1fr 1fr}
  .nav-links{display:none}
}
@media (max-width:720px){
  :root{--fs-4xl:36px;--fs-3xl:28px;--fs-2xl:24px}
  .wrap{padding:0 18px}
  .hero{padding:52px 0 44px}
  .hero-copy p{font-size:var(--fs-md)}
  .hero-top{margin-bottom:20px}
  .trust{padding:18px 0}
  .logos{gap:8px 20px;font-size:var(--fs-md)}
  .brief{padding:52px 0 58px}
  .field-row{grid-template-columns:minmax(0,1fr);gap:22px}
  .form{gap:22px}
  .form-foot{align-items:flex-start;flex-direction:column}
  .submit-button{width:100%}
  .work,.process{padding:52px 0 58px}
  .process-grid{gap:24px}
  .footer-grid{grid-template-columns:minmax(0,1fr);gap:24px}
  a,button,input,textarea{min-height:44px}
  a,button{min-width:44px}
  .footer-col a{min-height:44px}
  .contact-lines a{min-height:44px}
}
"""


def _seal() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" viewBox="0 0 72 72">'
        '<circle cx="36" cy="36" r="33" fill="#7B2D3B"/>'
        '<circle cx="36" cy="36" r="27" fill="none" stroke="#FAF6EF" stroke-width="1.5"/>'
        '<text x="36" y="45" font-family="Georgia,serif" font-size="30" font-style="italic" fill="#FAF6EF" text-anchor="middle">A</text>'
        '</svg>'
    )


def render() -> str:
    body = f"""
<header class="nav" data-purl-section="header">
  <div class="wrap nav-inner">
    <a class="brand" href="#main">{img(_seal(), 'Atelier monogram seal', 32, 32)}Atelier</a>
    <nav class="nav-links" aria-label="Primary navigation"><a href="#work">Work</a><a href="#process">Process</a><a href="#brief">Studio</a></nav>
    <a class="start-link" href="#brief">Start a brief ↗</a>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    <div class="wrap">
      <div class="hero-top"><p class="eyebrow">By correspondence — est. 2019</p><p class="hero-meta">Replies within two working days</p></div>
      <h1>Forms that read like a <em>letter,</em> not a queue.</h1>
      <div class="hero-copy"><p>The Atelier Brief is a small, careful intake for people who want a considered reply. No discovery funnel, no auto-responder. Just a few good questions and a person reading them.</p><a class="begin-link" href="#brief">Begin the brief ↓</a></div>
    </div>
  </section>
  <section class="trust" data-purl-section="trust" aria-label="Trusted by">
    <div class="wrap trust-inner"><p>Trusted by teams at</p><div class="logos"><span>Northwind</span><span>Cobalt</span><span>Atlas</span><span>Mercato</span><span>Loop</span><span>Field Notes</span></div></div>
  </section>
  <section class="brief" id="brief" data-purl-section="brief">
    <div class="wrap brief-grid">
      <div class="brief-intro">
        <p class="eyebrow">Chapter 01 — The brief</p>
        <h2>Tell us what you are making.</h2>
        <p>Share the shape of the project, the timing and the budget you have in mind. If it sounds like a fit, we will write back with a short letter and two or three next steps.</p>
        <hr class="rule">
        <div class="contact-lines">
          <div><strong>Write</strong><a href="mailto:hello@atelier.studio">hello@atelier.studio</a></div>
          <div><strong>Hours</strong><span>Monday to Friday, 9–17 CET</span></div>
          <div><strong>Studio</strong><span>Lisbon &amp; remote worldwide</span></div>
        </div>
        <p class="note">“A good brief is less a form than the first draft of a conversation.”</p>
      </div>
      <form class="form" action="#brief" method="get">
        <div class="field-row">
          <div class="field"><label for="brief-name">Name</label><input id="brief-name" type="text" name="name" placeholder="Maya Chen" autocomplete="name" required></div>
          <div class="field"><label for="brief-email">E-mail</label><input id="brief-email" type="email" name="email" placeholder="maya@studio.com" autocomplete="email" required></div>
        </div>
        <div class="field-row">
          <div class="field"><label for="brief-type">Project type</label><input id="brief-type" type="text" name="type" placeholder="Editorial site, brand refresh…"></div>
          <div class="field"><label for="brief-budget">Budget</label><input id="brief-budget" type="text" name="budget" placeholder="$10k – $20k"></div>
        </div>
        <div class="field"><label for="brief-message">Message</label><textarea id="brief-message" name="message" placeholder="Tell us about the work, the people it serves and when you would like to launch."></textarea></div>
        <div class="form-foot">
          <p class="privacy">By sending this brief you agree to our <a href="#footer">privacy note</a>. We keep every note between us and never add you to a list.</p>
          <button class="submit-button" type="submit"><span>Submit the brief</span><span aria-hidden="true">↗</span></button>
        </div>
      </form>
    </div>
  </section>
  <section class="work" id="work" data-purl-section="work">
    <div class="wrap">
      <div class="work-head"><div><p class="eyebrow">Selected work</p><h2>Letters we have answered</h2></div><p>Three recent projects, each begun with a short note and a long conversation.</p></div>
      <div class="work-grid">
        <article class="work-item"><span class="work-num">01</span><h3>Northwind Journal</h3><p>A quarterly print and web journal for an architecture practice, set like a quiet book with generous margins and one burgundy rule.</p><span class="work-meta">Editorial · 2026</span></article>
        <article class="work-item"><span class="work-num">02</span><h3>Casa Lucía</h3><p>A guesthouse identity and booking site built around handwritten arrival notes, warm paper tones and a slower kind of welcome.</p><span class="work-meta">Hospitality · 2025</span></article>
        <article class="work-item"><span class="work-num">03</span><h3>Field Notes</h3><p>A subscription stationery brand with an intake form that doubles as the first page of its catalogue.</p><span class="work-meta">Commerce · 2025</span></article>
      </div>
    </div>
  </section>
  <section class="process" id="process" data-purl-section="process">
    <div class="wrap">
      <div class="process-head"><p class="eyebrow">Process</p><h2>Three letters, start to finish</h2><p>Every project moves at the pace of a considered correspondence: read, reply, revise.</p></div>
      <div class="process-grid">
        <article class="step"><span class="roman">I.</span><h3>The conversation</h3><p>We read your brief and write back within two working days with questions, a point of view and a clear next step.</p></article>
        <article class="step"><span class="roman">II.</span><h3>The draft</h3><p>A full first direction arrives as a single annotated page: type, palette, layout and the story running through it.</p></article>
        <article class="step"><span class="roman">III.</span><h3>The handover</h3><p>Two rounds of careful edits, then clean files and a short letter explaining how everything fits together.</p></article>
      </div>
    </div>
  </section>
</main>
<footer id="footer" data-purl-section="footer">
  <div class="wrap">
    <div class="footer-grid">
      <div><a class="footer-brand" href="#main">{img(_seal(), 'Atelier monogram seal', 30, 30)}Atelier</a><p>A small studio for editorial websites, written and designed by correspondence.</p></div>
      <div class="footer-col"><h3>Studio</h3><a href="#work">Selected work</a><a href="#process">Process</a><a href="#brief">Start a brief</a></div>
      <div class="footer-col"><h3>Elsewhere</h3><a href="mailto:hello@atelier.studio">hello@atelier.studio</a><a href="#footer">Privacy note</a><a href="#footer">Colophon</a></div>
    </div>
    <div class="footer-bottom"><span>© 2026 Atelier Studio</span><span>Lisbon &amp; remote · Replies by hand</span></div>
  </div>
</footer>
"""
    return document(
        title='The Atelier Brief — Editorial form',
        description='A quiet editorial intake form on cream paper with serif labels, underline fields, a burgundy accent, selected work band and process steps.',
        lang='en',
        css=CSS,
        body=body,
        theme_color=P['cream'],
    )
