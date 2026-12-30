"""Preview for the Frosted Sunrise glass analytics dashboard prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'ink': '#1C1512',
    'muted': '#5C5049',
    'peach': '#FFD9A8',
    'coral': '#C93D0F',
    'coral_bright': '#F2521B',
    'amber': '#D98A24',
    'rose': '#C93B62',
    'green': '#0F6A31',
    'white': '#FFFFFF',
}

CSS = """
:root{
  --ink:#1C1512;--muted:#5C5049;--coral:#C93D0F;--coral-bright:#F2521B;--amber:#D98A24;--rose:#C93B62;--green:#0F6A31;--white:#FFFFFF;--pale-deep:#FFE4D1;--line:#E9D6C7;
    --body:system-ui,-apple-system,"Segoe UI",sans-serif;--mono:ui-monospace,"SFMono-Regular",Menlo,monospace;
  --fs-xs:12px;--fs-sm:13px;--fs-base:14px;--fs-md:16px;--fs-lg:18px;--fs-xl:22px;--fs-2xl:28px;--fs-3xl:36px;
  --r-sm:12px;--r-md:18px;--r-lg:26px;--r-pill:999px;
  --glass:rgba(255,255,255,.66);--glass-line:rgba(255,255,255,.9);--shadow:rgba(92,58,38,.15);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;min-height:100vh;color:var(--ink);font-family:var(--body);font-size:var(--fs-base);line-height:1.5;background:var(--pale-deep)}
