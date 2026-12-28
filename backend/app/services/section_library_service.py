"""Built-in section templates for the design section library."""

from __future__ import annotations

from bs4 import BeautifulSoup

from app.constants import DEFAULT_DESIGN_COLORS, DEFAULT_FONTS
from app.services.design_system_service import normalize_design_system


def _tokens(design_system: dict | None) -> dict:
    ds = normalize_design_system(design_system) if design_system else None
    colors = (ds or {}).get('tokens', {}).get('colors', {})
    fonts = (ds or {}).get('tokens', {}).get('fonts', {})
    return {
        'bg': colors.get('background') or DEFAULT_DESIGN_COLORS['background'],
        'surface': colors.get('surface') or DEFAULT_DESIGN_COLORS['surface'],
        'text': colors.get('text') or DEFAULT_DESIGN_COLORS['text'],
        'muted': colors.get('muted') or DEFAULT_DESIGN_COLORS['muted'],
        'primary': colors.get('primary') or DEFAULT_DESIGN_COLORS['primary'],
        'accent': colors.get('accent') or DEFAULT_DESIGN_COLORS['accent'],
        'border': colors.get('border') or DEFAULT_DESIGN_COLORS['border'],
        'display': fonts.get('display') or DEFAULT_FONTS['display'],
        'body': fonts.get('body') or DEFAULT_FONTS['body'],
    }


def _hero_split(t: dict) -> str:
    return f"""<section data-purl-section="hero-split" style="padding:96px 24px;background:{t['bg']};color:{t['text']};font-family:{t['body']},sans-serif">
  <div style="max-width:1120px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:48px;align-items:center">
    <div>
      <p style="margin:0 0 16px;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:{t['primary']};font-weight:700">New collection</p>
      <h1 style="margin:0 0 20px;font-family:{t['display']},serif;font-size:clamp(2.4rem,5vw,4rem);line-height:1.05;letter-spacing:-.03em">Design that feels unmistakably yours</h1>
      <p style="margin:0 0 28px;font-size:1.05rem;line-height:1.65;color:{t['muted']};max-width:46ch">A clear promise, a strong point of view and a path to action. Replace this copy with your own story.</p>
      <div style="display:flex;flex-wrap:wrap;gap:12px">
        <a href="#contact" style="display:inline-block;padding:14px 22px;border-radius:999px;background:{t['primary']};color:#fff;text-decoration:none;font-weight:700">Start a project</a>
        <a href="#work" style="display:inline-block;padding:14px 22px;border-radius:999px;border:1px solid {t['border']};color:{t['text']};text-decoration:none;font-weight:600">See the work</a>
      </div>
    </div>
    <div style="min-height:320px;border-radius:28px;background:linear-gradient(135deg,{t['surface']},{t['border']});border:1px solid {t['border']};display:flex;align-items:flex-end;padding:28px">
      <div style="background:{t['surface']};border:1px solid {t['border']};border-radius:16px;padding:18px 20px;box-shadow:0 18px 50px rgba(0,0,0,.08)">
        <p style="margin:0;font-size:12px;color:{t['muted']}">Featured result</p>
        <p style="margin:4px 0 0;font-family:{t['display']},serif;font-size:1.6rem;font-weight:700">+38% conversion</p>
      </div>
    </div>
  </div>
</section>"""


def _features_grid(t: dict) -> str:
    cards = ''.join(
        f"""<article style="padding:24px;border-radius:18px;background:{t['surface']};border:1px solid {t['border']}">
  <div style="width:36px;height:36px;border-radius:10px;background:{t['primary']};opacity:.9;margin-bottom:16px"></div>
  <h3 style="margin:0 0 8px;font-family:{t['display']},serif;font-size:1.25rem">{title}</h3>
  <p style="margin:0;color:{t['muted']};line-height:1.6">{copy}</p>
</article>"""
        for title, copy in (
            ('Clear positioning', 'Say what you do and who it is for in one confident sentence.'),
            (
                'Proof that lands',
                'Use specific numbers, names and outcomes instead of vague claims.',
            ),
            ('A next step', 'Make the primary action obvious and easy to take on any screen.'),
        )
    )
    return f"""<section data-purl-section="features-grid" style="padding:80px 24px;background:{t['bg']};color:{t['text']};font-family:{t['body']},sans-serif">
  <div style="max-width:1120px;margin:0 auto">
    <h2 style="margin:0 0 12px;font-family:{t['display']},serif;font-size:clamp(1.8rem,3vw,2.6rem);letter-spacing:-.02em">Why teams choose us</h2>
    <p style="margin:0 0 36px;color:{t['muted']};max-width:56ch">Three reasons, written for scanning. Keep each one concrete.</p>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:20px">{cards}</div>
  </div>
</section>"""


