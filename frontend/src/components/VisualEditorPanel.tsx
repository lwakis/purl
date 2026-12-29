import { useEffect, useMemo, useState } from 'react';
import toast from 'react-hot-toast';
import {
  ArrowDownIcon,
  ArrowUpIcon,
  LockClosedIcon,
  LockOpenIcon,
  PlusIcon,
  SparklesIcon,
} from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import {
  getProjectVersions,
  reorderSections,
  saveProjectVersion,
  syncSectionToPages,
  transferSection,
  transferSectionToPage,
  updateProject,
} from '../services/api';
import { splitSections } from '../utils/sections';
import { useT } from '../i18n';
import SectionLibraryDialog from './SectionLibraryDialog';
import SectionVariantsDialog from './SectionVariantsDialog';
import type { ProjectVersion } from '../types';

export default function VisualEditorPanel() {
  const { t } = useT();
  const {
    currentCode,
    commitCode,
    currentProject,
    activePageSlug,
    pages,
    setPages,
    upsertPage,
    lockedSections,
    setLockedSections,
  } = useAppStore();
  const [versions, setVersions] = useState<ProjectVersion[]>([]);
  const [versionsTick, setVersionsTick] = useState(0);
  const [versionId, setVersionId] = useState<number | null>(null);
  const [sourceSectionId, setSourceSectionId] = useState('');
  const [targetPageSlug, setTargetPageSlug] = useState('');
  const [pageSectionId, setPageSectionId] = useState('');
  const [busy, setBusy] = useState(false);
  const [dragIndex, setDragIndex] = useState<number | null>(null);
  const [dragOverIndex, setDragOverIndex] = useState<number | null>(null);
  const [libraryOpen, setLibraryOpen] = useState(false);
  const [variantSectionId, setVariantSectionId] = useState<string | null>(null);

  const sections = useMemo(() => splitSections(currentCode), [currentCode]);
  const sourceSections = useMemo(() => {
    const version = versions.find((item) => item.id === versionId);
    return version?.code ? splitSections(version.code) : [];
  }, [versions, versionId]);

  useEffect(() => {
    if (!currentProject || typeof getProjectVersions !== 'function') {
      setVersions([]);
      return;
    }
    let alive = true;
    getProjectVersions(currentProject.id)
      .then((items) => {
        if (!alive) return;
        const withCode = items.filter((item) => item.code);
        setVersions(withCode);
        setVersionId((current) => current ?? withCode[0]?.id ?? null);
      })
      .catch(() => {
        if (alive) setVersions([]);
      });
    return () => {
      alive = false;
    };
  }, [currentProject, versionsTick]);

  useEffect(() => {
    const handleSaved = () => setVersionsTick((tick) => tick + 1);
    window.addEventListener('purl:version-saved', handleSaved);
    return () => window.removeEventListener('purl:version-saved', handleSaved);
  }, []);

  useEffect(() => {
    if (sourceSections.length && !sourceSections.some((item) => item.id === sourceSectionId)) {
      setSourceSectionId(sourceSections[0].id);
    }
  }, [sourceSections, sourceSectionId]);

  const otherPages = useMemo(
    () => pages.filter((page) => page.slug !== activePageSlug),
    [pages, activePageSlug],
  );

  useEffect(() => {
    if (otherPages.length && !otherPages.some((page) => page.slug === targetPageSlug)) {
      setTargetPageSlug(otherPages[0].slug);
    }
  }, [otherPages, targetPageSlug]);

  useEffect(() => {
    if (sections.length && !sections.some((section) => section.id === pageSectionId)) {
      setPageSectionId(sections[0].id);
    }
  }, [sections, pageSectionId]);

  const persistCode = (code: string, message: string) => {
    commitCode(code);
    if (currentProject) {
      saveProjectVersion(currentProject.id, code, message).catch(() => {});
    }
    if (activePageSlug) {
      const page = pages.find((item) => item.slug === activePageSlug);
      if (page) upsertPage({ ...page, html: code });
    }
  };

  const moveSection = async (from: number, to: number) => {
    if (busy || from === to) return;
    if (to < 0 || to >= sections.length) return;
    const order = sections.map((section) => section.id);
    [order[from], order[to]] = [order[to], order[from]];
    setBusy(true);
    try {
      const code = await reorderSections(currentCode, order);
      persistCode(code, 'Reorder sections');
      toast.success(t('visual.reordered'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('visual.failed'));
    } finally {
      setBusy(false);
    }
  };

  const handleMove = (index: number, direction: -1 | 1) => {
    void moveSection(index, index + direction);
  };

  const handleDrop = (targetIndex: number) => {
    const from = dragIndex;
    setDragIndex(null);
    setDragOverIndex(null);
    if (from === null || from === targetIndex) return;
    void moveSection(from, targetIndex);
  };

  const handleToggleLock = (sectionId: string) => {
    const next = lockedSections.includes(sectionId)
      ? lockedSections.filter((id) => id !== sectionId)
      : [...lockedSections, sectionId];
    setLockedSections(next);
    if (currentProject) {
      updateProject(currentProject.id, { locked_sections: next })
        .then((updated) => {
          const store = useAppStore.getState();
          if (store.currentProject?.id === updated.id) store.setCurrentProject(updated);
          store.setProjects(store.projects.map((p) => (p.id === updated.id ? updated : p)));
        })
        .catch(() => {});
    }
  };

  const handleTransfer = async () => {
    if (busy || !versionId || !sourceSectionId) return;
    const version = versions.find((item) => item.id === versionId);
    if (!version?.code) return;
    setBusy(true);
    try {
      const code = await transferSection(version.code, currentCode, sourceSectionId);
      persistCode(code, `Transfer ${sourceSectionId} from v${version.version_num}`);
      toast.success(t('visual.transferred'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('visual.failed'));
    } finally {
      setBusy(false);
    }
  };

  const handleCopyToPage = async () => {
    if (busy || !currentProject || !activePageSlug || !targetPageSlug || !pageSectionId) return;
    setBusy(true);
    try {
      const result = await transferSectionToPage(currentProject.id, {
        source_slug: activePageSlug,
        target_slug: targetPageSlug,
        section_id: pageSectionId,
      });
      setPages(result.pages);
      toast.success(t('visual.copiedToPage'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('visual.failed'));
    } finally {
      setBusy(false);
    }
  };

  const handleSyncAllPages = async () => {
    if (busy || !currentProject || !activePageSlug || !pageSectionId) return;
    setBusy(true);
    try {
      const result = await syncSectionToPages(currentProject.id, {
        source_slug: activePageSlug,
        section_id: pageSectionId,
      });
      setPages(result.pages);
      toast.success(t('visual.syncedPages', { count: result.updated.length }));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('visual.failed'));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      data-testid="visual-editor-panel"
      className="absolute top-14 left-3 z-30 w-64 max-w-[calc(100%-1.5rem)] rounded-lg bg-surface-800 border border-line shadow-overlay p-3 text-xs text-surface-200"
    >
      <div className="flex items-center justify-between gap-2 mb-1.5">
        <p className="exposure-label text-surface-500">{t('visual.sections')}</p>
        <button
          type="button"
          onClick={() => setLibraryOpen(true)}
          className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] border border-line text-surface-300 hover:text-surface-100 hover:border-line-strong focus-ring"
        >
          <PlusIcon className="w-3 h-3" />
          {t('visual.addSection')}
        </button>
      </div>
      <ul className="space-y-1 mb-3">
        {sections.map((section, index) => {
          const locked = lockedSections.includes(section.id);
          return (
            <li
              key={section.id}
              draggable={!busy}
              onDragStart={(event) => {
                setDragIndex(index);
                event.dataTransfer.effectAllowed = 'move';
                event.dataTransfer.setData('text/plain', section.id);
              }}
              onDragOver={(event) => {
                if (dragIndex === null) return;
                event.preventDefault();
                event.dataTransfer.dropEffect = 'move';
                setDragOverIndex(index);
              }}
              onDragLeave={() => {
                setDragOverIndex((current) => (current === index ? null : current));
              }}
              onDrop={(event) => {
                event.preventDefault();
                handleDrop(index);
              }}
              onDragEnd={() => {
                setDragIndex(null);
                setDragOverIndex(null);
              }}
              className={`flex items-center gap-1 rounded-md bg-surface-900 border px-2 py-1.5 cursor-grab active:cursor-grabbing ${
                dragOverIndex === index && dragIndex !== index
                  ? 'border-primary-500'
                  : 'border-line'
              } ${dragIndex === index ? 'opacity-50' : ''}`}
            >
              <span className="flex-1 min-w-0">
                <span className="block truncate text-surface-100">{section.title}</span>
                <span className="block font-mono text-[10px] text-surface-500 truncate">
                  {section.id}
                </span>
              </span>
              <button
                type="button"
                onClick={() => setVariantSectionId(section.id)}
                disabled={busy}
                aria-label={t('visual.variantsAria', { id: section.id })}
                title={t('visual.variants')}
                className="p-1 rounded text-surface-400 hover:text-primary-300 disabled:opacity-30 focus-ring"
              >
                <SparklesIcon className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={() => handleMove(index, -1)}
                disabled={busy || index === 0}
                aria-label={t('visual.moveUp', { id: section.id })}
                className="p-1 rounded text-surface-400 hover:text-surface-100 disabled:opacity-30 focus-ring"
              >
                <ArrowUpIcon className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={() => handleMove(index, 1)}
                disabled={busy || index === sections.length - 1}
                aria-label={t('visual.moveDown', { id: section.id })}
                className="p-1 rounded text-surface-400 hover:text-surface-100 disabled:opacity-30 focus-ring"
              >
                <ArrowDownIcon className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={() => handleToggleLock(section.id)}
                aria-pressed={locked}
                aria-label={
                  locked
                    ? t('visual.unlock', { id: section.id })
                    : t('visual.lock', { id: section.id })
                }
                className={`p-1 rounded focus-ring ${
                  locked ? 'text-primary-300' : 'text-surface-400 hover:text-surface-100'
                }`}
              >
                {locked ? (
                  <LockClosedIcon className="w-3.5 h-3.5" />
                ) : (
                  <LockOpenIcon className="w-3.5 h-3.5" />
                )}
              </button>
            </li>
          );
        })}
      </ul>

      {currentProject && activePageSlug && otherPages.length > 0 && (
        <div className="border-t border-line pt-2 mb-3 space-y-1.5">
          <p className="exposure-label text-surface-500">{t('visual.multiPage')}</p>
          <select
            value={pageSectionId}
            onChange={(event) => setPageSectionId(event.target.value)}
            aria-label={t('visual.pageSection')}
            className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
          >
            {sections.map((section) => (
              <option key={section.id} value={section.id}>
                {section.title}
              </option>
            ))}
          </select>
          <select
            value={targetPageSlug}
            onChange={(event) => setTargetPageSlug(event.target.value)}
            aria-label={t('visual.targetPage')}
            className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
          >
            {otherPages.map((page) => (
              <option key={page.slug} value={page.slug}>
                {page.title}
              </option>
            ))}
          </select>
          <div className="flex gap-1.5">
            <button
              type="button"
              onClick={() => void handleCopyToPage()}
              disabled={busy || !targetPageSlug || !pageSectionId}
              className="flex-1 px-2 py-1.5 rounded-md bg-surface-700 text-surface-100 hover:bg-surface-600 disabled:opacity-40 focus-ring"
            >
              {t('visual.copyToPage')}
            </button>
            <button
              type="button"
              onClick={() => void handleSyncAllPages()}
              disabled={busy || !pageSectionId}
              className="flex-1 px-2 py-1.5 rounded-md bg-surface-900 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
            >
              {t('visual.syncAllPages')}
            </button>
          </div>
        </div>
      )}

      {libraryOpen && (
        <SectionLibraryDialog
          code={currentCode}
          afterSectionId={sections[sections.length - 1]?.id ?? null}
          onApply={(code) => persistCode(code, 'Insert section from library')}
          onClose={() => setLibraryOpen(false)}
        />
      )}

      {variantSectionId && (
        <SectionVariantsDialog
          code={currentCode}
          sectionId={variantSectionId}
          instruction={t('inspector.regenerateDefault')}
          onApply={(html) => persistCode(html, `Variant for ${variantSectionId}`)}
          onClose={() => setVariantSectionId(null)}
        />
      )}

      {versions.length > 0 && (
        <div className="border-t border-line pt-2 space-y-1.5">
          <p className="exposure-label text-surface-500">{t('visual.transfer')}</p>
          <select
            value={versionId ?? ''}
            onChange={(event) => setVersionId(Number(event.target.value))}
            aria-label={t('visual.sourceVersion')}
            className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
          >
            {versions.map((version) => (
              <option key={version.id} value={version.id}>
                {t('chat.version', { num: version.version_num })}
              </option>
            ))}
          </select>
          <select
            value={sourceSectionId}
            onChange={(event) => setSourceSectionId(event.target.value)}
            aria-label={t('visual.sourceSection')}
            className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
          >
            {sourceSections.map((section) => (
              <option key={section.id} value={section.id}>
                {section.title}
              </option>
            ))}
          </select>
          <button
            type="button"
            onClick={() => void handleTransfer()}
            disabled={busy || !sourceSectionId}
            className="w-full px-2.5 py-1.5 rounded-md bg-surface-700 text-surface-100 hover:bg-surface-600 disabled:opacity-40 focus-ring"
          >
            {t('visual.insertSection')}
          </button>
        </div>
      )}
    </div>
  );
}
