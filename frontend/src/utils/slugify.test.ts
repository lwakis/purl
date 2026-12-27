import { describe, it, expect } from 'vitest';
import { slugifyProjectName } from './slugify';

describe('slugifyProjectName', () => {
  it('lowercases and joins words with dashes', () => {
    expect(slugifyProjectName('  My Project  ')).toBe('my-project');
    expect(slugifyProjectName('Coffee & Co.')).toBe('coffee-co');
  });

  it('falls back when the name has no latin characters', () => {
    expect(slugifyProjectName('Кофейня')).toBe('purl');
    expect(slugifyProjectName('Кофейня', 'presentation')).toBe('presentation');
  });
});
