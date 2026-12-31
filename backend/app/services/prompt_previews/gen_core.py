"""Theme, copy and artwork helpers for parametric prompt previews."""

from __future__ import annotations

import hashlib
import re
from html import escape
from typing import Any

from app.services.template_kit import img, svg_uri

PALETTES: dict[str, dict[str, Any]] = {
    'cream_terra': {
        'bg': '#FAF6EF',
        'surface': '#FFFFFF',
        'ink': '#1A1714',
        'muted': '#5F574C',
        'line': '#E4DACA',
        'accent': '#D4642A',
        'accent_text': '#A84315',
        'accent2': '#6B7244',
        'on_accent': '#FFFFFF',
        'frame': '#14110E',
        'shadow': '0 18px 40px color-mix(in srgb,var(--ink) 12%, transparent)',
        'keywords': [
            'cream',
            'terracotta',
            'sand',
            'earthy',
            'organic',
            'cozy',
            'editorial',
            'paper',
            'olive',
            'clay',
        ],
    },
    'swiss_red': {
        'bg': '#F4F2ED',
        'surface': '#FFFFFF',
        'ink': '#101010',
        'muted': '#4D4A44',
        'line': '#D8D4CB',
        'accent': '#D92B1E',
        'accent_text': '#B01E14',
        'accent2': '#1B3B8C',
        'on_accent': '#FFFFFF',
        'frame': '#0E0E0E',
        'shadow': '0 12px 28px color-mix(in srgb,var(--ink) 10%, transparent)',
        'keywords': [
            'swiss',
            'signal red',
            'international',
            'grid',
            'white paper',
            'helvetica',
            'red',
        ],
    },
    'brutal_cream': {
        'bg': '#F2EFE7',
        'surface': '#FFFFFF',
        'ink': '#111111',
        'muted': '#4A463E',
        'line': '#111111',
        'accent': '#D92B1E',
        'accent_text': '#111111',
        'accent2': '#FFE600',
        'on_accent': '#FFE600',
        'frame': '#0B0B0B',
        'shadow': '5px 5px 0 var(--ink)',
        'keywords': [
            'brutalist',
            'brutal',
            'raw form',
            'industrial',
            'hard-shadow',
            'neo-brutalist',
            'raw',
        ],
    },
    'kinetic_orange': {
        'bg': '#F5F1E8',
        'surface': '#FFFFFF',
        'ink': '#111111',
        'muted': '#4E463D',
        'line': '#DDD5C5',
        'accent': '#FF6A1A',
        'accent_text': '#A8380A',
        'accent2': '#1F5FBF',
        'on_accent': '#FFFFFF',
        'frame': '#111111',
        'shadow': '5px 5px 0 var(--ink)',
        'keywords': [
            'orange',
            'kinetic',
            'gen-z',
            'energetic',
            'bouncy',
            'playful',
            'high-energy',
            'loud',
        ],
    },
    'crimson_dark': {
        'bg': '#0B0808',
        'surface': '#161010',
        'ink': '#F7EFEA',
        'muted': '#B8A9A2',
        'line': '#2E2220',
        'accent': '#FF4D2E',
        'accent_text': '#FF6A4A',
        'accent2': '#E8B04B',
        'on_accent': '#1B0805',
        'frame': '#050404',
        'shadow': '0 24px 50px color-mix(in srgb,var(--accent) 16%, transparent)',
        'keywords': [
            'deep red',
            'red/orange',
            'dark red',
            'red-noir',
            'red noir',
            'crimson dark',
            'glassmorphism red',
        ],
    },
    'crimson_light': {
        'bg': '#FCFAF7',
        'surface': '#FFFFFF',
        'ink': '#1A1414',
        'muted': '#5B4A4A',
        'line': '#EADCDC',
        'accent': '#C1121F',
        'accent_text': '#A10E19',
        'accent2': '#1D3557',
        'on_accent': '#FFFFFF',
        'frame': '#141010',
        'shadow': '0 14px 32px color-mix(in srgb,var(--ink) 10%, transparent)',
        'keywords': [
            'crimson',
            'scarlet',
            'red-on-cream',
            'vermilion',
            'red accent',
            'white canvas',
        ],
    },
    'burgundy_cream': {
        'bg': '#F7F0E6',
        'surface': '#FFFDF8',
        'ink': '#1E1614',
        'muted': '#5E4F48',
        'line': '#E1D3C2',
        'accent': '#7A1F2B',
        'accent_text': '#6A1823',
        'accent2': '#B88A3B',
        'on_accent': '#FFFFFF',
        'frame': '#160E0D',
        'shadow': '0 16px 36px color-mix(in srgb,var(--ink) 12%, transparent)',
        'keywords': ['burgundy', 'quiet', 'serif', 'magazine', 'literary', 'atelier', 'wine'],
    },
    'champagne_noir': {
        'bg': '#0B0A09',
        'surface': '#151311',
        'ink': '#F6EFE4',
        'muted': '#B6A996',
        'line': '#2C2722',
        'accent': '#D9B26A',
        'accent_text': '#E4C27F',
        'accent2': '#8A6A3B',
        'on_accent': '#1B1408',
        'frame': '#040404',
        'shadow': '0 24px 56px color-mix(in srgb,var(--accent) 14%, transparent)',
        'keywords': [
            'champagne',
            'gold',
            'noir',
            'luxury',
            'cinematic',
            'premium',
            'movie',
            'neural',
            'midnight editorial',
            'showroom',
        ],
    },
    'luxury_cream': {
        'bg': '#F7F2E8',
        'surface': '#FFFFFF',
        'ink': '#141210',
        'muted': '#5C554A',
        'line': '#DDD3C2',
        'accent': '#B08A3E',
        'accent_text': '#7A5A1E',
        'accent2': '#1F2A44',
        'on_accent': '#FFFFFF',
        'frame': '#12100E',
        'shadow': '0 16px 36px color-mix(in srgb,var(--ink) 12%, transparent)',
        'keywords': [
            'luxury',
            'geometric sans',
            'travel',
            'boutique',
            'high-contrast design system',
        ],
    },
    'midnight_navy': {
        'bg': '#070D1A',
        'surface': '#0D1628',
        'ink': '#F3F6FC',
        'muted': '#9AA8C2',
        'line': '#1E2C47',
        'accent': '#35E0C2',
        'accent_text': '#4FEAD0',
        'accent2': '#8AA4FF',
        'on_accent': '#05201C',
        'frame': '#03060D',
        'shadow': '0 24px 56px color-mix(in srgb,var(--accent) 14%, transparent)',
        'keywords': [
            'navy',
            'deep navy',
            'fintech',
            'dark navy',
            'midnight',
            'system initialization',
            'atlas',
        ],
    },
    'deep_teal': {
        'bg': '#F4F8F5',
        'surface': '#FFFFFF',
        'ink': '#0E2420',
        'muted': '#49625C',
        'line': '#D2E0DA',
        'accent': '#0F766E',
        'accent_text': '#0B5E58',
        'accent2': '#D97706',
        'on_accent': '#FFFFFF',
        'frame': '#0C1C19',
        'shadow': '0 16px 36px color-mix(in srgb,var(--ink) 12%, transparent)',
        'keywords': ['teal', 'trustworthy', 'ledger', 'fintech wallet', 'mint', 'clinical', 'lab'],
    },
    'teal_ink_dark': {
        'bg': '#061312',
        'surface': '#0C1F1D',
        'ink': '#ECF7F4',
        'muted': '#9AB8B2',
        'line': '#1D3834',
        'accent': '#2DD4BF',
        'accent_text': '#4FE3CF',
        'accent2': '#F4C95D',
        'on_accent': '#04211D',
        'frame': '#020908',
        'shadow': '0 20px 48px color-mix(in srgb,var(--accent) 14%, transparent)',
        'keywords': ['teal-on-ink', 'dark teal', 'sitemap footer', 'newsletter mega footer'],
    },
    'emerald_light': {
        'bg': '#F5FAF6',
        'surface': '#FFFFFF',
        'ink': '#10231A',
        'muted': '#496255',
        'line': '#D5E3DA',
        'accent': '#167A4A',
        'accent_text': '#0F6038',
        'accent2': '#C98A2B',
        'on_accent': '#FFFFFF',
        'frame': '#0D1B14',
        'shadow': '0 14px 32px color-mix(in srgb,var(--ink) 10%, transparent)',
        'keywords': ['emerald', 'verdant', 'botanical', 'fresh', 'green'],
    },
    'electric_lime': {
        'bg': '#0B0F0A',
        'surface': '#131A11',
        'ink': '#F2F7EE',
        'muted': '#A9B7A2',
        'line': '#263122',
        'accent': '#B7FF3C',
        'accent_text': '#C7FF5A',
        'accent2': '#7C5CFF',
        'on_accent': '#0B0F0A',
        'frame': '#030503',
        'shadow': '0 22px 52px color-mix(in srgb,var(--accent) 14%, transparent)',
        'keywords': [
            'lime',
            'electric-lime',
            'obsidian',
            'fitness',
            'volt',
            'charcoal',
            'neon green',
            'bold editorial design',
        ],
    },
    'lime_paper': {
        'bg': '#F6F4EC',
        'surface': '#FFFFFF',
        'ink': '#14170F',
        'muted': '#55594C',
        'line': '#D9D7C8',
        'accent': '#C8F135',
        'accent_text': '#14170F',
        'accent2': '#7A8F2A',
        'on_accent': '#C8F135',
        'frame': '#11140D',
        'shadow': '0 14px 32px color-mix(in srgb,var(--ink) 10%, transparent)',
        'keywords': ['warm paper', 'single-plan', 'lime on warm', 'paper'],
    },
    'aurora_dark': {
        'bg': '#0A0714',
        'surface': '#141022',
        'ink': '#F5F1FF',
        'muted': '#A9A0C4',
        'line': '#2A2340',
        'accent': '#B06CFF',
        'accent_text': '#C99AFF',
        'accent2': '#FF7AC8',
        'on_accent': '#12061F',
        'frame': '#040208',
        'shadow': '0 24px 56px color-mix(in srgb,var(--accent) 18%, transparent)',
        'keywords': [
            'aurora',
            'coverflow',
            'purple',
            'violet',
            'magenta',
            'cyber',
            'futuristic',
            'hyperspeed',
            'tubes',
            'gooey',
            'force field',
            'shiny',
        ],
    },
    'electric_blue_dark': {
        'bg': '#060B18',
        'surface': '#0C1428',
        'ink': '#F0F5FF',
        'muted': '#94A3C4',
        'line': '#1B2946',
        'accent': '#4D8DFF',
        'accent_text': '#6BA1FF',
        'accent2': '#B7FF3C',
        'on_accent': '#06101F',
        'frame': '#02050C',
        'shadow': '0 24px 56px color-mix(in srgb,var(--accent) 16%, transparent)',
        'keywords': [
            'electric blue',
            'electric dark',
            'developer-tool',
            'hyper-saturated',
            'lightning',
            'dark blue',
            'usage-based',
            'blue',
        ],
    },
    'cobalt_light': {
        'bg': '#F6F8FC',
        'surface': '#FFFFFF',
        'ink': '#101828',
        'muted': '#4A5568',
        'line': '#D9E1EE',
        'accent': '#1D4ED8',
        'accent_text': '#1A3FB0',
        'accent2': '#0EA5A4',
        'on_accent': '#FFFFFF',
        'frame': '#0C1424',
        'shadow': '0 14px 32px color-mix(in srgb,var(--ink) 10%, transparent)',
        'keywords': [
            'cobalt',
            'form builder',
            'formcraft',
            'clean saas',
            'workspace',
            'mosaic',
            'blueprint',
        ],
    },
    'pastel_sky': {
        'bg': '#F7F9FF',
        'surface': '#FFFFFF',
        'ink': '#172033',
        'muted': '#58627A',
        'line': '#DDE3F2',
        'accent': '#6C8CFF',
        'accent_text': '#3657D6',
        'accent2': '#FF8A7A',
        'on_accent': '#FFFFFF',
        'frame': '#121A2C',
        'shadow': '0 18px 40px color-mix(in srgb,var(--accent) 14%, transparent)',
        'keywords': [
            'pastel',
            'sky',
            'soft',
            'dreamy',
            'prism',
            'frosted glass',
            'cream-to-sky',
            'success',
        ],
    },
    'coral_sunset': {
        'bg': '#FFF7F2',
        'surface': '#FFFFFF',
        'ink': '#231A16',
        'muted': '#6B554B',
        'line': '#F0DCD1',
        'accent': '#F26B4E',
        'accent_text': '#B83C22',
        'accent2': '#3D8F83',
        'on_accent': '#FFFFFF',
        'frame': '#1A1210',
        'shadow': '0 16px 36px color-mix(in srgb,var(--ink) 12%, transparent)',
        'keywords': [
            'coral',
            'sunset',
            'peach',
            'friendly',
            'illustrated',
            'social-first',
            'babybites',
            'warm cream',
        ],
    },
    'violet_editorial': {
        'bg': '#F8F6FC',
        'surface': '#FFFFFF',
        'ink': '#1A1526',
        'muted': '#5C5470',
        'line': '#E2DCEE',
        'accent': '#6D4AE0',
        'accent_text': '#4F2FC4',
        'accent2': '#E07A5F',
        'on_accent': '#FFFFFF',
        'frame': '#120E1E',
        'shadow': '0 16px 36px color-mix(in srgb,var(--ink) 12%, transparent)',
        'keywords': ['violet', 'lilac', 'matrix', 'promptbook', 'editorial violet'],
    },
    'graphite': {
        'bg': '#F5F5F3',
        'surface': '#FFFFFF',
        'ink': '#141414',
        'muted': '#525252',
        'line': '#DCDCD8',
        'accent': '#2F6BFF',
        'accent_text': '#1E4FD6',
        'accent2': '#FF5A36',
        'on_accent': '#FFFFFF',
        'frame': '#101010',
        'shadow': '0 12px 28px color-mix(in srgb,var(--ink) 10%, transparent)',
        'keywords': [
            'graphite',
            'platinum',
            'monochrome',
            'wireframe',
            'minimal',
            'technical',
            'console',
            'engineering',
            'system',
            'lab notebook',
            'blueprint',
        ],
    },
    'mono_dark': {
        'bg': '#0A0A0A',
        'surface': '#141414',
        'ink': '#F2F2F2',
        'muted': '#A6A6A6',
        'line': '#292929',
        'accent': '#F2F2F2',
        'accent_text': '#FFFFFF',
        'accent2': '#8A8A8A',
        'on_accent': '#0A0A0A',
        'frame': '#020202',
        'shadow': '0 18px 44px color-mix(in srgb,var(--ink) 12%, transparent)',
        'keywords': [
            'obsidian',
            'minimalist',
            'beta',
            'dark',
            'monochrome dark',
            'raw engineering',
            'system interface',
        ],
    },
    'mono_ink': {
        'bg': '#F7F7F5',
        'surface': '#FFFFFF',
        'ink': '#0F0F0F',
        'muted': '#555555',
        'line': '#DDDDD8',
        'accent': '#111111',
        'accent_text': '#111111',
        'accent2': '#777777',
        'on_accent': '#FFFFFF',
        'frame': '#0C0C0C',
        'shadow': '0 12px 28px color-mix(in srgb,var(--ink) 10%, transparent)',
        'keywords': [
            'black-and-white',
            'typography-first',
            'newspaper',
            'ink',
            'mono',
            'architectural',
            'swiss grid agency',
            'bold editorial studio',
            'pill nav',
        ],
    },
    'soft_gray': {
        'bg': '#E8ECF2',
        'surface': '#F1F4F9',
        'ink': '#1E2530',
        'muted': '#4F5A69',
        'line': '#CBD3DF',
        'accent': '#4F6BFF',
        'accent_text': '#2B45C4',
        'accent2': '#FF7A59',
        'on_accent': '#FFFFFF',
        'frame': '#1A202B',
        'shadow': '0 16px 36px color-mix(in srgb,var(--ink) 14%, transparent)',
        'keywords': [
            'neumorphism',
            'clay',
            'claymorphism',
            'tactile',
            'leather',
            'brass',
            'skeuomorphism',
        ],
    },
    'warm_ember_dark': {
        'bg': '#0A0A0F',
        'surface': '#13131C',
        'ink': '#F8F1EA',
        'muted': '#B5A9A0',
        'line': '#2A2735',
        'accent': '#FF6B4A',
        'accent_text': '#FF7D5E',
        'accent2': '#FFC857',
        'on_accent': '#1A0C08',
        'frame': '#030305',
        'shadow': '0 24px 56px color-mix(in srgb,var(--accent) 16%, transparent)',
        'keywords': ['ember', 'forge', 'dark warm', 'sunset glow', 'warm ember', 'coral accent'],
    },
    'terracotta_dark': {
        'bg': '#14100E',
        'surface': '#1E1815',
        'ink': '#F5EDE4',
        'muted': '#B8A99A',
        'line': '#332A24',
        'accent': '#E07A52',
        'accent_text': '#F08B63',
        'accent2': '#9DB07A',
        'on_accent': '#1E100A',
        'frame': '#070504',
        'shadow': '0 22px 50px color-mix(in srgb,var(--accent) 16%, transparent)',
        'keywords': ['terracotta', 'warm dark', 'dark editorial', 'stacking cards', 'card stack'],
    },
    'butter_sage': {
        'bg': '#FFF9E6',
        'surface': '#FFFFFF',
        'ink': '#171E19',
        'muted': '#4E5A50',
        'line': '#E8DFC2',
        'accent': '#FFE17C',
        'accent_text': '#1F3D2B',
        'accent2': '#A9C7A0',
        'on_accent': '#FFFFFF',
        'frame': '#121814',
        'shadow': '5px 5px 0 var(--ink)',
        'keywords': ['butter', 'sage', 'yellow', 'lumina', 'neo-brutalist saas', 'dominant'],
    },
    'neon_yellow_dark': {
        'bg': '#0D0D0D',
        'surface': '#171717',
        'ink': '#FAF7E8',
        'muted': '#B3AE9C',
        'line': '#2C2A24',
        'accent': '#FFE600',
        'accent_text': '#FFE600',
        'accent2': '#FF4D8D',
        'on_accent': '#0D0D0D',
        'frame': '#020202',
        'shadow': '0 20px 48px color-mix(in srgb,var(--accent) 14%, transparent)',
        'keywords': [
            'neon',
            'acid',
            'acid-yellow',
            'hyper',
            'yellow',
            'club',
            'folded paper',
            'glow',
            'neon velocity',
        ],
    },
}

