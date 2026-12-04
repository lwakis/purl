"""Playful preset — color blocks, chunky rounded type, sticker chaos."""

from __future__ import annotations

from .content import Copy, copy_for, document

FONTS = (
    '<link href="https://fonts.googleapis.com/css2?'
    'family=Fredoka:wght@400;500;600;700&family=Nunito:wght@400;600;700;800'
    '&display=swap" rel="stylesheet">'
)

CSS = """
:root {
  --cream: #FFF3D6;
  --cream-light: #FFFBF0;
  --ink: #231F20;
  --pink: #FF5C8A;
  --pink-soft: #FFD3DF;
  --cobalt: #2B4EFF;
  --cobalt-soft: #C9D2FF;
  --yellow: #FFD23F;
  --yellow-soft: #FFE79A;
  --mint: #B7E4CE;
  --display: 'Fredoka', 'Baloo 2', 'Trebuchet MS', sans-serif;
  --sans: 'Nunito', 'Avenir Next', 'Segoe UI', sans-serif;
  --outline: 3px solid var(--ink);
  --spring: cubic-bezier(0.22, 0.9, 0.3, 1.35);
}
html { scroll-behavior: smooth; }
body {
  background: var(--cream);
  color: var(--ink);
  font-family: var(--sans);
  font-size: 16px;
  line-height: 1.6;
  overflow-x: clip;
}
a { text-decoration: none; }
ul, ol { margin: 0; padding: 0; list-style: none; }
h1, h2, h3, p { margin: 0; }
.wrap { width: min(100% - 96px, 1280px); margin-inline: auto; }
.skip { background: var(--ink); color: var(--cream); font-family: var(--sans); border-radius: 10px; }
a:focus-visible, button:focus-visible {
  outline: 3px solid var(--ink);
  outline-offset: 4px;
  box-shadow: 0 0 0 7px var(--yellow);
}
::selection { background: var(--pink); color: var(--ink); }

.masthead { padding-block: 18px; position: relative; z-index: 5; }
.masthead .wrap {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 22px;
  flex-wrap: wrap;
}
.brand { display: inline-flex; align-items: center; gap: 10px; }
.brand-mark {
  width: 40px;
  height: 40px;
  border: var(--outline);
  border-radius: 12px;
  background: var(--pink);
  display: grid;
  place-items: center;
  box-shadow: 3px 3px 0 var(--ink);
  transform: rotate(-5deg);
  transition: transform 240ms var(--spring);
  flex: none;
}
.brand:hover .brand-mark { transform: rotate(4deg) scale(1.05); }
.brand-mark svg { width: 23px; height: 23px; }
.brand-word {
  font-family: var(--display);
  font-size: 29px;
  font-weight: 600;
  letter-spacing: -0.02em;
  line-height: 1;
}
.brand-word small {
  display: block;
  font-family: var(--sans);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  margin-top: 4px;
}
.nav-pill {
  background: var(--cream-light);
  border: var(--outline);
  border-radius: 999px;
  padding: 4px;
  box-shadow: 3px 3px 0 var(--ink);
}
nav ul { display: flex; align-items: center; gap: 2px; }
nav a {
  display: inline-block;
  border-radius: 999px;
  padding: 7px 14px;
  font-size: 12px;
  font-weight: 800;
  transition: background-color 180ms ease, transform 180ms var(--spring);
}
nav a:hover { background: var(--yellow); transform: translateY(-1px); }
.header-cta {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--cobalt);
  color: #fff;
  border: var(--outline);
  border-radius: 999px;
  padding: 9px 17px;
  font-size: 12px;
  font-weight: 800;
  box-shadow: 3px 3px 0 var(--ink);
  transition: transform 180ms var(--spring), box-shadow 180ms var(--spring);
}
.header-cta:hover { transform: translate(-1px, -2px) rotate(-1deg); box-shadow: 4px 5px 0 var(--ink); }

.hero { position: relative; padding-block: 26px 34px; }
.hero .wrap {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1.12fr) minmax(360px, 0.88fr);
  gap: 34px;
  align-items: center;
}
.doodle { position: absolute; pointer-events: none; z-index: 0; }
.doodle-star { width: 54px; top: -6px; left: 46%; transform: rotate(12deg); }
.doodle-squiggle { width: 84px; bottom: 12px; left: -22px; opacity: 0.8; }
.hero-copy { position: relative; z-index: 2; }
.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--pink-soft);
  border: 2px solid var(--ink);
  border-radius: 10px;
  padding: 6px 10px;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  transform: rotate(-2deg);
  margin-bottom: 20px;
}
.eyebrow .dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--pink);
  border: 1.5px solid var(--ink);
}
h1 {
  font-family: var(--display);
  font-size: clamp(42px, 5.2vw, 70px);
  font-weight: 600;
  line-height: 1.12;
  letter-spacing: -0.03em;
  overflow-wrap: break-word;
}
h1 .line { display: block; }
h1 .hl {
  display: inline;
  background: var(--pink);
  border: 3px solid var(--ink);
  border-radius: 16px;
  padding: 0 10px 3px;
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
  white-space: normal;
}
h1 .hl-yellow { background: var(--yellow); }
.hero-copy .lede {
  font-size: 16px;
  line-height: 1.65;
  color: #4B4245;
  max-width: 44ch;
  margin-top: 22px;
}
.actions { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px; }
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 50px;
  padding: 12px 22px;
  border: var(--outline);
  border-radius: 15px;
  background: var(--cream-light);
  color: var(--ink);
  font-family: var(--sans);
  font-size: 13px;
  font-weight: 800;
  box-shadow: 5px 5px 0 var(--ink);
  transition: transform 180ms var(--spring), box-shadow 180ms var(--spring), background-color 180ms ease;
}
.btn:hover { transform: translate(-2px, -3px) rotate(-1deg); box-shadow: 7px 8px 0 var(--ink); }
.btn:active { transform: translate(3px, 3px); box-shadow: 2px 2px 0 var(--ink); }
.btn-pink { background: var(--pink); }
.btn-yellow { background: var(--yellow); }
.hero-tags { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 26px; }
.hero-tags li {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 2px solid var(--ink);
  border-radius: 999px;
  padding: 4px 10px;
  background: var(--cream-light);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.04em;
}
.hero-tags li:nth-child(2) { transform: rotate(1.5deg); background: var(--mint); }
.hero-tags li:nth-child(3) { transform: rotate(-1.5deg); background: var(--yellow-soft); }
.hero-tags li::before {
  content: "";
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--pink);
}

.hero-art { position: relative; z-index: 1; padding: 12px 6px 18px 6px; max-width: 460px; margin-inline: auto; width: 100%; }
.art-stage {
  position: relative;
  border: var(--outline);
  border-radius: 28px;
  background: var(--pink-soft);
  box-shadow: 8px 9px 0 var(--ink);
  overflow: hidden;
}
.art-stage svg { width: 100%; height: auto; }
.badge {
  position: absolute;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  border: var(--outline);
  box-shadow: 4px 4px 0 var(--ink);
  font-family: var(--display);
  line-height: 1.05;
  z-index: 3;
}
.badge-season {
  top: 0;
  left: 18px;
  width: 96px;
  height: 96px;
  border-radius: 50%;
  background: var(--yellow);
  transform: rotate(-10deg);
  font-size: 14px;
  font-weight: 600;
  padding: 8px;
  animation: bob 6s ease-in-out infinite;
}
.badge-fresh {
  bottom: 52px;
  right: 0;
  background: var(--cream-light);
  border-radius: 12px;
  padding: 9px 12px;
  font-size: 11px;
  font-weight: 600;
  transform: rotate(7deg);
  letter-spacing: 0.05em;
}
@keyframes bob {
  0%, 100% { transform: rotate(-10deg) translateY(0); }
  50% { transform: rotate(-7deg) translateY(-7px); }
}
.art-note {
  margin-top: 24px;
  padding-right: 8px;
  text-align: right;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #6B5E50;
  overflow-wrap: anywhere;
}

.section { padding-block: 40px 58px; }
.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 26px;
}
.head-left { display: flex; align-items: center; gap: 14px; }
.sticker-no {
  width: 58px;
  height: 58px;
  border: var(--outline);
  border-radius: 50%;
  background: var(--yellow);
  box-shadow: 4px 4px 0 var(--ink);
  display: grid;
  place-items: center;
  font-family: var(--display);
  font-size: 20px;
  font-weight: 600;
  transform: rotate(-7deg);
  flex: none;
}
.kicker {
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--ink);
  margin-bottom: 5px;
}
h2 {
  font-family: var(--display);
  font-size: clamp(32px, 3.7vw, 46px);
  font-weight: 600;
  line-height: 1.05;
  letter-spacing: -0.025em;
}
.head-meta {
  background: var(--mint);
  border: 2px solid var(--ink);
  border-radius: 10px;
  padding: 7px 11px;
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  transform: rotate(2deg);
  white-space: nowrap;
}
.cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; align-items: start; }
.card {
  display: flex;
  flex-direction: column;
  background: var(--cream-light);
  border: var(--outline);
  border-radius: 22px;
  overflow: hidden;
  box-shadow: 6px 7px 0 var(--ink);
  transition: transform 260ms var(--spring), box-shadow 260ms var(--spring);
}
.card:nth-child(1) { transform: rotate(-1.4deg); }
.card:nth-child(2) { transform: rotate(1deg); }
.card:nth-child(3) { transform: rotate(-0.8deg); }
.card:hover { transform: rotate(0deg) translateY(-6px); box-shadow: 9px 11px 0 var(--ink); }
.card-top {
  height: 94px;
  border-bottom: var(--outline);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  position: relative;
}
.card:nth-child(1) .card-top { background: var(--pink); }
.card:nth-child(2) .card-top { background: var(--yellow); }
.card:nth-child(3) .card-top { background: var(--cobalt); color: #fff; }
.card-top .num {
  font-family: var(--display);
  font-size: 34px;
  font-weight: 600;
  letter-spacing: -0.03em;
}
.card-top .cup-icon { width: 58px; height: 58px; transform: rotate(4deg); }
.card-body { padding: 16px 17px 18px; display: flex; flex-direction: column; flex: 1; }
.card .origin {
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #6B5E50;
}
.card h3 {
  font-family: var(--display);
  font-size: 28px;
  font-weight: 600;
  line-height: 1.05;
  letter-spacing: -0.02em;
  margin-top: 3px;
}
.card .notes {
  font-size: 12px;
  line-height: 1.5;
  color: #4B4245;
  margin-top: 8px;
}
.card .blurb { font-size: 10px; line-height: 1.55; color: #7A6B5D; margin-top: 8px; }
.card-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: 16px;
  padding-top: 13px;
  border-top: 2px dashed rgba(35, 31, 32, 0.26);
}
.price { font-family: var(--display); font-size: 25px; font-weight: 600; line-height: 1; }
.price small {
  display: block;
  font-family: var(--sans);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #6B5E50;
  margin-top: 2px;
}
.shop-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: var(--ink);
  color: var(--cream);
  border-radius: 999px;
  padding: 7px 12px;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.05em;
  transition: transform 200ms var(--spring), background-color 200ms ease;
}
.card:hover .shop-pill { background: var(--pink); color: var(--ink); transform: rotate(-3deg); }

.brew { background: var(--cobalt); padding-block: 48px 54px; color: #fff; }
.brew .wrap { position: relative; }
.brew-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 24px;
}
.brew .kicker { color: var(--yellow); }
.brew h2 { color: #fff; }
.brew .head-meta { background: var(--yellow); color: var(--ink); border-color: var(--ink); transform: rotate(-2deg); }
.steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.step {
  background: var(--cream-light);
  color: var(--ink);
  border: var(--outline);
  border-radius: 18px;
  padding: 15px 15px 17px;
  box-shadow: 4px 5px 0 var(--ink);
  transition: transform 220ms var(--spring), box-shadow 220ms var(--spring);
}
.step:nth-child(2) { transform: rotate(1.2deg); }
.step:nth-child(3) { transform: rotate(-1deg); }
.step:nth-child(4) { transform: rotate(0.8deg); }
.step:hover { transform: rotate(0) translateY(-4px); box-shadow: 6px 8px 0 var(--ink); }
.step-no {
  display: inline-grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border: 2px solid var(--ink);
  border-radius: 50%;
  background: var(--pink);
  font-family: var(--display);
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 18px;
}
.step:nth-child(2) .step-no { background: var(--yellow); }
.step:nth-child(3) .step-no { background: var(--mint); }
.step:nth-child(4) .step-no { background: var(--cobalt-soft); }
.step h3 {
  font-family: var(--display);
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.01em;
  margin-bottom: 2px;
}
.step p { font-size: 11px; line-height: 1.55; color: #4B4245; }

.subscribe { padding-block: 46px 54px; }
.sub-panel {
  position: relative;
  background: var(--pink);
  border: var(--outline);
  border-radius: 28px;
  box-shadow: 8px 9px 0 var(--ink);
  padding: 34px 38px;
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(280px, 0.75fr);
  gap: 34px;
  align-items: center;
  overflow: hidden;
}
.sub-panel .kicker { color: var(--ink); }
.sub-panel h2 { font-size: clamp(32px, 3.8vw, 48px); max-width: 20ch; position: relative; z-index: 1; }
.sub-panel p { font-size: 13px; font-weight: 600; line-height: 1.65; color: #3B2A30; max-width: 34ch; margin-bottom: 18px; }
.btn-cream { background: var(--cream-light); width: 100%; }
.sub-sun {
  position: absolute;
  right: -40px;
  top: -60px;
  width: 220px;
  height: 220px;
  opacity: 0.9;
  pointer-events: none;
}
.sub-panel > div { position: relative; z-index: 1; }

.footer { background: var(--ink); color: var(--cream); padding-block: 40px 24px; border-radius: 32px 32px 0 0; margin-top: 8px; }
.footer-top {
  display: grid;
  grid-template-columns: 1.2fr 1fr 0.8fr;
  gap: 38px;
  padding-bottom: 26px;
  border-bottom: 1px solid rgba(255, 243, 214, 0.2);
}
.footer .brand-word { font-size: 34px; color: var(--cream); }
.footer .brand-mark { box-shadow: 3px 3px 0 var(--cream); }
.footer-brand p { font-size: 11px; line-height: 1.8; color: #BDB2A6; margin-top: 12px; }
.footer-col .label {
  display: inline-block;
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--yellow);
  margin-bottom: 8px;
}
.footer-col p:last-child { font-size: 11px; line-height: 1.7; color: #BDB2A6; max-width: 42ch; }
.footer nav { margin-top: 22px; }
.footer nav ul { flex-wrap: wrap; gap: 6px 18px; }
.footer nav a { padding: 0; border-radius: 0; color: var(--cream); font-size: 10px; }
.footer nav a:hover { background: none; color: var(--yellow); }
.legal {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding-top: 14px;
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #8E8378;
}

@media (max-width: 1060px) {
  .wrap { width: min(100% - 64px, 1280px); }
  .hero .wrap { grid-template-columns: minmax(0, 1.08fr) minmax(320px, 0.92fr); gap: 24px; }
  .header-cta { display: none; }
  .badge-season { width: 82px; height: 82px; font-size: 12px; }
}

@media (max-width: 860px) {
  .hero .wrap { grid-template-columns: 1fr; }
  .hero-art { max-width: 460px; margin-inline: auto; width: 100%; }
  .doodle-star { left: auto; right: 10px; top: 30px; }
  .cards { grid-template-columns: 1fr; gap: 24px; }
  .card { flex-direction: row; }
  .card:nth-child(1), .card:nth-child(2), .card:nth-child(3) { transform: rotate(0); }
  .card-top { width: 150px; height: auto; flex-direction: column; justify-content: center; gap: 6px; padding: 14px; border-bottom: 0; border-right: var(--outline); flex: none; }
  .card:nth-child(3) .card-top { border-right-color: var(--ink); }
  .card-body { flex: 1; }
  .card .blurb { max-width: 50ch; }
  .brew-head { flex-direction: column; align-items: flex-start; gap: 12px; }
  .steps { grid-template-columns: 1fr 1fr; }
  .sub-panel { grid-template-columns: 1fr; gap: 22px; }
  .footer-top { grid-template-columns: 1fr 1fr; }
}

@media (max-width: 680px) {
  .wrap { width: calc(100% - 36px); }
  .masthead { padding-block: 12px; }
  .masthead .wrap { gap: 10px; }
  .brand-word { font-size: 25px; }
  .brand-mark { width: 35px; height: 35px; border-radius: 10px; }
  .nav-pill { width: 100%; border-radius: 16px; padding: 5px; }
  nav ul { justify-content: space-between; }
  nav a { padding: 7px 8px; font-size: 10px; }
  .hero { padding-block: 16px 34px; }
  h1 { font-size: clamp(39px, 11.2vw, 54px); line-height: 1.16; }
  h1 .hl { padding: 0 7px 2px; border-radius: 12px; }
  .hero-copy .lede { font-size: 14px; margin-top: 18px; }
  .actions { flex-direction: column; align-items: stretch; }
  .btn { width: 100%; }
  .hero-tags { margin-top: 20px; }
  .art-stage { border-radius: 22px; box-shadow: 6px 7px 0 var(--ink); }
  .badge-season { width: 72px; height: 72px; font-size: 10px; left: 10px; top: 4px; }
  .badge-fresh { right: 0; bottom: 46px; font-size: 9px; padding: 7px 10px; }
  .doodle { display: none; }
  .section { padding-block: 30px 42px; }
  .section-head { flex-direction: column; align-items: flex-start; gap: 12px; }
  .head-meta { white-space: normal; align-self: flex-start; }
  .card { flex-direction: column; }
  .card-top { width: 100%; height: 82px; flex-direction: row; justify-content: space-between; border-right: 0; border-bottom: var(--outline); }
  .brew { padding-block: 34px 40px; }
  .steps { grid-template-columns: 1fr; gap: 12px; }
  .step:nth-child(2), .step:nth-child(3), .step:nth-child(4) { transform: rotate(0); }
  .step-no { margin-bottom: 10px; }
  .sub-panel { padding: 24px 20px; border-radius: 22px; box-shadow: 6px 7px 0 var(--ink); }
  .sub-sun { width: 160px; height: 160px; top: -50px; right: -50px; }
  .footer { border-radius: 24px 24px 0 0; }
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
    return (
        f'<span class="line">{copy.headline_lines[0]}</span> '
        f'<span class="line"><span class="hl">{copy.headline_lines[1]}</span></span>'
    )


def _cup_icon() -> str:
    return """
