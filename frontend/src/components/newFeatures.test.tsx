import { describe, it, expect, vi, beforeEach } from 'vitest';
import { act, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useAppStore } from '../store/appStore';
import type { DesignSystem, Project, QaReport, SelectedElement, TemplateInfo } from '../types';

vi.mock('../services/api', () => ({
  runQa: vi.fn(),
  getTemplates: vi.fn(),
  getTemplate: vi.fn(),
  useTemplate: vi.fn(),
  listShares: vi.fn(),
  createShare: vi.fn(),
  deleteShare: vi.fn(),
  patchElement: vi.fn(),
  saveProjectVersion: vi.fn(),
  updateDesignSystem: vi.fn(),
  importDesignSystem: vi.fn(),
  extractDesignSystem: vi.fn(),
  exportDesignSystem: vi.fn(),
  getUsage: vi.fn(),
  createMessage: vi.fn(),
  getMessages: vi.fn(() => Promise.resolve([])),
  getPages: vi.fn(() => Promise.resolve([])),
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
  createShare,
  deleteShare,
  getMessages,
  getPages,
  getTemplate,
  getTemplates,
  listShares,
  patchElement,
  runQa,
  updateDesignSystem,
  useTemplate,
} from '../services/api';
import { loadProjectIntoStore } from '../services/projectLoader';
import QaPanel from './QaPanel';
import TemplatesGallery from './TemplatesGallery';
import ShareDialog from './ShareDialog';
import PagesBar from './PagesBar';
import ElementInspector from './ElementInspector';
import DesignSystemPanel from './DesignSystemPanel';
import PlanSpecPanel from './PlanSpecPanel';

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
};

const report: QaReport = {
  score: 72,
  passed: false,
  issues: [{ severity: 'error', category: 'accessibility', message: 'Missing alt text' }],
};

const selected: SelectedElement = {
  tag: 'h1',
  id: null,
  classes: ['title'],
  text: 'Old title',
  selector: 'h1.title',
  styles: { color: 'rgb(0, 0, 0)' },
  sectionId: 'hero',
};

beforeEach(() => {
  vi.clearAllMocks();
  useAppStore.setState({
    currentProject: null,
    currentCode: '',
    qaPanelOpen: false,
    qaReport: null,
    templatesOpen: false,
    shareOpen: false,
    designSystemOpen: false,
    designSystem: null,
    pages: [],
    activePageSlug: null,
    selectedElement: null,
    isGenerating: false,
  });
});

describe('new feature panels', () => {
  it('QaPanel shows the report and reruns QA', async () => {
    vi.mocked(runQa).mockResolvedValue({ score: 95, passed: true, issues: [] });
    useAppStore.setState({ qaPanelOpen: true, qaReport: report, currentCode: '<html></html>' });
    const user = userEvent.setup();

    render(<QaPanel />);
    expect(screen.getByText('Missing alt text')).toBeInTheDocument();
    expect(screen.getByText(/72/)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Запустить проверку' }));
    await waitFor(() => expect(runQa).toHaveBeenCalledTimes(1));
    expect(useAppStore.getState().qaReport?.score).toBe(95);
  });

  it('TemplatesGallery lists templates and creates a project from one', async () => {
    const template: TemplateInfo = {
      id: 1,
      slug: 'landing',
      name: 'Landing',
      description: 'A landing page',
      category: 'landing',
      tags: ['hero'],
      preset: null,
      prompt: 'Landing page',
    };
    vi.mocked(getTemplates).mockResolvedValue([template]);
    vi.mocked(useTemplate).mockResolvedValue(project);
    useAppStore.setState({ templatesOpen: true });
    const user = userEvent.setup();

    render(<TemplatesGallery />);
    expect(await screen.findByText('Landing')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Использовать' }));

    await waitFor(() => expect(useTemplate).toHaveBeenCalledWith('landing', expect.any(String)));
    expect(useAppStore.getState().currentProject?.id).toBe(7);
    expect(useAppStore.getState().templatesOpen).toBe(false);
  });

  it('TemplatesGallery opens a visible preview modal with the template HTML', async () => {
    const template: TemplateInfo = {
      id: 1,
      slug: 'landing',
      name: 'Landing',
      description: 'A landing page',
      category: 'landing',
      tags: ['hero'],
      preset: null,
      prompt: 'Landing page',
    };
    vi.mocked(getTemplates).mockResolvedValue([template]);
    vi.mocked(getTemplate).mockResolvedValue({
      ...template,
      html: '<!DOCTYPE html><html><body><h1>Preview me</h1></body></html>',
    });
    useAppStore.setState({ templatesOpen: true });
    const user = userEvent.setup();

    render(<TemplatesGallery />);
    expect(await screen.findByText('Landing')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Предпросмотр' }));

    await waitFor(() => expect(getTemplate).toHaveBeenCalledWith('landing'));
    const iframe = await screen.findByTestId('template-preview-iframe');
    expect(iframe.getAttribute('srcdoc')).toContain('Preview me');
    expect(screen.getByRole('dialog', { name: 'Landing' })).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Закрыть предпросмотр' }));
    expect(screen.queryByTestId('template-preview-iframe')).not.toBeInTheDocument();
    expect(useAppStore.getState().templatesOpen).toBe(true);
  });

  it('ShareDialog creates a share link', async () => {
    vi.mocked(listShares).mockResolvedValue([]);
    vi.mocked(createShare).mockResolvedValue({
      id: 1,
      token: 'tok',
      project_id: 7,
      page_id: null,
      path: '/share/tok',
      url: 'http://localhost:8000/share/tok',
      expires_at: null,
      views: 0,
      created_at: '2024-01-01T00:00:00Z',
    });
    useAppStore.setState({ shareOpen: true, currentProject: project });
    const user = userEvent.setup();

    render(<ShareDialog />);
    await user.click(screen.getByRole('button', { name: 'Создать ссылку' }));

    await waitFor(() => expect(createShare).toHaveBeenCalledWith(7, expect.any(Object)));
    expect(await screen.findByText(/\/share\/tok/)).toBeInTheDocument();
  });

  it('PagesBar switches the active page and code', async () => {
    useAppStore.setState({
      pages: [
        { id: 1, project_id: 7, slug: 'home', title: 'Home', html: '<html>home</html>', order: 0, is_home: true },
        { id: 2, project_id: 7, slug: 'about', title: 'About', html: '<html>about</html>', order: 1, is_home: false },
      ],
      activePageSlug: 'home',
      currentCode: '<html>home</html>',
    });
    const user = userEvent.setup();

    render(<PagesBar />);
    await user.click(screen.getByRole('button', { name: 'About' }));

    expect(useAppStore.getState().activePageSlug).toBe('about');
    expect(useAppStore.getState().currentCode).toBe('<html>about</html>');
  });

  it('ElementInspector applies a text patch', async () => {
    vi.mocked(patchElement).mockResolvedValue('<html>patched</html>');
    useAppStore.setState({
      currentCode: '<html>old</html>',
      selectedElement: selected,
      currentProject: project,
    });
    const user = userEvent.setup();

    render(<ElementInspector />);
    const input = screen.getByDisplayValue('Old title');
    await user.clear(input);
    await user.type(input, 'New title');
    await user.click(screen.getByRole('button', { name: 'Применить' }));

    await waitFor(() =>
      expect(patchElement).toHaveBeenCalledWith('<html>old</html>', 'h1.title', {
        text: 'New title',
      }),
    );
    expect(useAppStore.getState().currentCode).toBe('<html>patched</html>');
  });

  it('upsertPage preserves the persisted id when a streamed page has id 0', () => {
    useAppStore.setState({
      pages: [
        {
          id: 5,
          project_id: 7,
          slug: 'home',
          title: 'Home',
          html: '<html>old</html>',
          order: 0,
          is_home: true,
        },
      ],
    });
    useAppStore.getState().upsertPage({
      id: 0,
      project_id: 0,
      slug: 'home',
      title: 'Home',
      html: '<html>new</html>',
      order: 0,
      is_home: true,
    });
    const page = useAppStore.getState().pages[0];
    expect(page.id).toBe(5);
    expect(page.project_id).toBe(7);
    expect(page.html).toBe('<html>new</html>');
  });

  it('loadProjectIntoStore opens the home page HTML for multi-page projects', async () => {
    vi.mocked(getMessages).mockResolvedValue([]);
    vi.mocked(getPages).mockResolvedValue([
      {
        id: 1,
        project_id: 7,
        slug: 'home',
        title: 'Home',
        html: '<html>home page</html>',
        order: 0,
        is_home: true,
      },
      {
        id: 2,
        project_id: 7,
        slug: 'about',
        title: 'About',
        html: '<html>about page</html>',
        order: 1,
        is_home: false,
      },
    ]);

    await loadProjectIntoStore({ ...project, current_code: '<html>stale</html>' });

    expect(useAppStore.getState().activePageSlug).toBe('home');
    expect(useAppStore.getState().currentCode).toBe('<html>home page</html>');
  });

  it('DesignSystemPanel saves design tokens', async () => {
    vi.mocked(updateDesignSystem).mockResolvedValue(designSystem);
    useAppStore.setState({
      designSystemOpen: true,
      designSystem,
      currentProject: project,
      currentCode: '<html></html>',
    });
    const user = userEvent.setup();

    render(<DesignSystemPanel />);
    await user.click(screen.getByRole('button', { name: 'Сохранить' }));

    await waitFor(() => expect(updateDesignSystem).toHaveBeenCalledWith(7, expect.any(Object)));
  });

  it('ShareDialog offers a whole-site link', async () => {
    vi.mocked(listShares).mockResolvedValue([]);
    vi.mocked(createShare).mockResolvedValue({
      id: 1,
      token: 'tok',
      project_id: 7,
      page_id: null,
      site: true,
      path: '/share/tok',
      url: 'http://localhost:8000/share/tok',
      expires_at: null,
      views: 0,
      created_at: '2024-01-01T00:00:00Z',
    });
    useAppStore.setState({
      shareOpen: true,
      currentProject: project,
      pages: [
        { id: 1, project_id: 7, slug: 'home', title: 'Home', html: '<html>home</html>', order: 0, is_home: true },
      ],
    });
    const user = userEvent.setup();

    render(<ShareDialog />);
    expect(screen.getByRole('option', { name: 'Весь сайт (главная + страницы)' })).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Создать ссылку' }));

    await waitFor(() =>
      expect(createShare).toHaveBeenCalledWith(7, expect.objectContaining({ page_slug: null })),
    );
  });

  it('ShareDialog copies, reviews, revokes and reports failures', async () => {
    const link = {
      id: 4,
      token: 'tok',
      project_id: 7,
      page_id: null,
      path: '/share/tok',
      url: '/share/tok',
      expires_at: '2026-01-02T00:00:00Z',
      views: 3,
      created_at: '2024-01-01T00:00:00Z',
    };
    vi.mocked(listShares).mockResolvedValue([link]);
    vi.mocked(deleteShare).mockResolvedValue(undefined);
    useAppStore.setState({ shareOpen: true, currentProject: project });
    const user = userEvent.setup();
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText },
      configurable: true,
    });

    render(<ShareDialog />);
    expect(await screen.findByText(/Просмотров: 3/)).toBeInTheDocument();
    expect(screen.getByText(/до 2026-01-02/)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Копировать ссылку' }));
    expect(writeText).toHaveBeenCalledWith(`${window.location.origin}/share/tok`);

    await user.click(screen.getByRole('button', { name: 'Скопировать ссылку для ревью' }));
    expect(writeText).toHaveBeenCalledWith(`${window.location.origin}/share/tok?review=1`);

    await user.click(screen.getByRole('button', { name: 'Отозвать ссылку' }));
    await waitFor(() => expect(deleteShare).toHaveBeenCalledWith(4));
    expect(screen.queryByText(/Просмотров: 3/)).not.toBeInTheDocument();
  });

  it('ShareDialog sends page and expiry options and handles API errors', async () => {
    vi.mocked(listShares).mockRejectedValue(new Error('offline'));
    vi.mocked(createShare).mockRejectedValue(new Error('quota exceeded'));
    useAppStore.setState({
      shareOpen: true,
      currentProject: project,
      pages: [
        { id: 1, project_id: 7, slug: 'home', title: 'Home', html: '<html>home</html>', order: 0, is_home: true },
        { id: 2, project_id: 7, slug: 'about', title: 'About', html: '<html>about</html>', order: 1, is_home: false },
      ],
    });
    const user = userEvent.setup();

    render(<ShareDialog />);
    await waitFor(() => expect(listShares).toHaveBeenCalledWith(7));
    await user.selectOptions(screen.getByLabelText('Страница'), 'about');
    await user.selectOptions(screen.getByLabelText('Срок действия'), '24');
    await user.click(screen.getByRole('button', { name: 'Создать ссылку' }));

    await waitFor(() =>
      expect(createShare).toHaveBeenCalledWith(7, {
        page_slug: 'about',
        expires_in_hours: 24,
      }),
    );
    expect(toast.error).toHaveBeenCalledWith('quota exceeded');
  });

  it('ShareDialog shows a project prompt and handles clipboard and revoke failures', async () => {
    const link = {
      id: 5,
      token: 'tok',
      project_id: 7,
      page_id: null,
      path: '/share/tok',
      url: 'https://purl.example/share/tok?x=1',
      expires_at: null,
      views: 0,
      created_at: '2024-01-01T00:00:00Z',
    };
    vi.mocked(listShares).mockResolvedValue([link]);
    vi.mocked(deleteShare).mockRejectedValue(new Error('revoke failed'));
    useAppStore.setState({ shareOpen: true, currentProject: project });
    const user = userEvent.setup();
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: vi.fn().mockRejectedValue(new Error('denied')) },
      configurable: true,
    });

    render(<ShareDialog />);
    await screen.findByText('https://purl.example/share/tok?x=1');
    await user.click(screen.getByRole('button', { name: 'Копировать ссылку' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('Не удалось скопировать ссылку'));

    await user.click(screen.getByRole('button', { name: 'Скопировать ссылку для ревью' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledTimes(2));

    await user.click(screen.getByRole('button', { name: 'Отозвать ссылку' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('revoke failed'));

    await act(async () => {
      useAppStore.setState({ currentProject: null });
    });
    expect(await screen.findByText('Сначала создайте проект')).toBeInTheDocument();
  });

  it('PlanSpecPanel shows the page spec and design plan after generation', async () => {
    useAppStore.setState({
      isGenerating: false,
      generationPlan: '## Plan\n- Hero first',
      generationSpec: {
        page_type: 'landing',
        title: 'Coffee',
        language: 'en',
        brand: 'Morrow',
        audience: 'Coffee lovers',
        goal: 'Signups',
        layout: 'split hero',
        sections: [
          {
            id: 'hero',
            type: 'hero',
            title: 'Hero',
            purpose: 'Hook',
            content: 'Headline',
          },
        ],
        interactions: [],
        imagery: '',
      },
    });
    const user = userEvent.setup();

    render(<PlanSpecPanel />);
    expect(screen.getByText('План и спецификация')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /План и спецификация/ }));
    expect(screen.getByText('Hero')).toBeInTheDocument();
    expect(screen.getByText(/Hero first/)).toBeInTheDocument();
  });
});