SLUG_PALETTES: dict[str, str] = {
    'deep-red-style-5b01cb': 'crimson_dark',
    'kinetic-orange-style': 'kinetic_orange',
    'brutalist-e-commerce-page': 'brutal_cream',
    'hyper-saturated-fluid': 'electric_blue_dark',
    'neon-velocity-countdown': 'neon_yellow_dark',
    'coverflow-carousels-that-turn-heads-dark-coverflow-aurora': 'aurora_dark',
    'graphic-comparison-report': 'cream_terra',
    'super-shampoo-high-conversion-lp': 'coral_sunset',
    'acid-yellow-neo-brutalist-mega-footer': 'neon_yellow_dark',
    'champagne-noir-paywall-65a2fd': 'champagne_noir',
    'ai-system-configuration-console': 'midnight_navy',
    'volt-electric-lime-fitness-dashboard-a7544c': 'electric_lime',
    'sunset-glow-wordmark-mega-footer': 'warm_ember_dark',
    'gen-z-social-app': 'kinetic_orange',
    'ledgerline-deep-teal-mint-fintech-startup-dashboard-hero': 'deep_teal',
    'cinematic-editorial-newsletter-email': 'champagne_noir',
    'cinematic-grayscale-newsletter-email': 'mono_dark',
    'red-on-cream-editorial-announcement-email': 'crimson_light',
    'movie-poster-film-premiere-invite-email': 'champagne_noir',
    'folded-paper-club-invite-email': 'neon_yellow_dark',
    'lumina-saas-landing-page': 'butter_sage',
    'glassmorphism-style': 'electric_lime',
    'minimalist-beta-capture': 'mono_dark',
    'bold-editorial-design-style': 'electric_lime',
    'architectural-type-system-style': 'mono_ink',
    'gridwright-design-the-web-type-the-prompt-swiss-grid-signal-red': 'swiss_red',
    'palette-social-first-friendly-sign-up': 'coral_sunset',
    'slate-roi-calculator-pricing': 'electric_blue_dark',
    'the-quote-set-in-burgundy': 'burgundy_cream',
    'prism-frosted-glass-pastel-agency-studio': 'pastel_sky',
    'electric-lime-single-plan-saas-pricing': 'lime_paper',
    'electric-blue-studio-pricing-188a8f': 'electric_blue_dark',
    'electric-dark-usage-based-pricing-calculator-20e556': 'electric_blue_dark',
    'send-us-the-brief-brutalist-contact-form': 'brutal_cream',
    'editorial-music-player-now-playing': 'cream_terra',
    'design-at-the-speed-of-thought-editorial-split-sign-up': 'burgundy_cream',
    'swiss-grid-agency-layout': 'swiss_red',
    'editorial-feature-announcement': 'cream_terra',
    'modal-design-success-celebration-pastel-legibility-fixed-9fbd65': 'pastel_sky',
    'cream-paper-and-coral-mega-footer': 'coral_sunset',
    'atlas-studio-charting-your-account-step-one-of-three': 'midnight_navy',
    'fintech-wallet-mobile-home-screen': 'deep_teal',
    'loop-say-hello-we-dont-bite-friendly-illustrated-sky': 'pastel_sky',
    'editorial-image-lightbox': 'violet_editorial',
    'atelier-design-spoken-into-being-editorial-serif-burgundy': 'burgundy_cream',
    'modal-design-success-celebration-pastel-legibility-fixed': 'pastel_sky',
    'high-energy-onboarding': 'kinetic_orange',
    'momentum-ship-your-startup-launch-before-the-idea-cools': 'cobalt_light',
    'forge-launch-waitlist-dark-warm-ember': 'warm_ember_dark',
    'skeuomorphism-music-player-tactile-leather-and-brass-now-playing-ui': 'soft_gray',
    'coral-gradient-product-launch-email': 'coral_sunset',
    'editorial-serif-receipt-email': 'burgundy_cream',
    'claymorphism-mobile-app-pastel-habit-tracker-home': 'pastel_sky',
    'tubes-interactive-background': 'aurora_dark',
    'red-noir-style': 'crimson_dark',
    'cinematic-style': 'champagne_noir',
    'luxury-focused-design-system': 'luxury_cream',
    'nature-inspired-style': 'cream_terra',
    'synapse': 'electric_blue_dark',
    'bold-editorial-style': 'swiss_red',
    'babybites-sophisticated-palette': 'coral_sunset',
    'cinematic-noir-style': 'champagne_noir',
    'gooey-gradient-background': 'aurora_dark',
    'disruptor-beta-launch': 'brutal_cream',
    'aura-audio-showroom': 'champagne_noir',
    'light-rays-background': 'champagne_noir',
    'lightning-background': 'electric_blue_dark',
    'editorial-cream-ink-two-path-saas-pricing-3dee65': 'cream_terra',
    'sectioned-index-page': 'graphite',
    'cream-and-sky-playful-saas-pricing': 'pastel_sky',
    'validar-forms-that-catch-mistakes-before-they-cost-you': 'deep_teal',
    'create-your-account-promptly-split-image-emerald-sign-up': 'emerald_light',
    'system-initialization-trust-and-transparency': 'midnight_navy',
    'technical-system-onboarding': 'electric_blue_dark',
    'plume-sign-in-to-your-design-canvas': 'coral_sunset',
    'questions-set-in-serif-an-editorial-faq': 'cream_terra',
    'sign-in-to-verdant-classic-split-emerald': 'emerald_light',
    'system-interface-feature-announcement': 'mono_dark',
    'mosaic-grid-architecture-style': 'cobalt_light',
    'neural-noir-interface-style': 'champagne_noir',
    'bold-editorial-studio-style': 'mono_ink',
    'saas-landing-page-for-developer-tool': 'graphite',
    'midnight-editorial-style-5f0a22': 'champagne_noir',
    'landing-page-local-small-business': 'cream_terra',
    'teal-on-ink-newsletter-mega-footer': 'teal_ink_dark',
    'gesture-first-navigation-system': 'graphite',
    'emerald-4-tier-saas-pricing-table': 'emerald_light',
    'editorial-crimson-dev-tool-pricing': 'crimson_light',
    'landing-page-real-estate': 'deep_teal',
    'ink-and-acid-mono-sitemap-footer': 'neon_yellow_dark',
    'editorial-saas-onboarding': 'cream_terra',
    'laboratory-skincare': 'deep_teal',
    'welcome-back-lumen-centered-card-true-cobalt': 'cobalt_light',
    'formcraft-workspace-settings-cobalt-two-column': 'cobalt_light',
    'atelier-early-access-waitlist-minimal-graphite': 'mono_ink',
    'verify-its-you-aperture-otp-2fa-graphite-platinum': 'graphite',
    'workspace-settings-formcraft-two-column-cobalt': 'cobalt_light',
    'neumorphism': 'soft_gray',
    'the-stacking-cards-effect': 'terracotta_dark',
    'chrome-extension-landing-page': 'cobalt_light',
    'card-swap': 'aurora_dark',
    'hover-reveal-effect': 'cream_terra',
    'account-setup-flow-goals-interests-card-based': 'mono_ink',
    'card-grid-browse': 'cream_terra',
    'editorial-violet-saas-pricing-matrix': 'violet_editorial',
    'minimalist-wireframe-login': 'mono_ink',
    'forms-that-feel-effortless-to-fill-fieldcraft': 'cobalt_light',
    'tablekit-the-data-table-your-team-actually-wants-to-live-in': 'cobalt_light',
    'superdesign-setup-inline-preview': 'graphite',
    'multi-step-form-flow': 'cobalt_light',
    'warm-terracotta-ai-chat-interface': 'cream_terra',
    'horizontal-gallery': 'cream_terra',
    'light-beam-button': 'neon_yellow_dark',
    'ghost-cursor': 'aurora_dark',
    'interactive-folder': 'cream_terra',
    'parallax-stars-background': 'midnight_navy',
    'pill-nav': 'mono_ink',
    'rolodex-text': 'mono_dark',
    'glow-cursor-button': 'electric_blue_dark',
    'hyper-speed-loading-state': 'electric_lime',
    'scroll-journey-line': 'deep_teal',
    'typing-animation': 'mono_ink',
    'shiny-text': 'aurora_dark',
    'interactive-card-stack': 'terracotta_dark',
    'counter': 'graphite',
}

