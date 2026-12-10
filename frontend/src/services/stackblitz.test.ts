import { describe, it, expect, vi, afterEach } from 'vitest';
import {
  DEFAULT_STACKBLITZ_TITLE,
  buildStackBlitzProject,
  extractPageTitle,
  openInStackBlitz,
  openStackBlitzProject,
  stackBlitzFormFields,
  stackBlitzTitle,
} from './stackblitz';

const CODE =
  '<!doctype html><html><head><title>Morrow &amp; Co</title></head><body><h1>Hello</h1></body></html>';

afterEach(() => {
  vi.restoreAllMocks();
  document.body.innerHTML = '';
});

describe('stackBlitzTitle', () => {
  it('reads the page title from the document', () => {
    expect(extractPageTitle(CODE)).toBe('Morrow &amp; Co');
  });

  it('collapses markup and whitespace inside the title', () => {
    expect(extractPageTitle('<title>\n  <b>Morrow</b>\n  Coffee\n</title>')).toBe('Morrow Coffee');
  });

  it('prefers an explicit project name', () => {
    expect(stackBlitzTitle(CODE, '  My project  ')).toBe('My project');
  });

  it('falls back to the page title, then a default', () => {
    expect(stackBlitzTitle(CODE)).toBe('Morrow &amp; Co');
    expect(stackBlitzTitle('<p>untitled</p>')).toBe(DEFAULT_STACKBLITZ_TITLE);
  });
});

describe('buildStackBlitzProject', () => {
  it('wraps the page as a single-file javascript project', () => {
    const project = buildStackBlitzProject(CODE, 'Morrow');

    expect(project.title).toBe('Morrow');
    expect(project.template).toBe('javascript');
    expect(project.files).toEqual({ 'index.html': CODE });
    expect(project.description).toContain('Purl');
  });

  it('encodes every project value as a StackBlitz form field', () => {
    const fields = stackBlitzFormFields(buildStackBlitzProject(CODE, 'Morrow'));

    expect(fields).toContainEqual(['project[title]', 'Morrow']);
    expect(fields).toContainEqual(['project[template]', 'javascript']);
    expect(fields).toContainEqual(['project[files][index.html]', CODE]);
  });
});

describe('openStackBlitzProject', () => {
  it('posts the project in a new tab and removes the form afterwards', () => {
    const submit = vi
      .spyOn(HTMLFormElement.prototype, 'submit')
      .mockImplementation(function (this: HTMLFormElement) {
        expect(this.method).toBe('post');
        expect(this.action).toBe('https://stackblitz.com/run');
        expect(this.target).toBe('_blank');
        expect(this.getAttribute('rel')).toBe('noopener noreferrer');
        expect(document.body.contains(this)).toBe(true);
        const fileInput = this.querySelector<HTMLInputElement>(
          'input[name="project[files][index.html]"]',
        );
        expect(fileInput?.value).toBe(CODE);
      });

    openStackBlitzProject(buildStackBlitzProject(CODE, 'Morrow'));

    expect(submit).toHaveBeenCalledTimes(1);
    expect(document.querySelector('form')).toBeNull();
  });

  it('removes the form even when submission throws', () => {
    vi.spyOn(HTMLFormElement.prototype, 'submit').mockImplementation(() => {
      throw new Error('blocked');
    });

    expect(() => openInStackBlitz(CODE)).toThrow('blocked');
    expect(document.querySelector('form')).toBeNull();
  });
});
