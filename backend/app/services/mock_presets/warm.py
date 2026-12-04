"""Warm preset — cream, terracotta, olive; soft tactile surfaces."""

from __future__ import annotations

from .content import Copy, copy_for, document

FONTS = (
    '<link href="https://fonts.googleapis.com/css2?'
    'family=Fraunces:ital,opsz,wght@0,9..144,300..700;1,9..144,300..700'
    '&family=Karla:wght@400;500;600;700&display=swap" rel="stylesheet">'
)

CSS = """
:root {
  --cream: #F3E9D7;
  --cream-light: #FBF5E8;
  --sand: #E7D3B5;
  --ink: #3E2F25;
  --ink-soft: #6B5A4A;
  --terracotta: #C4623D;
  --terracotta-deep: #A94E2D;
  --olive: #6B7154;
  --deep: #2F241C;
  --line: rgba(62, 47, 37, 0.13);
  --display: 'Fraunces', 'Iowan Old Style', Georgia, serif;
  --sans: 'Karla', 'Avenir Next', 'Segoe UI', sans-serif;
  --shadow-soft: 0 24px 48px -30px rgba(62, 47, 37, 0.55);
  --shadow-card: 0 16px 34px -24px rgba(62, 47, 37, 0.5);
}
html { scroll-behavior: smooth; }
body {
  background: var(--cream);
  color: var(--ink);
  font-family: var(--sans);
  font-size: 16px;
  line-height: 1.6;
  overflow-x: clip;
  position: relative;
}
.grain {
  position: fixed;
  inset: 0;
  z-index: 60;
  pointer-events: none;
  opacity: 0.055;
  mix-blend-mode: multiply;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.75' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23n)'/%3E%3C/svg%3E");
}
a { text-decoration: none; }
ul, ol { margin: 0; padding: 0; list-style: none; }
h1, h2, h3, p { margin: 0; }
.wrap { width: min(100% - 96px, 1280px); margin-inline: auto; }
.skip { background: var(--ink); color: var(--cream); font-family: var(--sans); border-radius: 8px; }
a:focus-visible, button:focus-visible {
  outline: 2px solid var(--terracotta);
  outline-offset: 4px;
}
::selection { background: rgba(196, 98, 61, 0.2); }

.masthead { padding-block: 20px; }
.masthead .wrap {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 28px;
}
.brand { display: inline-flex; align-items: center; gap: 11px; }
.brand-mark {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: var(--terracotta);
  display: grid;
  place-items: center;
  color: var(--cream-light);
  box-shadow: var(--shadow-card);
  flex: none;
}
.brand-mark svg { width: 22px; height: 22px; }
.brand-text {
  font-family: var(--display);
  font-size: 27px;
  font-weight: 500;
  letter-spacing: -0.02em;
  line-height: 1;
  display: flex;
  flex-direction: column;
}
.brand-text small {
  font-family: var(--sans);
  font-size: 7px;
  font-weight: 600;
  letter-spacing: 0.26em;
  text-transform: uppercase;
  color: var(--ink-soft);
  margin-top: 5px;
}
nav ul { display: flex; align-items: center; gap: 6px; }
nav a {
  display: inline-block;
  padding: 9px 14px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 500;
  color: var(--ink-soft);
  transition: background-color 200ms ease, color 200ms ease;
}
nav a:hover { background: rgba(196, 98, 61, 0.11); color: var(--terracotta-deep); }
.header-cta {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.06em;
  padding: 9px 16px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  transition: border-color 200ms ease, color 200ms ease;
}
.header-cta:hover { border-color: var(--terracotta); color: var(--terracotta-deep); }

.hero { padding-block: 18px 54px; }
.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.02fr) minmax(360px, 0.98fr);
  gap: 48px;
  align-items: center;
}
.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  background: rgba(107, 113, 84, 0.12);
  color: #555B41;
  border-radius: 999px;
  padding: 7px 14px;
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  margin-bottom: 20px;
}
.eyebrow::before {
  content: "";
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--terracotta);
}
h1 {
  font-family: var(--display);
  font-size: clamp(46px, 5.9vw, 80px);
  font-weight: 400;
  line-height: 1.01;
  letter-spacing: -0.035em;
  color: var(--ink);
  overflow-wrap: break-word;
}
h1 em {
  font-style: italic;
  color: var(--terracotta);
  font-weight: 400;
}
.hero-copy .lede {
  font-size: 16px;
  line-height: 1.65;
  color: var(--ink-soft);
  max-width: 44ch;
  margin-top: 22px;
}
.actions { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 26px; }
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 50px;
  padding: 13px 24px;
  border-radius: 14px;
  font-family: var(--sans);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.02em;
  border: 1px solid transparent;
  transition: transform 180ms ease, box-shadow 180ms ease, background-color 180ms ease;
}
.btn-primary {
  background: var(--terracotta);
  color: #FFF8EC;
  box-shadow: 0 12px 22px -12px rgba(169, 78, 45, 0.8);
}
.btn-primary:hover { background: var(--terracotta-deep); transform: translateY(-2px); box-shadow: 0 16px 26px -12px rgba(169, 78, 45, 0.85); }
.btn-primary:active { transform: translateY(0); }
.btn-secondary {
  background: rgba(251, 245, 232, 0.7);
  border-color: var(--line);
  color: var(--ink);
}
.btn-secondary:hover { border-color: var(--terracotta); color: var(--terracotta-deep); transform: translateY(-2px); }
.meta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 18px;
  margin-top: 26px;
  padding-top: 18px;
  border-top: 1px solid var(--line);
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink-soft);
}
.meta-row li { display: flex; align-items: center; gap: 7px; }
.meta-row li::before {
  content: "";
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--olive);
}
.hero-art { position: relative; max-width: 470px; margin-left: auto; }
.hero-art svg {
  width: 100%;
  height: auto;
  border-radius: 24px;
  box-shadow: var(--shadow-soft);
  background: var(--sand);
}
.art-caption {
  position: absolute;
  left: 22px;
  bottom: 20px;
  background: rgba(251, 245, 232, 0.9);
  border-radius: 10px;
  padding: 7px 11px;
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--ink-soft);
}

.section { padding-block: 46px 64px; }
.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 24px;
}
.kicker {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--terracotta-deep);
  margin-bottom: 8px;
}
.kicker::before { content: ""; width: 18px; height: 1px; background: var(--terracotta); }
h2 {
  font-family: var(--display);
  font-size: clamp(32px, 3.4vw, 45px);
  font-weight: 400;
  line-height: 1.05;
  letter-spacing: -0.03em;
}
.section-head .meta {
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--ink-soft);
  background: rgba(251, 245, 232, 0.6);
  border: 1px solid var(--line);
  border-radius: 999px;
  padding: 7px 12px;
  white-space: nowrap;
}
.cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }
.card {
  display: flex;
  flex-direction: column;
  background: var(--cream-light);
  border: 1px solid rgba(62, 47, 37, 0.08);
  border-radius: 22px;
  overflow: hidden;
  box-shadow: var(--shadow-card);
  transition: transform 220ms ease, box-shadow 220ms ease;
}
.card:hover { transform: translateY(-4px); box-shadow: 0 26px 44px -22px rgba(62, 47, 37, 0.55); }
.card-art {
  height: 124px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  position: relative;
}
.card:nth-child(1) .card-art { background: #F2DDC4; }
.card:nth-child(2) .card-art { background: #EADFC8; }
.card:nth-child(3) .card-art { background: #EFD9C5; }
.card-art svg { width: 96px; height: 104px; }
.card-art .lot-no {
  font-family: var(--display);
  font-size: 34px;
  color: rgba(62, 47, 37, 0.18);
  letter-spacing: -0.03em;
}
.card-body { padding: 18px 20px 20px; display: flex; flex-direction: column; flex: 1; }
.card .origin {
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--terracotta-deep);
}
.card h3 {
  font-family: var(--display);
  font-size: 27px;
  font-weight: 500;
  line-height: 1.1;
  letter-spacing: -0.025em;
  margin-top: 4px;
}
.card .notes { font-size: 12px; color: var(--ink-soft); margin-top: 8px; line-height: 1.5; }
.card-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 18px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}
.price { font-family: var(--display); font-size: 23px; letter-spacing: -0.02em; }
.price small {
  display: block;
  font-family: var(--sans);
  font-size: 7px;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--ink-soft);
  margin-top: 2px;
}
.add {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  border: 1px solid var(--line);
  background: transparent;
  display: grid;
  place-items: center;
  color: var(--ink);
  font-size: 19px;
  font-weight: 400;
  transition: background-color 180ms ease, color 180ms ease, transform 180ms ease;
}
.add:hover { background: var(--terracotta); color: #FFF8EC; border-color: var(--terracotta); transform: rotate(90deg); }

.brew-panel {
  background: var(--olive);
  border-radius: 26px;
  padding: 40px 42px 42px;
  color: #F6EDDD;
  box-shadow: var(--shadow-soft);
}
.brew-grid {
  display: grid;
  grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr);
  gap: 40px;
  align-items: start;
}
.brew-panel .kicker { color: #D9DFC2; }
.brew-panel .kicker::before { background: #D9DFC2; }
.brew-panel h2 { color: #FBF5E8; font-size: clamp(30px, 3.2vw, 42px); }
.brew-panel .lede { font-size: 13px; line-height: 1.65; color: rgba(251, 245, 232, 0.74); max-width: 32ch; margin-top: 14px; }
.brew-panel .shipping {
  display: inline-block;
  margin-top: 22px;
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  border-bottom: 1px solid rgba(251, 245, 232, 0.4);
  padding-bottom: 4px;
}
.steps { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.step {
  background: rgba(251, 245, 232, 0.09);
  border: 1px solid rgba(251, 245, 232, 0.14);
  border-radius: 16px;
  padding: 14px 16px 15px;
}
.step-no {
  display: inline-grid;
  place-items: center;
  width: 23px;
  height: 23px;
  border-radius: 50%;
  background: rgba(251, 245, 232, 0.14);
  font-size: 9px;
  font-weight: 600;
  color: #FBF5E8;
  margin-bottom: 10px;
}
.step h3 {
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #D9DFC2;
  margin-bottom: 2px;
}
.step p { font-size: 12px; line-height: 1.5; color: #F6EDDD; }

.subscribe { padding-block: 0 60px; }
.sub-panel {
  background: var(--terracotta);
  border-radius: 26px;
  padding: 38px 42px;
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(280px, 0.8fr);
  gap: 40px;
  align-items: center;
  color: #FFF8EC;
  box-shadow: 0 28px 50px -30px rgba(169, 78, 45, 0.9);
  position: relative;
  overflow: hidden;
}
.sub-panel::after {
  content: "";
  position: absolute;
  right: -60px;
  top: -80px;
  width: 240px;
  height: 240px;
  border-radius: 50%;
  border: 1px solid rgba(255, 248, 236, 0.18);
}
.sub-panel .kicker { color: #F8DCCB; }
.sub-panel .kicker::before { background: #F8DCCB; }
.sub-panel h2 { color: #FFF8EC; font-size: clamp(30px, 3.2vw, 42px); }
.sub-panel p { font-size: 13px; line-height: 1.65; color: rgba(255, 248, 236, 0.82); max-width: 34ch; margin-bottom: 18px; }
.btn-cream {
  background: #FBF5E8;
  color: var(--ink);
  width: 100%;
  box-shadow: 0 12px 22px -14px rgba(47, 36, 28, 0.6);
}
.btn-cream:hover { background: #FFFDF7; transform: translateY(-2px); }
.sub-panel a:focus-visible { outline-color: #FFF8EC; }

.footer { background: var(--deep); color: #EFE3D1; padding-block: 42px 26px; }
.footer-top {
  display: grid;
  grid-template-columns: 1.2fr 1fr 0.8fr;
  gap: 40px;
  padding-bottom: 28px;
  border-bottom: 1px solid rgba(239, 227, 209, 0.16);
}
.footer .brand-text { color: #FBF5E8; }
.footer .brand-text small { color: #C4AE97; }
.footer .brand-mark { background: #C4623D; box-shadow: none; }
.footer-brand p { font-size: 11px; line-height: 1.8; color: #BFA992; margin-top: 12px; }
.footer-col .label {
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: #D9A98B;
  margin-bottom: 8px;
}
.footer-col p:last-child { font-size: 11px; line-height: 1.7; color: #BFA992; max-width: 40ch; }
.legal {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding-top: 14px;
  font-size: 8px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #8E7B67;
}

@media (max-width: 1080px) {
  .wrap { width: min(100% - 64px, 1280px); }
  .hero-grid { grid-template-columns: minmax(0, 1.05fr) minmax(320px, 0.95fr); gap: 32px; }
  nav ul { gap: 2px; }
  nav a { padding: 8px 10px; }
  .header-cta { display: none; }
  .card h3 { font-size: 24px; }
  .brew-panel { padding: 32px; }
  .sub-panel { padding: 32px; }
}

@media (max-width: 880px) {
  .hero-grid { grid-template-columns: 1fr; gap: 32px; }
  .hero-art { max-width: 560px; }
  .cards { grid-template-columns: 1fr; }
  .card { flex-direction: row; min-height: 0; }
  .card-art { width: 170px; height: auto; flex-direction: column; justify-content: center; gap: 4px; padding: 14px; flex: none; }
  .card-art svg { width: 82px; height: 88px; }
  .card-art .lot-no { position: absolute; top: 8px; right: 12px; font-size: 22px; }
  .card-body { flex: 1; }
  .brew-grid { grid-template-columns: 1fr; gap: 24px; }
  .sub-panel { grid-template-columns: 1fr; gap: 22px; }
  .footer-top { grid-template-columns: 1fr 1fr; }
}

@media (max-width: 680px) {
  .wrap { width: calc(100% - 40px); }
  .masthead { padding-block: 14px; }
  .masthead .wrap { flex-wrap: wrap; gap: 10px 16px; }
  .brand-mark { width: 34px; height: 34px; }
  .brand-text { font-size: 24px; }
  .brand-text small { font-size: 6px; }
  nav { width: 100%; }
  nav ul { flex-wrap: wrap; gap: 2px; }
  nav a { font-size: 10px; padding: 6px 9px; }
  .hero { padding-block: 12px 38px; }
  h1 { font-size: clamp(40px, 11.4vw, 56px); line-height: 1.04; }
  .hero-copy .lede { font-size: 14px; margin-top: 18px; }
  .actions { flex-direction: column; align-items: stretch; }
  .btn { width: 100%; }
  .meta-row { font-size: 8px; gap: 6px 12px; }
  .art-caption { left: 12px; bottom: 12px; font-size: 7px; }
  .section { padding-block: 30px 44px; }
  .section-head { flex-direction: column; align-items: flex-start; gap: 10px; }
  .section-head .meta { white-space: normal; }
  .card { flex-direction: column; }
  .card-art { width: 100%; height: 112px; flex-direction: row; }
  .card-art svg { width: 86px; height: 94px; }
  .card-art .lot-no { position: static; }
  .brew-panel { padding: 24px 20px; border-radius: 20px; }
  .steps { grid-template-columns: 1fr; }
  .sub-panel { padding: 26px 20px; border-radius: 20px; }
  .subscribe { padding-bottom: 44px; }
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


def _bag(color: str, accent: str, coffee_index: str) -> str:
    return f"""
