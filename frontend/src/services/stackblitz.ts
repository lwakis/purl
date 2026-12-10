/**
 * "Open in StackBlitz" — hand the current page to StackBlitz as a throwaway
 * project.
 *
 * StackBlitz accepts a plain HTML form POST (no SDK and no backend round-trip):
 * https://developer.stackblitz.com/platform/api/post-api. The generated page is
 * self-contained, so a single `index.html` in the `javascript` template renders
 * it straight into the preview pane. Everything stays in the browser; the page
 * is never uploaded anywhere except to StackBlitz when the user clicks.
 */

const STACKBLITZ_RUN_URL = 'https://stackblitz.com/run';
const PAGE_TITLE_RE = /<title[^>]*>([\s\S]*?)<\/title>/i;

export const DEFAULT_STACKBLITZ_TITLE = 'Purl preview';
export const STACKBLITZ_DESCRIPTION = 'A page generated with Purl.';

export interface StackBlitzProject {
  title: string;
  description: string;
  template: 'javascript';
  files: Record<string, string>;
}

/** Return the raw `<title>` text, with inner markup removed and whitespace collapsed. */
export function extractPageTitle(code: string): string {
  const match = PAGE_TITLE_RE.exec(code);
  if (!match) return '';
  return match[1]
    .replace(/<[^>]*>/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

/** Prefer the project name, then the page's `<title>`, then a readable default. */
export function stackBlitzTitle(code: string, preferred?: string | null): string {
  const name = preferred?.trim();
  if (name) return name;
  return extractPageTitle(code) || DEFAULT_STACKBLITZ_TITLE;
}

/** Build the project payload StackBlitz expects from a single self-contained page. */
export function buildStackBlitzProject(code: string, title?: string | null): StackBlitzProject {
  return {
    title: stackBlitzTitle(code, title),
    description: STACKBLITZ_DESCRIPTION,
    template: 'javascript',
    files: { 'index.html': code },
  };
}

/** Flatten the project into the form field names documented by StackBlitz. */
export function stackBlitzFormFields(project: StackBlitzProject): Array<[string, string]> {
  const fields: Array<[string, string]> = [
    ['project[title]', project.title],
    ['project[description]', project.description],
    ['project[template]', project.template],
  ];
  for (const [path, contents] of Object.entries(project.files)) {
    fields.push([`project[files][${path}]`, contents]);
  }
  return fields;
}

/**
 * Submit the project to StackBlitz in a new tab.
 *
 * A real form submit (rather than `fetch`) is deliberate: StackBlitz reads the
 * POST body and opens the editor, and the browser keeps the click's user
 * gesture so popup blockers allow the new tab. The form is removed immediately
 * after submission.
 */
export function openStackBlitzProject(project: StackBlitzProject): void {
  const form = document.createElement('form');
  form.method = 'POST';
  form.action = STACKBLITZ_RUN_URL;
  form.target = '_blank';
  form.setAttribute('rel', 'noopener noreferrer');
  form.style.display = 'none';

  for (const [name, value] of stackBlitzFormFields(project)) {
    const field = document.createElement('input');
    field.type = 'hidden';
    field.name = name;
    field.value = value;
    form.append(field);
  }

  document.body.append(form);
  try {
    form.submit();
  } finally {
    form.remove();
  }
}

/** Convenience wrapper used by the UI. */
export function openInStackBlitz(code: string, title?: string | null): void {
  openStackBlitzProject(buildStackBlitzProject(code, title));
}
