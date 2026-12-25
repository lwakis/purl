import { useState } from 'react';
import { useAppStore } from '../store/appStore';
import { useT } from '../i18n';

export default function PlanSpecPanel() {
  const { t } = useT();
  const { generationSpec, generationPlan, isGenerating } = useAppStore();
  const [open, setOpen] = useState(false);

  if (isGenerating || (!generationSpec && !generationPlan)) return null;

  return (
    <div className="mx-3 mt-3 rounded-lg border border-line bg-surface-900 px-3 py-2 text-xs">
      <button
        type="button"
        onClick={() => setOpen((value) => !value)}
        aria-expanded={open}
        className="flex w-full items-center justify-between gap-3 text-left focus-ring rounded"
      >
        <span className="exposure-label text-surface-500">{t('plan.title')}</span>
        <span className="flex items-center gap-2 text-surface-400">
          {generationSpec && (
            <span className="font-mono text-[11px]">
              {t('plan.summary', {
                type: generationSpec.page_type,
                sections: generationSpec.sections.length,
              })}
            </span>
          )}
          <span>{open ? t('plan.hide') : t('plan.show')}</span>
        </span>
      </button>
      {open && (
        <div className="mt-2 space-y-2 border-t border-line pt-2">
          {generationSpec && (
            <div>
              <p className="exposure-label text-surface-500 mb-1">{t('plan.spec')}</p>
              <p className="text-surface-200">
                {generationSpec.title}
                {generationSpec.brand ? ` · ${generationSpec.brand}` : ''}
              </p>
              {generationSpec.sections.length > 0 && (
                <ol className="mt-1.5 space-y-1">
                  {generationSpec.sections.map((section, index) => (
                    <li key={section.id} className="flex gap-2 text-surface-400">
                      <span className="font-mono text-[11px] text-surface-500">
                        {String(index + 1).padStart(2, '0')}
                      </span>
                      <span className="text-surface-200">{section.title}</span>
                      <span className="font-mono text-[11px] text-surface-500">{section.type}</span>
                    </li>
                  ))}
                </ol>
              )}
            </div>
          )}
          {generationPlan && (
            <div>
              <p className="exposure-label text-surface-500 mb-1">{t('plan.plan')}</p>
              <pre className="whitespace-pre-wrap font-sans text-[11px] leading-relaxed text-surface-400 max-h-48 overflow-auto">
                {generationPlan}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
