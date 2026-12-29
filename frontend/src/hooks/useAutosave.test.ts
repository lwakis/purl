import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useAutosave } from './useAutosave';
import { createProject, updatePage, updateProject } from '../services/api';
import { useAppStore } from '../store/appStore';
import type { Project } from '../types';
import toast from 'react-hot-toast';

vi.mock('../services/api', () => ({
  createProject: vi.fn(),
  updateProject: vi.fn(),
  createMessage: vi.fn(() => Promise.resolve({ id: 1 })),
  createPage: vi.fn(),
  updatePage: vi.fn(),
  getPages: vi.fn(() => Promise.resolve([])),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

const CODE = '<html><body>Hello</body></html>';
const PROMPT = 'Build a landing page';

const project: Project = {
  id: 7,
  name: 'P',
  prompt: 'old',
  current_code: 'old-code',
  session_id: 'sess-1',
  preset: null,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

const storeDefaults = {
  projects: [] as Project[],
  currentProject: null as Project | null,
  currentCode: '',
  sessionId: '',
  chatHistory: [] as Array<{ role: 'user' | 'assistant'; content: string }>,
  isGenerating: false,
  generationStatus: '',
  generationError: null,
  prompt: '',
  sidebarOpen: false,
  previewSize: 'desktop' as 'desktop' | 'tablet' | 'mobile',
  locale: 'ru' as 'ru' | 'en',
  preset: null as string | null,
  pages: [] as Array<{
    id: number;
    project_id: number;
    slug: string;
    title: string;
    html: string;
    order: number;
    is_home: boolean;
  }>,
  activePageSlug: null as string | null,
  dirtyPages: [] as string[],
  designSystem: null,
  brief: null,
  qaReport: null,
  sitePlan: null,
  lockedSections: [] as string[],
};

beforeEach(() => {
  vi.useFakeTimers();
  vi.mocked(createProject).mockReset();
  vi.mocked(updateProject).mockReset();
  vi.mocked(updatePage).mockReset();
  vi.mocked(toast.error).mockReset();
  useAppStore.setState(storeDefaults);
});

afterEach(() => {
  vi.useRealTimers();
});

describe('useAutosave', () => {
  it('creates a project after the debounce when none exists', async () => {
    const created: Project = { ...project, prompt: PROMPT, current_code: CODE };
    vi.mocked(createProject).mockResolvedValue(created);
    useAppStore.setState({ sessionId: 'sess-1', currentCode: CODE, prompt: PROMPT });

    const { result } = renderHook(() => useAutosave());
    expect(createProject).not.toHaveBeenCalled();

    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(createProject).toHaveBeenCalledTimes(1);
    expect(createProject).toHaveBeenCalledWith({
      name: 'Build a landing page',
      prompt: PROMPT,
      current_code: CODE,
      session_id: 'sess-1',
      preset: null,
    });
    expect(result.current.status).toBe('saved');
    expect(useAppStore.getState().currentProject).toEqual(created);
    expect(useAppStore.getState().projects).toEqual([created]);
  });

  it('truncates a long prompt for the project name', async () => {
    const longPrompt = 'A very long prompt '.repeat(6);
    vi.mocked(createProject).mockResolvedValue(project);
    useAppStore.setState({ sessionId: 'sess-1', currentCode: CODE, prompt: longPrompt });

    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(createProject).toHaveBeenCalledWith(
      expect.objectContaining({ name: longPrompt.trim().slice(0, 40) }),
    );
  });

  it('falls back to "Untitled" for a blank prompt', async () => {
    vi.mocked(createProject).mockResolvedValue(project);
    useAppStore.setState({ sessionId: 'sess-1', currentCode: CODE, prompt: '   ' });

    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(createProject).toHaveBeenCalledWith(expect.objectContaining({ name: 'Untitled' }));
  });

  it('updates the existing project when the code changed and skips repeats', async () => {
    const updated: Project = { ...project, prompt: PROMPT, current_code: CODE };
    vi.mocked(updateProject).mockResolvedValue(updated);
    useAppStore.setState({
      sessionId: 'sess-1',
      currentCode: CODE,
      prompt: PROMPT,
      currentProject: project,
      projects: [project],
    });

    const { result } = renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(updateProject).toHaveBeenCalledTimes(1);
    expect(updateProject).toHaveBeenCalledWith(7, {
      current_code: CODE,
      prompt: PROMPT,
      preset: null,
    });
    expect(result.current.status).toBe('saved');
    expect(useAppStore.getState().currentProject).toEqual(updated);
    expect(useAppStore.getState().projects).toEqual([updated]);

    // The save re-arms the debounce; when nothing changed it must not save again.
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });
    expect(updateProject).toHaveBeenCalledTimes(1);
  });

  it('persists a style change even when the code is unchanged', async () => {
    const updated: Project = {
      ...project,
      prompt: PROMPT,
      current_code: CODE,
      preset: 'brutalist',
    };
    vi.mocked(updateProject).mockResolvedValue(updated);
    useAppStore.setState({
      sessionId: 'sess-1',
      currentCode: CODE,
      prompt: PROMPT,
      currentProject: { ...project, prompt: PROMPT, current_code: CODE },
      projects: [project],
      preset: 'brutalist',
    });

    const { result } = renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(updateProject).toHaveBeenCalledWith(7, {
      current_code: CODE,
      prompt: PROMPT,
      preset: 'brutalist',
    });
    expect(result.current.status).toBe('saved');
  });

  it('does nothing for empty code, while generating, or without a session', async () => {
    useAppStore.setState({ sessionId: 'sess-1', currentCode: '', isGenerating: false });
    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });
    expect(createProject).not.toHaveBeenCalled();
    expect(updateProject).not.toHaveBeenCalled();

    useAppStore.setState({ currentCode: CODE, isGenerating: true });
    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });
    expect(createProject).not.toHaveBeenCalled();
    expect(updateProject).not.toHaveBeenCalled();

    useAppStore.setState({ currentCode: CODE, isGenerating: false, sessionId: '', currentProject: null });
    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });
    expect(createProject).not.toHaveBeenCalled();
    expect(updateProject).not.toHaveBeenCalled();
  });

  it('persists design system, QA report and site plan on create', async () => {
    const created: Project = { ...project, prompt: PROMPT, current_code: CODE };
    vi.mocked(createProject).mockResolvedValue(created);
    const designSystem = {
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
        spacing: ['4px'],
        radii: ['8px'],
        shadows: [],
        type_scale: {},
      },
      components: [],
      notes: '',
    };
    const qaReport = { score: 90, passed: true, issues: [] };
    const sitePlan = { brand: 'Brand', language: 'en', pages: [], nav: [] };
    useAppStore.setState({
      sessionId: 'sess-1',
      currentCode: CODE,
      prompt: PROMPT,
      designSystem,
      qaReport,
      sitePlan,
    });

    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(createProject).toHaveBeenCalledWith(
      expect.objectContaining({
        design_system: designSystem,
        qa_report: qaReport,
        site_plan: sitePlan,
      }),
    );
  });

  it('keeps the home page as project code when editing another page', async () => {
    const updated: Project = { ...project, prompt: PROMPT, current_code: '<html>home</html>' };
    vi.mocked(updateProject).mockResolvedValue(updated);
    vi.mocked(updatePage).mockResolvedValue({
      id: 2,
      project_id: 7,
      slug: 'about',
      title: 'About',
      html: '<html>about edited</html>',
      order: 1,
      is_home: false,
    });
    useAppStore.setState({
      sessionId: 'sess-1',
      currentCode: '<html>about edited</html>',
      prompt: PROMPT,
      currentProject: { ...project, prompt: PROMPT, current_code: '<html>home</html>' },
      projects: [project],
      pages: [
        {
          id: 1,
          project_id: 7,
          slug: 'home',
          title: 'Home',
          html: '<html>home</html>',
          order: 0,
          is_home: true,
        },
        {
          id: 2,
          project_id: 7,
          slug: 'about',
          title: 'About',
          html: '<html>about</html>',
          order: 1,
          is_home: false,
        },
      ],
      activePageSlug: 'about',
    });

    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(updateProject).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ current_code: '<html>home</html>' }),
    );
    expect(updatePage).toHaveBeenCalledWith(7, 2, { html: '<html>about edited</html>' });
  });

  it('persists a dirty non-home page when the local page already matches current code', async () => {
    const aboutEdited = '<html>about edited</html>';
    const updated: Project = { ...project, prompt: PROMPT, current_code: '<html>home</html>' };
    const updatedPage = {
      id: 2,
      project_id: 7,
      slug: 'about',
      title: 'About',
      html: aboutEdited,
      order: 1,
      is_home: false,
    };
    vi.mocked(updateProject).mockResolvedValue(updated);
    vi.mocked(updatePage).mockResolvedValue(updatedPage);
    useAppStore.setState({
      sessionId: 'sess-1',
      currentCode: aboutEdited,
      prompt: PROMPT,
      currentProject: { ...project, prompt: PROMPT, current_code: '<html>home</html>' },
      projects: [project],
      pages: [
        {
          id: 1,
          project_id: 7,
          slug: 'home',
          title: 'Home',
          html: '<html>home</html>',
          order: 0,
          is_home: true,
        },
        updatedPage,
      ],
      activePageSlug: 'about',
      dirtyPages: ['about'],
    });

    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(updateProject).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ current_code: '<html>home</html>' }),
    );
    expect(updatePage).toHaveBeenCalledWith(7, 2, { html: aboutEdited });
    expect(useAppStore.getState().dirtyPages).toEqual([]);
  });

  it('clears stale QA report, site plan and locked sections when they were reset', async () => {
    const updated: Project = {
      ...project,
      prompt: PROMPT,
      current_code: CODE,
      qa_report: null,
      site_plan: null,
      locked_sections: [],
    };
    vi.mocked(updateProject).mockResolvedValue(updated);
    useAppStore.setState({
      sessionId: 'sess-1',
      currentCode: CODE,
      prompt: PROMPT,
      currentProject: {
        ...project,
        prompt: PROMPT,
        current_code: CODE,
        qa_report: { score: 80, passed: true, issues: [] },
        site_plan: { brand: 'Old', language: 'en', pages: [], nav: [] },
        locked_sections: ['hero'],
      },
      projects: [project],
      qaReport: null,
      sitePlan: null,
      lockedSections: [],
    });

    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(updateProject).toHaveBeenCalledWith(7, {
      current_code: CODE,
      prompt: PROMPT,
      preset: null,
      qa_report: null,
      site_plan: null,
      locked_sections: [],
    });
  });

  it('persists locked sections on create and update', async () => {
    vi.mocked(createProject).mockResolvedValue({ ...project, current_code: CODE });
    useAppStore.setState({
      sessionId: 'sess-1',
      currentCode: CODE,
      prompt: PROMPT,
      lockedSections: ['hero'],
    });

    renderHook(() => useAutosave());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });

    expect(createProject).toHaveBeenCalledWith(
      expect.objectContaining({ locked_sections: ['hero'] }),
    );

    vi.mocked(updateProject).mockResolvedValue({
      ...project,
      prompt: PROMPT,
      current_code: CODE,
      locked_sections: ['hero', 'footer'],
    });
    useAppStore.setState({
      currentProject: { ...project, prompt: PROMPT, current_code: CODE, locked_sections: ['hero'] },
      projects: [project],
      lockedSections: ['hero', 'footer'],
    });
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1500);
    });
    expect(updateProject).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ locked_sections: ['hero', 'footer'] }),
    );
  });

  it('reports an error status and toast when the API call rejects', async () => {
    let rejectCreate!: (err: Error) => void;
    vi.mocked(createProject).mockImplementation(
      () => new Promise((_resolve, reject) => {
        rejectCreate = reject;
      }),
    );
    useAppStore.setState({ sessionId: 'sess-1', currentCode: CODE, prompt: PROMPT });

    const { result } = renderHook(() => useAutosave());

    await act(async () => {
      vi.advanceTimersByTime(1500);
    });
    expect(result.current.status).toBe('saving');

    await act(async () => {
      rejectCreate!(new Error('boom'));
    });
    expect(result.current.status).toBe('error');
    expect(toast.error).toHaveBeenCalledWith('boom');

    await act(async () => {
      await vi.advanceTimersByTimeAsync(4000);
    });
    expect(result.current.status).toBe('idle');
  });
});
