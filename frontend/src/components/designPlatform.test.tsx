import { describe, it, expect, vi, beforeEach } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useAppStore } from '../store/appStore';
import type { Asset, DesignSystem, PluginInfo, Project, ProjectVersion, ReviewComment } from '../types';

vi.mock('../services/api', () => ({
  generateVariants: vi.fn(),
  generateSectionVariants: vi.fn(),
  extractContent: vi.fn(),
  auditContent: vi.fn(),
  applyContent: vi.fn(),
  listSectionTemplates: vi.fn(),
  insertSectionTemplate: vi.fn(),
  createCustomSection: vi.fn(),
  deleteCustomSection: vi.fn(),
  saveProjectVersion: vi.fn(),
  listComments: vi.fn(),
  createComment: vi.fn(),
  updateComment: vi.fn(),
  deleteComment: vi.fn(),
  listAssets: vi.fn(),
  createAsset: vi.fn(),
  deleteAsset: vi.fn(),
  patchElement: vi.fn(),
  applyDesignSystem: vi.fn(),
  exportDesignSystem: vi.fn(),
  extractDesignSystem: vi.fn(),
  saveProjectAsPreset: vi.fn(),
  updateDesignSystem: vi.fn(),
  importDesignSystem: vi.fn(),
  importDesignSystemCss: vi.fn(),
  updateProject: vi.fn(),
  transferSection: vi.fn(),
  listPlugins: vi.fn(),
  installPlugin: vi.fn(),
  enablePlugin: vi.fn(),
  disablePlugin: vi.fn(),
  uninstallPlugin: vi.fn(),
  applyPluginsToProject: vi.fn(),
  getExamplePlugin: vi.fn(),
}));

vi.mock('../services/sse', () => ({
  connectSectionSSE: vi.fn(),
}));

vi.mock('../utils/palette', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../utils/palette')>();
  return { ...actual, extractPaletteFromDataUrl: vi.fn() };
});

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

import {
  applyContent,
  applyDesignSystem,
  auditContent,
  createComment,
  createCustomSection,
  extractContent,
  generateSectionVariants,
  importDesignSystemCss,
  insertSectionTemplate,
  listSectionTemplates,
  generateVariants,
  listAssets,
  listComments,
  listPlugins,
  patchElement,
  updateComment,
  updateDesignSystem,
  updateProject,
} from '../services/api';
import { extractPaletteFromDataUrl } from '../utils/palette';
import VariantsDialog from './VariantsDialog';
import ReviewOverlay from './ReviewOverlay';
import AssetLibrary from './AssetLibrary';
import DesignSystemPanel from './DesignSystemPanel';
import ElementInspector from './ElementInspector';
import CompareModal from './CompareModal';
import PluginsDialog from './PluginsDialog';
import BriefPanel from './BriefPanel';
import SectionVariantsDialog from './SectionVariantsDialog';
import ContentPanel from './ContentPanel';
import SectionLibraryDialog from './SectionLibraryDialog';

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
      background: '#FFFFFF',
      surface: '#F7F5F0',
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
};

const comment: ReviewComment = {
  id: 5,
  project_id: 7,
  page_slug: 'home',
  x: 10,
  y: 20,
  selector: 'h1',
  text: 'Make the headline shorter',
  author: 'Client',
  status: 'open',
  severity: 'medium',
  category: 'copy',
};

const asset: Asset = {
  id: 9,
  project_id: 7,
  name: 'hero.png',
  mime: 'image/png',
  data_url: 'data:image/png;base64,AAAA',
  width: 1200,
  height: 800,
};

const versions: ProjectVersion[] = [
  { id: 1, project_id: 7, version_num: 1, code: '<html>v1</html>', message: 'v1', created_at: '2024-01-01T00:00:00Z' },
  { id: 2, project_id: 7, version_num: 2, code: '<html>v2</html>', message: 'v2', created_at: '2024-01-02T00:00:00Z' },
];

const pluginBase = {
  id: 1,
  version: '1.0.0',
  description: '',
  manifest: {},
  preset_slugs: [],
  template_slugs: [],
  enabled: false,
  builtin: true,
  created_at: '2024-01-01T00:00:00Z',
};

