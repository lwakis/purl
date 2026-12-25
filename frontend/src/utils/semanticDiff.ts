export type SectionDiffStatus = 'added' | 'removed' | 'changed' | 'unchanged';

export interface SectionDiff {
  id: string;
  title: string;
  status: SectionDiffStatus;
  old_html?: string | null;
  new_html?: string | null;
}

export interface SemanticDiffResult {
  sections: SectionDiff[];
  summary: Record<SectionDiffStatus, number>;
}

interface ParsedSection {
  id: string;
  title: string;
  html: string;
}

const SECTION_TAGS = new Set(['HEADER', 'NAV', 'MAIN', 'SECTION', 'ARTICLE', 'ASIDE', 'FOOTER']);

function slugify(value: string, fallback: string): string {
  const slug = value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 48);
  return slug || fallback;
}

function normalizeHtml(html: string): string {
  return html.replace(/\s+/g, ' ').trim();
}

function parseSections(html: string): ParsedSection[] {
  if (!html.trim()) return [];
  const doc = new DOMParser().parseFromString(html, 'text/html');
  let nodes = Array.from(doc.querySelectorAll('[data-purl-section]'));
  if (!nodes.length && doc.body) {
    nodes = Array.from(doc.body.children).filter(
      (el) =>
        SECTION_TAGS.has(el.tagName) || (el.tagName === 'DIV' && Boolean(el.id || el.className)),
    );
  }
  if (!nodes.length && doc.body) {
    nodes = Array.from(doc.body.children);
  }
  const used = new Set<string>();
  return nodes.map((el, index) => {
    const rawId = el.getAttribute('data-purl-section') || el.id || '';
    const base = rawId ? slugify(rawId, `section-${index + 1}`) : `section-${index + 1}`;
    let id = base;
    let suffix = 2;
    while (used.has(id)) {
      id = `${base}-${suffix}`;
      suffix += 1;
    }
    used.add(id);
    const heading = el.querySelector('h1, h2, h3');
    const title =
      (heading?.textContent || '').trim().slice(0, 80) ||
      (el.getAttribute('aria-label') || '').slice(0, 80) ||
      (el.id || el.tagName.toLowerCase()).replace(/-/g, ' ');
    return { id, title, html: normalizeHtml(el.outerHTML) };
  });
}

export function semanticDiff(oldHtml: string, newHtml: string): SemanticDiffResult {
  const oldSections = parseSections(oldHtml);
  const newSections = parseSections(newHtml);
  const oldById = new Map(oldSections.map((section) => [section.id, section]));
  const newById = new Map(newSections.map((section) => [section.id, section]));
  const summary: Record<SectionDiffStatus, number> = {
    added: 0,
    removed: 0,
    changed: 0,
    unchanged: 0,
  };
  const sections: SectionDiff[] = [];
  for (const section of newSections) {
    const previous = oldById.get(section.id);
    const status: SectionDiffStatus = !previous
      ? 'added'
      : previous.html === section.html
        ? 'unchanged'
        : 'changed';
    summary[status] += 1;
    sections.push({
      id: section.id,
      title: section.title,
      status,
      old_html: previous?.html ?? null,
      new_html: section.html,
    });
  }
  for (const section of oldSections) {
    if (newById.has(section.id)) continue;
    summary.removed += 1;
    sections.push({
      id: section.id,
      title: section.title,
      status: 'removed',
      old_html: section.html,
      new_html: null,
    });
  }
  return { sections, summary };
}
