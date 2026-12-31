import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import toast from 'react-hot-toast';
import {
  ArrowUpRightIcon,
  CheckIcon,
  ClipboardIcon,
  MagnifyingGlassIcon,
  SparklesIcon,
  TrashIcon,
  XMarkIcon,
} from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { resetProjectState } from '../services/projectLoader';
import {
  deleteTemplate,
  getTemplate,
  getTemplates,
  saveProjectAsTemplate,
  useTemplate,
} from '../services/api';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import type { TranslationKey } from '../i18n';
import type { TemplateInfo } from '../types';

const CATEGORIES = [
  'all',
  'landing',
  'dashboard',
  'pricing',
  'auth',
  'ecommerce',
  'editorial',
  'waitlist',
  'calendar',
  'form',
  'mobile',
  'onboarding',
  'email',
  'chat',
  'style',
  'animation',
  'component',
  'content',
] as const;

type PromptSectionKey = 'summary' | 'style' | 'layout' | 'components' | 'notes';

interface PromptSection {
  key: PromptSectionKey;
  text: string;
}

const PROMPT_HEADINGS: Record<PromptSectionKey, string> = {
  summary: 'SUMMARY',
  style: 'STYLE',
  layout: 'LAYOUT & STRUCTURE',
  components: 'SPECIAL UI COMPONENTS',
  notes: 'SPECIAL NOTES',
};

function parseDesignPrompt(prompt: string): PromptSection[] | null {
  if (!prompt.trim().startsWith('{')) return null;
  try {
    const data = JSON.parse(prompt) as Record<string, unknown>;
    if (!data || typeof data !== 'object') return null;
    const sections: PromptSection[] = [];
    if (typeof data.summary === 'string' && data.summary.trim()) {
      sections.push({ key: 'summary', text: data.summary.trim() });
    }
    const style = data.style;
    if (typeof style === 'string' && style.trim()) {
      sections.push({ key: 'style', text: style.trim() });
    } else if (style && typeof style === 'object') {
      const record = style as Record<string, unknown>;
      const parts = [record.description, record.prompt].filter(
        (item): item is string => typeof item === 'string' && item.trim().length > 0,
      );
      if (parts.length) sections.push({ key: 'style', text: parts.join('\n\n') });
    }
    const layout = data.layout_and_structure;
    if (typeof layout === 'string' && layout.trim()) {
      sections.push({ key: 'layout', text: layout.trim() });
    } else if (layout && typeof layout === 'object') {
      const record = layout as Record<string, unknown>;
      const parts: string[] = [];
      if (typeof record.description === 'string' && record.description.trim()) {
        parts.push(record.description.trim());
      }
      if (Array.isArray(record.prompts)) {
        for (const item of record.prompts) {
          if (typeof item === 'string' && item.trim()) {
            parts.push(item.trim());
          } else if (item && typeof item === 'object') {
            const part = item as Record<string, unknown>;
            const label = typeof part.part === 'string' ? part.part.trim() : '';
            const text = typeof part.prompt === 'string' ? part.prompt.trim() : '';
            if (label || text) parts.push(label ? `${label}\n${text}` : text);
          }
        }
      }
      if (parts.length) sections.push({ key: 'layout', text: parts.join('\n\n') });
    }
    const components = data.special_ui_components;
    if (typeof components === 'string' && components.trim()) {
      sections.push({ key: 'components', text: components.trim() });
    } else if (Array.isArray(components)) {
      const parts: string[] = [];
      for (const item of components) {
        if (typeof item === 'string' && item.trim()) {
          parts.push(item.trim());
        } else if (item && typeof item === 'object') {
          const record = item as Record<string, unknown>;
          const name = typeof record.component === 'string' ? record.component.trim() : '';
          const description =
            typeof record.description === 'string' ? record.description.trim() : '';
          const text = typeof record.prompt === 'string' ? record.prompt.trim() : '';
          let block = name;
          if (description) block += block ? ` — ${description}` : description;
          if (text) block += block ? `\n${text}` : text;
          if (block) parts.push(block);
        }
      }
      if (parts.length) sections.push({ key: 'components', text: parts.join('\n\n') });
    }
    if (typeof data.special_notes === 'string' && data.special_notes.trim()) {
      sections.push({ key: 'notes', text: data.special_notes.trim() });
    }
    return sections.length ? sections : null;
  } catch {
    return null;
  }
}

