import { useCallback, useEffect, useRef, useState } from 'react';
import toast from 'react-hot-toast';
import { CheckIcon, SparklesIcon, TrashIcon, XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { useGeneration } from '../hooks/useGeneration';
import { createComment, deleteComment, listComments, updateComment } from '../services/api';
import { useT } from '../i18n';
import type { ReviewComment } from '../types';

interface DraftPin {
  x: number;
  y: number;
}

export default function ReviewOverlay() {
  const { t } = useT();
  const {
    currentProject,
    activePageSlug,
    reviewMode,
    reviewComments,
    setReviewComments,
    setReviewMode,
    setPendingReviewCommentIds,
    currentCode,
  } = useAppStore();
  const { iterate } = useGeneration();
  const [draft, setDraft] = useState<DraftPin | null>(null);
  const [text, setText] = useState('');
  const [author, setAuthor] = useState('Designer');
  const [activeId, setActiveId] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const overlayRef = useRef<HTMLDivElement>(null);

  const pageSlug = activePageSlug || '';

  const load = useCallback(async () => {
    if (!currentProject) return;
    try {
      const items = await listComments(currentProject.id);
      setReviewComments(items);
    } catch {
      toast.error(t('review.loadFailed'));
    }
  }, [currentProject, setReviewComments, t]);

  useEffect(() => {
    if (!currentProject || !reviewMode) return;
    void load();
  }, [currentProject, reviewMode, load]);

  useEffect(() => {
    if (!reviewMode) {
      setDraft(null);
      setActiveId(null);
    }
  }, [reviewMode]);

  if (!reviewMode) return null;

  const visible = reviewComments.filter((item) => item.page_slug === pageSlug);
  const active = visible.find((item) => item.id === activeId) || null;

  const handleOverlayClick = (event: React.MouseEvent<HTMLDivElement>) => {
    if (event.target !== event.currentTarget) return;
    const rect = overlayRef.current?.getBoundingClientRect();
    if (!rect) return;
    const x = Math.min(100, Math.max(0, ((event.clientX - rect.left) / rect.width) * 100));
    const y = Math.min(100, Math.max(0, ((event.clientY - rect.top) / rect.height) * 100));
    setDraft({ x, y });
    setActiveId(null);
    setText('');
  };

  const handleAdd = async () => {
    if (!currentProject || !draft || !text.trim() || busy) return;
    setBusy(true);
    try {
      const created = await createComment(currentProject.id, {
        page_slug: pageSlug,
        x: Number(draft.x.toFixed(2)),
        y: Number(draft.y.toFixed(2)),
        text: text.trim(),
        author: author.trim() || 'Designer',
      });
      setReviewComments([...reviewComments, created]);
      setDraft(null);
      setText('');
      toast.success(t('review.added'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('review.failed'));
    } finally {
      setBusy(false);
    }
  };

  const handleToggleStatus = async (comment: ReviewComment) => {
    if (!currentProject || busy) return;
    setBusy(true);
    try {
      const updated = await updateComment(currentProject.id, comment.id, {
        status: comment.status === 'open' ? 'resolved' : 'open',
      });
      setReviewComments(reviewComments.map((item) => (item.id === updated.id ? updated : item)));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('review.failed'));
    } finally {
      setBusy(false);
    }
  };

  const handleFixComment = (comment: ReviewComment) => {
    if (!currentCode || busy) return;
    setPendingReviewCommentIds([comment.id]);
    setActiveId(null);
    setReviewMode(false);
    toast(t('review.fixing'));
    void iterate(t('review.fixPrompt', { text: comment.text }));
  };

  const handleFixOpen = () => {
    if (!currentCode || busy) return;
    const open = visible.filter((item) => item.status === 'open');
    if (!open.length) return;
    setPendingReviewCommentIds(open.map((item) => item.id));
    setActiveId(null);
    setReviewMode(false);
    toast(t('review.fixing'));
    void iterate(
      t('review.fixAllPrompt', {
        comments: open.map((item) => `- ${item.text}`).join('\n'),
      }),
    );
  };

  const handleDelete = async (comment: ReviewComment) => {
    if (!currentProject || busy) return;
    if (!window.confirm(t('review.deleteConfirm'))) return;
    setBusy(true);
    try {
      await deleteComment(currentProject.id, comment.id);
      setReviewComments(reviewComments.filter((item) => item.id !== comment.id));
      setActiveId(null);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('review.failed'));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      ref={overlayRef}
      data-testid="review-overlay"
      onClick={handleOverlayClick}
      className="absolute inset-0 z-20 cursor-crosshair bg-surface-950/5"
    >
      {visible.some((comment) => comment.status === 'open') && (
        <button
          type="button"
          onClick={(event) => {
            event.stopPropagation();
            handleFixOpen();
          }}
          disabled={!currentCode || busy}
          className="absolute top-2 right-2 z-30 inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-[11px] font-medium bg-surface-800 border border-line text-surface-100 hover:border-line-strong disabled:opacity-40 focus-ring shadow-overlay"
        >
          <SparklesIcon className="w-3.5 h-3.5" />
          {t('review.fixOpen', {
            count: visible.filter((comment) => comment.status === 'open').length,
          })}
        </button>
      )}

      {visible.map((comment) => (
        <button
          key={comment.id}
          type="button"
          onClick={(event) => {
            event.stopPropagation();
            setActiveId(comment.id);
            setDraft(null);
          }}
          aria-label={t('review.pinAria', {
            x: Math.round(comment.x),
            y: Math.round(comment.y),
          })}
          style={{ left: `${comment.x}%`, top: `${comment.y}%` }}
          className={`absolute -translate-x-1/2 -translate-y-full flex items-center justify-center w-6 h-6 rounded-full border text-[10px] font-mono shadow-overlay focus-ring ${
            comment.status === 'resolved'
              ? 'bg-surface-800 border-line text-surface-400'
              : 'bg-primary-600 border-primary-500 text-white'
          }`}
        >
          {comment.id}
        </button>
      ))}

      {draft && (
        <div
          style={{ left: `${draft.x}%`, top: `${draft.y}%` }}
          onClick={(event) => event.stopPropagation()}
          className="absolute z-30 w-64 -translate-x-1/2 translate-y-2 rounded-lg bg-surface-800 border border-line shadow-overlay p-3"
        >
          <p className="exposure-label text-surface-500 mb-1">{t('review.title')}</p>
          <textarea
            value={text}
            onChange={(event) => setText(event.target.value)}
            placeholder={t('review.placeholder')}
            rows={3}
            autoFocus
            className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-xs text-surface-100 placeholder:text-surface-500 focus-ring resize-y"
          />
          <label className="block mt-2">
            <span className="block text-[10px] text-surface-500 mb-1">{t('review.author')}</span>
            <input
              value={author}
              onChange={(event) => setAuthor(event.target.value)}
              className="w-full rounded-md bg-surface-900 border border-line px-2 py-1 text-xs text-surface-100 focus-ring"
            />
          </label>
          <div className="flex items-center justify-end gap-1.5 mt-2">
            <button
              type="button"
              onClick={() => setDraft(null)}
              className="px-2 py-1 rounded-md text-[11px] text-surface-400 hover:text-surface-100 focus-ring"
            >
              {t('review.cancel')}
            </button>
            <button
              type="button"
              onClick={() => void handleAdd()}
              disabled={busy || !text.trim()}
              className="px-2.5 py-1 rounded-md text-[11px] font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
            >
              {busy ? t('review.adding') : t('review.add')}
            </button>
          </div>
        </div>
      )}

      {active && (
        <div
          style={{ left: `${active.x}%`, top: `${active.y}%` }}
          onClick={(event) => event.stopPropagation()}
          className="absolute z-30 w-64 -translate-x-1/2 translate-y-2 rounded-lg bg-surface-800 border border-line shadow-overlay p-3"
        >
          <div className="flex items-start justify-between gap-2 mb-1">
            <p className="exposure-label text-surface-500">
              {active.author} ·{' '}
              {active.status === 'resolved' ? t('review.resolved') : t('review.open')}
            </p>
            <button
              type="button"
              onClick={() => setActiveId(null)}
              aria-label={t('review.close')}
              className="p-0.5 rounded text-surface-400 hover:text-surface-100 focus-ring"
            >
              <XMarkIcon className="w-3.5 h-3.5" />
            </button>
          </div>
          <p className="text-xs text-surface-200 whitespace-pre-wrap">{active.text}</p>
          <div className="flex flex-wrap items-center gap-1.5 mt-2">
            <button
              type="button"
              onClick={() => handleFixComment(active)}
              disabled={!currentCode || busy}
              className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-[11px] font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
            >
              <SparklesIcon className="w-3 h-3" />
              {t('review.fixInChat')}
            </button>
            <button
              type="button"
              onClick={() => void handleToggleStatus(active)}
              disabled={busy}
              className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-[11px] bg-surface-900 border border-line text-surface-300 hover:text-surface-100 disabled:opacity-40 focus-ring"
            >
              <CheckIcon className="w-3 h-3" />
              {active.status === 'open' ? t('review.resolve') : t('review.reopen')}
            </button>
            <button
              type="button"
              onClick={() => void handleDelete(active)}
              disabled={busy}
              aria-label={t('review.delete')}
              className="ml-auto p-1.5 rounded-md text-surface-400 hover:text-status-error hover:bg-surface-700 disabled:opacity-40 focus-ring"
            >
              <TrashIcon className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
