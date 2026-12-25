import { describe, expect, it } from 'vitest';
import { semanticDiff } from './semanticDiff';

describe('semanticDiff', () => {
  it('reports changed, added, removed and unchanged sections', () => {
    const oldHtml = `
      <html><body>
        <section data-purl-section="hero"><h1>Old</h1></section>
        <section data-purl-section="features"><h2>Features</h2></section>
        <section data-purl-section="pricing"><h2>Pricing</h2></section>
      </body></html>`;
    const newHtml = `
      <html><body>
        <section data-purl-section="hero"><h1>New</h1></section>
        <section data-purl-section="features"><h2>Features</h2></section>
        <section data-purl-section="faq"><h2>FAQ</h2></section>
      </body></html>`;
    const result = semanticDiff(oldHtml, newHtml);
    const statuses = Object.fromEntries(result.sections.map((s) => [s.id, s.status]));
    expect(statuses).toEqual({
      hero: 'changed',
      features: 'unchanged',
      faq: 'added',
      pricing: 'removed',
    });
    expect(result.summary).toEqual({ added: 1, removed: 1, changed: 1, unchanged: 1 });
  });

  it('handles empty documents', () => {
    expect(semanticDiff('', '').sections).toEqual([]);
  });
});
