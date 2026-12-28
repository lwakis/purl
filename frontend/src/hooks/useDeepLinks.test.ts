import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { useDeepLinks } from './useDeepLinks';
import { getProject, getProjectVersions } from '../services/api';
import { loadProjectIntoStore } from '../services/projectLoader';
import { useAppStore } from '../store/appStore';
import type { Project, ProjectPage } from '../types';

vi.mock('../services/api', () => ({
  getProject: vi.fn(),
  getProjectVersions: vi.fn(),
}));

vi.mock('../services/projectLoader', () => ({
  loadProjectIntoStore: vi.fn(),
}));

const project: Project = {
  id: 7,
  name: 'Deep link project',
  prompt: 'p',
  current_code: '<html>home</html>',
  session_id: 'sess-1',
  preset: null,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

const page: ProjectPage = {
  id: 2,
  project_id: 7,
  slug: 'about',
  title: 'About',
  html: '<html>about</html>',
  order: 1,
  is_home: false,
};

beforeEach(() => {
  vi.mocked(getProject).mockReset();
  vi.mocked(getProjectVersions).mockReset();
  vi.mocked(loadProjectIntoStore).mockReset();
  window.history.replaceState(null, '', '/');
  useAppStore.setState({
    currentProject: null,
    activePageSlug: null,
    sessionId: '',
    pages: [],
    currentCode: '',
  });
});

afterEach(() => {
  vi.restoreAllMocks();
});

describe('useDeepLinks', () => {
  it('ignores URLs without a valid project id', async () => {
    window.history.replaceState(null, '', '/?project=not-a-number');
    renderHook(() => useDeepLinks());
    await Promise.resolve();
    expect(getProject).not.toHaveBeenCalled();
  });

  it('restores a project, version and page from the URL', async () => {
    window.history.replaceState(null, '', '/?project=7&page=about&version=3');
    vi.mocked(getProject).mockResolvedValue(project);
    vi.mocked(loadProjectIntoStore).mockImplementation(async () => {
      useAppStore.setState({ currentProject: project, pages: [page] });
    });
    vi.mocked(getProjectVersions).mockResolvedValue([
      {
        id: 3,
        project_id: 7,
        version_num: 2,
        code: '<html>v2</html>',
        message: 'v2',
        created_at: '2024-01-01T00:00:00Z',
      },
    ]);

    renderHook(() => useDeepLinks());

    await waitFor(() => {
      expect(useAppStore.getState().currentCode).toBe('<html>about</html>');
    });
    expect(getProject).toHaveBeenCalledWith(7);
    expect(loadProjectIntoStore).toHaveBeenCalledWith(project);
    expect(useAppStore.getState().activePageSlug).toBe('about');
  });

  it('leaves the landing screen untouched when restoring fails', async () => {
    window.history.replaceState(null, '', '/?project=7');
    vi.mocked(getProject).mockRejectedValue(new Error('not found'));

    renderHook(() => useDeepLinks());

    await waitFor(() => expect(getProject).toHaveBeenCalled());
    expect(loadProjectIntoStore).not.toHaveBeenCalled();
    expect(useAppStore.getState().currentProject).toBeNull();
  });

  it('syncs the active project and page into the URL', async () => {
    const replaceState = vi.spyOn(window.history, 'replaceState');
    useAppStore.setState({
      sessionId: 'sess-1',
      currentProject: project,
      activePageSlug: 'about',
    });

    renderHook(() => useDeepLinks());

    await waitFor(() => {
      expect(replaceState).toHaveBeenCalledWith(null, '', '/?project=7&page=about');
    });
  });

  it('removes project params when no project is active', async () => {
    window.history.replaceState(null, '', '/?project=7&page=about&version=3');
    const replaceState = vi.spyOn(window.history, 'replaceState');
    useAppStore.setState({ sessionId: 'sess-1', currentProject: null });

    renderHook(() => useDeepLinks());

    await waitFor(() => {
      expect(replaceState).toHaveBeenCalledWith(null, '', '/');
    });
  });
});
