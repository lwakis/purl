import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, act, waitFor } from '@testing-library/react';
import { useGeneration } from './useGeneration';
import { connectGenerateSSE, connectIterateSSE, connectSiteSSE } from '../services/sse';
import { saveProjectVersion, getUsage, createMessage, getPages, updateComment } from '../services/api';
import { createSessionId } from '../services/session';
import { useAppStore } from '../store/appStore';
import type { Attachment, SelectedElement, Project, ReviewComment } from '../types';

vi.mock('../services/sse', () => ({
  connectGenerateSSE: vi.fn(),
  connectIterateSSE: vi.fn(),
  connectSiteSSE: vi.fn(),
}));

vi.mock('../services/api', () => ({
  saveProjectVersion: vi.fn(),
  getUsage: vi.fn(),
  createMessage: vi.fn(() => Promise.resolve({ id: 1 })),
  getPages: vi.fn(() => Promise.resolve([])),
  updateComment: vi.fn(() => Promise.resolve({})),
}));

vi.mock('../services/session', () => ({
  createSessionId: vi.fn(() => 'sess-test'),
  saveSession: vi.fn(),
}));

const attachment: Attachment = {
  id: 'a1',
  name: 'logo.png',
  type: 'image/png',
  dataUrl: 'data:image/png;base64,AAA',
};

const element: SelectedElement = {
  tag: 'button',
  id: null,
  classes: ['btn', 'primary'],
  text: 'Go',
  selector: 'button.btn.primary',
};

beforeEach(() => {
  vi.mocked(connectGenerateSSE).mockReset();
  vi.mocked(connectIterateSSE).mockReset();
  vi.mocked(connectSiteSSE).mockReset();
  vi.mocked(connectSiteSSE).mockResolvedValue(undefined);
  vi.mocked(createMessage).mockClear();
  vi.mocked(updateComment).mockClear();
  vi.mocked(saveProjectVersion).mockReset();
  vi.mocked(getUsage).mockReset();
  vi.mocked(connectGenerateSSE).mockResolvedValue(undefined);
  vi.mocked(connectIterateSSE).mockResolvedValue(undefined);
  vi.mocked(saveProjectVersion).mockResolvedValue({
    id: 1,
    project_id: 7,
    version_num: 1,
    code: '<html>new</html>',
    message: 'Make it bigger',
    created_at: '2026-08-20T00:00:00Z',
  });
  vi.mocked(getUsage).mockResolvedValue(null);
  vi.mocked(createSessionId).mockClear();
  useAppStore.setState({
    selectedModel: 'openai:gpt-4o',
    preset: null,
    planOn: true,
    attachments: [attachment],
    selectedElement: element,
    tokenUsage: null,
  });
});

afterEach(() => {
  vi.useRealTimers();
});

