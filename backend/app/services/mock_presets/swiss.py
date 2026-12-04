"""Swiss preset — strict grid, grotesque type, one signal red."""

from __future__ import annotations

from .content import Copy, copy_for, document

FONTS = (
    '<link href="https://fonts.googleapis.com/css2?'
    'family=Archivo:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">'
)

CSS = """
:root {
  --bg: #F2F0EB;
  --bg-deep: #E9E6DE;
  --ink: #111111;
  --red: #E03C31;
  --hair: rgba(17, 17, 17, 0.28);
  --font: 'Archivo', 'Helvetica Neue', Helvetica, Arial, sans-serif;
}
html { scroll-behavior: smooth; }
body {
  background: var(--bg);
  color: var(--ink);
  font-family: var(--font);
  font-size: 16px;
  line-height: 1.5;
  overflow-x: clip;
  font-feature-settings: "kern" 1;
}
a { text-decoration: none; }
ul, ol { list-style: none; margin: 0; padding: 0; }
h1, h2, h3, p { margin: 0; }
button { cursor: pointer; }
.wrap { width: min(100% - 96px, 1440px); margin-inline: auto; }
.skip { font-family: var(--font); }
a:focus-visible, button:focus-visible {
  outline: 2px solid var(--red);
  outline-offset: 4px;
}
::selection { background: rgba(224, 60, 49, 0.18); }

.topline {
  border-bottom: 1px solid var(--ink);
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}
.topline .wrap {
  display: flex;
  justify-content: space-between;
  align-items: center;
  min-height: 34px;
  gap: 24px;
}
.topline span:last-child { color: var(--red); }

.masthead {
  border-bottom: 1px solid var(--ink);
}
.masthead .wrap {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
  min-height: 92px;
}
.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 25px;
  font-weight: 800;
  letter-spacing: 0.22em;
  line-height: 1;
}
.brand-dot {
  width: 9px;
  height: 9px;
  background: var(--red);
  margin-top: 2px;
}
nav ul { display: flex; align-items: center; gap: 34px; }
nav a {
  display: inline-flex;
  gap: 7px;
  align-items: baseline;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  padding: 8px 0;
  border-bottom: 1px solid transparent;
  transition: color 160ms ease, border-color 160ms ease;
}
nav a i {
  font-style: normal;
  font-size: 8px;
  font-weight: 500;
  color: var(--red);
  letter-spacing: 0.04em;
}
nav a:hover { color: var(--red); border-bottom-color: var(--red); }

.hero { border-bottom: 1px solid var(--ink); }
.hero .wrap {
  display: grid;
  grid-template-columns: minmax(0, 2.15fr) minmax(300px, 1fr);
  gap: 0;
  padding-block: 52px 58px;
}
.hero-copy { padding-right: 48px; }
.eyebrow {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.22em;
  text-transform: uppercase;
  margin-bottom: 30px;
}
.eyebrow::before {
  content: "";
  width: 8px;
  height: 8px;
  background: var(--red);
  flex: none;
}
h1 {
  font-size: clamp(44px, 8.1vw, 118px);
  font-weight: 700;
  line-height: 0.88;
  letter-spacing: -0.055em;
  text-wrap: balance;
  overflow-wrap: break-word;
}
h1 .line { display: block; }
h1 .line:last-child { text-indent: 0.04em; }
.hero-aside {
  border-left: 1px solid var(--ink);
  padding-left: 40px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  justify-content: space-between;
  gap: 22px;
}
.mark { width: 104px; height: 104px; flex: none; }
.lede {
  font-size: 18px;
  line-height: 1.42;
  letter-spacing: -0.012em;
  max-width: 34ch;
}
.actions { display: flex; flex-wrap: wrap; gap: 10px; width: 100%; }
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  min-height: 46px;
  padding: 12px 20px;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  border: 1px solid var(--ink);
  border-radius: 0;
  transition: color 160ms ease, background-color 160ms ease;
}
.btn .arrow { font-size: 13px; line-height: 1; }
.btn-primary { background: var(--ink); color: var(--bg); }
.btn-primary:hover { background: var(--red); border-color: var(--red); color: #fff; }
.btn-secondary { background: transparent; color: var(--ink); }
.btn-secondary:hover { background: var(--ink); color: var(--bg); }
.ship {
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: rgba(17, 17, 17, 0.65);
}
.ship::after { content: " →"; color: var(--red); }
.facts { width: 100%; border-top: 1px solid var(--ink); margin-top: auto; }
.facts li {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 9px 0;
  border-bottom: 1px solid var(--hair);
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}
.facts li:last-child { border-bottom: 0; }
.facts b { font-weight: 600; color: var(--red); }

.section { padding-block: 52px 72px; }
.section-head {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: end;
  gap: 24px;
  margin-bottom: 34px;
}
.kicker {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: rgba(17, 17, 17, 0.7);
}
.kicker b { color: var(--red); font-weight: 700; }
h2 {
  font-size: clamp(32px, 3.6vw, 52px);
  font-weight: 700;
  line-height: 0.98;
  letter-spacing: -0.04em;
  margin-top: 10px;
}
.section-head .meta {
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  text-align: right;
  padding-bottom: 4px;
}
.harvest-table { border-bottom: 1px solid var(--ink); }
.harvest-head {
  display: grid;
  grid-template-columns: 60px minmax(150px, 1.05fr) minmax(220px, 1.5fr) minmax(110px, 0.8fr) 70px;
  gap: 24px;
  padding: 0 12px 10px;
  border-top: 1px solid var(--ink);
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: rgba(17, 17, 17, 0.55);
  padding-top: 10px;
}
.harvest-head span:last-child { text-align: right; }
.lots { border-top: 1px solid var(--ink); }
.lot {
  display: grid;
  grid-template-columns: 60px minmax(150px, 1.05fr) minmax(220px, 1.5fr) minmax(110px, 0.8fr) 70px;
  gap: 24px;
  align-items: center;
  padding: 22px 12px;
  border-bottom: 1px solid var(--hair);
  transition: background-color 180ms ease;
}
.lots li:last-child .lot { border-bottom: 1px solid var(--ink); }
.lot:hover { background: var(--bg-deep); }
.lot-index {
  font-size: 10px;
  font-weight: 600;
  color: var(--red);
  letter-spacing: 0.1em;
}
.lot-name { display: flex; flex-direction: column; gap: 3px; min-width: 0; }
.lot-name strong {
  font-size: clamp(21px, 2vw, 27px);
  font-weight: 700;
  letter-spacing: -0.035em;
  line-height: 1.1;
}
.lot-name span {
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: rgba(17, 17, 17, 0.58);
}
.lot-notes { font-size: 13.5px; letter-spacing: -0.005em; }
.lot-roast {
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  color: rgba(17, 17, 17, 0.7);
}
.lot-price {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
}
.lot-price i { font-style: normal; font-size: 11px; color: var(--red); }

.band { background: var(--ink); color: var(--bg); }
.band .wrap { padding-block: 58px 66px; }
.band .kicker { color: rgba(242, 240, 235, 0.6); }
.band h2 { color: var(--bg); }
.band-intro {
  max-width: 30ch;
  margin-top: 14px;
  font-size: 13px;
  line-height: 1.55;
  color: rgba(242, 240, 235, 0.68);
}
.brew-top {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: end;
  gap: 24px;
  padding-bottom: 30px;
}
.brew-top p {
  font-size: 9px;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  text-align: right;
  color: rgba(242, 240, 235, 0.55);
  padding-bottom: 5px;
}
.steps {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  border-top: 1px solid rgba(242, 240, 235, 0.3);
}
.step {
  padding: 22px 24px 10px 0;
  border-right: 1px solid rgba(242, 240, 235, 0.18);
}
.step:last-child { border-right: 0; padding-right: 0; }
.step + .step { padding-left: 24px; }
.step-no {
  display: block;
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.16em;
  color: var(--red);
  margin-bottom: 34px;
}
.step h3 {
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  margin-bottom: 8px;
}
.step p { font-size: 14px; line-height: 1.45; color: rgba(242, 240, 235, 0.82); max-width: 24ch; }

.subscribe { background: var(--red); color: #fff; }
.subscribe .wrap {
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(280px, 0.75fr);
  gap: 56px;
  align-items: end;
  padding-block: 58px;
}
.subscribe h2 {
  color: #fff;
  font-size: clamp(34px, 4.2vw, 60px);
  margin-top: 14px;
}
.subscribe .kicker { color: rgba(255, 255, 255, 0.75); }
.subscribe .kicker b { color: #fff; }
.sub-copy p {
  font-size: 16px;
  line-height: 1.45;
  color: rgba(255, 255, 255, 0.9);
  max-width: 30ch;
  margin-bottom: 20px;
}
.btn-invert {
  background: #fff;
  border-color: #fff;
  color: var(--ink);
  width: 100%;
}
.btn-invert:hover { background: var(--ink); border-color: var(--ink); color: #fff; }
.subscribe a:focus-visible { outline-color: #fff; }

.footer { padding-block: 42px 30px; }
.footer-grid {
  display: grid;
  grid-template-columns: 1.15fr 1fr 0.8fr;
  gap: 40px;
  padding-bottom: 34px;
  border-bottom: 1px solid var(--ink);
}
.footer .brand { font-size: 20px; }
.footer-brand p {
  margin-top: 12px;
  font-size: 11px;
  letter-spacing: 0.02em;
  color: rgba(17, 17, 17, 0.72);
  line-height: 1.6;
}
.footer-col .label {
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--red);
  margin-bottom: 10px;
}
.footer-col p:last-child {
  font-size: 12px;
  line-height: 1.6;
  color: rgba(17, 17, 17, 0.72);
  max-width: 40ch;
}
.legal {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  padding-top: 16px;
  font-size: 8px;
  font-weight: 500;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: rgba(17, 17, 17, 0.5);
}

@media (max-width: 1080px) {
  .hero .wrap { grid-template-columns: minmax(0, 1.7fr) minmax(280px, 1fr); }
  nav ul { gap: 22px; }
  .wrap { width: min(100% - 64px, 1440px); }
}

@media (max-width: 860px) {
  .hero .wrap {
    grid-template-columns: 1fr;
    padding-block: 40px 46px;
  }
  .hero-copy { padding-right: 0; }
  .hero-aside {
    border-left: 0;
    border-top: 1px solid var(--ink);
    padding: 26px 0 0;
    margin-top: 34px;
    display: grid;
    grid-template-columns: auto 1fr;
    align-items: start;
    gap: 22px 28px;
  }
  .mark { width: 76px; height: 76px; }
  .hero-aside .lede { align-self: center; }
  .hero-aside .actions, .hero-aside .ship, .hero-aside .facts { grid-column: 1 / -1; }
  .hero-aside .facts { margin-top: 0; }
  .facts { display: grid; grid-template-columns: repeat(3, 1fr); border-top: 1px solid var(--ink); }
  .facts li { flex-direction: column; gap: 2px; border-bottom: 0; border-right: 1px solid var(--hair); padding-right: 12px; }
  .facts li:last-child { border-right: 0; }
  .facts li b { display: none; }
  .steps { grid-template-columns: repeat(2, 1fr); }
  .step:nth-child(2) { border-right: 0; }
  .step:nth-child(3), .step:nth-child(4) { border-top: 1px solid rgba(242, 240, 235, 0.18); }
  .step:nth-child(3) { padding-left: 0; }
  .subscribe .wrap { grid-template-columns: 1fr; gap: 28px; }
}

@media (max-width: 720px) {
  .wrap { width: calc(100% - 40px); }
  .topline .wrap { min-height: 30px; font-size: 8px; }
  .topline span:last-child { display: none; }
  .masthead .wrap { min-height: 0; padding-block: 20px; flex-wrap: wrap; gap: 14px 24px; }
  .brand { font-size: 21px; letter-spacing: 0.2em; }
  nav { width: 100%; }
  nav ul { gap: 20px; flex-wrap: wrap; }
  nav a { font-size: 9px; padding: 2px 0; }
  h1 { font-size: clamp(42px, 12.4vw, 68px); line-height: 0.92; }
  .hero-aside { grid-template-columns: 1fr; }
  .mark { width: 64px; height: 64px; }
  .hero-aside .lede { font-size: 16px; }
  .hero-aside .actions { flex-direction: column; align-items: stretch; }
  .btn { width: 100%; }
  .section { padding-block: 38px 50px; }
  .section-head { grid-template-columns: 1fr; align-items: start; gap: 12px; }
  .section-head .meta { text-align: left; }
  .harvest-head { display: none; }
  .lots { border-top: 1px solid var(--ink); }
  .lot {
    grid-template-columns: 34px 1fr auto;
    grid-template-areas:
      "idx name price"
      ". notes notes"
      ". roast roast";
    gap: 5px 12px;
    padding: 18px 4px;
    align-items: start;
  }
  .lot-index { grid-area: idx; padding-top: 5px; }
  .lot-name { grid-area: name; }
  .lot-name strong { font-size: 23px; }
  .lot-notes { grid-area: notes; font-size: 12.5px; margin-top: 5px; }
  .lot-roast { grid-area: roast; margin-top: 3px; }
  .lot-price { grid-area: price; font-size: 16px; }
  .band .wrap { padding-block: 40px 44px; }
  .brew-top { grid-template-columns: 1fr; gap: 10px; }
  .brew-top p { text-align: left; }
  .steps { grid-template-columns: 1fr; }
  .step, .step + .step { padding: 18px 0; border-right: 0; border-top: 1px solid rgba(242, 240, 235, 0.18); }
  .step:first-child { border-top: 0; }
  .step-no { margin-bottom: 12px; }
  .step p { max-width: none; }
  .subscribe .wrap { padding-block: 40px; }
  .footer-grid { grid-template-columns: 1fr; gap: 26px; }
  .legal { flex-direction: column; gap: 6px; }
}
"""


