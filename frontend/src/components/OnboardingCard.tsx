import { useState } from 'react';
import { SparklesIcon, XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { useT } from '../i18n';

const STORAGE_KEY = 'purl-onboarding-dismissed';

function initiallyDismissed(): boolean {
  try {
    return globalThis.localStorage?.getItem(STORAGE_KEY) === '1';
  } catch {
    return false;
  }
}

export default function OnboardingCard() {
  const { t } = useT();
  const setPrompt = useAppStore((state) => state.setPrompt);
  const setPreset = useAppStore((state) => state.setPreset);
  const [dismissed, setDismissed] = useState(initiallyDismissed);

  if (dismissed) return null;

  const dismiss = () => {
    setDismissed(true);
    try {
      globalThis.localStorage?.setItem(STORAGE_KEY, '1');
    } catch {
      // storage unavailable — the card simply returns next reload
    }
  };

  const trySample = () => {
    setPrompt(t('onboarding.samplePrompt'));
    setPreset('swiss');
    dismiss();
  };

  return (
    <section
      data-testid="onboarding-card"
      aria-label={t('onboarding.title')}
      className="rounded-xl border border-line bg-surface-900/80 p-4 sm:p-5 shadow-overlay"
    >
      <div className="flex items-start justify-between gap-3 mb-3">
        <div>
          <p className="exposure-label text-primary-400">{t('onboarding.eyebrow')}</p>
          <h2 className="text-base font-semibold text-surface-100 mt-1">{t('onboarding.title')}</h2>
          <p className="text-sm text-surface-400 mt-1">{t('onboarding.subtitle')}</p>
        </div>
        <button
          type="button"
          onClick={dismiss}
          aria-label={t('onboarding.dismiss')}
          className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-800 focus-ring"
        >
          <XMarkIcon className="w-4 h-4" aria-hidden="true" />
        </button>
      </div>
      <ol className="grid gap-2 sm:grid-cols-3 mb-4">
        {(['step1', 'step2', 'step3'] as const).map((key, index) => (
          <li key={key} className="rounded-lg border border-line bg-surface-800/60 px-3 py-2">
            <span className="exposure-label text-surface-500">0{index + 1}</span>
            <p className="text-xs text-surface-200 mt-1">{t(`onboarding.${key}`)}</p>
          </li>
        ))}
      </ol>
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          onClick={trySample}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-500 focus-ring"
        >
          <SparklesIcon className="w-3.5 h-3.5" aria-hidden="true" />
          {t('onboarding.trySample')}
        </button>
        <button
          type="button"
          onClick={dismiss}
          className="px-3 py-1.5 rounded-md text-xs font-medium bg-surface-800 border border-line text-surface-300 hover:text-surface-100 hover:border-line-strong focus-ring"
        >
          {t('onboarding.start')}
        </button>
      </div>
    </section>
  );
}
