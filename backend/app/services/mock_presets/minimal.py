"""Minimal preset — near-white, graphite, sage; restraint as the design."""

from __future__ import annotations

from .content import Copy, copy_for, document

FONTS = (
    '<link href="https://fonts.googleapis.com/css2?'
    'family=Hanken+Grotesk:wght@300;400;500;600&display=swap" rel="stylesheet">'
)

CSS = """
:root {
  --paper: #FAFAF7;
  --ink: #2B2B2B;
  --muted: #77776F;
  --sage: #8A8F7D;
  --sage-deep: #6C7160;
  --line: rgba(43, 43, 43, 0.13);
  --wash: #F0F1EA;
  --font: 'Hanken Grotesk', 'Avenir Next', 'Segoe UI', system-ui, sans-serif;
}
html { scroll-behavior: smooth; }
body {
  background: var(--paper);
  color: var(--ink);
  font-family: var(--font);
  font-weight: 400;
  font-size: 16px;
  line-height: 1.6;
  overflow-x: clip;
  -webkit-font-smoothing: antialiased;
}
a { text-decoration: none; }
ul, ol { margin: 0; padding: 0; list-style: none; }
h1, h2, h3, p { margin: 0; }
.wrap { width: min(100% - 96px, 1240px); margin-inline: auto; }
.skip { background: var(--ink); color: var(--paper); font-family: var(--font); }
a:focus-visible, button:focus-visible {
  outline: 1.5px solid var(--sage-deep);
  outline-offset: 5px;
}
::selection { background: rgba(138, 143, 125, 0.22); }

.masthead { border-bottom: 1px solid var(--line); }
.masthead .wrap {
  min-height: 94px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
}
.brand {
  display: inline-flex;
  align-items: baseline;
  gap: 8px;
  font-size: 18px;
  font-weight: 500;
  letter-spacing: -0.015em;
}
.brand::after {
  content: "";
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--sage);
}
nav ul { display: flex; align-items: center; gap: 38px; }
nav a {
  font-size: 12px;
  font-weight: 400;
  letter-spacing: 0.015em;
  color: var(--muted);
  padding: 6px 0;
  border-bottom: 1px solid transparent;
  transition: color 200ms ease, border-color 200ms ease;
}
nav a:hover { color: var(--ink); border-bottom-color: var(--sage); }

.hero { padding-block: 82px 68px; border-bottom: 1px solid var(--line); }
.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.42fr) minmax(280px, 0.58fr);
  gap: 72px;
  align-items: start;
}
.eyebrow {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--sage-deep);
  margin-bottom: 30px;
}
.eyebrow::before { content: ""; width: 32px; height: 2px; background: var(--sage); }
h1 {
  font-size: clamp(48px, 6vw, 88px);
  font-weight: 300;
  line-height: 1.02;
  letter-spacing: -0.045em;
  max-width: 13ch;
  color: var(--ink);
  overflow-wrap: break-word;
}
h1 em { font-style: normal; color: var(--sage-deep); }
.hero-side {
  padding-top: 6px;
  padding-left: 30px;
  border-left: 1px solid var(--line);
  display: flex;
  flex-direction: column;
  gap: 26px;
}
.side-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line);
}
.side-top span {
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--muted);
  padding-top: 5px;
}
.cup { width: 104px; height: 104px; flex: none; }
.lede {
  font-size: 16px;
  font-weight: 400;
  line-height: 1.7;
  color: #45453F;
  max-width: 34ch;
}
.actions { display: flex; flex-direction: column; align-items: flex-start; gap: 14px; }
.link-strong {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 0.04em;
  padding-bottom: 4px;
  border-bottom: 1px solid var(--ink);
  transition: color 200ms ease, border-color 200ms ease;
}
.link-strong i { font-style: normal; color: var(--sage-deep); transition: transform 200ms ease; }
.link-strong:hover { color: var(--sage-deep); border-color: var(--sage); }
.link-strong:hover i { transform: translateX(3px); }
.link-quiet {
  font-size: 11px;
  color: var(--muted);
  border-bottom: 1px solid var(--line);
  padding-bottom: 3px;
  transition: color 200ms ease, border-color 200ms ease;
}
.link-quiet:hover { color: var(--ink); border-color: var(--sage); }
.ship { font-size: 10px; letter-spacing: 0.02em; color: var(--muted); }
.facts {
  display: flex;
  flex-wrap: wrap;
  gap: 0;
  border-top: 1px solid var(--line);
  padding-top: 16px;
  margin-top: 2px;
}
.facts li {
  font-size: 9px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
  padding-right: 14px;
  margin-right: 14px;
  border-right: 1px solid var(--line);
  line-height: 1.4;
}
.facts li:last-child { border-right: 0; padding-right: 0; margin-right: 0; }

.section { padding-block: 54px 80px; }
.section-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--line);
}
.kicker {
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--sage-deep);
  margin-bottom: 10px;
}
h2 {
  font-size: clamp(27px, 2.6vw, 34px);
  font-weight: 300;
  letter-spacing: -0.025em;
  line-height: 1.2;
}
.section-head .meta {
  font-size: 9px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--muted);
  white-space: nowrap;
}
.lots { margin-top: 0; }
.lot-head {
  display: grid;
  grid-template-columns: 42px minmax(130px, 1.1fr) minmax(200px, 1.5fr) minmax(100px, 0.8fr) 70px;
  gap: 20px;
  padding: 12px 0 9px;
  font-size: 8px;
  font-weight: 500;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: #999990;
}
.lot-head span:last-child { text-align: right; }
.lot {
  display: grid;
  grid-template-columns: 42px minmax(130px, 1.1fr) minmax(200px, 1.5fr) minmax(100px, 0.8fr) 70px;
  gap: 20px;
  align-items: baseline;
  padding: 25px 0;
  border-top: 1px solid var(--line);
  transition: color 200ms ease;
}
.lots li:last-child .lot { border-bottom: 1px solid var(--line); }
.lot-index {
  font-size: 9px;
  letter-spacing: 0.1em;
  color: var(--sage-deep);
}
.lot-name {
  font-size: 22px;
  font-weight: 400;
  line-height: 1.2;
  letter-spacing: -0.02em;
  transition: transform 200ms ease;
}
.lot-name small {
  display: block;
  font-size: 9px;
  font-weight: 400;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  color: var(--muted);
  margin-top: 4px;
}
.lot-notes { font-size: 13px; color: #5A5A53; line-height: 1.5; }
.lot-roast { font-size: 10px; letter-spacing: 0.06em; color: var(--muted); }
.lot-price {
  text-align: right;
  font-size: 14px;
  font-variant-numeric: tabular-nums;
  letter-spacing: 0.01em;
}
.lot:hover .lot-name { color: var(--sage-deep); transform: translateX(3px); }
.lot:hover .lot-price { color: var(--sage-deep); }
.footnote {
  font-size: 10px;
  color: var(--muted);
  margin-top: 18px;
  display: flex;
  justify-content: space-between;
  gap: 20px;
}

.brew { border-top: 1px solid var(--line); padding-block: 58px 66px; }
.brew-grid {
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
  gap: 72px;
  align-items: start;
}
.brew .lede { margin-top: 16px; }
.brew .kicker { margin-bottom: 8px; }
.steps { border-top: 1px solid var(--line); }
.step {
  display: grid;
  grid-template-columns: 30px 1fr;
  gap: 18px;
  padding: 15px 0;
  border-bottom: 1px solid var(--line);
}
.step-no { font-size: 9px; color: var(--sage-deep); letter-spacing: 0.1em; padding-top: 3px; }
.step h3 {
  font-size: 10px;
  font-weight: 500;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 2px;
}
.step p { font-size: 14px; line-height: 1.5; }

.subscribe { background: var(--wash); }
.subscribe .wrap {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(280px, 0.8fr);
  gap: 64px;
  align-items: end;
  padding-block: 56px;
}
.subscribe h2 { font-size: clamp(30px, 3.4vw, 42px); max-width: 18ch; }
.subscribe p { font-size: 13px; line-height: 1.7; color: var(--muted); max-width: 40ch; margin-bottom: 18px; }
.subscribe .link-strong { font-size: 11px; }

.footer { padding-block: 38px 26px; border-top: 1px solid var(--line); }
.footer-top {
  display: grid;
  grid-template-columns: 1.2fr 1fr 0.8fr;
  gap: 40px;
  padding-bottom: 28px;
}
.footer .brand { font-size: 15px; }
.footer-brand p { font-size: 10px; line-height: 1.8; color: var(--muted); margin-top: 10px; }
.footer-col .label {
  font-size: 8px;
  font-weight: 500;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--sage-deep);
  margin-bottom: 8px;
}
.footer-col p:last-child { font-size: 10px; line-height: 1.7; color: var(--muted); max-width: 40ch; }
.legal {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
  font-size: 8px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #9A9A92;
}

@media (max-width: 1000px) {
  .wrap { width: min(100% - 64px, 1240px); }
  .hero-grid { gap: 48px; grid-template-columns: minmax(0, 1.25fr) minmax(260px, 0.75fr); }
  nav ul { gap: 26px; }
  .lot-head, .lot { grid-template-columns: 36px minmax(120px, 1fr) minmax(180px, 1.4fr) minmax(90px, 0.8fr) 60px; gap: 16px; }
  .brew-grid { gap: 48px; }
}

@media (max-width: 820px) {
  .hero { padding-block: 56px 50px; }
  .hero-grid { grid-template-columns: 1fr; gap: 40px; }
  h1 { max-width: 18ch; }
  .hero-side { max-width: 480px; padding-left: 0; border-left: 0; }
  .cup { width: 82px; height: 82px; }
  .facts { max-width: 480px; }
  .lot-head { display: none; }
  .lot {
    grid-template-columns: 32px 1fr auto;
    grid-template-areas:
      "idx name price"
      ". notes notes"
      ". roast roast";
    gap: 4px 14px;
    align-items: start;
    padding: 20px 0;
  }
  .lot-index { grid-area: idx; padding-top: 5px; }
  .lot-name { grid-area: name; }
  .lot-notes { grid-area: notes; margin-top: 3px; }
  .lot-roast { grid-area: roast; margin-top: 2px; }
  .lot-price { grid-area: price; padding-top: 4px; }
  .brew-grid { grid-template-columns: 1fr; gap: 28px; }
  .brew .lede { max-width: 46ch; }
  .subscribe .wrap { grid-template-columns: 1fr; gap: 26px; }
  .footer-top { grid-template-columns: 1fr 1fr; }
}

@media (max-width: 680px) {
  .wrap { width: calc(100% - 40px); }
  .masthead .wrap { min-height: 74px; flex-wrap: wrap; gap: 12px 20px; padding-block: 16px; }
  .brand { font-size: 16px; }
  nav { width: 100%; }
  nav ul { flex-wrap: wrap; gap: 10px 22px; }
  nav a { font-size: 10px; padding: 2px 0; }
  .hero { padding-block: 38px 38px; }
  h1 { font-size: clamp(38px, 11vw, 52px); line-height: 1.08; max-width: none; }
  .eyebrow { font-size: 8px; margin-bottom: 22px; }
  .hero-side { gap: 20px; }
  .facts li { font-size: 8px; padding-right: 10px; margin-right: 10px; }
  .section { padding-block: 36px 52px; }
  .section-head { flex-direction: column; align-items: flex-start; gap: 8px; }
  .section-head .meta { white-space: normal; }
  .lot-name { font-size: 20px; }
  .lot-notes { font-size: 12px; }
  .footnote { flex-direction: column; gap: 4px; }
  .brew { padding-block: 40px 44px; }
  .subscribe .wrap { padding-block: 38px; }
  .footer-top { grid-template-columns: 1fr; gap: 22px; }
  .legal { flex-direction: column; gap: 5px; }
}
"""