def _nav(copy: Copy) -> str:
    anchors = ('#harvest', '#story', '#brew', '#journal')
    items = ''.join(
        f'<li><a href="{anchor}"><i aria-hidden="true">0{i + 1}</i>{label}</a></li>'
        for i, (label, anchor) in enumerate(zip(copy.nav, anchors, strict=True))
    )
    return f'<nav aria-label="{copy.nav_label}"><ul>{items}</ul></nav>'


def _facts(copy: Copy) -> str:
    return ''.join(
        f'<li><span>{item}</span><b aria-hidden="true">+</b></li>' for item in copy.hero_meta
    )


def _lots(copy: Copy) -> str:
    rows = []
    for coffee in copy.coffees:
        rows.append(
            f"""
        <li>
          <a class="lot" href="#" aria-label="{coffee.place} — {coffee.price}">
            <span class="lot-index">{coffee.index}</span>
            <span class="lot-name"><strong>{coffee.name}</strong><span>{coffee.country}</span></span>
            <span class="lot-notes">{coffee.notes}</span>
            <span class="lot-roast">{coffee.roast}</span>
            <span class="lot-price">{coffee.price}<i aria-hidden="true">↗</i></span>
          </a>
        </li>"""
        )
    return ''.join(rows)


def _steps(copy: Copy) -> str:
    return ''.join(
        f"""
        <div class="step">
          <span class="step-no">0{i + 1}</span>
          <h3>{label}</h3>
          <p>{text}</p>
        </div>"""
        for i, (label, text) in enumerate(copy.brew_steps)
    )


