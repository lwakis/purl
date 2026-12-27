import { useCallback, useEffect, useMemo, useState } from 'react';
import toast from 'react-hot-toast';
import { TrashIcon, XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import {
  createCustomSection,
  deleteCustomSection,
  insertSectionTemplate,
  listSectionTemplates,
} from '../services/api';
import { splitSections } from '../utils/sections';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import type { SectionTemplate } from '../types';

const IFRAME_SANDBOX = 'allow-scripts allow-popups allow-popups-to-escape-sandbox';
const SECTION_CATEGORIES = ['custom', 'hero', 'content', 'conversion', 'social-proof', 'footer'];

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
  const { designSystem, currentProject } = useAppStore();
  useEscapeKey(true, onClose);
  const [templates, setTemplates] = useState<SectionTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const sections = useMemo(() => splitSections(code), [code]);
  const [saveSectionId, setSaveSectionId] = useState('');
  const [saveName, setSaveName] = useState('');
  const [saveCategory, setSaveCategory] = useState('custom');

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const items = await listSectionTemplates(designSystem, currentProject?.id ?? null);
      setTemplates(items);
    } catch (err) {
      setError(err instanceof Error ? err.message : t('sectionLibrary.failed'));
    } finally {
      setLoading(false);
    }
  }, [designSystem, currentProject, t]);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    setError(null);
    listSectionTemplates(designSystem, currentProject?.id ?? null)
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
  }, [designSystem, currentProject, t]);

  useEffect(() => {
    if (!sections.length) {
      setSaveSectionId('');
      return;
    }
    if (!sections.some((section) => section.id === saveSectionId)) {
      setSaveSectionId(sections[0].id);
      setSaveName(sections[0].title);
    }
  }, [sections, saveSectionId]);

  const handleInsert = async (template: SectionTemplate) => {
    if (busyId) return;
    setBusyId(template.id);
    try {
      const updated = await insertSectionTemplate(code, template.id, {
        afterSectionId,
        designSystem,
        projectId: currentProject?.id ?? null,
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

  const handleSaveSection = async () => {
    if (!currentProject || !saveSectionId || !saveName.trim() || saving) return;
    const section = sections.find((item) => item.id === saveSectionId);
    if (!section) return;
    setSaving(true);
    try {
      await createCustomSection(currentProject.id, {
        name: saveName.trim(),
        description: section.title,
        category: saveCategory,
        html: section.html,
      });
      toast.success(t('sectionLibrary.saved'));
      setSaveName('');
      await load();
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('sectionLibrary.saveFailed'));
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (template: SectionTemplate) => {
    if (!currentProject || !template.custom || busyId) return;
    setBusyId(template.id);
    try {
      await deleteCustomSection(currentProject.id, template.id);
      setTemplates((prev) => prev.filter((item) => item.id !== template.id));
      toast.success(t('sectionLibrary.deleted'));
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

        {currentProject && sections.length > 0 && (
          <div className="mb-4 rounded-lg border border-line bg-surface-800 p-3">
            <p className="exposure-label text-surface-500 mb-2">{t('sectionLibrary.saveTitle')}</p>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-2">
              <select
                aria-label={t('sectionLibrary.saveSection')}
                value={saveSectionId}
                onChange={(event) => {
                  setSaveSectionId(event.target.value);
                  const section = sections.find((item) => item.id === event.target.value);
                  if (section) setSaveName(section.title);
                }}
                className="rounded-md bg-surface-900 border border-line px-2 py-1.5 text-xs text-surface-100 focus-ring"
              >
                {sections.map((section) => (
                  <option key={section.id} value={section.id}>
                    {section.title}
                  </option>
                ))}
              </select>
              <input
                type="text"
                value={saveName}
                onChange={(event) => setSaveName(event.target.value)}
                placeholder={t('sectionLibrary.saveName')}
                aria-label={t('sectionLibrary.saveName')}
                className="rounded-md bg-surface-900 border border-line px-2 py-1.5 text-xs text-surface-100 placeholder:text-surface-500 focus-ring"
              />
              <select
                aria-label={t('sectionLibrary.saveCategory')}
                value={saveCategory}
                onChange={(event) => setSaveCategory(event.target.value)}
                className="rounded-md bg-surface-900 border border-line px-2 py-1.5 text-xs text-surface-100 focus-ring"
              >
                {SECTION_CATEGORIES.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
              <button
                type="button"
                onClick={() => void handleSaveSection()}
                disabled={saving || !saveName.trim()}
                className="px-2.5 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
              >
                {saving ? t('sectionLibrary.saving') : t('sectionLibrary.save')}
              </button>
            </div>
          </div>
        )}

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
                <div className="px-3 py-2 border-b border-line flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="text-xs font-medium text-surface-100 truncate">{template.name}</p>
                    <p className="text-[11px] text-surface-500 mt-0.5">{template.description}</p>
                  </div>
                  {template.custom && (
                    <button
                      type="button"
                      onClick={() => void handleDelete(template)}
                      disabled={busyId !== null}
                      aria-label={t('sectionLibrary.delete', { name: template.name })}
                      className="p-1 rounded text-surface-400 hover:text-status-error disabled:opacity-40 focus-ring"
                    >
                      <TrashIcon className="w-3.5 h-3.5" />
                    </button>
                  )}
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
