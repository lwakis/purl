"""Built-in and user-installed plugin bundles.

A plugin is a JSON manifest that can contribute any combination of:

* extra system-prompt guidance (`prompt`),
* custom style presets and starter templates,
* raw `head` / `body` snippets,
* deterministic HTML post-processing (`postprocess`).

Built-in plugins are seeded as disabled rows so users can connect only the
ones they need. Custom plugins are installed from a manifest and can be
enabled, disabled or removed.
"""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from typing import Any

from bs4 import BeautifulSoup, Comment
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Plugin, async_session_factory
from app.services.custom_presets import (
    create_custom_preset,
    delete_custom_preset,
)
from app.services.templates_service import create_custom_template, delete_custom_template

_SLUG_RE = re.compile(r'^[a-z0-9][a-z0-9-]{0,79}$')
_RTL_CHAR_RE = re.compile(r'[\u0590-\u08ff\ufb1d-\ufdff\ufe70-\ufeff]')
_PRICE_RE = re.compile(
    r'(?P<cur>[$€£¥₽]|USD|EUR|GBP|JPY|RUB)\s?(?P<amount>\d[\d.,]*)'
    r'|(?P<amount2>\d[\d.,]*)(?:\s?(?P<cur2>USD|EUR|GBP|JPY|RUB)|(?P<cur3>[$€£¥₽]))',
    re.IGNORECASE,
)
_RTL_LANGS = {'ar', 'he', 'fa', 'ur', 'ps', 'sd', 'yi', 'dv', 'ckb'}
_POSTPROCESS = {
    'seo',
    'a11y',
    'performance',
    'rtl',
    'consent',
    'schema',
    'localbusiness',
    'netlifyforms',
    'pwa',
    'motion',
    'components',
    'icons',
}

# Design add-ons shape the visual result; launch add-ons prepare a page for
# hosting, SEO and compliance. The UI groups the catalog by this field.
_PLUGIN_GROUPS = {
    'brand-kit': 'design',
    'typography-pairing': 'design',
    'palette-contrast': 'design',
    'layout-grid': 'design',
    'motion-presets': 'design',
    'forms-design': 'design',
    'a11y-pro': 'design',
    'conversion-cta': 'design',
    'ecommerce-kit': 'design',
    'content-studio': 'design',
    'seo-social': 'launch',
    'structured-data': 'launch',
    'local-business': 'launch',
    'pwa': 'launch',
    'performance': 'launch',
    'rtl-ready': 'launch',
    'legal-consent': 'launch',
}


