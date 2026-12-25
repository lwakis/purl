import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useAppStore } from '../store/appStore';
import type { DesignSystem, Project, ProjectVersion, TemplateInfo } from '../types';

vi.mock('../services/api', () => ({
  runQa: vi.fn(),
  getTemplates: vi.fn(),
  getTemplate: vi.fn(),
  useTemplate: vi.fn(),
  saveProjectAsTemplate: vi.fn(),
  deleteTemplate: vi.fn(),
  listShares: vi.fn(),
  createShare: vi.fn(),
  deleteShare: vi.fn(),
  listDeployments: vi.fn(),
  deployProject: vi.fn(),
  rollbackDeployment: vi.fn(),
  patchElement: vi.fn(),
  reorderSections: vi.fn(),
  transferSection: vi.fn(),
  autoFixQa: vi.fn(),
  saveProjectVersion: vi.fn(),
  updateDesignSystem: vi.fn(),
  applyDesignSystem: vi.fn(),
  extractDesignSystem: vi.fn(),
  exportDesignSystem: vi.fn(),
  saveProjectAsPreset: vi.fn(),
  getQualityGate: vi.fn(),
  updateQualityGate: vi.fn(),
  evaluateQualityGate: vi.fn(),
  getSiteStructure: vi.fn(),
  updateSiteStructure: vi.fn(),
  reorderPages: vi.fn(),
  getSiteFiles: vi.fn(),
  downloadSiteFiles: vi.fn(),
  getPages: vi.fn(),
  createPage: vi.fn(),
  updatePage: vi.fn(),
  deletePage: vi.fn(),
  getProjectVersions: vi.fn(),
  updateProject: vi.fn(),
  getUsage: vi.fn(),
  createMessage: vi.fn(),
  getMessages: vi.fn(() => Promise.resolve([])),
}));

