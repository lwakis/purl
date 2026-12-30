"""Preview for the Softly digital wellness waitlist prompt."""

from __future__ import annotations

from app.services.template_kit import document, img, svg_uri

P = {
    'paper': '#FAF8F5',
    'white': '#FFFFFF',
    'stone': '#292524',
    'muted': '#6B6560',
    'coral': '#FFB7B2',
    'coral_ink': '#B4544D',
    'sage': '#E8EFE8',
    'lavender': '#EFEDF4',
    'peach': '#FFE4E1',
}

CSS = """
:root{
  --paper:#FAF8F5;--white:#FFFFFF;--stone:#292524;--muted:#6B6560;--coral:#FFB7B2;--coral-ink:#B4544D;--sage:#E8EFE8;--lavender:#EFEDF4;--peach:#FFE4E1;
  --display:"Outfit","Avenir Next",system-ui,sans-serif;--body:"Outfit",system-ui,-apple-system,"Segoe UI",sans-serif;--hand:"Segoe Script","Bradley Hand","Comic Sans MS",cursive;
  --fs-xs:12px;--fs-sm:14px;--fs-base:16px;--fs-lg:18px;--fs-xl:20px;--fs-2xl:24px;--fs-3xl:32px;--fs-4xl:48px;--fs-5xl:72px;
  --r-sm:12px;--r-md:18px;--r-lg:24px;--r-phone:40px;--r-pill:999px;
  --line:rgba(41,37,36,.08);--shadow:rgba(41,37,36,.12);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--stone);font-family:var(--body);font-size:var(--fs-base);line-height:1.55;overflow-x:hidden}
img{display:block;max-width:100%;height:auto}
a{color:inherit;text-decoration:none;display:inline-flex;align-items:center}
button,input,summary{font:inherit}
h1,h2,h3{margin:0;font-family:var(--display);font-weight:600;letter-spacing:-.03em;line-height:1.05;overflow-wrap:anywhere}
h1{font-size:var(--fs-5xl)}
h2{font-size:var(--fs-4xl)}
h3{font-size:var(--fs-2xl);line-height:1.15}
p{margin:0;color:var(--muted);overflow-wrap:anywhere}
.hand{font-family:var(--hand);font-weight:400;letter-spacing:0}
.wrap{width:100%;max-width:1200px;margin:0 auto;padding:0 28px}
.nav-wrap{position:sticky;top:0;z-index:30;padding:14px 16px 0}
.nav{max-width:1120px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:8px 10px 8px 14px;border-radius:var(--r-pill);background:rgba(255,255,255,.72);backdrop-filter:blur(20px);border:1px solid rgba(255,255,255,.9);box-shadow:0 12px 32px var(--shadow)}
.brand{display:inline-flex;align-items:center;gap:9px;font-size:var(--fs-lg);font-weight:600;letter-spacing:-.02em;min-height:44px}
.brand img{width:30px;height:30px}
.nav-links{display:flex;align-items:center;gap:24px;font-size:var(--fs-sm);font-weight:500;color:var(--muted)}
.nav-links a{min-height:44px}
.nav-links a:hover,.nav-links a:focus-visible{color:var(--stone)}
.nav-cta{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;border-radius:var(--r-pill);background:var(--stone);color:var(--white);font-size:var(--fs-sm);font-weight:600;transition:background 160ms ease}
.nav-cta:hover,.nav-cta:focus-visible{background:var(--coral-ink)}
.hero{position:relative;padding:76px 0 64px;text-align:center;overflow:hidden}
.hero::before{content:"";position:absolute;width:460px;height:460px;border-radius:var(--r-pill);background:radial-gradient(circle,var(--peach) 0%,transparent 70%);top:-160px;left:-120px;opacity:.9;pointer-events:none}
.hero::after{content:"";position:absolute;width:420px;height:420px;border-radius:var(--r-pill);background:radial-gradient(circle,var(--lavender) 0%,transparent 70%);top:40px;right:-140px;opacity:.9;pointer-events:none}
.hero-inner{position:relative;z-index:1;max-width:820px;margin:0 auto}
.badge{display:inline-flex;align-items:center;gap:8px;padding:7px 14px;border-radius:var(--r-pill);background:var(--white);border:1px solid var(--line);font-size:var(--fs-sm);color:var(--muted);margin-bottom:22px}
.badge i{width:8px;height:8px;border-radius:var(--r-pill);background:var(--coral);display:inline-block}
.hero h1{margin-bottom:18px}
.hero h1 .hand{display:inline-block;font-size:var(--fs-5xl);color:var(--coral-ink);transform:rotate(-2deg);line-height:.9}
.hero .lede{max-width:520px;margin:0 auto 28px;font-size:var(--fs-lg);line-height:1.6}
.hero-actions{display:flex;flex-wrap:wrap;justify-content:center;gap:12px;margin-bottom:24px}
.cta-main{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:50px;padding:0 24px;border-radius:var(--r-pill);background:var(--coral);color:var(--stone);font-size:var(--fs-base);font-weight:700;box-shadow:0 12px 26px var(--shadow);transition:transform 160ms ease}
.cta-main:hover,.cta-main:focus-visible{transform:translateY(-2px)}
.ghost-cta{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 24px;border-radius:var(--r-pill);background:var(--white);border:1px solid var(--line);color:var(--stone);font-size:var(--fs-base);font-weight:600;transition:border-color 160ms ease}
.ghost-cta:hover,.ghost-cta:focus-visible{border-color:var(--stone)}
.social-proof{display:inline-flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px;font-size:var(--fs-sm);color:var(--muted)}
.avatars{display:flex}
.avatars span{width:30px;height:30px;border-radius:var(--r-pill);border:2px solid var(--paper);margin-left:-8px;display:inline-flex;align-items:center;justify-content:center;font-size:var(--fs-xs);font-weight:700;color:var(--stone);background:var(--sage)}
.avatars span:nth-child(2){background:var(--lavender)}
.avatars span:nth-child(3){background:var(--coral)}
.avatars span:first-child{margin-left:0}
.scenarios{padding:0 0 72px}
.scroll{display:flex;gap:16px;overflow-x:auto;padding:8px 4px 16px;scroll-snap-type:x mandatory;scrollbar-width:thin}
.scroll:focus-visible{outline:2px solid var(--coral-ink);outline-offset:4px;border-radius:var(--r-lg)}
.scene{flex:0 0 288px;min-height:160px;padding:20px;border-radius:var(--r-lg);background:var(--white);border:1px solid var(--line);scroll-snap-align:start;display:flex;flex-direction:column;justify-content:space-between;transition:border-color 180ms ease}
.scene:hover{border-color:var(--coral)}
.scene time{font-size:var(--fs-sm);color:var(--muted);letter-spacing:.02em}
.scene p{font-size:var(--fs-xl);font-weight:500;color:var(--stone);line-height:1.3;margin:0;transition:color 180ms ease}
.scene:hover p{color:var(--coral-ink)}
.preview{padding:72px 0 88px;background:var(--white);border-top:1px solid var(--line);border-bottom:1px solid var(--line);overflow:hidden}
.section-head{text-align:center;max-width:620px;margin:0 auto 44px}
.section-head .kicker{display:block;font-size:var(--fs-xs);letter-spacing:.18em;text-transform:uppercase;font-weight:700;color:var(--coral-ink);margin-bottom:12px}
.section-head h2{margin-bottom:12px}
.section-head p{font-size:var(--fs-lg)}
.phones{display:flex;align-items:flex-start;justify-content:center;gap:0;max-width:1000px;margin:0 auto}
.phone{position:relative;flex:none;border-radius:var(--r-phone);background:var(--stone);padding:8px;box-shadow:0 24px 56px var(--shadow)}
.phone-screen{width:100%;height:100%;border-radius:32px;overflow:hidden;padding:22px 18px;display:flex;flex-direction:column;position:relative}
.phone.center{width:300px;height:620px;z-index:2}
.phone.left,.phone.right{width:280px;height:580px;opacity:1;z-index:1}
.phone.left{margin-top:48px;margin-right:-26px;transform:rotate(-2deg)}
.phone.right{margin-top:96px;margin-left:-26px;transform:rotate(2deg)}
.screen-sage{background:var(--sage)}
.screen-lav{background:var(--lavender)}
.screen-peach{background:var(--peach)}
.status{display:flex;justify-content:space-between;align-items:center;font-size:var(--fs-xs);font-weight:600;color:var(--stone);opacity:.75;margin-bottom:20px}
.screen-title{font-size:var(--fs-xl);font-weight:600;margin-bottom:4px}
.screen-sub{font-size:var(--fs-sm);color:var(--muted);margin-bottom:16px}
.phone.center .screen-title{font-size:var(--fs-2xl)}
.breath-orb{width:150px;height:150px;border-radius:var(--r-pill);margin:38px auto 26px;display:flex;align-items:center;justify-content:center;background:var(--white);box-shadow:0 16px 36px var(--shadow)}
.breath-orb img{width:104px;height:104px}
.breath-btn{display:flex;align-items:center;justify-content:center;width:100%;min-height:48px;border:0;border-radius:var(--r-pill);background:var(--coral);color:var(--stone);font-size:var(--fs-base);font-weight:700;cursor:pointer;animation:breathe 3.4s ease-in-out infinite}
@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.035)}}
.phone.center .screen-note{margin-top:auto;text-align:center;font-size:var(--fs-xs);color:var(--muted);padding-bottom:4px}
.mood-row{display:flex;gap:10px;margin-bottom:16px}
.mood{flex:1;padding:12px 8px;border-radius:var(--r-md);background:var(--white);text-align:center;font-size:var(--fs-xs);color:var(--muted);border:1px solid var(--line)}
.mood b{display:block;font-size:var(--fs-xl);margin-bottom:4px}
.card-soft{padding:14px;border-radius:var(--r-md);background:var(--white);border:1px solid var(--line);margin-bottom:10px}
.card-soft strong{display:block;font-size:var(--fs-sm);color:var(--stone);margin-bottom:4px}
.card-soft span{display:block;font-size:var(--fs-xs);color:var(--muted);line-height:1.45}
.journal-lines{display:grid;gap:10px;margin-top:8px}
.journal-lines i{display:block;height:8px;border-radius:var(--r-pill);background:var(--white);opacity:.85}
.journal-lines i:nth-child(2){width:82%}
.journal-lines i:nth-child(3){width:64%}
.journal-quote{margin-top:auto;padding:14px;border-radius:var(--r-md);background:var(--white);font-family:var(--hand);font-size:var(--fs-xl);color:var(--coral-ink);line-height:1.3}
.diaries{padding:84px 0}
.diary-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;max-width:960px;margin:0 auto}
.diary{background:var(--white);border:1px solid var(--line);border-radius:var(--r-md);padding:26px;box-shadow:0 14px 34px var(--shadow)}
.diary:nth-child(odd){transform:rotate(-1deg)}
.diary:nth-child(even){transform:rotate(1deg)}
.diary-sign{display:flex;align-items:center;gap:12px;margin-bottom:14px}
.diary-sign i{display:block;width:32px;height:1px;background:var(--stone);flex:none}
.diary-sign span{font-family:var(--hand);font-size:var(--fs-2xl);color:var(--coral-ink);line-height:1}
.diary p{font-size:var(--fs-base);color:var(--stone);line-height:1.65;margin-bottom:14px}
.diary cite{font-style:normal;font-size:var(--fs-sm);color:var(--muted)}
.waitlist{position:relative;padding:84px 0;overflow:hidden;background:var(--white);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.waitlist::before{content:"";position:absolute;width:620px;height:620px;border-radius:var(--r-pill);background:radial-gradient(circle,var(--lavender) 0%,transparent 68%);top:-180px;right:-160px;opacity:.9;pointer-events:none}
.waitlist-inner{position:relative;z-index:1;max-width:600px;margin:0 auto;text-align:center}
.waitlist-icon{width:64px;height:64px;border-radius:var(--r-md);margin:0 auto 20px;display:block}
.waitlist h2{margin-bottom:12px}
.waitlist p.lede{font-size:var(--fs-lg);margin-bottom:28px}
form{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;align-items:flex-end}
.email-field{flex:1 1 280px;text-align:left}
.email-field label{display:block;font-size:var(--fs-xs);font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-bottom:6px;padding-left:16px}
.email-field input{width:100%;min-height:50px;padding:0 20px;border-radius:var(--r-pill);border:1px solid var(--line);background:var(--paper);color:var(--stone);font-size:var(--fs-base);outline:0}
.email-field input:focus{border-color:var(--coral-ink)}
.submit-button{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 24px;border:0;border-radius:var(--r-pill);background:var(--stone);color:var(--white);font-size:var(--fs-base);font-weight:700;cursor:pointer;transition:background 160ms ease,transform 160ms ease}
.submit-button:hover,.submit-button:focus-visible{background:var(--coral-ink);transform:translateY(-2px)}
.form-note{width:100%;text-align:center;font-size:var(--fs-xs);color:var(--muted);margin-top:4px}
.faq{padding:76px 0 88px}
.faq-list{max-width:760px;margin:0 auto;display:grid;gap:12px}
details{border-radius:var(--r-md);background:var(--white);border:1px solid var(--line);overflow:hidden}
summary{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:60px;padding:16px 22px;cursor:pointer;list-style:none;font-size:var(--fs-base);font-weight:600;color:var(--stone)}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font-size:var(--fs-2xl);color:var(--coral-ink);font-weight:400;line-height:1}
details[open] summary::after{content:"−"}
.faq-body{padding:0 22px 20px}
.faq-body p{font-size:var(--fs-sm);line-height:1.65}
footer{padding:28px 0 36px;border-top:1px solid var(--line)}
.footer-inner{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;font-size:var(--fs-sm);color:var(--muted)}
.footer-brand{display:inline-flex;align-items:center;gap:8px;font-weight:600;color:var(--stone);min-height:44px}
.footer-brand img{width:26px;height:26px}
.footer-links{display:flex;flex-wrap:wrap;gap:8px 22px}
.footer-links a{min-height:44px}
.footer-links a:hover,.footer-links a:focus-visible{color:var(--stone)}
@media (max-width:980px){
  .nav-links{display:none}
  .phones{transform:scale(.88);transform-origin:top center;margin-bottom:-60px}
}
@media (max-width:720px){
  :root{--fs-5xl:44px;--fs-4xl:34px;--fs-3xl:26px}
  .wrap{padding:0 18px}
  .hero{padding:48px 0 44px}
  .hero h1 .hand{font-size:var(--fs-5xl)}
  .hero .lede{font-size:var(--fs-base)}
  .scenarios{padding-bottom:48px}
  .preview{padding:52px 0 60px}
  .phones{transform:none;margin-bottom:0;gap:16px;overflow-x:auto;justify-content:flex-start;padding:8px 4px 18px}
  .phone.left,.phone.right{display:none}
  .phone.center{flex:0 0 290px;margin:0 auto}
  .diaries{padding:56px 0}
  .diary-grid{grid-template-columns:minmax(0,1fr)}
  .diary:nth-child(odd),.diary:nth-child(even){transform:none}
  .waitlist{padding:56px 0}
  .waitlist p.lede{font-size:var(--fs-base)}
  .faq{padding:52px 0 60px}
  a,button,input,summary{min-height:44px}
  a,button{min-width:44px}
  .footer-links a{display:inline-flex;align-items:center}
}
@media (prefers-reduced-motion:reduce){.breath-btn{animation:none}}
"""


