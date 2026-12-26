import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon, ArrowTopRightOnSquareIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { deployProject, listDeployments, rollbackDeployment } from '../services/api';
import { useT } from '../i18n';
import type { Deployment } from '../types';

export default function DeployDialog() {
  const { t } = useT();
  const { deployOpen, setDeployOpen, currentProject, pages, activePageSlug } = useAppStore();
  const [provider, setProvider] = useState<'netlify' | 'github_pages'>('netlify');
  const [pageSlug, setPageSlug] = useState('');
  const [allPages, setAllPages] = useState(false);
  const [siteId, setSiteId] = useState('');
  const [repo, setRepo] = useState('');
  const [busy, setBusy] = useState(false);
  const [force, setForce] = useState(false);
  const [gateError, setGateError] = useState<string | null>(null);
  const [resultUrl, setResultUrl] = useState<string | null>(null);
  const [history, setHistory] = useState<Deployment[]>([]);

  useEffect(() => {
    if (!deployOpen || !currentProject) return;
    setPageSlug(activePageSlug ?? '');
    setResultUrl(null);
    setGateError(null);
    setForce(false);
    let alive = true;
    listDeployments(currentProject.id)
      .then((items) => {
        if (alive) setHistory(items);
      })
      .catch(() => {
        if (alive) setHistory([]);
      });
    return () => {
      alive = false;
    };
  }, [deployOpen, currentProject, activePageSlug]);

  if (!deployOpen) return null;

  const handleDeploy = async () => {
    if (!currentProject || busy) return;
    setBusy(true);
    setResultUrl(null);
    setGateError(null);
    try {
      const result = await deployProject(currentProject.id, {
        provider,
        page_slug: allPages ? null : pageSlug || null,
        all_pages: allPages,
        site_id: provider === 'netlify' && siteId.trim() ? siteId.trim() : null,
        repo: provider === 'github_pages' && repo.trim() ? repo.trim() : null,
        force,
      });
      setResultUrl(result.url);
      toast.success(t('deploy.done'));
      const items = await listDeployments(currentProject.id).catch(() => []);
      setHistory(items);
    } catch (err) {
      const message = err instanceof Error ? err.message : t('deploy.failed');
      if (message.toLowerCase().includes('quality gate')) setGateError(message);
      toast.error(message);
    } finally {
      setBusy(false);
    }
  };

  const handleRollback = async (deploymentId: number) => {
    if (!currentProject || busy) return;
    setBusy(true);
    try {
      const result = await rollbackDeployment(currentProject.id, deploymentId);
      setResultUrl(result.url);
      toast.success(t('deploy.rolledBack'));
      const items = await listDeployments(currentProject.id).catch(() => []);
      setHistory(items);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('deploy.rollbackFailed'));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('deploy.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setDeployOpen(false);
      }}
    >
      <div className="w-full max-w-lg max-h-[80vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-3">
          <div>
            <p className="exposure-label text-surface-500">{t('deploy.title')}</p>
            <p className="text-sm text-surface-400">{t('deploy.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={() => setDeployOpen(false)}
            aria-label={t('deploy.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        {!currentProject ? (
          <p className="text-sm text-surface-400">{t('deploy.needProject')}</p>
        ) : (
          <>
            <div className="space-y-2 text-xs">
              <label className="block">
                <span className="block text-surface-400 mb-1">{t('deploy.provider')}</span>
                <select
                  value={provider}
                  onChange={(event) =>
                    setProvider(event.target.value as 'netlify' | 'github_pages')
                  }
                  className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
                >
                  <option value="netlify">Netlify</option>
                  <option value="github_pages">GitHub Pages</option>
                </select>
              </label>

              {pages.length > 0 && (
                <>
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={allPages}
                      onChange={(event) => setAllPages(event.target.checked)}
                      className="accent-primary-500"
                    />
                    <span className="text-surface-300">{t('deploy.allPages')}</span>
                  </label>
                  {allPages ? (
                    <p className="text-surface-500 text-[11px]">{t('deploy.allPagesHint')}</p>
                  ) : (
                    <label className="block">
                      <span className="block text-surface-400 mb-1">{t('deploy.page')}</span>
                      <select
                        value={pageSlug}
                        onChange={(event) => setPageSlug(event.target.value)}
                        className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
                      >
                        <option value="">{t('deploy.homePage')}</option>
                        {pages.map((page) => (
                          <option key={page.slug} value={page.slug}>
                            {page.title}
                          </option>
                        ))}
                      </select>
                    </label>
                  )}
                </>
              )}

              {provider === 'netlify' ? (
                <label className="block">
                  <span className="block text-surface-400 mb-1">{t('deploy.siteId')}</span>
                  <input
                    type="text"
                    value={siteId}
                    onChange={(event) => setSiteId(event.target.value)}
                    placeholder={t('deploy.siteIdPlaceholder')}
                    className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
                  />
                </label>
              ) : (
                <label className="block">
                  <span className="block text-surface-400 mb-1">{t('deploy.repo')}</span>
                  <input
                    type="text"
                    value={repo}
                    onChange={(event) => setRepo(event.target.value)}
                    placeholder="owner/repo"
                    className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
                  />
                </label>
              )}

              <p className="text-surface-500 text-[11px]">
                {provider === 'netlify' ? t('deploy.netlifyHint') : t('deploy.githubHint')}
              </p>

              {gateError && (
                <div className="rounded-md bg-status-error/10 border border-status-error/40 px-3 py-2 text-[11px] text-surface-200">
                  <p>{gateError}</p>
                  <label className="mt-1.5 inline-flex items-center gap-1.5 text-surface-300">
                    <input
                      type="checkbox"
                      checked={force}
                      onChange={(event) => setForce(event.target.checked)}
                      className="accent-primary-500"
                    />
                    {t('deploy.force')}
                  </label>
                </div>
              )}

              <button
                type="button"
                onClick={() => void handleDeploy()}
                disabled={busy}
                className="w-full px-3 py-2 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
              >
                {busy ? t('deploy.deploying') : t('deploy.deploy')}
              </button>

              {resultUrl && (
                <a
                  href={resultUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-1.5 rounded-md bg-surface-800 border border-line px-3 py-2 text-primary-300 hover:text-primary-200 focus-ring"
                >
                  <ArrowTopRightOnSquareIcon className="w-4 h-4" />
                  <span className="truncate">{resultUrl}</span>
                </a>
              )}
            </div>

            {history.length > 0 && (
              <div className="mt-4 border-t border-line pt-3">
                <p className="exposure-label text-surface-500 mb-1.5">{t('deploy.history')}</p>
                <ul className="space-y-1">
                  {history.slice(0, 5).map((item) => (
                    <li key={item.id} className="flex items-center justify-between gap-2 text-xs">
                      <span className="text-surface-400">{item.provider}</span>
                      {item.url ? (
                        <a
                          href={item.url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-primary-300 hover:text-primary-200 truncate focus-ring"
                        >
                          {item.url}
                        </a>
                      ) : (
                        <span className="text-surface-500">{item.status}</span>
                      )}
                      <button
                        type="button"
                        onClick={() => void handleRollback(item.id)}
                        disabled={busy}
                        className="px-2 py-0.5 rounded border border-line text-[11px] text-surface-300 hover:text-surface-100 hover:border-line-strong disabled:opacity-40 focus-ring"
                      >
                        {t('deploy.rollback')}
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}