def _pricing_tiers(t: dict) -> str:
    tiers = ''.join(
        f"""<article style="padding:28px;border-radius:20px;background:{t['surface']};border:1px solid {t['border']}">
  <p style="margin:0 0 8px;font-size:12px;text-transform:uppercase;letter-spacing:.12em;color:{t['muted']}">{name}</p>
  <p style="margin:0 0 16px;font-family:{t['display']},serif;font-size:2.4rem;font-weight:700">{price}</p>
  <p style="margin:0 0 20px;color:{t['muted']};line-height:1.6">{copy}</p>
  <a href="#contact" style="display:block;text-align:center;padding:12px 18px;border-radius:999px;background:{t['primary']};color:#fff;text-decoration:none;font-weight:700">Choose {name}</a>
</article>"""
        for name, price, copy in (
            ('Starter', '$29', 'For a single landing page and a quick launch.'),
            ('Studio', '$79', 'For ongoing design iterations and client review.'),
            ('Scale', 'Custom', 'For multi-page sites and a dedicated design partner.'),
        )
    )
    return f"""<section data-purl-section="pricing-tiers" style="padding:80px 24px;background:{t['surface']};color:{t['text']};font-family:{t['body']},sans-serif">
  <div style="max-width:1120px;margin:0 auto">
    <h2 style="margin:0 0 12px;font-family:{t['display']},serif;font-size:clamp(1.8rem,3vw,2.6rem);letter-spacing:-.02em">Simple pricing</h2>
    <p style="margin:0 0 36px;color:{t['muted']};max-width:56ch">Pick a plan that matches the scope. Change the numbers to fit your offer.</p>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:20px">{tiers}</div>
  </div>
</section>"""


def _testimonials(t: dict) -> str:
    quotes = ''.join(
        f"""<figure style="margin:0;padding:24px;border-radius:18px;background:{t['surface']};border:1px solid {t['border']}">
  <blockquote style="margin:0 0 16px;font-size:1.05rem;line-height:1.65">“{quote}”</blockquote>
  <figcaption style="font-size:13px;color:{t['muted']}"><strong style="color:{t['text']}">{name}</strong> · {role}</figcaption>
</figure>"""
        for quote, name, role in (
            (
                'The new page finally sounds like us. Clients understood the offer in seconds.',
                'Maya Chen',
                'Founder, Northline',
            ),
            (
                'We shipped a design we were proud of without waiting weeks for a handoff.',
                'Jonas Weber',
                'Studio lead, Fieldwork',
            ),
            (
                'Every section has a job. The page is calmer and converts better.',
                'Priya Nair',
                'Marketing, Kite',
            ),
        )
    )
    return f"""<section data-purl-section="testimonials" style="padding:80px 24px;background:{t['bg']};color:{t['text']};font-family:{t['body']},sans-serif">
  <div style="max-width:1120px;margin:0 auto">
    <h2 style="margin:0 0 12px;font-family:{t['display']},serif;font-size:clamp(1.8rem,3vw,2.6rem);letter-spacing:-.02em">Loved by teams like yours</h2>
    <p style="margin:0 0 36px;color:{t['muted']};max-width:56ch">Short, specific quotes build more trust than a wall of logos.</p>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px">{quotes}</div>
  </div>
</section>"""


def _cta_band(t: dict) -> str:
    return f"""<section data-purl-section="cta-band" style="padding:72px 24px;background:{t['primary']};color:#fff;font-family:{t['body']},sans-serif">
  <div style="max-width:820px;margin:0 auto;text-align:center">
    <h2 style="margin:0 0 12px;font-family:{t['display']},serif;font-size:clamp(1.8rem,3vw,2.6rem);letter-spacing:-.02em">Ready to make the next version?</h2>
    <p style="margin:0 0 24px;opacity:.9;line-height:1.6">Start with a clear brief and a page that already looks like your brand.</p>
    <a href="#contact" style="display:inline-block;padding:14px 24px;border-radius:999px;background:#fff;color:{t['primary']};text-decoration:none;font-weight:700">Book a call</a>
  </div>
</section>"""


def _faq(t: dict) -> str:
    items = ''.join(
        f"""<details style="padding:16px 0;border-bottom:1px solid {t['border']}">
  <summary style="cursor:pointer;font-weight:600">{question}</summary>
  <p style="margin:10px 0 0;color:{t['muted']};line-height:1.65">{answer}</p>
</details>"""
        for question, answer in (
            (
                'How long does a project take?',
                'Most landing pages are ready in a few days, including review rounds.',
            ),
            (
                'Can we edit the copy ourselves?',
                'Yes. Every text block can be edited in the content panel or inline in the preview.',
            ),
            (
                'Do you work with our brand?',
                'Yes. Add your logo, palette and fonts to the design system before generating.',
            ),
        )
    )
    return f"""<section data-purl-section="faq" style="padding:80px 24px;background:{t['bg']};color:{t['text']};font-family:{t['body']},sans-serif">
  <div style="max-width:820px;margin:0 auto">
    <h2 style="margin:0 0 12px;font-family:{t['display']},serif;font-size:clamp(1.8rem,3vw,2.6rem);letter-spacing:-.02em">Questions, answered</h2>
    <p style="margin:0 0 28px;color:{t['muted']}">Keep answers short and useful.</p>
    {items}
  </div>
</section>"""