CATEGORY_PALETTES = {
    'landing': 'cream_terra',
    'pricing': 'cobalt_light',
    'auth': 'cobalt_light',
    'form': 'cream_terra',
    'waitlist': 'pastel_sky',
    'dashboard': 'midnight_navy',
    'ecommerce': 'cream_terra',
    'editorial': 'cream_terra',
    'mobile': 'aurora_dark',
    'onboarding': 'pastel_sky',
    'email': 'cream_terra',
    'chat': 'cream_terra',
    'style': 'mono_ink',
    'animation': 'aurora_dark',
    'component': 'graphite',
    'calendar': 'cream_terra',
}

DISPLAY_FONTS = {
    'serif': 'Georgia,"Times New Roman",serif',
    'literary': '"Palatino Linotype","Book Antiqua",Georgia,serif',
    'grotesk': '"Helvetica Neue",Arial,sans-serif',
    'heavy': '"Arial Black",Impact,sans-serif',
    'friendly': '"Trebuchet MS",Verdana,sans-serif',
    'mono': '"Courier New",ui-monospace,monospace',
    'system': 'system-ui,-apple-system,"Segoe UI",sans-serif',
}

BODY_FONTS = {
    'sans': 'system-ui,-apple-system,"Segoe UI",sans-serif',
    'serif': 'Georgia,"Times New Roman",serif',
    'mono': '"Courier New",ui-monospace,monospace',
    'friendly': '"Trebuchet MS",Verdana,sans-serif',
}

