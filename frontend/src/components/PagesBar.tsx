import { useState } from 'react';
import { AdjustmentsHorizontalIcon, XMarkIcon, Squares2X2Icon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { useT } from '../i18n';

export default function PagesBar() {
  const { t } = useT();
  const {
    pages,
    activePageSlug,
    setActivePageSlug,
    currentCode,
    setCurrentCode,
    setSiteStructureOpen,
  } = useAppStore();
  const [canvasOpen, setCanvasOpen] = useState(false);

  if (pages.length === 0) return null;

  const openPage = (slug: string) => {
    const store = useAppStore.getState();
    if (store.activePageSlug) {
      const current = store.pages.find((page) => page.slug === store.activePageSlug);
      if (current) store.upsertPage({ ...current, html: store.currentCode });
    }
    const target = store.pages.find((page) => page.slug === slug);
    if (!target) return;
    setActivePageSlug(target.slug);
    setCurrentCode(target.html, { resetHistory: true });
    setCanvasOpen(false);
  };

  return (
    <>
      <div className="flex items-center gap-1.5 mb-2 overflow-x-auto pb-1">
        {pages.map((page) => (
          <button
            key={page.slug}
            type="button"
            onClick={() => openPage(page.slug)}
            aria-pressed={activePageSlug === page.slug}
            className={`px-2.5 py-1 rounded-md text-xs whitespace-nowrap border transition-colors focus-ring ${
              activePageSlug === page.slug
                ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
                : 'bg-surface-900 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong'
            }`}
          >
            {page.title}
          </button>
        ))}
        <button
          type="button"
          onClick={() => setSiteStructureOpen(true)}
          className="ml-auto inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs whitespace-nowrap bg-surface-900 border border-line text-surface-400 hover:text-surface-100 hover:border-line-strong focus-ring"
        >
          <AdjustmentsHorizontalIcon className="w-3.5 h-3.5" />
          {t('pages.structure')}
        </button>
        <button
          type="button"
          onClick={() => setCanvasOpen(true)}
          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs whitespace-nowrap bg-surface-900 border border-line text-surface-400 hover:text-surface-100 hover:border-line-strong focus-ring"
        >
          <Squares2X2Icon className="w-3.5 h-3.5" />
          {t('pages.canvas')}
        </button>
      </div>

      {canvasOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/80 p-4"
          role="dialog"
          aria-modal="true"
          aria-label={t('pages.canvasTitle')}
          onClick={(event) => {
            if (event.target === event.currentTarget) setCanvasOpen(false);
          }}
        >
          <div className="w-full max-w-5xl max-h-[88vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
            <div className="flex items-center justify-between mb-3">
              <p className="exposure-label text-surface-500">{t('pages.canvasTitle')}</p>
              <button
                type="button"
                onClick={() => setCanvasOpen(false)}
                aria-label={t('pages.closeCanvas')}
                className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
              >
                <XMarkIcon className="w-4 h-4" aria-hidden="true" />
              </button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {pages.map((page) => (
                <button
                  key={page.slug}
                  type="button"
                  onClick={() => openPage(page.slug)}
                  className={`text-left rounded-lg overflow-hidden border bg-surface-800 transition-colors focus-ring ${
                    activePageSlug === page.slug
                      ? 'border-primary-500/60'
                      : 'border-line hover:border-line-strong'
                  }`}
                >
                  <div className="px-2.5 py-1.5 text-xs text-surface-200 border-b border-line flex items-center justify-between gap-2">
                    <span className="truncate">{page.title}</span>
                    <span className="font-mono text-[10px] text-surface-500">{page.slug}</span>
                  </div>
                  <iframe
                    title={page.title}
                    srcDoc={page.slug === activePageSlug ? currentCode || page.html : page.html}
                    sandbox="allow-scripts"
                    tabIndex={-1}
                    className="w-full h-44 bg-paper pointer-events-none"
                  />
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
