/** Trigger a browser download for an in-memory blob and release its object URL. */
export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

/** Download text as a file; defaults to an HTML document. */
export function downloadText(text: string, filename: string, type = 'text/html'): void {
  downloadBlob(new Blob([text], { type }), filename);
}
