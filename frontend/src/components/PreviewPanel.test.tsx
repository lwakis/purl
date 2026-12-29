import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import PreviewPanel, { NAVIGATION_GUARD, injectPreviewCsp } from './PreviewPanel';
import { useAppStore } from '../store/appStore';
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

const postFromPreview = (data: unknown, _targetOrigin?: string) => {
  const iframe = screen.getByTestId('preview-iframe') as HTMLIFrameElement;
  window.dispatchEvent(new MessageEvent('message', { data, source: iframe.contentWindow }));
};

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

    postFromPreview(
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

    postFromPreview(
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

    postFromPreview({ type: 'purl:selected', element: null }, '*');
    postFromPreview(
      { type: 'purl:selected', element: { tag: 42, selector: 'x', text: 'y', classes: [] } },
      '*',
    );
    postFromPreview(
      { type: 'purl:selected', element: { tag: 'div', selector: 'x', text: 'y', classes: 'nope' } },
      '*',
    );
    postFromPreview({ type: 'purl:selected' }, '*');
    postFromPreview({ type: 'unrelated' }, '*');

    expect(useAppStore.getState().selectedElement).toBeNull();
    expect(useAppStore.getState().selectMode).toBe(true);
    expect(toast.success).not.toHaveBeenCalled();
  });

  it('ignores messages from windows other than the preview iframe', () => {
    useAppStore.setState({ currentCode: '<html></html>', selectMode: true });
    render(<PreviewPanel />);

    const send = (data: unknown) =>
      window.dispatchEvent(new MessageEvent('message', { data, source: window }));
    send({
      type: 'purl:selected',
      element: { tag: 'div', id: null, classes: [], text: '', selector: 'div' },
    });
    send({ type: 'purl:navigation', href: '/internal', blocked: true });
    send({ type: 'purl:preview-error', message: 'boom' });

    expect(useAppStore.getState().selectedElement).toBeNull();
    expect(useAppStore.getState().selectMode).toBe(true);
    expect(toast).not.toHaveBeenCalled();
    expect(screen.queryByText('Ошибка в предпросмотре')).not.toBeInTheDocument();
  });

  it('toasts when the navigation guard reports a blocked link', async () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);

    postFromPreview({ type: 'purl:navigation', href: '/internal', blocked: true }, '*');

    await waitFor(() => {
      expect(toast).toHaveBeenCalledWith('Внутренние ссылки в предпросмотре недоступны');
    });
  });

  it('toasts success when the navigation guard opens an external link', async () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);

    postFromPreview({ type: 'purl:navigation', href: 'https://example.com', blocked: false }, '*');

    await waitFor(() => {
      expect(toast.success).toHaveBeenCalledWith('Ссылка открыта в новой вкладке');
    });
  });

  it('injects CSP into fragments that have a body but no html element', () => {
    const out = injectPreviewCsp('<body><p>hi</p></body>');
    expect(out).toContain('Content-Security-Policy');
    expect(out.indexOf('Content-Security-Policy')).toBeLessThan(out.indexOf('<body>'));
    expect(out).toContain('<body><p>hi</p></body>');
  });

  it('injects CSP into an html document without a head element', () => {
    const out = injectPreviewCsp('<html><body>x</body></html>');
    expect(out).toMatch(/<html[^>]*><head><meta http-equiv="Content-Security-Policy"/);
  });

  it('prepends CSP before leading stream text so it lands in the implicit head', () => {
    const out = injectPreviewCsp(
      'Generating mockup...\n<!DOCTYPE html><html><head></head><body>x</body></html>',
    );
    expect(out.startsWith('<meta http-equiv="Content-Security-Policy"')).toBe(true);
    expect(out).toContain('Generating mockup...');
  });

  it('does not confuse a header element with the document head', () => {
    const out = injectPreviewCsp('<html><body><header>H</header></body></html>');
    expect(out).toMatch(/<html><head><meta http-equiv="Content-Security-Policy"[^>]*><\/head><body><header>H<\/header>/);
  });

  it('injects CSP into a partial doctype document before its head arrives', () => {
    const out = injectPreviewCsp('<!DOCTYPE html><html lang="en"><main>x</main></html>');
    expect(out).toMatch(
      /<html lang="en"><head><meta http-equiv="Content-Security-Policy"/,
    );
  });

  it('only lets _blank links bypass the navigation guard', () => {
    expect(NAVIGATION_GUARD).toContain("target === '_blank'");
    expect(NAVIGATION_GUARD).not.toContain("link.getAttribute('target')) { return; }");
  });

  it('switches pages for .html links with query/hash and maps index to home', async () => {
    useAppStore.setState({
      currentCode: '<html>home</html>',
      pages: [
        {
          id: 1,
          project_id: 1,
          slug: 'home',
          title: 'Home',
          html: '<html>home</html>',
          order: 0,
          is_home: true,
        },
        {
          id: 2,
          project_id: 1,
          slug: 'about',
          title: 'About',
          html: '<html>about</html>',
          order: 1,
          is_home: false,
        },
      ],
      activePageSlug: 'home',
      dirtyPages: [],
    });
    render(<PreviewPanel />);

    postFromPreview({ type: 'purl:navigation', href: 'about.html?x=1#team', blocked: true }, '*');
    await waitFor(() => expect(useAppStore.getState().activePageSlug).toBe('about'));
    expect(useAppStore.getState().currentCode).toBe('<html>about</html>');

    postFromPreview({ type: 'purl:navigation', href: '/index.html', blocked: true }, '*');
    await waitFor(() => expect(useAppStore.getState().activePageSlug).toBe('home'));
    expect(useAppStore.getState().currentCode).toBe('<html>home</html>');
    expect(toast).not.toHaveBeenCalled();

    useAppStore.setState({ pages: [], activePageSlug: null, dirtyPages: [] });
  });

  it('ignores navigation reports with a non-string href', () => {
    useAppStore.setState({ currentCode: '<html></html>' });
    render(<PreviewPanel />);

    postFromPreview({ type: 'purl:navigation', href: 123, blocked: true }, '*');
    postFromPreview({ type: 'purl:navigation' }, '*');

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

});

const postPreviewError = (message: unknown, extra: Record<string, unknown> = {}) => {
  postFromPreview({ type: 'purl:preview-error', message, ...extra }, '*');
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
    postFromPreview({ type: 'purl:preview-error' }, '*');
    postFromPreview({ type: 'purl:preview-error', message: 42 }, '*');
    postFromPreview({ type: 'purl:preview-error', message: '   ' }, '*');
    postFromPreview({ type: 'unrelated', message: 'boom' }, '*');
    postFromPreview(null, '*');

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