FONT_KEYWORDS = {
    'serif': [
        'serif',
        'editorial',
        'magazine',
        'luxury',
        'cinematic',
        'elegant',
        'literary',
        'quiet',
        'champagne',
        'burgundy',
        'newspaper',
    ],
    'literary': ['palatino', 'bookish', 'literary', 'atelier'],
    'grotesk': ['swiss', 'grotesk', 'grid', 'minimal', 'architectural', 'cobalt', 'clean'],
    'heavy': [
        'brutalist',
        'brutal',
        'kinetic',
        'industrial',
        'display',
        'poster',
        'loud',
        'heavy',
        'high-contrast',
        'neon',
        'fitness',
    ],
    'friendly': [
        'playful',
        'friendly',
        'illustrated',
        'pastel',
        'clay',
        'baby',
        'habit',
        'social',
        'joyful',
        'warm',
    ],
    'mono': [
        'mono',
        'technical',
        'console',
        'system interface',
        'engineering',
        'wireframe',
        'developer',
        'code',
        'terminal',
        'blueprint',
    ],
}


def _seed(value: str) -> int:
    return int(hashlib.sha256(value.encode('utf-8')).hexdigest()[:8], 16)


def pick(options: list[Any], seed: int) -> Any:
    return options[seed % len(options)]


def _text(item: dict[str, Any]) -> str:
    parts = [
        str(item.get('name') or ''),
        str(item.get('description') or ''),
        ' '.join(str(tag) for tag in (item.get('tags') or [])),
        str(item.get('prompt') or '')[:5000],
    ]
    return ' '.join(parts).lower()


def _palette_for(item: dict[str, Any]) -> str:
    slug = str(item.get('slug') or '')
    if slug in SLUG_PALETTES:
        return SLUG_PALETTES[slug]
    text = _text(item)
    best = ''
    best_score = 0
    for name, palette in PALETTES.items():
        score = sum(len(keyword) for keyword in palette['keywords'] if keyword in text)
        if score > best_score:
            best, best_score = name, score
    if best:
        return best
    return CATEGORY_PALETTES.get(str(item.get('category') or ''), 'cream_terra')


def _font_pair(item: dict[str, Any]) -> tuple[str, str]:
    text = _text(item)
    scores = {
        kind: sum(len(word) for word in words if word in text)
        for kind, words in FONT_KEYWORDS.items()
    }
    display_kind = max(scores, key=lambda key: (scores[key], key))
    if scores[display_kind] == 0:
        display_kind = 'system'
    body_kind = (
        'serif' if display_kind in ('serif', 'literary') and 'sans' not in text[:1200] else 'sans'
    )
    if display_kind == 'mono':
        body_kind = 'sans'
    if display_kind == 'friendly':
        body_kind = 'friendly'
    return DISPLAY_FONTS[display_kind], BODY_FONTS[body_kind]


def build_theme(item: dict[str, Any]) -> dict[str, Any]:
    slug = str(item.get('slug') or '')
    text = _text(item)
    seed = _seed(slug)
    palette_name = _palette_for(item)
    palette = PALETTES[palette_name]
    display, body = _font_pair(item)
    brutal = any(
        word in text
        for word in ['brutalist', 'brutal', 'kinetic', 'acid', 'industrial', 'hard-shadow', 'loud']
    )
    playful = any(
        word in text
        for word in ['playful', 'friendly', 'clay', 'gen-z', 'illustrated', 'bouncy', 'joyful']
    )
    editorial = any(
        word in text
        for word in [
            'editorial',
            'serif',
            'magazine',
            'luxury',
            'cinematic',
            'literary',
            'quiet',
            'newspaper',
        ]
    )
    technical = any(
        word in text
        for word in [
            'mono',
            'technical',
            'console',
            'system interface',
            'engineering',
            'wireframe',
            'blueprint',
        ]
    )
    if brutal:
        radii = ['2px', '4px', '8px', '999px']
        weight = '900'
        transform = 'uppercase'
        tracking = '-0.035em'
        eyebrow_transform = 'uppercase'
        btn_transform = 'uppercase'
    elif playful:
        radii = ['12px', '18px', '26px', '999px']
        weight = '800'
        transform = 'none'
        tracking = '-0.025em'
        eyebrow_transform = 'uppercase'
        btn_transform = 'none'
    elif editorial:
        radii = ['8px', '14px', '22px', '999px']
        weight = '600'
        transform = 'none'
        tracking = '-0.02em'
        eyebrow_transform = 'uppercase'
        btn_transform = 'none'
    elif technical:
        radii = ['4px', '8px', '14px', '999px']
        weight = '700'
        transform = 'none'
        tracking = '-0.02em'
        eyebrow_transform = 'uppercase'
        btn_transform = 'uppercase'
    else:
        radii = ['6px', '12px', '20px', '999px']
        weight = '700'
        transform = 'none'
        tracking = '-0.025em'
        eyebrow_transform = 'uppercase'
        btn_transform = 'none'
    return {
        **palette,
        'palette': palette_name,
        'display': display,
        'body': body,
        'radii': radii,
        'weight': weight,
        'transform': transform,
        'tracking': tracking,
        'eyebrow_transform': eyebrow_transform,
        'btn_transform': btn_transform,
        'card_bg': 'var(--surface)',
        'card_border': '1px solid var(--line)',
        'seed': seed,
        'slug': slug,
        'brutal': brutal,
        'playful': playful,
        'editorial': editorial,
        'technical': technical,
    }


