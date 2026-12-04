"""Editorial preset — warm paper, Bodoni display, magazine pacing."""

from __future__ import annotations

from .content import Copy, copy_for, document

FONTS = (
    '<link href="https://fonts.googleapis.com/css2?'
    'family=Bodoni+Moda:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400;1,500'
    '&family=Karla:wght@400;500;600;700'
    '&family=Newsreader:ital,opsz,wght@0,6..72,300..600;1,6..72,300..500'
    '&display=swap" rel="stylesheet">'
)

CSS = """
:root {
  --paper: #F6F1E7;
  --paper-deep: #EFE7D8;
  --ink: #1A1712;
  --oxblood: #7A2E2E;
  --rule: rgba(26, 23, 18, 0.24);
  --muted: #6B6154;
  --serif: 'Bodoni Moda', 'Didot', 'Times New Roman', serif;
  --text: 'Newsreader', Georgia, 'Times New Roman', serif;
  --sans: 'Karla', 'Helvetica Neue', Arial, sans-serif;
}
html { scroll-behavior: smooth; }
body {
  background: var(--paper);
  color: var(--ink);
  font-family: var(--text);
  font-size: 17px;
  line-height: 1.55;
  overflow-x: clip;
}
a { text-decoration: none; }
ul, ol { margin: 0; padding: 0; list-style: none; }
h1, h2, h3, p, figure { margin: 0; }
.wrap { width: min(100% - 96px, 1320px); margin-inline: auto; }
.skip { background: var(--ink); color: var(--paper); font-family: var(--sans); }
a:focus-visible, button:focus-visible {
  outline: 2px solid var(--oxblood);
  outline-offset: 4px;
}
::selection { background: rgba(122, 46, 46, 0.18); }

.topline {
  border-bottom: 1px solid var(--rule);
  font-family: var(--sans);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--muted);
}
.topline .wrap {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  align-items: center;
  min-height: 36px;
}
.topline span:nth-child(2) { text-align: center; }

.masthead { padding-block: 24px 0; }
.brand-row {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 24px;
}
.brand-row::before, .brand-row::after {
  content: "";
  height: 1px;
  background: var(--ink);
}
.brand {
  font-family: var(--serif);
  font-size: clamp(28px, 3.4vw, 42px);
  font-weight: 500;
  letter-spacing: 0.18em;
  line-height: 1;
  text-transform: uppercase;
  white-space: nowrap;
}
.brand small {
  display: block;
  font-family: var(--sans);
  font-size: 7px;
  font-weight: 600;
  letter-spacing: 0.42em;
  text-transform: uppercase;
  text-align: center;
  margin-top: 8px;
  color: var(--muted);
}
.navrow {
  margin-top: 22px;
  border-top: 1px solid var(--ink);
  border-bottom: 1px solid var(--ink);
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 42px;
  min-height: 42px;
}
.navrow nav ul { display: flex; align-items: center; gap: 42px; }
.navrow a {
  font-family: var(--sans);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.22em;
  text-transform: uppercase;
  padding: 4px 0;
  border-bottom: 1px solid transparent;
}
.navrow a:hover { color: var(--oxblood); border-bottom-color: var(--oxblood); }
.navrow .folio {
  font-family: var(--sans);
  font-size: 9px;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--muted);
}

.hero { padding-block: 40px 54px; border-bottom: 1px solid var(--ink); }
.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.32fr) minmax(320px, 0.68fr);
  gap: 56px;
  align-items: start;
}
.eyebrow {
  display: flex;
  align-items: center;
  gap: 14px;
  font-family: var(--sans);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.24em;
  text-transform: uppercase;
  color: var(--oxblood);
  margin-bottom: 18px;
}
.eyebrow::after { content: ""; flex: 1; height: 1px; background: var(--rule); }
h1 {
  font-family: var(--serif);
  font-size: clamp(46px, 7.2vw, 104px);
  font-weight: 400;
  line-height: 0.96;
  letter-spacing: -0.028em;
  margin-bottom: 26px;
  overflow-wrap: break-word;
}
h1 em {
  font-style: italic;
  color: var(--oxblood);
  letter-spacing: -0.02em;
}
.intro {
  columns: 2;
  column-gap: 30px;
  column-rule: 1px solid var(--rule);
  font-size: 15px;
  line-height: 1.6;
  max-width: 760px;
  color: #2D2821;
}
.intro p { break-inside: avoid; margin-bottom: 10px; }
.intro p:first-child { margin-top: 2px; }
.intro p:first-child::first-letter {
  float: left;
  font-family: var(--serif);
  font-size: 62px;
  line-height: 0.78;
  padding: 7px 9px 0 0;
  color: var(--oxblood);
  font-weight: 500;
}
.intro p:last-child { color: var(--muted); font-style: italic; }
.actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 14px 28px;
  margin-top: 26px;
}
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: var(--ink);
  color: var(--paper);
  font-family: var(--sans);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  padding: 15px 24px;
  border: 1px solid var(--ink);
  transition: background-color 160ms ease, color 160ms ease;
}
.btn:hover { background: var(--oxblood); border-color: var(--oxblood); }
.link-quiet {
  font-family: var(--sans);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  border-bottom: 1px solid var(--ink);
  padding-bottom: 4px;
}
.link-quiet:hover { color: var(--oxblood); border-bottom-color: var(--oxblood); }
.ship {
  font-family: var(--sans);
  font-size: 9px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--muted);
}

figure.cover { padding-top: 6px; }
.cover-frame {
  border: 1px solid var(--ink);
  background: var(--paper-deep);
  padding: 14px;
  position: relative;
}
.cover-frame::after {
  content: "";
  position: absolute;
  inset: 7px;
  border: 1px solid rgba(26, 23, 18, 0.14);
  pointer-events: none;
}
.cover-frame svg { width: 100%; height: auto; background: #F1E8D8; }
figcaption {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  border-bottom: 1px solid var(--rule);
  padding: 9px 2px 8px;
  font-family: var(--sans);
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--muted);
}
figcaption b { color: var(--oxblood); font-weight: 600; }
.cover-note {
  font-family: var(--sans);
  font-size: 8px;
  line-height: 1.7;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
  margin-top: 12px;
}
.cover-note strong { color: var(--ink); font-weight: 600; }

.harvest { padding-block: 40px 58px; border-bottom: 1px solid var(--ink); }
.section-head {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: end;
  gap: 24px;
  padding-bottom: 20px;
  border-bottom: 3px double var(--ink);
  margin-bottom: 0;
}
.kicker {
  font-family: var(--sans);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.22em;
  text-transform: uppercase;
  color: var(--oxblood);
  margin-bottom: 12px;
}
h2 {
  font-family: var(--serif);
  font-size: clamp(34px, 4vw, 54px);
  font-weight: 400;
  line-height: 1;
  letter-spacing: -0.025em;
}
.section-head .meta {
  font-family: var(--sans);
  font-size: 8px;
  line-height: 1.7;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  text-align: right;
  color: var(--muted);
  padding-bottom: 4px;
}
.lots { display: grid; grid-template-columns: repeat(3, 1fr); }
.lot {
  padding: 26px 26px 26px 0;
  border-right: 1px solid var(--rule);
  display: flex;
  flex-direction: column;
  min-height: 290px;
}
.lot + .lot { padding-left: 26px; }
.lot:last-child { border-right: 0; padding-right: 0; }
.lot-top {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  font-family: var(--sans);
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 18px;
}
.lot-top b { color: var(--oxblood); }
.lot h3 {
  font-family: var(--serif);
  font-size: 31px;
  font-weight: 500;
  line-height: 1.05;
  letter-spacing: -0.02em;
}
.lot .country {
  font-family: var(--sans);
  font-size: 9px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--muted);
  margin-top: 7px;
}
.lot .notes {
  font-family: var(--text);
  font-style: italic;
  font-size: 16px;
  line-height: 1.45;
  margin-top: 16px;
  max-width: 28ch;
}
.lot .blurb {
  font-size: 13px;
  line-height: 1.55;
  color: var(--muted);
  margin-top: 10px;
  max-width: 32ch;
}
.lot-bottom {
  margin-top: auto;
  padding-top: 20px;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  border-top: 1px solid var(--rule);
}
.lot-spec {
  font-family: var(--sans);
  font-size: 8px;
  line-height: 1.8;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
}
.lot-price {
  font-family: var(--serif);
  font-size: 24px;
  letter-spacing: -0.02em;
  white-space: nowrap;
}
.lot-price span {
  display: block;
  font-family: var(--sans);
  font-size: 7px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--oxblood);
  text-align: right;
  margin-top: 2px;
}

.brew { padding-block: 56px 60px; background: var(--paper-deep); border-bottom: 1px solid var(--ink); }
.brew-grid {
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
  gap: 64px;
  align-items: start;
}
.brew h2 { font-size: clamp(36px, 4.4vw, 58px); margin-top: 4px; }
.brew h2 em { font-style: italic; color: var(--oxblood); }
.brew-intro {
  font-size: 15px;
  line-height: 1.6;
  color: var(--muted);
  max-width: 34ch;
  margin-top: 16px;
}
.brew .note {
  display: inline-block;
  font-family: var(--sans);
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--oxblood);
  border-top: 1px solid var(--oxblood);
  padding-top: 7px;
  margin-top: 26px;
}
.steps { border-top: 1px solid var(--ink); }
.step {
  display: grid;
  grid-template-columns: 42px 1fr;
  gap: 18px;
  padding: 18px 0;
  border-bottom: 1px solid var(--rule);
  align-items: baseline;
}
.step-no {
  font-family: var(--serif);
  font-size: 20px;
  font-style: italic;
  color: var(--oxblood);
}
.step h3 {
  font-family: var(--sans);
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 3px;
}
.step p { font-size: 16px; line-height: 1.4; }

.subscribe { background: var(--oxblood); color: var(--paper); }
.subscribe .wrap {
  display: grid;
  grid-template-columns: minmax(0, 1.3fr) minmax(280px, 0.7fr);
  gap: 56px;
  align-items: center;
  padding-block: 52px;
}
.subscribe .kicker { color: rgba(246, 241, 231, 0.7); }
.subscribe h2 { color: var(--paper); font-size: clamp(32px, 3.8vw, 50px); }
.subscribe h2 em { font-style: italic; color: #EFD9BE; }
.subscribe p {
  font-size: 15px;
  line-height: 1.6;
  color: rgba(246, 241, 231, 0.82);
  max-width: 32ch;
  margin-bottom: 22px;
}
.btn-light {
  display: inline-flex;
  justify-content: center;
  gap: 12px;
  background: var(--paper);
  color: var(--ink);
  border: 1px solid var(--paper);
  font-family: var(--sans);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  padding: 15px 24px;
  width: 100%;
  transition: background-color 160ms ease, color 160ms ease;
}
.btn-light:hover { background: transparent; color: var(--paper); }
.subscribe a:focus-visible { outline-color: var(--paper); }

.footer { background: var(--ink); color: var(--paper); padding-block: 44px 28px; }
.footer-top {
  display: grid;
  grid-template-columns: 1.3fr 1fr 0.8fr;
  gap: 44px;
  padding-bottom: 32px;
  border-bottom: 1px solid rgba(246, 241, 231, 0.24);
}
.footer .brand {
  font-size: 24px;
  letter-spacing: 0.16em;
  color: var(--paper);
}
.footer-brand p {
  font-family: var(--sans);
  font-size: 10px;
  line-height: 1.8;
  letter-spacing: 0.06em;
  color: rgba(246, 241, 231, 0.64);
  margin-top: 14px;
}
.footer-col .label {
  font-family: var(--sans);
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.22em;
  text-transform: uppercase;
  color: #D9A98B;
  margin-bottom: 10px;
}
.footer-col p:last-child {
  font-size: 13px;
  line-height: 1.65;
  color: rgba(246, 241, 231, 0.72);
  max-width: 42ch;
}
.legal {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding-top: 16px;
  font-family: var(--sans);
  font-size: 8px;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: rgba(246, 241, 231, 0.46);
}

@media (max-width: 1080px) {
  .wrap { width: min(100% - 64px, 1320px); }
  .hero-grid { grid-template-columns: minmax(0, 1.15fr) minmax(290px, 0.85fr); gap: 36px; }
  .navrow, .navrow nav ul { gap: 28px; }
  .lot { padding-right: 18px; }
  .lot + .lot { padding-left: 18px; }
  .brew-grid { gap: 40px; }
}

@media (max-width: 820px) {
  .hero-grid { grid-template-columns: 1fr; gap: 36px; }
  figure.cover { max-width: 480px; }
  .intro { max-width: none; }
  .lots { grid-template-columns: 1fr; }
  .lot, .lot + .lot {
    border-right: 0;
    border-bottom: 1px solid var(--rule);
    padding: 22px 0;
    min-height: 0;
  }
  .lot:last-child { border-bottom: 0; }
  .lot .blurb { max-width: 52ch; }
  .lot-bottom { margin-top: 18px; }
  .brew-grid { grid-template-columns: 1fr; gap: 28px; }
  .brew-intro { max-width: 46ch; }
  .subscribe .wrap { grid-template-columns: 1fr; gap: 28px; }
}

@media (max-width: 680px) {
  body { font-size: 16px; }
  .wrap { width: calc(100% - 36px); }
  .topline .wrap { min-height: 32px; font-size: 8px; }
  .topline span:nth-child(2) { display: none; }
  .masthead { padding-top: 18px; }
  .brand-row { gap: 14px; }
  .brand { font-size: 23px; letter-spacing: 0.14em; }
  .brand small { font-size: 6px; letter-spacing: 0.34em; margin-top: 6px; }
  .navrow { margin-top: 16px; min-height: 0; padding: 7px 0; }
  .navrow nav { width: 100%; }
  .navrow nav ul { flex-wrap: wrap; justify-content: center; gap: 8px 22px; }
  .navrow a { font-size: 8px; }
  .navrow .folio { display: none; }
  .hero { padding-block: 28px 38px; }
  h1 { font-size: clamp(38px, 11.4vw, 58px); line-height: 1; margin-bottom: 20px; }
  .eyebrow { font-size: 8px; letter-spacing: 0.16em; margin-bottom: 14px; }
  .intro { columns: 1; font-size: 15px; }
  .intro p:first-child::first-letter { font-size: 52px; }
  .actions { align-items: flex-start; flex-direction: column; gap: 14px; }
  .btn { width: 100%; }
  .section-head { grid-template-columns: 1fr; gap: 10px; }
  .section-head .meta { text-align: left; }
  .harvest { padding-block: 30px 44px; }
  .lot h3 { font-size: 27px; }
  .brew { padding-block: 40px 44px; }
  .subscribe .wrap { padding-block: 38px; }
  .footer-top { grid-template-columns: 1fr; gap: 26px; }
  .legal { flex-direction: column; gap: 6px; }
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
    return ''.join(
        f"""
        <article class="lot">
          <div class="lot-top">
            <b>№ {coffee.index}</b>
            <span>{copy.lot_label} {coffee.lot}</span>
          </div>
          <h3>{coffee.name}</h3>
          <p class="country">{coffee.country} · {coffee.altitude}</p>
          <p class="notes">{coffee.notes}</p>
          <p class="blurb">{coffee.blurb}</p>
          <div class="lot-bottom">
            <p class="lot-spec">{coffee.roast}<br>{coffee.process} · {copy.lot_label} {coffee.lot}</p>
            <p class="lot-price">{coffee.price}<span>{copy.price_label}</span></p>
          </div>
        </article>"""
        for coffee in copy.coffees
    )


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
    hero_coffee = copy.coffees[0]
    body = f"""
