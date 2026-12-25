import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ChangeEvent,
  type KeyboardEvent,
} from 'react';
import { PrismLight as SyntaxHighlighter } from 'react-syntax-highlighter';
import markup from 'react-syntax-highlighter/dist/esm/languages/prism/markup';
import {
  ClipboardIcon,
  ArrowDownTrayIcon,
  BoltIcon,
  CodeBracketIcon,
  MagnifyingGlassIcon,
  ChevronUpIcon,
  ChevronDownIcon,
  XMarkIcon,
  PencilSquareIcon,
  CheckIcon,
  ArrowUturnLeftIcon,
  ArrowUturnRightIcon,
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';
import { useAppStore } from '../store/appStore';
import { exportProjectArchive, exportReactProject, saveProjectVersion } from '../services/api';
import type { ExportFormat } from '../types';
import type { TranslationKey } from '../i18n';
import { openInStackBlitz } from '../services/stackblitz';
import { useT } from '../i18n';
import { clampMatchIndex, findMatches, nextMatchIndex, prevMatchIndex } from '../utils/findMatches';

// Register only the markup grammar — it covers HTML (alias) and keeps the
// lazily-loaded CodePanel chunk far smaller than the full Prism bundle.
SyntaxHighlighter.registerLanguage('markup', markup);

// Warm "darkroom" token palette for Prism — safelight-warm, no cold blues or
// purples. The container background is forced by .syntax-highlighter-override,
// so the theme only carries token colors. All values clear 4.5:1 on surface-900.
const darkroomPrismTheme = {
  'code[class*="language-"]': { color: '#D9D4CB', background: 'transparent' },
  'pre[class*="language-"]': { color: '#D9D4CB', background: 'transparent' },
  comment: { color: '#857F74' },
  prolog: { color: '#857F74' },
  doctype: { color: '#857F74' },
  cdata: { color: '#857F74' },
  punctuation: { color: '#8F897E' },
  property: { color: '#F1EDE6' },
  tag: { color: '#FFB3A5' },
  boolean: { color: '#E8B34B' },
  number: { color: '#E8B34B' },
  constant: { color: '#E8B34B' },
  symbol: { color: '#E8B34B' },
  deleted: { color: '#F2555A' },
  selector: { color: '#E8B34B' },
  'attr-name': { color: '#E8B34B' },
  string: { color: '#A9B465' },
  char: { color: '#A9B465' },
  builtin: { color: '#F1EDE6' },
  inserted: { color: '#4CB05E' },
  operator: { color: '#8F897E' },
  entity: { color: '#FFB3A5' },
  url: { color: '#A9B465' },
  variable: { color: '#F1EDE6' },
  atrule: { color: '#E8B34B' },
  'attr-value': { color: '#A9B465' },
  function: { color: '#F1EDE6' },
  'class-name': { color: '#F1EDE6' },
  keyword: { color: '#FFB3A5' },
  regex: { color: '#E0A03E' },
  important: { color: '#FFB3A5', fontWeight: 'bold' },
  bold: { fontWeight: 'bold' },
  italic: { fontStyle: 'italic' },
  namespace: { color: '#8F897E' },
};

// --- Find-in-code highlighting -------------------------------------------
//
// Visual emphasis uses the CSS Custom Highlight API: matches are painted over
// the *existing* syntax-highlighter text via ::highlight() pseudo-elements,
// so no tags are injected and the highlighted markup is never re-rendered.
// The API is feature-detected — where it is missing (e.g. jsdom, older
// engines) the bar still works and simply scrolls to the active match.

const HIGHLIGHT_ALL = 'purl-code-search';
const HIGHLIGHT_ACTIVE = 'purl-code-search-active';

interface HighlightRegistryLike {
  set(name: string, value: unknown): void;
  delete(name: string): void;
}

type HighlightConstructor = new (...ranges: Range[]) => unknown;

function getHighlightRegistry(): HighlightRegistryLike | undefined {
  const css = (globalThis as unknown as { CSS?: { highlights?: HighlightRegistryLike } }).CSS;
  return css?.highlights;
}

function getHighlightConstructor(): HighlightConstructor | undefined {
  return (globalThis as unknown as { Highlight?: HighlightConstructor }).Highlight;
}

const CAN_HIGHLIGHT = Boolean(getHighlightRegistry() && getHighlightConstructor());

const HIGHLIGHT_STYLES = `::highlight(${HIGHLIGHT_ALL}) { background-color: rgba(240, 106, 82, 0.2); }
::highlight(${HIGHLIGHT_ACTIVE}) { background-color: rgba(240, 106, 82, 0.52); }`;

interface TextSpan {
  node: Text;
  start: number;
  end: number;
}

// Concatenate the rendered text nodes in document order and remember each
// node's offset, so source-level match offsets can be mapped back onto ranges.
// Line-number gutters are skipped: they are chrome, not code.
function collectTextSpans(root: Node): TextSpan[] {
  const spans: TextSpan[] = [];
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let offset = 0;
  let current = walker.nextNode();
  while (current) {
    const node = current as Text;
    const isGutter = node.parentElement?.classList.contains('react-syntax-highlighter-line-number');
    const value = node.nodeValue ?? '';
    if (!isGutter && value.length > 0) {
      spans.push({ node, start: offset, end: offset + value.length });
      offset += value.length;
    }
    current = walker.nextNode();
  }
  return spans;
}

function rangeForMatch(spans: TextSpan[], start: number, end: number): Range | null {
  const startSpan = spans.find((span) => start >= span.start && start < span.end);
  const endSpan = spans.find((span) => end > span.start && end <= span.end);
  if (!startSpan || !endSpan) return null;
  const range = document.createRange();
  range.setStart(startSpan.node, start - startSpan.start);
  range.setEnd(endSpan.node, end - endSpan.start);
  return range;
}

// Nudge the scroll container so the active match sits inside the viewport,
// with a little breathing room. jsdom returns zeroed rects — nothing moves.
function revealRange(container: HTMLElement, range: Range): void {
  // Some engines (notably jsdom) do not implement Range#getBoundingClientRect.
  if (typeof range.getBoundingClientRect !== 'function') return;
  const rect = range.getBoundingClientRect();
  if (rect.top === 0 && rect.bottom === 0 && rect.height === 0) return;
  const view = container.getBoundingClientRect();
  const margin = 48;
  if (rect.top < view.top + margin) {
    container.scrollTop -= view.top + margin - rect.top;
  } else if (rect.bottom > view.bottom - margin) {
    container.scrollTop += rect.bottom - (view.bottom - margin);
  }
}

const findNavClass =
  'w-6 h-6 flex items-center justify-center rounded text-surface-400 hover:text-surface-100 hover:bg-surface-700 transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98]';

// Turn a project name into a filesystem-friendly slug: lowercase, every run of
// non-alphanumerics becomes a single dash, then leading/trailing dashes are
// trimmed. Names that slugify to nothing (e.g. all non-Latin) fall back to App.
function slugifyProjectName(name: string): string {
  const slug = name
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/-+/g, '-')
    .replace(/^-+|-+$/g, '');
  return slug || 'App';
}

