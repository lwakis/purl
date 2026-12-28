import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import {
  applyContent,
  applyDesignSystem,
  applyPluginsToProject,
  auditContent,
  autoFixQa,
  clearMessages,
  createAsset,
  createComment,
  createCustomPreset,
  createCustomSection,
  createMessage,
  createPage,
  createShare,
  createVersionPreview,
  deleteAsset,
  deleteComment,
  deleteCustomPreset,
  deleteCustomSection,
  deletePage,
  deleteQaBaselines,
  deleteShare,
  deleteTemplate,
  disablePlugin,
  enablePlugin,
  exportDesignSystem,
  exportPresentation,
  exportProjectArchive,
  exportProjectZip,
  extractContent,
  extractDesignSystem,
  generateSectionVariants,
  generateVariants,
  getCustomPresets,
  getDesignSystem,
  getExamplePlugin,
  getMessages,
  getPages,
  getTemplate,
  getTemplates,
  getUsage,
  importDesignSystem,
  importDesignSystemCss,
  importProjectZip,
  importUrl,
  insertSectionTemplate,
  installPlugin,
  listAssets,
  listComments,
  listCustomSections,
  listPlugins,
  listQaBaselines,
  listSectionTemplates,
  listShares,
  patchElement,
  reorderPages,
  reorderSections,
  runProjectBrowserQa,
  runQa,
  saveProjectAsPreset,
  saveProjectAsTemplate,
  syncSectionToPages,
  transferSection,
  transferSectionToPage,
  uninstallPlugin,
  updateComment,
  updateDesignSystem,
  updatePage,
  useTemplate,
} from './api';

const fetchMock = vi.fn();

function mockResponse(
  data: unknown,
  options: { ok?: boolean; status?: number; headers?: Record<string, string> } = {},
) {
  const { ok = true, status = 200, headers = {} } = options;
  return {
    ok,
    status,
    headers: new Headers(headers),
    json: async () => data,
    text: async () => (typeof data === 'string' ? data : JSON.stringify(data)),
    blob: async () => new Blob(['binary']),
  };
}

function lastCall() {
  return fetchMock.mock.calls[fetchMock.mock.calls.length - 1];
}

