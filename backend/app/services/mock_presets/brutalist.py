"""Brutalist preset — thick borders, offset shadows, loud condensed type."""

from __future__ import annotations

from .content import Copy, copy_for, document

FONTS = (
    '<link href="https://fonts.googleapis.com/css2?'
    'family=Anton&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">'
)

CSS = """
:root {
  --paper: #F5F1E8;
  --ink: #111111;
  --acid: #FFE600;
  --white: #FFFDF6;
  --display: 'Anton', 'Arial Narrow', Impact, sans-serif;
  --mono: 'Space Mono', 'Courier New', monospace;
}
html { scroll-behavior: smooth; }
body {
  background: var(--paper);
  color: var(--ink);
  font-family: var(--mono);
  font-size: 15px;
  line-height: 1.5;
  overflow-x: clip;
}
a { text-decoration: none; }
ul, ol { list-style: none; margin: 0; padding: 0; }
h1, h2, h3, p { margin: 0; }
.wrap { width: min(100% - 80px, 1400px); margin-inline: auto; }
.skip { background: var(--acid); color: var(--ink); font-family: var(--mono); border: 3px solid var(--ink); }
a:focus-visible, button:focus-visible {
  outline: 3px solid var(--ink);
  outline-offset: 3px;
  box-shadow: 0 0 0 6px var(--acid);
}
::selection { background: var(--acid); color: var(--ink); }

.ticker {
  background: var(--ink);
  color: var(--acid);
  border-bottom: 3px solid var(--ink);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  overflow: hidden;
}
.ticker .wrap {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 34px;
  min-height: 34px;
  white-space: nowrap;
}
.ticker b { color: var(--white); font-weight: 400; }
.ticker .dot { color: var(--acid); }

.masthead { border-bottom: 3px solid var(--ink); background: var(--paper); }
.masthead .wrap {
  display: flex;
  align-items: stretch;
  justify-content: space-between;
  gap: 20px;
}
.brand-block {
  background: var(--ink);
  color: var(--acid);
  padding: 12px 20px 10px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-width: 230px;
}
.brand-block strong {
  font-family: var(--display);
  font-size: 38px;
  font-weight: 400;
  line-height: 0.9;
  letter-spacing: 0.02em;
}
.brand-block span {
  font-size: 8px;
  letter-spacing: 0.3em;
  text-transform: uppercase;
  color: var(--paper);
  margin-top: 3px;
}
nav { display: flex; align-items: stretch; }
nav ul { display: flex; align-items: stretch; }
nav li { display: flex; }
nav a {
  display: flex;
  align-items: center;
  padding: 0 18px;
  border-left: 3px solid var(--ink);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  transition: background-color 100ms linear;
}
nav a:hover { background: var(--acid); }
.header-tag {
  display: flex;
  align-items: center;
  border-left: 3px solid var(--ink);
  padding: 0 18px;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  background: var(--acid);
}

.hero { padding-block: 26px 40px; }
.hero-frame {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(320px, 0.75fr);
  border: 3px solid var(--ink);
  box-shadow: 12px 12px 0 var(--ink);
  margin-right: 12px;
  background: var(--paper);
}
.hero-main { padding: 26px 32px 30px; display: flex; flex-direction: column; }
.tagline {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  margin-bottom: 18px;
}
.tagline .highlight { background: var(--acid); border: 2px solid var(--ink); padding: 3px 7px; }
h1 {
  font-family: var(--display);
  font-weight: 400;
  font-size: clamp(54px, 7.1vw, 104px);
  line-height: 0.86;
  letter-spacing: 0.005em;
  text-transform: uppercase;
  overflow-wrap: break-word;
}
h1 .line { display: block; }
h1 .mark {
  display: inline-block;
  background: var(--acid);
  box-shadow: 5px 5px 0 var(--ink);
  padding: 0 8px 2px;
  margin-top: 8px;
}
.hero-main .sub {
  font-size: 13px;
  line-height: 1.65;
  max-width: 54ch;
  margin-top: 22px;
  padding-top: 18px;
  border-top: 3px solid var(--ink);
}
.actions { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 22px; }
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  min-height: 48px;
  padding: 12px 20px;
  border: 3px solid var(--ink);
  background: var(--white);
  color: var(--ink);
  font-family: var(--mono);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  box-shadow: 6px 6px 0 var(--ink);
  transition: transform 90ms linear, box-shadow 90ms linear, background-color 90ms linear;
}
.btn:hover { background: var(--acid); transform: translate(-2px, -2px); box-shadow: 8px 8px 0 var(--ink); }
.btn:active { transform: translate(4px, 4px); box-shadow: 2px 2px 0 var(--ink); }
.btn-primary { background: var(--acid); }
.hero-side {
  border-left: 3px solid var(--ink);
  background: var(--acid);
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.side-art { flex: 1; position: relative; min-height: 290px; overflow: hidden; }
.side-art svg { width: 100%; height: 100%; position: absolute; inset: 0; }
.side-strip {
  border-top: 3px solid var(--ink);
  display: grid;
  grid-template-columns: 1fr 1fr;
}
.side-strip div {
  padding: 10px 12px;
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  line-height: 1.5;
}
.side-strip div + div { border-left: 3px solid var(--ink); background: var(--ink); color: var(--acid); }
.side-strip b { display: block; font-size: 13px; letter-spacing: 0; }

.section { padding-block: 42px 54px; }
.section-head {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 24px;
  align-items: end;
  margin-bottom: 22px;
}
.kicker {
  display: inline-block;
  background: var(--ink);
  color: var(--acid);
  padding: 5px 9px;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  margin-bottom: 12px;
}
h2 {
  font-family: var(--display);
  font-weight: 400;
  font-size: clamp(38px, 4.5vw, 64px);
  line-height: 0.92;
  text-transform: uppercase;
  letter-spacing: 0.01em;
}
.section-head .meta {
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  border: 3px solid var(--ink);
  padding: 7px 10px;
  background: var(--paper);
  text-align: right;
  white-space: nowrap;
}
.lots {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  border: 3px solid var(--ink);
  background: var(--ink);
  gap: 3px;
}
.lots li { display: flex; }
.lot {
  display: flex;
  flex-direction: column;
  width: 100%;
  min-height: 280px;
  background: var(--white);
  color: var(--ink);
  padding: 0;
  transition: background-color 90ms linear;
}
.lot:hover { background: var(--acid); }
.lot-head {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  background: var(--ink);
  color: var(--acid);
  padding: 7px 10px;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}
.lot-body { padding: 16px 16px 14px; display: flex; flex-direction: column; flex: 1; }
.lot h3 {
  font-family: var(--display);
  font-size: clamp(28px, 2.6vw, 38px);
  font-weight: 400;
  line-height: 0.95;
  text-transform: uppercase;
  letter-spacing: 0.02em;
}
.lot .origin {
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  margin-top: 6px;
  padding-bottom: 10px;
  border-bottom: 2px solid var(--ink);
}
.lot .notes {
  font-size: 12px;
  line-height: 1.55;
  margin-top: 12px;
}
.lot .blurb { font-size: 10px; line-height: 1.55; margin-top: 8px; color: #47433B; }
.lot-foot {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 10px;
  margin-top: auto;
  padding: 14px 16px;
  border-top: 3px solid var(--ink);
}
.price {
  font-family: var(--display);
  font-size: 30px;
  line-height: 1;
}
.price small {
  display: block;
  font-family: var(--mono);
  font-size: 7px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  margin-top: 3px;
}
.lot-arrow {
  width: 34px;
  height: 34px;
  border: 3px solid var(--ink);
  background: var(--acid);
  display: grid;
  place-items: center;
  font-size: 16px;
  font-weight: 700;
  transition: background-color 90ms linear, transform 90ms linear;
}
.lot:hover .lot-arrow { background: var(--ink); color: var(--acid); transform: rotate(45deg); }

.band { background: var(--ink); color: var(--paper); border-top: 3px solid var(--ink); border-bottom: 3px solid var(--ink); }
.band .wrap { padding-block: 46px 50px; }
.band .kicker { background: var(--acid); color: var(--ink); }
.band h2 { color: var(--paper); }
.band-head { display: grid; grid-template-columns: 1fr auto; gap: 24px; align-items: end; padding-bottom: 26px; }
.band-head p {
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  border: 3px solid var(--acid);
  color: var(--acid);
  padding: 7px 10px;
  white-space: nowrap;
}
.steps { display: grid; grid-template-columns: repeat(4, 1fr); border: 3px solid var(--paper); }
.step { padding: 16px 14px 18px; border-right: 3px solid var(--paper); background: var(--ink); }
.step:last-child { border-right: 0; }
.step .no {
  display: inline-grid;
  place-items: center;
  width: 26px;
  height: 26px;
  background: var(--acid);
  color: var(--ink);
  font-size: 10px;
  font-weight: 700;
  margin-bottom: 22px;
}
.step h3 {
  font-family: var(--display);
  font-size: 17px;
  font-weight: 400;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--acid);
  margin-bottom: 4px;
}
.step p { font-size: 10px; line-height: 1.6; color: var(--paper); }

.subscribe { background: var(--acid); }
.subscribe .wrap {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(280px, 0.65fr);
  gap: 40px;
  align-items: end;
  padding-block: 46px 52px;
}
.subscribe h2 { font-size: clamp(40px, 5.2vw, 78px); }
.subscribe p {
  font-size: 12px;
  line-height: 1.65;
  margin-bottom: 18px;
  max-width: 42ch;
}
.btn-dark { background: var(--ink); color: var(--acid); border-color: var(--ink); box-shadow: 6px 6px 0 var(--white); width: 100%; }
.btn-dark:hover { background: var(--white); color: var(--ink); box-shadow: 6px 6px 0 var(--ink); }
.subscribe a:focus-visible { outline-color: var(--ink); box-shadow: 0 0 0 6px var(--white); }

.footer { background: var(--ink); color: var(--paper); padding-block: 38px 24px; border-top: 3px solid var(--paper); }
.footer-top {
  display: grid;
  grid-template-columns: 1.2fr 1fr 0.8fr;
  gap: 32px;
  padding-bottom: 26px;
  border-bottom: 3px solid var(--paper);
}
.footer .brand-block { min-width: 0; padding: 0; background: none; color: var(--acid); }
.footer .brand-block strong { font-size: 30px; }
.footer .brand-block span { color: var(--paper); }
.footer-brand p { font-size: 10px; line-height: 1.7; margin-top: 12px; color: #C9C4B8; }
.footer-col .label {
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--acid);
  margin-bottom: 8px;
}
.footer-col p:last-child { font-size: 10px; line-height: 1.7; color: #C9C4B8; }
.legal {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding-top: 14px;
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #8F8A7E;
}

@media (max-width: 1080px) {
  .wrap { width: min(100% - 56px, 1400px); }
  .hero-frame { grid-template-columns: minmax(0, 1.4fr) minmax(280px, 0.7fr); }
  .header-tag { display: none; }
  .lot h3 { font-size: 30px; }
}

@media (max-width: 860px) {
  .hero-frame { grid-template-columns: 1fr; box-shadow: 8px 8px 0 var(--ink); margin-right: 8px; }
  .hero-side { border-left: 0; border-top: 3px solid var(--ink); flex-direction: row; }
  .side-art { min-height: 220px; flex: 1.2; }
  .side-strip { width: 190px; border-top: 0; border-left: 3px solid var(--ink); grid-template-columns: 1fr; }
  .side-strip div + div { border-left: 0; border-top: 3px solid var(--ink); }
  .lots { grid-template-columns: 1fr; }
  .lot { min-height: 0; }
  .lot-body { display: grid; grid-template-columns: 1fr 1fr; gap: 0 18px; }
  .lot h3, .lot .origin { grid-column: 1 / -1; }
  .lot .notes { grid-column: 1; }
  .lot .blurb { grid-column: 2; margin-top: 12px; }
  .steps { grid-template-columns: 1fr 1fr; }
  .step:nth-child(2) { border-right: 0; }
  .step:nth-child(3), .step:nth-child(4) { border-top: 3px solid var(--paper); }
  .subscribe .wrap { grid-template-columns: 1fr; gap: 26px; }
  .footer-top { grid-template-columns: 1fr 1fr; }
}

@media (max-width: 680px) {
  .wrap { width: calc(100% - 36px); }
  .ticker .wrap { min-height: 30px; font-size: 8px; gap: 16px; }
  .ticker .extra { display: none; }
  .masthead .wrap { flex-wrap: wrap; gap: 0; }
  .brand-block { width: 100%; min-width: 0; padding: 10px 12px; flex-direction: row; align-items: baseline; gap: 10px; }
  .brand-block strong { font-size: 30px; }
  .brand-block span { font-size: 7px; letter-spacing: 0.18em; }
  nav { width: 100%; }
  nav ul { width: 100%; }
  nav li { flex: 1; }
  nav a { width: 100%; justify-content: center; padding: 9px 4px; border-left: 0; border-top: 3px solid var(--ink); border-right: 3px solid var(--ink); font-size: 8px; letter-spacing: 0.04em; }
  nav li:last-child a { border-right: 0; }
  .hero { padding-block: 18px 30px; }
  .hero-main { padding: 20px 18px 24px; }
  h1 { font-size: clamp(44px, 13vw, 64px); line-height: 0.9; }
  .tagline { font-size: 8px; gap: 7px; margin-bottom: 14px; }
  .hero-main .sub { font-size: 12px; margin-top: 18px; padding-top: 14px; }
  .actions { flex-direction: column; }
  .btn { width: 100%; }
  .hero-side { flex-direction: column; }
  .side-art { min-height: 210px; }
  .side-strip { width: 100%; border-left: 0; grid-template-columns: 1fr 1fr; }
  .side-strip div + div { border-top: 0; border-left: 3px solid var(--ink); }
  .section { padding-block: 30px 40px; }
  .section-head { grid-template-columns: 1fr; gap: 12px; }
  .section-head .meta { text-align: left; white-space: normal; }
  .lot-body { display: block; }
  .lot .blurb { margin-top: 8px; }
  .band-head { grid-template-columns: 1fr; gap: 12px; }
  .band-head p { white-space: normal; }
  .steps { grid-template-columns: 1fr; }
  .step { border-right: 0; border-top: 3px solid var(--paper); }
  .step:first-child { border-top: 0; }
  .step .no { margin-bottom: 12px; }
  .subscribe .wrap { padding-block: 34px 40px; }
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


def _lots(copy: Copy) -> str:
    return ''.join(
        f"""
        <li>
          <a class="lot" href="#" aria-label="{coffee.place} — {coffee.price}">
            <span class="lot-head"><span>[{coffee.index}]</span><span>{copy.lot_label} {coffee.lot}</span></span>
            <div class="lot-body">
              <h3>{coffee.name}</h3>
              <span class="origin">{coffee.country} · {coffee.process}</span>
              <span class="notes">{coffee.notes}</span>
              <span class="blurb">{coffee.blurb}</span>
            </div>
            <div class="lot-foot">
              <span class="price">{coffee.price}<small>{copy.price_label}</small></span>
              <span class="lot-arrow" aria-hidden="true">↗</span>
            </div>
          </a>
        </li>"""
        for coffee in copy.coffees
    )


def _steps(copy: Copy) -> str:
    return ''.join(
        f"""
        <div class="step">
          <span class="no" aria-hidden="true">0{i + 1}</span>
          <h3>{label}</h3>
          <p>{text}</p>
        </div>"""
        for i, (label, text) in enumerate(copy.brew_steps)
    )


def _bag_art(copy: Copy) -> str:
    coffee = copy.coffees[0]
    return f"""
