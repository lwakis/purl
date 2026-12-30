import {
  useCallback,
  useDeferredValue,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ChangeEvent,
  type KeyboardEvent,
  type UIEvent,
} from 'react';
import { PrismLight as SyntaxHighlighter } from 'react-syntax-highlighter';
import markup from 'react-syntax-highlighter/dist/esm/languages/prism/markup';
import {
  ClipboardIcon,
  ArrowDownTrayIcon,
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
import { exportProjectArchive, saveProjectVersion } from '../services/api';
import type { ExportFormat } from '../types';
import type { TranslationKey } from '../i18n';
import { useT } from '../i18n';
import { BRAND_COLORS } from '../theme';
import { slugifyProjectName } from '../utils/slugify';
import { downloadBlob } from '../utils/download';
import { clampMatchIndex, findMatches, nextMatchIndex, prevMatchIndex } from '../utils/findMatches';

// Register only the markup grammar — it covers HTML (alias) and keeps the
// lazily-loaded CodePanel chunk far smaller than the full Prism bundle.
SyntaxHighlighter.registerLanguage('markup', markup);

// Warm "darkroom" token palette for Prism — safelight-warm, no cold blues or
// purples. The container background is forced by .syntax-highlighter-override,
// so the theme only carries token colors. All values clear 4.5:1 on surface-900.
const SYNTAX_COLORS = {
  base: '#D9D4CB',
  comment: '#857F74',
  punctuation: '#8F897E',
  text: BRAND_COLORS.text,
  tag: '#FFB3A5',
  amber: '#E8B34B',
  green: '#A9B465',
  inserted: '#4CB05E',
  regex: '#E0A03E',
  error: BRAND_COLORS.error,
} as const;

const darkroomPrismTheme = {
  'code[class*="language-"]': { color: SYNTAX_COLORS.base, background: 'transparent' },
  'pre[class*="language-"]': { color: SYNTAX_COLORS.base, background: 'transparent' },
  comment: { color: SYNTAX_COLORS.comment },
  prolog: { color: SYNTAX_COLORS.comment },
  doctype: { color: SYNTAX_COLORS.comment },
  cdata: { color: SYNTAX_COLORS.comment },
  punctuation: { color: SYNTAX_COLORS.punctuation },
  property: { color: SYNTAX_COLORS.text },
  tag: { color: SYNTAX_COLORS.tag },
  boolean: { color: SYNTAX_COLORS.amber },
  number: { color: SYNTAX_COLORS.amber },
  constant: { color: SYNTAX_COLORS.amber },
  symbol: { color: SYNTAX_COLORS.amber },
  deleted: { color: SYNTAX_COLORS.error },
  selector: { color: SYNTAX_COLORS.amber },
  'attr-name': { color: SYNTAX_COLORS.amber },
  string: { color: SYNTAX_COLORS.green },
  char: { color: SYNTAX_COLORS.green },
  builtin: { color: SYNTAX_COLORS.text },
  inserted: { color: SYNTAX_COLORS.inserted },
  operator: { color: SYNTAX_COLORS.punctuation },
  entity: { color: SYNTAX_COLORS.tag },
  url: { color: SYNTAX_COLORS.green },
  variable: { color: SYNTAX_COLORS.text },
  atrule: { color: SYNTAX_COLORS.amber },
  'attr-value': { color: SYNTAX_COLORS.green },
  function: { color: SYNTAX_COLORS.text },
  'class-name': { color: SYNTAX_COLORS.text },
  keyword: { color: SYNTAX_COLORS.tag },
  regex: { color: SYNTAX_COLORS.regex },
  important: { color: SYNTAX_COLORS.tag, fontWeight: 'bold' },
  bold: { fontWeight: 'bold' },
  italic: { fontStyle: 'italic' },
  namespace: { color: SYNTAX_COLORS.punctuation },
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

const EXPORT_FORMATS: { value: ExportFormat; labelKey: TranslationKey }[] = [
  { value: 'html', labelKey: 'code.formatHtml' },
  { value: 'figma', labelKey: 'code.formatFigma' },
  { value: 'tailwind', labelKey: 'code.formatTailwind' },
  { value: 'react', labelKey: 'code.formatReact' },
  { value: 'vue', labelKey: 'code.formatVue' },
  { value: 'svelte', labelKey: 'code.formatSvelte' },
  { value: 'astro', labelKey: 'code.formatAstro' },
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
  const [exportMenuOpen, setExportMenuOpen] = useState(false);
  const [exportingFormat, setExportingFormat] = useState<ExportFormat | null>(null);
  const [draft, setDraft] = useState(currentCode);
  const deferredDraft = useDeferredValue(draft);
  const [savingVersion, setSavingVersion] = useState(false);

  const scrollRef = useRef<HTMLDivElement>(null);
  const highlightRef = useRef<HTMLDivElement>(null);
  const gutterRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const toggleRef = useRef<HTMLButtonElement>(null);
  const draftTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const draftRef = useRef(draft);
  const selfFlushedRef = useRef<string | null>(null);

  useEffect(() => {
    draftRef.current = draft;
  }, [draft]);

  // Keep the editor in sync when code changes from outside the textarea (page
  // switch, generation, undo/redo). Own debounced flushes are ignored so a
  // newer draft is never clobbered by the value that was just flushed.
  useEffect(() => {
    if (currentCode === selfFlushedRef.current) {
      selfFlushedRef.current = null;
      return;
    }
    if (draftTimerRef.current) {
      clearTimeout(draftTimerRef.current);
      draftTimerRef.current = null;
    }
    setDraft(currentCode);
    draftRef.current = currentCode;
  }, [currentCode]);

  useEffect(() => {
    return () => {
      if (!draftTimerRef.current) return;
      clearTimeout(draftTimerRef.current);
      draftTimerRef.current = null;
      const store = useAppStore.getState();
      if (!store.editMode || store.currentCode === draftRef.current) return;
      store.setCurrentCode(draftRef.current, { history: false });
      if (store.activePageSlug) {
        const page = store.pages.find((item) => item.slug === store.activePageSlug);
        if (page) store.upsertPage({ ...page, html: draftRef.current });
      }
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
      if (draftTimerRef.current) {
        clearTimeout(draftTimerRef.current);
        draftTimerRef.current = null;
      }
      const previous = useAppStore.getState().currentCode;
      setCurrentCode(value, { history: false });
      selfFlushedRef.current = previous === value ? null : value;
      draftRef.current = value;
      if (activePageSlug) {
        const page = pages.find((item) => item.slug === activePageSlug);
        if (page) upsertPage({ ...page, html: value });
      }
    },
    [setCurrentCode, activePageSlug, pages, upsertPage],
  );

  const handleDraftChange = useCallback(
    (value: string) => {
      draftRef.current = value;
      setDraft(value);
      setCodeDirty(true);
      if (draftTimerRef.current) clearTimeout(draftTimerRef.current);
      draftTimerRef.current = setTimeout(() => {
        draftTimerRef.current = null;
        flushDraft(value);
      }, 300);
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
      if (draftTimerRef.current) {
        clearTimeout(draftTimerRef.current);
        draftTimerRef.current = null;
      }
      selfFlushedRef.current = null;
      draftRef.current = currentCode;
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
          { projectId: currentProject?.id ?? null },
        );
        downloadBlob(
          blob,
          `${slugifyProjectName(currentProject?.name ?? '', 'App')}-${format}.zip`,
        );
        toast.success(verified ? t('code.exportDone') : t('code.exportDoneUnverified'));
      } catch (err) {
        toast.error(err instanceof Error ? err.message : t('code.reactError'));
      } finally {
        setExportingFormat(null);
      }
    },
    [currentCode, exportingFormat, designSystem, selectedModel, currentProject, t],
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

  const syncEditScroll = useCallback((event: UIEvent<HTMLTextAreaElement>) => {
    const target = event.currentTarget;
    if (highlightRef.current) {
      highlightRef.current.scrollTop = target.scrollTop;
      highlightRef.current.scrollLeft = target.scrollLeft;
    }
    if (gutterRef.current) {
      gutterRef.current.scrollTop = target.scrollTop;
    }
  }, []);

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
          <div className="absolute inset-0 overflow-hidden bg-surface-900">
            <div
              ref={gutterRef}
              aria-hidden="true"
              className="absolute left-0 top-0 bottom-0 w-16 overflow-hidden border-r border-line/60 bg-surface-900/80 pt-4 pr-3 text-right font-mono text-sm leading-[1.6] text-surface-400 select-none"
            >
              {Array.from({ length: Math.max(1, draft.split('\n').length) }, (_, index) => (
                <div key={index}>{index + 1}</div>
              ))}
            </div>
            <div
              ref={highlightRef}
              aria-hidden="true"
              className="absolute inset-0 overflow-hidden pointer-events-none syntax-highlighter-override"
            >
              <SyntaxHighlighter
                language="html"
                style={darkroomPrismTheme}
                wrapLines
                customStyle={{
                  margin: 0,
                  borderRadius: 0,
                  background: 'transparent',
                  padding: '16px 16px 16px 64px',
                  fontSize: '14px',
                  lineHeight: '1.6',
                  fontFamily: '"JetBrains Mono", "Fira Code", ui-monospace, monospace',
                  minHeight: '100%',
                  pointerEvents: 'none',
                }}
                codeTagProps={{
                  style: {
                    fontFamily: 'inherit',
                    fontSize: 'inherit',
                    lineHeight: 'inherit',
                    whiteSpace: 'pre',
                  },
                }}
              >
                {deferredDraft + '\n'}
              </SyntaxHighlighter>
            </div>
            <textarea
              data-testid="code-editor"
              aria-label={t('code.editorAria')}
              value={draft}
              onChange={(event) => handleDraftChange(event.target.value)}
              onScroll={syncEditScroll}
              onBlur={() => {
                if (draftTimerRef.current) {
                  clearTimeout(draftTimerRef.current);
                  draftTimerRef.current = null;
                  flushDraft(draft);
                }
              }}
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
              wrap="off"
              style={{
                padding: '16px 16px 16px 64px',
                fontSize: '14px',
                lineHeight: '1.6',
                fontFamily: '"JetBrains Mono", "Fira Code", ui-monospace, monospace',
                color: 'transparent',
                caretColor: SYNTAX_COLORS.base,
                tabSize: 2,
              }}
              className="absolute inset-0 w-full h-full resize-none bg-transparent font-mono text-sm leading-[1.6] outline-none focus-ring selection:bg-primary-500/30"
            />
          </div>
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
        </div>
      </div>
    </div>
  );
}
