import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import PreviewPanel from './PreviewPanel';
import { useAppStore } from '../store/appStore';
import { exportPresentationDeck } from '../services/api';
import toast from 'react-hot-toast';

const { iterateMock } = vi.hoisted(() => ({ iterateMock: vi.fn() }));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

vi.mock('../hooks/useGeneration', () => ({
  useGeneration: () => ({
    generate: vi.fn(),
    iterate: iterateMock,
    cancel: vi.fn(),
    error: null,
    isGenerating: false,
    status: '',
  }),
}));

vi.mock('../services/api', () => ({
  exportPresentation: vi.fn(),
  exportPresentationDeck: vi.fn(),
  patchElement: vi.fn(),
  reorderSections: vi.fn(),
  saveProjectVersion: vi.fn(),
}));

beforeEach(() => {
  vi.mocked(toast).mockReset();
  vi.mocked(toast.success).mockReset();
  vi.mocked(toast.error).mockReset();
  iterateMock.mockReset();
});

describe('PreviewPanel', () => {
  it('shows the empty state when there is no code', () => {
    useAppStore.setState({ currentCode: '' });
    render(<PreviewPanel />);
    expect(screen.getByText('Ваш дизайн появится здесь')).toBeInTheDocument();
  });

  it('applies the selected preview size to the iframe container', () => {
    useAppStore.setState({ currentCode: '<html></html>', previewSize: 'tablet' });
    const { container } = render(<PreviewPanel />);
    const frame = container.querySelector('[data-testid="preview-iframe"]');
    expect(frame).not.toBeNull();
    const holder = frame?.parentElement as HTMLElement;
    expect(holder.style.maxWidth).toBe('768px');
  });

  it('renders the preview iframe only when code exists', () => {
    useAppStore.setState({ currentCode: '' });
    const { unmount } = render(<PreviewPanel />);
    expect(screen.queryByTestId('preview-iframe')).not.toBeInTheDocument();
    unmount();
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);
    expect(screen.getByTestId('preview-iframe')).toBeInTheDocument();
  });

  it('renders the error alert when generationError is set', () => {
    useAppStore.setState({ generationError: 'Сбой сети' });
    render(<PreviewPanel />);
    expect(screen.getByRole('alert')).toHaveTextContent('Сбой сети');
  });

  it('shows the select-mode hint chip when selectMode is on', () => {
    useAppStore.setState({ currentCode: '<html></html>', selectMode: true });
    render(<PreviewPanel />);
    expect(screen.getByText('Нажмите на элемент в предпросмотре')).toBeInTheDocument();
  });

  it('hides the select-mode hint chip when selectMode is off', () => {
    useAppStore.setState({ currentCode: '<html></html>', selectMode: false });
    render(<PreviewPanel />);
    expect(screen.queryByText('Нажмите на элемент в предпросмотре')).not.toBeInTheDocument();
  });

  it('arms the select guard inside the iframe when selectMode turns on', () => {
    useAppStore.setState({ currentCode: '<html></html>', selectMode: false });
    const { rerender } = render(<PreviewPanel />);
    const iframe = screen.getByTestId('preview-iframe') as HTMLIFrameElement;
    const contentWindow = iframe.contentWindow;
    expect(contentWindow).not.toBeNull();
    const postMessageSpy = vi.spyOn(contentWindow!, 'postMessage');
    useAppStore.setState({ selectMode: true });
    rerender(<PreviewPanel />);
    expect(postMessageSpy).toHaveBeenCalledWith(
      { type: 'purl:select-toggle', active: true },
      '*',
    );
  });

  it('disarms the select guard inside the iframe when selectMode turns off', () => {
    useAppStore.setState({ currentCode: '<html></html>', selectMode: true });
    const { rerender } = render(<PreviewPanel />);
    const iframe = screen.getByTestId('preview-iframe') as HTMLIFrameElement;
    const contentWindow = iframe.contentWindow;
    expect(contentWindow).not.toBeNull();
    const postMessageSpy = vi.spyOn(contentWindow!, 'postMessage');
    useAppStore.setState({ selectMode: false });
    rerender(<PreviewPanel />);
    expect(postMessageSpy).toHaveBeenCalledWith(
      { type: 'purl:select-toggle', active: false },
      '*',
    );
  });

  it('toggles the accessibility overlay inside the iframe', async () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);
    const iframe = screen.getByTestId('preview-iframe') as HTMLIFrameElement;
    const postMessageSpy = vi.spyOn(iframe.contentWindow!, 'postMessage');
    const user = userEvent.setup();
    await user.click(screen.getByRole('button', { name: /A11y/ }));
    expect(postMessageSpy).toHaveBeenCalledWith(
      { type: 'purl:a11y-toggle', active: true },
      '*',
    );
  });

  it('stores the selected element and exits select mode on a purl:selected report', async () => {
    useAppStore.setState({ currentCode: '<html></html>', selectMode: true });
    render(<PreviewPanel />);

    window.postMessage(
      {
        type: 'purl:selected',
        element: {
          tag: 'button',
          id: 'cta',
          classes: ['btn', 'primary', 42],
          text: 'Go',
          selector: 'button#cta',
        },
      },
      '*',
    );

    await waitFor(() => {
      expect(useAppStore.getState().selectedElement).toEqual({
        tag: 'button',
        id: 'cta',
        classes: ['btn', 'primary'],
        text: 'Go',
        selector: 'button#cta',
      });
      expect(useAppStore.getState().selectMode).toBe(false);
    });
    expect(toast.success).toHaveBeenCalledWith('Элемент выбран');
  });

  it('normalizes a missing or non-string element id to null', async () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);

    window.postMessage(
      {
        type: 'purl:selected',
        element: { tag: 'div', id: 123, classes: [], text: '', selector: 'div' },
      },
      '*',
    );

    await waitFor(() => {
      expect(useAppStore.getState().selectedElement).toEqual({
        tag: 'div',
        id: null,
        classes: [],
        text: '',
        selector: 'div',
      });
    });
  });

  it('ignores malformed purl:selected reports', () => {
    useAppStore.setState({ currentCode: '<html></html>', selectMode: true });
    render(<PreviewPanel />);

    window.postMessage({ type: 'purl:selected', element: null }, '*');
    window.postMessage(
      { type: 'purl:selected', element: { tag: 42, selector: 'x', text: 'y', classes: [] } },
      '*',
    );
    window.postMessage(
      { type: 'purl:selected', element: { tag: 'div', selector: 'x', text: 'y', classes: 'nope' } },
      '*',
    );
    window.postMessage({ type: 'purl:selected' }, '*');
    window.postMessage({ type: 'unrelated' }, '*');

    expect(useAppStore.getState().selectedElement).toBeNull();
    expect(useAppStore.getState().selectMode).toBe(true);
    expect(toast.success).not.toHaveBeenCalled();
  });

  it('toasts when the navigation guard reports a blocked link', async () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);

    window.postMessage({ type: 'purl:navigation', href: '/internal', blocked: true }, '*');

    await waitFor(() => {
      expect(toast).toHaveBeenCalledWith('Внутренние ссылки в предпросмотре недоступны');
    });
  });

  it('toasts success when the navigation guard opens an external link', async () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);

    window.postMessage({ type: 'purl:navigation', href: 'https://example.com', blocked: false }, '*');

    await waitFor(() => {
      expect(toast.success).toHaveBeenCalledWith('Ссылка открыта в новой вкладке');
    });
  });

  it('ignores navigation reports with a non-string href', () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);

    window.postMessage({ type: 'purl:navigation', href: 123, blocked: true }, '*');
    window.postMessage({ type: 'purl:navigation' }, '*');

    expect(toast).not.toHaveBeenCalled();
    expect(toast.success).not.toHaveBeenCalled();
  });

  it('commits streamed code to the preview only when generation settles', () => {
    useAppStore.setState({ currentCode: '<html>A</html>', isGenerating: false });
    const { rerender } = render(<PreviewPanel />);
    let iframe = screen.getByTestId('preview-iframe') as HTMLIFrameElement;
    expect(iframe.getAttribute('srcdoc')).toContain('<html>A</html>');

    // While generating, new code must not replace the settled frame.
    useAppStore.setState({ currentCode: '<html>B</html>', isGenerating: true });
    rerender(<PreviewPanel />);
    iframe = screen.getByTestId('preview-iframe') as HTMLIFrameElement;
    expect(iframe.getAttribute('srcdoc')).toContain('<html>A</html>');

    // Once generation settles, the frame develops.
    useAppStore.setState({ isGenerating: false });
    rerender(<PreviewPanel />);
    iframe = screen.getByTestId('preview-iframe') as HTMLIFrameElement;
    expect(iframe.getAttribute('srcdoc')).toContain('<html>B</html>');
  });

  it('shows the generating overlay over an existing preview', () => {
    useAppStore.setState({ currentCode: '<html></html>', isGenerating: true });
    const { container } = render(<PreviewPanel />);
    expect(container.querySelectorAll('.loading-dot')).toHaveLength(3);
  });

  it('hides the generating overlay when there is no code to preview', () => {
    useAppStore.setState({ currentCode: '', isGenerating: true });
    const { container } = render(<PreviewPanel />);
    expect(container.querySelectorAll('.loading-dot')).toHaveLength(0);
  });

  it('remounts the iframe when the preview refresh key bumps', () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    const { rerender } = render(<PreviewPanel />);
    const first = screen.getByTestId('preview-iframe');
    useAppStore.getState().bumpPreviewRefresh();
    rerender(<PreviewPanel />);
    const second = screen.getByTestId('preview-iframe');
    expect(second).not.toBe(first);
  });

  it('appends the preview error guard to the iframe document', () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);
    const iframe = screen.getByTestId('preview-iframe') as HTMLIFrameElement;
    const srcDoc = iframe.getAttribute('srcdoc') ?? '';
    expect(srcDoc).toContain('purl:preview-error');
    expect(srcDoc).toContain('unhandledrejection');
  });

  it('opens presentation mode and steps through sections with the keyboard', async () => {
    useAppStore.setState({
      currentCode:
        '<html><body><section data-purl-section="hero"><h1>Hero</h1></section><section data-purl-section="pricing"><h2>Pricing</h2></section></body></html>',
    });
    const user = userEvent.setup();
    render(<PreviewPanel />);
    await user.click(screen.getByRole('button', { name: 'Режим презентации' }));
    expect(screen.getByTestId('presentation-mode')).toBeInTheDocument();
    expect(screen.getByText('1 / 2')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Следующий слайд' }));
    expect(screen.getByText('2 / 2')).toBeInTheDocument();
    await user.keyboard('{Escape}');
    expect(screen.queryByTestId('presentation-mode')).not.toBeInTheDocument();
  });

  it('exports a multi-page PDF deck with the current page code', async () => {
    vi.mocked(exportPresentationDeck).mockResolvedValue(new Blob(['pdf']));
    const createObjectURL = vi.fn(() => 'blob:deck');
    const revokeObjectURL = vi.fn();
    Object.assign(URL, { createObjectURL, revokeObjectURL });
    useAppStore.setState({
      currentCode: '<html>home</html>',
      activePageSlug: 'home',
      pages: [
        {
          id: 1,
          project_id: 7,
          slug: 'home',
          title: 'Home',
          html: '<html>old</html>',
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
    });
    const user = userEvent.setup();
    render(<PreviewPanel />);
    await user.click(
      screen.getByRole('button', { name: /Экспорт многостраничной PDF-презентации/ }),
    );
    await waitFor(() => {
      expect(exportPresentationDeck).toHaveBeenCalledWith([
        { title: 'Home', html: '<html>home</html>' },
        { title: 'About', html: '<html>about</html>' },
      ]);
    });
  });
});

const postPreviewError = (message: unknown, extra: Record<string, unknown> = {}) => {
  window.postMessage({ type: 'purl:preview-error', message, ...extra }, '*');
};

describe('PreviewPanel preview errors', () => {
  beforeEach(() => {
    useAppStore.setState({ currentCode: '<html></html>', isGenerating: false });
  });

  it('does not show the banner until an error arrives', () => {
    render(<PreviewPanel />);
    expect(screen.queryByText('Ошибка в предпросмотре')).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Исправить' })).not.toBeInTheDocument();
  });

  it('shows the banner with the reported message', async () => {
    render(<PreviewPanel />);
    postPreviewError('Cannot read properties of null', { line: 12, col: 4 });

    expect(await screen.findByText('Ошибка в предпросмотре')).toBeInTheDocument();
    expect(screen.getByText('Cannot read properties of null')).toBeInTheDocument();
    expect(screen.getByRole('status')).toBeInTheDocument();
  });

  it('deduplicates identical errors', async () => {
    render(<PreviewPanel />);
    postPreviewError('boom');
    postPreviewError('boom');

    await screen.findByText('boom');
    expect(screen.getAllByText('boom')).toHaveLength(1);
  });

  it('collapses extra distinct errors into the overflow line', async () => {
    render(<PreviewPanel />);
    postPreviewError('one');
    postPreviewError('two');
    postPreviewError('three');
    postPreviewError('four');

    expect(await screen.findByText('one')).toBeInTheDocument();
    expect(screen.getByText('three')).toBeInTheDocument();
    expect(screen.queryByText('four')).not.toBeInTheDocument();
    expect(screen.getByText('Ещё: 1')).toBeInTheDocument();
  });

  it('dismisses the banner without sending an iteration', async () => {
    const user = userEvent.setup();
    render(<PreviewPanel />);
    postPreviewError('boom');
    await screen.findByText('boom');

    await user.click(screen.getByRole('button', { name: 'Скрыть' }));

    expect(screen.queryByText('boom')).not.toBeInTheDocument();
    expect(screen.queryByText('Ошибка в предпросмотре')).not.toBeInTheDocument();
    expect(iterateMock).not.toHaveBeenCalled();
  });

  it('sends the localized fix message through iterate and clears the banner', async () => {
    const user = userEvent.setup();
    render(<PreviewPanel />);
    postPreviewError('boom');
    postPreviewError('bang');

    await user.click(await screen.findByRole('button', { name: 'Исправить' }));

    expect(iterateMock).toHaveBeenCalledWith(
      'В предпросмотре ошибка: boom\nbang. Исправь её.',
    );
    expect(screen.queryByText('boom')).not.toBeInTheDocument();
  });

  it('only includes the visible errors in the fix message', async () => {
    const user = userEvent.setup();
    render(<PreviewPanel />);
    postPreviewError('one');
    postPreviewError('two');
    postPreviewError('three');
    postPreviewError('four');

    await user.click(await screen.findByRole('button', { name: 'Исправить' }));

    expect(iterateMock).toHaveBeenCalledWith(
      'В предпросмотре ошибка: one\ntwo\nthree. Исправь её.',
    );
  });

  it('disables the fix button while generating', async () => {
    useAppStore.setState({ isGenerating: true });
    render(<PreviewPanel />);
    postPreviewError('boom');

    expect(await screen.findByRole('button', { name: 'Исправить' })).toBeDisabled();
  });

  it('ignores malformed preview-error reports', () => {
    render(<PreviewPanel />);
    window.postMessage({ type: 'purl:preview-error' }, '*');
    window.postMessage({ type: 'purl:preview-error', message: 42 }, '*');
    window.postMessage({ type: 'purl:preview-error', message: '   ' }, '*');
    window.postMessage({ type: 'unrelated', message: 'boom' }, '*');
    window.postMessage(null, '*');

    expect(screen.queryByText('Ошибка в предпросмотре')).not.toBeInTheDocument();
  });

  it('clears collected errors when the preview code changes', async () => {
    const { rerender } = render(<PreviewPanel />);
    postPreviewError('boom');
    await screen.findByText('boom');

    useAppStore.setState({ currentCode: '<html>new</html>' });
    rerender(<PreviewPanel />);

    await waitFor(() => {
      expect(screen.queryByText('boom')).not.toBeInTheDocument();
    });
  });

  it('clears collected errors when the preview refresh key bumps', async () => {
    const { rerender } = render(<PreviewPanel />);
    postPreviewError('boom');
    await screen.findByText('boom');

    useAppStore.getState().bumpPreviewRefresh();
    rerender(<PreviewPanel />);

    await waitFor(() => {
      expect(screen.queryByText('boom')).not.toBeInTheDocument();
    });
  });
});