import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import {
  XMarkIcon,
  PuzzlePieceIcon,
  TrashIcon,
  ArrowDownTrayIcon,
  ArrowPathIcon,
  SparklesIcon,
  SwatchIcon,
  RectangleStackIcon,
  WrenchScrewdriverIcon,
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
import { useEscapeKey } from '../hooks/useEscapeKey';
import { THEME_IDS } from '../theme';
import { parseJsonObject } from '../utils/json';
import type { PluginInfo } from '../types';

const BUILTIN_LABELS: Record<
  string,
  { name: TranslationKey; description: TranslationKey; category: TranslationKey }
> = {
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
  'a11y-pro': {
    name: 'plugins.catalog.a11yPro.name',
    description: 'plugins.catalog.a11yPro.description',
    category: 'plugins.catalog.a11yPro.category',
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

const POSTPROCESS_KEYS: Record<string, TranslationKey> = {
  seo: 'plugins.postprocess.seo',
  a11y: 'plugins.postprocess.a11y',
  performance: 'plugins.postprocess.performance',
  rtl: 'plugins.postprocess.rtl',
  consent: 'plugins.postprocess.consent',
  schema: 'plugins.postprocess.schema',
  localbusiness: 'plugins.postprocess.localbusiness',
  netlifyforms: 'plugins.postprocess.netlifyforms',
  pwa: 'plugins.postprocess.pwa',
  motion: 'plugins.postprocess.motion',
  components: 'plugins.postprocess.components',
  icons: 'plugins.postprocess.icons',
};

type ManifestPreset = {
  name?: unknown;
  description?: unknown;
  swatch?: unknown;
};

type ManifestTemplate = {
  name?: unknown;
  description?: unknown;
  html?: unknown;
};

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function manifestPresets(plugin: PluginInfo): ManifestPreset[] {
  const raw = plugin.manifest?.presets;
  if (!Array.isArray(raw)) return [];
  return raw.filter(isRecord);
}

function manifestTemplates(plugin: PluginInfo): ManifestTemplate[] {
  const raw = plugin.manifest?.templates;
  if (!Array.isArray(raw)) return [];
  return raw.filter(isRecord);
}

function manifestPostprocess(plugin: PluginInfo): string[] {
  const raw = plugin.manifest?.postprocess;
  if (Array.isArray(raw)) return raw.filter((item): item is string => typeof item === 'string');
  if (typeof raw === 'string' && raw.trim()) return [raw.trim()];
  return [];
}

function manifestPrompt(plugin: PluginInfo): string {
  const raw = plugin.manifest?.prompt;
  return typeof raw === 'string' ? raw.trim() : '';
}

function manifestHasSnippet(plugin: PluginInfo, key: 'head' | 'body'): boolean {
  const raw = plugin.manifest?.[key];
  return typeof raw === 'string' && raw.trim().length > 0;
}

function manifestCount(plugin: PluginInfo, key: 'presets' | 'templates'): number {
  const raw = plugin.manifest?.[key];
  if (Array.isArray(raw)) return raw.length;
  return key === 'presets' ? plugin.preset_slugs.length : plugin.template_slugs.length;
}

function swatchColors(preset: ManifestPreset): string[] {
  if (!Array.isArray(preset.swatch)) return [];
  return preset.swatch.filter(
    (color): color is string => typeof color === 'string' && color.trim().length > 0,
  );
}

export default function PluginsDialog() {
  const { t } = useT();
  const {
    pluginsOpen,
    setPluginsOpen,
    setTemplatesOpen,
    theme,
    setTheme,
    currentProject,
    activePageSlug,
    setPages,
    setCurrentCode,
    bumpPreviewRefresh,
  } = useAppStore();
  useEscapeKey(pluginsOpen, () => setPluginsOpen(false));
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
    const parsed = parseJsonObject(manifestText);
    if (!parsed) {
      toast.error(t('plugins.invalidJson'));
      return;
    }
    setBusy(true);
    try {
      const installed = await installPlugin(parsed);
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

  const openTemplatesGallery = () => {
    setPluginsOpen(false);
    setTemplatesOpen(true);
  };

  const renderPluginCard = (plugin: PluginInfo) => {
    const presets = manifestPresets(plugin);
    const templates = manifestTemplates(plugin);
    const postprocess = manifestPostprocess(plugin);
    const prompt = manifestPrompt(plugin);
    const hasHead = manifestHasSnippet(plugin, 'head');
    const hasBody = manifestHasSnippet(plugin, 'body');
    const hasExtras =
      presets.length > 0 ||
      templates.length > 0 ||
      postprocess.length > 0 ||
      prompt.length > 0 ||
      hasHead ||
      hasBody;
    return (
      <li
        key={plugin.slug}
        className="rounded-lg bg-surface-800 border border-line p-3 flex flex-col gap-3"
      >
        <div className="flex items-start gap-2">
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
        </div>

        {presets.length > 0 && (
          <div>
            <p className="flex items-center gap-1 text-[10px] uppercase tracking-wide text-surface-500 mb-1.5">
              <SwatchIcon className="w-3.5 h-3.5" aria-hidden="true" />
              {t('plugins.presetsLabel')}
            </p>
            <div className="flex flex-wrap gap-1.5">
              {presets.map((preset, index) => {
                const colors = swatchColors(preset);
                const name =
                  typeof preset.name === 'string' && preset.name.trim()
                    ? preset.name
                    : t('plugins.unnamedPreset');
                const description =
                  typeof preset.description === 'string' ? preset.description : '';
                return (
                  <div
                    key={`${plugin.slug}-preset-${index}`}
                    className="flex items-center gap-2 rounded-md bg-surface-900 border border-line px-2 py-1.5 min-w-0"
                  >
                    <span
                      className="flex shrink-0 overflow-hidden rounded-full border border-line"
                      aria-hidden="true"
                    >
                      {(colors.length ? colors : ['#44403c', '#a8a29e'])
                        .slice(0, 3)
                        .map((color, colorIndex) => (
                          <span
                            key={colorIndex}
                            className="h-4 w-4"
                            style={{ backgroundColor: color }}
                          />
                        ))}
                    </span>
                    <span className="min-w-0">
                      <span className="block text-[11px] text-surface-100">{name}</span>
                      {description && (
                        <span className="block text-[10px] text-surface-500">{description}</span>
                      )}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {templates.length > 0 && (
          <div>
            <p className="flex items-center gap-1 text-[10px] uppercase tracking-wide text-surface-500 mb-1.5">
              <RectangleStackIcon className="w-3.5 h-3.5" aria-hidden="true" />
              {t('plugins.templatesLabel')}
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              {templates.map((template, index) => {
                const name =
                  typeof template.name === 'string' && template.name.trim()
                    ? template.name
                    : t('plugins.unnamedTemplate');
                const description =
                  typeof template.description === 'string' ? template.description : '';
                const html = typeof template.html === 'string' ? template.html : '';
                return (
                  <div
                    key={`${plugin.slug}-template-${index}`}
                    className="min-w-0 overflow-hidden rounded-md bg-surface-900 border border-line"
                  >
                    {html ? (
                      <div className="h-24 overflow-hidden border-b border-line bg-white">
                        <iframe
                          title={t('plugins.previewAria', { name })}
                          srcDoc={html}
                          sandbox=""
                          tabIndex={-1}
                          aria-hidden="true"
                          loading="lazy"
                          className="w-[720px] h-[420px] origin-top-left scale-[0.26] border-0 pointer-events-none"
                        />
                      </div>
                    ) : (
                      <div className="flex h-24 items-center justify-center border-b border-line bg-surface-950 text-[10px] text-surface-500">
                        {t('plugins.noPreview')}
                      </div>
                    )}
                    <div className="p-2">
                      <p className="truncate text-[11px] text-surface-100">{name}</p>
                      {description && (
                        <p className="text-[10px] text-surface-500 line-clamp-2">{description}</p>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {prompt && (
          <div>
            <p className="flex items-center gap-1 text-[10px] uppercase tracking-wide text-surface-500 mb-1.5">
              <SparklesIcon className="w-3.5 h-3.5" aria-hidden="true" />
              {t('plugins.promptLabel')}
            </p>
            <p className="rounded-md bg-surface-900 border border-line px-2.5 py-2 text-[11px] leading-relaxed text-surface-300">
              {prompt}
            </p>
          </div>
        )}

        {postprocess.length > 0 && (
          <div>
            <p className="flex items-center gap-1 text-[10px] uppercase tracking-wide text-surface-500 mb-1.5">
              <WrenchScrewdriverIcon className="w-3.5 h-3.5" aria-hidden="true" />
              {t('plugins.postprocessLabel')}
            </p>
            <div className="flex flex-wrap gap-1.5">
              {postprocess.map((step) => (
                <span
                  key={step}
                  className="px-2 py-1 rounded-full bg-surface-900 border border-line text-[10px] text-surface-300"
                >
                  {POSTPROCESS_KEYS[step] ? t(POSTPROCESS_KEYS[step]) : step}
                </span>
              ))}
            </div>
          </div>
        )}

        {(hasHead || hasBody) && (
          <div className="flex flex-wrap gap-1.5">
            {hasHead && (
              <span className="px-2 py-1 rounded-full bg-surface-900 border border-line text-[10px] text-surface-300">
                {t('plugins.snippetHead')}
              </span>
            )}
            {hasBody && (
              <span className="px-2 py-1 rounded-full bg-surface-900 border border-line text-[10px] text-surface-300">
                {t('plugins.snippetBody')}
              </span>
            )}
          </div>
        )}

        {!hasExtras && <p className="text-[11px] text-surface-500">{t('plugins.noExtras')}</p>}

        {hasExtras && (
          <div className="flex flex-wrap gap-1.5 text-[10px] text-surface-500">
            {prompt && <span>· {t('plugins.afterPrompt')}</span>}
            {presets.length > 0 && <span>· {t('plugins.afterPresets')}</span>}
            {templates.length > 0 && <span>· {t('plugins.afterTemplates')}</span>}
            {postprocess.length > 0 && <span>· {t('plugins.afterPostprocess')}</span>}
          </div>
        )}
      </li>
    );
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
      <div className="w-full max-w-4xl max-h-[86vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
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

        <section className="mb-4 rounded-lg bg-surface-800 border border-line p-3">
          <p className="exposure-label text-surface-500 mb-2">{t('plugins.usageTitle')}</p>
          <ol className="grid gap-2 text-xs text-surface-300 sm:grid-cols-2">
            <li className="rounded-md bg-surface-900 border border-line p-2">
              {t('plugins.usageStep1')}
            </li>
            <li className="rounded-md bg-surface-900 border border-line p-2">
              {t('plugins.usageStep2')}
            </li>
            <li className="rounded-md bg-surface-900 border border-line p-2">
              {t('plugins.usageStep3')}
            </li>
            <li className="rounded-md bg-surface-900 border border-line p-2">
              {t('plugins.usageStep4')}
            </li>
          </ol>
          <div className="mt-3">
            <button
              type="button"
              onClick={openTemplatesGallery}
              className="px-2.5 py-1.5 rounded-md text-xs bg-surface-900 border border-line text-surface-200 hover:text-surface-100 focus-ring"
            >
              {t('plugins.openTemplates')}
            </button>
          </div>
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
            <div>
              <p className="exposure-label text-surface-500">{t('plugins.groupDesign')}</p>
              <p className="text-[11px] text-surface-500 mb-2">{t('plugins.groupDesignHint')}</p>
              <ul className="space-y-2">{catalog.map(renderPluginCard)}</ul>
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
