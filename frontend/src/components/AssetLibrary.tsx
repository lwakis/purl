import { useEffect, useRef, useState } from 'react';
import toast from 'react-hot-toast';
import {
  XMarkIcon,
  ArrowUpTrayIcon,
  TrashIcon,
  ClipboardIcon,
  PhotoIcon,
} from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import {
  applyDesignSystem,
  createAsset,
  deleteAsset,
  listAssets,
  patchElement,
  saveProjectVersion,
  updateDesignSystem,
} from '../services/api';
import { createDefaultDesignSystem } from '../utils/designTokens';
import { derivePaletteTokens, extractPaletteFromDataUrl } from '../utils/palette';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import { MAX_ASSET_BYTES } from '../constants';
import type { Asset, DesignSystem } from '../types';

function readDimensions(dataUrl: string): Promise<{ width: number; height: number } | null> {
  return new Promise((resolve) => {
    const image = new Image();
    image.onload = () => resolve({ width: image.naturalWidth, height: image.naturalHeight });
    image.onerror = () => resolve(null);
    image.src = dataUrl;
  });
}

export default function AssetLibrary() {
  const { t } = useT();
  const {
    assetsOpen,
    setAssetsOpen,
    currentProject,
    currentCode,
    commitCode,
    selectedElement,
    activePageSlug,
    pages,
    upsertPage,
    designSystem,
    setDesignSystem,
    setPages,
    setCurrentCode,
  } = useAppStore();
  useEscapeKey(assetsOpen, () => setAssetsOpen(false));

  const [assets, setAssets] = useState<Asset[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [tab, setTab] = useState<'assets' | 'moodboard'>('assets');
  const [noteDraft, setNoteDraft] = useState('');
  const [paletteBusy, setPaletteBusy] = useState(false);
  const [moodboardPalette, setMoodboardPalette] = useState<string[]>([]);
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!assetsOpen || !currentProject) return;
    let alive = true;
    setLoading(true);
    listAssets(currentProject.id)
      .then((items) => {
        if (alive) setAssets(items);
      })
      .catch(() => {
        if (alive) toast.error(t('assets.loadFailed'));
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [assetsOpen, currentProject, t]);

  if (!assetsOpen) return null;

  const handleUpload = async (file: File | undefined) => {
    if (!file || !currentProject) return;
    if (file.size > MAX_ASSET_BYTES) {
      toast.error(t('assets.tooLarge'));
      return;
    }
    setUploading(true);
    try {
      const dataUrl = await new Promise<string>((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ''));
        reader.onerror = () => reject(new Error('read failed'));
        reader.readAsDataURL(file);
      });
      const dimensions = await readDimensions(dataUrl);
      const created = await createAsset(currentProject.id, {
        name: file.name,
        mime: file.type || 'image/png',
        data_url: dataUrl,
        width: dimensions?.width ?? null,
        height: dimensions?.height ?? null,
        note: tab === 'moodboard' ? noteDraft.trim() || null : null,
        kind: tab === 'moodboard' ? 'reference' : 'asset',
      });
      setAssets((prev) => [created, ...prev]);
      setNoteDraft('');
      toast.success(t('assets.uploaded'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('assets.uploadFailed'));
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = '';
    }
  };

  const handleDelete = async (asset: Asset) => {
    if (!currentProject) return;
    if (!window.confirm(t('assets.deleteConfirm'))) return;
    setBusyId(asset.id);
    try {
      await deleteAsset(currentProject.id, asset.id);
      setAssets((prev) => prev.filter((item) => item.id !== asset.id));
      toast.success(t('assets.deleted'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('assets.deleteFailed'));
    } finally {
      setBusyId(null);
    }
  };

  const handleCopy = async (asset: Asset) => {
    try {
      await navigator.clipboard.writeText(asset.data_url);
      toast.success(t('assets.copied'));
    } catch {
      toast.error(t('assets.copyFailed'));
    }
  };

  const handleReplaceSelected = async (asset: Asset) => {
    if (!selectedElement || selectedElement.tag !== 'img' || !currentCode) return;
    setBusyId(asset.id);
    try {
      const patched = await patchElement(currentCode, selectedElement.selector, {
        attributes: { src: asset.data_url, alt: asset.name },
      });
      commitCode(patched);
      if (currentProject) {
        await saveProjectVersion(
          currentProject.id,
          patched,
          `Replace image with ${asset.name}`,
        ).catch(() => {});
      }
      if (activePageSlug) {
        const page = pages.find((item) => item.slug === activePageSlug);
        if (page) upsertPage({ ...page, html: patched });
      }
      toast.success(t('assets.replaced'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('assets.replaceFailed'));
    } finally {
      setBusyId(null);
    }
  };

  const visibleAssets = assets.filter(
    (asset) => (asset.kind || 'asset') === (tab === 'moodboard' ? 'reference' : 'asset'),
  );

  const handleMoodboardPalette = async () => {
    if (!currentProject || paletteBusy) return;
    const references = assets.filter((asset) => (asset.kind || 'asset') === 'reference');
    if (!references.length) {
      toast.error(t('assets.paletteEmpty'));
      return;
    }
    setPaletteBusy(true);
    try {
      const results = await Promise.allSettled(
        references.map((asset) => extractPaletteFromDataUrl(asset.data_url)),
      );
      const palette = Array.from(
        new Set(results.flatMap((result) => (result.status === 'fulfilled' ? result.value : []))),
      ).slice(0, 12);
      if (!palette.length) {
        toast.error(t('assets.paletteFailed'));
        return;
      }
      setMoodboardPalette(palette);
      const base = designSystem ?? createDefaultDesignSystem();
      const colors = derivePaletteTokens(palette, base.tokens.colors);
      const next: DesignSystem = {
        ...base,
        tokens: { ...base.tokens, colors },
        brand_kit: {
          logo_data_url: base.brand_kit?.logo_data_url || '',
          logo_alt: base.brand_kit?.logo_alt || '',
          palette,
        },
      };
      const saved = await updateDesignSystem(currentProject.id, next);
      setDesignSystem(saved);
      const applied = await applyDesignSystem(currentProject.id, saved);
      setDesignSystem(applied.design_system);
      if (applied.pages.length) setPages(applied.pages);
      const activePage = activePageSlug
        ? applied.pages.find((page) => page.slug === activePageSlug)
        : undefined;
      const homePage = applied.pages.find((page) => page.is_home) ?? applied.pages[0];
      const nextCode = activePage?.html || applied.current_code || homePage?.html || currentCode;
      if (nextCode) setCurrentCode(nextCode, { history: true });
      toast.success(t('assets.paletteApplied'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('assets.paletteFailed'));
    } finally {
      setPaletteBusy(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('assets.title')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setAssetsOpen(false);
      }}
    >
      <div className="w-full max-w-3xl max-h-[86vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4">
        <div className="flex items-start justify-between gap-3 mb-4">
          <div>
            <p className="exposure-label text-surface-500">{t('assets.title')}</p>
            <p className="text-sm text-surface-400">{t('assets.subtitle')}</p>
          </div>
          <button
            type="button"
            onClick={() => setAssetsOpen(false)}
            aria-label={t('assets.close')}
            className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        {!currentProject ? (
          <p className="text-sm text-surface-400">{t('assets.noProject')}</p>
        ) : (
          <>
            <div className="flex gap-1 mb-3" role="tablist" aria-label={t('assets.title')}>
              {(['assets', 'moodboard'] as const).map((item) => (
                <button
                  key={item}
                  type="button"
                  role="tab"
                  aria-selected={tab === item}
                  onClick={() => setTab(item)}
                  className={`px-3 py-1.5 rounded-md text-xs border transition-colors focus-ring ${
                    tab === item
                      ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
                      : 'bg-surface-800 border-line text-surface-300 hover:text-surface-100'
                  }`}
                >
                  {t(item === 'assets' ? 'assets.tabAssets' : 'assets.tabMoodboard')}
                </button>
              ))}
            </div>
            {tab === 'moodboard' && (
              <p className="text-[11px] text-surface-500 mb-2">{t('assets.moodboardHint')}</p>
            )}
            {tab === 'moodboard' && moodboardPalette.length > 0 && (
              <div className="flex flex-wrap items-center gap-1.5 mb-3">
                {moodboardPalette.map((color) => (
                  <span
                    key={color}
                    title={color}
                    className="w-4 h-4 rounded border border-line"
                    style={{ backgroundColor: color }}
                  />
                ))}
              </div>
            )}
            <div className="flex flex-wrap items-center gap-2 mb-4">
              {tab === 'moodboard' && (
                <input
                  type="text"
                  value={noteDraft}
                  onChange={(event) => setNoteDraft(event.target.value)}
                  placeholder={t('assets.notePlaceholder')}
                  aria-label={t('assets.notePlaceholder')}
                  className="flex-1 min-w-[12rem] rounded-md bg-surface-800 border border-line px-2.5 py-1.5 text-xs text-surface-100 placeholder:text-surface-500 focus-ring"
                />
              )}
              {tab === 'moodboard' && (
                <button
                  type="button"
                  onClick={() => void handleMoodboardPalette()}
                  disabled={paletteBusy || visibleAssets.length === 0}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
                >
                  {paletteBusy ? t('assets.paletteBusy') : t('assets.paletteFromMoodboard')}
                </button>
              )}
              <label className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 cursor-pointer focus-ring">
                <ArrowUpTrayIcon className="w-3.5 h-3.5" />
                {uploading ? t('assets.uploading') : t('assets.upload')}
                <input
                  ref={fileRef}
                  type="file"
                  accept="image/*"
                  className="sr-only"
                  disabled={uploading}
                  onChange={(event) => void handleUpload(event.target.files?.[0])}
                />
              </label>
              {selectedElement?.tag === 'img' && (
                <span className="text-[11px] text-surface-500">{t('assets.replaceSelected')}</span>
              )}
            </div>

            {loading ? (
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                {[1, 2, 3].map((item) => (
                  <div key={item} className="skeleton h-36 rounded-lg" />
                ))}
              </div>
            ) : visibleAssets.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-12 text-center border border-dashed border-line-subtle rounded-lg">
                <PhotoIcon className="w-8 h-8 text-surface-700 mb-2" />
                <p className="text-sm text-surface-400">
                  {t(tab === 'moodboard' ? 'assets.moodboardEmpty' : 'assets.empty')}
                </p>
              </div>
            ) : (
              <ul className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                {visibleAssets.map((asset) => (
                  <li
                    key={asset.id}
                    className="rounded-lg border border-line bg-surface-800 overflow-hidden flex flex-col"
                  >
                    <div className="h-28 bg-surface-900 flex items-center justify-center overflow-hidden">
                      <img
                        src={asset.data_url}
                        alt={asset.name}
                        className="max-h-full max-w-full object-contain"
                      />
                    </div>
                    <div className="p-2 flex-1 flex flex-col gap-1">
                      <p className="text-xs text-surface-100 truncate" title={asset.name}>
                        {asset.name}
                      </p>
                      <p className="font-mono text-[10px] text-surface-500">
                        {asset.width && asset.height
                          ? t('assets.dimensions', { width: asset.width, height: asset.height })
                          : asset.mime}
                      </p>
                      {asset.note && <p className="text-[11px] text-surface-400">{asset.note}</p>}
                      <div className="flex flex-wrap items-center gap-1 mt-1">
                        <button
                          type="button"
                          onClick={() => void handleCopy(asset)}
                          title={t('assets.copyUrl')}
                          aria-label={t('assets.copyUrl')}
                          className="p-1.5 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
                        >
                          <ClipboardIcon className="w-3.5 h-3.5" />
                        </button>
                        {selectedElement?.tag === 'img' && (
                          <button
                            type="button"
                            onClick={() => void handleReplaceSelected(asset)}
                            disabled={busyId !== null}
                            className="px-2 py-1 rounded-md text-[10px] bg-surface-900 border border-line text-surface-300 hover:text-surface-100 disabled:opacity-40 focus-ring"
                          >
                            {t('assets.replaceSelected')}
                          </button>
                        )}
                        <button
                          type="button"
                          onClick={() => void handleDelete(asset)}
                          disabled={busyId !== null}
                          title={t('assets.delete')}
                          aria-label={t('assets.delete')}
                          className="ml-auto p-1.5 rounded-md text-surface-400 hover:text-status-error hover:bg-surface-700 focus-ring"
                        >
                          <TrashIcon className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </>
        )}
      </div>
    </div>
  );
}
