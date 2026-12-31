import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent, within } from '@testing-library/react';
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
  patchElement: vi.fn(),
  reorderSections: vi.fn(),
  transferSection: vi.fn(),
  autoFixQa: vi.fn(),
  saveProjectVersion: vi.fn(),
  updateDesignSystem: vi.fn(),
  importDesignSystem: vi.fn(),
  generateSectionVariants: vi.fn(),
  applyDesignSystem: vi.fn(),
  extractDesignSystem: vi.fn(),
  exportDesignSystem: vi.fn(),
  saveProjectAsPreset: vi.fn(),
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
  deleteTemplate,
  getProjectVersions,
  getTemplate,
  getTemplates,
  patchElement,
  reorderSections,
  runQa,
  saveProjectAsPreset,
  saveProjectAsTemplate,
  saveProjectVersion,
  transferSection,
  updateProject,
} from '../services/api';
import VisualEditorPanel from './VisualEditorPanel';
import DesignSystemPanel from './DesignSystemPanel';
import QaPanel from './QaPanel';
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
    designSystemOpen: false,
    designSystem: null,
    qaPanelOpen: false,
    qaReport: null,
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

  it('QaPanel auto-fixes deterministic issues', async () => {
    vi.mocked(autoFixQa).mockResolvedValue({
      code: '<!DOCTYPE html><html lang="en"><body><img alt=""></body></html>',
      fixes: ['Added alt'],
    });
    vi.mocked(runQa).mockResolvedValue({ score: 90, passed: true, issues: [] });
    useAppStore.setState({
      qaPanelOpen: true,
      qaReport: { score: 70, passed: false, issues: [] },
      currentCode: '<html><body><img src="x"></body></html>',
      currentProject: project,
    });
    const user = userEvent.setup();
    render(<QaPanel />);

    await user.click(screen.getByRole('button', { name: 'Автоисправление' }));
    await waitFor(() => expect(autoFixQa).toHaveBeenCalledWith('<html><body><img src="x"></body></html>'));
    expect(useAppStore.getState().currentCode).toContain('alt=""');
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

  it('TemplatesGallery summarizes JSON prompts when saving and deletes custom templates from preview', async () => {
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
    vi.mocked(getTemplate).mockResolvedValue({ ...custom, html: '<html><body>Brand</body></html>' });
    vi.mocked(saveProjectAsTemplate).mockResolvedValue(custom);
    vi.mocked(deleteTemplate).mockResolvedValue(undefined);
    useAppStore.setState({
      templatesOpen: true,
      currentProject: { ...project, prompt: JSON.stringify({ summary: 'Warm editorial SaaS landing with a split hero.' }) },
    });
    const user = userEvent.setup();
    render(<TemplatesGallery />);

    await screen.findByText('Свой');
    await user.type(screen.getByLabelText('Название шаблона'), 'JSON template');
    await user.click(screen.getByRole('button', { name: 'Сохранить текущий проект' }));
    await waitFor(() =>
      expect(saveProjectAsTemplate).toHaveBeenCalledWith(
        7,
        expect.objectContaining({ description: 'Warm editorial SaaS landing with a split hero.' }),
      ),
    );

    await user.click(screen.getByRole('button', { name: 'Предпросмотр' }));
    await screen.findByTestId('template-preview-iframe');
    const dialog = screen.getByRole('dialog', { name: 'Brand' });
    await user.click(within(dialog).getByRole('button', { name: 'Удалить шаблон' }));
    await waitFor(() => expect(deleteTemplate).toHaveBeenCalledWith('custom-brand'));
    await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Brand' })).not.toBeInTheDocument());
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

    const iframe = screen.getByTestId('preview-iframe') as HTMLIFrameElement;
    fireEvent(
      window,
      new MessageEvent('message', {
        data: { type: 'purl:edit-text', selector: 'h1', text: 'New title' },
        source: iframe.contentWindow,
      }),
    );
    await waitFor(() => expect(patchElement).toHaveBeenCalledWith(html, 'h1', { text: 'New title' }));
    expect(useAppStore.getState().currentCode).toBe('<html>edited</html>');
  });
});
