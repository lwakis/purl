import { describe, expect, it } from 'vitest';
import { createDefaultDesignSystem, DEFAULT_DESIGN_COLORS, designTokensCss } from './designTokens';

describe('designTokens', () => {
  it('creates a fresh default design system', () => {
    const first = createDefaultDesignSystem();
    const second = createDefaultDesignSystem();

    expect(first.name).toBe('Brand');
    expect(first.tokens.colors).toEqual(DEFAULT_DESIGN_COLORS);
    expect(first.tokens.fonts.display).toBe('Space Grotesk');
    expect(first.tokens.spacing.length).toBeGreaterThan(0);
    expect(first.brand_kit).toEqual({ logo_data_url: '', logo_alt: '', palette: [] });
    expect(first.tokens.colors).not.toBe(second.tokens.colors);
  });

  it('renders CSS custom properties for a design system', () => {
    const css = designTokensCss(createDefaultDesignSystem());

    expect(css).toContain(':root {');
    expect(css).toContain(`--color-primary: ${DEFAULT_DESIGN_COLORS.primary};`);
    expect(css).toContain("--font-display: 'Space Grotesk', sans-serif;");
    expect(css).toContain("--font-body: 'DM Sans', sans-serif;");
    expect(css).toContain('--space-1: 4px;');
    expect(css).toContain('--radius-1: 0px;');
    expect(css.endsWith('}')).toBe(true);
  });

  it('returns an empty string without a design system', () => {
    expect(designTokensCss(null)).toBe('');
    expect(designTokensCss(undefined)).toBe('');
  });
});
