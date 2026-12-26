import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import {
  XMarkIcon,
  ClipboardIcon,
  TrashIcon,
  ArrowTopRightOnSquareIcon,
  GlobeAltIcon,
  CheckCircleIcon,
  ChatBubbleLeftRightIcon,
} from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import {
  addDomain,
  createShare,
  deleteDomain,
  deleteShare,
  listDomains,
  listShares,
  verifyDomain,
} from '../services/api';
import { useT } from '../i18n';
import type { CustomDomain, ShareLink } from '../types';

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
  const [links, setLinks] = useState<ShareLink[]>([]);
  const [domains, setDomains] = useState<CustomDomain[]>([]);
  const [pageSlug, setPageSlug] = useState<string>('');
  const [expires, setExpires] = useState<string>('');
  const [domainInput, setDomainInput] = useState('');
  const [selectedDomainId, setSelectedDomainId] = useState('');
  const [busy, setBusy] = useState(false);
  const [domainBusy, setDomainBusy] = useState(false);

  useEffect(() => {
    if (!shareOpen || !currentProject) return;
    setPageSlug(activePageSlug ?? '');
    let alive = true;
    listShares(currentProject.id)
      .then((items) => {
        if (alive) setLinks(items);
      })
      .catch(() => {
        if (alive) setLinks([]);
      });
    let loadDomains: typeof listDomains | null = null;
    try {
      if (typeof listDomains === 'function') loadDomains = listDomains;
    } catch {
      loadDomains = null;
    }
    if (loadDomains) {
      loadDomains(currentProject.id)
        .then((items) => {
          if (!alive) return;
          setDomains(items);
          const firstVerified = items.find((item) => item.verified);
          setSelectedDomainId(firstVerified ? String(firstVerified.id) : '');
        })
        .catch(() => {
          if (alive) setDomains([]);
        });
    }
    return () => {
      alive = false;
    };
  }, [shareOpen, currentProject, activePageSlug]);

  if (!shareOpen) return null;

  const handleCreate = async () => {
    if (!currentProject || busy) return;
    setBusy(true);
    try {
      const link = await createShare(currentProject.id, {
        page_slug: pageSlug || null,
        expires_in_hours: expires ? Number(expires) : null,
        domain_id: selectedDomainId ? Number(selectedDomainId) : null,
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

  const handleAddDomain = async () => {
    if (!currentProject || !domainInput.trim() || domainBusy) return;
    setDomainBusy(true);
    try {
      const created = await addDomain(currentProject.id, domainInput.trim());
      setDomains((prev) => [...prev.filter((item) => item.id !== created.id), created]);
      setDomainInput('');
      toast.success(t('share.domainAdded'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('share.domainAddFailed'));
    } finally {
      setDomainBusy(false);
    }
  };

  const handleVerifyDomain = async (domain: CustomDomain) => {
    if (!currentProject || domainBusy) return;
    setDomainBusy(true);
    try {
      const updated = await verifyDomain(currentProject.id, domain.id);
      setDomains((prev) => prev.map((item) => (item.id === updated.id ? updated : item)));
      if (updated.verified) {
        setSelectedDomainId(String(updated.id));
        toast.success(t('share.domainVerified'));
      } else {
        toast.error(t('share.domainNotVerified'));
      }
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('share.domainVerifyFailed'));
    } finally {
      setDomainBusy(false);
    }
  };

  const handleDeleteDomain = async (domain: CustomDomain) => {
    if (!currentProject) return;
    try {
      await deleteDomain(currentProject.id, domain.id);
      setDomains((prev) => prev.filter((item) => item.id !== domain.id));
      if (selectedDomainId === String(domain.id)) setSelectedDomainId('');
      toast.success(t('share.domainDeleted'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('share.domainDeleteFailed'));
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
              {domains.some((domain) => domain.verified) && (
                <label className="text-xs text-surface-400">
                  <span className="block mb-1">{t('share.domain')}</span>
                  <select
                    value={selectedDomainId}
                    onChange={(event) => setSelectedDomainId(event.target.value)}
                    className="rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
                  >
                    <option value="">{t('share.defaultDomain')}</option>
                    {domains
                      .filter((domain) => domain.verified)
                      .map((domain) => (
                        <option key={domain.id} value={domain.id}>
                          {domain.domain}
                        </option>
                      ))}
                  </select>
                </label>
              )}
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
                      rel="noreferrer"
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

            <div className="mt-5 border-t border-line pt-4 space-y-2">
              <div className="flex items-center gap-2">
                <GlobeAltIcon className="w-4 h-4 text-surface-400" aria-hidden="true" />
                <p className="exposure-label text-surface-500">{t('share.domainsTitle')}</p>
              </div>
              <p className="text-[11px] text-surface-500">{t('share.domainsHint')}</p>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={domainInput}
                  onChange={(event) => setDomainInput(event.target.value)}
                  placeholder={t('share.domainPlaceholder')}
                  aria-label={t('share.domainPlaceholder')}
                  className="flex-1 min-w-0 rounded-md bg-surface-800 border border-line px-2.5 py-1.5 text-xs text-surface-100 placeholder:text-surface-500 focus-ring"
                />
                <button
                  type="button"
                  onClick={() => void handleAddDomain()}
                  disabled={domainBusy || !domainInput.trim()}
                  className="px-3 py-1.5 rounded-md text-xs font-medium bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
                >
                  {t('share.addDomain')}
                </button>
              </div>
              {domains.length > 0 && (
                <ul className="space-y-2">
                  {domains.map((domain) => (
                    <li
                      key={domain.id}
                      className="rounded-lg bg-surface-800 border border-line px-3 py-2 space-y-1.5"
                    >
                      <div className="flex items-center gap-2">
                        <span className="flex-1 min-w-0 font-mono text-[11px] text-surface-200 truncate">
                          {domain.domain}
                        </span>
                        {domain.verified ? (
                          <span className="inline-flex items-center gap-1 text-[10px] text-status-success">
                            <CheckCircleIcon className="w-3.5 h-3.5" />
                            {t('share.verified')}
                          </span>
                        ) : (
                          <button
                            type="button"
                            onClick={() => void handleVerifyDomain(domain)}
                            disabled={domainBusy}
                            className="px-2 py-1 rounded-md text-[10px] bg-surface-900 border border-line text-surface-300 hover:text-surface-100 disabled:opacity-40 focus-ring"
                          >
                            {t('share.verifyDomain')}
                          </button>
                        )}
                        <button
                          type="button"
                          onClick={() => void handleDeleteDomain(domain)}
                          aria-label={t('share.deleteDomain')}
                          title={t('share.deleteDomain')}
                          className="p-1 rounded-md text-surface-400 hover:text-status-error focus-ring"
                        >
                          <TrashIcon className="w-3.5 h-3.5" />
                        </button>
                      </div>
                      {!domain.verified && (
                        <div className="rounded-md bg-surface-900 border border-line px-2 py-1.5 font-mono text-[10px] text-surface-400 space-y-0.5">
                          <p>
                            TXT {domain.dns.txt_name} = {domain.dns.txt_value}
                          </p>
                          {domain.dns.cname_target && (
                            <p>
                              CNAME {domain.dns.cname_name} → {domain.dns.cname_target}
                            </p>
                          )}
                        </div>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