<a class="skip" href="#main">{copy.skip}</a>

<header>
  <div class="topline">
    <div class="wrap">
      <span>Vol. 04 — {copy.season_label}</span>
      <span>{copy.footer_city}</span>
      <span>{copy.footer_roasted}</span>
    </div>
  </div>
  <div class="wrap masthead">
    <div class="brand-row">
      <a class="brand" href="#main" aria-label="{copy.footer_brand}">Morrow<small>Coffee Roasters</small></a>
    </div>
    <div class="navrow">
      {_nav(copy)}
      <span class="folio" aria-hidden="true">Portland · OR</span>
    </div>
  </div>
</header>

<main id="main">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap hero-grid">
      <div>
        <p class="eyebrow">{copy.eyebrow}</p>
        <h1 id="hero-title" aria-label="{copy.headline}">{_headline(copy)}</h1>
        <div class="intro">
          <p>{copy.subhead}</p>
          <p>{copy.intro_note}</p>
        </div>
        <div class="actions">
          <a class="btn" href="#harvest">{copy.cta_primary} <span aria-hidden="true">→</span></a>
          <a class="link-quiet" href="#subscribe">{copy.cta_secondary}</a>
          <span class="ship">{copy.shipping_note}</span>
        </div>
      </div>
      <figure class="cover">
        <div class="cover-frame">
          <svg viewBox="0 0 380 360" role="img" aria-label="{hero_coffee.place}: {hero_coffee.notes}">
            <title>Coffee cherries on a branch</title>
            <rect width="380" height="360" fill="#F1E8D8"/>
            <circle cx="190" cy="180" r="126" fill="none" stroke="#7A2E2E" stroke-opacity="0.16"/>
            <circle cx="190" cy="180" r="96" fill="none" stroke="#7A2E2E" stroke-opacity="0.12"/>
            <path d="M96 344C118 280 154 226 210 172C246 138 278 112 318 88" fill="none" stroke="#3A3128" stroke-width="2.2" stroke-linecap="round"/>
            <path d="M210 172C188 158 172 134 170 106" fill="none" stroke="#3A3128" stroke-width="1.8" stroke-linecap="round"/>
            <path d="M246 140C264 158 290 164 314 158" fill="none" stroke="#3A3128" stroke-width="1.8" stroke-linecap="round"/>
            <g fill="#7A2E2E">
              <ellipse cx="144" cy="118" rx="20" ry="27" transform="rotate(-24 144 118)"/>
              <ellipse cx="196" cy="76" rx="18" ry="25" transform="rotate(12 196 76)"/>
              <ellipse cx="286" cy="72" rx="19" ry="26" transform="rotate(30 286 72)"/>
              <ellipse cx="126" cy="208" rx="18" ry="24" transform="rotate(-38 126 208)"/>
              <ellipse cx="320" cy="222" rx="17" ry="23" transform="rotate(18 320 222)"/>
            </g>
            <g fill="#A65A4E" opacity="0.85">
              <ellipse cx="139" cy="112" rx="5" ry="9" transform="rotate(-24 139 112)"/>
              <ellipse cx="191" cy="70" rx="4" ry="8" transform="rotate(12 191 70)"/>
              <ellipse cx="281" cy="66" rx="5" ry="9" transform="rotate(30 281 66)"/>
            </g>
            <g fill="none" stroke="#59613F" stroke-width="1.8" stroke-linecap="round">
              <path d="M188 118C158 90 128 94 106 76C132 66 170 68 190 94C199 106 198 112 188 118Z" fill="#6B7154" fill-opacity="0.75"/>
              <path d="M222 118C240 84 270 76 300 52C306 84 286 112 254 122C238 127 228 126 222 118Z" fill="#6B7154" fill-opacity="0.55"/>
              <path d="M96 268C70 252 48 254 26 238C48 226 80 228 100 246C108 254 106 262 96 268Z" fill="#6B7154" fill-opacity="0.5"/>
              <path d="M160 292C178 266 204 260 232 240C236 270 218 296 190 302C174 305 164 302 160 292Z" fill="#6B7154" fill-opacity="0.42"/>
            </g>
            <g fill="none" stroke="#7A2E2E" stroke-opacity="0.55" stroke-width="1">
              <path d="M106 76C140 92 164 106 186 118"/>
              <path d="M300 52C276 82 252 102 224 116"/>
              <path d="M26 238C52 244 76 252 96 268"/>
              <path d="M232 240C216 264 200 280 164 292"/>
            </g>
            <text x="24" y="40" fill="#7A2E2E" font-family="Georgia, serif" font-size="11" letter-spacing="4">{copy.season_label.upper()}</text>
            <text x="24" y="332" fill="#3A3128" font-family="Georgia, serif" font-size="10" letter-spacing="2">{copy.footer_city.upper()}</text>
          </svg>
        </div>
        <figcaption><span><b>Fig. 01</b> — {hero_coffee.name}, {hero_coffee.country}</span><span>{hero_coffee.altitude}</span></figcaption>
        <p class="cover-note"><strong>{copy.notes_label}:</strong> {hero_coffee.notes}<br>{hero_coffee.process} · {hero_coffee.roast}</p>
      </figure>
    </div>
  </section>

  <section class="harvest" id="harvest" aria-labelledby="harvest-title">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="kicker">02 — {copy.harvest_label}</p>
          <h2 id="harvest-title">{copy.harvest_title}</h2>
        </div>
        <p class="meta">{copy.harvest_kicker}<br>{copy.season_label} · {copy.footer_roasted}</p>
      </div>
      <div class="lots">{_lots(copy)}</div>
    </div>
  </section>

  <section class="brew" id="brew" aria-labelledby="brew-title">
    <div class="wrap brew-grid">
      <div>
        <p class="kicker">03 — {copy.brew_label}</p>
        <h2 id="brew-title">{copy.brew_title}</h2>
        <p class="brew-intro">{copy.brew_intro}</p>
        <span class="note">{copy.brew_kicker} · {copy.season_label}</span>
      </div>
      <div class="steps">{_steps(copy)}</div>
    </div>
  </section>

  <section class="subscribe" id="subscribe" aria-labelledby="subscribe-title">
    <div class="wrap">
      <div>
        <p class="kicker">04 — {copy.subscription_label}</p>
        <h2 id="subscribe-title">{copy.subscription_title}</h2>
      </div>
      <div>
        <p>{copy.subscription_body}</p>
        <a class="btn-light" href="#harvest">{copy.subscription_cta} <span aria-hidden="true">→</span></a>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <p class="brand">Morrow</p>
        <p>{copy.footer_brand}<br>{copy.footer_city} · {copy.footer_roasted}</p>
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
        preset_id='editorial',
        copy=copy,
        css=CSS,
        body=body,
        fonts=FONTS,
        theme_color='#F6F1E7',
    )
