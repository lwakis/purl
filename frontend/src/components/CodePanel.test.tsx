import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, act, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import CodePanel from './CodePanel';
import { useAppStore } from '../store/appStore';
import type { Project } from '../types';

vi.mock('../services/api', () => ({
  exportProjectArchive: vi.fn(),
  saveProjectVersion: vi.fn(),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

vi.mock('react-syntax-highlighter', () => {
  const MockHighlighter = ({ children }: { children: string }) => (
    <pre>{children}</pre>
  );
  MockHighlighter.registerLanguage = vi.fn();
  return { PrismLight: MockHighlighter };
});

vi.mock('react-syntax-highlighter/dist/esm/languages/prism/markup', () => ({
  default: {},
}));

vi.mock('react-syntax-highlighter/dist/esm/styles/prism/one-dark', () => ({
  default: {},
}));

import toast from 'react-hot-toast';
import { exportProjectArchive, saveProjectVersion } from '../services/api';

const CODE = '<html><body>Hello</body></html>';
const SEARCH_CODE = '<p>match</p><p>match</p><p>match</p>';
const SEARCH_TITLE = 'Найти в коде';
const SEARCH_PLACEHOLDER = 'Найти в коде…';

const PROJECT: Project = {
  id: 1,
  name: 'My Project',
  prompt: 'a landing page',
  current_code: CODE,
  session_id: 's1',
  preset: null,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

beforeEach(() => {
  vi.mocked(toast.success).mockReset();
  vi.mocked(toast.error).mockReset();
  vi.mocked(exportProjectArchive).mockReset();
  vi.mocked(saveProjectVersion).mockReset();
  useAppStore.setState({
    currentCode: '',
    currentProject: null,
    selectedModel: null,
    editMode: false,
    codeHistory: [],
    codeHistoryIndex: -1,
  });
});

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

describe('CodePanel', () => {
  it('disables copy and export buttons without code', () => {
    render(<CodePanel />);
    expect(screen.getByRole('button', { name: /Копировать/ })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Экспорт' })).toBeDisabled();
    expect(screen.queryByRole('button', { name: /^Скачать$/ })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /React/ })).not.toBeInTheDocument();
    expect(screen.getByText('Сгенерированный код появится здесь')).toBeInTheDocument();
  });

  it('enables the toolbar buttons and keeps only one export control when code is present', () => {
    useAppStore.setState({ currentCode: CODE });
    render(<CodePanel />);
    expect(screen.getByRole('button', { name: /Копировать/ })).toBeEnabled();
    expect(screen.getByRole('button', { name: 'Экспорт' })).toBeEnabled();
    expect(screen.queryByRole('button', { name: /^Скачать$/ })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /React/ })).not.toBeInTheDocument();
  });

  it('copies the code to the clipboard and shows a success toast', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: CODE });
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText },
      configurable: true,
    });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: /Копировать/ }));
    expect(writeText).toHaveBeenCalledWith(CODE);
    expect(toast.success).toHaveBeenCalledWith('Код скопирован в буфер обмена');
  });

  it('shows an error toast when the clipboard write fails', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: CODE });
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: vi.fn().mockRejectedValue(new Error('denied')) },
      configurable: true,
    });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: /Копировать/ }));
    expect(toast.error).toHaveBeenCalledWith('Не удалось скопировать код');
  });

  it('renders the code inside the syntax highlighter', () => {
    useAppStore.setState({ currentCode: CODE });
    render(<CodePanel />);
    expect(screen.getByText(CODE)).toBeInTheDocument();
  });

  it('keeps syntax highlighting visible behind the editor in edit mode', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: CODE, currentProject: PROJECT });
    const { container } = render(<CodePanel />);

    await user.click(screen.getByRole('button', { name: 'Редактировать код' }));
    expect(screen.getByTestId('code-editor')).toBeInTheDocument();
    const highlighted = container.querySelector('pre');
    expect(highlighted).not.toBeNull();
    expect(highlighted?.textContent).toContain(CODE);
    expect(highlighted?.closest('[aria-hidden="true"]')).not.toBeNull();
  });
});

