import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useAppStore } from '../store/appStore';
import type { CustomDomain, PluginInfo, Project, QaReport } from '../types';

vi.mock('../services/api', () => ({
  getQualityGate: vi.fn(),
  updateQualityGate: vi.fn(),
  evaluateQualityGate: vi.fn(),
  autoFixQa: vi.fn(),
  runQa: vi.fn(),
  runProjectBrowserQa: vi.fn(),
  deleteQaBaselines: vi.fn(),
  saveProjectVersion: vi.fn(),
  getProjectVersions: vi.fn(),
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
  addDomain: vi.fn(),
  createShare: vi.fn(),
  deleteDomain: vi.fn(),
  deleteShare: vi.fn(),
  listDomains: vi.fn(),
  listShares: vi.fn(),
  verifyDomain: vi.fn(),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

import {
  addDomain,
  applyPluginsToProject,
  createShare,
  disablePlugin,
  enablePlugin,
  getExamplePlugin,
  getProjectVersions,
  getQualityGate,
  installPlugin,
  listDomains,
  listPlugins,
  listShares,
  runProjectBrowserQa,
  syncSectionToPages,
  transferSectionToPage,
  verifyDomain,
} from '../services/api';
import QaPanel from './QaPanel';
import VisualEditorPanel from './VisualEditorPanel';
import PluginsDialog from './PluginsDialog';
import OnboardingCard from './OnboardingCard';
import ShareDialog from './ShareDialog';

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

const domain: CustomDomain = {
  id: 3,
  project_id: 7,
  domain: 'shop.example.com',
  verified: false,
  token: 'tok',
  url: 'https://shop.example.com',
  dns: {
    txt_name: '_purl.shop.example.com',
    txt_value: 'purl-verify=tok',
    cname_name: 'shop.example.com',
    cname_target: 'purl.test',
  },
  created_at: '2024-01-01T00:00:00Z',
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
  slug: 'seo-social',
  name: 'SEO & Social',
  version: '1.0.0',
  description: 'SEO',
  manifest: { presets: [], templates: [] },
  preset_slugs: [],
  template_slugs: [],
  enabled: false,
  builtin: true,
  category: 'seo',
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
    vi.mocked(getQualityGate).mockResolvedValue({
      enabled: false,
      block_on_error: true,
      max_weight_kb: null,
      max_lcp_ms: null,
      max_cls: null,
      max_requests: null,
      fail_on_categories: [],
    });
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
      '<!DOCTYPE html><html><head><meta property="og:title" content="x"></head><body></body></html>';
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
      applied: ['seo-social'],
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
    expect(await screen.findByText('SEO и соцсети')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Подключить' }));
    await waitFor(() => expect(enablePlugin).toHaveBeenCalledWith('seo-social'));
    expect(await screen.findByRole('button', { name: 'Отключить' })).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Применить к проекту' }));
    await waitFor(() => expect(applyPluginsToProject).toHaveBeenCalledWith(7));
    expect(useAppStore.getState().currentCode).toContain('og:title');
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

  it('ShareDialog adds, verifies and uses a custom domain', async () => {
    vi.mocked(listShares).mockResolvedValue([]);
    vi.mocked(listDomains).mockResolvedValue([]);
    vi.mocked(addDomain).mockResolvedValue(domain);
    vi.mocked(verifyDomain).mockResolvedValue({ ...domain, verified: true });
    vi.mocked(createShare).mockResolvedValue({
      id: 1,
      token: 'tok',
      project_id: 7,
      page_id: null,
      path: '/share/tok',
      url: 'https://shop.example.com/share/tok',
      custom_domain: 'shop.example.com',
      views: 0,
      expires_at: null,
      created_at: '2024-01-01T00:00:00Z',
    });
    useAppStore.setState({ shareOpen: true, currentProject: project });
    const user = userEvent.setup();

    render(<ShareDialog />);
    await user.type(screen.getByLabelText('shop.example.com'), 'shop.example.com');
    await user.click(screen.getByRole('button', { name: 'Добавить домен' }));
    await waitFor(() => expect(addDomain).toHaveBeenCalledWith(7, 'shop.example.com'));
    expect(await screen.findByText('shop.example.com')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Проверить' }));
    await waitFor(() => expect(verifyDomain).toHaveBeenCalledWith(7, 3));
    expect(await screen.findByText('Подтверждён')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Создать ссылку' }));
    await waitFor(() =>
      expect(createShare).toHaveBeenCalledWith(7, {
        page_slug: null,
        expires_in_hours: null,
        domain_id: 3,
      }),
    );
  });
});