<svg viewBox="0 0 100 110" aria-hidden="true">
  <ellipse cx="50" cy="103" rx="30" ry="4" fill="rgba(62,47,37,0.16)"/>
  <path d="M25 22h50l6 72a6 6 0 0 1-6 7H25a6 6 0 0 1-6-7l6-72Z" fill="{color}"/>
  <path d="M25 22h50l-4 8H29l-4-8Z" fill="{accent}"/>
  <rect x="32" y="44" width="36" height="30" rx="4" fill="#FBF5E8"/>
  <text x="50" y="57" text-anchor="middle" font-family="Georgia, serif" font-size="7.5" fill="#3E2F25">MORROW</text>
  <text x="50" y="65" text-anchor="middle" font-family="Arial, sans-serif" font-size="3.4" letter-spacing="0.7" fill="#6B5A4A">COFFEE</text>
  <path d="M38 69h24" stroke="#C4623D" stroke-width="1"/>
  <text x="50" y="86" text-anchor="middle" font-family="Georgia, serif" font-size="7" fill="#FBF5E8">{coffee_index}</text>
  <circle cx="34" cy="32" r="2.4" fill="rgba(251,245,232,0.5)"/>
</svg>"""


def _cards(copy: Copy) -> str:
    colors = (('3E2F25', 'C4623D'), ('6B7154', '3E2F25'), ('A94E2D', 'E7D3B5'))
    cards = []
    for coffee, (bag_color, accent) in zip(copy.coffees, colors, strict=True):
        cards.append(
            f"""
        <article class="card">
          <div class="card-art">
            {_bag(bag_color, accent, coffee.index)}
            <span class="lot-no" aria-hidden="true">{coffee.lot}</span>
          </div>
          <div class="card-body">
            <p class="origin">{coffee.country} · {coffee.process}</p>
            <h3>{coffee.name}</h3>
            <p class="notes">{coffee.notes}</p>
            <div class="card-foot">
              <p class="price">{coffee.price}<small>{copy.price_label} · {coffee.roast}</small></p>
              <button class="add" type="button" aria-label="{coffee.name} — {copy.price_label} {coffee.price}">+</button>
            </div>
          </div>
        </article>"""
        )
    return ''.join(cards)


def _steps(copy: Copy) -> str:
    return ''.join(
        f"""
        <div class="step">
          <span class="step-no" aria-hidden="true">0{i + 1}</span>
          <h3>{label}</h3>
          <p>{text}</p>
        </div>"""
        for i, (label, text) in enumerate(copy.brew_steps)
    )


def _hero_art(copy: Copy) -> str:
    coffee = copy.coffees[0]
    return f"""
