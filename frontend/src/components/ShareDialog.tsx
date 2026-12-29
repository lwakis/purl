import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import {
  XMarkIcon,
  ClipboardIcon,
  TrashIcon,
  ArrowTopRightOnSquareIcon,
  ChatBubbleLeftRightIcon,
} from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { createShare, deleteShare, listShares } from '../services/api';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import type { ShareLink } from '../types';

function fullUrl(link: ShareLink): string {
  if (/^https?:\/\//i.test(link.url)) return link.url;
  return `${window.location.origin}${link.path}`;
}

function reviewUrl(link: ShareLink): string {
  const base = fullUrl(link);
  return `${base}${base.includes('?') ? '&' : '?'}review=1`;
}

export default function ShareDialog() {
  const { t } = useT();
  const { shareOpen, setShareOpen, currentProject, pages, activePageSlug } = useAppStore();
  useEscapeKey(shareOpen, () => setShareOpen(false));
  const [links, setLinks] = useState<ShareLink[]>([]);
  const [pageSlug, setPageSlug] = useState<string>('');
  const [expires, setExpires] = useState<string>('');
  const [busy, setBusy] = useState(false);

  const projectId = currentProject?.id;

  useEffect(() => {
    if (!shareOpen || !projectId) return;
    setPageSlug(activePageSlug ?? '');
    let alive = true;
    listShares(projectId)
      .then((items) => {
        if (alive) setLinks(items);
      })
      .catch(() => {
        if (alive) setLinks([]);
      });
    return () => {
      alive = false;
    };
  }, [shareOpen, projectId, activePageSlug]);

  if (!shareOpen) return null;

  const handleCreate = async () => {
    if (!currentProject || busy) return;
    setBusy(true);
    try {
      const link = await createShare(currentProject.id, {
        page_slug: pageSlug || null,
        expires_in_hours: expires ? Number(expires) : null,
      });
      setLinks((prev) => [link, ...prev]);
      toast.success(t('share.created'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('share.createFailed'));
    } finally {
      setBusy(false);
    }
  };

  const handleCopy = async (link: ShareLink) => {
    try {
      await navigator.clipboard.writeText(fullUrl(link));
      toast.success(t('share.copied'));
    } catch {
      toast.error(t('share.copyFailed'));
    }
  };

  const handleCopyReview = async (link: ShareLink) => {
    try {
      await navigator.clipboard.writeText(reviewUrl(link));
      toast.success(t('share.reviewCopied'));
    } catch {
      toast.error(t('share.copyFailed'));
    }
  };

  const handleRevoke = async (link: ShareLink) => {
    try {
      await deleteShare(link.id);
      setLinks((prev) => prev.filter((item) => item.id !== link.id));
      toast.success(t('share.revoked'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('share.revokeFailed'));
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('share.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setShareOpen(false);
      }}
    >
      <div className="w-full max-w-lg max-h-[80vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-3">
          <div>
            <p className="exposure-label text-surface-500">{t('share.title')}</p>
            <p className="text-sm text-surface-400">{t('share.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={() => setShareOpen(false)}
            aria-label={t('share.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        {!currentProject ? (
          <p className="text-sm text-surface-400">{t('share.needProject')}</p>
        ) : (
          <>
            <div className="flex flex-wrap items-end gap-2 mb-4">
              {pages.length > 0 && (
                <label className="text-xs text-surface-400">
                  <span className="block mb-1">{t('share.page')}</span>
                  <select
                    value={pageSlug}
                    onChange={(event) => setPageSlug(event.target.value)}
                    className="rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
                  >
                    <option value="">{t('share.wholeSite')}</option>
                    {pages.map((page) => (
                      <option key={page.slug} value={page.slug}>
                        {page.title}
                      </option>
                    ))}
                  </select>
                </label>
              )}
              {pages.length > 0 && pageSlug === '' && (
                <p className="text-[11px] text-surface-500 max-w-[16rem]">
                  {t('share.wholeSiteHint')}
                </p>
              )}
              <label className="text-xs text-surface-400">
                <span className="block mb-1">{t('share.expires')}</span>
                <select
                  value={expires}
                  onChange={(event) => setExpires(event.target.value)}
                  className="rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
                >
                  <option value="">{t('share.never')}</option>
                  <option value="24">24 h</option>
                  <option value="168">7 d</option>
                  <option value="720">30 d</option>
                </select>
              </label>
              <button
                type="button"
                onClick={() => void handleCreate()}
                disabled={busy}
                className="px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
              >
                {busy ? t('share.creating') : t('share.create')}
              </button>
            </div>

            {links.length === 0 ? (
              <p className="text-sm text-surface-400">{t('share.empty')}</p>
            ) : (
              <ul className="space-y-2">
                {links.map((link) => (
                  <li
                    key={link.id}
                    className="rounded-lg bg-surface-800 border border-line px-3 py-2 flex items-center gap-2"
                  >
                    <div className="flex-1 min-w-0">
                      <p
                        className="font-mono text-[11px] text-surface-200 truncate"
                        title={fullUrl(link)}
                      >
                        {fullUrl(link)}
                      </p>
                      <p className="text-[10px] text-surface-500">
                        {t('share.views', { count: link.views })}
                        {link.expires_at
                          ? ` · ${t('share.expiresAt', { date: link.expires_at.slice(0, 10) })}`
                          : ''}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => void handleCopy(link)}
                      aria-label={t('share.copy')}
                      title={t('share.copy')}
                      className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
                    >
                      <ClipboardIcon className="w-4 h-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleCopyReview(link)}
                      aria-label={t('share.copyReview')}
                      title={t('share.copyReview')}
                      className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
                    >
                      <ChatBubbleLeftRightIcon className="w-4 h-4" />
                    </button>
                    <a
                      href={link.path}
                      target="_blank"
                      rel="noopener noreferrer"
                      aria-label={t('share.open')}
                      title={t('share.open')}
                      className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
                    >
                      <ArrowTopRightOnSquareIcon className="w-4 h-4" />
                    </a>
                    <button
                      type="button"
                      onClick={() => void handleRevoke(link)}
                      aria-label={t('share.revoke')}
                      title={t('share.revoke')}
                      className="p-1.5 rounded-md text-surface-400 hover:text-status-error hover:bg-surface-700 focus-ring"
                    >
                      <TrashIcon className="w-4 h-4" />
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </>
        )}
      </div>
    </div>
  );
}
