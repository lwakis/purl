/** @type {import('tailwindcss').Config} */
const colorVar = (name) => `rgb(var(${name}) / <alpha-value>)`;

export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Darkroom accent — the safelight. One color, and it means "action
        // / exposure in progress". Warm red-orange, never indigo.
        primary: {
          300: colorVar('--color-primary-300'),
          400: colorVar('--color-primary-400'),
          500: colorVar('--color-primary-500'),
          600: colorVar('--color-primary-600'),
          700: colorVar('--color-primary-700'),
          800: colorVar('--color-primary-800'),
          900: colorVar('--color-primary-900'),
        },
        // Warm graphite — the darkroom itself. Themes swap these RGB triplets.
        surface: {
          50: colorVar('--color-surface-50'),
          100: colorVar('--color-surface-100'),
          200: colorVar('--color-surface-200'),
          300: colorVar('--color-surface-300'),
          400: colorVar('--color-surface-400'),
          500: colorVar('--color-surface-500'),
          600: colorVar('--color-surface-600'),
          700: colorVar('--color-surface-700'),
          800: colorVar('--color-surface-800'),
          900: colorVar('--color-surface-900'),
          950: colorVar('--color-surface-950'),
        },
        // Hairlines — "light of the safelight" edges.
        line: {
          DEFAULT: 'rgb(var(--color-line-rgb) / 0.08)',
          subtle: 'rgb(var(--color-line-rgb) / 0.05)',
          strong: 'rgb(var(--color-line-rgb) / 0.14)',
        },
        // Fibre paper — the ONLY light surface. The developed print.
        paper: {
          DEFAULT: colorVar('--color-paper'),
          ink: colorVar('--color-paper-ink'),
          wash: colorVar('--color-paper-wash'),
        },
        status: {
          success: colorVar('--color-status-success'),
          warning: colorVar('--color-status-warning'),
          error: colorVar('--color-status-error'),
        },
      },
      fontFamily: {
        // Workhorse UI face for Operate mode; character comes from the
        // room, not from a display face.
        sans: [
          '"Inter Tight Variable"',
          '"Inter Tight"',
          'Inter',
          'system-ui',
          '-apple-system',
          'sans-serif',
        ],
        // Exposure data, timestamps, version stamps — mono for measurement.
        mono: ['"JetBrains Mono"', 'Fira Code', 'ui-monospace', 'monospace'],
      },
      boxShadow: {
        overlay: '0 1px 2px rgba(0,0,0,0.4), 0 12px 40px rgba(0,0,0,0.55)',
        // The print lying on the bench — soft, warm-shadowed.
        canvas: '0 2px 4px rgba(0,0,0,0.5), 0 24px 64px rgba(0,0,0,0.6)',
        // The safelight is on: offset + blur, never a zero-offset halo.
        cta: '0 2px 12px rgba(0,0,0,0.35), 0 10px 32px rgb(var(--color-primary-600) / 0.22)',
        'segment-inset': 'inset 0 1px 0 rgb(var(--color-line-rgb) / 0.06)',
      },
      animation: {
        'pulse-dot': 'pulse-dot 1.4s ease-in-out infinite',
        'fade-in': 'fade-in 0.3s ease-out',
        'slide-up': 'slide-up 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
        'slide-in-left': 'slide-in-left 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
        'slide-in-right': 'slide-in-right 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
        shimmer: 'shimmer 1.6s linear infinite',
        // The frame "develops": density ramps in from blank paper.
        'frame-flash': 'frame-flash 0.6s cubic-bezier(0.16, 1, 0.3, 1)',
        // The safelight breathes while an exposure runs.
        'safelight-breathe': 'safelight-breathe 2.2s ease-in-out infinite',
      },
      keyframes: {
        'pulse-dot': {
          '0%, 80%, 100%': { opacity: '0.3' },
          '40%': { opacity: '1' },
        },
        'fade-in': {
          from: { opacity: '0' },
          to: { opacity: '1' },
        },
        'slide-up': {
          from: { opacity: '0', transform: 'translateY(12px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        'slide-in-left': {
          from: { opacity: '0', transform: 'translateX(-16px)' },
          to: { opacity: '1', transform: 'translateX(0)' },
        },
        'slide-in-right': {
          from: { opacity: '0', transform: 'translateX(16px)' },
          to: { opacity: '1', transform: 'translateX(0)' },
        },
        shimmer: {
          '0%': { transform: 'translateX(-100%)' },
          '100%': { transform: 'translateX(100%)' },
        },
        'frame-flash': {
          '0%': { opacity: '0.4', filter: 'grayscale(0.6)' },
          '100%': { opacity: '1', filter: 'grayscale(0)' },
        },
        'safelight-breathe': {
          '0%, 100%': { opacity: '0.85' },
          '50%': { opacity: '1' },
        },
      },
    },
  },
  plugins: [require('@tailwindcss/typography')],
};