def _logo() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
        '<circle cx="32" cy="32" r="30" fill="#FFB7B2"/>'
        '<circle cx="32" cy="32" r="10" fill="#FFFFFF"/>'
        '</svg>'
    )


def _icon() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
        '<rect width="128" height="128" rx="30" fill="#292524"/>'
        '<circle cx="64" cy="52" r="18" fill="#FFB7B2"/>'
        '<path d="M36 96c6-16 16-24 28-24s22 8 28 24" fill="none" stroke="#FFB7B2" stroke-width="7" stroke-linecap="round"/>'
        '</svg>'
    )


def _orb() -> str:
    return svg_uri(
        '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">'
        '<defs><radialGradient id="o" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFE4E1"/><stop offset=".55" stop-color="#FFB7B2"/><stop offset="1" stop-color="#EFEDF4"/></radialGradient></defs>'
        '<circle cx="100" cy="100" r="96" fill="url(#o)"/>'
        '<circle cx="100" cy="100" r="66" fill="none" stroke="#FFFFFF" stroke-width="2" opacity=".7"/>'
        '<circle cx="100" cy="100" r="40" fill="none" stroke="#FFFFFF" stroke-width="2" opacity=".7"/>'
        '</svg>'
    )


def render() -> str:
    body = f"""
<header class="nav-wrap" data-purl-section="header">
  <div class="nav">
    <a class="brand" href="#main">{img(_logo(), 'Softly logo', 30, 30)}Softly</a>
    <nav class="nav-links" aria-label="Primary navigation"><a href="#preview">The app</a><a href="#diary">Diary</a><a href="#faq">Questions</a></nav>
    <a class="nav-cta" href="#waitlist">Join waitlist</a>
  </div>
</header>
<main id="main">
  <section class="hero" data-purl-section="hero">
    <div class="wrap hero-inner">
      <p class="badge"><i aria-hidden="true"></i>Digital wellness, made gentle</p>
      <h1>A softer way to <span class="hand">slow down</span> your day.</h1>
      <p class="lede">Softly is a quiet companion for breathing, journaling and noticing how you feel. No streaks, no pressure, no notifications begging for attention.</p>
      <div class="hero-actions"><a class="cta-main" href="#waitlist">Join the waitlist →</a><a class="ghost-cta" href="#preview">See how it feels</a></div>
      <div class="social-proof"><div class="avatars" aria-hidden="true"><span>MC</span><span>JL</span><span>AK</span></div><span><strong>4,200+ people</strong> are waiting for a softer phone</span></div>
    </div>
  </section>
  <section class="scenarios" data-purl-section="scenarios" aria-label="A day with Softly">
    <div class="wrap">
      <div class="scroll" tabindex="0" role="region" aria-label="Scenarios through the day">
        <article class="scene"><time>07:12</time><p>Morning check-in, before the phone gets loud.</p></article>
        <article class="scene"><time>12:40</time><p>A slower lunch. Three breaths before the next thing.</p></article>
        <article class="scene"><time>16:05</time><p>Two-minute reset. A small window, just for you.</p></article>
        <article class="scene"><time>21:30</time><p>Write it down, close the loop, let the day rest.</p></article>
      </div>
    </div>
  </section>
  <section class="preview" id="preview" data-purl-section="preview">
    <div class="wrap">
      <div class="section-head"><span class="kicker">A peek inside</span><h2>Three quiet rooms in one small app</h2><p>Check in with how you feel, breathe for a minute, then write the day down.</p></div>
      <div class="phones">
        <div class="phone left" aria-hidden="true"><div class="phone-screen screen-sage"><div class="status"><span>9:41</span><span>Softly</span></div><p class="screen-title">Today's mood</p><p class="screen-sub">A gentle check-in</p><div class="mood-row"><div class="mood"><b>☀</b>Light</div><div class="mood"><b>☁</b>Soft</div><div class="mood"><b>◌</b>Tired</div></div><div class="card-soft"><strong>One small thing</strong><span>Step outside for five minutes before your first call.</span></div><div class="card-soft"><strong>Evening note</strong><span>Leave the dishes for the morning. They will still be there.</span></div></div></div>
        <div class="phone center"><div class="phone-screen screen-peach"><div class="status"><span>9:41</span><span>Softly</span></div><p class="screen-title">Breathe with me</p><p class="screen-sub">In for four, out for six</p><div class="breath-orb">{img(_orb(), 'Soft breathing orb illustration', 104, 104)}</div><button class="breath-btn" type="button">Breathe</button><p class="screen-note">No timer. Stay as long as feels good.</p></div></div>
        <div class="phone right" aria-hidden="true"><div class="phone-screen screen-lav"><div class="status"><span>9:41</span><span>Softly</span></div><p class="screen-title">Evening pages</p><p class="screen-sub">Tuesday, 12 May</p><div class="journal-lines"><i></i><i></i><i></i></div><div class="journal-quote">“Today felt lighter than yesterday.”</div></div></div>
      </div>
    </div>
  </section>
  <section class="diaries" id="diary" data-purl-section="diary">
    <div class="wrap">
      <div class="section-head"><span class="kicker">Diary entries</span><h2>Notes from early testers</h2><p>Small shifts, written down in their own words.</p></div>
      <div class="diary-grid">
        <article class="diary"><div class="diary-sign"><i aria-hidden="true"></i><span>Maya</span></div><p>“I open it after lunch instead of scrolling. Two minutes of breathing and my afternoon feels like mine again.”</p><cite>Maya · illustrator, Lisbon</cite></article>
        <article class="diary"><div class="diary-sign"><i aria-hidden="true"></i><span>Jonas</span></div><p>“The journal is just one soft page. No blank-screen pressure, no word count. I have written more in a week than in a year.”</p><cite>Jonas · teacher, Copenhagen</cite></article>
        <article class="diary"><div class="diary-sign"><i aria-hidden="true"></i><span>Priya</span></div><p>“It feels like a small room in my phone. Soft colours, quiet copy, nothing trying to keep me there longer than I need.”</p><cite>Priya · product designer, Bangalore</cite></article>
        <article class="diary"><div class="diary-sign"><i aria-hidden="true"></i><span>Theo</span></div><p>“I did not realise how loud my phone was until Softly. One reminder in the evening, and it is a kind one.”</p><cite>Theo · baker, Lyon</cite></article>
      </div>
    </div>
  </section>
  <section class="waitlist" id="waitlist" data-purl-section="waitlist">
    <div class="wrap waitlist-inner">
      {img(_icon(), 'Softly waitlist icon', 64, 64, css_class='waitlist-icon')}
      <h2>Come sit with us for a while</h2>
      <p class="lede">We are opening Softly to a small group each week. Leave an email and we will send one gentle invitation when your turn arrives.</p>
      <form action="#waitlist" method="get">
        <div class="email-field"><label for="waitlist-email">Email address</label><input id="waitlist-email" type="email" name="email" placeholder="you@example.com" autocomplete="email" required></div>
        <button class="submit-button" type="submit">Join the waitlist</button>
        <p class="form-note">No newsletters. No noise. Leave whenever you like.</p>
      </form>
    </div>
  </section>
  <section class="faq" id="faq" data-purl-section="faq">
    <div class="wrap">
      <div class="section-head"><span class="kicker">Questions</span><h2>Things people ask softly</h2><p>If something is not here, write to hello@softly.app.</p></div>
      <div class="faq-list">
        <details open><summary>When will I get access?</summary><div class="faq-body"><p>We invite a small group every week. Waitlist order is first come, first served, and you can leave at any time without losing your place in line for a future invite.</p></div></details>
        <details><summary>Is Softly free?</summary><div class="faq-body"><p>Softly will have a free plan with the daily check-in and three breathing sessions. A paid plan will add the journal, longer sessions and gentle reminders.</p></div></details>
        <details><summary>Will it send me lots of notifications?</summary><div class="faq-body"><p>No. You choose one quiet moment in the morning or evening, and that is the only time Softly may nudge you. Everything else stays silent.</p></div></details>
        <details><summary>What happens to my diary entries?</summary><div class="faq-body"><p>Your entries stay private to you and are never used for ads or training. You can export or delete everything from the app in two taps.</p></div></details>
      </div>
    </div>
  </section>
</main>
<footer data-purl-section="footer">
  <div class="wrap footer-inner">
    <a class="footer-brand" href="#main">{img(_logo(), 'Softly logo', 26, 26)}Softly</a>
    <div class="footer-links"><a href="#faq">Questions</a><a href="#waitlist">Waitlist</a><a href="#diary">Diary</a><a href="#preview">The app</a></div>
    <span>© 2026 Softly. Made slowly.</span>
  </div>
</footer>
"""
    return document(
        title='Softly — Digital wellness waitlist',
        description='A warm pastel digital wellness waitlist page with floating navigation, scenario cards, phone mockups, diary notes and an email form.',
        lang='en',
        css=CSS,
        body=body,
        theme_color=P['paper'],
    )
