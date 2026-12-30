"""Preview for the July warm editorial week planner prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'ivory': '#FAF7F2',
    'white': '#FFFFFF',
    'ink': '#1A1714',
    'muted': '#5F564F',
    'line': '#E8E0D6',
    'terra': '#C4623D',
    'terra_ink': '#A84E2C',
    'sage': '#7A8B6F',
    'blue': '#7C93A8',
    'amber': '#C99A4E',
}

CSS = """
:root{
  --ivory:#FAF7F2;--white:#FFFFFF;--ink:#1A1714;--muted:#5F564F;--line:#E8E0D6;--terra:#C4623D;--terra-ink:#A84E2C;--sage:#7A8B6F;--blue:#7C93A8;--amber:#C99A4E;
  --display:Georgia,"Liberation Serif",serif;--body:system-ui,-apple-system,"Segoe UI",sans-serif;
  --fs-xs:12px;--fs-sm:13px;--fs-base:14px;--fs-md:16px;--fs-lg:18px;--fs-xl:22px;--fs-2xl:28px;--fs-3xl:34px;--fs-4xl:40px;
  --r-sm:8px;--r-md:12px;--r-day:18px;--r-pill:999px;
  --shadow:rgba(26,23,20,.1);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--ivory);color:var(--ink);font-family:var(--body);font-size:var(--fs-base);line-height:1.45}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none;display:inline-flex;align-items:center}