<svg viewBox="0 0 520 470" role="img" aria-label="{coffee.place}: {coffee.notes}">
  <title>A sunlit still life with a bag of coffee, leaves and beans</title>
  <rect width="520" height="470" fill="#E7D3B5"/>
  <circle cx="392" cy="118" r="112" fill="#C4623D"/>
  <circle cx="392" cy="118" r="88" fill="none" stroke="#F3E9D7" stroke-opacity="0.32"/>
  <path d="M0 396c96-38 190-50 288-36c80 11 154 34 232 66v44H0Z" fill="#6B7154" opacity="0.28"/>
  <rect x="82" y="74" width="250" height="330" rx="18" fill="#DDBE99" opacity="0.55"/>
  <ellipse cx="272" cy="420" rx="158" ry="16" fill="rgba(62,47,37,0.18)"/>
  <g transform="rotate(3 282 240)">
    <path d="M206 168h152l16 196a14 14 0 0 1-14 15H204a14 14 0 0 1-14-15l16-196Z" fill="#3E2F25"/>
    <path d="M206 168h152l-10 22H216l-10-22Z" fill="#2F241C"/>
    <rect x="226" y="224" width="118" height="92" rx="9" fill="#FBF5E8"/>
    <text x="285" y="255" text-anchor="middle" font-family="Georgia, serif" font-size="22" fill="#3E2F25">Morrow</text>
    <text x="285" y="270" text-anchor="middle" font-family="Arial, sans-serif" font-size="6.4" letter-spacing="2.4" fill="#6B5A4A">COFFEE ROASTERS</text>
    <path d="M252 281c8-8 18-8 26 0c-8 8-18 8-26 0Z" fill="#C4623D"/>
    <path d="M292 281c8-8 18-8 26 0c-8 8-18 8-26 0Z" fill="#C4623D"/>
    <text x="285" y="300" text-anchor="middle" font-family="Arial, sans-serif" font-size="6" letter-spacing="1.6" fill="#3E2F25">{copy.season_label.upper()}</text>
    <path d="M228 343h114" stroke="#C4623D" stroke-width="1"/>
    <text x="285" y="362" text-anchor="middle" font-family="Arial, sans-serif" font-size="6.6" letter-spacing="1.6" fill="#E7D3B5">{coffee.name.upper()} · {coffee.country.upper()}</text>
  </g>
  <g transform="translate(78 268) rotate(-12)">
    <rect x="0" y="0" width="122" height="44" rx="10" fill="#C4623D"/>
    <text x="61" y="19" text-anchor="middle" font-family="Arial, sans-serif" font-size="7.2" font-weight="bold" letter-spacing="1.4" fill="#FFF8EC">{copy.footer_roasted.upper()}</text>
    <text x="61" y="32" text-anchor="middle" font-family="Arial, sans-serif" font-size="7.2" letter-spacing="1.4" fill="#FFF8EC">{copy.season_label.upper()}</text>
  </g>
  <g fill="none" stroke="#59613F" stroke-width="3" stroke-linecap="round">
    <path d="M78 430c20-30 32-66 30-108"/>
    <path d="M106 358c-20-4-34-18-40-38c24 2 38 12 46 28"/>
    <path d="M102 386c22-8 42-4 58 12c-20 10-40 8-58-4"/>
  </g>
  <g fill="#6B7154">
    <path d="M106 358c-20-4-34-18-40-38c24 2 38 12 46 28Z"/>
    <path d="M102 386c22-8 42-4 58 12c-20 10-40 8-58-4Z"/>
  </g>
  <g fill="#3E2F25">
    <ellipse cx="386" cy="368" rx="12" ry="17" transform="rotate(-28 386 368)"/>
    <ellipse cx="418" cy="392" rx="11" ry="16" transform="rotate(14 418 392)"/>
    <ellipse cx="370" cy="406" rx="10" ry="14" transform="rotate(-6 370 406)"/>
  </g>
  <g fill="none" stroke="#F3E9D7" stroke-width="1" opacity="0.55">
    <path d="M366 352c6-3 12-3 18 0"/>
    <path d="M400 380c6-3 12-3 18 0"/>
  </g>
