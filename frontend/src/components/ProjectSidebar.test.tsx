import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ProjectSidebar from './ProjectSidebar';
import { useAppStore } from '../store/appStore';
import type { Project, ProjectVersion } from '../types';

vi.mock('../services/api', () => ({
  getProjects: vi.fn(),
  getProjectVersions: vi.fn(),
  deleteProject: vi.fn(),
  duplicateProject: vi.fn(),
  getMessages: vi.fn(() => Promise.resolve([])),
  getPages: vi.fn(() => Promise.resolve([])),
  exportProjectZip: vi.fn(),
  importProjectZip: vi.fn(),
  updateProject: vi.fn(),
}));

vi.mock('react-hot-toast', () => ({
  default: { success: vi.fn(), error: vi.fn() },
}));

import {
  getProjects,
  getProjectVersions,
  deleteProject,
  duplicateProject,
  exportProjectZip,
  importProjectZip,
  updateProject,
} from '../services/api';
import toast from 'react-hot-toast';

const projectA: Project = {
  id: 1,
  name: 'Лендинг A',
  prompt: 'Лендинг для стартапа',
  current_code: '<html>A</html>',
  session_id: 's1',
  preset: null,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

const projectB: Project = {
  id: 2,
  name: 'Дашборд B',
  prompt: 'Аналитика продаж',
  current_code: '<html>B</html>',
  session_id: 's1',
  preset: 'brutalist',
  created_at: '2024-01-02T00:00:00Z',
  updated_at: '2024-01-02T00:00:00Z',
};

const versions: ProjectVersion[] = [
  {
    id: 11,
    project_id: 1,
    version_num: 1,
    code: '<html>v1</html>',
    message: 'first',
    created_at: '2024-01-01T00:00:00Z',
  },
  {
    id: 12,
    project_id: 1,
    version_num: 2,
    code: '<html>v2</html>',
    message: 'second',
    created_at: '2024-01-02T00:00:00Z',
  },
];

beforeEach(() => {
  vi.mocked(getProjects).mockReset();
  vi.mocked(getProjectVersions).mockReset();
  vi.mocked(deleteProject).mockReset();
  vi.mocked(duplicateProject).mockReset();
  vi.mocked(toast.success).mockReset();
  vi.mocked(toast.error).mockReset();
  vi.mocked(getProjects).mockResolvedValue({
    items: [projectA, projectB],
    total: 2,
    page: 1,
    page_size: 50,
  });
  vi.mocked(getProjectVersions).mockResolvedValue(versions);
  vi.mocked(deleteProject).mockResolvedValue(undefined);
  vi.mocked(duplicateProject).mockResolvedValue({ ...projectA, id: 99, name: 'Лендинг A (копия)' });
  vi.mocked(updateProject).mockImplementation(async (id, data) => ({ ...projectA, id, ...data }));
  useAppStore.setState({
    sessionId: 's1',
    sidebarOpen: true,
    projects: [projectA, projectB],
    currentProject: projectA,
    preset: null,
  });
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('ProjectSidebar', () => {
  it('renders the "Новый проект" button and heading', () => {
    render(<ProjectSidebar />);
    expect(screen.getByRole('heading', { name: 'Проекты' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Новый проект' })).toBeInTheDocument();
  });

  it('renders projects fetched from the API', async () => {
    render(<ProjectSidebar />);
    expect(await screen.findByText('Лендинг A')).toBeInTheDocument();
    expect(screen.getByText('Дашборд B')).toBeInTheDocument();
    expect(screen.getByText('Лендинг для стартапа')).toBeInTheDocument();
  });

  it('shows the empty state when there are no projects', async () => {
    vi.mocked(getProjects).mockResolvedValue({ items: [], total: 0, page: 1, page_size: 50 });
    render(<ProjectSidebar />);
    expect(await screen.findByText('Проектов пока нет')).toBeInTheDocument();
  });

  it('expands and collapses versions for a project', async () => {
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');

    const versionsButton = screen.getAllByRole('button', { name: 'Версии проекта' })[0];
    expect(versionsButton).toHaveAttribute('aria-expanded', 'false');

    await user.click(versionsButton);
    expect(await screen.findByText('Версия 2')).toBeInTheDocument();
    expect(screen.getByText('Версия 1')).toBeInTheDocument();
    expect(getProjectVersions).toHaveBeenCalledWith(1);
    expect(versionsButton).toHaveAttribute('aria-expanded', 'true');

    await user.click(versionsButton);
    expect(versionsButton).toHaveAttribute('aria-expanded', 'false');
    expect(screen.queryByText('Версия 2')).not.toBeInTheDocument();
  });

  it('shows "Версий пока нет" when a project has no versions', async () => {
    vi.mocked(getProjectVersions).mockResolvedValue([]);
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');
    await user.click(screen.getAllByRole('button', { name: 'Версии проекта' })[0]);
    expect(await screen.findByText('Версий пока нет')).toBeInTheDocument();
  });

  it('loads a project into the store on click', async () => {
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await user.click(await screen.findByText('Дашборд B'));
    const state = useAppStore.getState();
    expect(state.currentProject?.id).toBe(2);
    expect(state.currentCode).toBe('<html>B</html>');
    expect(state.prompt).toBe(projectB.prompt);
    expect(state.preset).toBe('brutalist');
    expect(state.sidebarOpen).toBe(false);
  });

  it('clears the style preset when starting a new project', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ preset: 'brutalist' });
    render(<ProjectSidebar />);

    await user.click(screen.getByRole('button', { name: 'Новый проект' }));

    expect(useAppStore.getState().preset).toBeNull();
  });

  it('normalizes null code/prompt to empty strings when loading a project', async () => {
    const nullProject: Project = {
      id: 3,
      name: 'Пустой проект',
      prompt: null,
      current_code: null,
      session_id: 's1',
      preset: null,
      created_at: '2024-01-03T00:00:00Z',
      updated_at: '2024-01-03T00:00:00Z',
    };
    vi.mocked(getProjects).mockResolvedValue({
      items: [projectA, nullProject],
      total: 2,
      page: 1,
      page_size: 50,
    });
    useAppStore.setState({ projects: [projectA, nullProject] });

    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await user.click(await screen.findByText('Пустой проект'));
    const state = useAppStore.getState();
    expect(state.currentProject?.id).toBe(3);
    expect(state.currentCode).toBe('');
    expect(state.prompt).toBe('');
  });

  it('normalizes null version code to empty string when loading a version', async () => {
    const nullVersion: ProjectVersion = {
      id: 13,
      project_id: 1,
      version_num: 3,
      code: null,
      message: 'empty',
      created_at: '2024-01-03T00:00:00Z',
    };
    vi.mocked(getProjectVersions).mockResolvedValue([nullVersion]);

    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');
    await user.click(screen.getAllByRole('button', { name: 'Версии проекта' })[0]);
    await user.click(await screen.findByText('Версия 3'));
    expect(useAppStore.getState().currentCode).toBe('');
  });

  it('starts a new project via the "Новый проект" button', async () => {
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await user.click(screen.getByRole('button', { name: 'Новый проект' }));
    const state = useAppStore.getState();
    expect(state.currentProject).toBeNull();
    expect(state.currentCode).toBe('');
    expect(state.prompt).toBe('');
    expect(state.sessionId).toBe('s1');
    expect(state.sidebarOpen).toBe(false);
  });

  it('deletes a project after confirmation', async () => {
    const user = userEvent.setup();
    vi.spyOn(window, 'confirm').mockReturnValue(true);
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');
    await user.click(screen.getAllByRole('button', { name: 'Удалить проект' })[0]);
    expect(deleteProject).toHaveBeenCalledWith(1);
    await waitFor(() => {
      expect(useAppStore.getState().projects.map((p) => p.id)).toEqual([2]);
    });
  });

  it('does not delete when confirmation is declined', async () => {
    const user = userEvent.setup();
    vi.spyOn(window, 'confirm').mockReturnValue(false);
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');
    await user.click(screen.getAllByRole('button', { name: 'Удалить проект' })[0]);
    expect(deleteProject).not.toHaveBeenCalled();
  });

  it('duplicates a project, refreshes the list and keeps the current project', async () => {
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');

    const callsBefore = vi.mocked(getProjects).mock.calls.length;
    await user.click(screen.getAllByRole('button', { name: 'Дублировать проект' })[0]);

    await waitFor(() => {
      expect(duplicateProject).toHaveBeenCalledWith(1, 'Лендинг A (копия)');
    });
    await waitFor(() => {
      expect(vi.mocked(getProjects).mock.calls.length).toBeGreaterThan(callsBefore);
    });
    expect(toast.success).toHaveBeenCalledWith('Проект продублирован');
    // The user stays where they were.
    expect(useAppStore.getState().currentProject?.id).toBe(1);
  });

  it('toasts an error when duplication fails', async () => {
    const user = userEvent.setup();
    vi.mocked(duplicateProject).mockRejectedValue(new Error('nope'));
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');

    await user.click(screen.getAllByRole('button', { name: 'Дублировать проект' })[0]);

    await waitFor(() => {
      expect(toast.error).toHaveBeenCalledWith('Не удалось продублировать проект');
    });
  });

  it('closes the sidebar via the close button', async () => {
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await user.click(screen.getByRole('button', { name: 'Закрыть панель проектов' }));
    expect(useAppStore.getState().sidebarOpen).toBe(false);
  });

  it('filters projects by the search query', async () => {
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');

    await user.type(screen.getByRole('textbox', { name: 'Поиск проектов' }), 'дашбор');

    await waitFor(() => {
      expect(getProjects).toHaveBeenLastCalledWith('s1', {
        search: 'дашбор',
        page: 1,
        pageSize: 50,
      });
    });
  });

  it('clears the search query and resets it', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ projectSearch: 'дашбор' });

    render(<ProjectSidebar />);

    const input = screen.getByRole('textbox', { name: 'Поиск проектов' });
    expect(input).toHaveValue('дашбор');

    await user.click(screen.getByRole('button', { name: 'Очистить поиск' }));

    await waitFor(() => {
      expect(useAppStore.getState().projectSearch).toBe('');
    });
    expect(getProjects).toHaveBeenLastCalledWith('s1', {
      search: undefined,
      page: 1,
      pageSize: 50,
    });
  });

  it('shows the no-results state when a search matches nothing', async () => {
    vi.mocked(getProjects).mockResolvedValue({ items: [], total: 0, page: 1, page_size: 50 });
    useAppStore.setState({ projectSearch: 'zqx' });

    render(<ProjectSidebar />);

    expect(await screen.findByText('Ничего не найдено')).toBeInTheDocument();
  });

  it('renders pagination controls and advances to the next page', async () => {
    const user = userEvent.setup();
    vi.mocked(getProjects).mockResolvedValue({
      items: [projectA],
      total: 60,
      page: 1,
      page_size: 50,
    });

    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');

    expect(screen.getByText('Стр. 1 из 2')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Следующая страница' }));

    await waitFor(() => {
      expect(getProjects).toHaveBeenLastCalledWith('s1', {
        search: undefined,
        page: 2,
        pageSize: 50,
      });
    });
    expect(useAppStore.getState().projectPage).toBe(2);
  });

  it('disables the previous-page button on the first page', async () => {
    vi.mocked(getProjects).mockResolvedValue({
      items: [projectA],
      total: 60,
      page: 1,
      page_size: 50,
    });

    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');

    const prev = screen.getByRole('button', { name: 'Предыдущая страница' });
    expect(prev).toBeDisabled();
  });

  it('exports a project zip and reports export failures', async () => {
    const createObjectURL = vi.fn(() => 'blob:zip');
    const revokeObjectURL = vi.fn();
    vi.stubGlobal('URL', { ...URL, createObjectURL, revokeObjectURL });
    const clickSpy = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
    vi.mocked(exportProjectZip).mockResolvedValue(new Blob(['zip']));
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');

    await user.click(screen.getAllByRole('button', { name: 'Экспортировать проект' })[0]);
    await waitFor(() => expect(exportProjectZip).toHaveBeenCalledWith(1));
    expect(toast.success).toHaveBeenCalledWith('Проект экспортирован');
    expect(createObjectURL).toHaveBeenCalled();
    expect(clickSpy).toHaveBeenCalled();
    expect(revokeObjectURL).toHaveBeenCalledWith('blob:zip');

    vi.mocked(exportProjectZip).mockRejectedValue(new Error('export failed'));
    await user.click(screen.getAllByRole('button', { name: 'Экспортировать проект' })[0]);
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('export failed'));
    clickSpy.mockRestore();
  });

  it('imports a project zip and reports import failures', async () => {
    vi.mocked(importProjectZip).mockResolvedValue({ ...projectA, id: 55, name: 'Imported' });
    const user = userEvent.setup();
    const { container } = render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    await user.upload(input, new File(['zip'], 'project.zip', { type: 'application/zip' }));
    await waitFor(() => expect(importProjectZip).toHaveBeenCalledWith(expect.any(File), 's1'));
    expect(toast.success).toHaveBeenCalledWith('Проект импортирован');
    expect(useAppStore.getState().sidebarOpen).toBe(false);

    vi.mocked(importProjectZip).mockRejectedValue(new Error('bad zip'));
    await user.upload(input, new File(['zip'], 'bad.zip', { type: 'application/zip' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('bad zip'));
  });

  it('toggles favorite and edits tags for the current project', async () => {
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');

    await user.click(screen.getAllByRole('button', { name: 'В избранное' })[0]);
    await waitFor(() => expect(updateProject).toHaveBeenCalledWith(1, { favorite: true }));
    expect(useAppStore.getState().currentProject?.favorite).toBe(true);

    await user.click(screen.getAllByRole('button', { name: 'Изменить теги' })[0]);
    const input = screen.getByLabelText('Теги через запятую');
    await user.type(input, 'saas, landing, ,');
    await user.keyboard('{Enter}');
    await waitFor(() =>
      expect(updateProject).toHaveBeenCalledWith(1, { tags: ['saas', 'landing'] }),
    );
    expect(useAppStore.getState().currentProject?.tags).toEqual(['saas', 'landing']);
  });

  it('cancels tag editing with Escape and shows no versions on load failure', async () => {
    vi.mocked(getProjectVersions).mockRejectedValue(new Error('offline'));
    const user = userEvent.setup();
    render(<ProjectSidebar />);
    await screen.findByText('Лендинг A');

    await user.click(screen.getAllByRole('button', { name: 'Изменить теги' })[0]);
    const input = screen.getByLabelText('Теги через запятую');
    await user.type(input, 'draft');
    await user.keyboard('{Escape}');
    expect(screen.queryByLabelText('Теги через запятую')).not.toBeInTheDocument();

    await user.click(screen.getAllByRole('button', { name: 'Версии проекта' })[0]);
    expect(await screen.findByText('Версий пока нет')).toBeInTheDocument();
  });
});