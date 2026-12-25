import type { SectionInfo } from '../types';

const SECTION_TAGS = new Set(['HEADER', 'NAV', 'MAIN', 'SECTION', 'ARTICLE', 'ASIDE', 'FOOTER']);

function slugify(value: string, fallback: string): string {
  const slug = value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 48);
  return slug || fallback;
}

function sectionTitle(element: Element): string {
  const heading = element.querySelector('h1, h2, h3');
  const text = heading?.textContent?.trim();
  if (text) return text.slice(0, 80);
  const aria = element.getAttribute('aria-label');
  if (aria) return aria.slice(0, 80);
  const id = element.getAttribute('id') || element.tagName.toLowerCase();
  return id.replace(/-/g, ' ').replace(/\b\w/g, (char) => char.toUpperCase());
}

export function splitSections(html: string): SectionInfo[] {
  if (!html.trim()) return [];
  const doc = new DOMParser().parseFromString(html, 'text/html');
  const marked = Array.from(doc.querySelectorAll('[data-purl-section]'));
  let candidates: Element[] = marked;
  if (!candidates.length) {
    const body = doc.body;
    candidates = Array.from(body.children).filter(
      (child) =>
        SECTION_TAGS.has(child.tagName) ||
        (child.tagName === 'DIV' &&
          Boolean(child.getAttribute('id') || child.getAttribute('class'))),
    );
    if (!candidates.length) candidates = Array.from(body.children);
  }
  const used = new Set<string>();
  return candidates.map((element, index) => {
    const rawId = element.getAttribute('data-purl-section') || element.getAttribute('id');
    const base = rawId ? slugify(rawId, `section-${index + 1}`) : `section-${index + 1}`;
    let id = base;
    let suffix = 2;
    while (used.has(id)) {
      id = `${base}-${suffix}`;
      suffix += 1;
    }
    used.add(id);
    return {
      id,
      title: sectionTitle(element),
      html: element.outerHTML,
      index,
    };
  });
}
