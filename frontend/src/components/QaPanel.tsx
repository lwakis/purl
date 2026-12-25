import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import {
  XMarkIcon,
  ArrowPathIcon,
  SparklesIcon,
  WrenchScrewdriverIcon,
} from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import {
  autoFixQa,
  evaluateQualityGate,
  getQualityGate,
  runQa,
  saveProjectVersion,
  updateQualityGate,
} from '../services/api';
import { useGeneration } from '../hooks/useGeneration';
import { useT } from '../i18n';
import type { QualityGate, QualityGateEvaluation } from '../types';

const DEFAULT_GATE: QualityGate = {
  enabled: false,
  block_on_error: true,
  max_weight_kb: null,
  max_lcp_ms: null,
  max_cls: null,
  max_requests: null,
  fail_on_categories: [],
};

const SEVERITY_ORDER: Record<string, number> = { error: 0, warning: 1, info: 2 };

export default function QaPanel() {
  const { t } = useT();
  const {
    qaPanelOpen,
    setQaPanelOpen,
    qaReport,
    setQaReport,
    currentCode,
    designSystem,
    isGenerating,
    currentProject,
    commitCode,
    activePageSlug,
    pages,
    upsertPage,
  } = useAppStore();
  const { iterate } = useGeneration();
  const [running, setRunning] = useState(false);
  const [autoFixing, setAutoFixing] = useState(false);
  const [gate, setGate] = useState<QualityGate>(DEFAULT_GATE);
  const [gateResult, setGateResult] = useState<QualityGateEvaluation | null>(null);
  const [savingGate, setSavingGate] = useState(false);

  useEffect(() => {
    if (!qaPanelOpen || !currentProject || typeof getQualityGate !== 'function') return;
    let alive = true;
    getQualityGate(currentProject.id)
      .then((value) => {
        if (alive) setGate(value);
      })
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, [qaPanelOpen, currentProject]);

  if (!qaPanelOpen) return null;

  const evaluateIfEnabled = async (
    report: Parameters<typeof setQaReport>[0],
    codeOverride?: string,
  ) => {
    if (!currentProject || !gate.enabled || typeof evaluateQualityGate !== 'function') return;
    try {
      const result = await evaluateQualityGate(currentProject.id, codeOverride ?? currentCode);
      setGateResult(result.quality_gate);
      if (report) setQaReport(result.report);
    } catch {
      // Evaluation is best-effort; the QA report is already visible.
    }
  };

  const handleRerun = async () => {
    if (!currentCode || running) return;
    setRunning(true);
    try {
      const report = await runQa(currentCode, {
        design_system: designSystem,
        use_browser: true,
      });
      setQaReport(report);
      await evaluateIfEnabled(report);
      toast.success(t('qa.rerunDone', { score: report.score }));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('qa.rerunFailed'));
    } finally {
      setRunning(false);
    }
  };

  const handleAutoFix = async () => {
    if (!currentCode || autoFixing) return;
    setAutoFixing(true);
    try {
      const fixed = await autoFixQa(currentCode);
      commitCode(fixed.code);
      if (currentProject) {
        saveProjectVersion(currentProject.id, fixed.code, 'Auto-fix QA').catch(() => {});
      }
      if (activePageSlug) {
        const page = pages.find((item) => item.slug === activePageSlug);
        if (page) upsertPage({ ...page, html: fixed.code });
      }
      const report = await runQa(fixed.code, {
        design_system: designSystem,
        use_browser: false,
      });
      setQaReport(report);
      await evaluateIfEnabled(report, fixed.code);
      toast.success(t('qa.autoFixed', { count: fixed.fixes.length }));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('qa.rerunFailed'));
    } finally {
      setAutoFixing(false);
    }
  };

  const handleSaveGate = async () => {
    if (!currentProject || savingGate) return;
    setSavingGate(true);
    try {
      const saved = await updateQualityGate(currentProject.id, gate);
      setGate(saved);
      toast.success(t('qa.gateSaved'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('qa.rerunFailed'));
    } finally {
      setSavingGate(false);
    }
  };

  const setGateNumber = (key: keyof QualityGate, value: string) => {
    setGate((prev) => ({ ...prev, [key]: value.trim() === '' ? null : Number(value) }));
  };

  const handleFix = () => {
    if (!qaReport || isGenerating) return;
    const issues = qaReport.issues
      .filter((issue) => issue.severity === 'error' || issue.severity === 'warning')
      .slice(0, 12)
      .map((issue) => `- [${issue.severity}/${issue.category}] ${issue.message}`)
      .join('\n');
    if (!issues) return;
    iterate(t('qa.fixMessage', { issues }));
    setQaPanelOpen(false);
  };

  const issues = [...(qaReport?.issues ?? [])].sort(
    (a, b) => (SEVERITY_ORDER[a.severity] ?? 9) - (SEVERITY_ORDER[b.severity] ?? 9),
  );

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('qa.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setQaPanelOpen(false);
      }}
    >
      <div className="w-full max-w-lg max-h-[80vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-3">
          <div>
            <p className="exposure-label text-surface-500">{t('qa.title')}</p>
            {qaReport ? (
              <p className="text-lg font-medium text-surface-100">
                {t('qa.score', { score: qaReport.score })}{' '}
                <span
                  className={
                    qaReport.passed ? 'text-status-success text-sm' : 'text-status-error text-sm'
                  }
                >
                  {qaReport.passed ? t('qa.passed') : t('qa.failed')}
                </span>
              </p>
            ) : (
              <p className="text-sm text-surface-400">{t('qa.empty')}</p>
            )}
          </div>
          <button
            type="button"
            onClick={() => setQaPanelOpen(false)}
            aria-label={t('qa.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        <div className="flex flex-wrap gap-2 mb-4">
          <button
            type="button"
            onClick={() => void handleRerun()}
            disabled={!currentCode || running}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
          >
            <ArrowPathIcon className={`w-3.5 h-3.5 ${running ? 'animate-spin' : ''}`} />
            {running ? t('qa.running') : t('qa.rerun')}
          </button>
          {currentCode && (
            <button
              type="button"
              onClick={() => void handleAutoFix()}
              disabled={autoFixing}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
            >
              <WrenchScrewdriverIcon className="w-3.5 h-3.5" />
              {autoFixing ? t('qa.autoFixing') : t('qa.autoFix')}
            </button>
          )}
          {qaReport && !qaReport.passed && (
            <button
              type="button"
              onClick={handleFix}
              disabled={isGenerating}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-500 disabled:opacity-40 focus-ring"
            >
              <SparklesIcon className="w-3.5 h-3.5" />
              {t('qa.fixWithAi')}
            </button>
          )}
        </div>

        {currentProject && (
          <div className="mb-4 rounded-lg bg-surface-800 border border-line p-3 space-y-2">
            <div className="flex items-center justify-between gap-2">
              <p className="exposure-label text-surface-500">{t('qa.gateTitle')}</p>
              <button
                type="button"
                onClick={() => void handleSaveGate()}
                disabled={savingGate}
                className="px-2.5 py-1 rounded-md text-xs bg-surface-900 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
              >
                {savingGate ? t('ds.saving') : t('qa.gateSave')}
              </button>
            </div>
            <div className="flex flex-wrap gap-3 text-xs text-surface-300">
              <label className="inline-flex items-center gap-1.5">
                <input
                  type="checkbox"
                  checked={gate.enabled}
                  onChange={(event) =>
                    setGate((prev) => ({ ...prev, enabled: event.target.checked }))
                  }
                  className="accent-primary-500"
                />
                {t('qa.gateEnabled')}
              </label>
              <label className="inline-flex items-center gap-1.5">
                <input
                  type="checkbox"
                  checked={gate.block_on_error}
                  onChange={(event) =>
                    setGate((prev) => ({ ...prev, block_on_error: event.target.checked }))
                  }
                  className="accent-primary-500"
                />
                {t('qa.gateBlockErrors')}
              </label>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px]">
              {(
                [
                  ['max_weight_kb', 'qa.gateWeight'],
                  ['max_lcp_ms', 'qa.gateLcp'],
                  ['max_cls', 'qa.gateCls'],
                  ['max_requests', 'qa.gateRequests'],
                ] as const
              ).map(([key, label]) => (
                <label key={key} className="block">
                  <span className="block text-surface-500 mb-1">{t(label)}</span>
                  <input
                    type="number"
                    min={0}
                    step={key === 'max_cls' ? 0.01 : 1}
                    value={gate[key] ?? ''}
                    onChange={(event) => setGateNumber(key, event.target.value)}
                    className="w-full rounded-md bg-surface-900 border border-line px-2 py-1 text-surface-100 focus-ring"
                  />
                </label>
              ))}
            </div>
            {gateResult && (
              <div className="border-t border-line pt-2 text-xs">
                <p className={gateResult.passed ? 'text-status-success' : 'text-status-error'}>
                  {gateResult.passed ? t('qa.gatePassed') : t('qa.gateFailed')}
                </p>
                {gateResult.violations.length > 0 && (
                  <ul className="mt-1 space-y-0.5 text-surface-300">
                    {gateResult.violations.slice(0, 5).map((violation, index) => (
                      <li key={`${violation.rule}-${index}`}>• {violation.message}</li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </div>
        )}

        {issues.length > 0 ? (
          <ul className="space-y-2">
            {issues.map((issue, index) => (
              <li
                key={`${issue.category}-${issue.message}-${index}`}
                className="rounded-lg bg-surface-800 border border-line px-3 py-2"
              >
                <div className="flex items-center gap-2 mb-0.5">
                  <span
                    className={`exposure-label ${
                      issue.severity === 'error'
                        ? 'text-status-error'
                        : issue.severity === 'warning'
                          ? 'text-status-warning'
                          : 'text-surface-500'
                    }`}
                  >
                    {issue.severity}
                  </span>
                  <span className="exposure-label text-surface-500">{issue.category}</span>
                  {issue.selector && (
                    <span className="font-mono text-[10px] text-surface-500 truncate">
                      {issue.selector}
                    </span>
                  )}
                </div>
                <p className="text-xs text-surface-200">{issue.message}</p>
              </li>
            ))}
          </ul>
        ) : (
          qaReport && <p className="text-sm text-surface-400">{t('qa.noIssues')}</p>
        )}
      </div>
    </div>
  );
}