def _nav(copy: Copy) -> str:
    anchors = ('#harvest', '#story', '#brew', '#journal')
    items = ''.join(
        f'<li><a href="{anchor}">{label}</a></li>'
        for label, anchor in zip(copy.nav, anchors, strict=True)
    )
    return f'<nav aria-label="{copy.nav_label}"><ul>{items}</ul></nav>'


def _headline(copy: Copy) -> str:
    second = copy.headline_lines[1]
    head, _, tail = second.rpartition(' ')
    if head:
        second = f'{head} <em>{tail}</em>'
    else:
        second = f'<em>{second}</em>'
    return f'{copy.headline_lines[0]}<br> {second}'


def _lots(copy: Copy) -> str:
    rows = ''.join(
        f"""
        <li>
          <a class="lot" href="#" aria-label="{coffee.place} — {coffee.price}">
            <span class="lot-index">{coffee.index}</span>
            <span class="lot-name">{coffee.name}<small>{coffee.country}</small></span>
            <span class="lot-notes">{coffee.notes}</span>
            <span class="lot-roast">{coffee.roast} · {coffee.process}</span>
            <span class="lot-price">{coffee.price}</span>
          </a>
        </li>"""
        for coffee in copy.coffees
    )
    return f"""
      <div class="lot-head" aria-hidden="true">
        <span>№</span><span>{copy.coffee_label}</span><span>{copy.notes_label}</span><span>{copy.roast_label}</span><span>{copy.price_label}</span>
      </div>
      <ul class="lots">{rows}</ul>
    """


