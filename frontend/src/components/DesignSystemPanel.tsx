import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { exportDesignSystem, extractDesignSystem, updateDesignSystem } from '../services/api';
import { useT } from '../i18n';
import type { DesignSystem } from '../types';

const COLOR_KEYS = ['primary', 'background', 'surface', 'text', 'muted', 'accent', 'border'];
const EXPORT_FORMATS = [
  { format: 'design-md', label: 'DESIGN.md', ext: 'md' },
  { format: 'tokens', label: 'tokens.json', ext: 'json' },
  { format: 'tailwind', label: 'tailwind.config.js', ext: 'js' },
  { format: 'figma', label: 'figma-variables.json', ext: 'json' },
  { format: 'shadcn', label: 'shadcn-theme.css', ext: 'css' },
];

function emptyDesignSystem(): DesignSystem {
  return {
    name: 'Brand',
    source: 'manual',
    locked: false,
    tokens: {
      colors: {
        background: '#F7F5F0',
        surface: '#FFFFFF',
        text: '#171614',
        muted: '#6B665E',
        primary: '#D8492F',
        accent: '#F06A52',
        border: '#E4DFD5',
      },
      fonts: { display: 'Space Grotesk', body: 'DM Sans', google_fonts: [] },
      spacing: ['4px', '8px', '16px', '24px', '32px', '48px', '64px'],
      radii: ['0px', '8px', '16px'],
      shadows: [],
      type_scale: {},
    },
    components: [],
    notes: '',
  };
}

