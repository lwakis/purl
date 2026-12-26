import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { ChevronLeftIcon, ChevronRightIcon, XMarkIcon } from '@heroicons/react/24/outline';
import { splitSections } from '../utils/sections';
import { useT } from '../i18n';

const PRESENT_SCRIPT = `<script>
(function () {
  window.addEventListener('message', function (e) {
    var data = e.data;
    if (!data || data.type !== 'purl:present') { return; }
    var target = null;
    try {
      target = document.querySelector('[data-purl-section="' + data.section + '"]');
    } catch (err) {}
    if (target) { target.scrollIntoView({ behavior: 'auto', block: 'start' }); }
  });
})();
</script>`;

interface PresentationModeProps {
  code: string;
  title: string;
  onClose: () => void;
}

export default function PresentationMode({ code, title, onClose }: PresentationModeProps) {
  const { t } = useT();
  const sections = useMemo(() => splitSections(code), [code]);
  const [index, setIndex] = useState(0);
  const iframeRef = useRef<HTMLIFrameElement>(null);
  const total = sections.length;
  const current = sections[index];

  const sendSection = useCallback(
    (nextIndex: number) => {
      const section = sections[nextIndex];
      if (!section) return;
      iframeRef.current?.contentWindow?.postMessage(
        { type: 'purl:present', section: section.id },
        '*',
      );
    },
    [sections],
  );

  useEffect(() => {
    sendSection(index);
  }, [index, sendSection]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        event.preventDefault();
        onClose();
      } else if (event.key === 'ArrowRight' || event.key === 'ArrowDown' || event.key === ' ') {
        event.preventDefault();
        setIndex((value) => Math.min(Math.max(total - 1, 0), value + 1));
      } else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') {
        event.preventDefault();
        setIndex((value) => Math.max(0, value - 1));
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose, total]);

  const documentHtml = useMemo(() => code + PRESENT_SCRIPT, [code]);

  return (
    <div
      data-testid="presentation-mode"
      role="dialog"
      aria-modal="true"
      aria-label={t('presentation.title')}
      className="fixed inset-0 z-[70] flex flex-col bg-black"
    >
      <div className="flex items-center justify-between gap-3 px-4 py-2 bg-surface-900 border-b border-line text-surface-200">
        <div className="min-w-0">
          <p className="text-xs font-medium truncate">{title}</p>
          <p className="text-[11px] text-surface-500 truncate">{current?.title || ''}</p>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="font-mono text-[11px] text-surface-400 mr-1">
            {total ? `${index + 1} / ${total}` : '0 / 0'}
          </span>
          <button
            type="button"
            onClick={() => setIndex((value) => Math.max(0, value - 1))}
            disabled={index <= 0}
            aria-label={t('presentation.prev')}
            className="p-1.5 rounded-md text-surface-300 hover:text-surface-100 hover:bg-surface-700 disabled:opacity-30 focus-ring"
          >
            <ChevronLeftIcon className="w-4 h-4" />
          </button>
          <button
            type="button"
            onClick={() => setIndex((value) => Math.min(Math.max(total - 1, 0), value + 1))}
            disabled={index >= total - 1}
            aria-label={t('presentation.next')}
            className="p-1.5 rounded-md text-surface-300 hover:text-surface-100 hover:bg-surface-700 disabled:opacity-30 focus-ring"
          >
            <ChevronRightIcon className="w-4 h-4" />
          </button>
          <button
            type="button"
            onClick={onClose}
            aria-label={t('presentation.close')}
            className="p-1.5 rounded-md text-surface-300 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" />
          </button>
        </div>
      </div>
      <div className="flex-1 min-h-0 bg-surface-950">
        <iframe
          ref={iframeRef}
          srcDoc={documentHtml}
          onLoad={() => sendSection(index)}
          sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"
          title={t('presentation.iframeTitle')}
          className="w-full h-full border-0 bg-white"
        />
      </div>
      <div className="px-4 py-1.5 text-center text-[11px] text-surface-500 bg-surface-900 border-t border-line">
        {t('presentation.hint')}
      </div>
    </div>
  );
}
