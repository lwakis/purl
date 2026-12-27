import type { ThemeId } from './types';

export const THEME_IDS: ThemeId[] = [
  'darkroom',
  'graphite',
  'amber',
  'midnight',
  'daylight',
  'contrast',
];

/** Core brand palette shared by app chrome, preview guards, and default tokens. */
export const BRAND_COLORS = {
  surface: '#1A1917',
  text: '#F1EDE6',
  primary: '#F06A52',
  error: '#F2555A',
  paper: '#F7F5F0',
} as const;
