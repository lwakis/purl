import { describe, it, expect, vi, beforeEach } from 'vitest';
import { act, render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ChatPanel from './ChatPanel';
import { useAppStore } from '../store/appStore';
import type { ChatMessage, Project, ProjectVersion, ProviderInfo, ProviderTestResult } from '../types';

vi.mock('../services/sse', () => ({
  connectGenerateSSE: vi.fn(),
  connectIterateSSE: vi.fn(),
}));

vi.mock('../services/api', () => ({
  getModels: vi.fn(),
  getProjectVersions: vi.fn(),
  getProjects: vi.fn(),
  branchFromVersion: vi.fn(),
  testProvider: vi.fn(),
  getPresets: vi.fn(),
  getMessages: vi.fn(() => Promise.resolve([])),
  getPages: vi.fn(() => Promise.resolve([])),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

import { connectIterateSSE } from '../services/sse';
import {
  branchFromVersion,
  getModels,
  getPresets,
  getProjectVersions,
  getProjects,
  testProvider,
} from '../services/api';
import toast from 'react-hot-toast';

const project: Project = {
  id: 1,
  name: 'Лендинг',
  prompt: 'Лендинг для стартапа',
  current_code: '<html>current</html>',
  session_id: 's1',
  preset: null,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

const versions: ProjectVersion[] = [
  {
    id: 11,
    project_id: 1,
    version_num: 1,
    code: '<html>\n<p>v1</p>\n</html>',
    message: 'first',
    created_at: '2024-01-01T00:00:00Z',
  },
  {
    id: 12,
    project_id: 1,
    version_num: 2,
    code: '<html>\n<p>v2</p>\n</html>',
    message: 'second',
    created_at: '2024-01-02T00:00:00Z',
  },
];

const providers: ProviderInfo[] = [
  {
    id: 'openai',
    name: 'OpenAI',
    ready: true,
    models: [{ id: 'gpt-4o', label: 'GPT-4o' }],
  },
];

const presets = [
  {
    id: 'brutalist',
    name: { ru: 'Брутализм', en: 'Brutalist' },
    description: { ru: 'Крупные блоки и резкий контраст', en: 'Heavy blocks and sharp contrast' },
    swatch: ['#EDEAE2', '#1C1A17', '#D8492F'] as [string, string, string],
  },
];

beforeEach(() => {
  vi.mocked(connectIterateSSE).mockReset();
  vi.mocked(connectIterateSSE).mockResolvedValue(undefined);
  vi.mocked(getProjectVersions).mockReset();
  vi.mocked(getProjectVersions).mockResolvedValue([]);
  vi.mocked(getProjects).mockReset();
  vi.mocked(getProjects).mockResolvedValue({ items: [], total: 0, page: 1, page_size: 50 });
  vi.mocked(branchFromVersion).mockReset();
  vi.mocked(getModels).mockReset();
  vi.mocked(getModels).mockResolvedValue(providers);
  vi.mocked(getPresets).mockReset();
  vi.mocked(getPresets).mockResolvedValue(presets);
  vi.mocked(testProvider).mockReset();
  vi.mocked(toast).mockReset();
  vi.mocked(toast.success).mockReset();
  vi.mocked(toast.error).mockReset();
  useAppStore.setState({
    currentCode: '<html>design</html>',
    sessionId: 's1',
    chatHistory: [],
    isGenerating: false,
    preset: null,
  });
});

describe('ChatPanel', () => {
  it('prompts to create a design first when there is no code', () => {
    useAppStore.setState({ currentCode: '' });
    render(<ChatPanel />);
    expect(screen.getByText('Сначала создайте дизайн, затем обсуждайте правки')).toBeInTheDocument();
  });

  it('disables the send button but keeps the input enabled without code', () => {
    useAppStore.setState({ currentCode: '' });
    render(<ChatPanel />);
    expect(screen.getByRole('textbox', { name: 'Сообщение в чат' })).toBeEnabled();
    expect(screen.getByRole('button', { name: 'Отправить' })).toBeDisabled();
  });

  it('sends a message and calls iterate with it', async () => {
    const user = userEvent.setup();
    render(<ChatPanel />);
    await user.type(screen.getByRole('textbox', { name: 'Сообщение в чат' }), 'Сделай кнопки больше');
    await user.click(screen.getByRole('button', { name: 'Отправить' }));

    await waitFor(() => {
      expect(connectIterateSSE).toHaveBeenCalledWith(
        's1',
        'Сделай кнопки больше',
        '<html>design</html>',
        expect.any(Array),
        expect.any(Object),
        expect.objectContaining({ preset: null }),
      );
    });
    expect(screen.getByText('Сделай кнопки больше')).toBeInTheDocument();
    expect(useAppStore.getState().chatHistory[0].content).toBe('Сделай кнопки больше');
  });

  it('sends the selected style with subsequent iterations', async () => {
    const user = userEvent.setup();
    render(<ChatPanel />);

    await user.click(await screen.findByRole('button', { name: 'Стиль: Авто' }));
    await user.click(await screen.findByRole('option', { name: 'Брутализм' }));
    await user.type(screen.getByRole('textbox', { name: 'Сообщение в чат' }), 'Сделай крупнее');
    await user.click(screen.getByRole('button', { name: 'Отправить' }));

    await waitFor(() => {
      expect(connectIterateSSE).toHaveBeenCalledWith(
        's1',
        'Сделай крупнее',
        '<html>design</html>',
        expect.any(Array),
        expect.any(Object),
        expect.objectContaining({ preset: 'brutalist' }),
      );
    });
  });

  it('renders existing chat history', () => {
    const history: ChatMessage[] = [
      { role: 'user', content: 'Сделай тёмнее' },
      { role: 'assistant', content: 'Готово!' },
    ];
    useAppStore.setState({ chatHistory: history });
    render(<ChatPanel />);
    expect(screen.getByText('Сделай тёмнее')).toBeInTheDocument();
    expect(screen.getByText('Готово!')).toBeInTheDocument();
    expect(screen.getByText('1 итерация')).toBeInTheDocument();
  });

  it('hides the input when hideInput is set', () => {
    render(<ChatPanel hideInput />);
    expect(screen.queryByRole('textbox', { name: 'Сообщение в чат' })).not.toBeInTheDocument();
  });

  it('opens the compare modal with the clicked version preselected', async () => {
    useAppStore.setState({ currentProject: project, currentCode: '<html>\ncurrent\n</html>' });
    vi.mocked(getProjectVersions).mockResolvedValue(versions);
    const user = userEvent.setup();
    render(<ChatPanel />);

    const compareButtons = await screen.findAllByRole('button', { name: 'Сравнить' });
    await user.click(compareButtons[0]);

    expect(await screen.findByRole('dialog', { name: 'Сравнение версий' })).toBeInTheDocument();
    expect(screen.getByLabelText('Версия A')).toHaveValue('11');
    expect(screen.getByLabelText('Версия B')).toHaveValue('current');
  });

  it('closes the compare modal with Escape', async () => {
    useAppStore.setState({ currentProject: project, currentCode: '<html>\ncurrent\n</html>' });
    vi.mocked(getProjectVersions).mockResolvedValue(versions);
    const user = userEvent.setup();
    render(<ChatPanel />);

    const compareButtons = await screen.findAllByRole('button', { name: 'Сравнить' });
    await user.click(compareButtons[0]);
    expect(await screen.findByRole('dialog', { name: 'Сравнение версий' })).toBeInTheDocument();

    fireEvent.keyDown(document, { key: 'Escape' });
    await waitFor(() => {
      expect(screen.queryByRole('dialog', { name: 'Сравнение версий' })).not.toBeInTheDocument();
    });
  });

  it('hides the compare entry when there are no usable versions', async () => {
    useAppStore.setState({ currentProject: project });
    vi.mocked(getProjectVersions).mockResolvedValue([{ ...versions[0], code: null }]);
    render(<ChatPanel />);

    await waitFor(() => expect(getProjectVersions).toHaveBeenCalledWith(1));
    await waitFor(() => {
      expect(screen.queryByText('Снимки')).not.toBeInTheDocument();
    });
    expect(screen.queryByRole('button', { name: 'Сравнить' })).not.toBeInTheDocument();
  });

  it('refreshes the versions list when a version is saved elsewhere', async () => {
    const manual: ProjectVersion = {
      id: 13,
      project_id: 1,
      version_num: 3,
      code: '<html>\n<p>v3</p>\n</html>',
      message: 'manual',
      created_at: '2024-01-03T00:00:00Z',
    };
    useAppStore.setState({ currentProject: project, currentCode: '<html>\ncurrent\n</html>' });
    vi.mocked(getProjectVersions)
      .mockResolvedValueOnce(versions)
      .mockResolvedValueOnce([manual, ...versions]);
    render(<ChatPanel />);

    expect(await screen.findAllByRole('button', { name: 'Сравнить' })).toHaveLength(2);
    await act(async () => {
      window.dispatchEvent(new Event('purl:version-saved'));
    });
    await waitFor(() => {
      expect(getProjectVersions).toHaveBeenCalledTimes(2);
    });
    expect(await screen.findAllByRole('button', { name: 'Сравнить' })).toHaveLength(3);
  });

  it('shows diff stats against the next-older snapshot', async () => {
    useAppStore.setState({ currentProject: project, currentCode: '<html>\ncurrent\n</html>' });
    vi.mocked(getProjectVersions).mockResolvedValue(versions);
    render(<ChatPanel />);

    // v2 (newest) differs from v1 by one replaced line.
    expect(await screen.findByText('+1 / −1')).toBeInTheDocument();
  });

  it('restores a snapshot from the compare modal and closes it', async () => {
    useAppStore.setState({ currentProject: project, currentCode: '<html>\ncurrent\n</html>' });
    vi.mocked(getProjectVersions).mockResolvedValue(versions);
    const user = userEvent.setup();
    render(<ChatPanel />);

    const compareButtons = await screen.findAllByRole('button', { name: 'Сравнить' });
    await user.click(compareButtons[0]);
    await user.click(await screen.findByRole('button', { name: 'Восстановить' }));

    expect(useAppStore.getState().currentCode).toBe(versions[0].code);
    expect(toast.success).toHaveBeenCalledWith('Снимок загружен');
    await waitFor(() => {
      expect(screen.queryByRole('dialog', { name: 'Сравнение версий' })).not.toBeInTheDocument();
    });
  });

  it('branches from a snapshot, activates the new project and closes the modal', async () => {
    const branch: Project = { ...project, id: 42, name: 'Лендинг — v1', preset: 'brutalist' };
    vi.mocked(branchFromVersion).mockResolvedValue(branch);
    useAppStore.setState({ currentProject: project, currentCode: '<html>\ncurrent\n</html>' });
    vi.mocked(getProjectVersions).mockResolvedValue(versions);
    const user = userEvent.setup();
    render(<ChatPanel />);

    const compareButtons = await screen.findAllByRole('button', { name: 'Сравнить' });
    await user.click(compareButtons[0]);
    await user.click(await screen.findByRole('button', { name: 'Создать ветку от этой версии' }));

    await waitFor(() => {
      expect(branchFromVersion).toHaveBeenCalledWith(1, 11, 'Лендинг — v1');
    });
    expect(useAppStore.getState().currentProject?.id).toBe(42);
    expect(useAppStore.getState().currentCode).toBe(branch.current_code);
    expect(useAppStore.getState().preset).toBe('brutalist');
    expect(toast.success).toHaveBeenCalledWith('Ветка создана');
    await waitFor(() => {
      expect(screen.queryByRole('dialog', { name: 'Сравнение версий' })).not.toBeInTheDocument();
    });
  });

  it('keeps the modal open and toasts when branching fails', async () => {
    vi.mocked(branchFromVersion).mockRejectedValue(new Error('nope'));
    useAppStore.setState({ currentProject: project, currentCode: '<html>\ncurrent\n</html>' });
    vi.mocked(getProjectVersions).mockResolvedValue(versions);
    const user = userEvent.setup();
    render(<ChatPanel />);

    const compareButtons = await screen.findAllByRole('button', { name: 'Сравнить' });
    await user.click(compareButtons[0]);
    await user.click(await screen.findByRole('button', { name: 'Создать ветку от этой версии' }));

    await waitFor(() => {
      expect(toast.error).toHaveBeenCalledWith('Не удалось создать ветку');
    });
    expect(screen.getByRole('dialog', { name: 'Сравнение версий' })).toBeInTheDocument();
  });

  it('tests the auto provider (null) from the model popover', async () => {
    vi.mocked(testProvider).mockResolvedValue({
      ok: true,
      reason: 'ok',
      provider: 'openai',
      model: 'gpt-4o',
    });
    const user = userEvent.setup();
    render(<ChatPanel />);

    await user.click(screen.getByRole('button', { name: /Выбор модели/ }));
    await user.click(await screen.findByRole('button', { name: 'Проверить соединение' }));

    await waitFor(() => expect(testProvider).toHaveBeenCalledWith(null));
    expect(toast.success).toHaveBeenCalledWith('Соединение в порядке');
    // The popover stays open so the toast is the only feedback.
    expect(screen.getByRole('listbox', { name: 'Выбор модели' })).toBeInTheDocument();
  });

  it('tests the explicitly selected model', async () => {
    useAppStore.setState({ selectedModel: 'openai:gpt-4o' });
    vi.mocked(testProvider).mockResolvedValue({
      ok: true,
      reason: 'ok',
      provider: 'openai',
      model: 'gpt-4o',
    });
    const user = userEvent.setup();
    render(<ChatPanel />);

    await user.click(screen.getByRole('button', { name: /Выбор модели/ }));
    await user.click(await screen.findByRole('button', { name: 'Проверить соединение' }));

    await waitFor(() => expect(testProvider).toHaveBeenCalledWith('openai:gpt-4o'));
  });

  it('shows a neutral toast in mock mode', async () => {
    vi.mocked(testProvider).mockResolvedValue({
      ok: false,
      reason: 'mock',
      provider: null,
      model: null,
    });
    const user = userEvent.setup();
    render(<ChatPanel />);

    await user.click(screen.getByRole('button', { name: /Выбор модели/ }));
    await user.click(await screen.findByRole('button', { name: 'Проверить соединение' }));

    await waitFor(() => {
      expect(toast).toHaveBeenCalledWith('Mock-режим: внешний провайдер не подключён');
    });
    expect(toast.success).not.toHaveBeenCalled();
    expect(toast.error).not.toHaveBeenCalled();
  });

  it('shows an error toast when the connection test fails', async () => {
    vi.mocked(testProvider).mockRejectedValue(new Error('nope'));
    const user = userEvent.setup();
    render(<ChatPanel />);

    await user.click(screen.getByRole('button', { name: /Выбор модели/ }));
    await user.click(await screen.findByRole('button', { name: 'Проверить соединение' }));

    await waitFor(() => {
      expect(toast.error).toHaveBeenCalledWith('Не удалось подключиться');
    });
  });

  it('disables the test button while the check is pending', async () => {
    let resolveTest!: (value: ProviderTestResult) => void;
    vi.mocked(testProvider).mockImplementation(
      () =>
        new Promise<ProviderTestResult>((resolve) => {
          resolveTest = resolve;
        }),
    );
    const user = userEvent.setup();
    render(<ChatPanel />);

    await user.click(screen.getByRole('button', { name: /Выбор модели/ }));
    const testButton = await screen.findByRole('button', { name: 'Проверить соединение' });
    await user.click(testButton);

    await waitFor(() => expect(testButton).toBeDisabled());
    expect(screen.getByText('Проверяю…')).toBeInTheDocument();

    resolveTest({ ok: true, reason: 'ok', provider: 'openai', model: 'gpt-4o' });

    await waitFor(() => expect(toast.success).toHaveBeenCalledWith('Соединение в порядке'));
    await waitFor(() => expect(testButton).toBeEnabled());
  });

  it('attaches images, rejects oversized files and removes attachments', async () => {
    const user = userEvent.setup();
    const { container } = render(<ChatPanel />);
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;

    await user.upload(input, new File(['img'], 'logo.png', { type: 'image/png' }));
    expect(await screen.findByText('logo.png')).toBeInTheDocument();
    expect(useAppStore.getState().attachments).toHaveLength(1);

    await user.click(screen.getByRole('button', { name: 'Убрать вложение' }));
    expect(useAppStore.getState().attachments).toHaveLength(0);

    const big = new File([new Uint8Array(5 * 1024 * 1024 + 1)], 'big.png', { type: 'image/png' });
    await user.upload(input, big);
    expect(toast.error).toHaveBeenCalledWith('Файл больше 5 МБ');

    useAppStore.setState({
      attachments: Array.from({ length: 8 }, (_, index) => ({
        id: `a${index}`,
        name: `img${index}.png`,
        type: 'image/png',
        dataUrl: 'data:image/png;base64,AAAA',
      })),
    });
    await user.upload(input, new File(['img'], 'extra.png', { type: 'image/png' }));
    expect(toast.error).toHaveBeenCalledWith('Максимум 8 вложений');
  });

  it('copies, likes, dislikes and shows more actions on assistant messages', async () => {
    const user = userEvent.setup();
    useAppStore.setState({
      chatHistory: [{ role: 'assistant', content: 'Design updated' }],
    });
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText },
      configurable: true,
    });
    render(<ChatPanel />);

    await user.click(screen.getByRole('button', { name: 'Копировать' }));
    expect(writeText).toHaveBeenCalledWith('Design updated');
    expect(toast.success).toHaveBeenCalledWith('Скопировано');

    const like = screen.getByRole('button', { name: 'Нравится' });
    await user.click(like);
    expect(like).toHaveAttribute('aria-pressed', 'true');
    await user.click(like);
    expect(like).toHaveAttribute('aria-pressed', 'false');

    const dislike = screen.getByRole('button', { name: 'Не нравится' });
    await user.click(dislike);
    expect(dislike).toHaveAttribute('aria-pressed', 'true');

    await user.click(screen.getByRole('button', { name: 'Ещё' }));
    expect(toast).toHaveBeenCalledWith('Ещё');
  });

  it('reports clipboard failures for assistant messages', async () => {
    const user = userEvent.setup();
    useAppStore.setState({
      chatHistory: [{ role: 'assistant', content: 'Design updated' }],
    });
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: vi.fn().mockRejectedValue(new Error('denied')) },
      configurable: true,
    });
    render(<ChatPanel />);

    await user.click(screen.getByRole('button', { name: 'Копировать' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('Не удалось скопировать код'));
  });

  it('loads models, selects one and closes the popover on Escape and outside click', async () => {
    const user = userEvent.setup();
    render(<ChatPanel />);
    const trigger = screen.getByRole('button', { name: /Выбор модели/ });

    await user.click(trigger);
    expect(await screen.findByRole('option', { name: 'GPT-4o' })).toBeInTheDocument();
    await user.click(screen.getByRole('option', { name: 'GPT-4o' }));
    expect(useAppStore.getState().selectedModel).toBe('openai:gpt-4o');
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();

    await user.click(trigger);
    await user.keyboard('{Escape}');
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();

    await user.click(trigger);
    await user.click(document.body);
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();
  });

  it('reports model loading failures and disables unready providers', async () => {
    vi.mocked(getModels).mockRejectedValueOnce(new Error('offline'));
    const user = userEvent.setup();
    const { unmount } = render(<ChatPanel />);
    await user.click(screen.getByRole('button', { name: /Выбор модели/ }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('Не удалось загрузить модели'));
    unmount();

    vi.mocked(getModels).mockResolvedValue([
      {
        id: 'openai',
        name: 'OpenAI',
        ready: false,
        models: [{ id: 'gpt-4o', label: 'GPT-4o' }],
      },
    ]);
    render(<ChatPanel />);
    await user.click(screen.getByRole('button', { name: /Выбор модели/ }));
    expect(await screen.findByRole('option', { name: 'GPT-4o' })).toBeDisabled();
  });

  it('toggles select mode, brief and plan controls and clears the selected element', async () => {
    const user = userEvent.setup();
    useAppStore.setState({
      selectMode: false,
      planOn: false,
      brief: null,
      selectedElement: {
        tag: 'h1',
        id: null,
        classes: [],
        text: 'Title',
        selector: 'h1',
      },
    });
    render(<ChatPanel />);

    await user.click(screen.getByRole('button', { name: 'Режим' }));
    expect(useAppStore.getState().selectMode).toBe(true);
    expect(
      screen.getByRole('button', { name: 'Нажмите на элемент в предпросмотре' }),
    ).toHaveAttribute('aria-pressed', 'true');

    await user.click(screen.getByRole('button', { name: 'Дизайн-бриф' }));
    expect(useAppStore.getState().briefOpen).toBe(true);

    await user.click(screen.getByRole('button', { name: 'План' }));
    expect(useAppStore.getState().planOn).toBe(true);

    await user.click(screen.getByRole('button', { name: 'Убрать выделение' }));
    expect(useAppStore.getState().selectedElement).toBeNull();
  });

  it('downloads and bookmarks a version snapshot', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentProject: project });
    vi.mocked(getProjectVersions).mockResolvedValue(versions);
    const createObjectURL = vi.fn(() => 'blob:version');
    const revokeObjectURL = vi.fn();
    vi.stubGlobal('URL', { ...URL, createObjectURL, revokeObjectURL });
    const clickSpy = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
    render(<ChatPanel />);

    const downloadButtons = await screen.findAllByRole('button', { name: 'Скачать снимок' });
    await user.click(downloadButtons[0]);
    expect(createObjectURL).toHaveBeenCalled();
    expect(clickSpy).toHaveBeenCalled();
    expect(revokeObjectURL).toHaveBeenCalledWith('blob:version');
    expect(toast.success).toHaveBeenCalledWith('Скачивание начато');

    const bookmark = screen.getAllByRole('button', { name: 'В закладки' })[0];
    await user.click(bookmark);
    expect(toast).toHaveBeenCalledWith('Добавлено в закладки');
    expect(screen.getAllByRole('button', { name: 'Добавлено в закладки' })[0]).toHaveAttribute(
      'aria-pressed',
      'true',
    );
    clickSpy.mockRestore();
  });

  it('sends on Enter and keeps Shift+Enter for a newline', async () => {
    const user = userEvent.setup();
    render(<ChatPanel />);
    const input = screen.getByRole('textbox', { name: 'Сообщение в чат' });
    await user.type(input, 'Line one');
    await user.keyboard('{Shift>}{Enter}{/Shift}');
    expect(input).toHaveValue('Line one\n');
    await user.keyboard('{Enter}');
    await waitFor(() => expect(connectIterateSSE).toHaveBeenCalled());
  });
});