BRAND_OVERRIDES: dict[str, str] = {
    'deep-red-style-5b01cb': 'Deep Red',
    'kinetic-orange-style': 'Kinetic',
    'hyper-saturated-fluid': 'Hyper',
    'brutalist-e-commerce-page': 'Raw Form',
    'neon-velocity-countdown': 'Neon Velocity',
    'coverflow-carousels-that-turn-heads-dark-coverflow-aurora': 'Coverflow',
    'graphic-comparison-report': 'Graphic',
    'super-shampoo-high-conversion-lp': 'Super Shampoo',
    'acid-yellow-neo-brutalist-mega-footer': 'Acid Yellow',
    'champagne-noir-paywall-65a2fd': 'Champagne Noir',
    'volt-electric-lime-fitness-dashboard-a7544c': 'Volt',
    'ai-system-configuration-console': 'Operating Console',
    'ledgerline-deep-teal-mint-fintech-startup-dashboard-hero': 'Ledgerline',
    'sunset-glow-wordmark-mega-footer': 'Sunset Glow',
    'gen-z-social-app': 'Gen-Z',
    'cinematic-editorial-newsletter-email': 'Cinematic',
    'cinematic-grayscale-newsletter-email': 'Grayscale',
    'red-on-cream-editorial-announcement-email': 'Vermilion',
    'movie-poster-film-premiere-invite-email': 'Premiere',
    'folded-paper-club-invite-email': 'Folded Paper',
    'lumina-saas-landing-page': 'Lumina',
    'glassmorphism-style': 'Glassmorphism',
    'minimalist-beta-capture': 'Beta',
    'force-field-background': 'Force Field',
    'bold-editorial-design-style': 'Bold',
    'architectural-type-system-style': 'Architectural',
    'exploded-view-assembly': 'Exploded View',
    'lightning-background': 'Lightning',
    'hyperspeed-background': 'Hyperspeed',
    'gridwright-design-the-web-type-the-prompt-swiss-grid-signal-red': 'Gridwright',
    'palette-social-first-friendly-sign-up': 'Palette',
    'slate-roi-calculator-pricing': 'Slate',
    'the-quote-set-in-burgundy': 'Praxis',
    'prism-frosted-glass-pastel-agency-studio': 'Prism',
    'electric-lime-single-plan-saas-pricing': 'Lime',
    'electric-blue-studio-pricing-188a8f': 'Studio',
    'electric-dark-usage-based-pricing-calculator-20e556': 'Electric',
    'send-us-the-brief-brutalist-contact-form': 'Formcast',
    'editorial-music-player-now-playing': 'Now Playing',
    'design-at-the-speed-of-thought-editorial-split-sign-up': 'Thought',
    'swiss-grid-agency-layout': 'Grid Agency',
    'editorial-feature-announcement': 'Editorial',
    'modal-design-success-celebration-pastel-legibility-fixed-9fbd65': 'Joyful',
    'modal-design-success-celebration-pastel-legibility-fixed': 'Joyful',
    'cream-paper-and-coral-mega-footer': 'Cream & Coral',
    'atlas-studio-charting-your-account-step-one-of-three': 'Atlas Studio',
    'fintech-wallet-mobile-home-screen': 'Wallet',
    'loop-say-hello-we-dont-bite-friendly-illustrated-sky': 'Loop',
    'editorial-image-lightbox': 'Moda',
    'atelier-design-spoken-into-being-editorial-serif-burgundy': 'Atelier',
    'high-energy-onboarding': 'Acme',
    'momentum-ship-your-startup-launch-before-the-idea-cools': 'Momentum',
    'forge-launch-waitlist-dark-warm-ember': 'Forge',
    'skeuomorphism-music-player-tactile-leather-and-brass-now-playing-ui': 'Resonant',
    'coral-gradient-product-launch-email': 'Coral',
    'editorial-serif-receipt-email': 'Receipt',
    'claymorphism-mobile-app-pastel-habit-tracker-home': 'Sprout',
    'tubes-interactive-background': 'Tubes',
    'red-noir-style': 'Red Noir',
    'cinematic-style': 'Cinematic',
    'luxury-focused-design-system': 'Luxury',
    'nature-inspired-style': 'Nature',
    'synapse': 'Synapse',
    'bold-editorial-style': 'Editorial',
    'babybites-sophisticated-palette': 'BabyBites',
    'cinematic-noir-style': 'Noir',
    'gooey-gradient-background': 'Gooey',
    'disruptor-beta-launch': 'Disruptor',
    'aura-audio-showroom': 'Aura',
    'light-rays-background': 'Light Rays',
    'editorial-cream-ink-two-path-saas-pricing-3dee65': 'Studio',
    'sectioned-index-page': 'Index',
    'cream-and-sky-playful-saas-pricing': 'Sky',
    'validar-forms-that-catch-mistakes-before-they-cost-you': 'Validar',
    'create-your-account-promptly-split-image-emerald-sign-up': 'Promptly',
    'system-initialization-trust-and-transparency': 'System',
    'technical-system-onboarding': 'System',
    'plume-sign-in-to-your-design-canvas': 'Plume',
    'questions-set-in-serif-an-editorial-faq': 'Serif',
    'sign-in-to-verdant-classic-split-emerald': 'Verdant',
    'system-interface-feature-announcement': 'System Interface',
    'mosaic-grid-architecture-style': 'Mosaic',
    'neural-noir-interface-style': 'Neural',
    'bold-editorial-studio-style': 'Bold Studio',
    'saas-landing-page-for-developer-tool': 'Devkit',
    'midnight-editorial-style-5f0a22': 'Midnight',
    'landing-page-local-small-business': 'Hearth',
    'teal-on-ink-newsletter-mega-footer': 'Teal & Ink',
    'gesture-first-navigation-system': 'Gesture',
    'emerald-4-tier-saas-pricing-table': 'Emerald',
    'editorial-crimson-dev-tool-pricing': 'Crimson',
    'landing-page-real-estate': 'Haven',
    'ink-and-acid-mono-sitemap-footer': 'Ink & Acid',
    'editorial-saas-onboarding': 'Editorial',
    'laboratory-skincare': 'Laboratory',
    'welcome-back-lumen-centered-card-true-cobalt': 'Lumen',
    'formcraft-workspace-settings-cobalt-two-column': 'Formcraft',
    'atelier-early-access-waitlist-minimal-graphite': 'Atelier',
    'verify-its-you-aperture-otp-2fa-graphite-platinum': 'Aperture',
    'workspace-settings-formcraft-two-column-cobalt': 'Formcraft',
    'neumorphism': 'Neumorphism',
    'the-stacking-cards-effect': 'Stacking Cards',
    'chrome-extension-landing-page': 'Sidebar',
    'card-swap': 'Card Swap',
    'hover-reveal-effect': 'Hover Reveal',
    'account-setup-flow-goals-interests-card-based': 'Setup',
    'card-grid-browse': 'Browse',
    'editorial-violet-saas-pricing-matrix': 'Promptbook',
    'minimalist-wireframe-login': 'Wireframe',
    'forms-that-feel-effortless-to-fill-fieldcraft': 'Fieldcraft',
    'tablekit-the-data-table-your-team-actually-wants-to-live-in': 'Tablekit',
    'superdesign-setup-inline-preview': 'Superdesign',
    'multi-step-form-flow': 'Stepwise',
    'warm-terracotta-ai-chat-interface': 'Terra',
    'horizontal-gallery': 'Horizontal',
    'light-beam-button': 'Light Beam',
    'ghost-cursor': 'Ghost Cursor',
    'interactive-folder': 'Folder',
    'parallax-stars-background': 'Parallax',
    'pill-nav': 'Pill Nav',
    'rolodex-text': 'Rolodex',
    'glow-cursor-button': 'Glow Cursor',
    'hyper-speed-loading-state': 'Hyper-Speed',
    'scroll-journey-line': 'Journey Line',
    'typing-animation': 'Typing',
    'shiny-text': 'Shiny Text',
    'interactive-card-stack': 'Card Stack',
    'counter': 'Counter',
}

