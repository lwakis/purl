import { useEffect, useMemo, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { applyContent, auditContent, extractContent, saveProjectVersion } from '../services/api';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import type { ContentAuditIssue, ContentItem } from '../types';

export default function ContentPanel() {
  const { t } = useT();
  const {
    contentOpen,
    setContentOpen,
    currentCode,
    commitCode,
    currentProject,
    activePageSlug,
    pages,
    upsertPage,
  } = useAppStore();
  useEscapeKey(contentOpen, () => setContentOpen(false));
  const [items, setItems] = useState<ContentItem[]>([]);
  const [audit, setAudit] = useState<ContentAuditIssue[]>([]);
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [filter, setFilter] = useState('');
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!contentOpen || !currentCode) return;
    let alive = true;
    setLoading(true);
    setError(null);
    Promise.all([extractContent(currentCode), auditContent(currentCode)])
      .then(([result, issues]) => {
        if (!alive) return;
        setItems(result);
        setAudit(issues);
        setDrafts(Object.fromEntries(result.map((item) => [item.selector, item.text])));
      })
      .catch((err) => {
        if (alive) setError(err instanceof Error ? err.message : t('content.loadFailed'));
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [contentOpen, currentCode, t]);

  const visible = useMemo(() => {
    const query = filter.trim().toLowerCase();
    if (!query) return items;
    return items.filter(
      (item) =>
        item.text.toLowerCase().includes(query) ||
        item.tag.toLowerCase().includes(query) ||
        item.section_id.toLowerCase().includes(query),
    );
  }, [items, filter]);

  const changed = useMemo(
    () => items.filter((item) => (drafts[item.selector] ?? item.text) !== item.text),
    [items, drafts],
  );

  if (!contentOpen) return null;

  const handleSave = async () => {
    if (saving) return;
    if (!changed.length) {
      toast(t('content.noChanges'));
      return;
    }
    setSaving(true);
    try {
      const result = await applyContent(
        currentCode,
        changed.map((item) => ({
          selector: item.selector,
          text: drafts[item.selector] ?? item.text,
        })),
      );
      commitCode(result.code);
      if (currentProject) {
        saveProjectVersion(currentProject.id, result.code, 'Content edits').catch(() => {});
      }
      if (activePageSlug) {
        const page = pages.find((item) => item.slug === activePageSlug);
        if (page) upsertPage({ ...page, html: result.code });
      }
      toast.success(t('content.saved', { count: result.updated }));
      setContentOpen(false);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('content.saveFailed'));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('content.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setContentOpen(false);
      }}
    >
      <div className="w-full max-w-2xl max-h-[86vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-3">
          <div>
            <p className="exposure-label text-surface-500">{t('content.title')}</p>
            <p className="text-sm text-surface-400">{t('content.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={() => setContentOpen(false)}
            aria-label={t('content.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        <div className="flex flex-wrap items-center gap-2 mb-3">
          <input
            type="text"
            value={filter}
            onChange={(event) => setFilter(event.target.value)}
            placeholder={t('content.filterPlaceholder')}
            aria-label={t('content.filterPlaceholder')}
            className="flex-1 min-w-[12rem] rounded-md bg-surface-800 border border-line px-2.5 py-1.5 text-xs text-surface-100 placeholder:text-surface-500 focus-ring"
          />
          <span className="text-[11px] text-surface-500">
            {t('content.changed', { count: changed.length })}
          </span>
        </div>

        {audit.length > 0 && (
          <div className="mb-3 rounded-md border border-status-warning/40 bg-surface-800 p-2.5">
            <p className="exposure-label text-surface-500 mb-1">
              {t('content.auditTitle', { count: audit.length })}
            </p>
            <ul className="space-y-1 text-[11px] text-surface-300">
              {audit.slice(0, 8).map((issue, index) => (
                <li key={`${issue.category}-${issue.message}-${index}`}>
                  <span className="exposure-label text-status-warning mr-1">{issue.severity}</span>
                  {issue.message}
                </li>
              ))}
            </ul>
          </div>
        )}

        {loading ? (
          <div className="space-y-2">
            {[1, 2, 3, 4].map((item) => (
              <div key={item} className="skeleton h-10 rounded-md" />
            ))}
          </div>
        ) : error ? (
          <p className="text-sm text-status-error">{error}</p>
        ) : visible.length === 0 ? (
          <p className="text-sm text-surface-400">{t('content.empty')}</p>
        ) : (
          <ul className="space-y-2">
            {visible.map((item) => (
              <li key={item.selector} className="rounded-md bg-surface-800 border border-line p-2">
                <div className="flex items-center gap-1.5 mb-1">
                  <span className="font-mono text-[10px] uppercase px-1.5 py-0.5 rounded bg-surface-900 border border-line text-surface-400">
                    {item.tag}
                  </span>
                  {item.section_id && (
                    <span className="font-mono text-[10px] text-surface-500 truncate">
                      {item.section_id}
                    </span>
                  )}
                </div>
                <input
                  type="text"
                  value={drafts[item.selector] ?? item.text}
                  onChange={(event) =>
                    setDrafts((prev) => ({ ...prev, [item.selector]: event.target.value }))
                  }
                  aria-label={`${item.tag} ${item.section_id}`.trim()}
                  className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-xs text-surface-100 focus-ring"
                />
              </li>
            ))}
          </ul>
        )}

        <div className="flex justify-end gap-2 mt-4">
          <button
            type="button"
            onClick={() => setContentOpen(false)}
            className="px-3 py-1.5 rounded-md text-xs bg-surface-800 border border-line text-surface-200 hover:border-line-strong focus-ring"
          >
            {t('content.cancel')}
          </button>
          <button
            type="button"
            onClick={() => void handleSave()}
            disabled={saving || loading || changed.length === 0}
            className="px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
          >
            {saving ? t('content.saving') : t('content.save')}
          </button>
        </div>
      </div>
    </div>
  );
}