.aurora{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;z-index:-1;pointer-events:none}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none}
button,input{font:inherit}
h1,h2,h3{margin:0;font-weight:700;letter-spacing:-.02em;line-height:1.15;overflow-wrap:anywhere}
h1{font-size:var(--fs-xl)}
h2{font-size:var(--fs-lg)}
h3{font-size:var(--fs-md)}
p{margin:0;color:var(--muted);overflow-wrap:anywhere}
.shell{display:grid;grid-template-columns:76px minmax(0,1fr);gap:14px;max-width:1440px;margin:0 auto;padding:14px;min-height:100vh}
.glass{background:var(--glass);border:1px solid var(--glass-line);border-radius:var(--r-lg);box-shadow:0 18px 44px var(--shadow);backdrop-filter:blur(22px) saturate(150%);-webkit-backdrop-filter:blur(22px) saturate(150%)}
.rail{position:sticky;top:14px;height:calc(100vh - 28px);padding:14px 0;display:flex;flex-direction:column;align-items:center;gap:10px}
.logo{width:46px;height:46px;border-radius:var(--r-md);background:var(--coral);display:flex;align-items:center;justify-content:center;color:var(--white);font-size:var(--fs-xl);font-weight:700;margin-bottom:10px}
.rail-item{width:46px;height:46px;border-radius:var(--r-md);display:flex;align-items:center;justify-content:center;color:var(--muted);font-size:var(--fs-lg);border:0;background:transparent;cursor:pointer;transition:background 150ms ease,color 150ms ease}
.rail-item:hover,.rail-item:focus-visible{background:rgba(255,255,255,.66);color:var(--ink)}
.rail-item.active{background:var(--coral);color:var(--white);box-shadow:0 8px 18px var(--shadow)}
.rail-spacer{flex:1}
.rail-avatar{width:40px;height:40px;border-radius:var(--r-pill);overflow:hidden;border:2px solid var(--white)}
.main{display:flex;flex-direction:column;gap:14px;min-width:0}
.topbar{position:sticky;top:14px;z-index:10;display:flex;align-items:center;gap:14px;padding:12px 16px;border-radius:var(--r-lg)}
.title-block{flex:1;min-width:0}
.title-block p{font-size:var(--fs-xs);color:var(--muted)}
.search{display:flex;align-items:center;gap:8px;padding:0 12px;min-height:44px;border-radius:var(--r-pill);background:rgba(255,255,255,.66);border:1px solid var(--glass-line);color:var(--muted);font-size:var(--fs-sm);min-width:200px}
.search input{border:0;background:transparent;outline:0;width:100%;color:var(--ink);font-size:var(--fs-sm);min-height:48px}
.search kbd{font-family:var(--mono);font-size:var(--fs-xs);border:1px solid var(--line);border-radius:6px;padding:2px 6px;color:var(--muted)}
.text-link{display:inline-flex;align-items:center;min-height:44px;padding:0 12px;border-radius:var(--r-pill);border:1px solid var(--glass-line);background:rgba(255,255,255,.66);color:var(--ink);font-size:var(--fs-sm);font-weight:600;cursor:pointer;white-space:nowrap}
.top-item{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;border-radius:var(--r-pill);border:1px solid var(--glass-line);background:rgba(255,255,255,.66);color:var(--ink);font-size:var(--fs-sm);font-weight:600;cursor:pointer;white-space:nowrap}
.top-item.accent{background:var(--coral);color:var(--white);border-color:var(--coral)}
.top-item .dot{width:8px;height:8px;border-radius:var(--r-pill);background:var(--coral-bright)}
.bell{position:relative;width:44px;height:44px;border-radius:var(--r-pill);display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--glass-line);background:rgba(255,255,255,.66);font-size:var(--fs-md);cursor:pointer}
.bell span{position:absolute;top:10px;right:11px;width:7px;height:7px;border-radius:var(--r-pill);background:var(--coral-bright)}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.kpi{padding:18px;border-radius:var(--r-md);min-width:0}
.kpi-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:14px}
.icon-chip{width:38px;height:38px;border-radius:var(--r-sm);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-md);background:color-mix(in srgb, var(--coral-bright) 14%, transparent);color:var(--coral)}
.icon-chip.amber{background:color-mix(in srgb, var(--amber) 16%, transparent);color:var(--muted)}
.icon-chip.rose{background:color-mix(in srgb, var(--rose) 14%, transparent);color:var(--rose)}
.icon-chip.green{background:color-mix(in srgb, var(--green) 12%, transparent);color:var(--green)}
.delta{font-size:var(--fs-xs);font-weight:700;padding:4px 8px;border-radius:var(--r-pill);background:color-mix(in srgb, var(--green) 12%, transparent);color:var(--green)}
.delta.down{background:color-mix(in srgb, var(--rose) 12%, transparent);color:var(--ink)}
.kpi-label{font-size:var(--fs-xs);color:var(--muted);text-transform:uppercase;letter-spacing:.08em;font-weight:600;margin-bottom:4px}
.kpi-value{font-family:var(--mono);font-size:var(--fs-2xl);font-weight:700;letter-spacing:-.04em;line-height:1.1}
.kpi-foot{display:flex;align-items:end;justify-content:space-between;gap:8px;margin-top:10px}
.kpi-foot p{font-size:var(--fs-xs)}
.row{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:14px}
.panel{padding:20px;border-radius:var(--r-md);min-width:0}
.panel-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin-bottom:14px}
.panel-head p{font-size:var(--fs-xs);color:var(--muted)}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:var(--fs-xs);color:var(--muted)}
.legend span{display:inline-flex;align-items:center;gap:6px}
.swatch{width:9px;height:9px;border-radius:var(--r-pill);display:inline-block;background:var(--coral)}
.swatch.amber{background:var(--amber)}
.chart-wrap{width:100%;overflow:hidden}
.chart-wrap svg{width:100%;height:auto;display:block}
.donut-wrap{display:flex;flex-direction:column;align-items:center;gap:14px}
.donut{width:172px;height:172px;position:relative}
.donut svg{width:100%;height:100%;display:block}
.donut-center{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.donut-center strong{font-family:var(--mono);font-size:var(--fs-xl);letter-spacing:-.03em}
.donut-center span{font-size:var(--fs-xs);color:var(--muted)}
.source-list{width:100%;list-style:none;margin:0;padding:0;display:grid;gap:8px}
.source-list li{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:var(--fs-sm);color:var(--muted)}
.source-list .name{display:inline-flex;align-items:center;gap:8px;color:var(--ink);font-weight:500}
.source-list strong{font-family:var(--mono);font-weight:600}
.table-wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;min-width:520px}
caption{text-align:left;font-size:var(--fs-xs);color:var(--muted);padding-bottom:8px}
th{text-align:left;font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:700;padding:8px 10px;border-bottom:1px solid var(--line)}
td{padding:10px;border-bottom:1px solid var(--line);font-size:var(--fs-sm);vertical-align:middle}
tr:last-child td{border-bottom:0}
.person{display:flex;align-items:center;gap:10px;min-width:170px}
.person img{width:34px;height:34px;border-radius:var(--r-pill);border:1px solid var(--glass-line)}
.person strong{display:block;font-weight:600;font-size:var(--fs-sm);line-height:1.25}
.person span{display:block;font-size:var(--fs-xs);color:var(--muted)}
.pill{display:inline-flex;align-items:center;gap:5px;padding:4px 9px;border-radius:var(--r-pill);font-size:var(--fs-xs);font-weight:700}
.pill.paid{background:color-mix(in srgb, var(--green) 12%, transparent);color:var(--green)}
.pill.pending{background:color-mix(in srgb, var(--amber) 16%, transparent);color:var(--ink)}
.pill.refund{background:color-mix(in srgb, var(--rose) 12%, transparent);color:var(--ink)}
.amount{text-align:right;font-family:var(--mono);font-weight:600;white-space:nowrap}
.goal{display:flex;flex-direction:column;gap:16px}
.goal-top{display:flex;align-items:center;gap:16px}
.ring{position:relative;width:104px;height:104px;flex:none}
.ring svg{width:100%;height:100%;display:block}
.ring span{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-size:var(--fs-lg);font-weight:700}
.goal-top h3{margin-bottom:4px}
.goal-top p{font-size:var(--fs-sm)}
.bars{display:grid;gap:12px}
.bar-row{display:grid;gap:5px}
.bar-label{display:flex;justify-content:space-between;gap:8px;font-size:var(--fs-xs);color:var(--muted)}
.bar-label strong{color:var(--ink);font-family:var(--mono)}
.bar{height:8px;border-radius:var(--r-pill);background:rgba(255,255,255,.66);overflow:hidden;border:1px solid rgba(255,255,255,.9)}
.bar i{display:block;height:100%;border-radius:var(--r-pill);background:var(--coral)}
.bar i.amber{background:var(--amber)}
.bar i.rose{background:var(--rose)}
@media (max-width:1080px){
  .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
  .row{grid-template-columns:minmax(0,1fr)}
  .search{min-width:140px}
}
@media (max-width:720px){
  .shell{grid-template-columns:minmax(0,1fr);padding:10px;gap:10px}
  .rail{display:none}
  .topbar{position:static;flex-wrap:wrap;padding:12px}
  .title-block{flex-basis:100%}
  .search{flex:1 1 100%;order:5;min-width:0;min-height:44px}
  .top-item,.bell{min-height:44px;min-width:44px}
  .kpis{grid-template-columns:minmax(0,1fr)}
  .panel{padding:16px}
  .chart-wrap{overflow-x:auto}
  .chart-wrap svg{min-width:520px}
  a,button,input{min-height:44px}
  a,button{min-width:44px}
}
"""


def _aurora() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1100" viewBox="0 0 1600 1100">'
        '<defs>'
        '<radialGradient id="a" cx="12%" cy="6%" r="62%"><stop offset="0" stop-color="#FFD9A8"/><stop offset="1" stop-color="#FFD9A8" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="b" cx="92%" cy="10%" r="58%"><stop offset="0" stop-color="#FF9D7A"/><stop offset="1" stop-color="#FF9D7A" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="c" cx="88%" cy="88%" r="56%"><stop offset="0" stop-color="#F7B267"/><stop offset="1" stop-color="#F7B267" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="d" cx="8%" cy="86%" r="58%"><stop offset="0" stop-color="#FF8FA0"/><stop offset="1" stop-color="#FF8FA0" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="e" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF2E6"/><stop offset=".55" stop-color="#FFE4D1"/><stop offset="1" stop-color="#FFD9A8"/></linearGradient>'
        '</defs>'
        '<rect width="1600" height="1100" fill="url(#e)"/>'
        '<rect width="1600" height="1100" fill="url(#a)"/>'
        '<rect width="1600" height="1100" fill="url(#b)"/>'
        '<rect width="1600" height="1100" fill="url(#c)"/>'
        '<rect width="1600" height="1100" fill="url(#d)"/>'
        '<circle cx="340" cy="140" r="190" fill="#F2521B" opacity=".13"/>'
        '<circle cx="1260" cy="760" r="230" fill="#F7B267" opacity=".16"/>'
        '</svg>'
    )


def _avatar(initials: str, bg: str, fg: str) -> str:
    return svg_uri(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">'
        f'<rect width="80" height="80" fill="{bg}"/>'
        f'<text x="40" y="50" font-family="system-ui,sans-serif" font-size="26" font-weight="700" fill="{fg}" text-anchor="middle">{initials}</text>'
        f'</svg>'
    )


def _spark(points: str, color: str) -> str:
    return (
        f'<svg viewBox="0 0 96 32" width="96" height="32" role="img" aria-label="Trend sparkline">'
        f'<path d="{points}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</svg>'
    )


def _chart() -> str:
    return (
        '<svg viewBox="0 0 760 300" role="img" aria-label="Revenue area chart for the last 30 days">'
        '<defs><linearGradient id="rev" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F2521B" stop-opacity=".34"/><stop offset="1" stop-color="#F2521B" stop-opacity="0"/></linearGradient></defs>'
        '<g stroke="var(--line)" stroke-width="1">'
        '<line x1="44" y1="40" x2="744" y2="40"/><line x1="44" y1="96" x2="744" y2="96"/><line x1="44" y1="152" x2="744" y2="152"/><line x1="44" y1="208" x2="744" y2="208"/><line x1="44" y1="250" x2="744" y2="250"/>'
        '</g>'
        '<g fill="#5C5049" font-family="system-ui,sans-serif" font-size="11">'
        '<text x="8" y="44">$40k</text><text x="8" y="100">$30k</text><text x="8" y="156">$20k</text><text x="8" y="212">$10k</text><text x="8" y="254">$0</text>'
        '<text x="60" y="284">1 Jun</text><text x="200" y="284">8 Jun</text><text x="340" y="284">15 Jun</text><text x="480" y="284">22 Jun</text><text x="620" y="284">30 Jun</text>'
        '</g>'
        '<path d="M60 210 C130 196 150 170 210 164 S310 178 370 142 S470 100 530 108 S640 62 720 48 L720 250 L60 250 Z" fill="url(#rev)"/>'
        '<path d="M60 210 C130 196 150 170 210 164 S310 178 370 142 S470 100 530 108 S640 62 720 48" fill="none" stroke="#C93D0F" stroke-width="3.5" stroke-linecap="round"/>'
        '<path d="M60 226 C130 218 170 210 230 204 S330 196 390 186 S500 172 560 158 S660 140 720 126" fill="none" stroke="#D98A24" stroke-width="2.5" stroke-dasharray="7 7" stroke-linecap="round"/>'
        '<circle cx="720" cy="48" r="7" fill="#FFFFFF" stroke="#C93D0F" stroke-width="4"/>'
        '<circle cx="530" cy="108" r="6" fill="#FFFFFF" stroke="#C93D0F" stroke-width="3.5"/>'
        '<g><rect x="604" y="16" width="102" height="32" rx="16" fill="#1C1512"/><text x="655" y="37" font-family="system-ui,sans-serif" font-size="12" font-weight="700" fill="#FFFFFF" text-anchor="middle">$38,420</text></g>'
        '</svg>'
    )


def _donut() -> str:
    return (
        '<svg viewBox="0 0 180 180" role="img" aria-label="Traffic source breakdown donut chart">'
        '<circle cx="90" cy="90" r="64" fill="none" stroke="var(--line)" stroke-width="22"/>'
        '<circle cx="90" cy="90" r="64" fill="none" stroke="#C93D0F" stroke-width="22" stroke-dasharray="181 402" stroke-dashoffset="0" transform="rotate(-90 90 90)"/>'
        '<circle cx="90" cy="90" r="64" fill="none" stroke="#D98A24" stroke-width="22" stroke-dasharray="96 402" stroke-dashoffset="-181" transform="rotate(-90 90 90)"/>'
        '<circle cx="90" cy="90" r="64" fill="none" stroke="#C93B62" stroke-width="22" stroke-dasharray="64 402" stroke-dashoffset="-277" transform="rotate(-90 90 90)"/>'
        '<circle cx="90" cy="90" r="64" fill="none" stroke="#5C5049" stroke-width="22" stroke-dasharray="49 402" stroke-dashoffset="-341" transform="rotate(-90 90 90)"/>'
        '</svg>'
    )


def _ring() -> str:
    return (
        '<svg viewBox="0 0 120 120" role="img" aria-label="Monthly goal progress ring at 78 percent">'
        '<circle cx="60" cy="60" r="48" fill="none" stroke="var(--line)" stroke-width="12"/>'
        '<circle cx="60" cy="60" r="48" fill="none" stroke="#C93D0F" stroke-width="12" stroke-linecap="round" stroke-dasharray="235 302" transform="rotate(-90 60 60)"/>'
        '</svg>'
    )


def render() -> str:
    p = P
    body = f"""
