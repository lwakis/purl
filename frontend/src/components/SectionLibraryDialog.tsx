import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { insertSectionTemplate, listSectionTemplates } from '../services/api';
import { useT } from '../i18n';
import type { SectionTemplate } from '../types';

const IFRAME_SANDBOX = 'allow-scripts allow-popups allow-popups-to-escape-sandbox';

interface SectionLibraryDialogProps {
  code: string;
  afterSectionId?: string | null;
  onApply: (code: string, template: SectionTemplate) => void;
  onClose: () => void;
}

function previewDocument(template: SectionTemplate): string {
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{margin:0}</style></head><body>${template.html}</body></html>`;
}

export default function SectionLibraryDialog({
  code,
  afterSectionId,
  onApply,
  onClose,
}: SectionLibraryDialogProps) {
  const { t } = useT();
  const { designSystem } = useAppStore();
  const [templates, setTemplates] = useState<SectionTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    setError(null);
    listSectionTemplates(designSystem)
      .then((items) => {
        if (alive) setTemplates(items);
      })
      .catch((err) => {
        if (alive) setError(err instanceof Error ? err.message : t('sectionLibrary.failed'));
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [designSystem, t]);

  const handleInsert = async (template: SectionTemplate) => {
    if (busyId) return;
    setBusyId(template.id);
    try {
      const updated = await insertSectionTemplate(code, template.id, {
        afterSectionId,
        designSystem,
      });
      onApply(updated, template);
      toast.success(t('sectionLibrary.inserted', { name: template.name }));
      onClose();
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('sectionLibrary.failed'));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('sectionLibrary.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <div className="w-full max-w-5xl max-h-[90vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-4">
          <div>
            <p className="exposure-label text-surface-500">{t('sectionLibrary.title')}</p>
            <p className="text-sm text-surface-400">{t('sectionLibrary.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label={t('sectionLibrary.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {[1, 2, 3, 4, 5, 6].map((item) => (
              <div key={item} className="skeleton h-56 rounded-lg" />
            ))}
          </div>
        ) : error ? (
          <p className="text-sm text-status-error">{error}</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {templates.map((template) => (
              <div
                key={template.id}
                className="rounded-lg border border-line bg-surface-800 overflow-hidden flex flex-col"
              >
                <div className="px-3 py-2 border-b border-line">
                  <p className="text-xs font-medium text-surface-100">{template.name}</p>
                  <p className="text-[11px] text-surface-500 mt-0.5">{template.description}</p>
                </div>
                <iframe
                  title={t('sectionLibrary.preview', { name: template.name })}
                  sandbox={IFRAME_SANDBOX}
                  srcDoc={previewDocument(template)}
                  className="w-full h-44 bg-white"
                />
                <div className="p-2">
                  <button
                    type="button"
                    onClick={() => void handleInsert(template)}
                    disabled={busyId !== null}
                    className="w-full px-2.5 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
                  >
                    {busyId === template.id
                      ? t('sectionLibrary.inserting')
                      : t('sectionLibrary.insert')}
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