describe('CodePanel find in code', () => {
  it('keeps the search toggle disabled with no code and enabled with code', () => {
    const { rerender } = render(<CodePanel />);
    expect(screen.getByRole('button', { name: SEARCH_TITLE })).toBeDisabled();
    expect(screen.queryByLabelText(SEARCH_PLACEHOLDER)).not.toBeInTheDocument();

    useAppStore.setState({ currentCode: CODE });
    rerender(<CodePanel />);
    expect(screen.getByRole('button', { name: SEARCH_TITLE })).toBeEnabled();
  });

  it('opens the find bar and focuses the input from the toolbar button', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);

    await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));

    const input = screen.getByLabelText(SEARCH_PLACEHOLDER);
    expect(input).toBeInTheDocument();
    expect(input).toHaveFocus();
    expect(screen.getByRole('button', { name: SEARCH_TITLE })).toHaveAttribute(
      'aria-pressed',
      'true',
    );
  });

  it('counts all matches for the query', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));
    await user.type(screen.getByLabelText(SEARCH_PLACEHOLDER), 'match');

    expect(screen.getByText('1 из 3')).toBeInTheDocument();
  });

  it('navigates next and previous, wrapping at both ends', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));
    await user.type(screen.getByLabelText(SEARCH_PLACEHOLDER), 'match');

    await user.click(screen.getByRole('button', { name: 'Следующее совпадение' }));
    expect(screen.getByText('2 из 3')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Следующее совпадение' }));
    expect(screen.getByText('3 из 3')).toBeInTheDocument();

    // wraps forward to the first
    await user.click(screen.getByRole('button', { name: 'Следующее совпадение' }));
    expect(screen.getByText('1 из 3')).toBeInTheDocument();

    // wraps backward to the last
    await user.click(screen.getByRole('button', { name: 'Предыдущее совпадение' }));
    expect(screen.getByText('3 из 3')).toBeInTheDocument();
  });

  it('steps with Enter and Shift+Enter', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));
    await user.type(screen.getByLabelText(SEARCH_PLACEHOLDER), 'match');

    await user.keyboard('{Enter}');
    expect(screen.getByText('2 из 3')).toBeInTheDocument();

    await user.keyboard('{Shift>}{Enter}{/Shift}');
    expect(screen.getByText('1 из 3')).toBeInTheDocument();
  });

  it('shows the no-results state for a query with no matches', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));
    await user.type(screen.getByLabelText(SEARCH_PLACEHOLDER), 'zzz');

    expect(screen.getByText('Нет совпадений')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Следующее совпадение' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Предыдущее совпадение' })).toBeDisabled();
  });

  it('closes on Escape and returns focus to the toggle button', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    const toggle = screen.getByRole('button', { name: SEARCH_TITLE });
    await user.click(toggle);
    expect(screen.getByLabelText(SEARCH_PLACEHOLDER)).toHaveFocus();

    await user.keyboard('{Escape}');

    expect(screen.queryByLabelText(SEARCH_PLACEHOLDER)).not.toBeInTheDocument();
    expect(toggle).toHaveFocus();
    expect(toggle).toHaveAttribute('aria-pressed', 'false');
  });

  it('closes on the close button and returns focus to the toggle button', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    const toggle = screen.getByRole('button', { name: SEARCH_TITLE });
    await user.click(toggle);
    await user.click(screen.getByRole('button', { name: 'Закрыть поиск' }));

    expect(screen.queryByLabelText(SEARCH_PLACEHOLDER)).not.toBeInTheDocument();
    expect(toggle).toHaveFocus();
  });

  it('recalculates matches and clamps the active index when the code shrinks', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));
    await user.type(screen.getByLabelText(SEARCH_PLACEHOLDER), 'match');

    await user.click(screen.getByRole('button', { name: 'Следующее совпадение' }));
    await user.click(screen.getByRole('button', { name: 'Следующее совпадение' }));
    expect(screen.getByText('3 из 3')).toBeInTheDocument();

    act(() => {
      useAppStore.setState({ currentCode: '<p>match</p>' });
    });

    expect(screen.getByText('1 из 1')).toBeInTheDocument();
  });

  it('closes the bar when the code disappears', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));
    expect(screen.getByLabelText(SEARCH_PLACEHOLDER)).toBeInTheDocument();

    act(() => {
      useAppStore.setState({ currentCode: '' });
    });

    expect(screen.queryByLabelText(SEARCH_PLACEHOLDER)).not.toBeInTheDocument();
  });

  it('degrades gracefully without the CSS Custom Highlight API', async () => {
    // jsdom ships neither CSS.highlights nor Highlight — the fallback path
    // must still count and navigate without throwing.
    expect(
      (globalThis as { CSS?: { highlights?: unknown } }).CSS?.highlights,
    ).toBeUndefined();

    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));
    await user.type(screen.getByLabelText(SEARCH_PLACEHOLDER), 'match');
    await user.click(screen.getByRole('button', { name: 'Следующее совпадение' }));

    expect(screen.getByText('2 из 3')).toBeInTheDocument();
  });

  it('registers ranges through the Custom Highlight API when available', async () => {
    const registry = new Map<string, unknown>();
    class HighlightStub {
      ranges: Range[];
      constructor(...ranges: Range[]) {
        this.ranges = ranges;
      }
    }
    const previousCSS = (globalThis as { CSS?: unknown }).CSS;
    vi.stubGlobal('Highlight', HighlightStub);
    (globalThis as { CSS?: unknown }).CSS = { highlights: registry };

    try {
      const user = userEvent.setup();
      useAppStore.setState({ currentCode: SEARCH_CODE });
      render(<CodePanel />);
      await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));
      await user.type(screen.getByLabelText(SEARCH_PLACEHOLDER), 'match');

      expect(registry.has('purl-code-search')).toBe(true);
      expect(registry.has('purl-code-search-active')).toBe(true);
      const all = registry.get('purl-code-search') as HighlightStub;
      expect(all.ranges).toHaveLength(3);
    } finally {
      (globalThis as { CSS?: unknown }).CSS = previousCSS;
      vi.unstubAllGlobals();
    }
  });

  it('opens the find bar on Ctrl+F and focuses the input', async () => {
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    expect(screen.queryByLabelText(SEARCH_PLACEHOLDER)).not.toBeInTheDocument();

    fireEvent.keyDown(document, { key: 'f', ctrlKey: true });

    const input = screen.getByLabelText(SEARCH_PLACEHOLDER);
    expect(input).toBeInTheDocument();
    expect(input).toHaveFocus();
  });

  it('opens the find bar on Cmd+F', () => {
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    fireEvent.keyDown(document, { key: 'f', metaKey: true });
    expect(screen.getByLabelText(SEARCH_PLACEHOLDER)).toBeInTheDocument();
  });

  it('opens and focuses the find bar on the purl:open-find window event', () => {
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    act(() => {
      window.dispatchEvent(new Event('purl:open-find'));
    });
    expect(screen.getByLabelText(SEARCH_PLACEHOLDER)).toHaveFocus();
  });

  it('does not open the find bar on Ctrl+F without code', () => {
    render(<CodePanel />);
    fireEvent.keyDown(document, { key: 'f', ctrlKey: true });
    expect(screen.queryByLabelText(SEARCH_PLACEHOLDER)).not.toBeInTheDocument();
  });

  it('re-focuses the input on a repeated shortcut when the bar is already open', async () => {
    const user = userEvent.setup();
    useAppStore.setState({ currentCode: SEARCH_CODE });
    render(<CodePanel />);
    await user.click(screen.getByRole('button', { name: SEARCH_TITLE }));
    await user.type(screen.getByLabelText(SEARCH_PLACEHOLDER), 'ma');

    // Move focus elsewhere, then trigger the shortcut again.
    screen.getByRole('button', { name: SEARCH_TITLE }).focus();
    fireEvent.keyDown(document, { key: 'f', ctrlKey: true });

    expect(screen.getByLabelText(SEARCH_PLACEHOLDER)).toHaveFocus();
  });

  it('removes the shortcut listeners on unmount', () => {
    useAppStore.setState({ currentCode: SEARCH_CODE });
    const { unmount } = render(<CodePanel />);
    unmount();

    // Neither should reach the (now unmounted) component.
    fireEvent.keyDown(document, { key: 'f', ctrlKey: true });
    act(() => {
      window.dispatchEvent(new Event('purl:open-find'));
    });
    expect(screen.queryByLabelText(SEARCH_PLACEHOLDER)).not.toBeInTheDocument();
  });

  it('edits code, inserts spaces on Tab and saves a version', async () => {
    vi.mocked(saveProjectVersion).mockResolvedValue({
      id: 1,
      project_id: 1,
      version_num: 1,
      code: CODE,
      message: 'Ручная правка кода',
      created_at: '2024-01-01T00:00:00Z',
    });
    useAppStore.setState({ currentCode: CODE, currentProject: PROJECT });
    const user = userEvent.setup();
    render(<CodePanel />);

    await user.click(screen.getByRole('button', { name: 'Редактировать код' }));
    const editor = screen.getByTestId('code-editor');
    expect(editor).toHaveValue(CODE);
    await user.clear(editor);
    await user.type(editor, '<div>');
    await user.keyboard('{Tab}');
    expect(editor).toHaveValue('<div>  ');

    await user.click(screen.getByRole('button', { name: 'Сохранить версию' }));
    await waitFor(() =>
      expect(saveProjectVersion).toHaveBeenCalledWith(1, '<div>  ', 'Ручная правка кода'),
    );
    expect(toast.success).toHaveBeenCalledWith('Версия сохранена');

    await user.click(screen.getByRole('button', { name: 'Готово' }));
    expect(useAppStore.getState().editMode).toBe(false);
    expect(useAppStore.getState().currentCode).toBe('<div>  ');
  });

  it('syncs the editor draft when code changes externally while editing', () => {
    useAppStore.setState({ currentCode: CODE, currentProject: PROJECT, editMode: true });
    render(<CodePanel />);
    const editor = screen.getByTestId('code-editor');

    fireEvent.change(editor, { target: { value: '<html>edited page one</html>' } });
    act(() => {
      useAppStore.getState().setCurrentCode('<html>page two</html>', { resetHistory: true });
    });

    expect(editor).toHaveValue('<html>page two</html>');
  });

  it('saves a version with Ctrl+S in edit mode and reports failures', async () => {
    vi.mocked(saveProjectVersion).mockRejectedValue(new Error('save failed'));
    useAppStore.setState({ currentCode: CODE, currentProject: PROJECT, editMode: true });
    render(<CodePanel />);

    fireEvent.keyDown(document, { key: 's', ctrlKey: true });
    await waitFor(() => expect(saveProjectVersion).toHaveBeenCalled());
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('save failed'));
  });

  it('exports through the format menu and handles failures', async () => {
    const user = userEvent.setup();
    useAppStore.setState({
      currentCode: CODE,
      currentProject: PROJECT,
      selectedModel: 'openai:gpt-4o',
      designSystem: null,
    });
    vi.mocked(exportProjectArchive).mockResolvedValue({
      blob: new Blob(['zip']),
      verified: true,
    });
    const createObjectURL = vi.fn(() => 'blob:zip');
    const revokeObjectURL = vi.fn();
    vi.stubGlobal('URL', { ...URL, createObjectURL, revokeObjectURL });
    const clickSpy = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
    render(<CodePanel />);

    await user.click(screen.getByRole('button', { name: 'Экспорт' }));
    expect(screen.getByRole('menu')).toBeInTheDocument();
    await user.keyboard('{Escape}');
    expect(screen.queryByRole('menu')).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Экспорт' }));
    await user.click(screen.getByRole('menuitem', { name: 'HTML (.zip)' }));
    await waitFor(() =>
      expect(exportProjectArchive).toHaveBeenCalledWith(CODE, 'html', null, 'openai:gpt-4o', {
        projectId: 1,
      }),
    );
    expect(toast.success).toHaveBeenCalledWith('Экспорт скачан');
    expect(clickSpy).toHaveBeenCalled();

    vi.mocked(exportProjectArchive).mockRejectedValue(new Error('export failed'));
    await user.click(screen.getByRole('button', { name: 'Экспорт' }));
    await user.click(screen.getByRole('menuitem', { name: 'HTML (.zip)' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('export failed'));
  });

  it('handles undo and redo keyboard shortcuts', () => {
    useAppStore.setState({ currentCode: CODE });
    useAppStore.getState().commitCode('<html>one</html>');
    useAppStore.getState().commitCode('<html>two</html>');
    render(<CodePanel />);

    fireEvent.keyDown(document, { key: 'z', ctrlKey: true });
    expect(useAppStore.getState().currentCode).toBe('<html>one</html>');
    fireEvent.keyDown(document, { key: 'y', ctrlKey: true });
    expect(useAppStore.getState().currentCode).toBe('<html>two</html>');
    fireEvent.keyDown(document, { key: 'z', ctrlKey: true });
    fireEvent.keyDown(document, { key: 'z', ctrlKey: true, shiftKey: true });
    expect(useAppStore.getState().currentCode).toBe('<html>two</html>');
  });
});
