"""Retro terminal preset — phosphor green, amber alerts, CRT scanlines."""

from __future__ import annotations

from .content import Copy, copy_for, document

FONTS = (
    '<link href="https://fonts.googleapis.com/css2?'
    'family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">'
)

ASCII_CUP = r"""
          )  (        )  (
         (    )      (    )
          )  (        )  (
          ______________
         /              \
        |   MORROW 04    |
        |    ~  ~  ~     |
         \              /
          \            /
           \          /
            \________/
          ___|      |___
         |___|      |___|
"""

CSS = """
:root {
  --bg: #0B0F0A;
  --panel: #0F150D;
  --panel-2: #121A0F;
  --green: #8DFF6A;
  --green-dim: #6FBF57;
  --green-deep: #3F7A33;
  --amber: #FFB000;
  --ink: #050704;
  --muted: #7E9B72;
  --line: rgba(141, 255, 106, 0.28);
  --line-soft: rgba(141, 255, 106, 0.13);
  --mono: 'IBM Plex Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
}
html { scroll-behavior: smooth; }
body {
  background: var(--bg);
  color: var(--green);
  font-family: var(--mono);
  font-size: 14px;
  line-height: 1.6;
  overflow-x: clip;
  text-shadow: 0 0 18px rgba(141, 255, 106, 0.16);
}
.scan {
  position: fixed;
  inset: 0;
  z-index: 70;
  pointer-events: none;
  background: repeating-linear-gradient(
    to bottom,
    rgba(0, 0, 0, 0.16) 0,
    rgba(0, 0, 0, 0.16) 1px,
    transparent 1px,
    transparent 3px
  );
  opacity: 0.55;
}
.vignette {
  position: fixed;
  inset: 0;
  z-index: 69;
  pointer-events: none;
  background: radial-gradient(ellipse at 50% 45%, transparent 50%, rgba(0, 0, 0, 0.5) 100%);
}
a { text-decoration: none; }
ul, ol { margin: 0; padding: 0; list-style: none; }
h1, h2, h3, p { margin: 0; }
.wrap { width: min(100% - 80px, 1360px); margin-inline: auto; }
.skip { background: var(--amber); color: var(--ink); font-family: var(--mono); border: 1px solid var(--amber); }
a:focus-visible, button:focus-visible {
  outline: 1px solid var(--amber);
  outline-offset: 3px;
  box-shadow: 0 0 0 4px rgba(255, 176, 0, 0.22);
}
::selection { background: var(--green); color: var(--bg); text-shadow: none; }

.statusbar {
  border-bottom: 1px solid var(--line);
  background: #070A06;
  font-size: 9px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
}
.statusbar .wrap {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  min-height: 32px;
}
.statusbar b { color: var(--green); font-weight: 500; }
.statusbar .live { color: var(--amber); display: inline-flex; align-items: center; gap: 7px; }
.statusbar .live::before {
  content: "";
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--amber);
  box-shadow: 0 0 8px var(--amber);
  animation: pulse 1.6s steps(2, end) infinite;
}
@keyframes pulse { 50% { opacity: 0.2; } }

.masthead { border-bottom: 1px solid var(--line); background: var(--bg); }
.masthead .wrap {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  min-height: 80px;
}
.brand { display: flex; align-items: center; gap: 14px; }
.brand-glyph {
  width: 36px;
  height: 36px;
  border: 1px solid var(--green);
  display: grid;
  place-items: center;
  color: var(--amber);
  font-size: 13px;
  box-shadow: 0 0 12px rgba(141, 255, 106, 0.22), inset 0 0 12px rgba(141, 255, 106, 0.1);
  flex: none;
}
.brand-name {
  font-size: 21px;
  font-weight: 600;
  letter-spacing: 0.26em;
  line-height: 1;
  color: var(--green);
}
.brand-sub {
  display: block;
  margin-top: 5px;
  font-size: 7px;
  letter-spacing: 0.26em;
  text-transform: uppercase;
  color: var(--muted);
}
nav ul { display: flex; align-items: center; gap: 4px; flex-wrap: wrap; }
nav a {
  display: inline-block;
  color: var(--green-dim);
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  padding: 8px 10px;
  border: 1px solid transparent;
  transition: color 120ms linear, border-color 120ms linear, background-color 120ms linear;
}
nav a::before { content: "["; color: var(--green-deep); margin-right: 4px; }
nav a::after { content: "]"; color: var(--green-deep); margin-left: 4px; }
nav a:hover { color: var(--ink); background: var(--green); border-color: var(--green); text-shadow: none; }
nav a:hover::before, nav a:hover::after { color: var(--ink); }
.header-tag {
  font-size: 9px;
  letter-spacing: 0.12em;
  color: var(--amber);
  border: 1px solid rgba(255, 176, 0, 0.45);
  padding: 6px 8px;
  white-space: nowrap;
}

.hero { padding-block: 30px 42px; }
.terminal {
  border: 1px solid var(--line);
  background: var(--panel);
  box-shadow: 0 0 0 1px rgba(141, 255, 106, 0.05), 0 0 34px rgba(141, 255, 106, 0.08);
  position: relative;
}
.terminal::before {
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: linear-gradient(180deg, rgba(141, 255, 106, 0.035), transparent 30%);
}
.term-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  border-bottom: 1px solid var(--line);
  background: #0A0E08;
  padding: 7px 12px;
  font-size: 9px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
}
.term-bar .dots { display: inline-flex; gap: 5px; margin-right: 2px; }
.term-bar .dots i {
  width: 6px;
  height: 6px;
  border: 1px solid var(--green-deep);
  display: inline-block;
}
.term-bar b { color: var(--green); font-weight: 500; }
.term-bar .amber { color: var(--amber); }
.term-body {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(320px, 0.85fr);
}
.term-copy { padding: 28px 30px 26px; min-width: 0; }
.prompt {
  font-size: 10px;
  color: var(--muted);
  margin-bottom: 18px;
  letter-spacing: 0.02em;
}
.prompt b { color: var(--amber); font-weight: 400; }
.prompt::after {
  content: "█";
  color: var(--green);
  margin-left: 5px;
  animation: blink 1.1s steps(2, end) infinite;
}
@keyframes blink { 50% { opacity: 0; } }
.eyebrow {
  display: inline-block;
  border: 1px solid var(--line);
  padding: 4px 8px;
  font-size: 9px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--amber);
  margin-bottom: 18px;
}
h1 {
  font-family: var(--mono);
  font-size: clamp(30px, 4.2vw, 56px);
  font-weight: 500;
  line-height: 1.12;
  letter-spacing: -0.035em;
  color: var(--green);
  overflow-wrap: break-word;
}
h1 .line { display: block; }
h1 .cursor {
  display: inline-block;
  width: 0.5em;
  height: 0.88em;
  background: var(--amber);
  margin-left: 6px;
  vertical-align: -0.06em;
  animation: blink 1.1s steps(2, end) infinite;
}
.sub {
  font-size: 12px;
  line-height: 1.75;
  color: #A8C79D;
  max-width: 48ch;
  margin-top: 18px;
  padding-left: 14px;
  border-left: 1px solid var(--green-deep);
}
.sub b { color: var(--green); font-weight: 400; }
.actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 22px; }
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 42px;
  padding: 10px 15px;
  border: 1px solid var(--green);
  background: transparent;
  color: var(--green);
  font-family: var(--mono);
  font-size: 10px;
  font-weight: 500;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  transition: background-color 120ms linear, color 120ms linear, box-shadow 120ms linear;
}
.btn:hover { background: var(--green); color: var(--ink); text-shadow: none; box-shadow: 0 0 18px rgba(141, 255, 106, 0.32); }
.btn-primary { background: var(--amber); border-color: var(--amber); color: var(--ink); text-shadow: none; }
.btn-primary:hover { background: transparent; color: var(--amber); box-shadow: 0 0 18px rgba(255, 176, 0, 0.28); }
.hero-foot {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 18px;
  margin-top: 22px;
  font-size: 8px;
  color: var(--muted);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.hero-foot span::before { content: "> "; color: var(--green-deep); }

.term-art {
  border-left: 1px dashed var(--line);
  padding: 20px 22px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 14px;
  background: var(--panel-2);
  min-width: 0;
}
.art-label {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  font-size: 8px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
}
.art-label b { color: var(--amber); font-weight: 400; }
.ascii-wrap {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 0;
}
pre.ascii {
  margin: 0;
  font-family: var(--mono);
  font-size: clamp(9px, 1.25vw, 12px);
  line-height: 1.16;
  color: var(--green);
  text-shadow: 0 0 8px rgba(141, 255, 106, 0.36);
  overflow: hidden;
}
.status-list { border-top: 1px dashed var(--line); padding-top: 10px; }
.status-list li {
  display: flex;
  gap: 8px;
  font-size: 8px;
  line-height: 1.9;
  color: var(--muted);
  letter-spacing: 0.02em;
  white-space: nowrap;
}
.status-list li b { color: var(--green); font-weight: 400; min-width: 42px; }
.status-list li span { color: var(--amber); }
.status-list li em { font-style: normal; color: #A8C79D; overflow: hidden; text-overflow: ellipsis; }
.term-foot {
  border-top: 1px solid var(--line);
  padding: 6px 12px;
  display: flex;
  justify-content: space-between;
  gap: 16px;
  font-size: 8px;
  color: var(--muted);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.term-foot b { color: var(--green); font-weight: 400; }

.divider {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  font-size: 9px;
  color: var(--muted);
  letter-spacing: 0.08em;
  overflow: hidden;
  white-space: nowrap;
}
.divider span { color: var(--amber); }
.divider::after {
  content: "";
  flex: 1;
  height: 1px;
  background: repeating-linear-gradient(90deg, var(--green-deep) 0 6px, transparent 6px 12px);
}

.section { padding-block: 38px 48px; }
.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  padding-bottom: 14px;
}
.kicker {
  font-size: 9px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--amber);
  margin-bottom: 7px;
}
h2 {
  font-size: clamp(24px, 2.8vw, 34px);
  font-weight: 500;
  line-height: 1.15;
  letter-spacing: -0.02em;
  color: var(--green);
}
.section-head .meta {
  font-size: 8px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
  text-align: right;
  white-space: nowrap;
  border: 1px solid var(--line-soft);
  padding: 5px 8px;
}
.harvest { border: 1px solid var(--line); }
.lots-head {
  display: grid;
  grid-template-columns: 42px minmax(130px, 1fr) minmax(210px, 1.5fr) minmax(120px, 0.8fr) 74px;
  gap: 16px;
  padding: 8px 12px;
  border-bottom: 1px solid var(--line);
  background: #0A0E08;
  font-size: 8px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
}
.lots-head span:last-child { text-align: right; }
.lot {
  display: grid;
  grid-template-columns: 42px minmax(130px, 1fr) minmax(210px, 1.5fr) minmax(120px, 0.8fr) 74px;
  gap: 16px;
  padding: 14px 12px;
  border-bottom: 1px solid var(--line-soft);
  align-items: center;
  color: var(--green);
  transition: background-color 120ms linear, color 120ms linear;
}
.lots li:last-child .lot { border-bottom: 0; }
.lot:hover { background: rgba(141, 255, 106, 0.09); }
.lot-index { font-size: 9px; color: var(--amber); letter-spacing: 0.04em; }
.lot-name { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.lot-name b { font-size: 15px; font-weight: 500; letter-spacing: 0.01em; }
.lot-name small { font-size: 8px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
.lot-notes { font-size: 10px; line-height: 1.5; color: #A8C79D; }
.lot-roast { font-size: 9px; color: var(--muted); }
.lot-price {
  text-align: right;
  font-size: 13px;
  color: var(--amber);
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}
.lot-price::after { content: " [ADD]"; font-size: 7px; color: var(--green-deep); }

.band { background: #080B07; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.band .wrap { padding-block: 36px 40px; }
.brew-grid {
  display: grid;
  grid-template-columns: minmax(0, 0.85fr) minmax(0, 1.15fr);
  gap: 40px;
  align-items: start;
}
.brew-copy .sub { margin-top: 14px; }
.brew-copy .cmd {
  margin-top: 20px;
  font-size: 9px;
  color: var(--muted);
  line-height: 1.9;
}
.brew-copy .cmd b { color: var(--amber); font-weight: 400; }
.steps { border-top: 1px solid var(--line); }
.step {
  display: grid;
  grid-template-columns: 34px 1fr;
  gap: 14px;
  padding: 12px 0;
  border-bottom: 1px dashed var(--line-soft);
}
.step-no { font-size: 9px; color: var(--amber); padding-top: 2px; }
.step h3 { font-size: 9px; font-weight: 500; letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted); margin-bottom: 2px; }
.step p { font-size: 11px; line-height: 1.55; color: var(--green); }
.step p::before { content: "> "; color: var(--green-deep); }

.subscribe { padding-block: 40px 46px; }
.sub-panel {
  border: 1px solid var(--amber);
  background: var(--amber);
  color: var(--ink);
  padding: 26px 28px;
  display: grid;
  grid-template-columns: minmax(0, 1.3fr) minmax(280px, 0.7fr);
  gap: 30px;
  align-items: center;
  box-shadow: 0 0 30px rgba(255, 176, 0, 0.16);
  position: relative;
  text-shadow: none;
}
.panel-tag {
  position: absolute;
  top: -9px;
  left: 18px;
  background: var(--amber);
  padding: 0 6px;
  font-size: 8px;
  letter-spacing: 0.14em;
  color: var(--ink);
}
.sub-panel .kicker { color: #5A3E00; margin-bottom: 6px; }
.sub-panel h2 { color: var(--ink); font-size: clamp(24px, 3vw, 38px); }
.sub-panel p { font-size: 10px; line-height: 1.7; color: #463000; max-width: 44ch; margin-bottom: 16px; }
.btn-ink {
  background: var(--ink);
  border-color: var(--ink);
  color: var(--amber);
  width: 100%;
}
.btn-ink:hover { background: transparent; color: var(--ink); box-shadow: none; border-color: var(--ink); }
.sub-panel a:focus-visible { outline-color: var(--ink); box-shadow: 0 0 0 4px rgba(5, 7, 4, 0.28); }

.footer { border-top: 1px solid var(--line); padding-block: 24px 18px; background: #070A06; }
.footer-top {
  display: grid;
  grid-template-columns: 1.2fr 1fr 0.8fr;
  gap: 32px;
  padding-bottom: 20px;
  border-bottom: 1px dashed var(--line-soft);
}
.footer .brand-name { font-size: 17px; }
.footer-brand p { font-size: 9px; line-height: 1.8; color: var(--muted); margin-top: 9px; }
.footer-col .label {
  font-size: 8px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--amber);
  margin-bottom: 6px;
}
.footer-col p:last-child { font-size: 9px; line-height: 1.7; color: var(--muted); max-width: 44ch; }
.footer-ascii {
  margin: 12px 0 0;
  font-size: 8px;
  color: var(--green-deep);
  letter-spacing: 0.04em;
  overflow: hidden;
  white-space: nowrap;
}
.legal {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding-top: 10px;
  font-size: 8px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #59704F;
}
.legal .cursor {
  display: inline-block;
  width: 0.5em;
  height: 1em;
  background: var(--green);
  vertical-align: -0.14em;
  margin-left: 4px;
  animation: blink 1.1s steps(2, end) infinite;
}

@media (max-width: 1080px) {
  .wrap { width: min(100% - 56px, 1360px); }
  .header-tag { display: none; }
  .term-body { grid-template-columns: minmax(0, 1.05fr) minmax(300px, 0.95fr); }
  .term-copy { padding: 24px 22px; }
  .term-art { padding: 16px; }
  .brew-grid { gap: 28px; }
  .lots-head, .lot { grid-template-columns: 36px minmax(110px, 1fr) minmax(180px, 1.4fr) minmax(100px, 0.8fr) 66px; gap: 12px; }
}

@media (max-width: 860px) {
  .term-body { grid-template-columns: 1fr; }
  .term-art { border-left: 0; border-top: 1px dashed var(--line); flex-direction: row; align-items: center; }
  .term-art .ascii-wrap { flex: 1.15; min-width: 0; }
  .status-list { flex: 0.85; border-top: 0; border-left: 1px dashed var(--line); padding-top: 0; padding-left: 14px; }
  .brew-grid { grid-template-columns: 1fr; }
  .subscribe .sub-panel { grid-template-columns: 1fr; gap: 20px; }
  .footer-top { grid-template-columns: 1fr 1fr; }
}

@media (max-width: 680px) {
  .wrap { width: calc(100% - 36px); }
  .statusbar .wrap { min-height: 28px; font-size: 7px; }
  .statusbar .mid { display: none; }
  .masthead .wrap { min-height: 0; padding-block: 14px; flex-wrap: wrap; gap: 10px; }
  .brand-name { font-size: 17px; letter-spacing: 0.2em; }
  .brand-sub { font-size: 6px; }
  nav { width: 100%; }
  nav ul { gap: 0; }
  nav a { font-size: 8px; padding: 6px 7px; }
  .hero { padding-block: 18px 30px; }
  .term-bar { font-size: 7px; padding: 5px 8px; }
  .term-bar .mid { display: none; }
  .term-copy { padding: 20px 16px 18px; }
  .prompt { font-size: 8px; margin-bottom: 14px; }
  .eyebrow { font-size: 7px; margin-bottom: 12px; }
  h1 { font-size: clamp(25px, 8.4vw, 38px); }
  .sub { font-size: 10px; margin-top: 14px; }
  .actions { flex-direction: column; }
  .btn { width: 100%; }
  .hero-foot { font-size: 7px; gap: 4px 12px; }
  .term-art { flex-direction: column; align-items: stretch; gap: 12px; padding: 14px; }
  pre.ascii { font-size: clamp(7px, 2.6vw, 9px); }
  .status-list { border-left: 0; border-top: 1px dashed var(--line); padding-left: 0; padding-top: 8px; }
  .term-foot { font-size: 7px; }
  .term-foot .mid { display: none; }
  .section { padding-block: 28px 34px; }
  .section-head { flex-direction: column; align-items: flex-start; gap: 10px; }
  .section-head .meta { text-align: left; white-space: normal; }
  .lots-head { display: none; }
  .lot {
    grid-template-columns: 30px 1fr auto;
    grid-template-areas:
      "idx name price"
      ". notes notes"
      ". roast roast";
    gap: 3px 10px;
    padding: 12px 10px;
    align-items: start;
  }
  .lot-index { grid-area: idx; padding-top: 2px; }
  .lot-name { grid-area: name; }
  .lot-name b { font-size: 13px; }
  .lot-notes { grid-area: notes; font-size: 9px; }
  .lot-roast { grid-area: roast; font-size: 8px; }
  .lot-price { grid-area: price; font-size: 11px; }
  .lot-price::after { content: ""; }
  .band .wrap { padding-block: 28px 32px; }
  .subscribe { padding-block: 28px 34px; }
  .sub-panel { padding: 20px 16px; }
  .footer-top { grid-template-columns: 1fr; gap: 20px; }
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
        f'<span class="line">{copy.headline_lines[1]}<span class="cursor" aria-hidden="true"></span></span>'
    )


def _lots(copy: Copy) -> str:
    return ''.join(
        f"""
        <li>
          <a class="lot" href="#" aria-label="{coffee.place} — {coffee.price}">
            <span class="lot-index">[{coffee.index}]</span>
            <span class="lot-name"><b>{coffee.name}</b><small>{coffee.country} · {copy.lot_label} {coffee.lot}</small></span>
            <span class="lot-notes">{coffee.notes}</span>
            <span class="lot-roast">{coffee.roast} / {coffee.altitude}</span>
            <span class="lot-price">{coffee.price}</span>
          </a>
        </li>"""
        for coffee in copy.coffees
    )


def _steps(copy: Copy) -> str:
    return ''.join(
        f"""
        <div class="step">
          <span class="step-no">[{i + 1:02d}]</span>
          <div>
            <h3>{label}</h3>
            <p>{text}</p>
          </div>
        </div>"""
        for i, (label, text) in enumerate(copy.brew_steps)
    )


def render(lang: str) -> str:
    copy = copy_for(lang)
    body = f"""