<svg viewBox="0 0 360 380" role="img" aria-label="{coffee.place} — a bag of Morrow coffee">
  <title>A black coffee bag with an acid-yellow label</title>
  <rect width="360" height="380" fill="#FFE600"/>
  <g stroke="#111111" stroke-width="2">
    <path d="M0 54h360M0 108h360M0 162h360M0 216h360M0 270h360M0 324h360" opacity="0.22"/>
    <path d="M60 0v380M120 0v380M180 0v380M240 0v380M300 0v380" opacity="0.22"/>
  </g>
  <text x="330" y="92" text-anchor="end" font-family="Anton, Impact, sans-serif" font-size="84" fill="none" stroke="#111111" stroke-width="2" opacity="0.5">04</text>
  <g transform="rotate(-4 180 200)">
    <rect x="98" y="82" width="164" height="224" rx="2" fill="#111111"/>
    <path d="M98 82h164l-14 18H112Z" fill="#111111"/>
    <path d="M112 100h136" stroke="#FFE600" stroke-width="2"/>
    <rect x="114" y="138" width="132" height="92" fill="#FFE600"/>
    <text x="180" y="176" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="27" fill="#111111">MORROW</text>
    <text x="180" y="190" text-anchor="middle" font-family="'Space Mono', monospace" font-size="7" letter-spacing="2" fill="#111111">COFFEE ROASTERS</text>
    <path d="M138 204c8-9 18-9 26 0c-8 9-18 9-26 0Z" fill="#111111"/>
    <path d="M176 204c8-9 18-9 26 0c-8 9-18 9-26 0Z" fill="#111111"/>
    <text x="180" y="236" text-anchor="middle" font-family="'Space Mono', monospace" font-size="6.5" letter-spacing="1.6" fill="#111111">{coffee.name.upper()} · {coffee.country.upper()}</text>
    <text x="180" y="248" text-anchor="middle" font-family="'Space Mono', monospace" font-size="6.5" letter-spacing="1.6" fill="#111111">{coffee.roast.upper()} · 250 G</text>
    <path d="M114 270h132" stroke="#F5F1E8" stroke-width="2"/>
    <text x="180" y="288" text-anchor="middle" font-family="'Space Mono', monospace" font-size="7" letter-spacing="1.8" fill="#FFE600">{copy.season_label.upper()}</text>
  </g>
  <g transform="rotate(9 288 286)">
    <rect x="244" y="256" width="88" height="52" fill="#111111"/>
    <text x="288" y="277" text-anchor="middle" font-family="'Space Mono', monospace" font-size="8" font-weight="700" letter-spacing="1.2" fill="#FFE600">{copy.harvest_label.upper()}</text>
    <text x="288" y="291" text-anchor="middle" font-family="'Space Mono', monospace" font-size="8" font-weight="700" letter-spacing="1.2" fill="#FFE600">04</text>
  </g>
  <g fill="#111111">
    <ellipse cx="58" cy="316" rx="9" ry="13" transform="rotate(-28 58 316)"/>
    <ellipse cx="82" cy="338" rx="8" ry="11" transform="rotate(16 82 338)"/>
    <ellipse cx="46" cy="350" rx="7" ry="10" transform="rotate(-8 46 350)"/>
  </g>
