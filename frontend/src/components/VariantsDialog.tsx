import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon, SparklesIcon, CheckIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { generateVariants, saveProjectVersion } from '../services/api';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import type { DesignVariant } from '../types';

const IFRAME_SANDBOX = 'allow-scripts allow-popups allow-popups-to-escape-sandbox';

export default function VariantsDialog() {
  const { t } = useT();
  const {
    variantsOpen,
    setVariantsOpen,
    prompt,
    setPrompt,
    selectedModel,
    preset,
    designSystem,
    brief,
    currentProject,
    sessionId,
    commitCode,
    setDesignSystem,
    setQaReport,
    activePageSlug,
    pages,
    upsertPage,
    bumpPreviewRefresh,
  } = useAppStore();
  useEscapeKey(variantsOpen, () => setVariantsOpen(false));

  const [count, setCount] = useState(3);
  const [busy, setBusy] = useState(false);
  const [applying, setApplying] = useState<string | null>(null);
  const [variants, setVariants] = useState<DesignVariant[]>([]);

  useEffect(() => {
    if (!variantsOpen) {
      setVariants([]);
      setBusy(false);
      setApplying(null);
    }
  }, [variantsOpen]);

  if (!variantsOpen) return null;

  const handleGenerate = async () => {
    const promptText = prompt.trim();
    if (!promptText) {
      toast.error(t('variants.noPrompt'));
      return;
    }
    setBusy(true);
    setVariants([]);
    try {
      const result = await generateVariants({
        prompt: promptText,
        count,
        session_id: sessionId,
        model: selectedModel,
        preset,
        project_id: currentProject?.id ?? null,
        design_system: designSystem,
        brief,
      });
      setVariants(result);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('variants.failed'));
    } finally {
      setBusy(false);
    }
  };

  const handleUse = async (variant: DesignVariant) => {
    if (applying) return;
    setApplying(variant.id);
    try {
      commitCode(variant.html);
      if (variant.design_system) setDesignSystem(variant.design_system);
      if (variant.qa) setQaReport(variant.qa);
      if (activePageSlug) {
        const page = pages.find((item) => item.slug === activePageSlug);
        if (page) upsertPage({ ...page, html: variant.html });
      }
      if (currentProject) {
        await saveProjectVersion(
          currentProject.id,
          variant.html,
          `Variant ${variant.index + 1}`,
        ).catch(() => {});
      }
      bumpPreviewRefresh();
      toast.success(t('variants.applied'));
      setVariantsOpen(false);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('variants.failed'));
    } finally {
      setApplying(null);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('variants.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setVariantsOpen(false);
      }}
    >
      <div className="w-full max-w-5xl max-h-[90vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-4">
          <div>
            <p className="exposure-label text-surface-500">{t('variants.title')}</p>
            <p className="text-sm text-surface-400">{t('variants.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={() => setVariantsOpen(false)}
            aria-label={t('variants.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        <div className="rounded-lg bg-surface-800 border border-line p-3 mb-4">
          <label className="block mb-2">
            <span className="exposure-label text-surface-500">{t('variants.promptLabel')}</span>
            <textarea
              value={prompt}
              onChange={(event) => setPrompt(event.target.value)}
              placeholder={t('variants.promptPlaceholder')}
              rows={3}
              className="mt-1 w-full rounded-md bg-surface-900 border border-line px-3 py-2 text-sm text-surface-100 placeholder:text-surface-500 focus-ring resize-y"
            />
          </label>
          <div className="flex flex-wrap items-center gap-2">
            <span className="exposure-label text-surface-500">{t('variants.count')}</span>
            {[2, 3, 4].map((value) => (
              <button
                key={value}
                type="button"
                onClick={() => setCount(value)}
                aria-pressed={count === value}
                className={`px-2.5 py-1 rounded-md text-xs border transition-colors focus-ring ${
                  count === value
                    ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
                    : 'bg-surface-900 border-line text-surface-300 hover:text-surface-100'
                }`}
              >
                {value}
              </button>
            ))}
            <button
              type="button"
              onClick={() => void handleGenerate()}
              disabled={busy || !prompt.trim()}
              className="ml-auto inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
            >
              <SparklesIcon className="w-3.5 h-3.5" />
              {busy
                ? t('variants.generating')
                : variants.length
                  ? t('variants.regenerate')
                  : t('variants.generate')}
            </button>
          </div>
        </div>

        {busy ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {Array.from({ length: count }).map((_, index) => (
              <div key={index} className="skeleton h-64 rounded-lg" />
            ))}
          </div>
        ) : variants.length === 0 ? (
          <p className="text-sm text-surface-400 text-center py-8">{t('variants.empty')}</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
            {variants.map((variant) => (
              <figure
                key={variant.id}
                className="flex flex-col rounded-lg border border-line bg-surface-800 overflow-hidden"
              >
                <div className="flex items-center justify-between gap-2 px-3 py-2 border-b border-line">
                  <span className="text-xs font-medium text-surface-100">
                    {t('variants.direction', { num: variant.index + 1 })}
                  </span>
                  {variant.design && (
                    <span className="font-mono text-[10px] text-surface-400">
                      {t('variants.designScore', { score: variant.design.score })}
                    </span>
                  )}
                </div>
                <div className="h-64 bg-paper">
                  <iframe
                    srcDoc={variant.html}
                    sandbox={IFRAME_SANDBOX}
                    title={`${t('variants.direction', { num: variant.index + 1 })} · ${t('preview.iframeTitle')}`}
                    className="w-full h-full border-0"
                  />
                </div>
                <div className="p-2">
                  <button
                    type="button"
                    onClick={() => void handleUse(variant)}
                    disabled={applying !== null}
                    className="w-full inline-flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
                  >
                    <CheckIcon className="w-3.5 h-3.5" />
                    {applying === variant.id ? t('variants.using') : t('variants.use')}
                  </button>
                </div>
              </figure>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
