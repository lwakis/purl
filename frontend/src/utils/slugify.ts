/** Turn a project name into a safe file-name stem. */
export function slugifyProjectName(name: string, fallback = 'purl'): string {
  return (
    name
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/-+/g, '-')
      .replace(/^-+|-+$/g, '') || fallback
  );
}