beforeEach(() => {
  fetchMock.mockReset();
  vi.stubGlobal('fetch', fetchMock);
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('api endpoints', () => {
  it('handles chat messages', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse([{ id: 1 }]));
    await expect(getMessages(7)).resolves.toEqual([{ id: 1 }]);
    expect(lastCall()[0]).toBe('/api/projects/7/messages');

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 2 }));
    await createMessage(7, 'user', 'hello');
    expect(lastCall()[1]).toMatchObject({
      method: 'POST',
      body: JSON.stringify({ role: 'user', content: 'hello' }),
    });

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await expect(clearMessages(7)).resolves.toBeUndefined();
    expect(lastCall()[1]).toMatchObject({ method: 'DELETE' });
  });

  it('handles pages CRUD and reorder', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse([{ id: 1 }]));
    await expect(getPages(7)).resolves.toEqual([{ id: 1 }]);

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 2 }));
    await createPage(7, { slug: 'about', title: 'About' });
    expect(lastCall()[0]).toBe('/api/projects/7/pages');
    expect(lastCall()[1]).toMatchObject({ method: 'POST' });

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 2 }));
    await updatePage(7, 2, { title: 'Team' });
    expect(lastCall()[0]).toBe('/api/projects/7/pages/2');
    expect(lastCall()[1]).toMatchObject({ method: 'PUT' });

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await deletePage(7, 2);
    expect(lastCall()[1]).toMatchObject({ method: 'DELETE' });

    fetchMock.mockResolvedValueOnce(mockResponse([{ id: 2 }]));
    await expect(reorderPages(7, ['about', 'home'])).resolves.toEqual([{ id: 2 }]);
    expect(lastCall()[0]).toBe('/api/projects/7/pages/reorder');
  });

  it('handles templates and custom presets', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({ templates: [{ slug: 'a' }] }));
    await expect(getTemplates()).resolves.toEqual([{ slug: 'a' }]);

    fetchMock.mockResolvedValueOnce(mockResponse({ slug: 'a' }));
    await expect(getTemplate('a/b')).resolves.toEqual({ slug: 'a' });
    expect(lastCall()[0]).toBe('/api/templates/a%2Fb');

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 1 }));
    await useTemplate('a', 'sess', 'Name');
    expect(lastCall()[1]).toMatchObject({
      method: 'POST',
      body: JSON.stringify({ session_id: 'sess', name: 'Name' }),
    });

    fetchMock.mockResolvedValueOnce(mockResponse({ presets: [{ id: 'custom-a' }] }));
    await expect(getCustomPresets()).resolves.toEqual([{ id: 'custom-a' }]);

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 'custom-a' }));
    await createCustomPreset({ name: 'A', description: '', swatch: [], fragment: 'fragment' });
    expect(lastCall()[0]).toBe('/api/presets/custom');

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await deleteCustomPreset('custom-a');
    expect(lastCall()[0]).toBe('/api/presets/custom/custom-a');
  });

  it('handles design-system endpoints and blob exports', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({ design_system: { name: 'Brand' } }));
    await expect(getDesignSystem(7)).resolves.toEqual({ name: 'Brand' });

    fetchMock.mockResolvedValueOnce(mockResponse({ design_system: { name: 'Updated' } }));
    await expect(updateDesignSystem(7, { name: 'Updated' } as never)).resolves.toEqual({
      name: 'Updated',
    });

    fetchMock.mockResolvedValueOnce(
      mockResponse({ design_system: { name: 'Extracted' }, meta: { source: 'url' } }),
    );
    await expect(extractDesignSystem(7, { url: 'https://example.com' })).resolves.toMatchObject({
      meta: { source: 'url' },
    });

    fetchMock.mockResolvedValueOnce(mockResponse({ design_system: { name: 'Imported' } }));
    await expect(importDesignSystem(7, { colors: {} })).resolves.toEqual({ name: 'Imported' });

    fetchMock.mockResolvedValueOnce(mockResponse({ design_system: { name: 'CSS' } }));
    await expect(importDesignSystemCss(7, ':root{}')).resolves.toEqual({ name: 'CSS' });

    fetchMock.mockResolvedValueOnce(mockResponse({}));
    const exported = await exportDesignSystem(7, 'handoff');
    expect(exported).toBeInstanceOf(Blob);
    expect(lastCall()[0]).toBe('/api/projects/7/design-system/export?format=handoff');

    fetchMock.mockResolvedValueOnce(mockResponse({}));
    const presentation = await exportPresentation('<html/>', 'pdf', false);
    expect(presentation).toBeInstanceOf(Blob);
    expect(lastCall()[1]).toMatchObject({
      method: 'POST',
      body: JSON.stringify({ code: '<html/>', format: 'pdf', full_page: false }),
    });
  });

  it('handles variants, sections and content endpoints', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({ variants: [{ id: 'v1' }] }));
    await expect(generateVariants({ prompt: 'p' })).resolves.toEqual([{ id: 'v1' }]);

    fetchMock.mockResolvedValueOnce(mockResponse({ templates: [{ id: 'hero' }] }));
    await expect(listSectionTemplates(null, 7)).resolves.toEqual([{ id: 'hero' }]);

    fetchMock.mockResolvedValueOnce(mockResponse({ code: '<html>new</html>' }));
    await expect(insertSectionTemplate('<html/>', 'hero')).resolves.toBe('<html>new</html>');

    fetchMock.mockResolvedValueOnce(
      mockResponse({
        sections: [{ id: 3, name: 'N', description: 'D', category: 'c', html: '<div/>' }],
      }),
    );
    await expect(listCustomSections(7)).resolves.toEqual([
      { id: 'custom-3', name: 'N', description: 'D', category: 'c', html: '<div/>', custom: true },
    ]);

    fetchMock.mockResolvedValueOnce(
      mockResponse({ id: 4, name: 'N', description: 'D', category: 'c', html: '<div/>' }),
    );
    await expect(
      createCustomSection(7, { name: 'N', html: '<div/>' }),
    ).resolves.toMatchObject({ id: 'custom-4', custom: true });

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await deleteCustomSection(7, 'custom-4');
    expect(lastCall()[0]).toBe('/api/projects/7/sections/4');

    fetchMock.mockResolvedValueOnce(mockResponse({ items: [{ selector: 'h1' }] }));
    await expect(extractContent('<html/>')).resolves.toEqual([{ selector: 'h1' }]);

    fetchMock.mockResolvedValueOnce(mockResponse({ issues: [{ code: 'x' }] }));
    await expect(auditContent('<html/>')).resolves.toEqual([{ code: 'x' }]);

    fetchMock.mockResolvedValueOnce(mockResponse({ code: '<html/>', updated: 1 }));
    await expect(applyContent('<html/>', [{ selector: 'h1', text: 'Hi' }])).resolves.toEqual({
      code: '<html/>',
      updated: 1,
    });

    fetchMock.mockResolvedValueOnce(mockResponse({ variants: [{ id: 's1' }] }));
    await expect(
      generateSectionVariants({ code: '<html/>', section_id: 'hero' }),
    ).resolves.toEqual([{ id: 's1' }]);
  });

  it('handles comments and assets', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({ comments: [{ id: 1 }] }));
    await expect(listComments(7, { pageSlug: 'home', status: 'open' })).resolves.toEqual([
      { id: 1 },
    ]);
    expect(lastCall()[0]).toBe('/api/projects/7/comments?page_slug=home&status=open');

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 2 }));
    await createComment(7, { x: 1, y: 2, text: 'Fix' });
    expect(lastCall()[1]).toMatchObject({ method: 'POST' });

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 2 }));
    await updateComment(7, 2, { status: 'resolved' });
    expect(lastCall()[0]).toBe('/api/projects/7/comments/2');

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await deleteComment(7, 2);
    expect(lastCall()[1]).toMatchObject({ method: 'DELETE' });

    fetchMock.mockResolvedValueOnce(mockResponse({ assets: [{ id: 1 }] }));
    await expect(listAssets(7)).resolves.toEqual([{ id: 1 }]);

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 2 }));
    await createAsset(7, { name: 'a', mime: 'image/png', data_url: 'data:image/png;base64,a' });
    expect(lastCall()[1]).toMatchObject({ method: 'POST' });

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await deleteAsset(7, 2);
    expect(lastCall()[0]).toBe('/api/projects/7/assets/2');
  });

  it('handles QA and patch endpoints', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({ score: 90 }));
    await expect(runQa('<html/>', { use_browser: true })).resolves.toEqual({ score: 90 });
    expect(lastCall()[1]).toMatchObject({
      method: 'POST',
      body: JSON.stringify({ code: '<html/>', use_browser: true }),
    });

    fetchMock.mockResolvedValueOnce(mockResponse({ code: '<html>patched</html>' }));
    await expect(patchElement('<html/>', 'h1', { text: 'Hi' })).resolves.toBe(
      '<html>patched</html>',
    );

    fetchMock.mockResolvedValueOnce(mockResponse({ code: '<html>reordered</html>' }));
    await expect(reorderSections('<html/>', ['a'])).resolves.toBe('<html>reordered</html>');

    fetchMock.mockResolvedValueOnce(mockResponse({ code: '<html>transferred</html>' }));
    await expect(transferSection('a', 'b', 'hero', 1)).resolves.toBe('<html>transferred</html>');

    fetchMock.mockResolvedValueOnce(mockResponse({ code: '<html>fixed</html>', fixes: ['x'] }));
    await expect(autoFixQa('<html/>')).resolves.toEqual({ code: '<html>fixed</html>', fixes: ['x'] });

    fetchMock.mockResolvedValueOnce(mockResponse({ ok: true }));
    await expect(runProjectBrowserQa(7, { page_slug: 'home' })).resolves.toEqual({ ok: true });

    fetchMock.mockResolvedValueOnce(mockResponse({ baselines: [{ viewport: 'desktop' }] }));
    await expect(listQaBaselines(7, 'home')).resolves.toEqual([{ viewport: 'desktop' }]);
    expect(lastCall()[0]).toBe('/api/projects/7/qa/baselines?page_slug=home');

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await deleteQaBaselines(7, 'home');
    expect(lastCall()[1]).toMatchObject({ method: 'DELETE' });
  });

  it('handles page section transfer and sync', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({ pages: [], target_slug: 'about' }));
    await expect(
      transferSectionToPage(7, { source_slug: 'home', target_slug: 'about', section_id: 'hero' }),
    ).resolves.toEqual({ pages: [], target_slug: 'about' });

    fetchMock.mockResolvedValueOnce(mockResponse({ pages: [], updated: ['about'] }));
    await expect(
      syncSectionToPages(7, { source_slug: 'home', section_id: 'hero' }),
    ).resolves.toEqual({ pages: [], updated: ['about'] });
  });

  it('handles project templates, presets, previews and apply', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({ slug: 'tpl' }));
    await expect(saveProjectAsTemplate(7, { name: 'Tpl' })).resolves.toEqual({ slug: 'tpl' });

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await deleteTemplate('tpl');
    expect(lastCall()[0]).toBe('/api/templates/tpl');

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 'custom-p' }));
    await expect(saveProjectAsPreset(7, { name: 'P' })).resolves.toEqual({ id: 'custom-p' });

    fetchMock.mockResolvedValueOnce(mockResponse({ token: 'abc' }));
    await expect(createVersionPreview(7, 3)).resolves.toEqual({ token: 'abc' });
    expect(lastCall()[0]).toBe('/api/projects/7/versions/3/preview');

    fetchMock.mockResolvedValueOnce(
      mockResponse({ design_system: { name: 'B' }, pages: [], current_code: null }),
    );
    await expect(applyDesignSystem(7, { name: 'B' } as never)).resolves.toMatchObject({
      design_system: { name: 'B' },
    });
  });

  it('handles archive export and import', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({}, { headers: { 'X-Purl-Build-Verified': 'false' } }));
    const archive = await exportProjectArchive('<html/>', 'react', null, null, { projectId: 7 });
    expect(archive.blob).toBeInstanceOf(Blob);
    expect(archive.verified).toBe(false);
    expect(lastCall()[1]).toMatchObject({
      method: 'POST',
      body: JSON.stringify({
        code: '<html/>',
        format: 'react',
        design_system: null,
        model: null,
        project_id: 7,
        force: false,
      }),
    });

    fetchMock.mockResolvedValueOnce(mockResponse({}));
    await expect(exportProjectZip(7)).resolves.toBeInstanceOf(Blob);

    fetchMock.mockResolvedValueOnce(mockResponse({ id: 9 }));
    const file = new File(['zip'], 'project.zip', { type: 'application/zip' });
    await expect(importProjectZip(file, 'sess-1')).resolves.toEqual({ id: 9 });
    expect(lastCall()[0]).toBe('/api/projects/import?session_id=sess-1');
    expect(lastCall()[1].body).toBeInstanceOf(FormData);
  });

  it('handles plugins, shares and URL import', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({ plugins: [] }));
    await expect(listPlugins()).resolves.toEqual({ plugins: [] });

    fetchMock.mockResolvedValueOnce(mockResponse({ slug: 'p' }));
    await installPlugin({ name: 'P' });
    expect(lastCall()[0]).toBe('/api/plugins/install');

    fetchMock.mockResolvedValueOnce(mockResponse({ slug: 'p' }));
    await enablePlugin('p');
    expect(lastCall()[0]).toBe('/api/plugins/p/enable');

    fetchMock.mockResolvedValueOnce(mockResponse({ slug: 'p' }));
    await disablePlugin('p');
    expect(lastCall()[0]).toBe('/api/plugins/p/disable');

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await uninstallPlugin('p');
    expect(lastCall()[1]).toMatchObject({ method: 'DELETE' });

    fetchMock.mockResolvedValueOnce(mockResponse({ applied: ['p'] }));
    await expect(applyPluginsToProject(7)).resolves.toEqual({ applied: ['p'] });

    fetchMock.mockResolvedValueOnce(mockResponse({ manifest: { name: 'Example' } }));
    await expect(getExamplePlugin()).resolves.toEqual({ name: 'Example' });

    fetchMock.mockResolvedValueOnce(mockResponse({ token: 'share' }));
    await expect(createShare(7, { page_slug: 'home' })).resolves.toEqual({ token: 'share' });

    fetchMock.mockResolvedValueOnce(mockResponse([{ id: 1 }]));
    await expect(listShares(7)).resolves.toEqual([{ id: 1 }]);

    fetchMock.mockResolvedValueOnce(mockResponse('', { status: 204 }));
    await deleteShare(1);
    expect(lastCall()[0]).toBe('/api/share/1');

    fetchMock.mockResolvedValueOnce(
      mockResponse({ url: 'https://example.com', design_system: {}, prompt: 'p', meta: {} }),
    );
    await expect(importUrl('https://example.com')).resolves.toMatchObject({
      url: 'https://example.com',
    });
  });

  it('normalizes usage payloads', async () => {
    fetchMock.mockResolvedValueOnce(mockResponse({ input: 10, output: 5 }));
    await expect(getUsage('sess')).resolves.toEqual({ input: 10, output: 5, total: 15 });

    fetchMock.mockResolvedValueOnce(mockResponse({}));
    await expect(getUsage('sess')).resolves.toBeNull();
  });
});