<svg class="cup-icon" viewBox="0 0 64 64" aria-hidden="true">
  <path d="M14 25h29v13a11 11 0 0 1-11 11h-7a11 11 0 0 1-11-11V25Z" fill="#FFFBF0" stroke="#231F20" stroke-width="3"/>
  <path d="M43 29h4a6 6 0 0 1 0 12h-4" fill="none" stroke="#231F20" stroke-width="3"/>
  <path d="M22 18c0-3 3-3 3-6M31 18c0-3 3-3 3-6M40 18c0-3 3-3 3-6" fill="none" stroke="#231F20" stroke-width="2.6" stroke-linecap="round"/>
  <ellipse cx="28" cy="29" rx="12" ry="5" fill="#231F20"/>
</svg>"""


def _cards(copy: Copy) -> str:
    return ''.join(
        f"""
        <a class="card" href="#" aria-label="{coffee.place} — {coffee.price}">
          <div class="card-top">
            <span class="num" aria-hidden="true">{coffee.index}</span>
            {_cup_icon()}
          </div>
          <div class="card-body">
            <p class="origin">{coffee.country} · {coffee.process}</p>
            <h3>{coffee.name}</h3>
            <p class="notes">{coffee.notes}</p>
            <p class="blurb">{coffee.blurb}</p>
            <div class="card-foot">
              <p class="price">{coffee.price}<small>{coffee.roast}</small></p>
              <span class="shop-pill" aria-hidden="true">{copy.nav[0]} →</span>
            </div>
          </div>
        </a>"""
        for coffee in copy.coffees
    )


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
<svg viewBox="0 0 480 430" role="img" aria-label="{coffee.place}: {coffee.notes}">
  <title>A coffee cup, beans and a bag in bright color blocks</title>
  <rect width="480" height="430" fill="#FFD3DF"/>
  <circle cx="374" cy="92" r="74" fill="#FFD23F"/>
  <path d="M34 430V204c0-72 48-118 114-118s114 46 114 118v226Z" fill="#2B4EFF" opacity="0.95"/>
  <path d="M296 430c0-56 38-96 92-96s92 40 92 96Z" fill="#B7E4CE"/>
  <g stroke="#231F20" stroke-width="4" fill="none" stroke-linecap="round">
    <path d="M74 88c12-16 30-16 42 0"/>
    <path d="M96 62c6-8 14-8 20 0"/>
    <path d="M400 234c8-10 18-10 26 0"/>
    <path d="M414 254c6-7 14-7 20 0"/>
  </g>
  <g transform="translate(90 178) rotate(-4 150 130)">
    <ellipse cx="150" cy="246" rx="122" ry="24" fill="#231F20"/>
    <ellipse cx="150" cy="240" rx="112" ry="19" fill="#FFF3D6" stroke="#231F20" stroke-width="4"/>
    <path d="M72 100h156v78a54 54 0 0 1-54 54h-48a54 54 0 0 1-54-54v-78Z" fill="#FFFBF0" stroke="#231F20" stroke-width="5"/>
    <path d="M228 118h18a30 30 0 0 1 0 60h-18" fill="#FF5C8A" stroke="#231F20" stroke-width="5"/>
    <ellipse cx="150" cy="104" rx="78" ry="17" fill="#FF5C8A" stroke="#231F20" stroke-width="5"/>
    <path d="M110 66c0-12 12-12 12-24M150 62c0-12 12-12 12-24M190 66c0-12 12-12 12-24" fill="none" stroke="#231F20" stroke-width="5" stroke-linecap="round"/>
  </g>
  <g transform="translate(356 268) rotate(5)">
    <path d="M0 0h74l8 92a10 10 0 0 1-10 11H2a10 10 0 0 1-10-11L0 0Z" fill="#FFD23F" stroke="#231F20" stroke-width="4"/>
    <rect x="9" y="26" width="56" height="48" rx="5" fill="#FFFBF0" stroke="#231F20" stroke-width="3"/>
    <text x="37" y="46" text-anchor="middle" font-family="'Fredoka', sans-serif" font-size="12" fill="#231F20">Morrow</text>
    <text x="37" y="58" text-anchor="middle" font-family="'Nunito', sans-serif" font-size="4.5" letter-spacing="0.8" fill="#231F20">COFFEE</text>
    <path d="M22 64c4-4 8-4 12 0c-4 4-8 4-12 0Z" fill="#FF5C8A"/>
    <path d="M38 64c4-4 8-4 12 0c-4 4-8 4-12 0Z" fill="#FF5C8A"/>
  </g>
  <g fill="#231F20" stroke="#231F20" stroke-width="3">
    <ellipse cx="74" cy="344" rx="13" ry="18" transform="rotate(-26 74 344)"/>
    <ellipse cx="112" cy="372" rx="11" ry="16" transform="rotate(18 112 372)"/>
    <ellipse cx="58" cy="384" rx="10" ry="15" transform="rotate(-8 58 384)"/>
  </g>
  <g fill="#FF5C8A" stroke="#231F20" stroke-width="2">
    <path d="M400 154l4 12 12 4-12 4-4 12-4-12-12-4 12-4Z"/>
    <path d="M330 332l3 9 9 3-9 3-3 9-3-9-9-3 9-3Z"/>
  </g>
  <g fill="none" stroke="#FFF3D6" stroke-width="3" stroke-linecap="round" opacity="0.6">
    <path d="M52 260c10-6 20-6 30 0"/>
    <path d="M54 274c10-6 20-6 30 0"/>
  </g>
</svg>"""