function promptToText(prompt: string): string {
  const sections = parseDesignPrompt(prompt);
  if (!sections) return prompt.trim();
  return sections.map((section) => `${PROMPT_HEADINGS[section.key]}\n${section.text}`).join('\n\n');
}

function promptSummary(prompt: string): string {
  const sections = parseDesignPrompt(prompt);
  const summary = sections?.find((section) => section.key === 'summary')?.text;
  const source = summary || prompt;
  return source.replace(/\s+/g, ' ').trim();
}

function categoryLabel(category: string, t: ReturnType<typeof useT>['t']): string {
  return t(`templates.category.${category}` as TranslationKey);
}

function summarizePromptForTemplate(prompt: string | null | undefined): string {
  const raw = (prompt || '').trim();
  if (!raw) return '';
  try {
    const parsed = JSON.parse(raw) as { summary?: unknown };
    if (
      parsed &&
      typeof parsed === 'object' &&
      typeof parsed.summary === 'string' &&
      parsed.summary.trim()
    ) {
      return parsed.summary.trim().replace(/\s+/g, ' ').slice(0, 300);
    }
  } catch {}
  return raw
    .replace(/<[^>]+>/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, 300);
}

function PromptView({ prompt }: { prompt: string }) {
  const { t } = useT();
  const sections = parseDesignPrompt(prompt);
  if (!sections) {
    return (
      <pre className="whitespace-pre-wrap break-words rounded-lg border border-line bg-surface-950/70 p-3.5 font-mono text-[11px] leading-relaxed text-surface-300">
        {prompt || t('templates.customPrompt')}
      </pre>
    );
  }
  return (
    <div className="space-y-3">
      {sections.map((section) => (
        <section
          key={section.key}
          className="rounded-lg border border-line bg-surface-950/70 p-3.5"
          data-testid={`prompt-section-${section.key}`}
        >
          <p className="exposure-label mb-2 text-primary-300">
            {t(`templates.promptSections.${section.key}` as TranslationKey)}
          </p>
          <div className="space-y-2.5">
            {section.text.split('\n\n').map((block, index) => {
              const [head, ...rest] = block.split('\n');
              if (section.key === 'layout' && rest.length > 0) {
                return (
                  <div key={index}>
                    <p className="mb-1 text-[11px] font-semibold uppercase tracking-wide text-surface-200">
                      {head}
                    </p>
                    <p className="whitespace-pre-wrap break-words text-xs leading-relaxed text-surface-400">
                      {rest.join('\n')}
                    </p>
                  </div>
                );
              }
              if (section.key === 'components' && rest.length > 0) {
                return (
                  <div key={index}>
                    <p className="mb-1 text-xs font-medium leading-relaxed text-surface-200">
                      {head}
                    </p>
                    <p className="whitespace-pre-wrap break-words text-xs leading-relaxed text-surface-400">
                      {rest.join('\n')}
                    </p>
                  </div>
                );
              }
              return (
                <p
                  key={index}
                  className="whitespace-pre-wrap break-words text-xs leading-relaxed text-surface-300"
                >
                  {block}
                </p>
              );
            })}
          </div>
        </section>
      ))}
    </div>
  );
}

function ScaledPreview({ html, name }: { html: string; name: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [scale, setScale] = useState(0.3);
  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    const update = () => {
      const width = element.clientWidth;
      if (width > 0) setScale(width / 1280);
    };
    update();
    if (typeof ResizeObserver === 'undefined') return;
    const observer = new ResizeObserver(update);
    observer.observe(element);
    return () => observer.disconnect();
  }, []);
  return (
    <div ref={ref} className="relative aspect-[16/10] w-full overflow-hidden bg-paper">
      <iframe
        title={`${name} preview`}
        srcDoc={html}
        sandbox=""
        tabIndex={-1}
        aria-hidden="true"
        loading="lazy"
        className="pointer-events-none absolute left-0 top-0 origin-top-left select-none border-0 bg-paper"
        style={{ width: 1280, height: 800, transform: `scale(${scale})` }}
      />
    </div>
  );
}

