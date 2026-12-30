import { useEffect, useMemo, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon } from '@heroicons/react/24/outline';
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
  'content',
] as const;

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
  const [preview, setPreview] = useState<TemplateInfo | null>(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [using, setUsing] = useState<string | null>(null);
  const [templateName, setTemplateName] = useState('');
  const [savingTemplate, setSavingTemplate] = useState(false);
  useEscapeKey(templatesOpen, () => {
    if (preview) {
      setPreview(null);
      return;
    }
    setTemplatesOpen(false);
  });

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

  const filtered = useMemo(
    () => (category === 'all' ? templates : templates.filter((item) => item.category === category)),
    [templates, category],
  );

  if (!templatesOpen) return null;

  const handleSaveTemplate = async () => {
    if (!currentProject || !templateName.trim() || savingTemplate) return;
    setSavingTemplate(true);
    try {
      await saveProjectAsTemplate(currentProject.id, {
        name: templateName.trim(),
        description: currentProject.prompt || '',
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
      if (preview?.slug === slug) setPreview(null);
      toast.success(t('templates.deleted'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('templates.deleteFailed'));
    }
  };

  const handlePreview = async (slug: string) => {
    if (previewLoading) return;
    setPreview(null);
    setPreviewLoading(true);
    try {
      const detail = await getTemplate(slug);
      setPreview(detail);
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
      setTemplatesOpen(false);
      toast.success(t('templates.used'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('templates.useFailed'));
    } finally {
      setUsing(null);
    }
  };

  return (
    <>
      <div
        className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
        role="dialog"
        aria-modal="true"
        aria-label={t('templates.title')}
        onClick={(event) => {
          if (event.target === event.currentTarget) setTemplatesOpen(false);
        }}
      >
        <div className="w-full max-w-4xl max-h-[85vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
          <div className="flex items-start justify-between gap-3 mb-3">
            <div>
              <p className="exposure-label text-surface-500">{t('templates.title')}</p>
              <p className="text-sm text-surface-400">{t('templates.subtitle')}</p>
            </div>
            <button
              type="button"
              onClick={() => setTemplatesOpen(false)}
              aria-label={t('templates.close')}
              className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
            >
              <XMarkIcon className="w-4 h-4" aria-hidden="true" />
            </button>
          </div>

          {currentProject && (
            <div className="mb-4 flex flex-wrap gap-2 rounded-lg bg-surface-800 border border-line p-2">
              <input
                type="text"
                value={templateName}
                onChange={(event) => setTemplateName(event.target.value)}
                placeholder={t('templates.savePlaceholder')}
                aria-label={t('templates.savePlaceholder')}
                className="flex-1 min-w-[10rem] rounded-md bg-surface-900 border border-line px-2 py-1.5 text-xs text-surface-100 focus-ring"
              />
              <button
                type="button"
                onClick={() => void handleSaveTemplate()}
                disabled={!templateName.trim() || savingTemplate}
                className="px-2.5 py-1.5 rounded-md text-xs bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
              >
                {savingTemplate ? t('templates.saving') : t('templates.saveCurrent')}
              </button>
            </div>
          )}

          <div className="flex flex-wrap gap-1.5 mb-4">
            {CATEGORIES.map((item) => (
              <button
                key={item}
                type="button"
                onClick={() => setCategory(item)}
                aria-pressed={category === item}
                className={`px-2.5 py-1 rounded-full text-xs border transition-colors focus-ring ${
                  category === item
                    ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
                    : 'bg-surface-800 border-line text-surface-400 hover:text-surface-100'
                }`}
              >
                {t(`templates.category.${item}` as TranslationKey)}
              </button>
            ))}
          </div>

          {loading ? (
            <p className="text-sm text-surface-400">{t('templates.loading')}</p>
          ) : filtered.length === 0 ? (
            <p className="text-sm text-surface-400">{t('templates.empty')}</p>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {filtered.map((template) => (
                <div
                  key={template.slug}
                  className="rounded-lg bg-surface-800 border border-line p-3 flex flex-col gap-2"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <p className="text-sm font-medium text-surface-100">{template.name}</p>
                      {template.custom && (
                        <span className="px-1.5 py-0.5 rounded bg-primary-600/20 border border-primary-500/40 text-[10px] text-primary-300">
                          {t('templates.customBadge')}
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-surface-400 mt-0.5">{template.description}</p>
                  </div>
                  <div className="flex flex-wrap gap-1">
                    {template.tags.slice(0, 3).map((tag) => (
                      <span
                        key={tag}
                        className="px-1.5 py-0.5 rounded bg-surface-900 border border-line text-[10px] text-surface-500"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                  <div className="flex gap-1.5 mt-auto pt-1">
                    <button
                      type="button"
                      onClick={() => void handlePreview(template.slug)}
                      className="flex-1 px-2 py-1.5 rounded-md text-xs bg-surface-900 border border-line text-surface-300 hover:text-surface-100 hover:border-line-strong focus-ring"
                    >
                      {t('templates.preview')}
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleUse(template.slug)}
                      disabled={using !== null}
                      className="flex-1 px-2 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
                    >
                      {using === template.slug ? t('templates.using') : t('templates.use')}
                    </button>
                    {template.custom && (
                      <button
                        type="button"
                        onClick={() => void handleDeleteTemplate(template.slug)}
                        aria-label={t('templates.delete')}
                        title={t('templates.delete')}
                        className="p-1.5 rounded-md bg-surface-900 border border-line text-surface-400 hover:text-status-error hover:border-line-strong focus-ring"
                      >
                        <XMarkIcon className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
      {(preview || previewLoading) && (
        <div
          className="fixed inset-0 z-[60] flex items-center justify-center bg-surface-950/85 p-4"
          role="dialog"
          aria-modal="true"
          aria-label={preview?.name ?? t('templates.preview')}
          onClick={(event) => {
            if (event.target === event.currentTarget) setPreview(null);
          }}
        >
          <div className="w-full max-w-6xl h-[88vh] max-h-[900px] flex flex-col rounded-xl bg-surface-900 border border-line shadow-overlay overflow-hidden">
            <div className="flex items-center justify-between gap-3 px-4 py-3 border-b border-line">
              <div className="min-w-0">
                <p className="exposure-label text-surface-500">{t('templates.preview')}</p>
                <p className="truncate text-sm font-medium text-surface-100">
                  {preview?.name ?? t('templates.loading')}
                </p>
              </div>
              <div className="flex shrink-0 items-center gap-2">
                {preview && (
                  <button
                    type="button"
                    onClick={() => void handleUse(preview.slug)}
                    disabled={using !== null}
                    className="px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
                  >
                    {using === preview.slug ? t('templates.using') : t('templates.use')}
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => setPreview(null)}
                  aria-label={t('templates.closePreview')}
                  title={t('templates.closePreview')}
                  className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
                >
                  <XMarkIcon className="w-4 h-4" aria-hidden="true" />
                </button>
              </div>
            </div>
            {preview ? (
              <iframe
                key={preview.slug}
                title={preview.name}
                srcDoc={preview.html ?? ''}
                sandbox="allow-scripts"
                data-testid="template-preview-iframe"
                className="w-full flex-1 bg-white"
              />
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