_GENERIC_BRANDS = {
    'landing',
    'page',
    'template',
    'system',
    'style',
    'design',
    'interface',
    'dashboard',
    'mobile',
    'app',
    'email',
    'form',
    'pricing',
    'onboarding',
    'waitlist',
    'component',
    'animation',
    'background',
    'effect',
    'layout',
    'flow',
    'screen',
    'ui',
    'kit',
}


def _clean_brand(value: str) -> str:
    value = re.sub(r'\s+', ' ', value).strip(' -—|:,()[]')
    value = re.sub(
        r'\s+(style|design system|landing page|template|page|ui|screen|effect|component|background)$',
        '',
        value,
        flags=re.I,
    )
    value = re.sub(
        r'\s+(dashboard|email|onboarding|flow|form|pricing|waitlist|footer|hero)$',
        '',
        value,
        flags=re.I,
    )
    return value.strip()


def brand_name(item: dict[str, Any]) -> str:
    slug = str(item.get('slug') or '')
    if slug in BRAND_OVERRIDES:
        return BRAND_OVERRIDES[slug]
    description = str(item.get('description') or '')
    for pattern in (
        r"(?:called|named|brand|product|studio|app|for)\s+['\"]([A-Z][A-Za-z0-9&.-]*(?:\s+[A-Z][A-Za-z0-9&.-]*){0,3})['\"]",
        r"\(['\"]([A-Z][A-Za-z0-9&.-]*(?:\s+[A-Z][A-Za-z0-9&.-]*){0,3})['\"]\)",
        r"['\"]([A-Z][A-Za-z0-9&.-]*(?:\s+[A-Z][A-Za-z0-9&.-]*){0,3})['\"]",
    ):
        match = re.search(pattern, description)
        if match:
            candidate = _clean_brand(match.group(1))
            words = candidate.lower().split()
            if (
                candidate
                and len(candidate) <= 26
                and not all(word in _GENERIC_BRANDS for word in words)
            ):
                return candidate
    name = str(item.get('name') or '').strip()
    if ' — ' in name:
        left, right = name.split(' — ', 1)
        if len(right.split()) <= 3 and not re.search(
            r'\b(the|a|an|that|how|your|before)\b', right, re.I
        ):
            candidate = _clean_brand(right)
            if candidate and len(candidate) <= 24:
                return candidate
        name = left
    elif ' - ' in name:
        name = name.split(' - ', 1)[0]
    name = re.split(r'\s*[:(|]', name)[0]
    candidate = _clean_brand(name)
    words = candidate.split()
    if len(words) > 4:
        candidate = ' '.join(words[:3])
    return candidate or 'Studio'


FLAVOR_RULES: dict[str, tuple[tuple[str, ...], dict[str, str]]] = {
    'parenting': (
        ('parenting', 'baby', 'parent', 'toddler'),
        {
            'subject': 'family routines',
            'audience': 'parents',
            'benefit': 'calmer days',
            'badge': 'Family',
            'noun': 'routine',
            'verb': 'Care',
        },
    ),
    'habit': (
        ('habit tracker', 'wellness', 'habit', 'calm routine'),
        {
            'subject': 'daily routines',
            'audience': 'people building better days',
            'benefit': 'steady progress',
            'badge': 'Daily practice',
            'noun': 'habit',
            'verb': 'Keep',
        },
    ),
    'skincare': (
        ('skincare', 'clinical', 'laboratory', 'barrier', 'serum'),
        {
            'subject': 'clinical skincare',
            'audience': 'skin-first routines',
            'benefit': 'barrier care',
            'badge': 'Lab notebook',
            'noun': 'formula',
            'verb': 'Care',
        },
    ),
    'music': (
        ('music', 'now playing', 'album', 'playlist', 'headphones', 'speaker'),
        {
            'subject': 'music playback',
            'audience': 'listeners',
            'benefit': 'album art and rhythm',
            'badge': 'Now playing',
            'noun': 'track',
            'verb': 'Play',
        },
    ),
    'audio': (
        ('audio', 'sound', 'showroom', 'listening room'),
        {
            'subject': 'audio objects',
            'audience': 'listening rooms',
            'benefit': 'material honesty',
            'badge': 'Showroom',
            'noun': 'instrument',
            'verb': 'Listen',
        },
    ),
    'fitness': (
        ('fitness', 'training', 'workout', 'steps', 'active minutes'),
        {
            'subject': 'daily movement',
            'audience': 'busy people',
            'benefit': 'steady progress',
            'badge': 'Daily practice',
            'noun': 'session',
            'verb': 'Move',
        },
    ),
    'fintech': (
        ('fintech', 'wallet', 'banking', 'payment', 'money', 'invoice', 'ledger', 'roi'),
        {
            'subject': 'money workflows',
            'audience': 'modern finance teams',
            'benefit': 'clear numbers',
            'badge': 'Fintech',
            'noun': 'balance',
            'verb': 'Track',
        },
    ),
    'real_estate': (
        ('real estate', 'property', 'homes', 'listing'),
        {
            'subject': 'homes and neighborhoods',
            'audience': 'buyers and sellers',
            'benefit': 'calm tours',
            'badge': 'Real estate',
            'noun': 'listing',
            'verb': 'Explore',
        },
    ),
    'restaurant': (
        ('restaurant', 'local small business', 'cafe', 'neighborhood favorite'),
        {
            'subject': 'local service',
            'audience': 'neighbors',
            'benefit': 'easy bookings',
            'badge': 'Local',
            'noun': 'visit',
            'verb': 'Visit',
        },
    ),
    'developer': (
        ('developer', 'dev-tool', 'engineering', 'console', 'technical', 'system interface', 'api'),
        {
            'subject': 'developer workflows',
            'audience': 'engineering teams',
            'benefit': 'fewer surprises',
            'badge': 'Developer tool',
            'noun': 'workflow',
            'verb': 'Ship',
        },
    ),
    'ai': (
        ('ai', 'agent', 'assistant', 'chatbot'),
        {
            'subject': 'AI workflows',
            'audience': 'product teams',
            'benefit': 'faster first drafts',
            'badge': 'AI product',
            'noun': 'prompt',
            'verb': 'Ask',
        },
    ),
    'forms': (
        ('form', 'contact', 'brief', 'survey', 'validation'),
        {
            'subject': 'forms',
            'audience': 'teams collecting feedback',
            'benefit': 'fewer mistakes',
            'badge': 'Contact',
            'noun': 'response',
            'verb': 'Send',
        },
    ),
    'email': (
        ('email', 'newsletter', 'digest', 'receipt', 'invite', 'dispatch'),
        {
            'subject': 'dispatches',
            'audience': 'readers',
            'benefit': 'a reason to open',
            'badge': 'Dispatch',
            'noun': 'issue',
            'verb': 'Read',
        },
    ),
    'prompt_library': (
        ('prompt library', 'template', 'design prompt', 'design agent', 'design tool'),
        {
            'subject': 'design prompts',
            'audience': 'designers',
            'benefit': 'faster first drafts',
            'badge': 'Design tool',
            'noun': 'prompt',
            'verb': 'Design',
        },
    ),
    'travel': (
        ('travel', 'itinerary', 'trip'),
        {
            'subject': 'travel planning',
            'audience': 'travelers',
            'benefit': 'clear itineraries',
            'badge': 'Travel',
            'noun': 'trip',
            'verb': 'Go',
        },
    ),
    'studio': (
        (
            'portfolio',
            'agency',
            'creative studio',
            'design studio',
            'independent studio',
            'art director',
        ),
        {
            'subject': 'creative work',
            'audience': 'clients',
            'benefit': 'a clear point of view',
            'badge': 'Studio',
            'noun': 'project',
            'verb': 'Make',
        },
    ),
    'calendar': (
        ('calendar', 'schedule', 'planner', 'week view'),
        {
            'subject': 'the week',
            'audience': 'busy teams',
            'benefit': 'breathing room',
            'badge': 'Planner',
            'noun': 'meeting',
            'verb': 'Plan',
        },
    ),
    'shop': (
        ('shop', 'store', 'commerce', 'collection', 'merchandise', 'checkout'),
        {
            'subject': 'products',
            'audience': 'shoppers',
            'benefit': 'confident checkout',
            'badge': 'Shop',
            'noun': 'piece',
            'verb': 'Shop',
        },
    ),
    'dashboard': (
        ('dashboard', 'analytics', 'data table', 'report'),
        {
            'subject': 'live data',
            'audience': 'operators',
            'benefit': 'fast decisions',
            'badge': 'Analytics',
            'noun': 'signal',
            'verb': 'Measure',
        },
    ),
}

