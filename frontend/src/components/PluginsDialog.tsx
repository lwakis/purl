import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import {
  XMarkIcon,
  PuzzlePieceIcon,
  TrashIcon,
  ArrowDownTrayIcon,
} from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { getExamplePlugin, installPlugin, listPlugins, uninstallPlugin } from '../services/api';
import { useT } from '../i18n';
import type { PluginInfo, ThemeId } from '../types';

const THEMES: ThemeId[] = ['darkroom', 'graphite', 'amber'];

export default function PluginsDialog() {
  const { t } = useT();
  const { pluginsOpen, setPluginsOpen, theme, setTheme } = useAppStore();
  const [plugins, setPlugins] = useState<PluginInfo[]>([]);
  const [manifestText, setManifestText] = useState('');
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!pluginsOpen) return;
    let alive = true;
    setLoading(true);
    listPlugins()
      .then((items) => {
        if (alive) setPlugins(items);
      })
      .catch(() => {
        if (alive) setPlugins([]);
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [pluginsOpen]);

  if (!pluginsOpen) return null;

  const handleInstall = async () => {
    if (!manifestText.trim() || busy) return;
    let parsed: unknown;
    try {
      parsed = JSON.parse(manifestText);
    } catch {
      toast.error(t('plugins.invalidJson'));
      return;
    }
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
      toast.error(t('plugins.invalidJson'));
      return;
    }
    setBusy(true);
    try {
      const installed = await installPlugin(parsed as Record<string, unknown>);
      setPlugins((prev) => [...prev.filter((item) => item.slug !== installed.slug), installed]);
      setManifestText('');
      toast.success(t('plugins.installed', { name: installed.name }));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('plugins.installFailed'));
    } finally {
      setBusy(false);
    }
  };

  const handleUninstall = async (plugin: PluginInfo) => {
    try {
      await uninstallPlugin(plugin.slug);
      setPlugins((prev) => prev.filter((item) => item.slug !== plugin.slug));
      toast.success(t('plugins.uninstalled', { name: plugin.name }));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('plugins.uninstallFailed'));
    }
  };

  const handleExample = async () => {
    try {
      const example = await getExamplePlugin();
      setManifestText(JSON.stringify(example, null, 2));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('plugins.exampleFailed'));
    }
  };

  const handleFile = (file: File | undefined) => {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => setManifestText(String(reader.result || ''));
    reader.readAsText(file);
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('plugins.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setPluginsOpen(false);
      }}
    >
      <div className="w-full max-w-2xl max-h-[86vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-4">
          <div>
            <p className="exposure-label text-surface-500">{t('plugins.title')}</p>
            <p className="text-sm text-surface-400">{t('plugins.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={() => setPluginsOpen(false)}
            aria-label={t('plugins.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        <section className="mb-4 rounded-lg bg-surface-800 border border-line p-3">
          <p className="exposure-label text-surface-500 mb-2">{t('plugins.themeTitle')}</p>
          <div className="flex flex-wrap gap-2">
            {THEMES.map((item) => (
              <button
                key={item}
                type="button"
                onClick={() => setTheme(item)}
                aria-pressed={theme === item}
                className={`px-3 py-1.5 rounded-md text-xs border transition-colors focus-ring ${
                  theme === item
                    ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
                    : 'bg-surface-900 border-line text-surface-300 hover:text-surface-100'
                }`}
              >
                {t(`plugins.theme.${item}`)}
              </button>
            ))}
          </div>
          <p className="text-[11px] text-surface-500 mt-2">{t('plugins.themeHint')}</p>
        </section>

        <section className="mb-4">
          <p className="exposure-label text-surface-500 mb-2">{t('plugins.installedTitle')}</p>
          {loading ? (
            <p className="text-sm text-surface-400">{t('plugins.loading')}</p>
          ) : plugins.length === 0 ? (
            <p className="text-sm text-surface-400">{t('plugins.empty')}</p>
          ) : (
            <ul className="space-y-2">
              {plugins.map((plugin) => (
                <li
                  key={plugin.slug}
                  className="rounded-lg bg-surface-800 border border-line px-3 py-2 flex items-start gap-2"
                >
                  <PuzzlePieceIcon className="w-4 h-4 text-primary-400 mt-0.5 shrink-0" />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm text-surface-100">
                      {plugin.name}{' '}
                      <span className="font-mono text-[10px] text-surface-500">
                        v{plugin.version}
                      </span>
                    </p>
                    {plugin.description && (
                      <p className="text-xs text-surface-400">{plugin.description}</p>
                    )}
                    <p className="text-[10px] text-surface-500 mt-1">
                      {t('plugins.counts', {
                        presets: plugin.preset_slugs.length,
                        templates: plugin.template_slugs.length,
                      })}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => void handleUninstall(plugin)}
                    aria-label={t('plugins.uninstall')}
                    title={t('plugins.uninstall')}
                    className="p-1.5 rounded-md text-surface-400 hover:text-status-error hover:bg-surface-700 focus-ring"
                  >
                    <TrashIcon className="w-4 h-4" />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="rounded-lg bg-surface-800 border border-line p-3">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
            <p className="exposure-label text-surface-500">{t('plugins.installTitle')}</p>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => void handleExample()}
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs bg-surface-900 border border-line text-surface-300 hover:text-surface-100 focus-ring"
              >
                <ArrowDownTrayIcon className="w-3.5 h-3.5" />
                {t('plugins.loadExample')}
              </button>
              <label className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs bg-surface-900 border border-line text-surface-300 hover:text-surface-100 cursor-pointer focus-ring">
                {t('plugins.chooseFile')}
                <input
                  type="file"
                  accept="application/json,.json"
                  className="sr-only"
                  onChange={(event) => handleFile(event.target.files?.[0])}
                />
              </label>
            </div>
          </div>
          <textarea
            value={manifestText}
            onChange={(event) => setManifestText(event.target.value)}
            aria-label={t('plugins.manifestAria')}
            placeholder={t('plugins.manifestPlaceholder')}
            rows={7}
            className="w-full rounded-md bg-surface-900 border border-line px-3 py-2 font-mono text-[11px] text-surface-200 placeholder:text-surface-500 focus-ring resize-y"
          />
          <div className="flex justify-end mt-2">
            <button
              type="button"
              onClick={() => void handleInstall()}
              disabled={busy || !manifestText.trim()}
              className="px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-500 disabled:opacity-40 focus-ring"
            >
              {busy ? t('plugins.installing') : t('plugins.install')}
            </button>
          </div>
        </section>
      </div>
    </div>
  );
}