def render(lang: str) -> str:
    copy = copy_for(lang)
    body = f"""
<a class="skip" href="#main">{copy.skip}</a>

<div class="topline">
  <div class="wrap">
    <span>{copy.footer_city} · 45.5° N</span>
    <span>{copy.footer_roasted} · {copy.season_label}</span>
  </div>
</div>

<header class="masthead">
  <div class="wrap">
    <a class="brand" href="#main" aria-label="{copy.footer_brand}">
      MORROW<span class="brand-dot" aria-hidden="true"></span>
    </a>
    {_nav(copy)}
  </div>
</header>

<main id="main">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap">
      <div class="hero-copy">
        <p class="eyebrow">{copy.eyebrow}</p>
        <h1 id="hero-title" aria-label="{copy.headline}"><span class="line">{copy.headline_lines[0]}</span> <span class="line">{copy.headline_lines[1]}</span></h1>
      </div>
      <div class="hero-aside">
        <svg class="mark" viewBox="0 0 100 100" role="img" aria-label="Morrow cup mark">
          <title>A cup of coffee in a red circle</title>
          <circle cx="50" cy="50" r="49" fill="#E03C31"/>
          <path d="M28 40h40v22a13 13 0 0 1-13 13H41a13 13 0 0 1-13-13V40Z" fill="none" stroke="#F2F0EB" stroke-width="4"/>
          <path d="M68 46h4a8 8 0 0 1 0 16h-4" fill="none" stroke="#F2F0EB" stroke-width="4"/>
          <path d="M39 28c0-4 4-4 4-8M51 28c0-4 4-4 4-8M63 28c0-4 4-4 4-8" stroke="#F2F0EB" stroke-width="3"/>
        </svg>
        <p class="lede">{copy.subhead}</p>
        <div class="actions">
          <a class="btn btn-primary" href="#harvest">{copy.cta_primary}<span class="arrow" aria-hidden="true">→</span></a>
          <a class="btn btn-secondary" href="#subscribe">{copy.cta_secondary}<span class="arrow" aria-hidden="true">→</span></a>
        </div>
        <p class="ship">{copy.shipping_note}</p>
        <ul class="facts">{_facts(copy)}</ul>
      </div>
    </div>
  </section>

  <section class="section" id="harvest" aria-labelledby="harvest-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="kicker"><b>01</b> {copy.harvest_label}</p>
          <h2 id="harvest-title">{copy.harvest_title}</h2>
        </div>
        <p class="meta">{copy.harvest_kicker}</p>
      </div>
      <div class="harvest-table">
        <div class="harvest-head" aria-hidden="true">
          <span>No.</span><span>{copy.coffee_label}</span><span>{copy.notes_label}</span><span>{copy.roast_label}</span><span>{copy.price_label}</span>
        </div>
        <ul class="lots">{_lots(copy)}</ul>
      </div>
    </div>
  </section>

  <section class="band" id="brew" aria-labelledby="brew-title">
    <div class="wrap">
      <div class="brew-top">
        <div>
          <p class="kicker"><b>02</b> {copy.brew_kicker}</p>
          <h2 id="brew-title">{copy.brew_title}</h2>
          <p class="band-intro">{copy.brew_intro}</p>
        </div>
        <p>{copy.season_label} · {copy.footer_city}</p>
      </div>
      <div class="steps">{_steps(copy)}</div>
    </div>
  </section>

  <section class="subscribe" id="subscribe" aria-labelledby="subscribe-title">
    <div class="wrap">
      <div>
        <p class="kicker"><b>03</b> {copy.subscription_label}</p>
        <h2 id="subscribe-title">{copy.subscription_title}</h2>
      </div>
      <div class="sub-copy">
        <p>{copy.subscription_body}</p>
        <a class="btn btn-invert" href="#harvest">{copy.subscription_cta}<span class="arrow" aria-hidden="true">→</span></a>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="#main" aria-label="{copy.footer_brand}">MORROW<span class="brand-dot" aria-hidden="true"></span></a>
        <p>{copy.footer_brand} · {copy.footer_city}<br>{copy.footer_roasted}</p>
      </div>
      <div class="footer-col" id="story">
        <p class="label">{copy.nav[1]}</p>
        <p>{copy.intro_note}</p>
      </div>
      <div class="footer-col" id="journal">
        <p class="label">{copy.nav[3]}</p>
        <p>{copy.journal_note}</p>
      </div>
    </div>
    <div class="legal">
      <span>© 2026 {copy.footer_brand}</span>
      <span>{copy.footer_city} · 45.5° N / 122.6° W</span>
    </div>
  </div>
</footer>
"""
    return document(
        preset_id='swiss',
        copy=copy,
        css=CSS,
        body=body,
        fonts=FONTS,
        theme_color='#F2F0EB',
    )