button,input{font:inherit}
h1,h2,h3{margin:0;font-family:var(--display);font-weight:600;letter-spacing:-.02em;line-height:1.1;overflow-wrap:anywhere}
h1{font-size:var(--fs-2xl)}
h2{font-size:var(--fs-lg)}
h3{font-size:var(--fs-base)}
p{margin:0;overflow-wrap:anywhere}
.topbar{position:sticky;top:0;z-index:30;background:rgba(250,247,242,.92);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.topbar-inner{display:flex;align-items:center;justify-content:space-between;gap:14px;min-height:68px;padding:8px 20px;max-width:1600px;margin:0 auto}
.top-left{display:flex;align-items:center;gap:12px;min-width:0}
.brand{display:inline-flex;align-items:center;gap:10px;min-height:44px}
.brand-mark{width:34px;height:34px;border-radius:var(--r-sm);background:var(--terra-ink);color:var(--white);display:inline-flex;align-items:center;justify-content:center;font-family:var(--display);font-size:var(--fs-lg);font-weight:700}
.month-title{display:flex;flex-direction:column;line-height:1.05}
.month-title span{font-size:var(--fs-xs);color:var(--muted);letter-spacing:.06em;text-transform:uppercase}
.today-pill{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 16px;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--white);color:var(--ink);font-size:var(--fs-sm);font-weight:600;cursor:pointer}
.today-pill:hover,.today-pill:focus-visible{border-color:var(--terra-ink)}
.arrow-btn{width:44px;height:44px;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--white);color:var(--ink);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-md);cursor:pointer}
.arrow-btn:hover,.arrow-btn:focus-visible{border-color:var(--terra-ink)}
.arrows{display:flex;gap:4px}
.top-right{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.seg{display:inline-flex;padding:2px;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--white)}
.seg-btn{min-height:40px;padding:0 14px;border:0;border-radius:var(--r-pill);background:transparent;color:var(--muted);font-size:var(--fs-sm);font-weight:600;cursor:pointer}
.seg-btn.active{background:var(--ink);color:var(--white)}
.icon-btn{width:44px;height:44px;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--white);color:var(--ink);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-md);cursor:pointer}
.new-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:0 18px;border-radius:var(--r-pill);border:0;background:var(--terra-ink);color:var(--white);font-size:var(--fs-sm);font-weight:700;cursor:pointer;transition:background 160ms ease}
.new-btn:hover,.new-btn:focus-visible{background:var(--ink)}
.avatar{width:38px;height:38px;border-radius:var(--r-pill);overflow:hidden;border:2px solid var(--white);box-shadow:0 0 0 1px var(--line)}
.avatar img{width:100%;height:100%;object-fit:cover}
.app{display:grid;grid-template-columns:264px minmax(0,1fr);max-width:1600px;margin:0 auto;min-height:calc(100vh - 68px)}
.sidebar{border-right:1px solid var(--line);padding:22px 18px;display:flex;flex-direction:column;gap:26px;background:var(--ivory)}
.side-block h2{font-size:var(--fs-lg);margin-bottom:12px}
.side-head{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:12px}
.side-head h2{margin:0}
.side-head span{font-size:var(--fs-xs);color:var(--muted)}
.mini{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:3px 0;text-align:center}
.mini .dow{font-size:var(--fs-xs);color:var(--muted);font-weight:600;padding-bottom:6px}
.mini .day{height:30px;display:flex;align-items:center;justify-content:center;font-size:var(--fs-xs);color:var(--ink);border-radius:var(--r-pill)}
.mini .day.out{color:var(--muted)}
.mini .day.in-week{background:color-mix(in srgb,var(--terra) 12%,transparent)}
.mini .day.today{background:var(--terra-ink);color:var(--white);font-weight:700}
.mini .day.in-week.today{border-radius:var(--r-pill)}
.cal-list{display:grid;gap:2px}
.cal-row{position:relative;display:flex;align-items:center;gap:10px;min-height:44px;font-size:var(--fs-sm);color:var(--ink);cursor:pointer}
.cal-row input{position:absolute;left:0;top:0;width:44px;height:44px;opacity:0;margin:0;cursor:pointer}
.cal-row input:disabled{cursor:default}
.cal-box{width:18px;height:18px;border-radius:5px;border:1px solid var(--line);background:var(--white);display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-xs);font-weight:800;color:var(--white);flex:none}
.cal-row input:checked + .cal-box{background:var(--dot);border-color:var(--dot)}
.cal-row input:disabled + .cal-box{background:var(--line);border-color:var(--line)}
.cal-row .dot{width:9px;height:9px;border-radius:var(--r-pill);background:var(--dot);flex:none;margin-left:auto}
.cal-row.work{--dot:#C4623D}.cal-row.meet{--dot:#7C93A8}.cal-row.personal{--dot:#7A8B6F}.cal-row.health{--dot:#C99A4E}.cal-row.disabled{--dot:#8B8178;color:var(--muted)}
.upnext{display:grid;gap:14px}
.next-item{display:grid;grid-template-columns:52px 3px 1fr;gap:10px;align-items:start}
.next-item time{font-size:var(--fs-xs);color:var(--muted);padding-top:2px}
.next-rule{width:3px;height:100%;min-height:38px;border-radius:var(--r-pill);background:var(--dot)}
.next-copy strong{display:block;font-size:var(--fs-sm);font-weight:700;color:var(--ink);margin-bottom:2px}
.next-copy span{display:block;font-size:var(--fs-xs);color:var(--muted)}
.main{min-width:0;display:flex;flex-direction:column;background:var(--ivory)}
.week-head{display:grid;grid-template-columns:58px repeat(7,minmax(0,1fr));border-bottom:1px solid var(--line);background:var(--ivory)}
.gutter{display:flex;align-items:flex-end;justify-content:center;padding:8px 4px;font-size:var(--fs-xs);color:var(--muted);border-right:1px solid var(--line)}
.day-head{padding:12px 10px 10px;border-right:1px solid var(--line);text-align:center;min-width:0}
.day-head:last-child{border-right:0}
.day-head .dow{display:block;font-size:var(--fs-xs);text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:700;margin-bottom:4px}
.day-head .date{display:inline-flex;align-items:center;justify-content:center;min-width:34px;height:34px;padding:0 8px;border-radius:var(--r-pill);font-family:var(--display);font-size:var(--fs-xl);line-height:1;color:var(--ink)}
.day-head.today{background:color-mix(in srgb,var(--terra) 9%,transparent)}
.day-head.today .dow{color:var(--terra-ink)}
.day-head.today .date{background:var(--terra-ink);color:var(--white)}
.allday{display:grid;grid-template-columns:58px repeat(7,minmax(0,1fr));border-bottom:1px solid var(--line);min-height:44px;background:var(--ivory)}
.allday .gutter{align-items:center;font-size:var(--fs-xs);padding:6px 4px}
.allday-grid{grid-column:2 / span 7;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));padding:6px 0;gap:4px 0}
.allday-event{display:flex;align-items:center;gap:6px;padding:4px 8px;border-radius:var(--r-sm);font-size:var(--fs-xs);font-weight:700;color:var(--ink);background:color-mix(in srgb,var(--terra) 16%,transparent);border-left:3px solid var(--terra);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0 4px}
.allday-event.bday{background:color-mix(in srgb,var(--amber) 20%,transparent);border-left-color:var(--amber)}
.week-grid{display:grid;grid-template-columns:58px repeat(7,minmax(0,1fr));position:relative;overflow-x:hidden}
.hours{grid-column:1;border-right:1px solid var(--line);background:var(--ivory)}
.hours span{display:block;height:60px;padding:4px 6px 0 0;text-align:right;font-size:var(--fs-xs);color:var(--muted);border-top:1px solid transparent}
.day-col{position:relative;border-right:1px solid var(--line);min-width:0;background-image:linear-gradient(to bottom,var(--line) 1px,transparent 1px);background-size:100% 60px;background-position:0 0}
.day-col:last-child{border-right:0}
.day-col.today{background-color:color-mix(in srgb,var(--terra) 6%,var(--ivory))}
.event{position:absolute;left:3px;right:3px;border-radius:var(--r-sm);padding:5px 6px 4px 9px;overflow:hidden;border-left:3px solid var(--accent);background:var(--tint);color:var(--ink);line-height:1.15}
.event strong{display:-webkit-box;font-size:var(--fs-sm);font-weight:700;line-height:1.12;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.event span{display:block;font-size:var(--fs-xs);color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:1px}
.event.work{--accent:var(--terra);--tint:color-mix(in srgb,var(--terra) 15%,var(--white))}
.event.meet{--accent:var(--blue);--tint:color-mix(in srgb,var(--blue) 17%,var(--white))}
.event.personal{--accent:var(--sage);--tint:color-mix(in srgb,var(--sage) 18%,var(--white))}
.event.health{--accent:var(--amber);--tint:color-mix(in srgb,var(--amber) 20%,var(--white))}
.event.half{right:calc(50% + 1px)}
.event.half.right{left:calc(50% + 1px);right:3px}
.event.half span,.event.short span{display:none}
.now-line{position:absolute;left:0;right:0;height:2px;background:var(--terra-ink);z-index:5}
.now-line::before{content:"";position:absolute;left:-4px;top:-3px;width:8px;height:8px;border-radius:var(--r-pill);background:var(--terra-ink)}
@media (max-width:1023px){
  .app{grid-template-columns:minmax(0,1fr)}
  .sidebar{display:none}
}
@media (max-width:720px){
  .topbar-inner{flex-wrap:wrap;padding:10px 14px;gap:8px}
  .top-left{flex:1 1 100%;justify-content:space-between}
  .top-right{width:100%;justify-content:space-between;gap:6px}
  .month-title h1{font-size:var(--fs-xl)}
  .seg-btn{min-height:44px;padding:0 12px}
  .week-head,.week-grid{grid-template-columns:44px minmax(0,1fr)}
  .week-head .gutter{grid-column:1}
  .day-head:not(.today){display:none}
  .day-head.today{grid-column:2;border-right:0}
  .allday{display:none}
  .hours{grid-column:1}
  .day-col:not(.today){display:none}
  .day-col.today{grid-column:2;border-right:0}
  .event{left:6px;right:6px;padding:6px 8px 5px 10px}
  .event.half{right:calc(50% + 2px)}
  .event.half.right{left:calc(50% + 2px);right:6px}
  .event strong{font-size:var(--fs-base)}
  a,button,input{min-height:44px}
  a,button{min-width:44px}
}
"""


def _avatar() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="76" height="76" viewBox="0 0 76 76">'
        '<rect width="76" height="76" fill="#E8D9C8"/>'
        '<circle cx="38" cy="29" r="13" fill="#A84E2C"/>'
        '<path d="M14 74c3-17 13-25 24-25s21 8 24 25z" fill="#A84E2C"/>'
        '</svg>'
    )


def _event(day: int, start: float, end: float, title: str, meta: str, cls: str) -> str:
    top = int(round((start - 7) * 60))
    height = max(int(round((end - start) * 60)) - 4, 28)
    short = ' short' if (end - start) < 0.9 else ''
    return (
        f'<div class="event {cls}{short}" style="top:{top}px;height:{height}px">'
        f'<strong>{title}</strong><span>{meta}</span></div>'
    )


def render() -> str:
    days = [
        ('Mon', 13, False), ('Tue', 14, False), ('Wed', 15, False), ('Thu', 16, True),
        ('Fri', 17, False), ('Sat', 18, False), ('Sun', 19, False),
    ]
    head_cells = ''.join(
        f'<div class="day-head{" today" if today else ""}" data-purl-section="day-head"><span class="dow">{name}</span><span class="date">{date}</span></div>'
        for name, date, today in days
    )
    day_cols = []
    for i, (_, _, today) in enumerate(days):
        events = []
        if i == 0:
            events += [
                _event(i, 8.5, 9.25, 'Morning planning', '8:30 · Work', 'work'),
                _event(i, 10, 11.5, 'Studio sprint', '10:00 · Work', 'work'),
                _event(i, 13, 14, 'Lunch with Mia', '13:00 · Personal', 'personal'),
            ]
        elif i == 1:
            events += [
                _event(i, 9, 9.75, 'Design critique', '9:00 · Meetings', 'meet'),
                _event(i, 11, 12, 'Brand workshop', '11:00 · Work', 'work'),
                _event(i, 15, 16, 'Dentist', '15:00 · Health', 'health'),
                _event(i, 18.5, 19.5, 'Yoga', '18:30 · Health', 'health'),
            ]
        elif i == 2:
            events += [
                _event(i, 8, 9, 'Run club', '8:00 · Health', 'health'),
                _event(i, 10.5, 12, 'Client presentation', '10:30 · Meetings', 'meet'),
                _event(i, 13.5, 14.5, 'Copy review', '13:30 · Work', 'work'),
                _event(i, 16, 17, 'School pickup', '16:00 · Personal', 'personal'),
            ]
        elif i == 3:
            events += [
                _event(i, 9, 9.75, 'Team standup', '9:00 · Work', 'work'),
                _event(i, 11, 12, 'Client review', '11:00 · Meetings', 'meet'),
                _event(i, 14, 15, 'Growth sync', '14:00 · Work', 'work half'),
                _event(i, 14, 14.75, '1:1 Alex', '14:00 · Meetings', 'meet half right'),
                _event(i, 16.5, 17.25, 'Deep work block', '16:30 · Personal', 'personal'),
            ]
        elif i == 4:
            events += [
                _event(i, 9.5, 10.25, 'Weekly review', '9:30 · Work', 'work'),
                _event(i, 12.5, 13.5, 'Team lunch', '12:30 · Personal', 'personal'),
                _event(i, 15, 16, 'Product demo', '15:00 · Meetings', 'meet'),
                _event(i, 19, 20, 'Dinner with Sam', '19:00 · Personal', 'personal'),
            ]
        elif i == 5:
            events += [
                _event(i, 10, 11.5, 'Farmers market', '10:00 · Personal', 'personal'),
                _event(i, 14, 15.5, 'Pottery class', '14:00 · Personal', 'personal'),
            ]
        else:
            events += [
                _event(i, 9, 10, 'Slow breakfast', '9:00 · Personal', 'personal'),
                _event(i, 16, 17, 'Call family', '16:00 · Personal', 'personal'),
            ]
        now = '<div class="now-line" style="top:220px" aria-hidden="true"></div>' if today else ''
        day_cols.append(f'<div class="day-col{" today" if today else ""}" data-purl-section="day-column">{now}{"".join(events)}</div>')

    hours = ''.join(
        f'<span>{hour}:00</span>' for hour in list(range(7, 12)) + ['12'] + list(range(1, 10))
    )
    # Fix the hour labels above into readable 12-hour values
    hour_labels = ['7 AM', '8 AM', '9 AM', '10 AM', '11 AM', '12 PM', '1 PM', '2 PM', '3 PM', '4 PM', '5 PM', '6 PM', '7 PM', '8 PM']
    hours = ''.join(f'<span>{label}</span>' for label in hour_labels)
    body = f"""
<header class="topbar" data-purl-section="header">
  <div class="topbar-inner">
    <div class="top-left">
      <a class="brand" href="#main" aria-label="J — July planner home"><span class="brand-mark" aria-hidden="true">J</span></a>
      <div class="month-title"><h1>July 2026</h1><span>Week 28</span></div>
      <button class="today-pill" type="button">Today</button>
      <div class="arrows"><button class="arrow-btn" type="button" aria-label="Previous week">‹</button><button class="arrow-btn" type="button" aria-label="Next week">›</button></div>
    </div>
    <div class="top-right">
      <div class="seg" role="group" aria-label="Calendar view"><button class="seg-btn" type="button">Day</button><button class="seg-btn active" type="button" aria-pressed="true">Week</button><button class="seg-btn" type="button">Month</button></div>
      <button class="icon-btn" type="button" aria-label="Search events">⌕</button>
      <button class="new-btn" type="button">＋ New event</button>
      <span class="avatar">{img(_avatar(), 'Jordan Lee avatar', 38, 38)}</span>
    </div>
  </div>
</header>
<div class="app" id="main">
  <aside class="sidebar" data-purl-section="sidebar" aria-label="Planner sidebar">
    <div class="side-block">
      <div class="side-head"><h2>July 2026</h2><span>Week 28</span></div>
      <div class="mini" aria-label="Mini month picker for July 2026">
        <span class="dow">M</span><span class="dow">T</span><span class="dow">W</span><span class="dow">T</span><span class="dow">F</span><span class="dow">S</span><span class="dow">S</span>
        <span class="day out">29</span><span class="day out">30</span><span class="day">1</span><span class="day">2</span><span class="day">3</span><span class="day">4</span><span class="day">5</span>
        <span class="day">6</span><span class="day">7</span><span class="day">8</span><span class="day">9</span><span class="day">10</span><span class="day">11</span><span class="day">12</span>
        <span class="day in-week">13</span><span class="day in-week">14</span><span class="day in-week">15</span><span class="day in-week today">16</span><span class="day in-week">17</span><span class="day in-week">18</span><span class="day in-week">19</span>
        <span class="day">20</span><span class="day">21</span><span class="day">22</span><span class="day">23</span><span class="day">24</span><span class="day">25</span><span class="day">26</span>
        <span class="day">27</span><span class="day">28</span><span class="day">29</span><span class="day">30</span><span class="day">31</span><span class="day out">1</span><span class="day out">2</span>
      </div>
    </div>
    <div class="side-block">
      <h2>My calendars</h2>
      <div class="cal-list">
        <label class="cal-row work"><input type="checkbox" checked aria-label="Work calendar"><span class="cal-box" aria-hidden="true">✓</span><span>Work</span><span class="dot" style="--dot:#C4623D"></span></label>
        <label class="cal-row meet"><input type="checkbox" checked aria-label="Meetings calendar"><span class="cal-box" aria-hidden="true">✓</span><span>Meetings</span><span class="dot" style="--dot:#7C93A8"></span></label>
        <label class="cal-row personal"><input type="checkbox" checked aria-label="Personal calendar"><span class="cal-box" aria-hidden="true">✓</span><span>Personal</span><span class="dot" style="--dot:#7A8B6F"></span></label>
        <label class="cal-row health"><input type="checkbox" checked aria-label="Health and food calendar"><span class="cal-box" aria-hidden="true">✓</span><span>Health &amp; food</span><span class="dot" style="--dot:#C99A4E"></span></label>
        <label class="cal-row disabled"><input type="checkbox" disabled aria-label="Birthdays calendar"><span class="cal-box" aria-hidden="true"></span><span>Birthdays</span><span class="dot" style="--dot:#8B8178"></span></label>
      </div>
    </div>
    <div class="side-block">
      <div class="side-head"><h2>Up next</h2><span>Today</span></div>
      <div class="upnext">
        <div class="next-item"><time>11:00</time><span class="next-rule" style="--dot:#7C93A8"></span><div class="next-copy"><strong>Client review</strong><span>Meetings · 1 hr</span></div></div>
        <div class="next-item"><time>14:00</time><span class="next-rule" style="--dot:#C4623D"></span><div class="next-copy"><strong>Growth sync</strong><span>Work · 1 hr</span></div></div>
        <div class="next-item"><time>16:30</time><span class="next-rule" style="--dot:#7A8B6F"></span><div class="next-copy"><strong>Deep work block</strong><span>Personal · 45 min</span></div></div>
      </div>
    </div>
  </aside>
  <main class="main" data-purl-section="week-view">
    <div class="week-head">
      <div class="gutter">GMT-7</div>
      {head_cells}
    </div>
    <div class="allday">
      <div class="gutter">All day</div>
      <div class="allday-grid">
        <div class="allday-event" style="grid-column:1 / span 3">Q3 planning week</div>
        <div class="allday-event bday" style="grid-column:5 / span 1">Ana's birthday</div>
      </div>
    </div>
    <div class="week-grid">
      <div class="hours" aria-hidden="true">{hours}</div>
      {''.join(day_cols)}
    </div>
  </main>
</div>
"""
    return document(
        title='July — Warm editorial week planner',
        description='A warm editorial week-view calendar app with ivory canvas, serif dates, terracotta accents, event blocks and a mini-month sidebar.',
        lang='en',
        css=CSS,
        body=body,
        theme_color=P['ivory'],
    )