function TemplateCard({
  template,
  preview,
  failed,
  using,
  onNeedPreview,
  onPreview,
  onUse,
  onDelete,
  onCopyPrompt,
  copied,
}: {
  template: TemplateInfo;
  preview: TemplateInfo | null;
  failed: boolean;
  using: boolean;
  onNeedPreview: (slug: string) => void;
  onPreview: (slug: string) => void;
  onUse: (slug: string) => void;
  onDelete: (slug: string) => void;
  onCopyPrompt: (template: TemplateInfo) => void;
  copied: boolean;
}) {
  const { t } = useT();
  const cardRef = useRef<HTMLElement>(null);
  const [inView, setInView] = useState(false);

  useEffect(() => {
    if (typeof IntersectionObserver === 'undefined') return;
    const element = cardRef.current;
    if (!element) return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setInView(true);
          observer.disconnect();
        }
      },
      { rootMargin: '240px' },
    );
    observer.observe(element);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    if (inView) onNeedPreview(template.slug);
  }, [inView, onNeedPreview, template.slug]);

  const summary = template.prompt ? promptSummary(template.prompt) : '';

  return (
    <article
      ref={cardRef}
      className="group flex flex-col overflow-hidden rounded-xl border border-line bg-surface-900 transition-colors hover:border-line-strong"
    >
      <div className="relative border-b border-line bg-paper">
        {preview?.html ? (
          <ScaledPreview html={preview.html} name={template.name} />
        ) : (
          <div className="relative flex aspect-[16/10] w-full items-center justify-center overflow-hidden bg-paper-wash">
            <div className="absolute inset-0 opacity-60">
              <div className="absolute left-5 top-5 h-2 w-24 rounded-full bg-paper-ink/15" />
              <div className="absolute left-5 top-10 h-2 w-40 rounded-full bg-paper-ink/10" />
              <div className="absolute left-5 top-16 h-6 w-20 rounded-full bg-primary-500/30" />
              <div className="absolute bottom-5 right-5 h-20 w-28 rounded-lg bg-paper-ink/10" />
              <div className="absolute bottom-5 left-5 h-16 w-24 rounded-lg bg-paper-ink/10" />
            </div>
            <div className="relative flex flex-col items-center gap-2 text-paper-ink/50">
              <SparklesIcon className="h-5 w-5" aria-hidden="true" />
              <span className="font-mono text-[10px] uppercase tracking-[0.18em]">
                {failed ? t('templates.preview') : t('templates.loading')}
              </span>
            </div>
          </div>
        )}
        <div className="pointer-events-none absolute left-2 top-2 flex flex-wrap gap-1.5">
          <span className="rounded-full border border-white/10 bg-surface-950/80 px-2 py-0.5 text-[10px] font-medium text-surface-200 backdrop-blur-sm">
            {categoryLabel(template.category, t)}
          </span>
          {template.custom && (
            <span className="rounded-full border border-primary-500/40 bg-primary-600/30 px-2 py-0.5 text-[10px] font-medium text-primary-200 backdrop-blur-sm">
              {t('templates.customBadge')}
            </span>
          )}
        </div>
        {template.prompt && (
          <button
            type="button"
            onClick={() => onCopyPrompt(template)}
            aria-label={t('templates.copyPrompt')}
            title={t('templates.copyPrompt')}
            className="absolute right-2 top-2 inline-flex h-11 w-11 items-center justify-center rounded-md border border-white/10 bg-surface-950/80 text-surface-200 backdrop-blur-sm transition-colors hover:bg-surface-800 hover:text-surface-50 sm:h-7 sm:w-7 focus-ring"
          >
            {copied ? (
              <CheckIcon className="h-3.5 w-3.5" aria-hidden="true" />
            ) : (
              <ClipboardIcon className="h-3.5 w-3.5" aria-hidden="true" />
            )}
          </button>
        )}
      </div>
      <div className="flex flex-1 flex-col gap-2 p-3.5">
        <div>
          <h3 className="text-sm font-semibold leading-snug text-surface-50">{template.name}</h3>
          <p className="mt-1 line-clamp-2 text-xs leading-relaxed text-surface-400">
            {template.description}
          </p>
        </div>
        {summary && (
          <div className="rounded-lg border border-line bg-surface-950/80 px-2.5 py-2">
            <p className="mb-1 flex items-center gap-1.5 font-mono text-[9.5px] uppercase tracking-[0.16em] text-primary-300">
              <span aria-hidden="true">&gt;_</span>
              {t('templates.promptLabel')}
            </p>
            <p className="line-clamp-2 font-mono text-[10.5px] leading-relaxed text-surface-400">
              {summary}
            </p>
          </div>
        )}
        <div className="mt-auto flex gap-1.5 pt-1.5">
          <button
            type="button"
            onClick={() => onPreview(template.slug)}
            className="flex-1 rounded-md border border-line bg-surface-950 px-2.5 py-1.5 text-xs text-surface-300 transition-colors hover:border-line-strong hover:text-surface-50 min-h-11 sm:min-h-0 focus-ring"
          >
            {t('templates.preview')}
          </button>
          <button
            type="button"
            onClick={() => onUse(template.slug)}
            disabled={using}
            className="flex flex-1 items-center justify-center gap-1.5 rounded-md bg-primary-600 px-2.5 py-1.5 text-xs font-medium text-white transition-colors hover:bg-primary-700 disabled:opacity-40 min-h-11 sm:min-h-0 focus-ring"
          >
            {using ? t('templates.using') : t('templates.use')}
            {!using && <ArrowUpRightIcon className="h-3 w-3" aria-hidden="true" />}
          </button>
          {template.custom && (
            <button
              type="button"
              onClick={() => onDelete(template.slug)}
              aria-label={t('templates.delete')}
              title={t('templates.delete')}
              className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-md border border-line bg-surface-950 text-surface-400 transition-colors hover:border-line-strong hover:text-status-error sm:h-8 sm:w-8 focus-ring"
            >
              <XMarkIcon className="h-3.5 w-3.5" aria-hidden="true" />
            </button>
          )}
        </div>
      </div>
    </article>
  );
}

