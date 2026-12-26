import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import {
  XMarkIcon,
  PuzzlePieceIcon,
  TrashIcon,
  ArrowDownTrayIcon,
  ArrowPathIcon,
} from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import {
  applyPluginsToProject,
  disablePlugin,
  enablePlugin,
  getExamplePlugin,
  installPlugin,
  listPlugins,
  uninstallPlugin,
} from '../services/api';
import { useT, type TranslationKey } from '../i18n';
import { THEME_IDS } from '../theme';
import type { PluginInfo } from '../types';

const BUILTIN_LABELS: Record<
  string,
  { name: TranslationKey; description: TranslationKey; category: TranslationKey }
> = {
  'seo-social': {
    name: 'plugins.catalog.seoSocial.name',
    description: 'plugins.catalog.seoSocial.description',
    category: 'plugins.catalog.seoSocial.category',
  },
  'structured-data': {
    name: 'plugins.catalog.structuredData.name',
    description: 'plugins.catalog.structuredData.description',
    category: 'plugins.catalog.structuredData.category',
  },
  'local-business': {
    name: 'plugins.catalog.localBusiness.name',
    description: 'plugins.catalog.localBusiness.description',
    category: 'plugins.catalog.localBusiness.category',
  },
  'forms-design': {
    name: 'plugins.catalog.formsDesign.name',
    description: 'plugins.catalog.formsDesign.description',
    category: 'plugins.catalog.formsDesign.category',
  },
  'brand-kit': {
    name: 'plugins.catalog.brandKit.name',
    description: 'plugins.catalog.brandKit.description',
    category: 'plugins.catalog.brandKit.category',
  },
  'typography-pairing': {
    name: 'plugins.catalog.typographyPairing.name',
    description: 'plugins.catalog.typographyPairing.description',
    category: 'plugins.catalog.typographyPairing.category',
  },
  'palette-contrast': {
    name: 'plugins.catalog.paletteContrast.name',
    description: 'plugins.catalog.paletteContrast.description',
    category: 'plugins.catalog.paletteContrast.category',
  },
  'layout-grid': {
    name: 'plugins.catalog.layoutGrid.name',
    description: 'plugins.catalog.layoutGrid.description',
    category: 'plugins.catalog.layoutGrid.category',
  },
  'motion-presets': {
    name: 'plugins.catalog.motionPresets.name',
    description: 'plugins.catalog.motionPresets.description',
    category: 'plugins.catalog.motionPresets.category',
  },
  'component-library': {
    name: 'plugins.catalog.componentLibrary.name',
    description: 'plugins.catalog.componentLibrary.description',
    category: 'plugins.catalog.componentLibrary.category',
  },
  'icon-library': {
    name: 'plugins.catalog.iconLibrary.name',
    description: 'plugins.catalog.iconLibrary.description',
    category: 'plugins.catalog.iconLibrary.category',
  },
  pwa: {
    name: 'plugins.catalog.pwa.name',
    description: 'plugins.catalog.pwa.description',
    category: 'plugins.catalog.pwa.category',
  },
  'a11y-pro': {
    name: 'plugins.catalog.a11yPro.name',
    description: 'plugins.catalog.a11yPro.description',
    category: 'plugins.catalog.a11yPro.category',
  },
  performance: {
    name: 'plugins.catalog.performance.name',
    description: 'plugins.catalog.performance.description',
    category: 'plugins.catalog.performance.category',
  },
  'rtl-ready': {
    name: 'plugins.catalog.rtlReady.name',
    description: 'plugins.catalog.rtlReady.description',
    category: 'plugins.catalog.rtlReady.category',
  },
  'legal-consent': {
    name: 'plugins.catalog.legalConsent.name',
    description: 'plugins.catalog.legalConsent.description',
    category: 'plugins.catalog.legalConsent.category',
  },
  'conversion-cta': {
    name: 'plugins.catalog.conversionCta.name',
    description: 'plugins.catalog.conversionCta.description',
    category: 'plugins.catalog.conversionCta.category',
  },
  'ecommerce-kit': {
    name: 'plugins.catalog.ecommerceKit.name',
    description: 'plugins.catalog.ecommerceKit.description',
    category: 'plugins.catalog.ecommerceKit.category',
  },
  'content-studio': {
    name: 'plugins.catalog.contentStudio.name',
    description: 'plugins.catalog.contentStudio.description',
    category: 'plugins.catalog.contentStudio.category',
  },
};