describe('useGeneration', () => {
  it('generate forwards model, plan and images from the store', async () => {
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('Build a page');
    });

    expect(connectGenerateSSE).toHaveBeenCalledWith(
      'Build a page',
      expect.any(Object),
      {
        session_id: 'sess-test',
        model: 'openai:gpt-4o',
        plan: true,
        images: ['data:image/png;base64,AAA'],
        preset: null,
      },
    );
  });

  it('generate sends null model, false plan and empty images by default', async () => {
    useAppStore.setState({ selectedModel: null, planOn: false, attachments: [] });
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('Build a page');
    });

    expect(connectGenerateSSE).toHaveBeenCalledWith(
      'Build a page',
      expect.any(Object),
      { session_id: 'sess-test', model: null, plan: false, images: [], preset: null },
    );
  });

  it('iterate forwards model, plan, images and the selected element as JSON', async () => {
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.iterate('Make it bigger');
    });

    expect(connectIterateSSE).toHaveBeenCalledWith(
      'sess-test',
      'Make it bigger',
      '',
      expect.any(Array),
      expect.any(Object),
      {
        model: 'openai:gpt-4o',
        plan: true,
        images: ['data:image/png;base64,AAA'],
        selected_element: JSON.stringify({
          tag: 'button',
          id: null,
          classes: ['btn', 'primary'],
          text: 'Go',
          selector: 'button.btn.primary',
        }),
        preset: null,
      },
    );
  });

  it('generate forwards the selected style preset', async () => {
    useAppStore.setState({ preset: 'brutalist' });
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('Build a page');
    });

    expect(connectGenerateSSE).toHaveBeenCalledWith(
      'Build a page',
      expect.any(Object),
      expect.objectContaining({ preset: 'brutalist' }),
    );
  });

  it('iterate forwards the selected style preset', async () => {
    useAppStore.setState({ preset: 'brutalist' });
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.iterate('Make it bigger');
    });

    expect(connectIterateSSE).toHaveBeenCalledWith(
      'sess-test',
      'Make it bigger',
      '',
      expect.any(Array),
      expect.any(Object),
      expect.objectContaining({ preset: 'brutalist' }),
    );
  });

  it('clears the selected element after iterate completes', async () => {
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.iterate('Make it bigger');
    });

    const options = vi.mocked(connectIterateSSE).mock.calls[0][4];
    await act(async () => {
      options.onComplete('<html>new</html>');
    });

    expect(useAppStore.getState().selectedElement).toBeNull();
  });

  it('sends null selected_element when nothing is selected', async () => {
    useAppStore.setState({ selectedElement: null });
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.iterate('Make it bigger');
    });

    expect(connectIterateSSE).toHaveBeenCalledWith(
      'sess-test',
      'Make it bigger',
      '',
      expect.any(Array),
      expect.any(Object),
      expect.objectContaining({ selected_element: null }),
    );
  });

  it('generate drives status through analysis/design/code events and flushes code', async () => {
    vi.useFakeTimers();
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('Build a page');
    });

    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];

    act(() => {
      options.onEvent({ type: 'analysis', content: '' });
    });
    expect(useAppStore.getState().generationStatus).toBe('status.analysis');

    act(() => {
      options.onEvent({ type: 'design', content: '' });
    });
    expect(useAppStore.getState().generationStatus).toBe('status.design');

    act(() => {
      options.onEvent({ type: 'code', content: '<div>' });
      options.onEvent({ type: 'code', content: '</div>' });
    });
    expect(useAppStore.getState().generationStatus).toBe('status.code');
    expect(useAppStore.getState().currentCode).toBe('');

    act(() => {
      vi.advanceTimersByTime(300);
    });
    expect(useAppStore.getState().currentCode).toBe('<div></div>');
  });

  it('generate finalize publishes the final html and marks done', async () => {
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('Build a page');
    });

    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];
    act(() => {
      options.onComplete('<html>final</html>');
    });

    expect(useAppStore.getState().currentCode).toBe('<html>final</html>');
    expect(useAppStore.getState().isGenerating).toBe(false);
    expect(useAppStore.getState().generationStatus).toBe('status.done');
    expect(getUsage).toHaveBeenCalledWith('sess-test');
  });

  it('generate stores token usage returned by the backend on completion', async () => {
    vi.mocked(getUsage).mockResolvedValue({ input: 10, output: 5, total: 15 });
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('Build a page');
    });

    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];
    await act(async () => {
      options.onComplete('<html>final</html>');
    });

    expect(useAppStore.getState().tokenUsage).toEqual({ input: 10, output: 5, total: 15 });
  });

  it('generate reports errors through the store', async () => {
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('Build a page');
    });

    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];
    act(() => {
      options.onError(new Error('boom'));
    });

    expect(useAppStore.getState().generationError).toBe('boom');
    expect(useAppStore.getState().isGenerating).toBe(false);
    expect(useAppStore.getState().generationStatus).toBe('');
  });

  it('iterate drives status through analysis/design/code events', async () => {
    vi.useFakeTimers();
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.iterate('Make it bigger');
    });

    const options = vi.mocked(connectIterateSSE).mock.calls[0][4];

    act(() => {
      options.onEvent({ type: 'analysis', content: '' });
    });
    expect(useAppStore.getState().generationStatus).toBe('status.analysisEdits');

    act(() => {
      options.onEvent({ type: 'design', content: '' });
    });
    expect(useAppStore.getState().generationStatus).toBe('status.designEdits');

    act(() => {
      options.onEvent({ type: 'code', content: '<main>' });
    });
    expect(useAppStore.getState().generationStatus).toBe('status.code');

    act(() => {
      vi.advanceTimersByTime(300);
    });
    expect(useAppStore.getState().currentCode).toBe('<main>');
  });

  it('iterate reports errors and adds an assistant message', async () => {
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.iterate('Make it bigger');
    });

    const options = vi.mocked(connectIterateSSE).mock.calls[0][4];
    act(() => {
      options.onError(new Error('boom'));
    });

    expect(useAppStore.getState().generationError).toBe('boom');
    expect(useAppStore.getState().isGenerating).toBe(false);
    expect(useAppStore.getState().generationStatus).toBe('');
    const history = useAppStore.getState().chatHistory;
    expect(history[history.length - 1]).toEqual({
      role: 'assistant',
      content: expect.stringContaining('boom'),
    });
  });

  it('iterate saves a project version when a project exists', async () => {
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
    useAppStore.setState({ currentProject: project });
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.iterate('Make it bigger');
    });

    const options = vi.mocked(connectIterateSSE).mock.calls[0][4];
    await act(async () => {
      options.onComplete('<html>new</html>');
    });

    expect(saveProjectVersion).toHaveBeenCalledWith(7, '<html>new</html>', 'Make it bigger');
    expect(useAppStore.getState().isGenerating).toBe(false);
    expect(useAppStore.getState().generationStatus).toBe('');
    const history = useAppStore.getState().chatHistory;
    expect(history[history.length - 1]).toEqual({
      role: 'assistant',
      content: expect.any(String),
    });
  });

  it('iterate reuses an existing session id', async () => {
    useAppStore.setState({ sessionId: 'sess-existing' });
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.iterate('Make it bigger');
    });

    expect(connectIterateSSE).toHaveBeenCalledWith(
      'sess-existing',
      'Make it bigger',
      '',
      expect.any(Array),
      expect.any(Object),
      expect.any(Object),
    );
    expect(createSessionId).not.toHaveBeenCalled();
  });

  it('cancel aborts the active stream and disposes the publisher', async () => {
    vi.useFakeTimers();
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('Build a page');
    });

    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];
    act(() => {
      options.onEvent({ type: 'code', content: '<div>' });
    });

    act(() => {
      result.current.cancel();
    });

    expect(useAppStore.getState().isGenerating).toBe(false);
    expect(useAppStore.getState().generationStatus).toBe('');

    act(() => {
      vi.advanceTimersByTime(300);
    });
    expect(useAppStore.getState().currentCode).toBe('');
  });

  it('cancel is a no-op when nothing is running', () => {
    const { result } = renderHook(() => useGeneration());

    act(() => {
      result.current.cancel();
    });

    expect(useAppStore.getState().isGenerating).toBe(false);
    expect(useAppStore.getState().generationStatus).toBe('');
  });

  it('generate ignores SSE events after cancel', async () => {
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('Build a page');
    });

    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];
    act(() => {
      result.current.cancel();
    });

    act(() => {
      options.onEvent({ type: 'design', content: '' });
      options.onError(new Error('late'));
      options.onComplete('<html>late</html>');
    });

    expect(useAppStore.getState().generationStatus).toBe('');
    expect(useAppStore.getState().generationError).toBeNull();
    expect(useAppStore.getState().isGenerating).toBe(false);
  });

  it('passes an abort signal and ignores stale events after a new run starts', async () => {
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generate('first');
    });
    const firstOptions = vi.mocked(connectGenerateSSE).mock.calls[0][1];
    expect(firstOptions.signal).toBeInstanceOf(AbortSignal);

    act(() => {
      result.current.cancel();
    });
    expect(firstOptions.signal?.aborted).toBe(true);

    await act(async () => {
      await result.current.generate('second');
    });
    const secondOptions = vi.mocked(connectGenerateSSE).mock.calls[1][1];

    act(() => {
      firstOptions.onEvent({ type: 'design', content: '' });
      firstOptions.onComplete('<html>stale</html>');
      secondOptions.onComplete('<html>fresh</html>');
    });

    expect(useAppStore.getState().currentCode).toBe('<html>fresh</html>');
    expect(useAppStore.getState().generationError).toBeNull();
  });

  it('iterate ignores SSE events after cancel', async () => {
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.iterate('Make it bigger');
    });

    const options = vi.mocked(connectIterateSSE).mock.calls[0][4];
    act(() => {
      result.current.cancel();
    });

    act(() => {
      options.onEvent({ type: 'design', content: '' });
      options.onError(new Error('late'));
      options.onComplete('<html>late</html>');
    });

    expect(useAppStore.getState().generationStatus).toBe('');
    expect(useAppStore.getState().generationError).toBeNull();
    expect(useAppStore.getState().isGenerating).toBe(false);
    expect(useAppStore.getState().selectedElement).not.toBeNull();
  });

  it('handles structured SSE events and ignores invalid payloads', async () => {
    const { result } = renderHook(() => useGeneration());
    await act(async () => {
      await result.current.generate('Build a page');
    });
    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];

    act(() => {
      options.onEvent({ type: 'plan', content: '## Plan' });
      options.onEvent({
        type: 'spec',
        content: JSON.stringify({
          page_type: 'landing',
          title: 'T',
          language: 'en',
          brand: 'B',
          audience: '',
          goal: '',
          layout: '',
          sections: [],
          interactions: [],
          imagery: '',
        }),
      });
      options.onEvent({ type: 'design_system', content: JSON.stringify({ name: 'DS' }) });
      options.onEvent({
        type: 'qa',
        content: JSON.stringify({ score: 90, passed: true, issues: [] }),
      });
      options.onEvent({ type: 'repair', content: '' });
      options.onEvent({
        type: 'site_plan',
        content: JSON.stringify({ brand: 'B', language: 'en', page_type: 'landing', pages: [], nav: [] }),
      });
      options.onEvent({
        type: 'page_start',
        content: JSON.stringify({ slug: 'home', title: 'Home', index: 0, total: 2 }),
      });
      options.onEvent({
        type: 'page_complete',
        content: JSON.stringify({
          slug: 'home',
          title: 'Home',
          html: '<html>home</html>',
          index: 0,
          total: 2,
        }),
      });
      options.onEvent({ type: 'section', content: '' });
      options.onEvent({ type: 'spec', content: 'not json' });
    });

    const state = useAppStore.getState();
    expect(state.generationPlan).toBe('## Plan');
    expect(state.generationSpec?.title).toBe('T');
    expect(state.designSystem?.name).toBe('DS');
    expect(state.qaReport?.score).toBe(90);
    expect(state.generationStatus).toBe('status.generatingPage');
    expect(state.sitePlan?.brand).toBe('B');
    expect(state.generationPage?.slug).toBe('home');
    expect(state.pages).toHaveLength(1);
    expect(state.pages[0].html).toBe('<html>home</html>');
  });

  it('handles site_complete and refreshes saved pages', async () => {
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
    useAppStore.setState({ currentProject: project });
    vi.mocked(getPages).mockResolvedValue([
      {
        id: 1,
        project_id: 7,
        slug: 'home',
        title: 'Home',
        html: '<html>saved</html>',
        order: 0,
        is_home: true,
      },
    ]);
    const { result } = renderHook(() => useGeneration());
    await act(async () => {
      await result.current.generate('Build a page');
    });
    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];

    await act(async () => {
      options.onEvent({
        type: 'site_complete',
        content: JSON.stringify({
          site_plan: { brand: 'B', language: 'en', page_type: 'landing', pages: [], nav: [] },
          design_system: { name: 'DS' },
          pages: [{ slug: 'home', title: 'Home', html: '<html>home</html>' }],
        }),
      });
    });

    await waitFor(() => expect(useAppStore.getState().pages[0].html).toBe('<html>saved</html>'));
    expect(useAppStore.getState().activePageSlug).toBe('home');
  });

  it('generateSite forwards extras and handles events and completion', async () => {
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
    const designSystem = { name: 'DS' } as never;
    const brief = { audience: 'Founders' };
    useAppStore.setState({
      currentProject: project,
      designSystem,
      brief,
      preset: 'swiss',
      selectedModel: 'openai:gpt-4o',
    });
    const { result } = renderHook(() => useGeneration());

    await act(async () => {
      await result.current.generateSite('Build a site');
    });

    expect(connectSiteSSE).toHaveBeenCalledWith(
      'Build a site',
      expect.any(Object),
      expect.objectContaining({
        session_id: 'sess-test',
        model: 'openai:gpt-4o',
        preset: 'swiss',
        auto_qa: true,
        project_id: 7,
        design_system: designSystem,
        brief,
      }),
    );
    const options = vi.mocked(connectSiteSSE).mock.calls[0][1];
    act(() => {
      options.onEvent({ type: 'analysis', content: '' });
    });
    expect(useAppStore.getState().generationStatus).toBe('status.analysis');

    await act(async () => {
      options.onComplete('<html>site</html>');
    });
    expect(useAppStore.getState().currentCode).toBe('<html>site</html>');
    expect(useAppStore.getState().generationStatus).toBe('status.done');
    const history = useAppStore.getState().chatHistory;
    expect(history[history.length - 1]?.content).toContain('Сайт');
  });

  it('generateSite reports errors and ignores events after cancel', async () => {
    const { result } = renderHook(() => useGeneration());
    await act(async () => {
      await result.current.generateSite('Build a site');
    });
    const options = vi.mocked(connectSiteSSE).mock.calls[0][1];

    act(() => {
      options.onError(new Error('site boom'));
    });
    expect(useAppStore.getState().generationError).toBe('site boom');
    expect(useAppStore.getState().isGenerating).toBe(false);

    await act(async () => {
      await result.current.generateSite('Build another site');
    });
    const second = vi.mocked(connectSiteSSE).mock.calls[1][1];
    act(() => {
      result.current.cancel();
    });
    act(() => {
      second.onEvent({ type: 'design', content: '' });
      second.onError(new Error('late'));
      second.onComplete('<html>late</html>');
    });
    expect(useAppStore.getState().generationError).toBeNull();
    expect(useAppStore.getState().isGenerating).toBe(false);
  });

  it('iterate resolves pending review comments on completion', async () => {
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
    const comment = (id: number, status: 'open' | 'resolved'): ReviewComment => ({
      id,
      project_id: 7,
      page_slug: 'home',
      x: 10,
      y: 20,
      selector: 'h1',
      text: 'Note',
      author: 'Designer',
      status,
      severity: 'medium',
      category: 'copy',
    });
    useAppStore.setState({
      currentProject: project,
      pendingReviewCommentIds: [5, 6],
      reviewComments: [comment(5, 'open'), comment(6, 'open'), comment(7, 'open')],
    });
    const { result } = renderHook(() => useGeneration());
    await act(async () => {
      await result.current.iterate('Fix comments');
    });
    const options = vi.mocked(connectIterateSSE).mock.calls[0][4];

    await act(async () => {
      options.onComplete('<html>new</html>');
    });

    expect(updateComment).toHaveBeenCalledWith(7, 5, { status: 'resolved' });
    expect(updateComment).toHaveBeenCalledWith(7, 6, { status: 'resolved' });
    expect(useAppStore.getState().reviewComments.map((item) => item.status)).toEqual([
      'resolved',
      'resolved',
      'open',
    ]);
    expect(useAppStore.getState().pendingReviewCommentIds).toEqual([]);
  });

  it('ignores usage refresh failures on completion', async () => {
    vi.mocked(getUsage).mockRejectedValue(new Error('offline'));
    const { result } = renderHook(() => useGeneration());
    await act(async () => {
      await result.current.generate('Build a page');
    });
    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];

    await act(async () => {
      options.onComplete('<html>done</html>');
    });
    expect(useAppStore.getState().currentCode).toBe('<html>done</html>');
    expect(useAppStore.getState().generationStatus).toBe('status.done');
  });

  it('persists messages to the project or the pending queue', async () => {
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
    useAppStore.setState({ currentProject: project, pendingMessages: [] });
    const { result } = renderHook(() => useGeneration());
    await act(async () => {
      await result.current.generate('Build a page');
    });
    expect(createMessage).toHaveBeenCalledWith(7, 'user', 'Build a page');
    const options = vi.mocked(connectGenerateSSE).mock.calls[0][1];
    await act(async () => {
      options.onComplete('<html>done</html>');
    });
    expect(createMessage).toHaveBeenCalledWith(7, 'assistant', expect.any(String));

    act(() => {
      useAppStore.setState({ currentProject: null, pendingMessages: [] });
    });
    await act(async () => {
      await result.current.generate('Unsaved page');
    });
    expect(useAppStore.getState().pendingMessages[0]).toEqual({
      role: 'user',
      content: 'Unsaved page',
    });
  });
});