CATEGORY_FLAVOR_RULES: dict[str, list[str]] = {
    'landing': [
        'skincare',
        'audio',
        'music',
        'fitness',
        'fintech',
        'real_estate',
        'restaurant',
        'developer',
        'ai',
        'travel',
        'studio',
        'forms',
        'prompt_library',
    ],
    'pricing': ['fintech', 'developer', 'ai', 'prompt_library'],
    'auth': [],
    'form': ['forms'],
    'waitlist': [],
    'dashboard': ['fintech', 'developer', 'fitness', 'dashboard'],
    'ecommerce': ['skincare', 'audio', 'shop'],
    'editorial': ['studio', 'travel'],
    'mobile': ['music', 'parenting', 'habit', 'fintech', 'shop', 'fitness'],
    'onboarding': [],
    'email': ['email'],
    'chat': ['ai'],
    'style': [],
    'animation': [],
    'component': [],
    'calendar': ['calendar'],
}


def _has_word(text: str, word: str) -> bool:
    return re.search(r'(?<![a-z0-9])' + re.escape(word) + r'(?![a-z0-9])', text) is not None


def _flavor_text(item: dict[str, Any]) -> str:
    parts = [
        str(item.get('name') or ''),
        str(item.get('description') or ''),
        ' '.join(str(tag) for tag in (item.get('tags') or [])),
    ]
    return ' '.join(parts).lower()


def flavor(item: dict[str, Any]) -> dict[str, str]:
    text = _flavor_text(item)
    category = str(item.get('category') or 'landing')
    if 'waitlist' in str(item.get('slug') or ''):
        category = 'waitlist'
    for name in CATEGORY_FLAVOR_RULES.get(category, []):
        words, data = FLAVOR_RULES[name]
        if any(_has_word(text, word) for word in words):
            return dict(data)
    fallback = {
        'landing': (
            'product ideas',
            'growing teams',
            'a sharper first impression',
            'Launch',
            'release',
        ),
        'pricing': ('plans', 'growing teams', 'predictable spend', 'Pricing', 'plan'),
        'auth': ('workspace', 'new teammates', 'a smooth first minute', 'Access', 'account'),
        'form': ('briefs', 'clients', 'clear next steps', 'Contact', 'brief'),
        'waitlist': (
            'early access',
            'early adopters',
            'a real head start',
            'Early access',
            'invite',
        ),
        'dashboard': ('live data', 'operators', 'fast decisions', 'Analytics', 'signal'),
        'ecommerce': ('products', 'shoppers', 'confident checkout', 'Shop', 'piece'),
        'editorial': ('creative work', 'clients', 'a clear point of view', 'Studio', 'project'),
        'mobile': ('the app', 'people on the move', 'a calmer routine', 'Mobile', 'moment'),
        'onboarding': ('setup', 'new teams', 'a strong first run', 'Get started', 'step'),
        'email': ('dispatches', 'readers', 'a reason to open', 'Dispatch', 'issue'),
        'chat': ('conversations', 'teams', 'answers in context', 'Assistant', 'message'),
        'style': ('design language', 'product teams', 'coherent interfaces', 'System', 'component'),
        'animation': ('motion', 'interface teams', 'delight without delay', 'Motion', 'transition'),
        'component': (
            'interface pieces',
            'product teams',
            'reusable polish',
            'Component',
            'interaction',
        ),
        'calendar': ('the week', 'busy teams', 'breathing room', 'Planner', 'meeting'),
    }
    subject, audience, benefit, badge, noun = fallback.get(category, fallback['landing'])
    return {
        'subject': subject,
        'audience': audience,
        'benefit': benefit,
        'badge': badge,
        'noun': noun,
        'verb': 'Start',
    }


def style_name(item: dict[str, Any]) -> str:
    name = str(item.get('name') or '').split(' — ')[0]
    return _clean_brand(name) or 'Design system'


def _art_palette(t: dict[str, Any]) -> dict[str, str]:
    return {
        'bg': t['bg'],
        'surface': t['surface'],
        'ink': t['ink'],
        'muted': t['muted'],
        'line': t['line'],
        'accent': t['accent'],
        'accent_text': t['accent_text'],
        'accent2': t['accent2'],
        'on_accent': t['on_accent'],
    }


def _wrap_svg(body: str, width: int, height: int) -> str:
    return svg_uri(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">{body}</svg>'
    )


def _stars(p: dict[str, str], seed: int, width: int, height: int) -> str:
    dots = []
    for index in range(18):
        x = (seed * (index + 7) * 37) % width
        y = (seed * (index + 3) * 53) % height
        radius = 1 + (index % 3)
        color = p['accent'] if index % 5 == 0 else p['muted']
        dots.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}" opacity="0.5"/>')
    return ''.join(dots)


