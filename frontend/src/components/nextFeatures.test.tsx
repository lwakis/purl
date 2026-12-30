import { describe, it, expect, vi, beforeEach } from 'vitest';
import { act, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useAppStore } from '../store/appStore';
import type { PluginInfo, Project, QaReport } from '../types';

vi.mock('../services/api', () => ({
  autoFixQa: vi.fn(),
  createComment: vi.fn(),
  createMessage: vi.fn(() => Promise.resolve({ id: 1 })),
  runQa: vi.fn(),
  runProjectBrowserQa: vi.fn(),
  deleteQaBaselines: vi.fn(),
  saveProjectVersion: vi.fn(),
  getProjectVersions: vi.fn(),
  generateSectionVariants: vi.fn(),
  reorderSections: vi.fn(),
  syncSectionToPages: vi.fn(),
  transferSection: vi.fn(),
  transferSectionToPage: vi.fn(),
  updateProject: vi.fn(),
  applyPluginsToProject: vi.fn(),
  disablePlugin: vi.fn(),
  enablePlugin: vi.fn(),
  getExamplePlugin: vi.fn(),
  installPlugin: vi.fn(),
  listPlugins: vi.fn(),
  uninstallPlugin: vi.fn(),
}));

vi.mock('../services/sse', () => ({
  connectGenerateSSE: vi.fn(),
  connectIterateSSE: vi.fn(),
  connectSiteSSE: vi.fn(),
  connectSectionSSE: vi.fn(),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

import toast from 'react-hot-toast';
import {
  applyPluginsToProject,
  autoFixQa,
  createComment,
  deleteQaBaselines,
  disablePlugin,
  enablePlugin,
  generateSectionVariants,
  getExamplePlugin,
  getProjectVersions,
  installPlugin,
  listPlugins,
  runProjectBrowserQa,
  syncSectionToPages,
  transferSectionToPage,
} from '../services/api';
import { connectIterateSSE } from '../services/sse';
import QaPanel from './QaPanel';
import VisualEditorPanel from './VisualEditorPanel';
import PluginsDialog from './PluginsDialog';
import OnboardingCard from './OnboardingCard';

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

const html = `<!DOCTYPE html><html><body>
<header data-purl-section="header"><h1>Brand</h1></header>
<section data-purl-section="hero"><h2>Hero</h2></section>
<footer data-purl-section="footer"><p>Footer</p></footer>
</body></html>`;

const report: QaReport = {
  score: 88,
  passed: true,
  issues: [],
  design: {
    score: 84,
    verdict: 'solid',
    strengths: ['Clear H1 heading'],
    issues: [
      {
        severity: 'warning',
        category: 'typography',
        message: 'No explicit line-height',
        fix: 'Set line-height around 1.5-1.7',
      },
    ],
    metrics: { sections: 4, cta: 2, font_families: 2, colors: 8 },
  },
  checks: {
    browser: {
      available: true,
      ok: true,
      viewports: [
        { width: 1440, overflow: false, axe_violations: 0, broken_links: 0, failed_fonts: 0 },
      ],
      performance: { lcpMs: 900, cls: 0.01, transferBytes: 120000, requests: 8 },
      visual: [{ name: 'desktop', status: 'mismatch', diffRatio: 0.02 }],
    },
  },
};

const plugin: PluginInfo = {
  id: 1,
  slug: 'example-pack',
  name: 'Example pack',
  version: '1.0.0',
  description: 'Sample',
  manifest: { presets: [{}], templates: [{}] },
  preset_slugs: ['custom-example'],
  template_slugs: ['custom-example-template'],
  enabled: true,
  builtin: false,
  category: 'custom',
  created_at: '2024-01-01T00:00:00Z',
};

const builtinPlugin: PluginInfo = {
  id: 2,
  slug: 'brand-kit',
  name: 'Brand Kit',
  version: '1.0.0',
  description: 'Brand',
  manifest: { presets: [], templates: [] },
  preset_slugs: [],
  template_slugs: [],
  enabled: false,
  builtin: true,
  group: 'design',
  category: 'brand',
  created_at: '2024-01-01T00:00:00Z',
};

beforeEach(() => {
  vi.clearAllMocks();
  localStorage.clear();
  useAppStore.setState({
    currentProject: null,
    currentCode: '',
    qaPanelOpen: false,
    qaReport: null,
    pluginsOpen: false,
    shareOpen: false,
    editMode: false,
    pages: [],
    activePageSlug: null,
    lockedSections: [],
    theme: 'darkroom',
    prompt: '',
    preset: null,
  });
});

describe('next feature pass', () => {
  it('QaPanel runs project browser QA and updates baselines', async () => {
    vi.mocked(runProjectBrowserQa).mockResolvedValue({
      report,
      visual_images: {
        desktop: { current: 'Y3VycmVudA==', baseline: 'YmFzZWxpbmU=', diff: 'ZGlmZg==' },
      },
      baselines: [],
    });
    useAppStore.setState({
      qaPanelOpen: true,
      currentProject: project,
      currentCode: html,
      activePageSlug: 'home',
    });
    const user = userEvent.setup();

    render(<QaPanel />);
    await user.click(screen.getByRole('button', { name: 'Запустить проверку' }));
    await waitFor(() =>
      expect(runProjectBrowserQa).toHaveBeenCalledWith(7, {
        code: html,
        page_slug: 'home',
        update_baseline: false,
      }),
    );
    expect(await screen.findByText('Дизайн-критика')).toBeInTheDocument();
    expect(screen.getByText('No explicit line-height')).toBeInTheDocument();
    expect(await screen.findByText('Визуальная регрессия')).toBeInTheDocument();
    expect(screen.getByText('Отличается')).toBeInTheDocument();
    expect(screen.getByAltText('Скриншот current для desktop')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Обновить baseline' }));
    await waitFor(() =>
      expect(runProjectBrowserQa).toHaveBeenLastCalledWith(7, {
        code: html,
        page_slug: 'home',
        update_baseline: true,
      }),
    );
  });

  it('VisualEditorPanel copies and syncs sections across pages', async () => {
    vi.mocked(getProjectVersions).mockResolvedValue([]);
    vi.mocked(transferSectionToPage).mockResolvedValue({
      pages: [
        { id: 1, project_id: 7, slug: 'home', title: 'Home', html, order: 0, is_home: true },
        {
          id: 2,
          project_id: 7,
          slug: 'about',
          title: 'About',
          html: `${html}<section data-purl-section="footer"><p>Footer</p></section>`,
          order: 1,
          is_home: false,
        },
      ],
      target_slug: 'about',
    });
    vi.mocked(syncSectionToPages).mockResolvedValue({
      pages: [
        { id: 1, project_id: 7, slug: 'home', title: 'Home', html, order: 0, is_home: true },
        { id: 2, project_id: 7, slug: 'about', title: 'About', html, order: 1, is_home: false },
      ],
      updated: ['about'],
    });
    useAppStore.setState({
      currentProject: project,
      currentCode: html,
      activePageSlug: 'home',
      pages: [
        { id: 1, project_id: 7, slug: 'home', title: 'Home', html, order: 0, is_home: true },
        {
          id: 2,
          project_id: 7,
          slug: 'about',
          title: 'About',
          html: '<html><body><h1>About</h1></body></html>',
          order: 1,
          is_home: false,
        },
      ],
    });
    const user = userEvent.setup();

    render(<VisualEditorPanel />);
    expect(screen.getByText('Многостраничный сайт')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Копировать на страницу' }));
    await waitFor(() =>
      expect(transferSectionToPage).toHaveBeenCalledWith(7, {
        source_slug: 'home',
        target_slug: 'about',
        section_id: 'header',
      }),
    );

    await user.click(screen.getByRole('button', { name: 'На все страницы' }));
    await waitFor(() =>
      expect(syncSectionToPages).toHaveBeenCalledWith(7, {
        source_slug: 'home',
        section_id: 'header',
      }),
    );
  });

  it('PluginsDialog switches themes and installs a plugin', async () => {
    vi.mocked(listPlugins).mockResolvedValue({ plugins: [], catalog: [], active: [] });
    vi.mocked(getExamplePlugin).mockResolvedValue({
      id: 'example-pack',
      name: 'Example pack',
      presets: [],
      templates: [],
    });
    vi.mocked(installPlugin).mockResolvedValue(plugin);
    useAppStore.setState({ pluginsOpen: true });
    const user = userEvent.setup();

    render(<PluginsDialog />);
    await user.click(screen.getByRole('button', { name: 'Daylight' }));
    expect(useAppStore.getState().theme).toBe('daylight');
    await user.click(screen.getByRole('button', { name: 'Graphite' }));
    expect(useAppStore.getState().theme).toBe('graphite');

    await user.click(screen.getByText('Дополнительно: установить свой плагин'));
    await user.click(screen.getByRole('button', { name: 'Пример' }));
    await waitFor(() =>
      expect(
        (screen.getByLabelText('JSON-манифест плагина') as HTMLTextAreaElement).value,
      ).toContain('example-pack'),
    );
    await user.click(screen.getByRole('button', { name: 'Установить' }));
    await waitFor(() => expect(installPlugin).toHaveBeenCalledTimes(1));
    expect(await screen.findByText('Example pack')).toBeInTheDocument();
  });

  it('PluginsDialog connects a built-in plugin and applies it to the project', async () => {
    vi.mocked(listPlugins).mockResolvedValue({
      plugins: [],
      catalog: [builtinPlugin],
      active: [],
    });
    vi.mocked(enablePlugin).mockResolvedValue({ ...builtinPlugin, enabled: true });
    vi.mocked(disablePlugin).mockResolvedValue({ ...builtinPlugin, enabled: false });
    const appliedHtml =
      '<!DOCTYPE html><html><body data-purl-plugin="brand-kit"></body></html>';
    vi.mocked(applyPluginsToProject).mockResolvedValue({
      pages: [
        {
          id: 1,
          project_id: 7,
          slug: 'home',
          title: 'Home',
          html: appliedHtml,
          order: 0,
          is_home: true,
        },
      ],
      applied: ['brand-kit'],
      current_code: appliedHtml,
    });
    useAppStore.setState({
      pluginsOpen: true,
      currentProject: project,
      activePageSlug: 'home',
      pages: [],
    });
    const user = userEvent.setup();

    render(<PluginsDialog />);
    expect(await screen.findByText('Бренд-кит')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Подключить' }));
    await waitFor(() => expect(enablePlugin).toHaveBeenCalledWith('brand-kit'));
    expect(await screen.findByRole('button', { name: 'Отключить' })).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Применить к проекту' }));
    await waitFor(() => expect(applyPluginsToProject).toHaveBeenCalledWith(7));
    expect(useAppStore.getState().currentCode).toContain('brand-kit');
  });

  it('PluginsDialog shows presets, template previews, prompt and usage guide', async () => {
    const rich: PluginInfo = {
      id: 5,
      slug: 'rich-pack',
      name: 'Rich pack',
      version: '2.0.0',
      description: 'Rich plugin',
      manifest: {
        prompt: 'Lead with proof near every call to action.',
        presets: [
          {
            name: 'Direct response',
            description: 'Benefit-led landing layout',
            swatch: ['#FFF8F0', '#1A1A1A', '#E4572E'],
          },
        ],
        templates: [
          {
            name: 'Lead magnet landing',
            description: 'Short form and proof',
            html: '<!DOCTYPE html><html><body><h1>Lead magnet</h1></body></html>',
          },
        ],
        postprocess: ['seo', 'a11y'],
      },
      preset_slugs: ['custom-direct'],
      template_slugs: ['custom-lead'],
      enabled: false,
      builtin: false,
      category: 'marketing',
      created_at: '2024-01-01T00:00:00Z',
    };
    vi.mocked(listPlugins).mockResolvedValue({ plugins: [rich], catalog: [], active: [] });
    useAppStore.setState({ pluginsOpen: true });
    const user = userEvent.setup();

    render(<PluginsDialog />);
    expect(await screen.findByText('Rich pack')).toBeInTheDocument();
    expect(screen.getByText('Как пользоваться после подключения')).toBeInTheDocument();
    expect(screen.getByText('Пресеты')).toBeInTheDocument();
    expect(screen.getByText('Direct response')).toBeInTheDocument();
    expect(screen.getByText('Шаблоны')).toBeInTheDocument();
    expect(screen.getByText('Lead magnet landing')).toBeInTheDocument();
    expect(screen.getByText('Подсказка для генерации')).toBeInTheDocument();
    expect(screen.getByText('Lead with proof near every call to action.')).toBeInTheDocument();
    expect(screen.getByText('Постобработка')).toBeInTheDocument();
    expect(screen.getByText('SEO: title, description, Open Graph')).toBeInTheDocument();
    const preview = screen.getByTitle('Превью шаблона «Lead magnet landing»');
    expect(preview.getAttribute('srcdoc')).toContain('Lead magnet');

    await user.click(screen.getByRole('button', { name: 'Открыть шаблоны' }));
    expect(useAppStore.getState().pluginsOpen).toBe(false);
    expect(useAppStore.getState().templatesOpen).toBe(true);
  });

  it('VisualEditorPanel opens section variants from a section row', async () => {
    vi.mocked(getProjectVersions).mockResolvedValue([]);
    vi.mocked(generateSectionVariants).mockResolvedValue([
      {
        id: 'variant-1',
        index: 0,
        label: 'A',
        directive: 'Bolder hero',
        section_html: '<section>Hero</section>',
        html: html,
      },
    ]);
    useAppStore.setState({
      currentCode: html,
      currentProject: project,
      activePageSlug: 'home',
      pages: [],
      lockedSections: [],
    });
    const user = userEvent.setup();
    render(<VisualEditorPanel />);

    await user.click(screen.getByRole('button', { name: 'Попробовать варианты для hero' }));
    expect(await screen.findByRole('dialog', { name: 'Варианты секции' })).toBeInTheDocument();
    await waitFor(() =>
      expect(generateSectionVariants).toHaveBeenCalledWith(
        expect.objectContaining({ section_id: 'hero' }),
      ),
    );
  });

  it('OnboardingCard fills a sample prompt and dismisses', async () => {
    const user = userEvent.setup();
    render(<OnboardingCard />);
    expect(screen.getByTestId('onboarding-card')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Попробовать пример' }));
    expect(useAppStore.getState().prompt).toContain('Morrow Coffee');
    expect(useAppStore.getState().preset).toBe('swiss');
    expect(screen.queryByTestId('onboarding-card')).not.toBeInTheDocument();
  });

  it('QaPanel resets baselines and filters design vs technical sections', async () => {
    vi.mocked(runProjectBrowserQa).mockResolvedValue({
      report,
      visual_images: {
        desktop: { current: 'Y3VycmVudA==', baseline: 'YmFzZWxpbmU=', diff: 'ZGlmZg==' },
      },
      baselines: [],
    });
    vi.mocked(deleteQaBaselines).mockResolvedValue(undefined);
    useAppStore.setState({
      qaPanelOpen: true,
      currentProject: project,
      currentCode: html,
      activePageSlug: 'home',
    });
    const user = userEvent.setup();
    render(<QaPanel />);

    await user.click(screen.getByRole('button', { name: 'Запустить проверку' }));
    expect(await screen.findByText('Визуальная регрессия')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Сбросить baseline' }));
    await waitFor(() => expect(deleteQaBaselines).toHaveBeenCalledWith(7, 'home'));
    expect(toast.success).toHaveBeenCalledWith('Визуальные baseline сброшены');
    expect(screen.queryByAltText('Скриншот current для desktop')).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Дизайн' }));
    expect(screen.getByText('Дизайн-критика')).toBeInTheDocument();
    expect(screen.queryByText('Браузерные проверки')).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Технические' }));
    expect(screen.getByText('Браузерные проверки')).toBeInTheDocument();
    expect(screen.queryByText('Дизайн-критика')).not.toBeInTheDocument();
  });

  it('QaPanel highlights and pins design issues', async () => {
    const issueReport: QaReport = {
      ...report,
      design: {
        ...report.design!,
        issues: [
          {
            severity: 'warning',
            category: 'typography',
            message: 'No explicit line-height',
            fix: 'Set line-height around 1.5-1.7',
            selector: 'h1',
          },
        ],
      },
    };
    vi.mocked(createComment).mockResolvedValue({
      id: 99,
      project_id: 7,
      page_slug: 'home',
      x: 12,
      y: 34,
      selector: 'h1',
      text: '[typography] No explicit line-height — Set line-height around 1.5-1.7',
      author: 'Design QA',
      status: 'open',
      severity: 'medium',
      category: 'typography',
    });
    useAppStore.setState({
      qaPanelOpen: true,
      qaReport: issueReport,
      currentProject: project,
      currentCode: html,
      activePageSlug: 'home',
      reviewComments: [],
    });
    const user = userEvent.setup();
    const iframe = document.createElement('iframe');
    iframe.setAttribute('data-testid', 'preview-iframe');
    document.body.appendChild(iframe);
    const postMessage = vi.spyOn(iframe.contentWindow!, 'postMessage');

    render(<QaPanel />);
    await user.click(screen.getByRole('button', { name: 'Показать в предпросмотре' }));
    expect(postMessage).toHaveBeenCalledWith({ type: 'purl:highlight', selector: 'h1' }, '*');
    expect(useAppStore.getState().qaPanelOpen).toBe(false);

    await act(async () => {
      useAppStore.setState({ qaPanelOpen: true });
    });
    await user.click(screen.getByRole('button', { name: 'Закрепить комментарием' }));
    window.dispatchEvent(
      new MessageEvent('message', {
        data: { type: 'purl:located', selector: 'h1', x: 12, y: 34 },
        source: iframe.contentWindow,
      }),
    );
    await waitFor(() =>
      expect(createComment).toHaveBeenCalledWith(
        7,
        expect.objectContaining({
          x: 12,
          y: 34,
          selector: 'h1',
          severity: 'medium',
          category: 'typography',
        }),
      ),
    );
    expect(useAppStore.getState().reviewMode).toBe(true);
    expect(useAppStore.getState().reviewComments).toHaveLength(1);
    expect(useAppStore.getState().qaPanelOpen).toBe(false);
    iframe.remove();
  });

  it('QaPanel reports rerun and auto-fix failures', async () => {
    vi.mocked(runProjectBrowserQa).mockRejectedValue(new Error('qa down'));
    vi.mocked(autoFixQa).mockRejectedValue(new Error('fix failed'));
    useAppStore.setState({
      qaPanelOpen: true,
      qaReport: report,
      currentProject: project,
      currentCode: html,
      activePageSlug: 'home',
    });
    const user = userEvent.setup();
    render(<QaPanel />);

    await user.click(screen.getByRole('button', { name: 'Запустить проверку' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('qa down'));

    await user.click(screen.getByRole('button', { name: 'Автоисправление' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('fix failed'));
  });

  it('QaPanel sends failed issues to the AI fix flow', async () => {
    vi.mocked(connectIterateSSE).mockResolvedValue(undefined);
    const failedReport: QaReport = {
      ...report,
      passed: false,
      issues: [{ severity: 'error', category: 'accessibility', message: 'Missing alt text' }],
    };
    useAppStore.setState({
      qaPanelOpen: true,
      qaReport: failedReport,
      currentProject: project,
      currentCode: html,
      activePageSlug: 'home',
    });
    const user = userEvent.setup();
    render(<QaPanel />);

    await user.click(screen.getByRole('button', { name: 'Исправить с ИИ' }));
    await waitFor(() => expect(connectIterateSSE).toHaveBeenCalled());
    expect(useAppStore.getState().qaPanelOpen).toBe(false);
  });
});
