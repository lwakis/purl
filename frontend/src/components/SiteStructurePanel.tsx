import { useEffect, useMemo, useState } from 'react';
import toast from 'react-hot-toast';
import { ArrowDownIcon, ArrowUpIcon, TrashIcon, XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import {
  createPage,
  deletePage,
  downloadSiteFiles,
  getPages,
  getSiteFiles,
  getSiteStructure,
  reorderPages,
  updatePage,
  updateSiteStructure,
} from '../services/api';
import { useT } from '../i18n';
import type { ProjectPage, SiteRedirect } from '../types';

interface DraftPage {
  id: number;
  slug: string;
  title: string;
  order: number;
  is_home: boolean;
}

function toDraft(page: ProjectPage): DraftPage {
  return {
    id: page.id,
    slug: page.slug,
    title: page.title,
    order: page.order,
    is_home: page.is_home,
  };
}

export default function SiteStructurePanel() {
  const { t } = useT();
  const {
    siteStructureOpen,
    setSiteStructureOpen,
    currentProject,
    pages,
    setPages,
    activePageSlug,
    setActivePageSlug,
    setCurrentCode,
  } = useAppStore();
  const [draftPages, setDraftPages] = useState<DraftPage[]>([]);
  const [originalSlugs, setOriginalSlugs] = useState<Record<number, string>>({});
  const [redirects, setRedirects] = useState<SiteRedirect[]>([]);
  const [deletedIds, setDeletedIds] = useState<number[]>([]);
  const [newSlug, setNewSlug] = useState('');
  const [newTitle, setNewTitle] = useState('');
  const [files, setFiles] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [loadingFiles, setLoadingFiles] = useState(false);

  useEffect(() => {
    if (!siteStructureOpen || !currentProject) return;
    setDraftPages(pages.map(toDraft));
    setOriginalSlugs(Object.fromEntries(pages.map((page) => [page.id, page.slug])));
    setDeletedIds([]);
    let alive = true;
    if (typeof getSiteStructure === 'function') {
      getSiteStructure(currentProject.id)
        .then((structure) => {
          if (!alive) return;
          setRedirects(structure.redirects || []);
          setDraftPages(
            structure.pages.map((page) => ({
              id: page.id,
              slug: page.slug,
              title: page.title,
              order: page.order,
              is_home: page.is_home,
            })),
          );
        })
        .catch(() => {});
    }
    if (typeof getSiteFiles === 'function') {
      setLoadingFiles(true);
      getSiteFiles(currentProject.id)
        .then((result) => {
          if (alive) setFiles(result);
        })
        .catch(() => {
          if (alive) setFiles({});
        })
        .finally(() => {
          if (alive) setLoadingFiles(false);
        });
    }
    return () => {
      alive = false;
    };
  }, [siteStructureOpen, currentProject, pages]);

  const fileNames = useMemo(() => Object.keys(files).sort(), [files]);

  if (!siteStructureOpen) return null;

  const handleAddPage = () => {
    const slug = newSlug.trim().toLowerCase();
    if (!/^[a-z0-9][a-z0-9-]{0,79}$/.test(slug)) {
      toast.error(t('structure.invalidSlug'));
      return;
    }
    if (draftPages.some((page) => page.slug === slug)) {
      toast.error(t('structure.duplicateSlug'));
      return;
    }
    setDraftPages((prev) => [
      ...prev,
      {
        id: 0,
        slug,
        title: newTitle.trim() || slug,
        order: prev.length,
        is_home: prev.length === 0,
      },
    ]);
    setNewSlug('');
    setNewTitle('');
  };

  const handleRemovePage = (index: number) => {
    const page = draftPages[index];
    if (page.id > 0) setDeletedIds((prev) => [...prev, page.id]);
    setDraftPages((prev) => {
      const next = prev.filter((_, itemIndex) => itemIndex !== index);
      if (next.length && !next.some((item) => item.is_home)) next[0].is_home = true;
      return next.map((item, itemIndex) => ({ ...item, order: itemIndex }));
    });
  };

  const handleMove = (index: number, direction: -1 | 1) => {
    const target = index + direction;
    if (target < 0 || target >= draftPages.length) return;
    setDraftPages((prev) => {
      const next = [...prev];
      [next[index], next[target]] = [next[target], next[index]];
      return next.map((item, itemIndex) => ({ ...item, order: itemIndex }));
    });
  };

  const handleSetHome = (index: number) => {
    setDraftPages((prev) =>
      prev.map((item, itemIndex) => ({ ...item, is_home: itemIndex === index })),
    );
  };

  const handleSave = async () => {
    if (!currentProject || busy) return;
    setBusy(true);
    try {
      const oldActive = activePageSlug;
      const activeBefore = pages.find((page) => page.slug === oldActive);
      for (const page of draftPages) {
        if (page.id === 0) {
          await createPage(currentProject.id, {
            slug: page.slug,
            title: page.title,
            html: '',
            order: page.order,
            is_home: page.is_home,
          });
        } else {
          await updatePage(currentProject.id, page.id, {
            slug: page.slug,
            title: page.title,
            order: page.order,
            is_home: page.is_home,
          });
        }
      }
      for (const id of deletedIds) {
        await deletePage(currentProject.id, id).catch(() => {});
      }
      await reorderPages(
        currentProject.id,
        draftPages.map((page) => page.slug),
      );
      const nextRedirects = [...redirects];
      for (const page of draftPages) {
        const oldSlug = originalSlugs[page.id];
        if (
          oldSlug &&
          oldSlug !== page.slug &&
          !nextRedirects.some((rule) => rule.from === oldSlug)
        ) {
          nextRedirects.push({ from: oldSlug, to: page.slug });
        }
      }
      await updateSiteStructure(currentProject.id, { redirects: nextRedirects });
      setRedirects(nextRedirects);
      const fresh = await getPages(currentProject.id);
      setPages(fresh);
      if (activeBefore) {
        const renamed = fresh.find((page) => page.id === activeBefore.id);
        if (renamed) {
          setActivePageSlug(renamed.slug);
          if (renamed.html) setCurrentCode(renamed.html, { resetHistory: true });
        } else {
          const fallback = fresh.find((page) => page.is_home) ?? fresh[0];
          if (fallback) {
            setActivePageSlug(fallback.slug);
            if (fallback.html) setCurrentCode(fallback.html, { resetHistory: true });
          }
        }
      }
      setDeletedIds([]);
      setDraftPages(fresh.map(toDraft));
      if (typeof getSiteFiles === 'function') {
        const nextFiles = await getSiteFiles(currentProject.id).catch(() => ({}));
        setFiles(nextFiles);
      }
      toast.success(t('structure.saved'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('structure.saveFailed'));
    } finally {
      setBusy(false);
    }
  };

  const handleDownload = async () => {
    if (!currentProject || busy) return;
    setBusy(true);
    try {
      const blob = await downloadSiteFiles(currentProject.id);
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement('a');
      anchor.href = url;
      anchor.download = `site-${currentProject.id}.zip`;
      anchor.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('structure.downloadFailed'));
    } finally {
      setBusy(false);
    }
  };

  const svgPreview = (name: string) =>
    files[name] ? `data:image/svg+xml;charset=utf-8,${encodeURIComponent(files[name])}` : '';

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('structure.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setSiteStructureOpen(false);
      }}
    >
      <div className="w-full max-w-3xl max-h-[88vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4 text-xs">
        <div className="flex items-start justify-between gap-3 mb-3">
          <div>
            <p className="exposure-label text-surface-500">{t('structure.title')}</p>
            <p className="text-surface-400">{t('structure.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={() => setSiteStructureOpen(false)}
            aria-label={t('structure.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        <section className="mb-4">
          <p className="exposure-label text-surface-500 mb-1.5">{t('structure.pages')}</p>
          <ul className="space-y-1.5">
            {draftPages.map((page, index) => (
              <li
                key={`${page.id}-${index}`}
                className="flex flex-wrap items-center gap-2 rounded-md bg-surface-800 border border-line px-2 py-1.5"
              >
                <input
                  type="text"
                  value={page.title}
                  aria-label={t('structure.pageTitle')}
                  onChange={(event) =>
                    setDraftPages((prev) =>
                      prev.map((item, itemIndex) =>
                        itemIndex === index ? { ...item, title: event.target.value } : item,
                      ),
                    )
                  }
                  className="flex-1 min-w-[8rem] rounded bg-surface-900 border border-line px-2 py-1 text-surface-100 focus-ring"
                />
                <input
                  type="text"
                  value={page.slug}
                  aria-label={t('structure.pageSlug')}
                  onChange={(event) =>
                    setDraftPages((prev) =>
                      prev.map((item, itemIndex) =>
                        itemIndex === index
                          ? { ...item, slug: event.target.value.toLowerCase() }
                          : item,
                      ),
                    )
                  }
                  className="w-32 rounded bg-surface-900 border border-line px-2 py-1 font-mono text-surface-100 focus-ring"
                />
                <label className="inline-flex items-center gap-1 text-surface-400">
                  <input
                    type="radio"
                    name="purl-home-page"
                    checked={page.is_home}
                    onChange={() => handleSetHome(index)}
                    className="accent-primary-500"
                  />
                  {t('structure.home')}
                </label>
                <button
                  type="button"
                  onClick={() => handleMove(index, -1)}
                  disabled={index === 0}
                  aria-label={t('structure.moveUp')}
                  className="p-1 rounded text-surface-400 hover:text-surface-100 disabled:opacity-30 focus-ring"
                >
                  <ArrowUpIcon className="w-3.5 h-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => handleMove(index, 1)}
                  disabled={index === draftPages.length - 1}
                  aria-label={t('structure.moveDown')}
                  className="p-1 rounded text-surface-400 hover:text-surface-100 disabled:opacity-30 focus-ring"
                >
                  <ArrowDownIcon className="w-3.5 h-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => handleRemovePage(index)}
                  aria-label={t('structure.removePage')}
                  className="p-1 rounded text-surface-400 hover:text-status-error focus-ring"
                >
                  <TrashIcon className="w-3.5 h-3.5" />
                </button>
              </li>
            ))}
          </ul>
          <div className="mt-2 flex flex-wrap gap-2">
            <input
              type="text"
              value={newTitle}
              onChange={(event) => setNewTitle(event.target.value)}
              placeholder={t('structure.pageTitle')}
              aria-label={t('structure.newPageTitle')}
              className="flex-1 min-w-[8rem] rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
            />
            <input
              type="text"
              value={newSlug}
              onChange={(event) => setNewSlug(event.target.value)}
              placeholder="about"
              aria-label={t('structure.newPageSlug')}
              className="w-32 rounded-md bg-surface-800 border border-line px-2 py-1.5 font-mono text-surface-100 focus-ring"
            />
            <button
              type="button"
              onClick={handleAddPage}
              className="px-2.5 py-1.5 rounded-md bg-surface-800 border border-line text-surface-200 hover:border-line-strong focus-ring"
            >
              {t('structure.addPage')}
            </button>
          </div>
        </section>

        <section className="mb-4 border-t border-line pt-3">
          <p className="exposure-label text-surface-500 mb-1.5">{t('structure.redirects')}</p>
          <ul className="space-y-1.5">
            {redirects.map((rule, index) => (
              <li key={index} className="flex items-center gap-2">
                <input
                  type="text"
                  value={rule.from}
                  aria-label={t('structure.redirectFrom')}
                  onChange={(event) =>
                    setRedirects((prev) =>
                      prev.map((item, itemIndex) =>
                        itemIndex === index ? { ...item, from: event.target.value } : item,
                      ),
                    )
                  }
                  className="flex-1 rounded bg-surface-800 border border-line px-2 py-1 font-mono text-surface-100 focus-ring"
                />
                <span className="text-surface-500">→</span>
                <input
                  type="text"
                  value={rule.to}
                  aria-label={t('structure.redirectTo')}
                  onChange={(event) =>
                    setRedirects((prev) =>
                      prev.map((item, itemIndex) =>
                        itemIndex === index ? { ...item, to: event.target.value } : item,
                      ),
                    )
                  }
                  className="flex-1 rounded bg-surface-800 border border-line px-2 py-1 font-mono text-surface-100 focus-ring"
                />
                <button
                  type="button"
                  onClick={() => setRedirects((prev) => prev.filter((_, i) => i !== index))}
                  aria-label={t('structure.removeRedirect')}
                  className="p-1 rounded text-surface-400 hover:text-status-error focus-ring"
                >
                  <TrashIcon className="w-3.5 h-3.5" />
                </button>
              </li>
            ))}
          </ul>
          <button
            type="button"
            onClick={() => setRedirects((prev) => [...prev, { from: '', to: '' }])}
            className="mt-2 px-2.5 py-1.5 rounded-md bg-surface-800 border border-line text-surface-200 hover:border-line-strong focus-ring"
          >
            {t('structure.addRedirect')}
          </button>
        </section>

        <section className="mb-4 border-t border-line pt-3">
          <div className="flex items-center justify-between gap-2 mb-1.5">
            <p className="exposure-label text-surface-500">{t('structure.siteFiles')}</p>
            <button
              type="button"
              onClick={() => void handleDownload()}
              disabled={busy}
              className="px-2.5 py-1 rounded-md bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
            >
              {t('structure.downloadZip')}
            </button>
          </div>
          {loadingFiles ? (
            <p className="text-surface-500">{t('structure.loadingFiles')}</p>
          ) : fileNames.length ? (
            <div className="flex flex-wrap gap-1.5">
              {fileNames.map((name) => (
                <span
                  key={name}
                  className="px-2 py-0.5 rounded bg-surface-800 border border-line font-mono text-[11px] text-surface-300"
                >
                  {name}
                </span>
              ))}
            </div>
          ) : (
            <p className="text-surface-500">{t('structure.noFiles')}</p>
          )}
          <div className="mt-2 flex items-center gap-3">
            {files['favicon.svg'] && (
              <img
                src={svgPreview('favicon.svg')}
                alt={t('structure.faviconPreview')}
                className="w-10 h-10 rounded-md border border-line bg-surface-800"
              />
            )}
            {files['og-image.svg'] && (
              <img
                src={svgPreview('og-image.svg')}
                alt={t('structure.ogPreview')}
                className="h-16 rounded-md border border-line bg-surface-800"
              />
            )}
          </div>
        </section>

        <div className="flex justify-end gap-2 border-t border-line pt-3">
          <button
            type="button"
            onClick={() => setSiteStructureOpen(false)}
            className="px-3 py-1.5 rounded-md bg-surface-800 border border-line text-surface-300 hover:text-surface-100 focus-ring"
          >
            {t('common.close')}
          </button>
          <button
            type="button"
            onClick={() => void handleSave()}
            disabled={busy}
            className="px-3 py-1.5 rounded-md bg-primary-600 text-white hover:bg-primary-500 disabled:opacity-40 focus-ring"
          >
            {busy ? t('ds.saving') : t('structure.save')}
          </button>
        </div>
      </div>
    </div>
  );
}