def _steps(copy: Copy) -> str:
    return ''.join(
        f"""
        <div class="step">
          <span class="step-no" aria-hidden="true">0{i + 1}</span>
          <div>
            <h3>{label}</h3>
            <p>{text}</p>
          </div>
        </div>"""
        for i, (label, text) in enumerate(copy.brew_steps)
    )


def render(lang: str) -> str:
    copy = copy_for(lang)
    coffee = copy.coffees[0]
    body = f"""
<a class="skip" href="#main">{copy.skip}</a>

<header class="masthead">
  <div class="wrap">
    <a class="brand" href="#main" aria-label="{copy.footer_brand}">Morrow Coffee Roasters</a>
    {_nav(copy)}
  </div>
</header>

<main id="main">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap hero-grid">
      <div>
        <p class="eyebrow">{copy.eyebrow}</p>
        <h1 id="hero-title" aria-label="{copy.headline}">{_headline(copy)}</h1>
      </div>
      <div class="hero-side">
        <div class="side-top">
          <span>{copy.season_label} / {copy.footer_roasted}</span>
          <svg class="cup" viewBox="0 0 64 64" role="img" aria-label="{coffee.place}: {coffee.notes}">
            <title>A line drawing of a coffee cup</title>
            <circle cx="32" cy="32" r="30" fill="none" stroke="#C9CCC0" stroke-width="1"/>
            <path d="M18 28h23v11a8 8 0 0 1-8 8h-7a8 8 0 0 1-8-8V28Z" fill="none" stroke="#6C7160" stroke-width="1.2"/>
            <path d="M41 31h4a5 5 0 0 1 0 10h-4" fill="none" stroke="#6C7160" stroke-width="1.2"/>
            <path d="M24 22c0-3 3-3 3-6M32 22c0-3 3-3 3-6" fill="none" stroke="#8A8F7D" stroke-width="1.1" stroke-linecap="round"/>
          </svg>
        </div>
        <p class="lede">{copy.subhead}</p>
        <div class="actions">
          <a class="link-strong" href="#harvest">{copy.cta_primary} <i aria-hidden="true">→</i></a>
          <a class="link-quiet" href="#subscribe">{copy.cta_secondary}</a>
          <span class="ship">{copy.shipping_note}</span>
        </div>
        <ul class="facts">
          {''.join(f'<li>{item}</li>' for item in copy.hero_meta)}
        </ul>
      </div>
    </div>
  </section>

  <section class="section" id="harvest" aria-labelledby="harvest-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="kicker">01 — {copy.harvest_label}</p>
          <h2 id="harvest-title">{copy.harvest_title}</h2>
        </div>
        <p class="meta">{copy.harvest_kicker}</p>
      </div>
      {_lots(copy)}
      <p class="footnote"><span>{copy.shipping_note}</span><span>{copy.footer_roasted}</span></p>
    </div>
  </section>

  <section class="brew" id="brew" aria-labelledby="brew-title">
    <div class="wrap brew-grid">
      <div>
        <p class="kicker">02 — {copy.brew_label}</p>
        <h2 id="brew-title">{copy.brew_title}</h2>
        <p class="lede">{copy.brew_kicker}</p>
      </div>
      <div class="steps">{_steps(copy)}</div>
    </div>
  </section>

  <section class="subscribe" id="subscribe" aria-labelledby="subscribe-title">
    <div class="wrap">
      <div>
        <p class="kicker">03 — {copy.subscription_label}</p>
        <h2 id="subscribe-title">{copy.subscription_title}</h2>
      </div>
      <div>
        <p>{copy.subscription_body}</p>
        <a class="link-strong" href="#harvest">{copy.subscription_cta} <i aria-hidden="true">→</i></a>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <p class="brand">Morrow Coffee Roasters</p>
        <p>{copy.footer_city}<br> {copy.footer_roasted}</p>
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
      <span>{copy.season_label} · {copy.footer_city}</span>
    </div>
  </div>
</footer>
"""
    return document(
        preset_id='minimal',
        copy=copy,
        css=CSS,
        body=body,
        fonts=FONTS,
        theme_color='#FAFAF7',
    )
