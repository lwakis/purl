import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import {
  ArrowDownIcon,
  ArrowUpIcon,
  CheckIcon,
  HomeIcon,
  PlusIcon,
  Squares2X2Icon,
  TrashIcon,
  XMarkIcon,
} from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { createPage, deletePage, getPages, reorderPages, updatePage } from '../services/api';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import type { ProjectPage } from '../types';

const SLUG_RE = /^[a-z0-9][a-z0-9-]{0,79}$/;

interface PageDraft {
  title: string;
  slug: string;
}

export default function PagesBar() {
  const { t } = useT();
  const {
    pages,
    activePageSlug,
    setActivePageSlug,
    currentCode,
    setCurrentCode,
    currentProject,
    setPages,
  } = useAppStore();
  const [canvasOpen, setCanvasOpen] = useState(false);
  const [drafts, setDrafts] = useState<Record<number, PageDraft>>({});
  const [newTitle, setNewTitle] = useState('');
  const [newSlug, setNewSlug] = useState('');
  const [busy, setBusy] = useState<string | null>(null);
  useEscapeKey(canvasOpen, () => setCanvasOpen(false));

  useEffect(() => {
    if (!canvasOpen) return;
    setDrafts(
      Object.fromEntries(pages.map((page) => [page.id, { title: page.title, slug: page.slug }])),
    );
  }, [canvasOpen, pages]);

  if (pages.length === 0) return null;

  const openPage = (slug: string) => {
    const store = useAppStore.getState();
    if (store.activePageSlug) {
      const current = store.pages.find((page) => page.slug === store.activePageSlug);
      if (current) store.upsertPage({ ...current, html: store.currentCode });
    }
    const target = store.pages.find((page) => page.slug === slug);
    if (!target) return;
    setActivePageSlug(target.slug);
    setCurrentCode(target.html, { resetHistory: true });
    setCanvasOpen(false);
  };

  const validateSlug = (slug: string, excludeId?: number): boolean => {
    if (!SLUG_RE.test(slug)) {
      toast.error(t('pages.invalidSlug'));
      return false;
    }
    if (pages.some((page) => page.id !== excludeId && page.slug === slug)) {
      toast.error(t('pages.duplicateSlug'));
      return false;
    }
    return true;
  };

  const handleAdd = async () => {
    if (!currentProject || busy) return;
    const title = newTitle.trim();
    const slug = newSlug.trim().toLowerCase();
    if (!title || !slug || !validateSlug(slug)) return;
    setBusy('add');
    try {
      const order = pages.length ? Math.max(...pages.map((page) => page.order)) + 1 : 0;
      const created = await createPage(currentProject.id, {
        slug,
        title,
        html: '',
        order,
        is_home: pages.length === 0,
      });
      const next = created.is_home ? pages.map((page) => ({ ...page, is_home: false })) : pages;
      setPages([...next, created]);
      setNewTitle('');
      setNewSlug('');
      toast.success(t('pages.added'));
      if (!activePageSlug) {
        setActivePageSlug(created.slug);
        setCurrentCode('', { resetHistory: true });
      }
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('pages.addFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleSave = async (page: ProjectPage) => {
    if (!currentProject || busy) return;
    const draft = drafts[page.id] ?? { title: page.title, slug: page.slug };
    const title = draft.title.trim() || page.title;
    const slug = draft.slug.trim().toLowerCase();
    if (!validateSlug(slug, page.id)) return;
    if (title === page.title && slug === page.slug) return;
    setBusy(`save-${page.id}`);
    try {
      const updated = await updatePage(currentProject.id, page.id, { title, slug });
      const slugChanged = slug !== page.slug;
      const refreshed = slugChanged ? await getPages(currentProject.id).catch(() => null) : null;
      const nextPages = refreshed ?? pages.map((item) => (item.id === page.id ? updated : item));
      setPages(nextPages);
      if (slugChanged && activePageSlug === page.slug) {
        setActivePageSlug(updated.slug);
      }
      if (slugChanged) {
        const activeSlug = activePageSlug === page.slug ? updated.slug : activePageSlug;
        const active = nextPages.find((item) => item.slug === activeSlug);
        if (active && active.html !== currentCode) {
          setCurrentCode(active.html, { resetHistory: true });
        }
      }
      toast.success(t('pages.saved'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('pages.saveFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleDelete = async (page: ProjectPage) => {
    if (!currentProject || busy) return;
    if (pages.length <= 1) {
      toast.error(t('pages.cannotDeleteLast'));
      return;
    }
    if (!window.confirm(t('pages.deleteConfirm', { title: page.title }))) return;
    setBusy(`delete-${page.id}`);
    try {
      await deletePage(currentProject.id, page.id);
      let remaining = pages.filter((item) => item.id !== page.id);
      if (page.is_home && remaining.length) {
        const promoted = await updatePage(currentProject.id, remaining[0].id, {
          is_home: true,
        }).catch(() => null);
        if (promoted) {
          remaining = remaining.map((item) => (item.id === promoted.id ? promoted : item));
        }
      }
      setPages(remaining);
      if (activePageSlug === page.slug) {
        const next = remaining[0];
        if (next) {
          setActivePageSlug(next.slug);
          setCurrentCode(next.html, { resetHistory: true });
        }
      }
      toast.success(t('pages.deleted'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('pages.deleteFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleMove = async (page: ProjectPage, direction: -1 | 1) => {
    if (!currentProject || busy) return;
    const index = pages.findIndex((item) => item.id === page.id);
    const target = index + direction;
    if (index < 0 || target < 0 || target >= pages.length) return;
    const ordered = [...pages];
    [ordered[index], ordered[target]] = [ordered[target], ordered[index]];
    setBusy(`move-${page.id}`);
    try {
      const updated = await reorderPages(
        currentProject.id,
        ordered.map((item) => item.slug),
      );
      setPages(updated);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('pages.saveFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleSetHome = async (page: ProjectPage) => {
    if (!currentProject || busy || page.is_home) return;
    setBusy(`home-${page.id}`);
    try {
      const updated = await updatePage(currentProject.id, page.id, { is_home: true });
      setPages(
        pages.map((item) => (item.id === updated.id ? updated : { ...item, is_home: false })),
      );
      toast.success(t('pages.saved'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('pages.saveFailed'));
    } finally {
      setBusy(null);
    }
  };

  return (
    <>
      <div className="flex items-center gap-1.5 mb-2 overflow-x-auto pb-1">
        {pages.map((page) => (
          <button
            key={page.slug}
            type="button"
            onClick={() => openPage(page.slug)}
            aria-pressed={activePageSlug === page.slug}
            className={`px-2.5 py-1 rounded-md text-xs whitespace-nowrap border transition-colors focus-ring ${
              activePageSlug === page.slug
                ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
                : 'bg-surface-900 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong'
            }`}
          >
            {page.title}
          </button>
        ))}
        <button
          type="button"
          onClick={() => setCanvasOpen(true)}
          className="ml-auto inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs whitespace-nowrap bg-surface-900 border border-line text-surface-400 hover:text-surface-100 hover:border-line-strong focus-ring"
        >
          <Squares2X2Icon className="w-3.5 h-3.5" />
          {t('pages.canvas')}
        </button>
      </div>

      {canvasOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/80 p-4"
          role="dialog"
          aria-modal="true"
          aria-label={t('pages.canvasTitle')}
          onClick={(event) => {
            if (event.target === event.currentTarget) setCanvasOpen(false);
          }}
        >
          <div className="w-full max-w-5xl max-h-[88vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
            <div className="flex items-center justify-between mb-3">
              <p className="exposure-label text-surface-500">{t('pages.canvasTitle')}</p>
              <button
                type="button"
                onClick={() => setCanvasOpen(false)}
                aria-label={t('pages.closeCanvas')}
                className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
              >
                <XMarkIcon className="w-4 h-4" aria-hidden="true" />
              </button>
            </div>

            <div className="mb-4 rounded-lg border border-line bg-surface-800 p-3">
              <p className="exposure-label text-surface-500 mb-2">{t('pages.addPage')}</p>
              <div className="flex flex-wrap gap-2">
                <input
                  type="text"
                  value={newTitle}
                  onChange={(event) => setNewTitle(event.target.value)}
                  placeholder={t('pages.newPageTitle')}
                  aria-label={t('pages.newPageTitle')}
                  className="flex-1 min-w-[10rem] rounded-md bg-surface-900 border border-line px-2 py-1.5 text-xs text-surface-100 placeholder:text-surface-500 focus-ring"
                />
                <input
                  type="text"
                  value={newSlug}
                  onChange={(event) => setNewSlug(event.target.value)}
                  placeholder={t('pages.newPageSlug')}
                  aria-label={t('pages.newPageSlug')}
                  className="w-40 rounded-md bg-surface-900 border border-line px-2 py-1.5 font-mono text-xs text-surface-100 placeholder:text-surface-500 focus-ring"
                />
                <button
                  type="button"
                  onClick={() => void handleAdd()}
                  disabled={busy !== null || !newTitle.trim() || !newSlug.trim()}
                  className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
                >
                  <PlusIcon className="w-3.5 h-3.5" />
                  {t('pages.addPage')}
                </button>
              </div>
            </div>

            <div className="mb-4 space-y-2">
              {pages.map((page, index) => {
                const draft = drafts[page.id] ?? { title: page.title, slug: page.slug };
                const dirty = draft.title !== page.title || draft.slug !== page.slug;
                return (
                  <div
                    key={page.id}
                    className="flex flex-wrap items-center gap-2 rounded-lg border border-line bg-surface-800 p-2"
                  >
                    <input
                      type="text"
                      value={draft.title}
                      onChange={(event) =>
                        setDrafts((prev) => ({
                          ...prev,
                          [page.id]: { ...draft, title: event.target.value },
                        }))
                      }
                      aria-label={`${t('pages.pageTitle')}: ${page.title}`}
                      className="flex-1 min-w-[8rem] rounded-md bg-surface-900 border border-line px-2 py-1.5 text-xs text-surface-100 focus-ring"
                    />
                    <input
                      type="text"
                      value={draft.slug}
                      onChange={(event) =>
                        setDrafts((prev) => ({
                          ...prev,
                          [page.id]: { ...draft, slug: event.target.value },
                        }))
                      }
                      aria-label={`${t('pages.pageSlug')}: ${page.title}`}
                      className="w-36 rounded-md bg-surface-900 border border-line px-2 py-1.5 font-mono text-xs text-surface-100 focus-ring"
                    />
                    <button
                      type="button"
                      onClick={() => void handleSave(page)}
                      disabled={!dirty || busy !== null}
                      aria-label={t('pages.save')}
                      title={t('pages.save')}
                      className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 disabled:opacity-30 focus-ring"
                    >
                      <CheckIcon className="w-4 h-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleSetHome(page)}
                      disabled={page.is_home || busy !== null}
                      aria-label={page.is_home ? t('pages.home') : t('pages.setHome')}
                      title={page.is_home ? t('pages.home') : t('pages.setHome')}
                      aria-pressed={page.is_home}
                      className={`p-1.5 rounded-md hover:bg-surface-700 disabled:opacity-100 focus-ring ${
                        page.is_home
                          ? 'text-primary-300'
                          : 'text-surface-400 hover:text-surface-100 disabled:opacity-30'
                      }`}
                    >
                      <HomeIcon className="w-4 h-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleMove(page, -1)}
                      disabled={index === 0 || busy !== null}
                      aria-label={t('pages.moveUp')}
                      title={t('pages.moveUp')}
                      className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 disabled:opacity-30 focus-ring"
                    >
                      <ArrowUpIcon className="w-4 h-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleMove(page, 1)}
                      disabled={index === pages.length - 1 || busy !== null}
                      aria-label={t('pages.moveDown')}
                      title={t('pages.moveDown')}
                      className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 disabled:opacity-30 focus-ring"
                    >
                      <ArrowDownIcon className="w-4 h-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleDelete(page)}
                      disabled={busy !== null}
                      aria-label={t('pages.removePage')}
                      title={t('pages.removePage')}
                      className="p-1.5 rounded-md text-surface-400 hover:text-status-error hover:bg-surface-700 disabled:opacity-30 focus-ring"
                    >
                      <TrashIcon className="w-4 h-4" />
                    </button>
                  </div>
                );
              })}
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {pages.map((page) => (
                <button
                  key={page.slug}
                  type="button"
                  onClick={() => openPage(page.slug)}
                  className={`text-left rounded-lg overflow-hidden border bg-surface-800 transition-colors focus-ring ${
                    activePageSlug === page.slug
                      ? 'border-primary-500/60'
                      : 'border-line hover:border-line-strong'
                  }`}
                >
                  <div className="px-2.5 py-1.5 text-xs text-surface-200 border-b border-line flex items-center justify-between gap-2">
                    <span className="truncate">{page.title}</span>
                    <span className="font-mono text-[10px] text-surface-500">{page.slug}</span>
                  </div>
                  <iframe
                    title={page.title}
                    srcDoc={page.slug === activePageSlug ? currentCode || page.html : page.html}
                    sandbox="allow-scripts"
                    tabIndex={-1}
                    className="w-full h-44 bg-paper pointer-events-none"
                  />
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