def _stats(t: dict) -> str:
    stats = ''.join(
        f"""<div><p style="margin:0;font-family:{t['display']},serif;font-size:clamp(2rem,4vw,3rem);font-weight:700;color:{t['primary']}">{value}</p>
<p style="margin:6px 0 0;color:{t['muted']}">{label}</p></div>"""
        for value, label in (
            ('12+', 'years of practice'),
            ('48', 'launched sites'),
            ('98%', 'client retention'),
        )
    )
    return f"""<section data-purl-section="stats" style="padding:56px 24px;background:{t['surface']};color:{t['text']};font-family:{t['body']},sans-serif">
  <div style="max-width:1120px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:24px;text-align:center">{stats}</div>
</section>"""


def _footer_simple(t: dict) -> str:
    return f"""<footer data-purl-section="footer-simple" style="padding:40px 24px;background:{t['bg']};color:{t['muted']};font-family:{t['body']},sans-serif;border-top:1px solid {t['border']}">
  <div style="max-width:1120px;margin:0 auto;display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between;align-items:center">
    <p style="margin:0;color:{t['text']};font-weight:700">Your brand</p>
    <nav aria-label="Footer" style="display:flex;gap:18px;flex-wrap:wrap">
      <a href="#work" style="color:{t['muted']};text-decoration:none">Work</a>
      <a href="#pricing" style="color:{t['muted']};text-decoration:none">Pricing</a>
      <a href="#contact" style="color:{t['muted']};text-decoration:none">Contact</a>
    </nav>
    <p style="margin:0;font-size:13px">© 2026 Your brand. All rights reserved.</p>
  </div>
</footer>"""


_TEMPLATES = (
    (
        'hero-split',
        'Split hero',
        'Headline, supporting copy, two CTAs and a visual panel.',
        'hero',
        _hero_split,
    ),
    (
        'features-grid',
        'Feature grid',
        'Three scannable value cards with a section intro.',
        'content',
        _features_grid,
    ),
    (
        'pricing-tiers',
        'Pricing tiers',
        'Three plans with prices, short copy and CTAs.',
        'conversion',
        _pricing_tiers,
    ),
    (
        'testimonials',
        'Testimonials',
        'Three quote cards with names and roles.',
        'social-proof',
        _testimonials,
    ),
    ('cta-band', 'CTA band', 'High-contrast closing call to action.', 'conversion', _cta_band),
    ('faq', 'FAQ', 'Three expandable questions and answers.', 'content', _faq),
    ('stats', 'Stats row', 'Three proof numbers in a compact band.', 'social-proof', _stats),
    (
        'footer-simple',
        'Simple footer',
        'Brand mark, footer navigation and copyright.',
        'footer',
        _footer_simple,
    ),
)


def list_section_templates(design_system: dict | None = None) -> list[dict]:
    tokens = _tokens(design_system)
    return [
        {
            'id': template_id,
            'name': name,
            'description': description,
            'category': category,
            'html': builder(tokens),
        }
        for template_id, name, description, category, builder in _TEMPLATES
    ]


def insert_section_html(
    html: str,
    fragment_html: str,
    template_id: str,
    *,
    after_section_id: str | None = None,
) -> str:
    fragment = BeautifulSoup(fragment_html, 'html.parser')
    node = fragment.find()
    if node is None:
        raise ValueError('Template is empty')
    soup = BeautifulSoup(html or '', 'html.parser')
    body = soup.body or soup
    existing_ids = {
        str(tag.get('data-purl-section'))
        for tag in soup.find_all(attrs={'data-purl-section': True})
    }
    base_id = str(node.get('data-purl-section') or template_id)
    section_id = base_id
    suffix = 2
    while section_id in existing_ids:
        section_id = f'{base_id}-{suffix}'
        suffix += 1
    node['data-purl-section'] = section_id
    target = None
    if after_section_id:
        target = soup.find(attrs={'data-purl-section': after_section_id})
        if target is None:
            target = soup.find(id=after_section_id)
    if target is not None:
        target.insert_after(node)
    else:
        footer = soup.find('footer')
        if footer is not None:
            footer.insert_before(node)
        else:
            body.append(node)
    return str(soup)


def insert_section_template(
    html: str,
    template_id: str,
    *,
    after_section_id: str | None = None,
    design_system: dict | None = None,
) -> str:
    template = next((item for item in _TEMPLATES if item[0] == template_id), None)
    if template is None:
        raise ValueError(f'Unknown section template: {template_id}')
    tokens = _tokens(design_system)
    return insert_section_html(
        html,
        template[4](tokens),
        template_id,
        after_section_id=after_section_id,
    )
