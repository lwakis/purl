import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from './App';
import { useAppStore } from './store/appStore';
import { createSessionId, loadSession, saveSession } from './services/session';

vi.mock('./services/session', () => ({
  createSessionId: vi.fn(),
  loadSession: vi.fn(),
  saveSession: vi.fn(),
  clearSession: vi.fn(),
}));

vi.mock('./services/api', () => ({
  createProject: vi.fn(),
  updateProject: vi.fn(),
  getProjects: vi.fn(),
  getProject: vi.fn(),
  getModels: vi.fn(),
  getPresets: vi.fn(),
  getProjectVersions: vi.fn(),
  deleteProject: vi.fn(),
  saveProjectVersion: vi.fn(),
  getInstanceInfo: vi.fn(),
  unlockInstance: vi.fn(),
  getMessages: vi.fn(() => Promise.resolve([])),
  getPages: vi.fn(() => Promise.resolve([])),
  exportProjectZip: vi.fn(),
  importProjectZip: vi.fn(),
}));

vi.mock('./services/sse', () => ({
  connectGenerateSSE: vi.fn(),
  connectIterateSSE: vi.fn(),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast, Toaster: () => null };
});

// CodePanel is lazy-loaded and pulls in react-syntax-highlighter; the App
// suite only cares about the top-level workspace/code-view switch.
vi.mock('./components/CodePanel', () => ({
  default: () => <div>CodePanel mock</div>,
}));

// The real gate owns input/pending/error states; the App suite only verifies
// that App mounts it and forwards submitted tokens.
vi.mock('./components/TokenGate', () => ({
  default: ({ onSubmit }: { onSubmit: (token: string) => Promise<void> }) => (
    <button onClick={() => void onSubmit('tok')}>TokenGate mock</button>
  ),
}));

import { getInstanceInfo, getPresets, getProjects, unlockInstance } from './services/api';
import { connectGenerateSSE } from './services/sse';
import { UNAUTHORIZED_EVENT } from './services/instanceAuth';

const presets = [
  {
    id: 'brutalist',
    name: { ru: 'Брутализм', en: 'Brutalist' },
    description: { ru: 'Крупные блоки и резкий контраст', en: 'Heavy blocks and sharp contrast' },
    swatch: ['#EDEAE2', '#1C1A17', '#D8492F'] as [string, string, string],
  },
];

beforeEach(() => {
  vi.mocked(createSessionId).mockReset();
  vi.mocked(loadSession).mockReset();
  vi.mocked(saveSession).mockReset();
  vi.mocked(connectGenerateSSE).mockReset();
  vi.mocked(connectGenerateSSE).mockResolvedValue(undefined);
  vi.mocked(getProjects).mockReset();
  vi.mocked(getProjects).mockResolvedValue({ items: [], total: 0, page: 1, page_size: 50 });
  vi.mocked(getPresets).mockReset();
  vi.mocked(getPresets).mockResolvedValue(presets);
  vi.mocked(getInstanceInfo).mockReset();
  vi.mocked(getInstanceInfo).mockResolvedValue({
    auth_required: false,
    authenticated: true,
    version: 'test',
  });
  vi.mocked(unlockInstance).mockReset();
  vi.mocked(unlockInstance).mockResolvedValue(undefined);
  // jsdom does not implement matchMedia; PromptInput's example rotation
  // guards on it.
  window.matchMedia = vi.fn().mockReturnValue({ matches: false });
  useAppStore.setState({
    currentCode: '',
    sessionId: '',
    workspaceView: 'preview',
    locale: 'ru',
    preset: null,
  });
});

