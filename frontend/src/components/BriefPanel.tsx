import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { listAssets, updateProject } from '../services/api';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import type { ProjectBrief } from '../types';

function normalizeBrief(draft: ProjectBrief): ProjectBrief | null {
  const next: ProjectBrief = {
    audience: draft.audience?.trim() || '',
    goal: draft.goal?.trim() || '',
    tone: draft.tone?.trim() || '',
    must_have: (draft.must_have || []).map((item) => item.trim()).filter(Boolean),
    avoid: draft.avoid?.trim() || '',
    references: draft.references?.trim() || '',
  };
  const hasContent =
    Boolean(next.audience) ||
    Boolean(next.goal) ||
    Boolean(next.tone) ||
    Boolean(next.avoid) ||
    Boolean(next.references) ||
    Boolean(next.must_have?.length);
  return hasContent ? next : null;
}

export default function BriefPanel() {
  const { t } = useT();
  const { briefOpen, setBriefOpen, brief, setBrief, currentProject, setCurrentProject } =
    useAppStore();
  useEscapeKey(briefOpen, () => setBriefOpen(false));
  const [audience, setAudience] = useState('');
  const [goal, setGoal] = useState('');
  const [tone, setTone] = useState('');
  const [mustHave, setMustHave] = useState('');
  const [avoid, setAvoid] = useState('');
  const [references, setReferences] = useState('');
  const [moodboard, setMoodboard] = useState<string[]>([]);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!briefOpen) return;
    setAudience(brief?.audience || '');
    setGoal(brief?.goal || '');
    setTone(brief?.tone || '');
    setMustHave((brief?.must_have || []).join(', '));
    setAvoid(brief?.avoid || '');
    setReferences(brief?.references || '');
  }, [briefOpen, brief]);

  useEffect(() => {
    if (!briefOpen || !currentProject) {
      setMoodboard([]);
      return;
    }
    let alive = true;
    listAssets(currentProject.id)
      .then((items) => {
        if (!alive) return;
        setMoodboard(
          items
            .filter((item) => (item.kind || 'asset') === 'reference')
            .map((item) => (item.note || item.name).trim())
            .filter(Boolean)
            .slice(0, 12),
        );
      })
      .catch(() => {
        if (alive) setMoodboard([]);
      });
    return () => {
      alive = false;
    };
  }, [briefOpen, currentProject]);

  if (!briefOpen) return null;

  const handleSave = async () => {
    const next = normalizeBrief({
      audience,
      goal,
      tone,
      must_have: mustHave
        .split(',')
        .map((item) => item.trim())
        .filter(Boolean)
        .slice(0, 12),
      avoid,
      references,
    });
    setSaving(true);
    try {
      if (currentProject) {
        const updated = await updateProject(currentProject.id, { brief: next });
        setBrief(updated.brief ?? next);
        setCurrentProject({ ...currentProject, brief: updated.brief ?? next });
      } else {
        setBrief(next);
      }
      toast.success(t('brief.saved'));
      setBriefOpen(false);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('brief.saveFailed'));
    } finally {
      setSaving(false);
    }
  };

  const handleClear = () => {
    setAudience('');
    setGoal('');
    setTone('');
    setMustHave('');
    setAvoid('');
    setReferences('');
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('brief.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setBriefOpen(false);
      }}
    >
      <div className="w-full max-w-xl max-h-[86vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-3">
          <div>
            <p className="exposure-label text-surface-500">{t('brief.title')}</p>
            <p className="text-sm text-surface-400">{t('brief.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={() => setBriefOpen(false)}
            aria-label={t('brief.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        <div className="space-y-3 text-xs">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            <label className="block">
              <span className="block text-surface-400 mb-1">{t('brief.audience')}</span>
              <input
                type="text"
                value={audience}
                onChange={(event) => setAudience(event.target.value)}
                placeholder={t('brief.audiencePlaceholder')}
                className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
            </label>
            <label className="block">
              <span className="block text-surface-400 mb-1">{t('brief.goal')}</span>
              <input
                type="text"
                value={goal}
                onChange={(event) => setGoal(event.target.value)}
                placeholder={t('brief.goalPlaceholder')}
                className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
            </label>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            <label className="block">
              <span className="block text-surface-400 mb-1">{t('brief.tone')}</span>
              <input
                type="text"
                value={tone}
                onChange={(event) => setTone(event.target.value)}
                placeholder={t('brief.tonePlaceholder')}
                className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
            </label>
            <label className="block">
              <span className="block text-surface-400 mb-1">{t('brief.mustHave')}</span>
              <input
                type="text"
                value={mustHave}
                onChange={(event) => setMustHave(event.target.value)}
                placeholder={t('brief.mustHavePlaceholder')}
                className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
            </label>
          </div>
          <label className="block">
            <span className="block text-surface-400 mb-1">{t('brief.avoid')}</span>
            <input
              type="text"
              value={avoid}
              onChange={(event) => setAvoid(event.target.value)}
              placeholder={t('brief.avoidPlaceholder')}
              className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
            />
          </label>
          <label className="block">
            <span className="block text-surface-400 mb-1">{t('brief.references')}</span>
            <textarea
              value={references}
              onChange={(event) => setReferences(event.target.value)}
              placeholder={t('brief.referencesPlaceholder')}
              rows={4}
              className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring resize-y"
            />
          </label>
          <div className="rounded-md bg-surface-800 border border-line px-2.5 py-2">
            <p className="exposure-label text-surface-500 mb-1">{t('brief.moodboardTitle')}</p>
            {moodboard.length > 0 ? (
              <ul className="space-y-0.5 text-[11px] text-surface-300">
                {moodboard.map((item, index) => (
                  <li key={`${item}-${index}`}>• {item}</li>
                ))}
              </ul>
            ) : (
              <p className="text-[11px] text-surface-500">{t('brief.moodboardEmpty')}</p>
            )}
          </div>
          <p className="text-[11px] text-surface-500">{t('brief.hint')}</p>
          <div className="flex flex-wrap gap-2 pt-1">
            <button
              type="button"
              onClick={() => void handleSave()}
              disabled={saving}
              className="px-3 py-1.5 rounded-md font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
            >
              {saving ? t('brief.saving') : t('brief.save')}
            </button>
            <button
              type="button"
              onClick={handleClear}
              className="px-3 py-1.5 rounded-md bg-surface-800 border border-line text-surface-200 hover:border-line-strong focus-ring"
            >
              {t('brief.clear')}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