export default function TemplatesGallery() {
  const { t } = useT();
  const {
    templatesOpen,
    setTemplatesOpen,
    sessionId,
    setSessionId,
    setCurrentProject,
    addProject,
    setCurrentCode,
    setPrompt,
    setPreset,
    setDesignSystem,
    setBrief,
    currentProject,
  } = useAppStore();
  const [templates, setTemplates] = useState<TemplateInfo[]>([]);
  const [loading, setLoading] = useState(false);
  const [category, setCategory] = useState('all');
  const [query, setQuery] = useState('');
  const [preview, setPreview] = useState<TemplateInfo | null>(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [previews, setPreviews] = useState<Record<string, TemplateInfo>>({});
  const [previewErrors, setPreviewErrors] = useState<Record<string, boolean>>({});
  const [copiedSlug, setCopiedSlug] = useState<string | null>(null);
  const [using, setUsing] = useState<string | null>(null);
  const [templateName, setTemplateName] = useState('');
  const [savingTemplate, setSavingTemplate] = useState(false);
  const requestedPreviews = useRef(new Set<string>());
  const copyTimer = useRef<number | null>(null);

  useEscapeKey(templatesOpen, () => {
    if (preview) {
      setPreview(null);
      setPreviewLoading(false);
      return;
    }
    setTemplatesOpen(false);
  });

  useEffect(
    () => () => {
      if (copyTimer.current !== null) window.clearTimeout(copyTimer.current);
    },
    [],
  );

  useEffect(() => {
    if (!templatesOpen) return;
    let alive = true;
    setLoading(true);
    getTemplates()
      .then((items) => {
        if (alive) setTemplates(items);
      })
      .catch(() => {
        if (alive) setTemplates([]);
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [templatesOpen]);

  const loadPreview = useCallback(async (slug: string) => {
    if (requestedPreviews.current.has(slug)) return;
    requestedPreviews.current.add(slug);
    try {
      const detail = await Promise.resolve(getTemplate(slug));
      if (detail && typeof detail === 'object' && typeof detail.html === 'string') {
        setPreviews((prev) => ({ ...prev, [slug]: detail }));
      } else {
        setPreviewErrors((prev) => ({ ...prev, [slug]: true }));
      }
    } catch {
      setPreviewErrors((prev) => ({ ...prev, [slug]: true }));
    }
  }, []);

  const orderedTemplates = useMemo(
    () =>
      [...templates].sort((a, b) => {
        const aRich = a.prompt.trim().startsWith('{') || a.prompt.length > 300 ? 0 : 1;
        const bRich = b.prompt.trim().startsWith('{') || b.prompt.length > 300 ? 0 : 1;
        return aRich - bRich;
      }),
    [templates],
  );

  const categories = useMemo(() => {
    const present = new Set(templates.map((item) => item.category));
    return CATEGORIES.filter((item) => item === 'all' || present.has(item));
  }, [templates]);

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return orderedTemplates.filter((item) => {
      if (category !== 'all' && item.category !== category) return false;
      if (!needle) return true;
      const haystack = [
        item.name,
        item.description,
        item.category,
        item.tags.join(' '),
        item.prompt,
      ]
        .join(' ')
        .toLowerCase();
      return haystack.includes(needle);
    });
  }, [orderedTemplates, category, query]);

  if (!templatesOpen) return null;

  const handleSaveTemplate = async () => {
    if (!currentProject || !templateName.trim() || savingTemplate) return;
    setSavingTemplate(true);
    try {
      await saveProjectAsTemplate(currentProject.id, {
        name: templateName.trim(),
        description: summarizePromptForTemplate(currentProject.prompt),
        category: 'landing',
        tags: ['custom'],
      });
      const items = await getTemplates();
      setTemplates(items);
      setTemplateName('');
      toast.success(t('templates.saved'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('templates.saveFailed'));
    } finally {
      setSavingTemplate(false);
    }
  };

  const handleDeleteTemplate = async (slug: string) => {
    try {
      await deleteTemplate(slug);
      setTemplates((prev) => prev.filter((item) => item.slug !== slug));
      setPreviews((prev) => {
        const next = { ...prev };
        delete next[slug];
        return next;
      });
      requestedPreviews.current.delete(slug);
      if (preview?.slug === slug) setPreview(null);
      toast.success(t('templates.deleted'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('templates.deleteFailed'));
    }
  };

  const handlePreview = async (slug: string) => {
    if (previewLoading) return;
    const cached = previews[slug];
    if (cached?.html) {
      setPreview(cached);
      return;
    }
    setPreview(null);
    setPreviewLoading(true);
    try {
      const detail = await Promise.resolve(getTemplate(slug));
      if (detail && typeof detail === 'object') {
        setPreview(detail);
        if (typeof detail.html === 'string') {
          setPreviews((prev) => ({ ...prev, [slug]: detail }));
        }
      }
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('templates.loadFailed'));
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleUse = async (slug: string) => {
    if (using) return;
    setUsing(slug);
    try {
      const project = await useTemplate(slug, sessionId);
      resetProjectState();
      setCurrentProject(project);
      addProject(project);
      if (project.session_id) setSessionId(project.session_id);
      setCurrentCode(project.current_code ?? '', { resetHistory: true });
      setPrompt(project.prompt ?? '');
      setPreset(project.preset ?? null);
      setDesignSystem(project.design_system ?? null);
      setBrief(project.brief ?? null);
      setPreview(null);
      setPreviewLoading(false);
      setTemplatesOpen(false);
      toast.success(t('templates.used'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('templates.useFailed'));
    } finally {
      setUsing(null);
    }
  };

  const handleCopyPrompt = async (template: TemplateInfo) => {
    if (!template.prompt) return;
    try {
      if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(promptToText(template.prompt));
      setCopiedSlug(template.slug);
      if (copyTimer.current !== null) window.clearTimeout(copyTimer.current);
      copyTimer.current = window.setTimeout(() => setCopiedSlug(null), 1800);
      toast.success(t('templates.promptCopied'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('templates.copyFailed'));
    }
  };

  const resetFilters = () => {
    setQuery('');
    setCategory('all');
  };

  return (
    <>
      <div
        className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/85 p-0 backdrop-blur-sm sm:p-4"
        role="dialog"
        aria-modal="true"
        aria-label={t('templates.title')}
        onClick={(event) => {
          if (event.target === event.currentTarget) setTemplatesOpen(false);
        }}
      >
        <div className="flex h-[100dvh] max-h-[1000px] w-full max-w-[1440px] flex-col overflow-hidden border border-line bg-surface-950 shadow-overlay sm:h-[92vh] sm:rounded-2xl">
          <div className="flex items-start justify-between gap-3 border-b border-line px-4 py-4 sm:px-5">
            <div className="flex min-w-0 items-start gap-3">
              <span className="mt-0.5 inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-primary-500/30 bg-primary-600/[0.15] text-primary-300">
                <SparklesIcon className="h-4 w-4" aria-hidden="true" />
              </span>
              <div className="min-w-0">
                <p className="exposure-label text-primary-300">{t('templates.title')}</p>
                <p className="mt-1.5 text-sm font-medium text-surface-50 sm:text-base">
                  {t('templates.subtitle')}
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setTemplatesOpen(false)}
              aria-label={t('templates.close')}
              className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-md text-surface-400 transition-colors hover:bg-surface-800 hover:text-surface-100 sm:h-9 sm:w-9 focus-ring"
            >
              <XMarkIcon className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>

          <div className="flex flex-col gap-3 border-b border-line bg-surface-900/50 px-4 py-3 sm:px-5">
            <div className="flex flex-wrap items-center gap-2.5">
              <label className="relative min-w-[12rem] flex-1">
                <span className="sr-only">{t('templates.searchLabel')}</span>
                <MagnifyingGlassIcon
                  className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-surface-500"
                  aria-hidden="true"
                />
                <input
                  type="search"
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  placeholder={t('templates.searchPlaceholder')}
                  aria-label={t('templates.searchLabel')}
                  className="h-11 w-full rounded-lg border border-line bg-surface-950 pl-9 pr-9 text-xs text-surface-100 placeholder:text-surface-500 sm:h-9 focus-ring"
                />
                {query && (
                  <button
                    type="button"
                    onClick={() => setQuery('')}
                    aria-label={t('templates.clearSearch')}
                    className="absolute right-1.5 top-1/2 inline-flex h-9 w-9 -translate-y-1/2 items-center justify-center rounded text-surface-500 hover:text-surface-100 sm:h-6 sm:w-6 focus-ring"
                  >
                    <XMarkIcon className="h-3.5 w-3.5" aria-hidden="true" />
                  </button>
                )}
              </label>
              <span className="hidden shrink-0 font-mono text-[10px] uppercase tracking-[0.14em] text-surface-500 sm:inline">
                {t('templates.count', { count: filtered.length })}
              </span>
              {currentProject && (
                <div className="flex min-w-0 flex-1 basis-full items-center gap-1.5 sm:basis-auto">
                  <input
                    type="text"
                    value={templateName}
                    onChange={(event) => setTemplateName(event.target.value)}
                    placeholder={t('templates.savePlaceholder')}
                    aria-label={t('templates.savePlaceholder')}
                    className="h-11 min-w-[8rem] flex-1 rounded-md border border-line bg-surface-950 px-2.5 text-xs text-surface-100 sm:h-9 focus-ring"
                  />
                  <button
                    type="button"
                    onClick={() => void handleSaveTemplate()}
                    disabled={!templateName.trim() || savingTemplate}
                    className="h-11 shrink-0 rounded-md border border-line bg-surface-900 px-2.5 text-xs text-surface-300 transition-colors hover:border-line-strong hover:text-surface-50 disabled:opacity-40 sm:h-9 focus-ring"
                  >
                    {savingTemplate ? t('templates.saving') : t('templates.saveCurrent')}
                  </button>
                </div>
              )}
            </div>
            <div
              data-testid="template-category-filters"
              className="flex flex-wrap items-center gap-1.5 pb-0.5"
            >
              {categories.map((item) => (
                <button
                  key={item}
                  type="button"
                  onClick={() => setCategory(item)}
                  aria-pressed={category === item}
                  className={`inline-flex min-h-8 shrink-0 items-center justify-center whitespace-nowrap rounded-full border px-2.5 py-1 text-[11px] transition-colors sm:min-h-0 focus-ring ${
                    category === item
                      ? 'border-primary-500/50 bg-primary-600/20 text-primary-300'
                      : 'border-line bg-surface-950 text-surface-400 hover:border-line-strong hover:text-surface-100'
                  }`}
                >
                  {t(`templates.category.${item}` as TranslationKey)}
                </button>
              ))}
            </div>
          </div>

          {loading ? (
            <div className="flex flex-1 items-center justify-center text-sm text-surface-400">
              {t('templates.loading')}
            </div>
          ) : filtered.length === 0 ? (
            <div className="flex flex-1 flex-col items-center justify-center gap-3 px-6 text-center">
              <span className="inline-flex h-11 w-11 items-center justify-center rounded-full border border-line bg-surface-900 text-surface-400">
                <MagnifyingGlassIcon className="h-5 w-5" aria-hidden="true" />
              </span>
              <p className="max-w-sm text-sm text-surface-400">{t('templates.noResults')}</p>
              <button
                type="button"
                onClick={resetFilters}
                className="rounded-md border border-line bg-surface-900 px-3 py-1.5 text-xs text-surface-200 hover:border-line-strong hover:text-surface-50 focus-ring"
              >
                {t('templates.resetFilters')}
              </button>
            </div>
          ) : (
            <div className="grid min-h-0 flex-1 auto-rows-max grid-cols-1 content-start gap-3.5 overflow-y-auto p-4 sm:grid-cols-2 sm:p-5 xl:grid-cols-3">
              {filtered.map((template) => (
                <TemplateCard
                  key={template.slug}
                  template={template}
                  preview={previews[template.slug] ?? null}
                  failed={Boolean(previewErrors[template.slug])}
                  using={using === template.slug}
                  onNeedPreview={(slug) => void loadPreview(slug)}
                  onPreview={(slug) => void handlePreview(slug)}
                  onUse={(slug) => void handleUse(slug)}
                  onDelete={(slug) => void handleDeleteTemplate(slug)}
                  onCopyPrompt={(item) => void handleCopyPrompt(item)}
                  copied={copiedSlug === template.slug}
                />
              ))}
            </div>
          )}
        </div>
      </div>

      {(preview || previewLoading) && (
        <div
          className="fixed inset-0 z-[60] flex items-center justify-center bg-surface-950/90 p-0 backdrop-blur-sm sm:p-4"
          role="dialog"
          aria-modal="true"
          aria-label={preview?.name ?? t('templates.preview')}
          onClick={(event) => {
            if (event.target === event.currentTarget) {
              setPreview(null);
              setPreviewLoading(false);
            }
          }}
        >
          <div className="flex h-[100dvh] max-h-[960px] w-full max-w-[1500px] flex-col overflow-hidden border border-line bg-surface-950 shadow-overlay sm:h-[92vh] sm:rounded-2xl">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line bg-surface-900/80 px-4 py-3 sm:px-5">
              <div className="min-w-0">
                <p className="exposure-label text-primary-300">{t('templates.livePreview')}</p>
                <div className="mt-1.5 flex flex-wrap items-center gap-2">
                  <p className="truncate text-sm font-medium text-surface-50">
                    {preview?.name ?? t('templates.loading')}
                  </p>
                  {preview && (
                    <span className="rounded-full border border-line bg-surface-950 px-2 py-0.5 text-[10px] text-surface-400">
                      {categoryLabel(preview.category, t)}
                    </span>
                  )}
                  {preview?.custom && (
                    <span className="rounded-full border border-primary-500/40 bg-primary-600/20 px-2 py-0.5 text-[10px] text-primary-300">
                      {t('templates.customBadge')}
                    </span>
                  )}
                </div>
              </div>
              <div className="flex shrink-0 items-center gap-2">
                {preview?.prompt && (
                  <button
                    type="button"
                    onClick={() => void handleCopyPrompt(preview)}
                    aria-label={t('templates.copyPrompt')}
                    className="inline-flex h-11 w-11 items-center justify-center gap-1.5 rounded-md border border-line bg-surface-950 px-2.5 text-xs text-surface-300 transition-colors hover:border-line-strong hover:text-surface-50 sm:h-9 sm:w-auto sm:justify-start focus-ring"
                    title={t('templates.copyPrompt')}
                  >
                    {copiedSlug === preview.slug ? (
                      <CheckIcon className="h-3.5 w-3.5 text-primary-300" aria-hidden="true" />
                    ) : (
                      <ClipboardIcon className="h-3.5 w-3.5" aria-hidden="true" />
                    )}
                    <span className="hidden sm:inline">{t('templates.copyPrompt')}</span>
                  </button>
                )}
                {preview && (
                  <button
                    type="button"
                    onClick={() => void handleUse(preview.slug)}
                    disabled={using !== null}
                    className="inline-flex h-11 items-center gap-1.5 rounded-md bg-primary-600 px-3 text-xs font-medium text-white transition-colors hover:bg-primary-700 disabled:opacity-40 sm:h-9 focus-ring"
                  >
                    {using === preview.slug ? t('templates.using') : t('templates.use')}
                  </button>
                )}
                {preview?.custom && (
                  <button
                    type="button"
                    onClick={() => void handleDeleteTemplate(preview.slug)}
                    aria-label={t('templates.delete')}
                    title={t('templates.delete')}
                    className="inline-flex h-11 w-11 items-center justify-center rounded-md text-surface-400 transition-colors hover:bg-status-error/10 hover:text-status-error sm:h-9 sm:w-9 focus-ring"
                  >
                    <TrashIcon className="h-4 w-4" aria-hidden="true" />
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => {
                    setPreview(null);
                    setPreviewLoading(false);
                  }}
                  aria-label={t('templates.closePreview')}
                  title={t('templates.closePreview')}
                  className="inline-flex h-11 w-11 items-center justify-center rounded-md text-surface-400 transition-colors hover:bg-surface-800 hover:text-surface-100 sm:h-9 sm:w-9 focus-ring"
                >
                  <XMarkIcon className="h-4 w-4" aria-hidden="true" />
                </button>
              </div>
            </div>

            {preview ? (
              <div className="grid min-h-0 flex-1 grid-cols-1 grid-rows-[minmax(220px,42vh)_minmax(0,1fr)] lg:grid-cols-[minmax(0,1.45fr)_minmax(380px,0.55fr)] lg:grid-rows-1">
                <div className="flex min-h-0 flex-col border-b border-line bg-paper lg:border-b-0 lg:border-r">
                  <div className="flex items-center justify-between gap-3 border-b border-paper-ink/10 bg-paper-wash/70 px-3 py-2 text-[11px] text-paper-ink/65">
                    <span className="inline-flex items-center gap-2">
                      <span className="inline-flex items-center gap-1" aria-hidden="true">
                        <span className="h-2 w-2 rounded-full bg-paper-ink/20" />
                        <span className="h-2 w-2 rounded-full bg-paper-ink/20" />
                        <span className="h-2 w-2 rounded-full bg-paper-ink/20" />
                      </span>
                      <span className="font-medium">{t('templates.livePreview')}</span>
                    </span>
                    <span className="font-mono text-[10px] uppercase tracking-[0.12em]">
                      1440 × 900
                    </span>
                  </div>
                  <iframe
                    key={preview.slug}
                    title={preview.name}
                    srcDoc={preview.html ?? ''}
                    sandbox="allow-scripts"
                    data-testid="template-preview-iframe"
                    className="min-h-0 w-full flex-1 bg-white"
                  />
                </div>
                <aside className="min-h-0 overflow-y-auto border-line bg-surface-900 p-4 sm:p-5">
                  <p className="exposure-label text-surface-500">{t('templates.promptLabel')}</p>
                  <p className="mt-1 text-sm leading-relaxed text-surface-300">
                    {preview.description}
                  </p>
                  {preview.tags.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {preview.tags.slice(0, 5).map((tag) => (
                        <span
                          key={tag}
                          className="rounded border border-line bg-surface-950 px-1.5 py-0.5 text-[10px] text-surface-500"
                        >
                          {tag}
                        </span>
                      ))}
                    </div>
                  )}
                  <div className="mt-4 flex items-center justify-between gap-2">
                    <p className="text-[11px] text-surface-500">{t('templates.promptHint')}</p>
                  </div>
                  <div className="mt-2">
                    <PromptView prompt={preview.prompt} />
                  </div>
                </aside>
              </div>
            ) : (
              <div className="flex flex-1 items-center justify-center text-sm text-surface-400">
                {t('templates.loading')}
              </div>
            )}
          </div>
        </div>
      )}
    </>
  );
}