</svg>"""


def render(lang: str) -> str:
    copy = copy_for(lang)
    body = f"""
<a class="skip" href="#main">{copy.skip}</a>
<div class="grain" aria-hidden="true"></div>

<header class="masthead">
  <div class="wrap">
    <a class="brand" href="#main" aria-label="{copy.footer_brand}">
      <span class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9 7 7M17 17l2.1 2.1M19.1 4.9 17 7M7 17l-2.1 2.1"/></svg>
      </span>
      <span class="brand-text">Morrow<small>Coffee Roasters</small></span>
    </a>
    {_nav(copy)}
    <a class="header-cta" href="#subscribe">{copy.subscription_label} <span aria-hidden="true">→</span></a>
  </div>
</header>

<main id="main">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap hero-grid">
      <div class="hero-copy">
        <p class="eyebrow">{copy.eyebrow}</p>
        <h1 id="hero-title" aria-label="{copy.headline}">{_headline(copy)}</h1>
        <p class="lede">{copy.subhead}</p>
        <div class="actions">
          <a class="btn btn-primary" href="#harvest">{copy.cta_primary} <span aria-hidden="true">→</span></a>
          <a class="btn btn-secondary" href="#subscribe">{copy.cta_secondary}</a>
        </div>
        <ul class="meta-row">
          {''.join(f'<li>{item}</li>' for item in copy.hero_meta)}
        </ul>
      </div>
      <div class="hero-art">
        {_hero_art(copy)}
        <p class="art-caption">{copy.footer_roasted} · {copy.season_label}</p>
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
      <div class="cards">{_cards(copy)}</div>
    </div>
  </section>

  <section class="section" id="brew" aria-labelledby="brew-title" style="padding-top:0">
    <div class="wrap">
      <div class="brew-panel">
        <div class="brew-grid">
          <div>
            <p class="kicker">02 — {copy.brew_label}</p>
            <h2 id="brew-title">{copy.brew_title}</h2>
            <p class="lede">{copy.brew_intro}</p>
            <span class="shipping">{copy.shipping_note} · {copy.footer_roasted}</span>
          </div>
          <div class="steps">{_steps(copy)}</div>
        </div>
      </div>
    </div>
  </section>

  <section class="subscribe" id="subscribe" aria-labelledby="subscribe-title">
    <div class="wrap">
      <div class="sub-panel">
        <div>
          <p class="kicker">03 — {copy.subscription_label}</p>
          <h2 id="subscribe-title">{copy.subscription_title}</h2>
        </div>
        <div>
          <p>{copy.subscription_body}</p>
          <a class="btn btn-cream" href="#harvest">{copy.subscription_cta} <span aria-hidden="true">→</span></a>
        </div>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <p class="brand-text">Morrow<small>Coffee Roasters</small></p>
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
        preset_id='warm',
        copy=copy,
        css=CSS,
        body=body,
        fonts=FONTS,
        theme_color='#F3E9D7',
    )