vi.mock('../hooks/useGeneration', () => ({
  useGeneration: () => ({ iterate: vi.fn(), generate: vi.fn(), generateSite: vi.fn() }),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

import {
  applyDesignSystem,
  autoFixQa,
  createPage,
  deleteTemplate,
  deployProject,
  downloadSiteFiles,
  evaluateQualityGate,
  getPages,
  getProjectVersions,
  getQualityGate,
  getSiteFiles,
  getSiteStructure,
  getTemplates,
  listDeployments,
  patchElement,
  reorderPages,
  reorderSections,
  rollbackDeployment,
  runQa,
  saveProjectAsPreset,
  saveProjectAsTemplate,
  saveProjectVersion,
  transferSection,
  updatePage,
  updateProject,
  updateQualityGate,
  updateSiteStructure,
} from '../services/api';
import VisualEditorPanel from './VisualEditorPanel';
import DesignSystemPanel from './DesignSystemPanel';
import QaPanel from './QaPanel';
import DeployDialog from './DeployDialog';
import SiteStructurePanel from './SiteStructurePanel';
import TemplatesGallery from './TemplatesGallery';
import CompareModal from './CompareModal';
import PreviewPanel from './PreviewPanel';

const project: Project = {
  id: 7,
  name: 'P',
  prompt: 'Landing',
  current_code: '<html>home</html>',
  session_id: 'sess-1',
  preset: null,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

const designSystem: DesignSystem = {
  name: 'Brand',
  source: 'manual',
  locked: false,
  tokens: {
    colors: {
      background: '#F7F5F0',
      surface: '#FFFFFF',
      text: '#171614',
      muted: '#6B665E',
      primary: '#D8492F',
      accent: '#F06A52',
      border: '#E4DFD5',
    },
    fonts: { display: 'Space Grotesk', body: 'DM Sans', google_fonts: [] },
    spacing: ['4px', '8px'],
    radii: ['0px', '8px'],
    shadows: [],
    type_scale: {},
  },
  components: [],
  notes: '',
  brand_kit: { logo_data_url: '', logo_alt: '', palette: [] },
};

const html = `<!DOCTYPE html><html><body>
<header data-purl-section="header"><h1>Title</h1></header>
<section data-purl-section="hero"><h2>Hero</h2></section>
<footer data-purl-section="footer"><p>Footer</p></footer>
</body></html>`;

const version: ProjectVersion = {
  id: 11,
  project_id: 7,
  version_num: 1,
  code: html,
  message: 'v1',
  created_at: '2024-01-01T00:00:00Z',
};

beforeEach(() => {
  vi.clearAllMocks();
  useAppStore.setState({
    currentProject: null,
    currentCode: '',
    pages: [],
    activePageSlug: null,
    lockedSections: [],
    siteStructureOpen: false,
    designSystemOpen: false,
    designSystem: null,
    qaPanelOpen: false,
    qaReport: null,
    deployOpen: false,
    templatesOpen: false,
    editMode: false,
    selectedElement: null,
    isGenerating: false,
    generationError: null,
    previewRefreshKey: 0,
  });
});

describe('quality pass features', () => {
  it('VisualEditorPanel locks, reorders and transfers sections', async () => {
    vi.mocked(getProjectVersions).mockResolvedValue([version]);
    vi.mocked(reorderSections).mockResolvedValue(html.replace('header', 'header2'));
    vi.mocked(transferSection).mockResolvedValue('<html>transferred</html>');
    vi.mocked(updateProject).mockResolvedValue(project);
    vi.mocked(saveProjectVersion).mockResolvedValue(version);
    useAppStore.setState({
      currentProject: project,
      currentCode: html,
      activePageSlug: 'home',
      pages: [
        { id: 1, project_id: 7, slug: 'home', title: 'Home', html, order: 0, is_home: true },
      ],
    });
    const user = userEvent.setup();
    render(<VisualEditorPanel />);

    expect(screen.getByText('Hero')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Заблокировать hero' }));
    await waitFor(() =>
      expect(updateProject).toHaveBeenCalledWith(7, { locked_sections: ['hero'] }),
    );
    expect(useAppStore.getState().lockedSections).toEqual(['hero']);

    await user.click(screen.getByRole('button', { name: 'Опустить header' }));
    await waitFor(() => expect(reorderSections).toHaveBeenCalled());
    expect(useAppStore.getState().currentCode).toContain('header2');

    await waitFor(() => expect(screen.getByLabelText('Секция-источник')).toBeInTheDocument());
    await user.click(screen.getByRole('button', { name: 'Вставить секцию' }));
    await waitFor(() => expect(transferSection).toHaveBeenCalled());
    expect(useAppStore.getState().currentCode).toBe('<html>transferred</html>');
  });

  it('DesignSystemPanel applies tokens to all pages and saves a preset', async () => {
    vi.mocked(applyDesignSystem).mockResolvedValue({
      design_system: designSystem,
      pages: [],
      current_code: '<html>applied</html>',
    });
    vi.mocked(saveProjectAsPreset).mockResolvedValue({
      id: 'custom-brand',
      name: 'Brand preset',
      description: '',
      swatch: ['#D8492F', '#F7F5F0', '#171614'],
      fragment: 'fragment',
      custom: true,
    });
    useAppStore.setState({
      designSystemOpen: true,
      designSystem,
      currentProject: project,
      currentCode: '<html></html>',
    });
    const user = userEvent.setup();
    render(<DesignSystemPanel />);

    await user.click(screen.getByRole('button', { name: 'Применить ко всем страницам' }));
    await waitFor(() => expect(applyDesignSystem).toHaveBeenCalledWith(7, expect.any(Object)));
    expect(useAppStore.getState().currentCode).toBe('<html>applied</html>');

    const presetInput = screen.getByLabelText('Название пресета');
    await user.clear(presetInput);
    await user.type(presetInput, 'Brand preset');
    await user.click(screen.getByRole('button', { name: 'Сохранить как пресет' }));
    await waitFor(() =>
      expect(saveProjectAsPreset).toHaveBeenCalledWith(7, expect.objectContaining({ name: 'Brand preset' })),
    );
  });

  it('QaPanel saves quality gate and auto-fixes deterministic issues', async () => {
    vi.mocked(getQualityGate).mockResolvedValue({
      enabled: true,
      block_on_error: true,
      max_weight_kb: 500,
      max_lcp_ms: null,
      max_cls: null,
      max_requests: null,
      fail_on_categories: [],
    });
    vi.mocked(updateQualityGate).mockResolvedValue({
      enabled: true,
      block_on_error: true,
      max_weight_kb: 500,
      max_lcp_ms: null,
      max_cls: null,
      max_requests: null,
      fail_on_categories: [],
    });
    vi.mocked(autoFixQa).mockResolvedValue({
      code: '<!DOCTYPE html><html lang="en"><body><img alt=""></body></html>',
      fixes: ['Added alt'],
    });
    vi.mocked(runQa).mockResolvedValue({ score: 90, passed: true, issues: [] });
    vi.mocked(evaluateQualityGate).mockResolvedValue({
      quality_gate: { enabled: true, passed: true, violations: [], metrics: { weight_kb: 1, lcp_ms: 0, cls: 0, requests: 1 } },
      report: { score: 90, passed: true, issues: [] },
    });
    useAppStore.setState({
      qaPanelOpen: true,
      qaReport: { score: 70, passed: false, issues: [] },
      currentCode: '<html><body><img src="x"></body></html>',
      currentProject: project,
    });
    const user = userEvent.setup();
    render(<QaPanel />);

    await waitFor(() => expect(getQualityGate).toHaveBeenCalledWith(7));
    await user.click(screen.getByRole('button', { name: 'Сохранить gate' }));
    await waitFor(() => expect(updateQualityGate).toHaveBeenCalledWith(7, expect.any(Object)));

    await user.click(screen.getByRole('button', { name: 'Автоисправление' }));
    await waitFor(() => expect(autoFixQa).toHaveBeenCalledWith('<html><body><img src="x"></body></html>'));
    expect(useAppStore.getState().currentCode).toContain('alt=""');
  });

  it('DeployDialog shows quality gate error, forces deploy and rolls back', async () => {
    vi.mocked(listDeployments).mockResolvedValue([
      {
        id: 3,
        provider: 'netlify',
        url: 'https://demo.netlify.app',
        status: 'ok',
        deploy_id: 'dep-1',
        created_at: '2024-01-01T00:00:00Z',
      },
    ]);
    vi.mocked(deployProject)
      .mockRejectedValueOnce(new Error('Quality gate failed: Missing alt'))
      .mockResolvedValueOnce({ provider: 'netlify', url: 'https://demo.netlify.app' });
    vi.mocked(rollbackDeployment).mockResolvedValue({
      provider: 'netlify',
      url: 'https://old.netlify.app',
    });
    useAppStore.setState({ deployOpen: true, currentProject: project });
    const user = userEvent.setup();
    render(<DeployDialog />);

    await user.click(screen.getByRole('button', { name: 'Опубликовать' }));
    expect(await screen.findByText(/Quality gate failed/)).toBeInTheDocument();
    await user.click(screen.getByRole('checkbox', { name: /игнорировать quality gate/i }));
    await user.click(screen.getByRole('button', { name: 'Опубликовать' }));
    await waitFor(() =>
      expect(deployProject).toHaveBeenLastCalledWith(7, expect.objectContaining({ force: true })),
    );

    await user.click(screen.getByRole('button', { name: 'Откатить' }));
    await waitFor(() => expect(rollbackDeployment).toHaveBeenCalledWith(7, 3));
  });

  it('SiteStructurePanel edits pages, redirects and downloads site files', async () => {
    const pages = [
      { id: 1, project_id: 7, slug: 'home', title: 'Home', html, order: 0, is_home: true },
      { id: 2, project_id: 7, slug: 'about', title: 'About', html: '<html>about</html>', order: 1, is_home: false },
    ];
    vi.mocked(getSiteStructure).mockResolvedValue({
      pages: pages.map(({ id, slug, title, order, is_home }) => ({ id, slug, title, order, is_home })),
      redirects: [{ from: 'old', to: 'about' }],
      locked_sections: [],
      quality_gate: {
        enabled: false,
        block_on_error: true,
        max_weight_kb: null,
        max_lcp_ms: null,
        max_cls: null,
        max_requests: null,
        fail_on_categories: [],
      },
    });
    vi.mocked(getSiteFiles).mockResolvedValue({
      'index.html': '<html></html>',
      'favicon.svg': '<svg></svg>',
      'og-image.svg': '<svg></svg>',
    });
    vi.mocked(getPages).mockResolvedValue(pages);
    vi.mocked(createPage).mockResolvedValue({
      id: 3,
      project_id: 7,
      slug: 'pricing',
      title: 'Pricing',
      html: '',
      order: 2,
      is_home: false,
    });
    vi.mocked(updatePage).mockResolvedValue(pages[0]);
    vi.mocked(reorderPages).mockResolvedValue(pages);
    vi.mocked(updateSiteStructure).mockResolvedValue({
      pages: pages.map(({ id, slug, title, order, is_home }) => ({ id, slug, title, order, is_home })),
      redirects: [{ from: 'old', to: 'about' }],
      locked_sections: [],
      quality_gate: {
        enabled: false,
        block_on_error: true,
        max_weight_kb: null,
        max_lcp_ms: null,
        max_cls: null,
        max_requests: null,
        fail_on_categories: [],
      },
    });
    vi.mocked(downloadSiteFiles).mockResolvedValue(new Blob(['zip']));
    useAppStore.setState({
      siteStructureOpen: true,
      currentProject: project,
      pages,
      activePageSlug: 'home',
      currentCode: html,
    });
    const user = userEvent.setup();
    render(<SiteStructurePanel />);

    expect(await screen.findByText('favicon.svg')).toBeInTheDocument();
    await user.type(screen.getByLabelText('Заголовок новой страницы'), 'Pricing');
    await user.type(screen.getByLabelText('Slug новой страницы'), 'pricing');
    await user.click(screen.getByRole('button', { name: 'Добавить страницу' }));
    expect(screen.getByDisplayValue('pricing')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Сохранить структуру' }));
    await waitFor(() => expect(createPage).toHaveBeenCalledWith(7, expect.objectContaining({ slug: 'pricing' })));
    expect(updateSiteStructure).toHaveBeenCalledWith(7, { redirects: [{ from: 'old', to: 'about' }] });
    expect(reorderPages).toHaveBeenCalledWith(7, ['home', 'about', 'pricing']);

    await user.click(screen.getByRole('button', { name: 'Скачать сайт .zip' }));
    await waitFor(() => expect(downloadSiteFiles).toHaveBeenCalledWith(7));
  });

  it('TemplatesGallery saves the current project and deletes custom templates', async () => {
    const custom: TemplateInfo = {
      id: 9,
      slug: 'custom-brand',
      name: 'Brand',
      description: 'Saved',
      category: 'landing',
      tags: ['custom'],
      preset: null,
      prompt: 'Brand',
      custom: true,
    };
    vi.mocked(getTemplates).mockResolvedValue([custom]);
    vi.mocked(saveProjectAsTemplate).mockResolvedValue(custom);
    vi.mocked(deleteTemplate).mockResolvedValue(undefined);
    useAppStore.setState({ templatesOpen: true, currentProject: project });
    const user = userEvent.setup();
    render(<TemplatesGallery />);

    expect(await screen.findByText('Свой')).toBeInTheDocument();
    await user.type(screen.getByLabelText('Название шаблона'), 'My template');
    await user.click(screen.getByRole('button', { name: 'Сохранить текущий проект' }));
    await waitFor(() =>
      expect(saveProjectAsTemplate).toHaveBeenCalledWith(7, expect.objectContaining({ name: 'My template' })),
    );

    await user.click(screen.getByRole('button', { name: 'Удалить шаблон' }));
    await waitFor(() => expect(deleteTemplate).toHaveBeenCalledWith('custom-brand'));
  });

  it('CompareModal transfers a section and creates a version preview link', async () => {
    vi.mocked(transferSection).mockResolvedValue('<html>merged</html>');
    const onApplyCode = vi.fn();
    const onPreviewVersion = vi.fn();
    const user = userEvent.setup();
    render(
      <CompareModal
        versions={[version]}
        currentCode={html.replace('Hero', 'New hero')}
        initialVersionId={11}
        onClose={vi.fn()}
        onApplyCode={onApplyCode}
        onPreviewVersion={onPreviewVersion}
      />,
    );

    await user.click(screen.getByRole('button', { name: 'Код' }));
    await user.click(screen.getByRole('button', { name: 'Секции' }));
    expect(screen.getAllByTestId('section-diff-row').length).toBeGreaterThan(0);
    await user.click(screen.getByRole('button', { name: 'Взять секцию' }));
    await waitFor(() => expect(transferSection).toHaveBeenCalled());
    expect(onApplyCode).toHaveBeenCalledWith('<html>merged</html>');

    await user.click(screen.getByRole('button', { name: 'Создать preview-ссылку на эту версию' }));
    expect(onPreviewVersion).toHaveBeenCalledWith(version);
  });

  it('PreviewPanel toggles visual edit mode and applies inline text edits', async () => {
    vi.mocked(patchElement).mockResolvedValue('<html>edited</html>');
    vi.mocked(saveProjectVersion).mockResolvedValue(version);
    useAppStore.setState({
      currentCode: html,
      currentProject: project,
      activePageSlug: 'home',
      pages: [
        { id: 1, project_id: 7, slug: 'home', title: 'Home', html, order: 0, is_home: true },
      ],
    });
    const user = userEvent.setup();
    render(<PreviewPanel />);

    await user.click(screen.getByRole('button', { name: 'Визуальная правка' }));
    expect(useAppStore.getState().editMode).toBe(true);
    expect(screen.getByTestId('visual-editor-panel')).toBeInTheDocument();

    fireEvent(
      window,
      new MessageEvent('message', {
        data: { type: 'purl:edit-text', selector: 'h1', text: 'New title' },
      }),
    );
    await waitFor(() => expect(patchElement).toHaveBeenCalledWith(html, 'h1', { text: 'New title' }));
    expect(useAppStore.getState().currentCode).toBe('<html>edited</html>');
  });
});