def art_uri(t: dict[str, Any], kind: str = 'ui', seed: int | None = None) -> tuple[str, int, int]:
    p = _art_palette(t)
    seed = t.get('seed', 1) if seed is None else seed
    if kind == 'scene':
        body = (
            f'<rect width="640" height="420" rx="20" fill="{p["bg"]}"/>'
            f'{_stars(p, seed, 640, 420)}'
            f'<circle cx="500" cy="110" r="64" fill="{p["accent"]}"/>'
            f'<path d="M0 286 L140 196 L270 260 L410 168 L640 264 L640 420 L0 420 Z" fill="{p["line"]}"/>'
            f'<path d="M0 330 L190 252 L360 312 L520 238 L640 300 L640 420 L0 420 Z" fill="{p["accent2"]}"/>'
            f'<path d="M0 374 L220 316 L430 366 L640 320 L640 420 L0 420 Z" fill="{p["ink"]}"/>'
            f'<rect x="96" y="84" width="210" height="118" rx="14" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
            f'<rect x="120" y="110" width="104" height="14" rx="7" fill="{p["ink"]}"/>'
            f'<rect x="120" y="138" width="150" height="10" rx="5" fill="{p["muted"]}"/>'
            f'<rect x="120" y="160" width="112" height="10" rx="5" fill="{p["line"]}"/>'
        )
        return _wrap_svg(body, 640, 420), 640, 420
    if kind == 'editorial':
        body = (
            f'<rect width="640" height="420" rx="20" fill="{p["bg"]}"/>'
            f'<rect x="42" y="42" width="556" height="336" rx="16" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
            f'<rect x="76" y="76" width="184" height="22" rx="11" fill="{p["accent"]}"/>'
            f'<rect x="76" y="122" width="300" height="62" rx="10" fill="{p["ink"]}"/>'
            f'<rect x="76" y="198" width="232" height="62" rx="10" fill="{p["accent2"]}"/>'
            f'<rect x="76" y="284" width="250" height="10" rx="5" fill="{p["muted"]}"/>'
            f'<rect x="76" y="308" width="196" height="10" rx="5" fill="{p["line"]}"/>'
            f'<circle cx="470" cy="192" r="92" fill="{p["accent"]}"/>'
            f'<circle cx="470" cy="192" r="56" fill="{p["surface"]}" opacity="0.85"/>'
            f'<circle cx="470" cy="192" r="22" fill="{p["ink"]}"/>'
            f'<rect x="404" y="304" width="132" height="12" rx="6" fill="{p["ink"]}"/>'
        )
        return _wrap_svg(body, 640, 420), 640, 420
    if kind == 'orb':
        body = (
            f'<rect width="640" height="420" rx="20" fill="{p["bg"]}"/>'
            f'{_stars(p, seed, 640, 420)}'
            f'<circle cx="196" cy="176" r="126" fill="{p["accent"]}"/>'
            f'<circle cx="404" cy="244" r="150" fill="{p["accent2"]}" opacity="0.82"/>'
            f'<circle cx="316" cy="138" r="74" fill="{p["surface"]}" opacity="0.88"/>'
            f'<circle cx="512" cy="112" r="44" fill="{p["ink"]}" opacity="0.82"/>'
            f'<rect x="84" y="330" width="238" height="16" rx="8" fill="{p["ink"]}"/>'
            f'<rect x="84" y="362" width="156" height="10" rx="5" fill="{p["muted"]}"/>'
        )
        return _wrap_svg(body, 640, 420), 640, 420
    if kind == 'product':
        variant = seed % 4
        frame = (
            f'<rect width="480" height="360" rx="18" fill="{p["bg"]}"/>'
            f'<rect x="42" y="42" width="396" height="276" rx="18" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
            f'<circle cx="392" cy="84" r="34" fill="{p["accent2"]}" opacity="0.35"/>'
            f'<rect x="72" y="282" width="148" height="12" rx="6" fill="{p["ink"]}"/>'
            f'<rect x="72" y="302" width="96" height="8" rx="4" fill="{p["muted"]}"/>'
        )
        if variant == 0:
            shape = (
                f'<rect x="184" y="72" width="112" height="190" rx="30" fill="{p["ink"]}"/>'
                f'<rect x="210" y="50" width="60" height="34" rx="10" fill="{p["ink"]}"/>'
                f'<circle cx="240" cy="160" r="38" fill="{p["accent"]}"/>'
                f'<circle cx="240" cy="160" r="18" fill="{p["surface"]}"/>'
                f'<rect x="210" y="224" width="60" height="8" rx="4" fill="{p["surface"]}" opacity="0.7"/>'
            )
        elif variant == 1:
            shape = (
                f'<circle cx="240" cy="162" r="92" fill="{p["accent2"]}"/>'
                f'<rect x="184" y="58" width="112" height="42" rx="14" fill="{p["ink"]}"/>'
                f'<circle cx="240" cy="162" r="54" fill="{p["surface"]}"/>'
                f'<circle cx="240" cy="162" r="24" fill="{p["accent"]}"/>'
                f'<rect x="210" y="240" width="60" height="8" rx="4" fill="{p["ink"]}" opacity="0.7"/>'
            )
        elif variant == 2:
            shape = (
                f'<rect x="168" y="66" width="144" height="206" rx="20" fill="{p["accent"]}"/>'
                f'<rect x="168" y="112" width="144" height="54" fill="{p["surface"]}"/>'
                f'<circle cx="240" cy="206" r="34" fill="{p["accent2"]}"/>'
                f'<circle cx="240" cy="206" r="14" fill="{p["ink"]}"/>'
                f'<rect x="190" y="82" width="100" height="10" rx="5" fill="{p["ink"]}" opacity="0.7"/>'
            )
        else:
            shape = (
                f'<circle cx="240" cy="166" r="82" fill="{p["ink"]}"/>'
                f'<circle cx="240" cy="166" r="54" fill="{p["accent"]}"/>'
                f'<circle cx="240" cy="166" r="26" fill="{p["surface"]}"/>'
                f'<rect x="134" y="214" width="72" height="48" rx="20" fill="{p["accent2"]}"/>'
                f'<rect x="274" y="214" width="72" height="48" rx="20" fill="{p["accent2"]}"/>'
            )
        return _wrap_svg(frame + shape, 480, 360), 480, 360
    if kind == 'square':
        body = (
            f'<rect width="400" height="400" rx="22" fill="{p["bg"]}"/>'
            f'<circle cx="200" cy="184" r="128" fill="{p["accent"]}"/>'
            f'<circle cx="256" cy="240" r="88" fill="{p["accent2"]}" opacity="0.88"/>'
            f'<circle cx="150" cy="132" r="46" fill="{p["surface"]}" opacity="0.9"/>'
            f'<rect x="84" y="308" width="232" height="16" rx="8" fill="{p["ink"]}"/>'
            f'<rect x="84" y="340" width="146" height="10" rx="5" fill="{p["muted"]}"/>'
        )
        return _wrap_svg(body, 400, 400), 400, 400
    if kind == 'avatar':
        tones = [p['accent'], p['accent2'], p['accent_text']]
        tone = tones[seed % 3]
        body = (
            f'<rect width="160" height="160" rx="80" fill="{p["bg"]}"/>'
            f'<circle cx="80" cy="80" r="76" fill="{tone}"/>'
            f'<circle cx="80" cy="64" r="26" fill="{p["surface"]}"/>'
            f'<path d="M34 132 C40 96 120 96 126 132 Z" fill="{p["surface"]}"/>'
        )
        return _wrap_svg(body, 160, 160), 160, 160
    if kind == 'chart':
        body = (
            f'<rect width="640" height="420" rx="20" fill="{p["bg"]}"/>'
            f'<rect x="42" y="42" width="556" height="336" rx="18" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
            f'<rect x="82" y="84" width="136" height="14" rx="7" fill="{p["ink"]}"/>'
            f'<rect x="82" y="112" width="92" height="10" rx="5" fill="{p["muted"]}"/>'
            f'<rect x="82" y="176" width="56" height="144" rx="8" fill="{p["line"]}"/>'
            f'<rect x="170" y="150" width="56" height="170" rx="8" fill="{p["accent"]}"/>'
            f'<rect x="258" y="206" width="56" height="114" rx="8" fill="{p["line"]}"/>'
            f'<rect x="346" y="132" width="56" height="188" rx="8" fill="{p["accent2"]}"/>'
            f'<rect x="434" y="188" width="56" height="132" rx="8" fill="{p["line"]}"/>'
            f'<path d="M92 148 L178 118 L266 162 L354 102 L442 140 L520 88" fill="none" stroke="{p["ink"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="520" cy="88" r="10" fill="{p["ink"]}"/>'
        )
        return _wrap_svg(body, 640, 420), 640, 420
    if kind == 'browser':
        body = (
            f'<rect width="640" height="420" rx="20" fill="{p["bg"]}"/>'
            f'<rect x="48" y="48" width="544" height="324" rx="16" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
            f'<rect x="48" y="48" width="544" height="48" rx="16" fill="{p["ink"]}"/>'
            f'<circle cx="78" cy="72" r="6" fill="{p["accent"]}"/><circle cx="98" cy="72" r="6" fill="{p["accent2"]}"/><circle cx="118" cy="72" r="6" fill="{p["surface"]}"/>'
            f'<rect x="78" y="126" width="156" height="180" rx="12" fill="{p["bg"]}" stroke="{p["line"]}" stroke-width="2"/>'
            f'<rect x="98" y="148" width="84" height="12" rx="6" fill="{p["ink"]}"/>'
            f'<rect x="98" y="174" width="112" height="9" rx="4" fill="{p["muted"]}"/>'
            f'<rect x="98" y="196" width="96" height="9" rx="4" fill="{p["line"]}"/>'
            f'<rect x="98" y="240" width="112" height="38" rx="8" fill="{p["accent"]}"/>'
            f'<rect x="262" y="126" width="292" height="88" rx="12" fill="{p["accent2"]}"/>'
            f'<rect x="262" y="232" width="136" height="74" rx="12" fill="{p["bg"]}" stroke="{p["line"]}" stroke-width="2"/>'
            f'<rect x="418" y="232" width="136" height="74" rx="12" fill="{p["bg"]}" stroke="{p["line"]}" stroke-width="2"/>'
        )
        return _wrap_svg(body, 640, 420), 640, 420
    body = (
        f'<rect width="640" height="420" rx="20" fill="{p["bg"]}"/>'
        f'{_stars(p, seed, 640, 420)}'
        f'<rect x="42" y="42" width="556" height="336" rx="18" fill="{p["surface"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="42" y="42" width="196" height="336" rx="18" fill="{p["ink"]}"/>'
        f'<circle cx="86" cy="94" r="18" fill="{p["accent"]}"/>'
        f'<rect x="72" y="140" width="112" height="12" rx="6" fill="{p["surface"]}" opacity="0.9"/>'
        f'<rect x="72" y="168" width="82" height="9" rx="4" fill="{p["muted"]}"/>'
        f'<rect x="72" y="220" width="112" height="34" rx="8" fill="{p["accent"]}"/>'
        f'<rect x="270" y="82" width="156" height="16" rx="8" fill="{p["ink"]}"/>'
        f'<rect x="270" y="116" width="96" height="10" rx="5" fill="{p["muted"]}"/>'
        f'<rect x="270" y="160" width="130" height="84" rx="12" fill="{p["bg"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<rect x="418" y="160" width="130" height="84" rx="12" fill="{p["bg"]}" stroke="{p["line"]}" stroke-width="2"/>'
        f'<path d="M282 312 L330 276 L378 298 L426 250 L474 268 L532 226" fill="none" stroke="{p["accent"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="532" cy="226" r="8" fill="{p["accent"]}"/>'
    )
    return _wrap_svg(body, 640, 420), 640, 420


def art_img(
    t: dict[str, Any], kind: str, alt: str, seed: int | None = None, css_class: str = ''
) -> str:
    uri, width, height = art_uri(t, kind=kind, seed=seed)
    return img(uri, alt, width, height, css_class)


def esc(value: str) -> str:
    return escape(str(value), quote=True)
