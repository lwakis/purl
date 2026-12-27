import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { generateSectionVariants } from '../services/api';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import type { SectionVariant } from '../types';

const IFRAME_SANDBOX = 'allow-scripts allow-popups allow-popups-to-escape-sandbox';

interface SectionVariantsDialogProps {
  code: string;
  sectionId: string;
  instruction: string;
  onApply: (html: string, variant: SectionVariant) => void;
  onClose: () => void;
}

export default function SectionVariantsDialog({
  code,
  sectionId,
  instruction,
  onApply,
  onClose,
}: SectionVariantsDialogProps) {
  const { t } = useT();
  const { selectedModel, preset, designSystem, sessionId, currentProject, brief } = useAppStore();
  useEscapeKey(true, onClose);
  const [variants, setVariants] = useState<SectionVariant[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [applying, setApplying] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    setError(null);
    generateSectionVariants({
      code,
      section_id: sectionId,
      instruction,
      count: 3,
      model: selectedModel,
      preset,
      design_system: designSystem,
      session_id: sessionId,
      project_id: currentProject?.id ?? null,
      brief,
    })
      .then((items) => {
        if (alive) setVariants(items);
      })
      .catch((err) => {
        if (alive) setError(err instanceof Error ? err.message : t('sectionVariants.failed'));
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [
    code,
    sectionId,
    instruction,
    selectedModel,
    preset,
    designSystem,
    sessionId,
    currentProject?.id,
    brief,
    t,
  ]);

  const handleApply = (variant: SectionVariant) => {
    if (applying) return;
    setApplying(variant.id);
    try {
      onApply(variant.html, variant);
      toast.success(t('sectionVariants.applied'));
      onClose();
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('sectionVariants.failed'));
    } finally {
      setApplying(null);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('sectionVariants.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <div className="w-full max-w-5xl max-h-[90vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-4">
          <div>
            <p className="exposure-label text-surface-500">{t('sectionVariants.title')}</p>
            <p className="text-sm text-surface-400">
              {t('sectionVariants.subtitle', { id: sectionId })}
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label={t('sectionVariants.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {[1, 2, 3].map((item) => (
              <div key={item} className="skeleton h-64 rounded-lg" />
            ))}
          </div>
        ) : error ? (
          <p className="text-sm text-status-error">{error}</p>
        ) : variants.length === 0 ? (
          <p className="text-sm text-surface-400">{t('sectionVariants.empty')}</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {variants.map((variant) => (
              <div
                key={variant.id}
                className="rounded-lg border border-line bg-surface-800 overflow-hidden flex flex-col"
              >
                <div className="px-3 py-2 border-b border-line">
                  <p className="text-xs font-medium text-surface-100">
                    {t('sectionVariants.variant', { label: variant.label })}
                  </p>
                  <p className="text-[11px] text-surface-500 mt-0.5">{variant.directive}</p>
                </div>
                <iframe
                  title={t('sectionVariants.preview', { label: variant.label })}
                  sandbox={IFRAME_SANDBOX}
                  srcDoc={variant.html}
                  className="w-full h-64 bg-white"
                />
                <div className="p-2">
                  <button
                    type="button"
                    onClick={() => handleApply(variant)}
                    disabled={applying !== null}
                    className="w-full px-2.5 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
                  >
                    {applying === variant.id
                      ? t('sectionVariants.applying')
                      : t('sectionVariants.use')}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