<img class="aurora" src="{_aurora()}" alt="" width="1600" height="1100" aria-hidden="true">
<div class="shell">
  <aside class="rail glass" aria-label="Workspace navigation">
    <a class="logo" href="#main" aria-label="Sunrise analytics home">☀</a>
    <button class="rail-item active" type="button" aria-label="Overview" aria-current="page">▦</button>
    <button class="rail-item" type="button" aria-label="Revenue">↗</button>
    <button class="rail-item" type="button" aria-label="Wallet">▤</button>
    <button class="rail-item" type="button" aria-label="Customers">◎</button>
    <button class="rail-item" type="button" aria-label="Invoices">▥</button>
    <span class="rail-spacer"></span>
    <button class="rail-item" type="button" aria-label="Settings">⚙</button>
    <button class="rail-item" type="button" aria-label="Help">?</button>
    <span class="rail-avatar">{img(_avatar('AM', '#F2521B', '#FFFFFF'), 'Ava Morgan avatar', 40, 40)}</span>
  </aside>
  <div class="main" id="main">
    <header class="topbar glass" data-purl-section="header">
      <div class="title-block"><h1>Overview</h1><p>Good morning, Ava. Here is what moved this month.</p></div>
      <label class="search"><span aria-hidden="true">⌕</span><input type="search" placeholder="Search reports, customers..." aria-label="Search reports and customers"><kbd>⌘K</kbd></label>
      <button class="top-item" type="button">▦ Last 30 days</button>
      <button class="bell" type="button" aria-label="Notifications"><span aria-hidden="true">●</span>◔</button>
      <button class="top-item cta-new" type="button">＋ New report</button>
    </header>
    <main>
      <section class="kpis" data-purl-section="kpis" aria-label="Key performance indicators">
        <article class="kpi glass"><div class="kpi-head"><span class="icon-chip" aria-hidden="true">$</span><span class="delta">↑ 12.8%</span></div><p class="kpi-label">Total revenue</p><p class="kpi-value">$128.4k</p><div class="kpi-foot"><p>vs $113.8k last month</p>{_spark('M2 24 C14 22 18 12 30 14 S46 20 58 10 S78 6 94 3', p['coral'])}</div></article>
        <article class="kpi glass"><div class="kpi-head"><span class="icon-chip amber" aria-hidden="true">◎</span><span class="delta">↑ 8.2%</span></div><p class="kpi-label">Active customers</p><p class="kpi-value">4,812</p><div class="kpi-foot"><p>+364 new this month</p>{_spark('M2 22 C16 20 22 18 32 16 S48 18 60 11 S80 8 94 5', p['amber'])}</div></article>
        <article class="kpi glass"><div class="kpi-head"><span class="icon-chip rose" aria-hidden="true">↗</span><span class="delta down">↓ 2.4%</span></div><p class="kpi-label">Avg. order value</p><p class="kpi-value">$86.20</p><div class="kpi-foot"><p>vs $88.30 last month</p>{_spark('M2 8 C16 10 24 6 36 14 S54 10 66 18 S82 16 94 22', p['rose'])}</div></article>
        <article class="kpi glass"><div class="kpi-head"><span class="icon-chip green" aria-hidden="true">↺</span><span class="delta">↑ 1.9%</span></div><p class="kpi-label">Churn rate</p><p class="kpi-value">2.1%</p><div class="kpi-foot"><p>Lowest in 6 months</p>{_spark('M2 6 C14 8 22 12 34 12 S50 18 62 16 S80 22 94 20', p['green'])}</div></article>
      </section>
      <section class="row" data-purl-section="revenue">
        <article class="panel glass">
          <div class="panel-head"><div><h2>Revenue over time</h2><p>Daily gross volume, compared with last year</p></div><div class="legend"><span><i class="swatch"></i>This year</span><span><i class="swatch amber"></i>Last year</span></div></div>
          <div class="chart-wrap" tabindex="0" role="region" aria-label="Revenue chart">{_chart()}</div>
        </article>
        <article class="panel glass">
          <div class="panel-head"><div><h2>Traffic sources</h2><p>Sessions by channel</p></div></div>
          <div class="donut-wrap">
            <div class="donut">{_donut()}<div class="donut-center"><strong>48.2k</strong><span>sessions</span></div></div>
            <ul class="source-list">
              <li><span class="name"><i class="swatch"></i>Organic search</span><strong>45%</strong></li>
              <li><span class="name"><i class="swatch amber"></i>Direct</span><strong>24%</strong></li>
              <li><span class="name"><i class="swatch" style="background:#C93B62"></i>Referral</span><strong>16%</strong></li>
              <li><span class="name"><i class="swatch" style="background:#5C5049"></i>Social</span><strong>15%</strong></li>
            </ul>
          </div>
        </article>
      </section>
      <section class="row" data-purl-section="transactions">
        <article class="panel glass">
          <div class="panel-head"><div><h2>Recent transactions</h2><p>Latest payments across all plans</p></div><button class="text-link" type="button">View all →</button></div>
          <div class="table-wrap" tabindex="0" role="region" aria-label="Recent transactions table">
            <table>
              <caption>Transactions from the last 30 days</caption>
              <thead><tr><th scope="col">Customer</th><th scope="col">Plan</th><th scope="col">Date</th><th scope="col">Status</th><th scope="col" class="amount">Amount</th></tr></thead>
              <tbody>
                <tr><td><div class="person">{img(_avatar('NL', '#FFD9A8', '#1C1512'), 'Nora Lee avatar', 34, 34)}<div><strong>Nora Lee</strong><span>nora@northwind.co</span></div></div></td><td>Studio</td><td>Jun 28</td><td><span class="pill paid">Paid</span></td><td class="amount">$240.00</td></tr>
                <tr><td><div class="person">{img(_avatar('JM', '#FFD9A8', '#1C1512'), 'Jonas Meyer avatar', 34, 34)}<div><strong>Jonas Meyer</strong><span>jonas@cobalt.dev</span></div></div></td><td>Atelier</td><td>Jun 27</td><td><span class="pill pending">Pending</span></td><td class="amount">$790.00</td></tr>
                <tr><td><div class="person">{img(_avatar('PK', '#FFD9A8', '#1C1512'), 'Priya Kapoor avatar', 34, 34)}<div><strong>Priya Kapoor</strong><span>priya@atlas.studio</span></div></div></td><td>Sketch</td><td>Jun 27</td><td><span class="pill paid">Paid</span></td><td class="amount">$0.00</td></tr>
                <tr><td><div class="person">{img(_avatar('TL', '#FFD9A8', '#1C1512'), 'Theo Laurent avatar', 34, 34)}<div><strong>Theo Laurent</strong><span>theo@mercato.fr</span></div></div></td><td>Studio</td><td>Jun 26</td><td><span class="pill refund">Refund</span></td><td class="amount">-$240.00</td></tr>
                <tr><td><div class="person">{img(_avatar('MS', '#FFD9A8', '#1C1512'), 'Mira Sato avatar', 34, 34)}<div><strong>Mira Sato</strong><span>mira@loop.tools</span></div></div></td><td>Studio</td><td>Jun 25</td><td><span class="pill paid">Paid</span></td><td class="amount">$240.00</td></tr>
              </tbody>
            </table>
          </div>
        </article>
        <article class="panel glass goal">
          <div class="panel-head" style="margin-bottom:0"><div><h2>Monthly goal</h2><p>June revenue target</p></div></div>
          <div class="goal-top"><div class="ring">{_ring()}<span>78%</span></div><div><h3>$128.4k of $165k</h3><p>$36.6k left to reach the team target.</p></div></div>
          <div class="bars">
            <div class="bar-row"><div class="bar-label"><span>New business</span><strong>$82k</strong></div><div class="bar"><i style="width:84%"></i></div></div>
            <div class="bar-row"><div class="bar-label"><span>Expansion</span><strong>$31k</strong></div><div class="bar"><i class="amber" style="width:64%"></i></div></div>
            <div class="bar-row"><div class="bar-label"><span>Renewals</span><strong>$15k</strong></div><div class="bar"><i class="rose" style="width:38%"></i></div></div>
          </div>
        </article>
      </section>
    </main>
  </div>
</div>
"""
    css = CSS
    return document(
        title='Frosted Sunrise — Glass analytics',
        description='A warm glassmorphism analytics dashboard with sunrise aurora, KPI cards, revenue chart, traffic donut and recent transactions.',
        lang='en',
        css=css,
        body=body,
        theme_color='#FFE4D1',
    )
