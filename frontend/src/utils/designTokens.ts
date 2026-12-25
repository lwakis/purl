import type { DesignSystem } from '../types';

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