def render(lang: str) -> str:
    copy = copy_for(lang)
    body = f"""
<a class="skip" href="#main">{copy.skip}</a>

<header class="masthead">
  <div class="wrap">
    <a class="brand" href="#main" aria-label="{copy.footer_brand}">
      <span class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="#231F20" stroke-width="2.2" stroke-linecap="round">
          <path d="M5 9h11v6a5 5 0 0 1-5 5H10a5 5 0 0 1-5-5V9Z" fill="#FFF3D6"/>
          <path d="M16 10h2a3 3 0 0 1 0 6h-2"/>
          <path d="M8 6c0-2 2-2 2-3M12.5 6c0-2 2-2 2-3"/>
        </svg>
      </span>
      <span class="brand-word">Morrow<small>Coffee Roasters</small></span>
    </a>
    <div class="nav-pill">{_nav(copy)}</div>
    <a class="header-cta" href="#harvest">{copy.nav[0]} <span aria-hidden="true">→</span></a>
  </div>
</header>

<main id="main">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap">
      <svg class="doodle doodle-star" viewBox="0 0 60 60" aria-hidden="true">
        <path d="M30 3l6 18 19 1-15 12 5 19-15-11-16 11 5-19L4 22l19-1Z" fill="#FFD23F" stroke="#231F20" stroke-width="3" stroke-linejoin="round"/>
      </svg>
      <svg class="doodle doodle-squiggle" viewBox="0 0 100 50" aria-hidden="true">
        <path d="M4 34c14-28 26 16 40-6s24 8 36-14" fill="none" stroke="#2B4EFF" stroke-width="5" stroke-linecap="round"/>
      </svg>
      <div class="hero-copy">
        <p class="eyebrow"><span class="dot" aria-hidden="true"></span>{copy.eyebrow}</p>
        <h1 id="hero-title" aria-label="{copy.headline}">{_headline(copy)}</h1>
        <p class="lede">{copy.subhead}</p>
        <div class="actions">
          <a class="btn btn-pink" href="#harvest">{copy.cta_primary} <span aria-hidden="true">→</span></a>
          <a class="btn btn-yellow" href="#subscribe">{copy.cta_secondary}</a>
        </div>
        <ul class="hero-tags">
          {''.join(f'<li>{item}</li>' for item in copy.hero_meta)}
        </ul>
      </div>
      <div class="hero-art">
        <div class="art-stage">
          {_hero_art(copy)}
        </div>
        <span class="badge badge-season" aria-hidden="true">{copy.season_label.replace(' ', '<br>')}</span>
        <span class="badge badge-fresh" aria-hidden="true">{copy.footer_roasted}</span>
        <p class="art-note">{copy.notes_label}: {copy.coffees[0].notes}</p>
      </div>
    </div>
  </section>

  <section class="section" id="harvest" aria-labelledby="harvest-title">
    <div class="wrap">
      <div class="section-head">
        <div class="head-left">
          <span class="sticker-no" aria-hidden="true">01</span>
          <div>
            <p class="kicker">{copy.harvest_label} · {copy.season_label}</p>
            <h2 id="harvest-title">{copy.harvest_title}</h2>
          </div>
        </div>
        <p class="head-meta">{copy.harvest_kicker}</p>
      </div>
      <div class="cards">{_cards(copy)}</div>
    </div>
  </section>

  <section class="brew" id="brew" aria-labelledby="brew-title">
    <div class="wrap">
      <div class="brew-head">
        <div>
          <p class="kicker">02 — {copy.brew_label}</p>
          <h2 id="brew-title">{copy.brew_title}</h2>
        </div>
        <p class="head-meta">{copy.brew_kicker}</p>
      </div>
      <div class="steps">{_steps(copy)}</div>
    </div>
  </section>

  <section class="subscribe" id="subscribe" aria-labelledby="subscribe-title">
    <div class="wrap">
      <div class="sub-panel">
        <svg class="sub-sun" viewBox="0 0 220 220" aria-hidden="true">
          <circle cx="110" cy="110" r="62" fill="#FFD23F" stroke="#231F20" stroke-width="4"/>
          <g stroke="#231F20" stroke-width="4" stroke-linecap="round">
            <path d="M110 8v26M110 186v26M8 110h26M186 110h26M38 38l18 18M164 164l18 18M182 38l-18 18M56 164l-18 18"/>
          </g>
        </svg>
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
        <p class="brand-word">Morrow</p>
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
        preset_id='playful',
        copy=copy,
        css=CSS,
        body=body,
        fonts=FONTS,
        theme_color='#FFF3D6',
    )