const catalog: PluginInfo[] = [
  { ...pluginBase, id: 1, slug: 'brand-kit', name: 'Brand Kit', group: 'design', category: 'brand' },
];

beforeEach(() => {
  vi.clearAllMocks();
  vi.mocked(listAssets).mockResolvedValue([]);
  vi.mocked(auditContent).mockResolvedValue([]);
  localStorage.clear();
  useAppStore.setState({
    currentProject: null,
    currentCode: '',
    prompt: '',
    sessionId: 'sess-1',
    variantsOpen: false,
    assetsOpen: false,
    reviewMode: false,
    reviewComments: [],
    designSystemOpen: false,
    designSystem: null,
    briefOpen: false,
    brief: null,
    contentOpen: false,
    pluginsOpen: false,
    selectedElement: null,
    activePageSlug: null,
    pages: [],
    locale: 'ru',
  });
});

describe('design platform features', () => {
  it('VariantsDialog generates directions and applies the chosen one', async () => {
    vi.mocked(generateVariants).mockResolvedValue([
      {
        id: 'variant-1',
        index: 0,
        html: '<!DOCTYPE html><html><body>One</body></html>',
        design: { score: 88, verdict: 'strong', strengths: [], issues: [], metrics: {} },
      },
      {
        id: 'variant-2',
        index: 1,
        html: '<!DOCTYPE html><html><body>Two</body></html>',
        design: { score: 81, verdict: 'solid', strengths: [], issues: [], metrics: {} },
      },
    ]);
    useAppStore.setState({ variantsOpen: true, prompt: 'Coffee landing' });
    const user = userEvent.setup();
    render(<VariantsDialog />);

    await user.click(screen.getByRole('button', { name: 'Сгенерировать варианты' }));
    expect(await screen.findByText('Направление 1')).toBeInTheDocument();
    expect(screen.getByText('Направление 2')).toBeInTheDocument();
    expect(screen.getByText('Дизайн 88/100')).toBeInTheDocument();

    await user.click(screen.getAllByRole('button', { name: 'Взять это направление' })[1]);
    await waitFor(() => {
      expect(useAppStore.getState().currentCode).toContain('Two');
    });
    expect(useAppStore.getState().variantsOpen).toBe(false);
  });

  it('ReviewOverlay lists comments and resolves them', async () => {
    vi.mocked(listComments).mockResolvedValue([comment]);
    vi.mocked(updateComment).mockResolvedValue({ ...comment, status: 'resolved' });
    useAppStore.setState({
      currentProject: project,
      activePageSlug: 'home',
      reviewMode: true,
    });
    const user = userEvent.setup();
    render(<ReviewOverlay />);

    const pin = await screen.findByRole('button', { name: 'Комментарий в 10%, 20%' });
    await user.click(pin);
    expect(screen.getByText('Make the headline shorter')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Решить' }));
    await waitFor(() => {
      expect(updateComment).toHaveBeenCalledWith(7, 5, { status: 'resolved' });
    });
  });

  it('ReviewOverlay adds a comment at the clicked point', async () => {
    vi.mocked(listComments).mockResolvedValue([]);
    vi.mocked(createComment).mockResolvedValue({ ...comment, id: 6, text: 'New note' });
    useAppStore.setState({
      currentProject: project,
      activePageSlug: 'home',
      reviewMode: true,
    });
    const user = userEvent.setup();
    render(<ReviewOverlay />);
    const overlay = screen.getByTestId('review-overlay');
    vi.spyOn(overlay, 'getBoundingClientRect').mockReturnValue({
      left: 0,
      top: 0,
      width: 1000,
      height: 500,
      right: 1000,
      bottom: 500,
      x: 0,
      y: 0,
      toJSON: () => ({}),
    });
    fireEvent.click(overlay, { clientX: 250, clientY: 100 });
    const textarea = await screen.findByPlaceholderText('Что здесь изменить?');
    await user.type(textarea, 'New note');
    await user.click(screen.getByRole('button', { name: 'Добавить комментарий' }));
    await waitFor(() => {
      expect(createComment).toHaveBeenCalledWith(
        7,
        expect.objectContaining({ page_slug: 'home', x: 25, y: 20, text: 'New note' }),
      );
    });
  });

  it('AssetLibrary lists assets and replaces the selected image', async () => {
    vi.mocked(listAssets).mockResolvedValue([asset]);
    vi.mocked(patchElement).mockResolvedValue('<html><img class="hero" src="data:image/png;base64,AAAA"></html>');
    useAppStore.setState({
      assetsOpen: true,
      currentProject: project,
      currentCode: '<html><img class="hero"></html>',
      selectedElement: {
        tag: 'img',
        id: null,
        classes: ['hero'],
        text: '',
        selector: 'img.hero',
      },
    });
    const user = userEvent.setup();
    render(<AssetLibrary />);

    expect(await screen.findByText('hero.png')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Заменить выбранное изображение' }));
    await waitFor(() => {
      expect(patchElement).toHaveBeenCalledWith(
        '<html><img class="hero"></html>',
        'img.hero',
        expect.objectContaining({
          attributes: expect.objectContaining({ src: asset.data_url }),
        }),
      );
    });
    expect(useAppStore.getState().currentCode).toContain('data:image/png;base64,AAAA');
  });

  it('DesignSystemPanel shows contrast checks and applies a font pairing', async () => {
    useAppStore.setState({
      designSystemOpen: true,
      designSystem,
      currentProject: project,
    });
    const user = userEvent.setup();
    render(<DesignSystemPanel />);

    expect(screen.getByText('Контраст')).toBeInTheDocument();
    expect(screen.getByText('Шрифтовые пары')).toBeInTheDocument();
    expect(screen.getAllByText(/AA|Низкий/).length).toBeGreaterThan(0);

    await user.click(screen.getByRole('button', { name: 'Playfair Display / Inter' }));
    expect(screen.getByLabelText('Шрифт заголовков')).toHaveValue('Playfair Display');
    expect(screen.getByLabelText('Шрифт текста')).toHaveValue('Inter');
  });

  it('ElementInspector sends responsive overrides for a mobile breakpoint', async () => {
    vi.mocked(patchElement).mockResolvedValue('<html>patched</html>');
    useAppStore.setState({
      currentCode: '<html><h1 class="title">Hi</h1></html>',
      selectedElement: {
        tag: 'h1',
        id: null,
        classes: ['title'],
        text: 'Hi',
        selector: 'h1.title',
        styles: { padding: '24px' },
        sectionId: 'hero',
      },
    });
    const user = userEvent.setup();
    render(<ElementInspector />);

    await user.selectOptions(screen.getByLabelText('Брейкпоинт'), 'mobile');
    const padding = screen.getByLabelText('Отступы');
    await user.clear(padding);
    await user.type(padding, '12px');
    await user.click(screen.getByRole('button', { name: 'Применить' }));
    await waitFor(() => {
      expect(patchElement).toHaveBeenCalledWith(
        '<html><h1 class="title">Hi</h1></html>',
        'h1.title',
        expect.objectContaining({ responsive: { mobile: { padding: '12px' } } }),
      );
    });
  });

  it('ElementInspector sends hover state and alt text edits', async () => {
    vi.mocked(patchElement).mockResolvedValue('<html>patched</html>');
    useAppStore.setState({
      currentCode: '<html><img class="hero" alt="Old"></html>',
      selectedElement: {
        tag: 'img',
        id: null,
        classes: ['hero'],
        text: '',
        selector: 'img.hero',
        alt: 'Old',
        styles: {},
      },
    });
    const user = userEvent.setup();
    render(<ElementInspector />);

    await user.selectOptions(screen.getByLabelText('Состояние'), 'hover');
    const color = screen.getByLabelText('Цвет');
    await user.clear(color);
    await user.type(color, '#111111');
    const alt = screen.getByLabelText('Alt-текст');
    await user.clear(alt);
    await user.type(alt, 'New alt');
    await user.click(screen.getByRole('button', { name: 'Применить' }));
    await waitFor(() => {
      expect(patchElement).toHaveBeenCalledWith(
        '<html><img class="hero" alt="Old"></html>',
        'img.hero',
        expect.objectContaining({
          attributes: { alt: 'New alt' },
          states: { hover: { color: '#111111' } },
        }),
      );
    });
  });

  it('ElementInspector edits focus order via tabindex', async () => {
    vi.mocked(patchElement).mockResolvedValue('<html>patched</html>');
    useAppStore.setState({
      currentCode: '<html><button class="cta">Go</button></html>',
      selectedElement: {
        tag: 'button',
        id: null,
        classes: ['cta'],
        text: 'Go',
        selector: 'button.cta',
        tabIndex: null,
        styles: {},
      },
    });
    const user = userEvent.setup();
    render(<ElementInspector />);

    const focusOrder = screen.getByLabelText('Порядок фокуса (tabindex)');
    await user.type(focusOrder, '0');
    await user.click(screen.getByRole('button', { name: 'Применить' }));
    await waitFor(() => {
      expect(patchElement).toHaveBeenCalledWith(
        '<html><button class="cta">Go</button></html>',
        'button.cta',
        expect.objectContaining({ attributes: { tabindex: '0' } }),
      );
    });
  });

  it('BriefPanel saves a structured design brief', async () => {
    vi.mocked(updateProject).mockImplementation(async (_id, data) => ({
      ...project,
      brief: data.brief ?? null,
    }));
    vi.mocked(listAssets).mockResolvedValue([
      { ...asset, id: 10, kind: 'reference', note: 'Warm paper texture' },
    ]);
    useAppStore.setState({ briefOpen: true, currentProject: project, brief: null });
    const user = userEvent.setup();
    render(<BriefPanel />);

    expect(await screen.findByText(/Warm paper texture/)).toBeInTheDocument();

    await user.type(screen.getByLabelText('Аудитория'), 'Coffee roasters');
    await user.type(screen.getByLabelText('Цель'), 'Book tastings');
    await user.type(screen.getByLabelText('Обязательные секции'), 'Pricing, Testimonials');
    await user.click(screen.getByRole('button', { name: 'Сохранить бриф' }));
    await waitFor(() => {
      expect(updateProject).toHaveBeenCalledWith(
        7,
        expect.objectContaining({
          brief: expect.objectContaining({
            audience: 'Coffee roasters',
            goal: 'Book tastings',
            must_have: ['Pricing', 'Testimonials'],
          }),
        }),
      );
    });
    expect(useAppStore.getState().brief?.audience).toBe('Coffee roasters');
  });

  it('BriefPanel closes on Escape', () => {
    useAppStore.setState({ briefOpen: true, currentProject: project, brief: null });
    render(<BriefPanel />);
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(useAppStore.getState().briefOpen).toBe(false);
  });

  it('SectionVariantsDialog previews and applies a section variant', async () => {
    vi.mocked(generateSectionVariants).mockResolvedValue([
      {
        id: 'variant-1',
        index: 0,
        label: 'A',
        directive: 'Tighten spacing',
        section_html: '<section>A</section>',
        html: '<html>A</html>',
      },
      {
        id: 'variant-2',
        index: 1,
        label: 'B',
        directive: 'Bolder type',
        section_html: '<section>B</section>',
        html: '<html>B</html>',
      },
    ]);
    const onApply = vi.fn();
    const onClose = vi.fn();
    const user = userEvent.setup();
    render(
      <SectionVariantsDialog
        code={'<html><section data-purl-section="hero">Hi</section></html>'}
        sectionId="hero"
        instruction="Make it bolder"
        onApply={onApply}
        onClose={onClose}
      />,
    );

    expect(await screen.findByText('Вариант A')).toBeInTheDocument();
    expect(screen.getByText('Вариант B')).toBeInTheDocument();
    await user.click(screen.getAllByRole('button', { name: 'Взять этот вариант' })[1]);
    expect(onApply).toHaveBeenCalledWith('<html>B</html>', expect.objectContaining({ id: 'variant-2' }));
    expect(onClose).toHaveBeenCalled();
  });

  it('ContentPanel edits page copy and applies changes', async () => {
    vi.mocked(extractContent).mockResolvedValue([
      { selector: 'body > h1:nth-of-type(1)', tag: 'h1', text: 'Old headline', section_id: 'hero' },
      { selector: 'body > p:nth-of-type(1)', tag: 'p', text: 'Body copy', section_id: 'hero' },
    ]);
    vi.mocked(applyContent).mockResolvedValue({
      code: '<html><h1>New headline</h1><p>Body copy</p></html>',
      updated: 1,
    });
    useAppStore.setState({
      contentOpen: true,
      currentCode: '<html><h1>Old headline</h1><p>Body copy</p></html>',
      currentProject: project,
    });
    const user = userEvent.setup();
    render(<ContentPanel />);

    const input = await screen.findByDisplayValue('Old headline');
    await user.clear(input);
    await user.type(input, 'New headline');
    await user.click(screen.getByRole('button', { name: 'Применить изменения' }));
    await waitFor(() => {
      expect(applyContent).toHaveBeenCalledWith(
        '<html><h1>Old headline</h1><p>Body copy</p></html>',
        [{ selector: 'body > h1:nth-of-type(1)', text: 'New headline' }],
      );
    });
    expect(useAppStore.getState().currentCode).toContain('New headline');
  });

  it('SectionLibraryDialog inserts a section template', async () => {
    vi.mocked(listSectionTemplates).mockResolvedValue([
      {
        id: 'pricing-tiers',
        name: 'Pricing tiers',
        description: 'Three plans',
        category: 'conversion',
        html: '<section data-purl-section="pricing-tiers">Pricing</section>',
      },
    ]);
    vi.mocked(insertSectionTemplate).mockResolvedValue('<html><section>Pricing</section></html>');
    const onApply = vi.fn();
    const onClose = vi.fn();
    const user = userEvent.setup();
    render(
      <SectionLibraryDialog
        code="<html><body><footer>Footer</footer></body></html>"
        onApply={onApply}
        onClose={onClose}
      />,
    );

    expect(await screen.findByText('Pricing tiers')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Вставить секцию' }));
    await waitFor(() => {
      expect(insertSectionTemplate).toHaveBeenCalledWith(
        '<html><body><footer>Footer</footer></body></html>',
        'pricing-tiers',
        expect.objectContaining({ afterSectionId: undefined }),
      );
    });
    expect(onApply).toHaveBeenCalledWith('<html><section>Pricing</section></html>', expect.any(Object));
    expect(onClose).toHaveBeenCalled();
  });

  it('CompareModal offers a visual diff slider', async () => {
    const user = userEvent.setup();
    render(
      <CompareModal
        versions={versions}
        currentCode="<html>current</html>"
        initialVersionId={1}
        onClose={() => {}}
      />,
    );
    await user.click(screen.getByRole('button', { name: 'Визуальный diff' }));
    expect(screen.getByLabelText('Прозрачность')).toBeInTheDocument();
    expect(screen.getAllByTitle(/Предпросмотр дизайна/).length).toBe(2);
  });

  it('PluginsDialog lists design add-ons', async () => {
    vi.mocked(listPlugins).mockResolvedValue({ plugins: [], catalog, active: [] });
    useAppStore.setState({ pluginsOpen: true });
    render(<PluginsDialog />);
    expect(await screen.findByText('Дизайн-плагины')).toBeInTheDocument();
    expect(screen.getByText('Бренд-кит')).toBeInTheDocument();
    expect(screen.queryByText('Плагины запуска')).not.toBeInTheDocument();
  });

  it('ReviewOverlay creates and updates comment severity and category', async () => {
    vi.mocked(listComments).mockResolvedValue([]);
    vi.mocked(createComment).mockResolvedValue({
      ...comment,
      id: 6,
      text: 'Check contrast',
      severity: 'high',
      category: 'accessibility',
    });
    useAppStore.setState({
      currentProject: project,
      activePageSlug: 'home',
      reviewMode: true,
    });
    const user = userEvent.setup();
    render(<ReviewOverlay />);
    const overlay = screen.getByTestId('review-overlay');
    vi.spyOn(overlay, 'getBoundingClientRect').mockReturnValue({
      left: 0,
      top: 0,
      width: 1000,
      height: 500,
      right: 1000,
      bottom: 500,
      x: 0,
      y: 0,
      toJSON: () => ({}),
    });
    fireEvent.click(overlay, { clientX: 250, clientY: 100 });
    await user.type(await screen.findByPlaceholderText('Что здесь изменить?'), 'Check contrast');
    await user.selectOptions(screen.getByLabelText('Важность'), 'high');
    await user.selectOptions(screen.getByLabelText('Категория'), 'accessibility');
    await user.click(screen.getByRole('button', { name: 'Добавить комментарий' }));
    await waitFor(() => {
      expect(createComment).toHaveBeenCalledWith(
        7,
        expect.objectContaining({
          text: 'Check contrast',
          severity: 'high',
          category: 'accessibility',
        }),
      );
    });
  });

  it('ReviewOverlay updates severity from the active comment card', async () => {
    vi.mocked(listComments).mockResolvedValue([comment]);
    vi.mocked(updateComment).mockResolvedValue({ ...comment, severity: 'high' });
    useAppStore.setState({
      currentProject: project,
      activePageSlug: 'home',
      reviewMode: true,
    });
    const user = userEvent.setup();
    render(<ReviewOverlay />);
    await user.click(await screen.findByRole('button', { name: 'Комментарий в 10%, 20%' }));
    await user.selectOptions(screen.getByLabelText('Важность'), 'high');
    await waitFor(() => {
      expect(updateComment).toHaveBeenCalledWith(7, 5, { severity: 'high' });
    });
  });

  it('AssetLibrary extracts a moodboard palette into the brand kit', async () => {
    vi.mocked(listAssets).mockResolvedValue([
      { ...asset, id: 10, kind: 'reference', note: 'Warm paper texture' },
    ]);
    vi.mocked(extractPaletteFromDataUrl).mockResolvedValue(['#112233', '#F0F0F0', '#D8492F']);
    vi.mocked(updateDesignSystem).mockImplementation(async (_id, next) => next);
    vi.mocked(applyDesignSystem).mockImplementation(async (_id, next) => ({
      design_system: next,
      pages: [],
      current_code: null,
    }));
    useAppStore.setState({
      assetsOpen: true,
      currentProject: project,
      designSystem,
    });
    const user = userEvent.setup();
    render(<AssetLibrary />);
    await user.click(screen.getByRole('tab', { name: 'Мудборд' }));
    expect(await screen.findByText('Warm paper texture')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Палитра из мудборда' }));
    await waitFor(() => {
      expect(updateDesignSystem).toHaveBeenCalledWith(
        7,
        expect.objectContaining({
          brand_kit: expect.objectContaining({
            palette: ['#112233', '#F0F0F0', '#D8492F'],
          }),
        }),
      );
    });
    expect(applyDesignSystem).toHaveBeenCalled();
  });

  it('SectionLibraryDialog saves a section from the current page', async () => {
    vi.mocked(listSectionTemplates).mockResolvedValue([]);
    vi.mocked(createCustomSection).mockResolvedValue({
      id: 'custom-1',
      name: 'Hero',
      description: 'Hero',
      category: 'custom',
      html: '<section data-purl-section="hero"><h1>Hero</h1></section>',
      custom: true,
    });
    useAppStore.setState({ currentProject: project, designSystem });
    const user = userEvent.setup();
    render(
      <SectionLibraryDialog
        code={'<html><body><section data-purl-section="hero"><h1>Hero</h1></section></body></html>'}
        onApply={vi.fn()}
        onClose={vi.fn()}
      />,
    );
    expect(await screen.findByLabelText('Название секции')).toHaveValue('Hero');
    await user.click(screen.getByRole('button', { name: 'Сохранить в библиотеку' }));
    await waitFor(() => {
      expect(createCustomSection).toHaveBeenCalledWith(
        7,
        expect.objectContaining({
          name: 'Hero',
          html: expect.stringContaining('data-purl-section="hero"'),
        }),
      );
    });
  });

  it('DesignSystemPanel imports CSS tokens', async () => {
    vi.mocked(importDesignSystemCss).mockResolvedValue({
      ...designSystem,
      tokens: {
        ...designSystem.tokens,
        colors: { ...designSystem.tokens.colors, primary: '#123456' },
      },
    });
    useAppStore.setState({
      designSystemOpen: true,
      designSystem,
      currentProject: project,
    });
    const user = userEvent.setup();
    render(<DesignSystemPanel />);
    const input = screen.getByLabelText(/Импорт токенов/);
    const file = new File([':root { --primary: #123456; }'], 'theme.css', { type: 'text/css' });
    await user.upload(input, file);
    await waitFor(() => {
      expect(importDesignSystemCss).toHaveBeenCalledWith(7, ':root { --primary: #123456; }');
    });
  });
});
