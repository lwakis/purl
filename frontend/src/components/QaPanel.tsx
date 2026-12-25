import { useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon, ArrowPathIcon, SparklesIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { runQa } from '../services/api';
import { useGeneration } from '../hooks/useGeneration';
import { useT } from '../i18n';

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
  } = useAppStore();
  const { iterate } = useGeneration();
  const [running, setRunning] = useState(false);

  if (!qaPanelOpen) return null;

  const handleRerun = async () => {
    if (!currentCode || running) return;
    setRunning(true);
    try {
      const report = await runQa(currentCode, {
        design_system: designSystem,
        use_browser: true,
      });
      setQaReport(report);
      toast.success(t('qa.rerunDone', { score: report.score }));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('qa.rerunFailed'));
    } finally {
      setRunning(false);
    }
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