describe('App', () => {
  it('renders the landing screen when there is no design', async () => {
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    render(<App />);
    expect(
      await screen.findByRole('heading', { name: 'Что вы хотите создать?' }),
    ).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Проекты' })).toBeInTheDocument();
    expect(screen.getByText('Purl')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Предпросмотр' })).not.toBeInTheDocument();
    expect(document.documentElement.lang).toBe('ru');
  });

  it('sends the style chosen on the landing with the generation request', async () => {
    const user = userEvent.setup();
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    render(<App />);

    await user.click(await screen.findByRole('radio', { name: 'Брутализм' }));
    await user.type(screen.getByRole('textbox', { name: 'Описание дизайна' }), 'Лендинг');
    await user.click(screen.getByRole('button', { name: 'Сгенерировать' }));

    await waitFor(() => {
      expect(connectGenerateSSE).toHaveBeenCalledWith(
        'Лендинг',
        expect.any(Object),
        expect.objectContaining({ preset: 'brutalist' }),
      );
    });
  });

  it('sends Auto as a null preset when no style is chosen', async () => {
    const user = userEvent.setup();
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    render(<App />);

    await user.type(
      await screen.findByRole('textbox', { name: 'Описание дизайна' }),
      'Лендинг',
    );
    await user.click(screen.getByRole('button', { name: 'Сгенерировать' }));

    await waitFor(() => {
      expect(connectGenerateSSE).toHaveBeenCalledWith(
        'Лендинг',
        expect.any(Object),
        expect.objectContaining({ preset: null }),
      );
    });
  });

  it('creates and persists a new session when none is stored', async () => {
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    render(<App />);
    await waitFor(() => {
      expect(useAppStore.getState().sessionId).toBe('fresh-sid');
    });
    expect(createSessionId).toHaveBeenCalledTimes(1);
    expect(saveSession).toHaveBeenCalledWith('fresh-sid');
  });

  it('restores the stored session instead of creating a new one', async () => {
    vi.mocked(loadSession).mockReturnValue('stored-sid');
    render(<App />);
    await waitFor(() => {
      expect(useAppStore.getState().sessionId).toBe('stored-sid');
    });
    expect(createSessionId).not.toHaveBeenCalled();
    expect(saveSession).not.toHaveBeenCalled();
  });

  it('renders the workspace when a design exists', async () => {
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    useAppStore.setState({ currentCode: '<html>design</html>', sessionId: 's1' });
    render(<App />);
    expect(await screen.findByRole('button', { name: 'Предпросмотр' })).toBeInTheDocument();
    expect(screen.getByRole('textbox', { name: 'Сообщение в чат' })).toBeInTheDocument();
    expect(screen.getByTestId('preview-iframe')).toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Что вы хотите создать?' }),
    ).not.toBeInTheDocument();
  });

  it('renders the code panel when workspaceView is code', async () => {
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    useAppStore.setState({
      currentCode: '<html>design</html>',
      sessionId: 's1',
      workspaceView: 'code',
    });
    render(<App />);
    expect(await screen.findByText('CodePanel mock')).toBeInTheDocument();
  });

  it('opens and closes the mobile chat overlay with Escape', async () => {
    const user = userEvent.setup();
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    useAppStore.setState({ currentCode: '<html>design</html>', sessionId: 's1' });
    const { container } = render(<App />);

    const trigger = await screen.findByRole('button', { name: 'Панель дизайнера' });
    await user.click(trigger);
    expect(screen.queryByRole('button', { name: 'Панель дизайнера' })).not.toBeInTheDocument();
    expect(container.querySelector('[class*="bg-surface-950/60"]')).not.toBeNull();

    fireEvent.keyDown(document, { key: 'Escape' });
    expect(screen.getByRole('button', { name: 'Панель дизайнера' })).toBeInTheDocument();
  });

  it('closes the mobile chat overlay when the backdrop is clicked', async () => {
    const user = userEvent.setup();
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    useAppStore.setState({ currentCode: '<html>design</html>', sessionId: 's1' });
    const { container } = render(<App />);

    await user.click(await screen.findByRole('button', { name: 'Панель дизайнера' }));
    const backdrop = container.querySelector('[class*="bg-surface-950/60"]');
    expect(backdrop).not.toBeNull();
    await user.click(backdrop as HTMLElement);
    expect(screen.getByRole('button', { name: 'Панель дизайнера' })).toBeInTheDocument();
  });

  it('syncs the html lang attribute with the store locale', () => {
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    useAppStore.setState({ locale: 'en' });
    render(<App />);
    expect(document.documentElement.lang).toBe('en');
  });

  it('renders the token gate instead of the landing screen when auth is required', async () => {
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    vi.mocked(getInstanceInfo).mockResolvedValue({
      auth_required: true,
      authenticated: false,
      version: 'test',
    });
    render(<App />);

    expect(
      await screen.findByRole('button', { name: 'TokenGate mock' }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Что вы хотите создать?' }),
    ).not.toBeInTheDocument();
  });

  it('unlocks the app and reloads when the gate submits a valid token', async () => {
    const user = userEvent.setup();
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    vi.mocked(getInstanceInfo).mockResolvedValue({
      auth_required: true,
      authenticated: false,
      version: 'test',
    });
    const reload = vi.fn();
    const originalLocation = window.location;
    Object.defineProperty(window, 'location', {
      value: { ...window.location, reload },
      configurable: true,
    });
    render(<App />);

    await user.click(await screen.findByRole('button', { name: 'TokenGate mock' }));

    await waitFor(() => {
      expect(unlockInstance).toHaveBeenCalledWith('tok');
    });
    await waitFor(() => {
      expect(reload).toHaveBeenCalledTimes(1);
    });

    Object.defineProperty(window, 'location', {
      value: originalLocation,
      configurable: true,
    });
  });

  it('falls back to the gate when an API call reports 401', async () => {
    vi.mocked(loadSession).mockReturnValue(null);
    vi.mocked(createSessionId).mockReturnValue('fresh-sid');
    render(<App />);

    // Wait for the boot check to settle into the normal UI first.
    await screen.findByRole('heading', { name: 'Что вы хотите создать?' });

    fireEvent(window, new Event(UNAUTHORIZED_EVENT));

    expect(await screen.findByRole('button', { name: 'TokenGate mock' })).toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Что вы хотите создать?' }),
    ).not.toBeInTheDocument();
  });
});