class PluginError(Exception):
    """Domain error carrying an HTTP status for the router layer."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _template_html(title: str, body: str) -> str:
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{title}</title>'
        '<style>'
        ':root{--ink:#1c1917;--muted:#57534e;--paper:#faf7f2;--accent:#c2410c;--line:#e7e0d6}'
        '*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,sans-serif;'
        'color:var(--ink);background:var(--paper);line-height:1.6}'
        'a{color:inherit}header,main,footer{max-width:1080px;margin:0 auto;padding:24px}'
        'header{display:flex;align-items:center;justify-content:space-between;gap:16px}'
        'nav{display:flex;gap:16px;flex-wrap:wrap}'
        'h1{font-size:clamp(2rem,5vw,3.5rem);line-height:1.05;margin:0 0 16px}'
        'h2{font-size:1.5rem;margin:0 0 12px}p{color:var(--muted);margin:0 0 16px}'
        '.btn{display:inline-block;padding:12px 18px;border-radius:8px;background:var(--accent);'
        'color:#fff;text-decoration:none;font-weight:600;border:0;cursor:pointer}'
        '.grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}'
        '.card{border:1px solid var(--line);border-radius:12px;padding:20px;background:#fff}'
        'section{padding:48px 0;border-top:1px solid var(--line)}'
        'input,textarea{width:100%;padding:12px;border:1px solid var(--line);border-radius:8px;font:inherit}'
        'footer{color:var(--muted);font-size:.9rem}'
        '</style></head><body>'
        f'{body}'
        '</body></html>'
    )


def _conversion_templates() -> list[dict[str, Any]]:
    return [
        {
            'name': 'Lead magnet landing',
            'description': 'Single-offer landing with a short form, benefits and proof.',
            'category': 'landing',
            'tags': ['landing', 'lead', 'conversion'],
            'prompt': 'Lead magnet landing page with a short form, benefits and proof',
            'html': _template_html(
                'Free guide — Lead magnet',
                '<header data-purl-section="header"><strong>Northstar</strong>'
                '<nav aria-label="Main"><a href="#form">Get the guide</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Get the 7-day launch checklist</h1>'
                '<p>A practical checklist for shipping a landing page that converts.</p>'
                '<form id="form" data-purl-section="form"><label for="email">Work email</label>'
                '<input id="email" type="email" placeholder="you@company.com" required>'
                '<button class="btn" type="submit">Send me the checklist</button></form></section>'
                '<section data-purl-section="benefits"><h2>What is inside</h2>'
                '<div class="grid"><div class="card"><h3>Positioning</h3><p>Clarify the promise in one sentence.</p></div>'
                '<div class="card"><h3>Proof</h3><p>Place evidence next to every call to action.</p></div>'
                '<div class="card"><h3>Launch</h3><p>Ship, measure and iterate in a week.</p></div></div></section>'
                '<section data-purl-section="proof"><h2>Trusted by 1,200+ founders</h2>'
                '<p>“We shipped our new page in two days and doubled signups.” — Maya, founder</p></section></main>'
                '<footer data-purl-section="footer"><p>© Northstar. No spam, unsubscribe anytime.</p></footer>',
            ),
        },
        {
            'name': 'Webinar registration',
            'description': 'Event registration page with agenda, speaker and signup form.',
            'category': 'landing',
            'tags': ['landing', 'webinar', 'event'],
            'prompt': 'Webinar registration page with agenda, speaker and signup form',
            'html': _template_html(
                'Webinar — Registration',
                '<header data-purl-section="header"><strong>Northstar</strong>'
                '<nav aria-label="Main"><a href="#register">Register</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Designing pages that convert</h1>'
                '<p>Live session · Thursday 18:00 CET · 45 minutes + Q&amp;A</p>'
                '<a class="btn" href="#register">Save my seat</a></section>'
                '<section data-purl-section="agenda"><h2>Agenda</h2>'
                '<div class="grid"><div class="card"><h3>01 · Message</h3><p>Find the one promise worth leading with.</p></div>'
                '<div class="card"><h3>02 · Structure</h3><p>Order sections around the decision journey.</p></div>'
                '<div class="card"><h3>03 · Proof</h3><p>Place evidence where doubt appears.</p></div></div></section>'
                '<section id="register" data-purl-section="form"><h2>Register free</h2>'
                '<form><label for="email">Email</label><input id="email" type="email" required>'
                '<button class="btn" type="submit">Register</button></form></section></main>'
                '<footer data-purl-section="footer"><p>© Northstar. We respect your inbox.</p></footer>',
            ),
        },
        {
            'name': 'Waitlist landing',
            'description': 'Early-access waitlist page with a single email capture and social proof.',
            'category': 'landing',
            'tags': ['landing', 'waitlist', 'launch'],
            'prompt': 'Waitlist landing page for an early-access product with email capture',
            'html': _template_html(
                'Join the waitlist',
                '<header data-purl-section="header"><strong>Northstar</strong>'
                '<nav aria-label="Main"><a href="#waitlist">Join</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Be first to try the new workspace</h1>'
                '<p>Early access opens in small batches. Leave your email and we will save your spot.</p>'
                '<form id="waitlist" data-purl-section="form"><label for="email">Email</label>'
                '<input id="email" type="email" placeholder="you@company.com" required>'
                '<button class="btn" type="submit">Join the waitlist</button></form></section>'
                '<section data-purl-section="proof"><h2>Already 2,400+ people in line</h2>'
                '<p>No spam. One email when your invite is ready.</p></section></main>'
                '<footer data-purl-section="footer"><p>© Northstar. Unsubscribe anytime.</p></footer>',
            ),
        },
    ]


def _ecommerce_templates() -> list[dict[str, Any]]:
    return [
        {
            'name': 'Storefront home',
            'description': 'Shop home with hero, product grid and trust bar.',
            'category': 'ecommerce',
            'tags': ['ecommerce', 'shop', 'storefront'],
            'prompt': 'Storefront home page for a small online shop with product grid and trust bar',
            'html': _template_html(
                'Storefront — Home',
                '<header data-purl-section="header"><strong>Atelier</strong>'
                '<nav aria-label="Main"><a href="#shop">Shop</a><a href="#story">Story</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Objects for slower mornings</h1>'
                '<p>Small-batch ceramics and textiles made to be used every day.</p>'
                '<a class="btn" href="#shop">Browse the collection</a></section>'
                '<section id="shop" data-purl-section="products"><h2>Featured</h2>'
                '<div class="grid"><article class="card"><h3>Stoneware mug</h3><p>$38 · In stock</p></article>'
                '<article class="card"><h3>Linen apron</h3><p>$64 · In stock</p></article>'
                '<article class="card"><h3>Pour-over set</h3><p>$92 · Low stock</p></article></div></section>'
                '<section data-purl-section="trust"><h2>Free shipping over $80</h2>'
                '<p>30-day returns · Secure checkout · Ships in 2 business days</p></section></main>'
                '<footer data-purl-section="footer"><p>© Atelier. Questions? hello@atelier.example</p></footer>',
            ),
        },
        {
            'name': 'Product launch',
            'description': 'Single-product launch page with buy box, details and reviews.',
            'category': 'ecommerce',
            'tags': ['ecommerce', 'product', 'launch'],
            'prompt': 'Product launch page with buy box, features and reviews',
            'html': _template_html(
                'Product launch',
                '<header data-purl-section="header"><strong>Atelier</strong>'
                '<nav aria-label="Main"><a href="#buy">Buy</a><a href="#reviews">Reviews</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>The everyday carry tumbler</h1>'
                '<p>Keeps drinks hot for 8 hours. Dishwasher safe. Built to last.</p>'
                '<a class="btn" href="#buy">Buy now — $42</a></section>'
                '<section id="buy" data-purl-section="buybox"><h2>Choose a finish</h2>'
                '<div class="grid"><div class="card"><h3>Matte clay</h3><p>$42 · Free shipping</p></div>'
                '<div class="card"><h3>Deep ink</h3><p>$42 · Free shipping</p></div></div></section>'
                '<section data-purl-section="features"><h2>Why people keep it</h2>'
                '<div class="grid"><div class="card"><h3>Leak-proof lid</h3><p>Tested on commutes and trails.</p></div>'
                '<div class="card"><h3>Easy care</h3><p>Rinse or run through the dishwasher.</p></div></div></section>'
                '<section id="reviews" data-purl-section="reviews"><h2>Reviews</h2>'
                '<p>“The only bottle I have not lost or replaced in a year.” — Alex</p></section></main>'
                '<footer data-purl-section="footer"><p>© Atelier. 30-day returns.</p></footer>',
            ),
        },
    ]


def _content_templates() -> list[dict[str, Any]]:
    return [
        {
            'name': 'Case study',
            'description': 'Customer story with challenge, solution, results and quote.',
            'category': 'editorial',
            'tags': ['content', 'case-study', 'editorial'],
            'prompt': 'Customer case study page with challenge, solution, results and quote',
            'html': _template_html(
                'Case study — Northstar',
                '<header data-purl-section="header"><strong>Northstar</strong>'
                '<nav aria-label="Main"><a href="#results">Results</a></nav></header>'
                '<main><article><section data-purl-section="hero"><h1>How Lumen cut onboarding time by 42%</h1>'
                '<p>Published March 2026 · 6 min read</p></section>'
                '<section data-purl-section="challenge"><h2>Challenge</h2>'
                '<p>New customers took nine days to reach their first meaningful result.</p></section>'
                '<section data-purl-section="solution"><h2>Solution</h2>'
                '<p>We rebuilt the first-run flow around one guided setup path.</p></section>'
                '<section id="results" data-purl-section="results"><h2>Results</h2>'
                '<div class="grid"><div class="card"><h3>42%</h3><p>Faster onboarding</p></div>'
                '<div class="card"><h3>+18%</h3><p>Activation rate</p></div></div></section>'
                '<section data-purl-section="quote"><blockquote>“The new flow finally explains the value in the first minute.”</blockquote>'
                '<p>— Jordan Lee, Head of Product</p></section></article></main>'
                '<footer data-purl-section="footer"><p>© Northstar</p></footer>',
            ),
        },
        {
            'name': 'Documentation page',
            'description': 'Docs layout with sidebar navigation and readable content.',
            'category': 'docs',
            'tags': ['content', 'docs', 'reference'],
            'prompt': 'Documentation page with sidebar navigation and code example',
            'html': _template_html(
                'Docs — Getting started',
                '<header data-purl-section="header"><strong>Northstar Docs</strong>'
                '<nav aria-label="Main"><a href="#start">Getting started</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Getting started</h1>'
                '<p>Install the package and render your first page in under five minutes.</p></section>'
                '<section data-purl-section="install"><h2>Install</h2>'
                '<pre><code>npm install @northstar/ui</code></pre></section>'
                '<section data-purl-section="usage"><h2>Use it</h2>'
                '<p>Import the component, pass your content and publish.</p>'
                '<pre><code>import { Page } from "@northstar/ui";</code></pre></section></main>'
                '<footer data-purl-section="footer"><p>© Northstar Docs</p></footer>',
            ),
        },
        {
            'name': 'FAQ page',
            'description': 'Question-and-answer page with accessible disclosure sections.',
            'category': 'content',
            'tags': ['content', 'faq', 'support'],
            'prompt': 'FAQ page with common questions and clear answers',
            'html': _template_html(
                'FAQ — Northstar',
                '<header data-purl-section="header"><strong>Northstar</strong>'
                '<nav aria-label="Main"><a href="#faq">FAQ</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Frequently asked questions</h1>'
                '<p>Short answers to the questions we hear most often.</p></section>'
                '<section id="faq" data-purl-section="faq">'
                '<details><summary>How long does setup take?</summary><p>Most teams are live in under ten minutes.</p></details>'
                '<details><summary>Can I cancel anytime?</summary><p>Yes. Cancel from billing settings with no penalty.</p></details>'
                '<details><summary>Do you offer support?</summary><p>Email support is included on every plan.</p></details>'
                '</section></main>'
                '<footer data-purl-section="footer"><p>© Northstar</p></footer>',
            ),
        },
    ]


def _contact_templates() -> list[dict[str, Any]]:
    return [
        {
            'name': 'Contact page',
            'description': 'Contact page with an accessible form, address, phone and hours.',
            'category': 'contact',
            'tags': ['contact', 'form', 'local'],
            'prompt': 'Contact page with an accessible form, address, phone and opening hours',
            'html': _template_html(
                'Contact — Northstar',
                '<header data-purl-section="header"><strong>Northstar</strong>'
                '<nav aria-label="Main"><a href="#contact">Contact</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Talk to us</h1>'
                '<p>Questions, quotes or feedback — we usually reply within one business day.</p></section>'
                '<section id="contact" data-purl-section="contact"><h2>Send a message</h2>'
                '<form name="contact" data-purl-section="form">'
                '<label for="name">Name</label><input id="name" name="name" type="text" required>'
                '<label for="email">Email</label><input id="email" name="email" type="email" required>'
                '<label for="message">Message</label><textarea id="message" name="message" rows="5" required></textarea>'
                '<button class="btn" type="submit">Send message</button></form>'
                '<address>12 Market Street, Portland, OR 97205</address>'
                '<p>Phone: <a href="tel:+15550101234">+1 (555) 010-1234</a></p>'
                '<p data-purl-section="hours">Mon–Fri 9:00–18:00</p></section></main>'
                '<footer data-purl-section="footer"><p>© Northstar</p></footer>',
            ),
        },
        {
            'name': 'Booking request',
            'description': 'Appointment request page with date, service and contact fields.',
            'category': 'contact',
            'tags': ['booking', 'form', 'services'],
            'prompt': 'Booking request page with date, service and contact fields',
            'html': _template_html(
                'Book a visit — Northstar',
                '<header data-purl-section="header"><strong>Northstar</strong>'
                '<nav aria-label="Main"><a href="#booking">Book</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Book a visit</h1>'
                '<p>Choose a service and a preferred date. We will confirm by email.</p></section>'
                '<section id="booking" data-purl-section="booking"><h2>Request an appointment</h2>'
                '<form name="booking" data-purl-section="form">'
                '<label for="name">Name</label><input id="name" name="name" type="text" required>'
                '<label for="email">Email</label><input id="email" name="email" type="email" required>'
                '<label for="service">Service</label><select id="service" name="service">'
                '<option>Consultation</option><option>Installation</option><option>Repair</option></select>'
                '<label for="date">Preferred date</label><input id="date" name="date" type="date">'
                '<button class="btn" type="submit">Request booking</button></form></section></main>'
                '<footer data-purl-section="footer"><p>© Northstar</p></footer>',
            ),
        },
    ]


def _local_templates() -> list[dict[str, Any]]:
    return [
        {
            'name': 'Cafe / restaurant',
            'description': 'Local venue page with menu highlights, hours, address and phone.',
            'category': 'local',
            'tags': ['local', 'cafe', 'restaurant'],
            'prompt': 'Cafe or restaurant page with menu highlights, opening hours, address and phone',
            'html': _template_html(
                'Cafe — Northstar Coffee',
                '<header data-purl-section="header"><strong>Northstar Coffee</strong>'
                '<nav aria-label="Main"><a href="#menu">Menu</a><a href="#visit">Visit</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Slow coffee, baked daily</h1>'
                '<p>Small-batch roasts and fresh pastries in the old town.</p>'
                '<a class="btn" href="tel:+15550101234">Call to reserve</a></section>'
                '<section id="menu" data-purl-section="menu"><h2>Menu highlights</h2>'
                '<div class="grid"><div class="card"><h3>Filter coffee</h3><p>$4 · Single origin</p></div>'
                '<div class="card"><h3>Flat white</h3><p>$4.50 · House blend</p></div>'
                '<div class="card"><h3>Almond croissant</h3><p>$4 · Baked this morning</p></div></div></section>'
                '<section id="visit" data-purl-section="location"><h2>Visit us</h2>'
                '<address>12 Market Street, Portland, OR 97205</address>'
                '<p>Phone: <a href="tel:+15550101234">+1 (555) 010-1234</a></p>'
                '<p data-purl-section="hours">Mon–Fri 7:00–18:00 · Sat–Sun 8:00–17:00</p></section></main>'
                '<footer data-purl-section="footer"><p>© Northstar Coffee</p></footer>',
            ),
        },
        {
            'name': 'Service business',
            'description': 'Local service page with offer, service area, hours and phone CTA.',
            'category': 'local',
            'tags': ['local', 'services', 'booking'],
            'prompt': 'Local service business page with services, service area, hours and phone CTA',
            'html': _template_html(
                'Service business — Northstar Studio',
                '<header data-purl-section="header"><strong>Northstar Studio</strong>'
                '<nav aria-label="Main"><a href="#services">Services</a><a href="#contact">Contact</a></nav></header>'
                '<main><section data-purl-section="hero"><h1>Friendly help for your home</h1>'
                '<p>Trusted local team, transparent pricing and same-week appointments.</p>'
                '<a class="btn" href="tel:+15550101234">Call for a quote</a></section>'
                '<section id="services" data-purl-section="services"><h2>What we do</h2>'
                '<div class="grid"><div class="card"><h3>Repairs</h3><p>Fast fixes with a clear estimate.</p></div>'
                '<div class="card"><h3>Installations</h3><p>Done right the first time.</p></div>'
                '<div class="card"><h3>Maintenance</h3><p>Keep everything running smoothly.</p></div></div></section>'
                '<section id="contact" data-purl-section="location"><h2>Contact</h2>'
                '<address>48 Oak Avenue, Portland, OR 97209</address>'
                '<p>Phone: <a href="tel:+15550101234">+1 (555) 010-1234</a></p>'
                '<p data-purl-section="hours">Mon–Sat 8:00–18:00</p></section></main>'
                '<footer data-purl-section="footer"><p>© Northstar Studio</p></footer>',
            ),
        },
    ]


def _legal_templates() -> list[dict[str, Any]]:
    return [
        {
            'name': 'Privacy policy',
            'description': 'Plain-language privacy policy starter with cookies and rights sections.',
            'category': 'legal',
            'tags': ['legal', 'privacy', 'compliance'],
            'prompt': 'Privacy policy page with data collection, cookies, sharing and rights sections',
            'html': _template_html(
                'Privacy policy',
                '<header data-purl-section="header"><strong>Northstar</strong>'
                '<nav aria-label="Main"><a href="#contact">Contact</a></nav></header>'
                '<main><article><section data-purl-section="hero"><h1>Privacy policy</h1>'
                '<p>Last updated: March 2026</p></section>'
                '<section data-purl-section="data"><h2>What we collect</h2>'
                '<p>We collect the details you submit through forms, plus basic usage data.</p></section>'
                '<section data-purl-section="cookies"><h2>Cookies</h2>'
                '<p>We use essential cookies and, with consent, analytics cookies.</p></section>'
                '<section data-purl-section="rights"><h2>Your rights</h2>'
                '<p>You can request access, correction or deletion of your personal data.</p></section>'
                '<section id="contact" data-purl-section="contact"><h2>Contact</h2>'
                '<p>Questions? Email privacy@example.com.</p></section></article></main>'
                '<footer data-purl-section="footer"><p>© Northstar. Replace this starter with legal advice.</p></footer>',
            ),
        },
        {
            'name': 'Terms of service',
            'description': 'Terms of service starter with acceptable use and liability sections.',
            'category': 'legal',
            'tags': ['legal', 'terms', 'compliance'],
            'prompt': 'Terms of service page with acceptance, use, payments and liability sections',
            'html': _template_html(
                'Terms of service',
                '<header data-purl-section="header"><strong>Northstar</strong>'
                '<nav aria-label="Main"><a href="#contact">Contact</a></nav></header>'
                '<main><article><section data-purl-section="hero"><h1>Terms of service</h1>'
                '<p>Last updated: March 2026</p></section>'
                '<section data-purl-section="acceptance"><h2>Acceptance</h2>'
                '<p>By using this site you agree to these terms.</p></section>'
                '<section data-purl-section="use"><h2>Acceptable use</h2>'
                '<p>Do not misuse the service or attempt to disrupt it.</p></section>'
                '<section data-purl-section="payments"><h2>Payments</h2>'
                '<p>Paid plans renew automatically until cancelled.</p></section>'
                '<section data-purl-section="liability"><h2>Liability</h2>'
                '<p>The service is provided as is, to the extent permitted by law.</p></section>'
                '<section id="contact" data-purl-section="contact"><h2>Contact</h2>'
                '<p>Questions? Email legal@example.com.</p></section></article></main>'
                '<footer data-purl-section="footer"><p>© Northstar. Replace this starter with legal advice.</p></footer>',
            ),
        },
    ]


BUILTIN_PLUGINS: list[dict[str, Any]] = [
    {
        'id': 'seo-social',
        'name': 'SEO & Social',
        'version': '1.0.0',
        'description': 'Adds meta description, Open Graph, Twitter cards and WebSite JSON-LD.',
        'category': 'seo',
        'prompt': (
            'Include a concise meta description, Open Graph and Twitter card tags, and a '
            'WebSite JSON-LD block. Use one clear H1 and semantic headings.'
        ),
        'postprocess': ['seo'],
    },
    {
        'id': 'structured-data',
        'name': 'Structured Data',
        'version': '1.0.0',
        'description': 'Adds WebPage, Article, Product and FAQPage JSON-LD for rich search results.',
        'category': 'seo',
        'prompt': (
            'Use semantic HTML for articles, products and FAQs (headings, <time>, <details>) '
            'so structured data can be extracted.'
        ),
        'postprocess': ['schema'],
    },
    {
        'id': 'local-business',
        'name': 'Local Business',
        'version': '1.0.0',
        'description': 'Adds LocalBusiness JSON-LD plus cafe and service-business templates.',
        'category': 'local',
        'prompt': (
            'For local businesses include the business name, address, phone (tel: link), opening '
            'hours, service area and a clear contact or booking CTA.'
        ),
        'postprocess': ['localbusiness'],
        'templates': _local_templates(),
    },
    {
        'id': 'forms-design',
        'name': 'Forms & Booking',
        'version': '1.0.0',
        'description': 'Adds accessible contact and booking page templates.',
        'category': 'forms',
        'group': 'design',
        'prompt': (
            'Use semantic forms with visible labels, clear focus states, helpful validation '
            'messages and a single obvious submit action.'
        ),
        'templates': _contact_templates(),
    },
    {
        'id': 'pwa',
        'name': 'PWA & Mobile',
        'version': '1.0.0',
        'description': 'Adds a web app manifest, theme color and mobile meta tags.',
        'category': 'mobile',
        'prompt': (
            'Keep mobile navigation simple, touch targets at least 44px and content readable '
            'at 320px.'
        ),
        'postprocess': ['pwa'],
    },
    {
        'id': 'a11y-pro',
        'name': 'Accessibility Pro',
        'version': '1.0.0',
        'description': 'Adds a skip link, focus styles, landmarks and alt/label fixes.',
        'category': 'accessibility',
        'prompt': (
            'Meet WCAG 2.2 AA: landmarks, a skip link, visible focus states, labelled '
            'controls, descriptive alt text and reduced-motion support.'
        ),
        'postprocess': ['a11y'],
    },
    {
        'id': 'performance',
        'name': 'Performance',
        'version': '1.0.0',
        'description': 'Lazy-loads images and iframes and adds async decoding.',
        'category': 'performance',
        'prompt': (
            'Keep the page lightweight: avoid heavy libraries, use one or two font families, '
            'lazy-load below-the-fold media and reserve space for images to avoid layout shift.'
        ),
        'postprocess': ['performance'],
    },
    {
        'id': 'rtl-ready',
        'name': 'RTL & Localization',
        'version': '1.0.0',
        'description': 'Sets document direction and language for RTL locales and logical CSS.',
        'category': 'localization',
        'prompt': (
            'Use logical CSS properties (margin-inline, padding-inline, inset-inline), avoid '
            'direction-specific floats and keep layouts mirrorable for RTL languages.'
        ),
        'postprocess': ['rtl'],
    },
    {
        'id': 'legal-consent',
        'name': 'Legal & Consent',
        'version': '1.0.0',
        'description': 'Adds a cookie consent banner and safe external link attributes.',
        'category': 'legal',
        'prompt': (
            'Include an accessible cookie consent notice and make external links safe with '
            'rel="noopener noreferrer".'
        ),
        'postprocess': ['consent'],
        'templates': _legal_templates(),
    },
    {
        'id': 'conversion-cta',
        'name': 'Conversion & CTA',
        'version': '1.0.0',
        'description': 'Conversion-focused copy guidance plus landing presets and templates.',
        'category': 'conversion',
        'prompt': (
            'Structure the page around one primary action: benefit-led headline, proof near '
            'each CTA, risk reversal and a clear closing call to action.'
        ),
        'presets': [
            {
                'name': 'Direct response',
                'description': 'Benefit-led headline, repeated CTA and concrete proof',
                'swatch': ['#FFF8F0', '#1A1A1A', '#E4572E'],
                'fragment': (
                    'Use a direct-response landing structure: benefit-led headline, one primary '
                    'CTA repeated at key scroll points, concrete proof (numbers, testimonials), '
                    'risk reversal and a closing CTA. Keep copy specific and action-oriented.'
                ),
            },
            {
                'name': 'Trust first',
                'description': 'Calm, proof-heavy layout for considered purchases',
                'swatch': ['#F5F7FA', '#0F172A', '#0E7490'],
                'fragment': (
                    'Lead with trust: credentials, client logos, transparent pricing, guarantees '
                    'and testimonials near every CTA. Use calm spacing, clear labels and a '
                    'restrained palette.'
                ),
            },
        ],
        'templates': _conversion_templates(),
    },
    {
        'id': 'ecommerce-kit',
        'name': 'E-commerce Kit',
        'version': '1.0.0',
        'description': 'Product and storefront presets and templates for online shops.',
        'category': 'commerce',
        'prompt': (
            'For commerce pages include product cards with price and availability, clear '
            'shipping and returns information, and trust signals near the buy action.'
        ),
        'presets': [
            {
                'name': 'Boutique warm',
                'description': 'Tactile, warm shop aesthetic with serif display type',
                'swatch': ['#FBF6EF', '#2B2118', '#B4532A'],
                'fragment': (
                    'Use a warm boutique shop aesthetic: tactile product photography, generous '
                    'whitespace, serif display headings, muted earthy palette and clear '
                    'price/availability hierarchy.'
                ),
            },
            {
                'name': 'Shop minimal',
                'description': 'Crisp product grid and fast-scanning typography',
                'swatch': ['#FFFFFF', '#111111', '#2563EB'],
                'fragment': (
                    'Use a minimal storefront: crisp product grid, strong price and variant '
                    'hierarchy, sticky add-to-cart, clear shipping/returns notes and '
                    'fast-scanning typography.'
                ),
            },
        ],
        'templates': _ecommerce_templates(),
    },
    {
        'id': 'content-studio',
        'name': 'Content Studio',
        'version': '1.0.0',
        'description': 'Editorial presets and templates for blogs, docs and case studies.',
        'category': 'content',
        'prompt': (
            'For content pages prioritize readability: 60-75ch measure, clear hierarchy, '
            'byline/date metadata, pull quotes and related links.'
        ),
        'presets': [
            {
                'name': 'Editorial serif',
                'description': 'Serif display and body pairing with a readable measure',
                'swatch': ['#F7F3EA', '#1C1917', '#9A3412'],
                'fragment': (
                    'Use an editorial reading layout: serif display and body pairing, 65-75ch '
                    'measure, a lead paragraph, pull quotes, byline/date metadata and generous '
                    'line-height.'
                ),
            },
            {
                'name': 'Newsletter clean',
                'description': 'Single-column newsletter with scannable sections',
                'swatch': ['#FFFFFF', '#0F172A', '#DC2626'],
                'fragment': (
                    'Use a clean newsletter layout: single column, strong subject-line headline, '
                    'short scannable sections, inline links, clear subscribe CTA and minimal chrome.'
                ),
            },
        ],
        'templates': _content_templates(),
    },
    {
        'id': 'brand-kit',
        'name': 'Brand Kit',
        'version': '1.0.0',
        'description': 'Keeps colors, typography and logo consistent with the project brand kit.',
        'category': 'brand',
        'group': 'design',
        'prompt': (
            'Use the project brand kit consistently: one primary color, one accent, one neutral '
            'scale and one display/body font pairing. Never introduce unrelated colors or fonts.'
        ),
    },
    {
        'id': 'typography-pairing',
        'name': 'Typography Pairing',
        'version': '1.0.0',
        'description': 'Adds curated display/body font pairings and type-scale guidance.',
        'category': 'typography',
        'group': 'design',
        'prompt': (
            'Use a deliberate display/body font pairing with a clear type scale (1.25-1.333), '
            'at most two families, line-height 1.5-1.7 for body and 1.05-1.2 for display.'
        ),
        'presets': [
            {
                'name': 'Editorial contrast',
                'description': 'Serif display with a clean sans body and generous measure',
                'swatch': ['#F7F3EA', '#1C1917', '#9A3412'],
                'fragment': (
                    'Pair a high-contrast serif display face with a neutral sans body face. '
                    'Use a 1.333 type scale, tight display leading and 1.6 body leading.'
                ),
            },
            {
                'name': 'Geometric clarity',
                'description': 'Geometric display sans with a humanist body sans',
                'swatch': ['#F8FAFC', '#0F172A', '#2563EB'],
                'fragment': (
                    'Pair a geometric display sans with a humanist body sans. Use a 1.25 type '
                    'scale, strong weight contrast and generous whitespace.'
                ),
            },
        ],
    },
    {
        'id': 'palette-contrast',
        'name': 'Palette & Contrast',
        'version': '1.0.0',
        'description': 'Enforces a restrained palette and WCAG AA contrast.',
        'category': 'color',
        'group': 'design',
        'prompt': (
            'Use a restrained 5-7 color palette with WCAG AA contrast (4.5:1 body text, 3:1 large '
            'text and UI). One primary, one accent, a neutral scale; avoid low-contrast gray-on-gray.'
        ),
    },
    {
        'id': 'layout-grid',
        'name': 'Layout Grid',
        'version': '1.0.0',
        'description': 'Adds a consistent 12-column grid and spacing rhythm.',
        'category': 'layout',
        'group': 'design',
        'prompt': (
            'Use a consistent 12-column grid, an 8px spacing rhythm, a 1200-1280px content '
            'width and generous section padding. Align every section to the same grid.'
        ),
    },
    {
        'id': 'motion-presets',
        'name': 'Motion Presets',
        'version': '1.0.0',
        'description': 'Adds restrained entrance and hover motion with reduced-motion support.',
        'category': 'motion',
        'group': 'design',
        'prompt': (
            'Add restrained motion: 150-300ms ease-out transitions for hover/focus, one subtle '
            'entrance animation per section, and @media (prefers-reduced-motion: reduce) '
            'disabling non-essential motion.'
        ),
        'postprocess': ['motion'],
    },
    {
        'id': 'component-library',
        'name': 'Component Library',
        'version': '1.0.0',
        'description': 'Defines reusable buttons, cards, inputs and navigation with consistent states.',
        'category': 'components',
        'group': 'design',
        'prompt': (
            'Define a small reusable component set (button, card, input, nav, badge, modal) with '
            'consistent class naming, default/hover/focus/disabled states and spacing. Reuse '
            'these components across sections instead of one-off styles.'
        ),
        'postprocess': ['components'],
        'presets': [
            {
                'name': 'Product UI kit',
                'description': 'Buttons, cards, inputs and badges for a product landing page',
                'swatch': ['#F8FAFC', '#0F172A', '#2563EB'],
                'fragment': (
                    'Build a compact product UI kit: primary/secondary buttons, feature cards, '
                    'form inputs and status badges with shared radius, border and focus styles.'
                ),
            },
            {
                'name': 'Editorial kit',
                'description': 'Article cards, pull quotes, tags and links for editorial layouts',
                'swatch': ['#F7F3EA', '#1C1917', '#9A3412'],
                'fragment': (
                    'Build an editorial component kit: article cards, pull quotes, tag chips, '
                    'byline rows and underlined links with consistent rhythm and states.'
                ),
            },
        ],
    },
    {
        'id': 'icon-library',
        'name': 'Icon & Illustration Library',
        'version': '1.0.0',
        'description': 'Keeps icons and illustrations in one coherent stroke and color style.',
        'category': 'imagery',
        'group': 'design',
        'prompt': (
            'Use one consistent icon style (inline SVG, 1.5-2px stroke, 24px grid, currentColor) '
            'and one coherent illustration style. Never mix emoji, filled and outline icons in '
            'the same page.'
        ),
        'postprocess': ['icons'],
        'presets': [
            {
                'name': 'Outline icons',
                'description': 'Minimal 1.5px outline icons with currentColor',
                'swatch': ['#FFFFFF', '#111827', '#6366F1'],
                'fragment': (
                    'Use minimal outline SVG icons with 1.5px stroke, rounded caps and '
                    'currentColor so they inherit text color.'
                ),
            },
            {
                'name': 'Duotone illustrations',
                'description': 'Two-color geometric illustrations with a restrained palette',
                'swatch': ['#FFF7ED', '#7C2D12', '#FB923C'],
                'fragment': (
                    'Use two-color geometric illustrations built from simple shapes in the brand '
                    'primary and accent colors, with generous negative space.'
                ),
            },
        ],
    },
]

_BUILTIN_BY_ID = {item['id']: item for item in BUILTIN_PLUGINS}


def _loads_dict(value: str | None) -> dict:
    if not value:
        return {}
    try:
        parsed = json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _loads_list(value: str | None) -> list[str]:
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return []
    return [str(item) for item in parsed] if isinstance(parsed, list) else []


def _slugify(value: str) -> str:
    slug = re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')[:64]
    return slug or 'plugin'


def _row_to_dict(row: Plugin) -> dict:
    manifest = _loads_dict(row.manifest)
    return {
        'id': row.id,
        'slug': row.slug,
        'name': row.name,
        'version': row.version,
        'description': row.description or '',
        'manifest': manifest,
        'preset_slugs': _loads_list(row.preset_slugs),
        'template_slugs': _loads_list(row.template_slugs),
        'enabled': bool(row.enabled),
        'builtin': bool(row.builtin),
        'category': str(manifest.get('category') or ('builtin' if row.builtin else 'custom')),
        'group': str(
            manifest.get('group')
            or _PLUGIN_GROUPS.get(row.slug, 'design' if row.builtin else 'custom')
        ),
        'created_at': row.created_at,
    }


def _validate_manifest(raw: dict) -> dict:
    if not isinstance(raw, dict):
        raise PluginError('Plugin manifest must be a JSON object', 422)
    name = str(raw.get('name') or '').strip()
    if not name:
        raise PluginError('Plugin manifest needs a name', 422)
    slug = str(raw.get('id') or raw.get('slug') or _slugify(name)).strip().lower()
    if not _SLUG_RE.fullmatch(slug):
        raise PluginError('Plugin id must contain lowercase letters, digits and hyphens', 422)
    if slug in _BUILTIN_BY_ID:
        raise PluginError('Plugin id is reserved by a built-in plugin', 409)
    presets = raw.get('presets') or []
    templates = raw.get('templates') or []
    if not isinstance(presets, list) or not isinstance(templates, list):
        raise PluginError('presets and templates must be arrays', 422)
    if len(presets) > 20 or len(templates) > 20:
        raise PluginError('A plugin can add at most 20 items per type', 422)
    prompt = str(raw.get('prompt') or '').strip()
    head = str(raw.get('head') or '').strip()
    body = str(raw.get('body') or '').strip()
    if len(prompt) > 2000:
        raise PluginError('Plugin prompt must be at most 2000 characters', 422)
    if len(head) > 4000:
        raise PluginError('Plugin head snippet must be at most 4000 characters', 422)
    if len(body) > 8000:
        raise PluginError('Plugin body snippet must be at most 8000 characters', 422)
    postprocess_raw = raw.get('postprocess') or []
    if isinstance(postprocess_raw, str):
        postprocess = [postprocess_raw]
    elif isinstance(postprocess_raw, list):
        postprocess = [str(item) for item in postprocess_raw]
    else:
        raise PluginError('postprocess must be a string or an array', 422)
    for item in postprocess:
        if item not in _POSTPROCESS:
            raise PluginError(f'Unknown postprocess step: {item}', 422)
    if not presets and not templates and not prompt and not head and not body:
        raise PluginError('Plugin adds no presets, templates, prompt or snippets', 422)
    for item in presets:
        if not isinstance(item, dict) or not str(item.get('name') or '').strip():
            raise PluginError('Each preset needs a name', 422)
        if len(str(item.get('fragment') or '').strip()) < 10:
            raise PluginError('Each preset needs a style fragment', 422)
    for item in templates:
        if not isinstance(item, dict) or not str(item.get('name') or '').strip():
            raise PluginError('Each template needs a name', 422)
        if len(str(item.get('html') or '').strip()) < 20:
            raise PluginError('Each template needs HTML content', 422)
    return {
        'id': slug,
        'name': name[:160],
        'version': str(raw.get('version') or '1.0.0')[:40],
        'description': str(raw.get('description') or '')[:500],
        'category': str(raw.get('category') or 'custom')[:40],
        'group': str(raw.get('group') or 'custom')[:20],
        'prompt': prompt,
        'head': head,
        'body': body,
        'postprocess': postprocess,
        'presets': presets,
        'templates': templates,
    }


async def _create_assets(manifest: dict) -> tuple[list[str], list[str]]:
    preset_slugs: list[str] = []
    for item in manifest.get('presets') or []:
        created = await create_custom_preset(
            str(item['name']),
            str(item.get('description') or ''),
            [str(color) for color in (item.get('swatch') or [])][:3],
            str(item['fragment']),
        )
        preset_slugs.append(created['id'])
    template_slugs: list[str] = []
    for item in manifest.get('templates') or []:
        created = await create_custom_template(
            name=str(item['name']),
            description=str(item.get('description') or ''),
            category=str(item.get('category') or 'landing'),
            tags=[str(tag) for tag in (item.get('tags') or [])][:10],
            preset=item.get('preset'),
            prompt=str(item.get('prompt') or ''),
            html=str(item['html']),
        )
        template_slugs.append(created['slug'])
    return preset_slugs, template_slugs


async def _delete_assets(row: Plugin) -> None:
    for slug in _loads_list(row.preset_slugs):
        await delete_custom_preset(slug)
    for slug in _loads_list(row.template_slugs):
        await delete_custom_template(slug)
    row.preset_slugs = '[]'
    row.template_slugs = '[]'


async def seed_builtin_plugins() -> None:
    """Ensure every built-in plugin has a row (disabled by default)."""
    try:
        async with async_session_factory() as session:
            rows = (await session.execute(select(Plugin))).scalars().all()
            by_slug = {row.slug: row for row in rows}
            changed = False
            for manifest in BUILTIN_PLUGINS:
                slug = manifest['id']
                row = by_slug.get(slug)
                if row is None:
                    session.add(
                        Plugin(
                            slug=slug,
                            name=manifest['name'],
                            version=manifest['version'],
                            description=manifest['description'],
                            manifest=json.dumps(manifest, ensure_ascii=False),
                            preset_slugs='[]',
                            template_slugs='[]',
                            enabled=False,
                            builtin=True,
                        )
                    )
                    changed = True
                elif row.builtin:
                    row.name = manifest['name']
                    row.version = manifest['version']
                    row.description = manifest['description']
                    row.manifest = json.dumps(manifest, ensure_ascii=False)
                    changed = True
            builtin_ids = {item['id'] for item in BUILTIN_PLUGINS}
            for row in rows:
                if row.builtin and row.slug not in builtin_ids:
                    await _delete_assets(row)
                    await session.delete(row)
                    changed = True
            if changed:
                await session.commit()
    except Exception:  # noqa: BLE001 — seeding must never block startup
        return


async def list_plugins(db: AsyncSession) -> dict:
    rows = (await db.execute(select(Plugin).order_by(Plugin.id))).scalars().all()
    custom = [_row_to_dict(row) for row in rows if not row.builtin]
    order = {item['id']: index for index, item in enumerate(BUILTIN_PLUGINS)}
    catalog = sorted(
        (_row_to_dict(row) for row in rows if row.builtin),
        key=lambda item: order.get(item['slug'], 999),
    )
    return {
        'plugins': custom,
        'catalog': catalog,
        'active': [item['slug'] for item in custom + catalog if item['enabled']],
    }


async def install_plugin(db: AsyncSession, raw: dict) -> dict:
    manifest = _validate_manifest(raw)
    existing = (
        await db.execute(select(Plugin).where(Plugin.slug == manifest['id']))
    ).scalar_one_or_none()
    if existing is not None and existing.builtin:
        raise PluginError('Plugin id is reserved by a built-in plugin', 409)
    if existing is not None:
        await _delete_assets(existing)
    preset_slugs, template_slugs = await _create_assets(manifest)
    if existing is not None:
        existing.name = manifest['name']
        existing.version = manifest['version']
        existing.description = manifest['description']
        existing.manifest = json.dumps(manifest, ensure_ascii=False)
        existing.preset_slugs = json.dumps(preset_slugs)
        existing.template_slugs = json.dumps(template_slugs)
        existing.enabled = True
        existing.builtin = False
        await db.flush()
        await db.refresh(existing)
        return _row_to_dict(existing)
    row = Plugin(
        slug=manifest['id'],
        name=manifest['name'],
        version=manifest['version'],
        description=manifest['description'],
        manifest=json.dumps(manifest, ensure_ascii=False),
        preset_slugs=json.dumps(preset_slugs),
        template_slugs=json.dumps(template_slugs),
        enabled=True,
        builtin=False,
    )
    db.add(row)
    await db.flush()
    await db.refresh(row)
    return _row_to_dict(row)


async def uninstall_plugin(db: AsyncSession, slug: str) -> None:
    row = (await db.execute(select(Plugin).where(Plugin.slug == slug))).scalar_one_or_none()
    if row is None:
        raise PluginError('Plugin not found', 404)
    if row.builtin:
        raise PluginError('Built-in plugins can only be disabled', 400)
    await _delete_assets(row)
    await db.delete(row)
    await db.flush()


async def set_plugin_enabled(db: AsyncSession, slug: str, enabled: bool) -> dict:
    row = (await db.execute(select(Plugin).where(Plugin.slug == slug))).scalar_one_or_none()
    if row is None:
        raise PluginError('Plugin not found', 404)
    if enabled and not row.enabled:
        manifest = _loads_dict(row.manifest)
        if not _loads_list(row.preset_slugs) and not _loads_list(row.template_slugs):
            preset_slugs, template_slugs = await _create_assets(manifest)
            row.preset_slugs = json.dumps(preset_slugs)
            row.template_slugs = json.dumps(template_slugs)
        row.enabled = True
    elif not enabled and row.enabled:
        await _delete_assets(row)
        row.enabled = False
    await db.flush()
    await db.refresh(row)
    return _row_to_dict(row)


async def get_enabled_plugins() -> list[dict]:
    """Return enabled plugins with their parsed manifests (best-effort)."""
    try:
        async with async_session_factory() as session:
            rows = (
                (
                    await session.execute(
                        select(Plugin).where(Plugin.enabled.is_(True)).order_by(Plugin.id)
                    )
                )
                .scalars()
                .all()
            )
            return [
                {
                    'slug': row.slug,
                    'name': row.name,
                    'builtin': bool(row.builtin),
                    'manifest': _loads_dict(row.manifest),
                }
                for row in rows
            ]
    except Exception:  # noqa: BLE001 — DB failure must not break generation
        return []


def plugin_prompt_block(plugins: Sequence[dict] | None) -> str:
    if not plugins:
        return ''
    lines = ['ACTIVE PLUGINS — apply these extra requirements without breaking the base contract:']
    total = 0
    for plugin in plugins:
        manifest = plugin.get('manifest') or {}
        prompt = str(manifest.get('prompt') or '').strip()
        if not prompt:
            continue
        name = str(plugin.get('name') or manifest.get('name') or plugin.get('slug') or 'Plugin')
        line = f'- {name}: {prompt}'
        if total + len(line) > 6000:
            break
        lines.append(line)
        total += len(line)
    return '\n'.join(lines) if len(lines) > 1 else ''


def _resolve_lang(html_tag: Any, prompt: str, lang: str | None) -> str:
    explicit = (lang or html_tag.get('lang') or '').strip().lower()
    if _RTL_CHAR_RE.search(prompt or ''):
        return 'ar'
    if explicit:
        return explicit.split('-')[0]
    from app.services.mock_provider import detect_lang

    return detect_lang(prompt or '') or 'en'


def _ensure_meta(
    soup: BeautifulSoup, head: Any, attr: str, key: str, content: str, slug: str
) -> None:
    tag = soup.find('meta', attrs={attr: key})
    if tag is None:
        tag = soup.new_tag('meta')
        tag[attr] = key
        tag['content'] = content
        tag['data-purl-plugin'] = slug
        head.append(tag)
    elif not tag.get('content'):
        tag['content'] = content


def _page_title(soup: BeautifulSoup) -> str:
    title = ''
    if soup.title is not None:
        title = soup.title.get_text(' ', strip=True)
    if not title:
        h1 = soup.find('h1')
        title = h1.get_text(' ', strip=True) if h1 else 'Page'
    return re.sub(r'\s+', ' ', title).strip()


def _page_description(soup: BeautifulSoup, title: str) -> str:
    description = ''
    existing = soup.find('meta', attrs={'name': 'description'})
    if existing is not None:
        description = str(existing.get('content') or '').strip()
    if not description:
        paragraph = soup.find('p')
        description = paragraph.get_text(' ', strip=True) if paragraph else title
    return re.sub(r'\s+', ' ', description).strip()[:160]


def _apply_seo(soup: BeautifulSoup, head: Any, slug: str) -> None:
    title = _page_title(soup)
    description = _page_description(soup, title)
    _ensure_meta(soup, head, 'name', 'description', description, slug)
    _ensure_meta(soup, head, 'property', 'og:title', title, slug)
    _ensure_meta(soup, head, 'property', 'og:description', description, slug)
    _ensure_meta(soup, head, 'property', 'og:type', 'website', slug)
    _ensure_meta(soup, head, 'property', 'og:site_name', title, slug)
    _ensure_meta(soup, head, 'name', 'twitter:card', 'summary_large_image', slug)
    _ensure_meta(soup, head, 'name', 'twitter:title', title, slug)
    _ensure_meta(soup, head, 'name', 'twitter:description', description, slug)
    if soup.find('script', attrs={'type': 'application/ld+json', 'data-purl-plugin': slug}) is None:
        script = soup.new_tag('script')
        script['type'] = 'application/ld+json'
        script['data-purl-plugin'] = slug
        script.string = json.dumps(
            {
                '@context': 'https://schema.org',
                '@type': 'WebSite',
                'name': title,
                'description': description,
            },
            ensure_ascii=False,
        )
        head.append(script)


def _add_jsonld(soup: BeautifulSoup, head: Any, slug: str, schema_type: str, data: dict) -> None:
    if (
        soup.find(
            'script',
            attrs={
                'type': 'application/ld+json',
                'data-purl-plugin': slug,
                'data-schema-type': schema_type,
            },
        )
        is not None
    ):
        return
    script = soup.new_tag('script')
    script['type'] = 'application/ld+json'
    script['data-purl-plugin'] = slug
    script['data-schema-type'] = schema_type
    script.string = json.dumps(data, ensure_ascii=False)
    head.append(script)


def _faq_entries(soup: BeautifulSoup) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for details in soup.find_all('details'):
        summary = details.find('summary')
        if summary is None:
            continue
        question = summary.get_text(' ', strip=True)
        answer = details.get_text(' ', strip=True)
        if answer.startswith(question):
            answer = answer[len(question) :].strip()
        if question and answer:
            entries.append((question, answer[:500]))
    if entries:
        return entries[:10]
    for heading in soup.find_all(['h2', 'h3', 'h4']):
        question = heading.get_text(' ', strip=True)
        if not question.endswith('?'):
            continue
        parts: list[str] = []
        for sibling in heading.find_next_siblings():
            if sibling.name in ('h1', 'h2', 'h3', 'h4'):
                break
            text = sibling.get_text(' ', strip=True)
            if text:
                parts.append(text)
        if parts:
            entries.append((question, ' '.join(parts)[:500]))
        if len(entries) >= 10:
            break
    return entries


def _product_offer(soup: BeautifulSoup) -> tuple[str, str] | None:
    scope = soup.find(
        attrs={'data-purl-section': re.compile('product|shop|pricing|price', re.IGNORECASE)}
    )
    text = (scope or soup.body or soup).get_text(' ', strip=True)
    match = _PRICE_RE.search(text)
    if not match:
        return None
    currency = match.group('cur') or match.group('cur2') or match.group('cur3') or ''
    amount = match.group('amount') or match.group('amount2') or ''
    amount = amount.replace(',', '').strip()
    if not amount:
        return None
    currency_map = {
        '$': 'USD',
        '€': 'EUR',
        '£': 'GBP',
        '¥': 'JPY',
        '₽': 'RUB',
        'usd': 'USD',
        'eur': 'EUR',
        'gbp': 'GBP',
        'jpy': 'JPY',
        'rub': 'RUB',
    }
    return amount, currency_map.get(currency.lower(), 'USD')


def _apply_schema(soup: BeautifulSoup, head: Any, slug: str, lang: str) -> None:
    title = _page_title(soup)
    description = _page_description(soup, title)
    _add_jsonld(
        soup,
        head,
        slug,
        'WebPage',
        {
            '@context': 'https://schema.org',
            '@type': 'WebPage',
            'name': title,
            'description': description,
            'inLanguage': lang,
        },
    )
    article = soup.find('article') or soup.find('time')
    if article is None:
        article = soup.find(
            attrs={'data-purl-section': re.compile('article|post|blog|story', re.IGNORECASE)}
        )
    if article is not None:
        data: dict[str, Any] = {
            '@context': 'https://schema.org',
            '@type': 'Article',
            'headline': title,
            'description': description,
        }
        time_tag = soup.find('time')
        if time_tag is not None and time_tag.get('datetime'):
            data['datePublished'] = str(time_tag.get('datetime'))
        author = soup.find('meta', attrs={'name': 'author'})
        if author is not None and author.get('content'):
            data['author'] = {'@type': 'Person', 'name': str(author.get('content'))}
        _add_jsonld(soup, head, slug, 'Article', data)
    offer = _product_offer(soup)
    if offer is not None:
        amount, currency = offer
        _add_jsonld(
            soup,
            head,
            slug,
            'Product',
            {
                '@context': 'https://schema.org',
                '@type': 'Product',
                'name': title,
                'description': description,
                'offers': {
                    '@type': 'Offer',
                    'price': amount,
                    'priceCurrency': currency,
                    'availability': 'https://schema.org/InStock',
                },
            },
        )
    faq = _faq_entries(soup)
    if faq:
        _add_jsonld(
            soup,
            head,
            slug,
            'FAQPage',
            {
                '@context': 'https://schema.org',
                '@type': 'FAQPage',
                'mainEntity': [
                    {
                        '@type': 'Question',
                        'name': question,
                        'acceptedAnswer': {'@type': 'Answer', 'text': answer},
                    }
                    for question, answer in faq
                ],
            },
        )


def _ensure_head_link(
    soup: BeautifulSoup, head: Any, rel: str, href: str, slug: str, **attrs: str
) -> None:
    if soup.find('link', attrs={'rel': rel}) is not None:
        return
    link = soup.new_tag('link')
    link['rel'] = rel
    link['href'] = href
    link['data-purl-plugin'] = slug
    for key, value in attrs.items():
        link[key] = value
    head.append(link)


def _ensure_head_meta(soup: BeautifulSoup, head: Any, name: str, content: str, slug: str) -> None:
    if soup.find('meta', attrs={'name': name}) is not None:
        return
    meta = soup.new_tag('meta')
    meta['name'] = name
    meta['content'] = content
    meta['data-purl-plugin'] = slug
    head.append(meta)


def _apply_pwa(soup: BeautifulSoup, head: Any, slug: str) -> None:
    _ensure_head_link(soup, head, 'manifest', 'manifest.webmanifest', slug)
    _ensure_head_link(
        soup, head, 'apple-touch-icon', 'apple-touch-icon.svg', slug, type='image/svg+xml'
    )
    _ensure_head_meta(soup, head, 'theme-color', '#111111', slug)
    _ensure_head_meta(soup, head, 'mobile-web-app-capable', 'yes', slug)
    _ensure_head_meta(soup, head, 'apple-mobile-web-app-capable', 'yes', slug)
    _ensure_head_meta(soup, head, 'apple-mobile-web-app-status-bar-style', 'default', slug)


def _apply_netlifyforms(soup: BeautifulSoup, slug: str) -> None:
    for index, form in enumerate(soup.find_all('form')):
        if not form.get('data-netlify'):
            form['data-netlify'] = 'true'
        if not form.get('method'):
            form['method'] = 'POST'
        name = str(form.get('name') or form.get('id') or f'form-{index + 1}').strip()
        form['name'] = name
        if not form.get('netlify-honeypot'):
            form['netlify-honeypot'] = 'bot-field'
        if form.find('input', attrs={'name': 'form-name'}) is None:
            hidden = soup.new_tag('input')
            hidden['type'] = 'hidden'
            hidden['name'] = 'form-name'
            hidden['value'] = name
            hidden['data-purl-plugin'] = slug
            form.insert(0, hidden)
        if form.find(attrs={'name': 'bot-field'}) is None:
            honeypot = BeautifulSoup(
                f'<p hidden data-purl-plugin="{slug}"><label>Leave this field empty: '
                '<input name="bot-field"></label></p>',
                'html.parser',
            )
            for child in list(honeypot.contents):
                form.append(child)


def _apply_localbusiness(soup: BeautifulSoup, head: Any, slug: str) -> None:
    title = _page_title(soup)
    description = _page_description(soup, title)
    phone = ''
    tel = soup.find('a', href=re.compile(r'^tel:', re.IGNORECASE))
    if tel is not None:
        phone = str(tel.get('href') or '')[4:].strip()
    if not phone:
        match = re.search(r'\+?\d[\d\s().-]{7,}\d', soup.get_text(' ', strip=True))
        if match:
            phone = match.group(0).strip()
    address = ''
    address_tag = soup.find('address')
    if address_tag is not None:
        address = address_tag.get_text(' ', strip=True)
    if not address:
        scope = soup.find(
            attrs={'data-purl-section': re.compile('location|address|contact', re.IGNORECASE)}
        )
        if scope is not None:
            text = scope.get_text(' ', strip=True)
            if re.search(r'\d+\s+\w+', text):
                address = text[:200]
    hours = ''
    hours_tag = soup.find(attrs={'data-purl-section': re.compile('hours|opening', re.IGNORECASE)})
    if hours_tag is not None:
        hours = hours_tag.get_text(' ', strip=True)[:200]
    if not (phone or address or hours):
        return
    data: dict[str, Any] = {
        '@context': 'https://schema.org',
        '@type': 'LocalBusiness',
        'name': title,
        'description': description,
    }
    if phone:
        data['telephone'] = phone
    if address:
        data['address'] = {'@type': 'PostalAddress', 'streetAddress': address}
    if hours:
        data['openingHours'] = hours
    _add_jsonld(soup, head, slug, 'LocalBusiness', data)


def _apply_a11y(
    soup: BeautifulSoup, html_tag: Any, head: Any, body: Any, lang: str, slug: str
) -> None:
    existing = str(html_tag.get('lang') or '').strip().lower()
    if not existing or (lang in _RTL_LANGS and existing.split('-')[0] not in _RTL_LANGS):
        html_tag['lang'] = lang
    main = soup.find('main')
    if main is None:
        main = soup.find(['section', 'article'])
        if main is not None:
            if not main.get('role'):
                main['role'] = 'main'
        else:
            main = body
            if not main.get('role'):
                main['role'] = 'main'
    if not main.get('id'):
        main['id'] = 'main-content'
    if soup.find('a', class_='purl-skip-link') is None:
        skip = soup.new_tag('a', href='#main-content')
        skip['class'] = 'purl-skip-link'
        skip['data-purl-plugin'] = slug
        skip.string = 'Перейти к содержимому' if lang == 'ru' else 'Skip to content'
        body.insert(0, skip)
    if soup.find('style', attrs={'data-purl-plugin': slug}) is None:
        style = soup.new_tag('style')
        style['data-purl-plugin'] = slug
        style.string = (
            '.purl-skip-link{position:absolute;left:-9999px;top:0;z-index:1000;'
            'padding:8px 12px;background:#111;color:#fff;border-radius:0 0 6px 0}'
            '.purl-skip-link:focus{left:0}'
            ':focus-visible{outline:2px solid currentColor;outline-offset:2px}'
            '@media (prefers-reduced-motion: reduce){*,*::before,*::after{'
            'animation-duration:.01ms!important;animation-iteration-count:1!important;'
            'transition-duration:.01ms!important;scroll-behavior:auto!important}}'
        )
        head.append(style)
    nav_label = 'Основная навигация' if lang == 'ru' else 'Main navigation'
    for nav in soup.find_all('nav'):
        if not nav.get('aria-label') and not nav.get('aria-labelledby'):
            nav['aria-label'] = nav_label
    for img in soup.find_all('img'):
        if not img.has_attr('alt'):
            img['alt'] = ''


def _apply_performance(soup: BeautifulSoup) -> None:
    images = soup.find_all('img')
    for index, img in enumerate(images):
        if not img.get('decoding'):
            img['decoding'] = 'async'
        if not img.get('loading'):
            in_hero = bool(
                img.find_parent('header')
                or img.find_parent(class_=re.compile('hero', re.IGNORECASE))
            )
            if index == 0 and in_hero:
                img['loading'] = 'eager'
                img['fetchpriority'] = 'high'
            else:
                img['loading'] = 'lazy'
    for iframe in soup.find_all('iframe'):
        if not iframe.get('loading'):
            iframe['loading'] = 'lazy'


def _apply_motion(soup: BeautifulSoup, head: Any, slug: str) -> None:
    if soup.find('style', attrs={'data-purl-plugin': slug}) is not None:
        return
    style = soup.new_tag('style')
    style['data-purl-plugin'] = slug
    style.string = (
        '@media (prefers-reduced-motion: no-preference){'
        '[data-purl-section]{animation:purl-rise .5s ease-out both}'
        '@keyframes purl-rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}'
        'a,button{transition:transform .2s ease-out,opacity .2s ease-out}'
        'a:hover,button:hover{transform:translateY(-1px)}'
        '}'
        '@media (prefers-reduced-motion: reduce){*,*::before,*::after{'
        'animation:none!important;transition:none!important}}'
    )
    head.append(style)


def _apply_rtl(html_tag: Any, lang: str) -> None:
    existing = str(html_tag.get('lang') or '').strip().lower()
    if not existing or (lang in _RTL_LANGS and existing.split('-')[0] not in _RTL_LANGS):
        html_tag['lang'] = lang
    if not str(html_tag.get('dir') or '').strip():
        html_tag['dir'] = 'rtl' if lang in _RTL_LANGS else 'ltr'


def _apply_consent(soup: BeautifulSoup, head: Any, body: Any, lang: str, slug: str) -> None:
    if soup.find(attrs={'data-purl-plugin': slug, 'class': 'purl-consent'}) is None:
        text = (
            'Мы используем cookie, чтобы улучшить работу сайта.'
            if lang == 'ru'
            else 'We use cookies to improve your experience.'
        )
        button = 'Принять' if lang == 'ru' else 'Accept'
        label = 'Уведомление о cookie' if lang == 'ru' else 'Cookie consent'
        banner = BeautifulSoup(
            f'<div class="purl-consent" role="region" aria-label="{label}" '
            f'data-purl-plugin="{slug}"><span>{text}</span>'
            f'<button type="button">{button}</button></div>',
            'html.parser',
        )
        for child in list(banner.contents):
            body.append(child)
    if soup.find('style', attrs={'data-purl-plugin': slug}) is None:
        style = soup.new_tag('style')
        style['data-purl-plugin'] = slug
        style.string = (
            '.purl-consent{position:fixed;left:16px;right:16px;bottom:16px;z-index:999;'
            'display:flex;align-items:center;justify-content:space-between;gap:16px;'
            'padding:14px 18px;border-radius:10px;background:#111;color:#fff;'
            'font:14px/1.5 system-ui,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.25)}'
            '.purl-consent button{border:0;border-radius:6px;padding:8px 14px;'
            'background:#fff;color:#111;font:inherit;font-weight:600;cursor:pointer}'
        )
        head.append(style)
    if soup.find('script', attrs={'data-purl-plugin': slug}) is None:
        script = soup.new_tag('script')
        script['data-purl-plugin'] = slug
        script.string = (
            '(function(){try{if(localStorage.getItem("purl-consent")==="accepted"){'
            'var b=document.querySelector(".purl-consent");if(b)b.remove();return;}}catch(e){}'
            'var btn=document.querySelector(".purl-consent button");if(!btn)return;'
            'btn.addEventListener("click",function(){try{localStorage.setItem("purl-consent","accepted");}'
            'catch(e){}var b=btn.closest(".purl-consent");if(b)b.remove();});})();'
        )
        body.append(script)
    for anchor in soup.find_all('a', attrs={'target': '_blank'}):
        raw_rel = anchor.get('rel') or []
        if isinstance(raw_rel, (list, tuple)):
            rel = [str(item) for item in raw_rel]
        else:
            rel = str(raw_rel).split()
        lowered = {item.lower() for item in rel}
        for value in ('noopener', 'noreferrer'):
            if value not in lowered:
                rel.append(value)
        anchor['rel'] = ' '.join(item for item in rel if item)


def _class_list(tag: Any) -> list[str]:
    raw = tag.get('class') or []
    if isinstance(raw, str):
        return raw.split()
    return [str(item) for item in raw]


def _add_class(tag: Any, name: str) -> None:
    classes = _class_list(tag)
    if name not in classes:
        classes.append(name)
        tag['class'] = classes


def _apply_components(soup: BeautifulSoup, head: Any, slug: str) -> None:
    style = soup.find('style', attrs={'data-purl-plugin': slug})
    if style is None:
        style = soup.new_tag('style')
        style['data-purl-plugin'] = slug
        style.string = (
            '.purl-btn{display:inline-flex;align-items:center;justify-content:center;gap:.5rem;'
            'padding:.75rem 1.25rem;border-radius:var(--radius-2,8px);border:1px solid transparent;'
            'background:var(--color-primary,#111);color:#fff;font:inherit;font-weight:600;'
            'text-decoration:none;cursor:pointer;transition:transform .15s ease,opacity .15s ease}'
            '.purl-btn:hover{opacity:.9}.purl-btn:focus-visible{outline:2px solid '
            'var(--color-accent,var(--color-primary,#111));outline-offset:2px}'
            '.purl-btn:disabled{opacity:.5;cursor:not-allowed}'
            '.purl-card{border:1px solid var(--color-border,#e5e7eb);border-radius:var(--radius-2,12px);'
            'background:var(--color-surface,#fff);padding:1.25rem}'
            '.purl-input{width:100%;padding:.75rem;border:1px solid var(--color-border,#e5e7eb);'
            'border-radius:var(--radius-2,8px);background:var(--color-surface,#fff);'
            'color:var(--color-text,inherit);font:inherit}'
            '.purl-input:focus-visible{outline:2px solid var(--color-primary,#111);outline-offset:1px}'
            '.purl-badge{display:inline-flex;align-items:center;padding:.25rem .6rem;'
            'border-radius:999px;border:1px solid var(--color-border,#e5e7eb);font-size:.75rem}'
        )
        head.append(style)
    for tag in soup.find_all(['button', 'a']):
        classes = {item.lower() for item in _class_list(tag)}
        if tag.name == 'button' or classes & {'btn', 'button', 'cta', 'primary'}:
            _add_class(tag, 'purl-btn')
    for tag in soup.find_all(['input', 'textarea', 'select']):
        if str(tag.get('type') or '').lower() not in {
            'hidden',
            'submit',
            'button',
            'checkbox',
            'radio',
        }:
            _add_class(tag, 'purl-input')
    for tag in soup.find_all(['article', 'div', 'li']):
        classes = {item.lower() for item in _class_list(tag)}
        if classes & {'card', 'feature', 'pricing-card', 'plan', 'testimonial'}:
            _add_class(tag, 'purl-card')


def _apply_icons(soup: BeautifulSoup, slug: str) -> None:
    for svg in soup.find_all('svg'):
        if svg.get('data-purl-plugin') == slug:
            continue
        svg['data-purl-plugin'] = slug
        if not svg.get('stroke') and not svg.get('fill'):
            svg['fill'] = 'none'
            svg['stroke'] = 'currentColor'
        if not svg.get('stroke-width'):
            svg['stroke-width'] = '1.5'
        if not svg.get('stroke-linecap'):
            svg['stroke-linecap'] = 'round'
        if not svg.get('stroke-linejoin'):
            svg['stroke-linejoin'] = 'round'
        if not svg.get('aria-hidden') and not svg.get('aria-label') and not svg.get('role'):
            svg['aria-hidden'] = 'true'


def _inject_snippet(
    soup: BeautifulSoup, parent: Any, snippet: str, slug: str, position: str
) -> None:
    if not snippet or not snippet.strip():
        return
    marker = f'purl-plugin:{slug}:{position}'
    if soup.find(string=lambda value: isinstance(value, Comment) and marker in value):
        return
    fragment = BeautifulSoup(snippet, 'html.parser')
    parent.append(Comment(f' {marker} '))
    for child in list(fragment.contents):
        parent.append(child)


def apply_plugins_to_html(
    html: str,
    plugins: Sequence[dict] | None,
    *,
    prompt: str = '',
    lang: str | None = None,
) -> str:
    """Apply enabled plugins to a full HTML document (idempotent)."""
    if not html or not plugins:
        return html
    soup = BeautifulSoup(html, 'html.parser')
    html_tag = soup.find('html')
    if html_tag is None:
        return html
    head = soup.head
    if head is None:
        head = soup.new_tag('head')
        html_tag.insert(0, head)
    body = soup.body
    if body is None:
        body = soup.new_tag('body')
        html_tag.append(body)
    page_lang = _resolve_lang(html_tag, prompt, lang)
    for plugin in plugins:
        manifest = plugin.get('manifest') or {}
        slug = str(plugin.get('slug') or manifest.get('id') or 'plugin')
        steps = manifest.get('postprocess') or []
        if isinstance(steps, str):
            steps = [steps]
        for step in steps:
            if step == 'seo':
                _apply_seo(soup, head, slug)
            elif step == 'a11y':
                _apply_a11y(soup, html_tag, head, body, page_lang, slug)
            elif step == 'performance':
                _apply_performance(soup)
            elif step == 'rtl':
                _apply_rtl(html_tag, page_lang)
            elif step == 'consent':
                _apply_consent(soup, head, body, page_lang, slug)
            elif step == 'schema':
                _apply_schema(soup, head, slug, page_lang)
            elif step == 'localbusiness':
                _apply_localbusiness(soup, head, slug)
            elif step == 'netlifyforms':
                _apply_netlifyforms(soup, slug)
            elif step == 'pwa':
                _apply_pwa(soup, head, slug)
            elif step == 'motion':
                _apply_motion(soup, head, slug)
            elif step == 'components':
                _apply_components(soup, head, slug)
            elif step == 'icons':
                _apply_icons(soup, slug)
        _inject_snippet(soup, head, str(manifest.get('head') or ''), slug, 'head')
        _inject_snippet(soup, body, str(manifest.get('body') or ''), slug, 'body')
    output = str(soup)
    if re.match(r'\s*<!doctype html', html, re.IGNORECASE):
        if re.match(r'\s*<!doctype html', output, re.IGNORECASE):
            output = re.sub(
                r'^\s*<!doctype html>\s*', '<!DOCTYPE html>\n', output, count=1, flags=re.IGNORECASE
            )
        else:
            output = '<!DOCTYPE html>\n' + output
    return output