</svg>"""


def render(lang: str) -> str:
    copy = copy_for(lang)
    body = f"""
<a class="skip" href="#main">{copy.skip}</a>

<div class="ticker">
  <div class="wrap">
    <span>{copy.footer_brand}</span><span class="dot" aria-hidden="true">✳</span>
    <b>{copy.harvest_kicker}</b><span class="dot extra" aria-hidden="true">✳</span>
    <span class="extra">{copy.footer_roasted}</span><span class="dot extra" aria-hidden="true">✳</span>
    <span class="extra">{copy.shipping_note}</span>
  </div>
</div>

<header class="masthead">
  <div class="wrap">
    <a class="brand-block" href="#main" aria-label="{copy.footer_brand}">
      <strong>MORROW</strong><span>Coffee Roasters</span>
    </a>
    {_nav(copy)}
    <span class="header-tag">{copy.season_label}</span>
  </div>
</header>

<main id="main">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap">
      <div class="hero-frame">
        <div class="hero-main">
          <p class="tagline"><span class="highlight">{copy.eyebrow}</span><span>PDX · 45.5°N</span></p>
          <h1 id="hero-title" aria-label="{copy.headline}"><span class="line">{copy.headline_lines[0]}</span> <span class="line"><span class="mark">{copy.headline_lines[1]}</span></span></h1>
          <p class="sub">{copy.subhead}</p>
          <div class="actions">
            <a class="btn btn-primary" href="#harvest">{copy.cta_primary} <span aria-hidden="true">→</span></a>
            <a class="btn" href="#subscribe">{copy.cta_secondary} <span aria-hidden="true">→</span></a>
          </div>
        </div>
        <aside class="hero-side" aria-label="{copy.harvest_title}">
          <div class="side-art">{_bag_art(copy)}</div>
          <div class="side-strip">
            <div><b>{copy.footer_roasted}</b>{copy.footer_city}</div>
            <div><b>{copy.shipping_note}</b>{copy.hero_meta[0]}</div>
          </div>
        </aside>
      </div>
    </div>
  </section>

  <section class="section" id="harvest" aria-labelledby="harvest-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="kicker">[01] {copy.harvest_label}</p>
          <h2 id="harvest-title">{copy.harvest_title}</h2>
        </div>
        <p class="meta">{copy.harvest_kicker}</p>
      </div>
      <ul class="lots">{_lots(copy)}</ul>
    </div>
  </section>

  <section class="band" id="brew" aria-labelledby="brew-title">
    <div class="wrap">
      <div class="band-head">
        <div>
          <p class="kicker">[02] {copy.brew_label}</p>
          <h2 id="brew-title">{copy.brew_title}</h2>
        </div>
        <p>{copy.brew_kicker}</p>
      </div>
      <div class="steps">{_steps(copy)}</div>
    </div>
  </section>

  <section class="subscribe" id="subscribe" aria-labelledby="subscribe-title">
    <div class="wrap">
      <div>
        <p class="kicker">[03] {copy.subscription_label}</p>
        <h2 id="subscribe-title">{copy.subscription_title}</h2>
      </div>
      <div>
        <p>{copy.subscription_body}</p>
        <a class="btn btn-dark" href="#harvest">{copy.subscription_cta} <span aria-hidden="true">→</span></a>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <p class="brand-block"><strong>MORROW</strong><span>{copy.footer_brand}</span></p>
        <p>{copy.footer_city} · {copy.footer_roasted}</p>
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
      <span>{copy.season_label} / {copy.footer_city}</span>
    </div>
  </div>
</footer>
"""
    return document(
        preset_id='brutalist',
        copy=copy,
        css=CSS,
        body=body,
        fonts=FONTS,
        theme_color='#F5F1E8',
    )