export default function DesignSystemPanel() {
  const { t } = useT();
  const {
    designSystemOpen,
    setDesignSystemOpen,
    designSystem,
    setDesignSystem,
    currentProject,
    currentCode,
  } = useAppStore();
  const [draft, setDraft] = useState<DesignSystem>(designSystem ?? emptyDesignSystem());
  const [url, setUrl] = useState('');
  const [busy, setBusy] = useState<string | null>(null);

  useEffect(() => {
    if (designSystemOpen) {
      setDraft(designSystem ? structuredClone(designSystem) : emptyDesignSystem());
    }
  }, [designSystemOpen, designSystem]);

  if (!designSystemOpen) return null;

  const setColor = (key: string, value: string) => {
    setDraft((prev) => ({
      ...prev,
      tokens: { ...prev.tokens, colors: { ...prev.tokens.colors, [key]: value } },
    }));
  };

  const setFont = (key: 'display' | 'body', value: string) => {
    setDraft((prev) => ({
      ...prev,
      tokens: { ...prev.tokens, fonts: { ...prev.tokens.fonts, [key]: value } },
    }));
  };

  const handleSave = async () => {
    if (!currentProject) {
      toast.error(t('ds.needProject'));
      return;
    }
    setBusy('save');
    try {
      const saved = await updateDesignSystem(currentProject.id, draft);
      setDesignSystem(saved);
      toast.success(t('ds.saved'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('ds.saveFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleExtractCode = async () => {
    if (!currentProject || !currentCode) return;
    setBusy('code');
    try {
      const result = await extractDesignSystem(currentProject.id, { code: currentCode });
      setDesignSystem(result.design_system);
      setDraft(structuredClone(result.design_system));
      toast.success(t('ds.extracted'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('ds.extractFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleExtractUrl = async () => {
    if (!currentProject || !url.trim()) return;
    setBusy('url');
    try {
      const result = await extractDesignSystem(currentProject.id, { url: url.trim() });
      setDesignSystem(result.design_system);
      setDraft(structuredClone(result.design_system));
      toast.success(t('ds.extracted'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('ds.extractFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleExport = async (format: string, ext: string) => {
    if (!currentProject) return;
    setBusy(`export-${format}`);
    try {
      const blob = await exportDesignSystem(currentProject.id, format);
      const objectUrl = URL.createObjectURL(blob);
      const anchor = document.createElement('a');
      anchor.href = objectUrl;
      anchor.download = `design-system.${ext}`;
      anchor.click();
      URL.revokeObjectURL(objectUrl);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('ds.exportFailed'));
    } finally {
      setBusy(null);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('ds.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setDesignSystemOpen(false);
      }}
    >
      <div className="w-full max-w-xl max-h-[85vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-3">
          <div>
            <p className="exposure-label text-surface-500">{t('ds.title')}</p>
            <p className="text-sm text-surface-400">{t('ds.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={() => setDesignSystemOpen(false)}
            aria-label={t('ds.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        <div className="space-y-3 text-xs">
          <div className="grid grid-cols-2 gap-2">
            <label className="block">
              <span className="block text-surface-400 mb-1">{t('ds.name')}</span>
              <input
                type="text"
                value={draft.name}
                onChange={(event) => setDraft((prev) => ({ ...prev, name: event.target.value }))}
                className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
            </label>
            <label className="flex items-center gap-2 mt-5">
              <input
                type="checkbox"
                checked={draft.locked}
                onChange={(event) =>
                  setDraft((prev) => ({ ...prev, locked: event.target.checked }))
                }
                className="accent-primary-500"
              />
              <span className="text-surface-300">{t('ds.locked')}</span>
            </label>
          </div>

          <div>
            <p className="exposure-label text-surface-500 mb-1.5">{t('ds.colors')}</p>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
              {COLOR_KEYS.map((key) => (
                <label
                  key={key}
                  className="flex items-center gap-2 rounded-md bg-surface-800 border border-line px-2 py-1.5"
                >
                  <input
                    type="color"
                    value={draft.tokens.colors[key] || '#000000'}
                    onChange={(event) => setColor(key, event.target.value)}
                    aria-label={key}
                    className="w-6 h-6 rounded border-0 bg-transparent p-0"
                  />
                  <span className="flex-1 min-w-0">
                    <span className="block text-surface-400 text-[10px]">{key}</span>
                    <input
                      type="text"
                      value={draft.tokens.colors[key] || ''}
                      onChange={(event) => setColor(key, event.target.value)}
                      className="w-full bg-transparent text-surface-100 font-mono text-[11px] outline-none"
                    />
                  </span>
                </label>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-2">
            <label className="block">
              <span className="block text-surface-400 mb-1">{t('ds.fontDisplay')}</span>
              <input
                type="text"
                value={draft.tokens.fonts.display}
                onChange={(event) => setFont('display', event.target.value)}
                className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
            </label>
            <label className="block">
              <span className="block text-surface-400 mb-1">{t('ds.fontBody')}</span>
              <input
                type="text"
                value={draft.tokens.fonts.body}
                onChange={(event) => setFont('body', event.target.value)}
                className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
            </label>
          </div>

          <div className="flex flex-wrap gap-1.5">
            {draft.tokens.spacing.map((step) => (
              <span
                key={step}
                className="px-2 py-0.5 rounded bg-surface-800 border border-line font-mono text-[11px] text-surface-300"
              >
                {step}
              </span>
            ))}
            {draft.tokens.radii.map((radius) => (
              <span
                key={radius}
                className="px-2 py-0.5 rounded bg-surface-800 border border-line font-mono text-[11px] text-surface-300"
              >
                r {radius}
              </span>
            ))}
          </div>

          <div className="border-t border-line pt-3 space-y-2">
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => void handleExtractCode()}
                disabled={!currentProject || !currentCode || busy !== null}
                className="px-2.5 py-1.5 rounded-md bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
              >
                {busy === 'code' ? t('ds.extracting') : t('ds.extractCode')}
              </button>
              <button
                type="button"
                onClick={() => void handleSave()}
                disabled={!currentProject || busy !== null}
                className="px-2.5 py-1.5 rounded-md bg-primary-600 text-white hover:bg-primary-500 disabled:opacity-40 focus-ring"
              >
                {busy === 'save' ? t('ds.saving') : t('ds.save')}
              </button>
            </div>
            <div className="flex gap-2">
              <input
                type="url"
                value={url}
                onChange={(event) => setUrl(event.target.value)}
                placeholder="https://example.com"
                className="flex-1 min-w-0 rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
              <button
                type="button"
                onClick={() => void handleExtractUrl()}
                disabled={!currentProject || !url.trim() || busy !== null}
                className="px-2.5 py-1.5 rounded-md bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
              >
                {busy === 'url' ? t('ds.extracting') : t('ds.extractUrl')}
              </button>
            </div>
          </div>

          <div className="border-t border-line pt-3">
            <p className="exposure-label text-surface-500 mb-1.5">{t('ds.export')}</p>
            <div className="flex flex-wrap gap-1.5">
              {EXPORT_FORMATS.map((item) => (
                <button
                  key={item.format}
                  type="button"
                  onClick={() => void handleExport(item.format, item.ext)}
                  disabled={!currentProject || busy !== null}
                  className="px-2 py-1 rounded-md bg-surface-800 border border-line text-surface-300 hover:text-surface-100 hover:border-line-strong disabled:opacity-40 focus-ring font-mono text-[11px]"
                >
                  {item.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