function manifestCount(plugin: PluginInfo, key: 'presets' | 'templates'): number {
  const raw = plugin.manifest?.[key];
  if (Array.isArray(raw)) return raw.length;
  return key === 'presets' ? plugin.preset_slugs.length : plugin.template_slugs.length;
}

export default function PluginsDialog() {
  const { t } = useT();
  const {
    pluginsOpen,
    setPluginsOpen,
    theme,
    setTheme,
    currentProject,
    activePageSlug,
    setPages,
    setCurrentCode,
    bumpPreviewRefresh,
  } = useAppStore();
  const [plugins, setPlugins] = useState<PluginInfo[]>([]);
  const [catalog, setCatalog] = useState<PluginInfo[]>([]);
  const [manifestText, setManifestText] = useState('');
  const [busy, setBusy] = useState(false);
  const [busySlug, setBusySlug] = useState<string | null>(null);
  const [applying, setApplying] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!pluginsOpen) return;
    let alive = true;
    setLoading(true);
    listPlugins()
      .then((data) => {
        if (!alive) return;
        setPlugins(data.plugins);
        setCatalog(data.catalog);
      })
      .catch(() => {
        if (!alive) return;
        setPlugins([]);
        setCatalog([]);
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [pluginsOpen]);

  if (!pluginsOpen) return null;

  const pluginName = (plugin: PluginInfo) => {
    const label = BUILTIN_LABELS[plugin.slug];
    return label ? t(label.name) : plugin.name;
  };

  const pluginDescription = (plugin: PluginInfo) => {
    const label = BUILTIN_LABELS[plugin.slug];
    return label ? t(label.description) : plugin.description;
  };

  const pluginCategory = (plugin: PluginInfo) => {
    const label = BUILTIN_LABELS[plugin.slug];
    if (label) return t(label.category);
    return plugin.category || t('plugins.categories.custom');
  };

  const activeCount = [...catalog, ...plugins].filter((item) => item.enabled).length;

  const handleToggle = async (plugin: PluginInfo) => {
    if (busySlug) return;
    setBusySlug(plugin.slug);
    try {
      const updated = plugin.enabled
        ? await disablePlugin(plugin.slug)
        : await enablePlugin(plugin.slug);
      const update = (items: PluginInfo[]) =>
        items.map((item) => (item.slug === updated.slug ? updated : item));
      if (plugin.builtin) setCatalog(update);
      else setPlugins(update);
      toast.success(
        updated.enabled
          ? t('plugins.connected', { name: pluginName(plugin) })
          : t('plugins.disconnected', { name: pluginName(plugin) }),
      );
    } catch (err) {
      toast.error(
        err instanceof Error
          ? err.message
          : t(plugin.enabled ? 'plugins.disconnectFailed' : 'plugins.connectFailed'),
      );
    } finally {
      setBusySlug(null);
    }
  };

  const handleApply = async () => {
    if (!currentProject || applying) return;
    setApplying(true);
    try {
      const result = await applyPluginsToProject(currentProject.id);
      setPages(result.pages);
      const active =
        result.pages.find((page) => page.slug === activePageSlug) ??
        result.pages.find((page) => page.is_home) ??
        result.pages[0];
      if (active) setCurrentCode(active.html, { resetHistory: true });
      else if (result.current_code) setCurrentCode(result.current_code, { resetHistory: true });
      bumpPreviewRefresh();
      toast.success(t('plugins.applied', { count: result.applied.length }));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('plugins.applyFailed'));
    } finally {
      setApplying(false);
    }
  };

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

  const renderPluginCard = (plugin: PluginInfo) => (
    <li
      key={plugin.slug}
      className="rounded-lg bg-surface-800 border border-line px-3 py-2.5 flex items-start gap-2"
    >
      <PuzzlePieceIcon className="w-4 h-4 text-primary-400 mt-0.5 shrink-0" />
      <div className="flex-1 min-w-0">
        <div className="flex flex-wrap items-center gap-1.5">
          <p className="text-sm text-surface-100">{pluginName(plugin)}</p>
          <span className="font-mono text-[10px] text-surface-500">v{plugin.version}</span>
          <span className="font-mono text-[9px] uppercase tracking-wide px-1.5 py-0.5 rounded bg-surface-900 border border-line text-surface-400">
            {pluginCategory(plugin)}
          </span>
        </div>
        {pluginDescription(plugin) && (
          <p className="text-xs text-surface-400 mt-0.5">{pluginDescription(plugin)}</p>
        )}
        <p className="text-[10px] text-surface-500 mt-1">
          {t('plugins.counts', {
            presets: manifestCount(plugin, 'presets'),
            templates: manifestCount(plugin, 'templates'),
          })}
        </p>
      </div>
      <div className="flex items-center gap-1 shrink-0">
        <button
          type="button"
          onClick={() => void handleToggle(plugin)}
          disabled={busySlug === plugin.slug}
          aria-pressed={plugin.enabled}
          className={`px-2.5 py-1 rounded-md text-[11px] font-medium border transition-colors focus-ring disabled:opacity-40 ${
            plugin.enabled
              ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
              : 'bg-surface-900 border-line text-surface-300 hover:text-surface-100'
          }`}
        >
          {plugin.enabled ? t('plugins.disconnect') : t('plugins.connect')}
        </button>
        {!plugin.builtin && (
          <button
            type="button"
            onClick={() => void handleUninstall(plugin)}
            aria-label={t('plugins.uninstall')}
            title={t('plugins.uninstall')}
            className="p-1.5 rounded-md text-surface-400 hover:text-status-error hover:bg-surface-700 focus-ring"
          >
            <TrashIcon className="w-4 h-4" />
          </button>
        )}
      </div>
    </li>
  );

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
            {THEME_IDS.map((item) => (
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
          <p className="text-[11px] text-surface-400 mt-2">{t(`plugins.themeDesc.${theme}`)}</p>
          <p className="text-[11px] text-surface-500 mt-1">{t('plugins.themeHint')}</p>
        </section>

        <section className="mb-4">
          <div className="flex flex-wrap items-start justify-between gap-2 mb-2">
            <div>
              <p className="exposure-label text-surface-500">{t('plugins.catalogTitle')}</p>
              <p className="text-[11px] text-surface-500 mt-0.5">{t('plugins.catalogSubtitle')}</p>
            </div>
            {currentProject && (
              <button
                type="button"
                onClick={() => void handleApply()}
                disabled={applying || activeCount === 0}
                className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs bg-surface-800 border border-line text-surface-200 hover:text-surface-100 disabled:opacity-40 focus-ring"
              >
                <ArrowPathIcon className={`w-3.5 h-3.5 ${applying ? 'animate-spin' : ''}`} />
                {applying ? t('plugins.applying') : t('plugins.applyToProject')}
              </button>
            )}
          </div>
          {loading ? (
            <p className="text-sm text-surface-400">{t('plugins.loading')}</p>
          ) : catalog.length === 0 ? (
            <p className="text-sm text-surface-400">{t('plugins.empty')}</p>
          ) : (
            <div className="space-y-4">
              {(['design', 'launch'] as const).map((group) => {
                const items = catalog.filter((item) => (item.group || 'launch') === group);
                if (items.length === 0) return null;
                if (group === 'launch') {
                  return (
                    <details
                      key={group}
                      className="rounded-lg border border-line bg-surface-900/40 p-2"
                    >
                      <summary className="cursor-pointer exposure-label text-surface-500">
                        {t('plugins.groupLaunch')}
                      </summary>
                      <p className="text-[11px] text-surface-500 mt-1 mb-2">
                        {t('plugins.groupLaunchHint')}
                      </p>
                      <ul className="space-y-2">{items.map(renderPluginCard)}</ul>
                    </details>
                  );
                }
                return (
                  <div key={group}>
                    <p className="exposure-label text-surface-500">{t('plugins.groupDesign')}</p>
                    <p className="text-[11px] text-surface-500 mb-2">
                      {t('plugins.groupDesignHint')}
                    </p>
                    <ul className="space-y-2">{items.map(renderPluginCard)}</ul>
                  </div>
                );
              })}
            </div>
          )}
        </section>

        <section className="mb-4">
          <p className="exposure-label text-surface-500 mb-2">{t('plugins.installedTitle')}</p>
          {loading ? (
            <p className="text-sm text-surface-400">{t('plugins.loading')}</p>
          ) : plugins.length === 0 ? (
            <p className="text-sm text-surface-400">{t('plugins.empty')}</p>
          ) : (
            <ul className="space-y-2">{plugins.map(renderPluginCard)}</ul>
          )}
        </section>

        <details className="rounded-lg bg-surface-800 border border-line p-3">
          <summary className="cursor-pointer exposure-label text-surface-500">
            {t('plugins.installTitle')}
          </summary>
          <div className="flex flex-wrap items-center justify-between gap-2 mt-2 mb-2">
            <span className="text-[11px] text-surface-500">{t('plugins.installHint')}</span>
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
              className="px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
            >
              {busy ? t('plugins.installing') : t('plugins.install')}
            </button>
          </div>
        </details>
      </div>
    </div>
  );
}