const EXPORT_FORMATS: { value: ExportFormat; labelKey: TranslationKey }[] = [
  { value: 'html', labelKey: 'code.formatHtml' },
  { value: 'react', labelKey: 'code.formatReact' },
  { value: 'vue', labelKey: 'code.formatVue' },
  { value: 'svelte', labelKey: 'code.formatSvelte' },
  { value: 'astro', labelKey: 'code.formatAstro' },
  { value: 'tailwind', labelKey: 'code.formatTailwind' },
  { value: 'figma', labelKey: 'code.formatFigma' },
];

export default function CodePanel() {
  const {
    currentCode,
    currentProject,
    selectedModel,
    designSystem,
    editMode,
    setEditMode,
    setCodeDirty,
    setCurrentCode,
    commitCode,
    undoCode,
    redoCode,
    codeHistory,
    codeHistoryIndex,
    activePageSlug,
    pages,
    upsertPage,
  } = useAppStore();
  const { t } = useT();

  const [searchOpen, setSearchOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [activeIndex, setActiveIndex] = useState(0);
  const [exporting, setExporting] = useState(false);
  const [exportMenuOpen, setExportMenuOpen] = useState(false);
  const [forceExport, setForceExport] = useState(false);
  const [exportingFormat, setExportingFormat] = useState<ExportFormat | null>(null);
  const [draft, setDraft] = useState(currentCode);
  const [savingVersion, setSavingVersion] = useState(false);

  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const toggleRef = useRef<HTMLButtonElement>(null);
  const draftTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    if (!editMode) setDraft(currentCode);
  }, [currentCode, editMode]);

  useEffect(() => {
    return () => {
      if (draftTimerRef.current) clearTimeout(draftTimerRef.current);
    };
  }, []);

  useEffect(() => {
    if (!exportMenuOpen) return;
    const handleMouseDown = (event: MouseEvent) => {
      if ((event.target as Element | null)?.closest('[data-export-menu]')) return;
      setExportMenuOpen(false);
    };
    const handleKeyDown = (event: globalThis.KeyboardEvent) => {
      if (event.key === 'Escape') setExportMenuOpen(false);
    };
    document.addEventListener('mousedown', handleMouseDown);
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('mousedown', handleMouseDown);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [exportMenuOpen]);

  const flushDraft = useCallback(
    (value: string) => {
      setCurrentCode(value, { history: false });
      if (activePageSlug) {
        const page = pages.find((item) => item.slug === activePageSlug);
        if (page) upsertPage({ ...page, html: value });
      }
    },
    [setCurrentCode, activePageSlug, pages, upsertPage],
  );

  const handleDraftChange = useCallback(
    (value: string) => {
      setDraft(value);
      setCodeDirty(true);
      if (draftTimerRef.current) clearTimeout(draftTimerRef.current);
      draftTimerRef.current = setTimeout(() => flushDraft(value), 300);
    },
    [flushDraft, setCodeDirty],
  );

  const handleSaveVersion = useCallback(async () => {
    if (!currentProject || savingVersion) return;
    setSavingVersion(true);
    try {
      flushDraft(draft);
      commitCode(draft);
      await saveProjectVersion(currentProject.id, draft, t('code.manualEditMessage'));
      setCodeDirty(false);
      toast.success(t('code.versionSaved'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('code.saveFailed'));
    } finally {
      setSavingVersion(false);
    }
  }, [currentProject, savingVersion, draft, flushDraft, commitCode, setCodeDirty, t]);

  const handleToggleEdit = useCallback(() => {
    if (editMode) {
      if (draftTimerRef.current) clearTimeout(draftTimerRef.current);
      flushDraft(draft);
      commitCode(draft);
      setEditMode(false);
    } else {
      setDraft(currentCode);
      setEditMode(true);
    }
  }, [editMode, draft, flushDraft, commitCode, currentCode, setEditMode]);

  const handleUndo = useCallback(() => {
    undoCode();
    setDraft(useAppStore.getState().currentCode);
  }, [undoCode]);

  const handleRedo = useCallback(() => {
    redoCode();
    setDraft(useAppStore.getState().currentCode);
  }, [redoCode]);

  const handleExportFormat = useCallback(
    async (format: ExportFormat) => {
      if (!currentCode || exportingFormat) return;
      setExportingFormat(format);
      setExportMenuOpen(false);
      try {
        const { blob, verified } = await exportProjectArchive(
          currentCode,
          format,
          designSystem,
          selectedModel,
          { force: forceExport, projectId: currentProject?.id ?? null },
        );
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${slugifyProjectName(currentProject?.name ?? '')}-${format}.zip`;
        a.click();
        URL.revokeObjectURL(url);
        toast.success(verified ? t('code.exportDone') : t('code.exportDoneUnverified'));
      } catch (err) {
        toast.error(err instanceof Error ? err.message : t('code.reactError'));
      } finally {
        setExportingFormat(null);
      }
    },
    [currentCode, exportingFormat, designSystem, selectedModel, currentProject, forceExport, t],
  );

  const matches = useMemo(() => findMatches(currentCode, query), [currentCode, query]);
  const total = matches.length;
  // The code streams and shrinks between iterations; never trust the stored
  // index — clamp it against the current match count on every render.
  const safeActive = clampMatchIndex(activeIndex, total);

  // Keep the stored index tidy when the match count drops below it.
  useEffect(() => {
    setActiveIndex((index) => clampMatchIndex(index, total));
  }, [total]);

  // Opening the bar moves focus into the input.
  useEffect(() => {
    if (searchOpen) inputRef.current?.focus();
  }, [searchOpen]);

  // No code means no find bar — the toolbar toggle is disabled in that state.
  useEffect(() => {
    if (!currentCode) setSearchOpen(false);
  }, [currentCode]);

  useEffect(() => {
    const registry = getHighlightRegistry();
    const HighlightCtor = getHighlightConstructor();
    const clear = () => {
      registry?.delete(HIGHLIGHT_ALL);
      registry?.delete(HIGHLIGHT_ACTIVE);
    };

    if (!searchOpen || total === 0) {
      clear();
      return;
    }

    const container = scrollRef.current;
    if (!container) {
      clear();
      return;
    }

    // The code element excludes the line-number gutter; fall back to the
    // container (e.g. the test double) when it is not present.
    const root = container.querySelector('code[class*="language-"]') ?? container;
    const spans = collectTextSpans(root);
    const ranges = matches
      .map((match) => rangeForMatch(spans, match.start, match.end))
      .filter((range): range is Range => range !== null);

    const activeRange = ranges[safeActive];
    if (activeRange) revealRange(container, activeRange);

    if (!registry || !HighlightCtor || ranges.length === 0) {
      clear();
      return;
    }

    try {
      registry.set(HIGHLIGHT_ALL, new HighlightCtor(...ranges));
      if (activeRange) registry.set(HIGHLIGHT_ACTIVE, new HighlightCtor(activeRange));
    } catch {
      clear();
    }

    return clear;
  }, [searchOpen, total, matches, safeActive]);

  const handleCopy = useCallback(async () => {
    if (!currentCode) return;
    try {
      await navigator.clipboard.writeText(currentCode);
      toast.success(t('code.copied'));
    } catch {
      toast.error(t('code.copyFailed'));
    }
  }, [currentCode, t]);

  const handleDownload = useCallback(() => {
    if (!currentCode) return;
    const blob = new Blob([currentCode], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'index.html';
    a.click();
    URL.revokeObjectURL(url);
    toast.success(t('code.downloadStarted'));
  }, [currentCode, t]);

  const handleExportReact = useCallback(async () => {
    if (!currentCode || exporting) return;
    setExporting(true);
    try {
      const blob = await exportReactProject(currentCode, selectedModel);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${slugifyProjectName(currentProject?.name ?? '')}.zip`;
      a.click();
      URL.revokeObjectURL(url);
      toast.success(t('code.reactDone'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('code.reactError'));
    } finally {
      setExporting(false);
    }
  }, [currentCode, exporting, selectedModel, currentProject, t]);

  const handleOpenStackBlitz = useCallback(() => {
    if (!currentCode) return;
    // A form POST to StackBlitz opens a new tab synchronously, so it keeps the
    // click's user gesture and is not treated as a popup.
    openInStackBlitz(currentCode, currentProject?.name);
  }, [currentCode, currentProject]);

  const closeSearch = useCallback(() => {
    setSearchOpen(false);
    // Return focus to the control that owns the bar.
    toggleRef.current?.focus();
  }, []);

  const handleToggleSearch = useCallback(() => {
    setSearchOpen((open) => !open);
  }, []);

  // Open the find bar (or re-focus it). Shared by the toolbar toggle, the
  // Ctrl/Cmd+F shortcut and the command palette's `purl:open-find` event.
  const openFind = useCallback(() => {
    if (!currentCode) return;
    setSearchOpen(true);
    // When the bar is already mounted, focus and select so typing replaces the
    // previous query; on a fresh open the mount effect below focuses the input.
    inputRef.current?.focus();
    inputRef.current?.select();
  }, [currentCode]);

  // Ctrl/Cmd+F opens find from anywhere on the page; the command palette
  // dispatches a `purl:open-find` window event for the same action.
  useEffect(() => {
    const handleKeyDown = (event: globalThis.KeyboardEvent) => {
      if (
        (event.ctrlKey || event.metaKey) &&
        !event.altKey &&
        !event.shiftKey &&
        event.key.toLowerCase() === 'f'
      ) {
        // No code means no find bar — leave the browser's own find alone.
        if (!currentCode) return;
        event.preventDefault();
        openFind();
      }
    };
    const handleOpenFind = () => openFind();
    document.addEventListener('keydown', handleKeyDown);
    window.addEventListener('purl:open-find', handleOpenFind);
    return () => {
      document.removeEventListener('keydown', handleKeyDown);
      window.removeEventListener('purl:open-find', handleOpenFind);
    };
  }, [currentCode, openFind]);

  useEffect(() => {
    if (!editMode) return;
    const handleSave = (event: globalThis.KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 's') {
        event.preventDefault();
        void handleSaveVersion();
      }
    };
    document.addEventListener('keydown', handleSave);
    return () => document.removeEventListener('keydown', handleSave);
  }, [editMode, handleSaveVersion]);

  useEffect(() => {
    const handleHistoryKey = (event: globalThis.KeyboardEvent) => {
      if (!(event.ctrlKey || event.metaKey) || event.altKey) return;
      const target = event.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.isContentEditable)
      ) {
        return;
      }
      const key = event.key.toLowerCase();
      if (key === 'z') {
        event.preventDefault();
        if (event.shiftKey) handleRedo();
        else handleUndo();
      } else if (key === 'y') {
        event.preventDefault();
        handleRedo();
      }
    };
    document.addEventListener('keydown', handleHistoryKey);
    return () => document.removeEventListener('keydown', handleHistoryKey);
  }, [handleUndo, handleRedo]);

  const goToNext = useCallback(() => {
    setActiveIndex((index) => nextMatchIndex(clampMatchIndex(index, total), total));
  }, [total]);

  const goToPrev = useCallback(() => {
    setActiveIndex((index) => prevMatchIndex(clampMatchIndex(index, total), total));
  }, [total]);

  const handleQueryChange = (event: ChangeEvent<HTMLInputElement>) => {
    setQuery(event.target.value);
    setActiveIndex(0);
  };

  const handleInputKeyDown = (event: KeyboardEvent<HTMLInputElement>) => {
    if (event.key === 'Enter') {
      event.preventDefault();
      if (event.shiftKey) goToPrev();
      else goToNext();
    }
  };

  const handleBarKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    if (event.key === 'Escape') {
      event.preventDefault();
      event.stopPropagation();
      closeSearch();
    }
  };

  const counterLabel =
    query && total === 0
      ? t('code.searchNoResults')
      : t('code.searchCount', { current: total ? safeActive + 1 : 0, total });

  return (
    <div className="relative h-full animate-fade-in">
      <div className="absolute inset-0 bg-surface-900 border border-line rounded-xl overflow-hidden">
        {currentCode && editMode ? (
          <textarea
            data-testid="code-editor"
            aria-label={t('code.editorAria')}
            value={draft}
            onChange={(event) => handleDraftChange(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Tab') {
                event.preventDefault();
                const target = event.currentTarget;
                const start = target.selectionStart;
                const end = target.selectionEnd;
                const next = `${draft.slice(0, start)}  ${draft.slice(end)}`;
                handleDraftChange(next);
                requestAnimationFrame(() => {
                  target.selectionStart = target.selectionEnd = start + 2;
                });
              }
            }}
            spellCheck={false}
            autoComplete="off"
            className="absolute inset-0 w-full h-full resize-none bg-surface-900 text-surface-200 font-mono text-[13px] leading-relaxed p-4 outline-none focus-ring"
          />
        ) : currentCode ? (
          <div
            ref={scrollRef}
            role="region"
            aria-label={t('code.regionAria')}
            tabIndex={0}
            className="absolute inset-0 overflow-auto syntax-highlighter-override focus-ring"
          >
            <SyntaxHighlighter
              language="html"
              style={darkroomPrismTheme}
              showLineNumbers
              wrapLines
              customStyle={{
                margin: 0,
                borderRadius: 0,
                minHeight: '100%',
                fontSize: '13px',
                lineHeight: '1.6',
              }}
            >
              {currentCode}
            </SyntaxHighlighter>
          </div>
        ) : (
          <div className="absolute inset-0 flex items-center justify-center bg-surface-900">
            <div className="text-center">
              <CodeBracketIcon className="w-10 h-10 text-surface-700 mx-auto mb-3" />
              <p className="text-surface-400 text-sm">{t('code.empty')}</p>
            </div>
          </div>
        )}

        {searchOpen && (
          <>
            {CAN_HIGHLIGHT && <style>{HIGHLIGHT_STYLES}</style>}
            <div
              role="search"
              onKeyDown={handleBarKeyDown}
              className="absolute top-3 left-3 z-20 flex items-center gap-1 rounded-lg bg-surface-800 border border-line shadow-overlay px-2 py-1 animate-fade-in transition-shadow focus-within:border-primary-500/60 focus-within:ring-2 focus-within:ring-primary-500/30"
            >
              <input
                ref={inputRef}
                type="text"
                value={query}
                onChange={handleQueryChange}
                onKeyDown={handleInputKeyDown}
                placeholder={t('code.searchPlaceholder')}
                aria-label={t('code.searchPlaceholder')}
                spellCheck={false}
                autoComplete="off"
                className="h-6 w-40 bg-transparent text-xs text-surface-100 placeholder:text-surface-500 outline-none"
              />
              <span
                aria-live="polite"
                className={`exposure-label px-1 whitespace-nowrap ${
                  query && total === 0 ? 'text-surface-400' : 'text-surface-500'
                }`}
              >
                {counterLabel}
              </span>
              <button
                type="button"
                onClick={goToPrev}
                disabled={total === 0}
                title={t('code.searchPrev')}
                aria-label={t('code.searchPrev')}
                className={findNavClass}
              >
                <ChevronUpIcon className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={goToNext}
                disabled={total === 0}
                title={t('code.searchNext')}
                aria-label={t('code.searchNext')}
                className={findNavClass}
              >
                <ChevronDownIcon className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={closeSearch}
                title={t('code.searchClose')}
                aria-label={t('code.searchClose')}
                className={findNavClass}
              >
                <XMarkIcon className="w-3.5 h-3.5" />
              </button>
            </div>
          </>
        )}

        <div className="absolute top-3 right-3 z-10 flex items-center gap-1">
          <button
            type="button"
            onClick={handleUndo}
            disabled={codeHistoryIndex <= 0}
            title={t('code.undoTitle')}
            aria-label={t('code.undoTitle')}
            className="w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border border-line text-surface-400 shadow-overlay hover:text-surface-100 hover:border-line-strong transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98]"
          >
            <ArrowUturnLeftIcon className="w-4 h-4" />
          </button>
          <button
            type="button"
            onClick={handleRedo}
            disabled={codeHistoryIndex >= codeHistory.length - 1}
            title={t('code.redoTitle')}
            aria-label={t('code.redoTitle')}
            className="w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border border-line text-surface-400 shadow-overlay hover:text-surface-100 hover:border-line-strong transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98]"
          >
            <ArrowUturnRightIcon className="w-4 h-4" />
          </button>
          <button
            type="button"
            onClick={handleToggleEdit}
            disabled={!currentCode}
            aria-pressed={editMode}
            title={editMode ? t('code.editDone') : t('code.editTitle')}
            aria-label={editMode ? t('code.editDone') : t('code.editTitle')}
            className={`w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border shadow-overlay transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98] ${
              editMode
                ? 'text-primary-400 border-primary-500/40'
                : 'border-line text-surface-400 hover:text-surface-100 hover:border-line-strong'
            }`}
          >
            {editMode ? (
              <CheckIcon className="w-4 h-4" />
            ) : (
              <PencilSquareIcon className="w-4 h-4" />
            )}
          </button>
          {editMode && (
            <button
              type="button"
              onClick={() => void handleSaveVersion()}
              disabled={!currentProject || savingVersion}
              title={t('code.saveVersion')}
              aria-label={t('code.saveVersion')}
              className="w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border border-line text-surface-400 shadow-overlay hover:text-surface-100 hover:border-line-strong transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98]"
            >
              <ArrowDownTrayIcon className="w-4 h-4" />
            </button>
          )}
          <div className="relative" data-export-menu>
            <button
              type="button"
              onClick={() => setExportMenuOpen((open) => !open)}
              disabled={!currentCode || exportingFormat !== null}
              aria-expanded={exportMenuOpen}
              title={t('code.exportMenu')}
              aria-label={t('code.exportMenu')}
              className="w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border border-line text-surface-400 shadow-overlay hover:text-surface-100 hover:border-line-strong transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98]"
            >
              {exportingFormat ? (
                <span
                  className="w-3.5 h-3.5 rounded-full border-2 border-current border-t-transparent animate-spin"
                  aria-hidden="true"
                />
              ) : (
                <ArrowDownTrayIcon className="w-4 h-4" />
              )}
            </button>
            {exportMenuOpen && (
              <div
                role="menu"
                className="absolute right-0 mt-1 w-44 rounded-lg bg-surface-800 border border-line shadow-overlay py-1 z-30"
              >
                <label className="flex items-center gap-2 px-3 py-1.5 text-[11px] text-surface-400 border-b border-line">
                  <input
                    type="checkbox"
                    checked={forceExport}
                    onChange={(event) => setForceExport(event.target.checked)}
                    className="accent-primary-500"
                  />
                  {t('code.forceExport')}
                </label>
                {EXPORT_FORMATS.map((format) => (
                  <button
                    key={format.value}
                    type="button"
                    role="menuitem"
                    onClick={() => void handleExportFormat(format.value)}
                    className="w-full text-left px-3 py-1.5 text-xs text-surface-200 hover:bg-surface-700 hover:text-surface-100 focus-ring"
                  >
                    {t(format.labelKey)}
                  </button>
                ))}
              </div>
            )}
          </div>
          <button
            ref={toggleRef}
            type="button"
            onClick={handleToggleSearch}
            disabled={!currentCode}
            aria-pressed={searchOpen}
            title={t('code.searchTitle')}
            aria-label={t('code.searchTitle')}
            className={`w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border shadow-overlay transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98] ${
              searchOpen
                ? 'text-primary-400 border-primary-500/40'
                : 'border-line text-surface-400 hover:text-surface-100 hover:border-line-strong'
            }`}
          >
            <MagnifyingGlassIcon className="w-4 h-4" />
          </button>
          <button
            onClick={handleCopy}
            disabled={!currentCode}
            title={t('code.copyTitle')}
            aria-label={t('code.copyTitle')}
            className="w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border border-line text-surface-400 shadow-overlay hover:text-surface-100 hover:border-line-strong transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98]"
          >
            <ClipboardIcon className="w-4 h-4" />
          </button>
          <button
            onClick={handleDownload}
            disabled={!currentCode}
            title={t('code.downloadTitle')}
            aria-label={t('code.downloadTitle')}
            className="w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border border-line text-surface-400 shadow-overlay hover:text-surface-100 hover:border-line-strong transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98]"
          >
            <ArrowDownTrayIcon className="w-4 h-4" />
          </button>
          <button
            onClick={handleOpenStackBlitz}
            disabled={!currentCode}
            title={t('code.stackblitzTitle')}
            aria-label={t('code.stackblitzTitle')}
            className="w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border border-line text-surface-400 shadow-overlay hover:text-surface-100 hover:border-line-strong transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98]"
          >
            <BoltIcon className="w-4 h-4" />
          </button>
          <button
            onClick={handleExportReact}
            disabled={!currentCode || exporting}
            title={t('code.reactTitle')}
            aria-label={t('code.reactTitle')}
            className="w-8 h-8 flex items-center justify-center rounded-md bg-surface-800 border border-line text-surface-400 shadow-overlay hover:text-surface-100 hover:border-line-strong transition-colors disabled:opacity-30 disabled:cursor-not-allowed focus-ring active:scale-[0.98]"
          >
            {exporting ? (
              <span
                className="w-3.5 h-3.5 rounded-full border-2 border-current border-t-transparent animate-spin"
                aria-hidden="true"
              />
            ) : (
              <CodeBracketIcon className="w-4 h-4" />
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
