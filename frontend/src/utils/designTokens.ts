import type { DesignSystem } from '../types';
import { BRAND_COLORS } from '../theme';

/** Default brand palette used when a project has no design system yet. */
export const DEFAULT_DESIGN_COLORS = {
  background: BRAND_COLORS.paper,
  surface: '#FFFFFF',
  text: '#171614',
  muted: '#6B665E',
  primary: '#D8492F',
  accent: BRAND_COLORS.primary,
  border: '#E4DFD5',
} as const;

export function createDefaultDesignSystem(): DesignSystem {
  return {
    name: 'Brand',
    source: 'manual',
    locked: false,
    tokens: {
      colors: { ...DEFAULT_DESIGN_COLORS },
      fonts: { display: 'Space Grotesk', body: 'DM Sans', google_fonts: [] },
      spacing: ['4px', '8px', '16px', '24px', '32px', '48px', '64px'],
      radii: ['0px', '8px', '16px'],
      shadows: [],
      type_scale: {},
    },
    components: [],
    notes: '',
    brand_kit: { logo_data_url: '', logo_alt: '', palette: [] },
  };
}

export function designTokensCss(designSystem: DesignSystem | null | undefined): string {
  if (!designSystem) return '';
  const tokens = designSystem.tokens;
  const lines = [':root {'];
  for (const [key, value] of Object.entries(tokens.colors)) {
    lines.push(`  --color-${key}: ${value};`);
  }
  lines.push(`  --font-display: '${tokens.fonts.display}', sans-serif;`);
  lines.push(`  --font-body: '${tokens.fonts.body}', sans-serif;`);
  tokens.spacing.forEach((value, index) => lines.push(`  --space-${index + 1}: ${value};`));
  tokens.radii.forEach((value, index) => lines.push(`  --radius-${index + 1}: ${value};`));
  lines.push('}');
  return lines.join('\n');
}