<a class="skip" href="#main">{copy.skip}</a>
<div class="scan" aria-hidden="true"></div>
<div class="vignette" aria-hidden="true"></div>

<div class="statusbar">
  <div class="wrap">
    <span><b>MORROW://ROASTERY</b> · {copy.footer_city.upper()}</span>
    <span class="mid">{copy.season_label.upper()} · v0.4.1</span>
    <span class="live">SYS_OK</span>
  </div>
</div>

<header class="masthead">
  <div class="wrap">
    <a class="brand" href="#main" aria-label="{copy.footer_brand}">
      <span class="brand-glyph" aria-hidden="true">M</span>
      <span class="brand-name">MORROW<span class="brand-sub">coffee_roasters</span></span>
    </a>
    {_nav(copy)}
    <span class="header-tag">PDX / 45.5N</span>
  </div>
</header>

<main id="main">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap">
      <div class="terminal">
        <div class="term-bar">
          <span><span class="dots" aria-hidden="true"><i></i><i></i><i></i></span> <b>morrow</b>://season_04</span>
          <span class="mid">~/harvest --show</span>
          <span class="amber">● LIVE</span>
        </div>
        <div class="term-body">
          <div class="term-copy">
            <p class="prompt">user@morrow:~$ ./harvest <b>--season=04</b> --show</p>
            <p class="eyebrow">{copy.eyebrow}</p>
            <h1 id="hero-title" aria-label="{copy.headline}">{_headline(copy)}</h1>
            <p class="sub"><b>&gt;</b> {copy.subhead}</p>
            <div class="actions">
              <a class="btn btn-primary" href="#harvest">{copy.cta_primary} <span aria-hidden="true">↵</span></a>
              <a class="btn" href="#subscribe">{copy.cta_secondary} <span aria-hidden="true">↵</span></a>
            </div>
            <div class="hero-foot">
              <span>{copy.shipping_note}</span><span>{copy.footer_roasted}</span><span>{copy.footer_city}</span>
            </div>
          </div>
          <div class="term-art">
            <div class="art-label"><span>FIG_01 // VISUAL</span><b>{copy.season_label.upper()}</b></div>
            <div class="ascii-wrap">
              <pre class="ascii" aria-hidden="true">{ASCII_CUP}</pre>
            </div>
            <ul class="status-list">
              <li><b>LOTS</b><em>{len(copy.coffees):02d} / {' · '.join(c.name.upper() for c in copy.coffees)}</em></li>
              <li><b>ROAST</b><em>{copy.footer_roasted.upper()} <span>●</span></em></li>
              <li><b>SHIP</b><em>{copy.shipping_note.upper()}</em></li>
            </ul>
          </div>
        </div>
        <div class="term-foot">
          <span>[F1] {copy.nav[0].upper()} &nbsp; [F2] {copy.nav[1].upper()} &nbsp; [F3] {copy.nav[2].upper()} &nbsp; [F4] {copy.nav[3].upper()}</span>
          <span class="mid">MEM 640K OK</span>
          <span>TTY0</span>
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="harvest" aria-labelledby="harvest-title">
    <div class="wrap">
      <div class="divider" aria-hidden="true"><span>├─ [ 01 ] ─ {copy.harvest_label.upper()} ────────────────────────────────────────────</span></div>
      <div class="section-head">
        <div>
          <p class="kicker">[ HARVEST.LOG ]</p>
          <h2 id="harvest-title">{copy.harvest_title}</h2>
        </div>
        <p class="meta">{copy.harvest_kicker}</p>
      </div>
      <div class="harvest">
        <div class="lots-head" aria-hidden="true">
          <span>ID</span><span>{copy.coffee_label}</span><span>{copy.notes_label}</span><span>{copy.roast_label}</span><span>{copy.price_label}</span>
        </div>
        <ul class="lots">{_lots(copy)}</ul>
      </div>
    </div>
  </section>

  <section class="band" id="brew" aria-labelledby="brew-title">
    <div class="wrap">
      <div class="divider" aria-hidden="true"><span>├─ [ 02 ] ─ {copy.brew_label.upper()} ────────────────────────────────────────────</span></div>
      <div class="brew-grid">
        <div class="brew-copy">
          <p class="kicker">[ BREW.SH ]</p>
          <h2 id="brew-title">{copy.brew_title}</h2>
          <p class="sub"><b>&gt;</b> {copy.brew_kicker}</p>
          <p class="cmd"><b>$</b> morrow brew --method pour-over --cup 01<br><b>&gt;</b> {copy.brew_steps[0][1]}</p>
        </div>
        <div class="steps">{_steps(copy)}</div>
      </div>
    </div>
  </section>

  <section class="subscribe" id="subscribe" aria-labelledby="subscribe-title">
    <div class="wrap">
      <div class="sub-panel">
        <span class="panel-tag" aria-hidden="true">[ {copy.subscription_label.upper()} ]</span>
        <div>
          <p class="kicker">[ SUBSCRIPTION.CFG ]</p>
          <h2 id="subscribe-title">{copy.subscription_title}</h2>
        </div>
        <div>
          <p>{copy.subscription_body}</p>
          <a class="btn btn-ink" href="#harvest">{copy.subscription_cta} <span aria-hidden="true">↵</span></a>
        </div>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <p class="brand-name">MORROW</p>
        <p>{copy.footer_brand} · {copy.footer_city}<br>{copy.footer_roasted}</p>
      </div>
      <div class="footer-col" id="story">
        <p class="label">{copy.nav[1].upper()}</p>
        <p>{copy.intro_note}</p>
      </div>
      <div class="footer-col" id="journal">
        <p class="label">{copy.nav[3].upper()}</p>
        <p>{copy.journal_note}</p>
      </div>
    </div>
    <p class="footer-ascii" aria-hidden="true">└──────────────────────────────────────────────────────────────────────────────────────────┘</p>
    <div class="legal">
      <span>© 2026 {copy.footer_brand} · EOF<span class="cursor" aria-hidden="true"></span></span>
      <span>{copy.season_label.upper()} / {copy.footer_city.upper()}</span>
    </div>
  </div>
</footer>
"""
    return document(
        preset_id='retro',
        copy=copy,
        css=CSS,
        body=body,
        fonts=FONTS,
        theme_color='#0B0F0A',
    )
