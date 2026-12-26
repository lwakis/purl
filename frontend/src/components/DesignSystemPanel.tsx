import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import {
  applyDesignSystem,
  exportDesignSystem,
  extractDesignSystem,
  importDesignSystem,
  saveProjectAsPreset,
  updateDesignSystem,
} from '../services/api';
import { designTokensCss } from '../utils/designTokens';
import { useT } from '../i18n';
import type { DesignSystem } from '../types';

const COLOR_KEYS = ['primary', 'background', 'surface', 'text', 'muted', 'accent', 'border'];
const EXPORT_FORMATS = [
  { format: 'design-md', label: 'DESIGN.md', ext: 'md' },
  { format: 'tokens', label: 'tokens.json', ext: 'json' },
  { format: 'tailwind', label: 'tailwind.config.js', ext: 'js' },
  { format: 'figma', label: 'figma-variables.json', ext: 'json' },
  { format: 'figma-frames', label: 'figma-frames.json', ext: 'json' },
  { format: 'shadcn', label: 'shadcn-theme.css', ext: 'css' },
  { format: 'handoff', label: 'handoff.zip', ext: 'zip' },
];

const FONT_PAIRS = [
  { display: 'Space Grotesk', body: 'DM Sans' },
  { display: 'Playfair Display', body: 'Inter' },
  { display: 'Fraunces', body: 'Manrope' },
  { display: 'Archivo', body: 'IBM Plex Sans' },
  { display: 'Sora', body: 'Source Sans 3' },
];

const CONTRAST_PAIRS: [string, string][] = [
  ['text', 'background'],
  ['text', 'surface'],
  ['muted', 'background'],
  ['primary', 'background'],
  ['primary', 'surface'],
  ['accent', 'background'],
];

function parseHex(value: string): [number, number, number] | null {
  const hex = value.trim().replace('#', '');
  if (!/^[0-9a-f]{3}$|^[0-9a-f]{6}$/i.test(hex)) return null;
  const full =
    hex.length === 3
      ? hex
          .split('')
          .map((ch) => ch + ch)
          .join('')
      : hex;
  return [
    parseInt(full.slice(0, 2), 16),
    parseInt(full.slice(2, 4), 16),
    parseInt(full.slice(4, 6), 16),
  ];
}

function luminance(rgb: [number, number, number]): number {
  const channels = rgb.map((value) => {
    const channel = value / 255;
    return channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
}

function contrastRatio(foreground: string, background: string): number | null {
  const fg = parseHex(foreground);
  const bg = parseHex(background);
  if (!fg || !bg) return null;
  const l1 = luminance(fg);
  const l2 = luminance(bg);
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}

function rgbToHex(rgb: [number, number, number]): string {
  return `#${rgb
    .map((value) => value.toString(16).padStart(2, '0'))
    .join('')
    .toUpperCase()}`;
}

function mixHex(a: string, b: string, ratio: number): string {
  const first = parseHex(a);
  const second = parseHex(b);
  if (!first || !second) return a;
  return rgbToHex([
    Math.round(first[0] * (1 - ratio) + second[0] * ratio),
    Math.round(first[1] * (1 - ratio) + second[1] * ratio),
    Math.round(first[2] * (1 - ratio) + second[2] * ratio),
  ]);
}

function saturation(rgb: [number, number, number]): number {
  const max = Math.max(...rgb) / 255;
  const min = Math.min(...rgb) / 255;
  if (max === min) return 0;
  const lightness = (max + min) / 2;
  return lightness > 0.5 ? (max - min) / (2 - max - min) : (max - min) / (max + min);
}

function extractPaletteFromDataUrl(dataUrl: string): Promise<string[]> {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => {
      try {
        const canvas = document.createElement('canvas');
        const size = 48;
        canvas.width = size;
        canvas.height = size;
        const context = canvas.getContext('2d');
        if (!context) {
          reject(new Error('Canvas unavailable'));
          return;
        }
        context.drawImage(image, 0, 0, size, size);
        const data = context.getImageData(0, 0, size, size).data;
        const buckets = new Map<string, { count: number; r: number; g: number; b: number }>();
        for (let index = 0; index < data.length; index += 4) {
          if (data[index + 3] < 128) continue;
          const r = data[index];
          const g = data[index + 1];
          const b = data[index + 2];
          const key = `${r >> 4}-${g >> 4}-${b >> 4}`;
          const entry = buckets.get(key) || { count: 0, r: 0, g: 0, b: 0 };
          entry.count += 1;
          entry.r += r;
          entry.g += g;
          entry.b += b;
          buckets.set(key, entry);
        }
        const colors = Array.from(buckets.values())
          .sort((a, b) => b.count - a.count)
          .slice(0, 12)
          .map(
            (entry) =>
              [
                Math.round(entry.r / entry.count),
                Math.round(entry.g / entry.count),
                Math.round(entry.b / entry.count),
              ] as [number, number, number],
          );
        if (!colors.length) {
          reject(new Error('No colors found'));
          return;
        }
        resolve(colors.map(rgbToHex));
      } catch (err) {
        reject(err);
      }
    };
    image.onerror = () => reject(new Error('Image failed to load'));
    image.src = dataUrl;
  });
}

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
    brand_kit: { logo_data_url: '', logo_alt: '', palette: [] },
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
    setPages,
    setCurrentCode,
  } = useAppStore();
  const [draft, setDraft] = useState<DesignSystem>(designSystem ?? emptyDesignSystem());
  const [url, setUrl] = useState('');
  const [presetName, setPresetName] = useState('');
  const [componentDraft, setComponentDraft] = useState('');
  const [busy, setBusy] = useState<string | null>(null);

  useEffect(() => {
    if (designSystemOpen) {
      const next = designSystem ? structuredClone(designSystem) : emptyDesignSystem();
      if (!next.brand_kit) next.brand_kit = { logo_data_url: '', logo_alt: '', palette: [] };
      setDraft(next);
      setPresetName(designSystem?.name ? `${designSystem.name} preset` : '');
    }
  }, [designSystemOpen, designSystem]);

  // Live preview: push the draft tokens into the sandboxed preview frame.
  useEffect(() => {
    if (!designSystemOpen) return;
    const iframe = document.querySelector(
      '[data-testid="preview-iframe"]',
    ) as HTMLIFrameElement | null;
    iframe?.contentWindow?.postMessage(
      { type: 'purl:design-preview', css: designTokensCss(draft) },
      '*',
    );
  }, [designSystemOpen, draft]);

  useEffect(() => {
    if (designSystemOpen) return;
    const iframe = document.querySelector(
      '[data-testid="preview-iframe"]',
    ) as HTMLIFrameElement | null;
    iframe?.contentWindow?.postMessage({ type: 'purl:design-preview', css: '' }, '*');
  }, [designSystemOpen]);

  if (!designSystemOpen) return null;

  const setColor = (key: string, value: string) => {
    setDraft((prev) => ({
      ...prev,
      tokens: { ...prev.tokens, colors: { ...prev.tokens.colors, [key]: value } },
    }));
  };

  const addComponent = () => {
    const value = componentDraft.trim();
    if (!value) return;
    setDraft((prev) => ({
      ...prev,
      components: Array.from(new Set([...(prev.components || []), value])).slice(0, 40),
    }));
    setComponentDraft('');
  };

  const removeComponent = (name: string) => {
    setDraft((prev) => ({
      ...prev,
      components: (prev.components || []).filter((item) => item !== name),
    }));
  };

  const setFont = (key: 'display' | 'body', value: string) => {
    setDraft((prev) => ({
      ...prev,
      tokens: { ...prev.tokens, fonts: { ...prev.tokens.fonts, [key]: value } },
    }));
  };

  const applyToProject = async (next: DesignSystem) => {
    if (!currentProject) return;
    const result = await applyDesignSystem(currentProject.id, next);
    setDesignSystem(result.design_system);
    setDraft(structuredClone(result.design_system));
    if (result.pages.length) setPages(result.pages);
    if (result.current_code) setCurrentCode(result.current_code, { history: true });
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
      await applyToProject(saved);
      toast.success(t('ds.saved'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('ds.saveFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleApply = async () => {
    if (!currentProject) {
      toast.error(t('ds.needProject'));
      return;
    }
    setBusy('apply');
    try {
      await applyToProject(draft);
      toast.success(t('ds.applied'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('ds.saveFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleSavePreset = async () => {
    if (!currentProject || !presetName.trim()) return;
    setBusy('preset');
    try {
      await saveProjectAsPreset(currentProject.id, {
        name: presetName.trim(),
        description: `Saved from ${draft.name}`,
      });
      toast.success(t('ds.presetSaved'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('ds.saveFailed'));
    } finally {
      setBusy(null);
    }
  };

  const handleLogoFile = (file: File | undefined) => {
    if (!file) return;
    if (file.size > 2 * 1024 * 1024) {
      toast.error(t('ds.logoTooLarge'));
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      const dataUrl = typeof reader.result === 'string' ? reader.result : '';
      if (!dataUrl.startsWith('data:image/')) return;
      setDraft((prev) => ({
        ...prev,
        brand_kit: {
          logo_data_url: dataUrl,
          logo_alt: prev.brand_kit?.logo_alt || prev.name,
          palette: prev.brand_kit?.palette || [],
        },
      }));
    };
    reader.readAsDataURL(file);
  };

  const handlePaletteFile = (file: File | undefined) => {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result || ''));
        const colors: Record<string, string> = {};
        if (Array.isArray(parsed)) {
          const keys = COLOR_KEYS;
          parsed.slice(0, keys.length).forEach((value, index) => {
            if (typeof value === 'string') colors[keys[index]] = value;
          });
        } else if (parsed && typeof parsed === 'object') {
          for (const key of COLOR_KEYS) {
            const value = (parsed as Record<string, unknown>)[key];
            if (typeof value === 'string') colors[key] = value;
          }
        }
        if (!Object.keys(colors).length) {
          toast.error(t('ds.paletteInvalid'));
          return;
        }
        setDraft((prev) => ({
          ...prev,
          tokens: { ...prev.tokens, colors: { ...prev.tokens.colors, ...colors } },
          brand_kit: {
            logo_data_url: prev.brand_kit?.logo_data_url || '',
            logo_alt: prev.brand_kit?.logo_alt || '',
            palette: Object.values(colors),
          },
        }));
        toast.success(t('ds.paletteImported'));
      } catch {
        toast.error(t('ds.paletteInvalid'));
      }
    };
    reader.readAsText(file);
  };

  const handleGeneratePalette = async () => {
    const logo = draft.brand_kit?.logo_data_url;
    if (!logo) return;
    setBusy('palette');
    try {
      const palette = await extractPaletteFromDataUrl(logo);
      const analyzed = palette
        .map((hex) => {
          const rgb = parseHex(hex);
          return rgb ? { hex, lum: luminance(rgb), sat: saturation(rgb) } : null;
        })
        .filter((item): item is { hex: string; lum: number; sat: number } => item !== null);
      if (!analyzed.length) throw new Error('No colors found');
      const sorted = [...analyzed].sort((a, b) => a.lum - b.lum);
      const darkest = sorted[0].hex;
      const lightest = sorted[sorted.length - 1].hex;
      const bySaturation = [...analyzed].sort((a, b) => b.sat - a.sat);
      const primary = bySaturation[0]?.hex || draft.tokens.colors.primary;
      const accent = bySaturation.find((item) => item.hex !== primary)?.hex || primary;
      let background = lightest;
      let text = darkest;
      if ((contrastRatio(text, background) ?? 0) < 4.5) {
        background = '#F7F5F0';
        text = '#171614';
      }
      const colors = {
        ...draft.tokens.colors,
        background,
        surface: mixHex(background, '#FFFFFF', 0.6),
        text,
        muted: mixHex(text, background, 0.55),
        primary,
        accent,
        border: mixHex(background, text, 0.14),
      };
      setDraft((prev) => ({
        ...prev,
        tokens: { ...prev.tokens, colors },
        brand_kit: {
          logo_data_url: logo,
          logo_alt: prev.brand_kit?.logo_alt || prev.name,
          palette,
        },
      }));
      toast.success(t('ds.paletteGenerated'));
    } catch {
      toast.error(t('ds.paletteFailed'));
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

  const handleImportFigma = (file: File | undefined) => {
    if (!file || !currentProject) return;
    const reader = new FileReader();
    reader.onload = () => {
      let parsed: unknown;
      try {
        parsed = JSON.parse(String(reader.result || ''));
      } catch {
        toast.error(t('ds.figmaInvalid'));
        return;
      }
      if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
        toast.error(t('ds.figmaInvalid'));
        return;
      }
      setBusy('figma');
      importDesignSystem(currentProject.id, parsed as Record<string, unknown>)
        .then((imported) => {
          setDesignSystem(imported);
          setDraft(structuredClone(imported));
          toast.success(t('ds.figmaImported'));
        })
        .catch((err) => {
          toast.error(err instanceof Error ? err.message : t('ds.figmaFailed'));
        })
        .finally(() => setBusy(null));
    };
    reader.readAsText(file);
  };

  const handleExport = async (format: string, ext: string) => {
    if (!currentProject) return;
    setBusy(`export-${format}`);
    try {
      const blob = await exportDesignSystem(currentProject.id, format);
      const objectUrl = URL.createObjectURL(blob);
      const anchor = document.createElement('a');
      anchor.href = objectUrl;
      anchor.download = format === 'handoff' ? 'purl-handoff.zip' : `design-system.${ext}`;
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

          <div>
            <p className="exposure-label text-surface-500 mb-1.5">{t('ds.contrastTitle')}</p>
            <div className="flex flex-wrap gap-1.5">
              {CONTRAST_PAIRS.map(([fg, bg]) => {
                const ratio = contrastRatio(
                  draft.tokens.colors[fg] || '',
                  draft.tokens.colors[bg] || '',
                );
                if (ratio === null) return null;
                const pass = ratio >= 4.5;
                return (
                  <span
                    key={`${fg}-${bg}`}
                    className={`inline-flex items-center gap-1 rounded-md border px-2 py-1 font-mono text-[10px] ${
                      pass
                        ? 'border-status-success/40 text-status-success'
                        : 'border-status-error/40 text-status-error'
                    }`}
                  >
                    {fg}/{bg} · {t('ds.contrastRatio', { ratio: ratio.toFixed(2) })} ·{' '}
                    {pass ? t('ds.contrastPass') : t('ds.contrastFail')}
                  </span>
                );
              })}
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

          <div>
            <p className="exposure-label text-surface-500 mb-1.5">{t('ds.fontPairsTitle')}</p>
            <div className="flex flex-wrap gap-1.5">
              {FONT_PAIRS.map((pair) => (
                <button
                  key={`${pair.display}-${pair.body}`}
                  type="button"
                  onClick={() => {
                    setDraft((prev) => ({
                      ...prev,
                      tokens: {
                        ...prev.tokens,
                        fonts: { ...prev.tokens.fonts, display: pair.display, body: pair.body },
                      },
                    }));
                    toast.success(t('ds.pairApplied'));
                  }}
                  className="px-2 py-1 rounded-md bg-surface-800 border border-line text-[10px] text-surface-300 hover:text-surface-100 hover:border-line-strong focus-ring"
                >
                  {pair.display} / {pair.body}
                </button>
              ))}
            </div>
          </div>

          <div>
            <p className="exposure-label text-surface-500 mb-1.5">{t('ds.componentsTitle')}</p>
            <div className="flex flex-wrap gap-1.5 mb-1.5">
              {(draft.components || []).map((component) => (
                <span
                  key={component}
                  className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-surface-800 border border-line text-[11px] text-surface-300"
                >
                  {component}
                  <button
                    type="button"
                    onClick={() => removeComponent(component)}
                    aria-label={t('ds.removeComponent', { name: component })}
                    className="text-surface-500 hover:text-status-error focus-ring"
                  >
                    ×
                  </button>
                </span>
              ))}
            </div>
            <div className="flex gap-1.5">
              <input
                type="text"
                value={componentDraft}
                onChange={(event) => setComponentDraft(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === 'Enter') {
                    event.preventDefault();
                    addComponent();
                  }
                }}
                placeholder={t('ds.componentsPlaceholder')}
                aria-label={t('ds.componentsPlaceholder')}
                className="flex-1 min-w-0 rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
              <button
                type="button"
                onClick={addComponent}
                disabled={!componentDraft.trim()}
                className="px-2.5 py-1.5 rounded-md bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
              >
                {t('ds.addComponent')}
              </button>
            </div>
          </div>

          <div className="border-t border-line pt-3 space-y-2">
            <p className="exposure-label text-surface-500">{t('ds.brandKit')}</p>
            <div className="flex items-center gap-2">
              {draft.brand_kit?.logo_data_url ? (
                <img
                  src={draft.brand_kit.logo_data_url}
                  alt={draft.brand_kit.logo_alt || draft.name}
                  className="w-10 h-10 rounded-md object-contain bg-surface-800 border border-line p-1"
                />
              ) : (
                <div className="w-10 h-10 rounded-md bg-surface-800 border border-dashed border-line" />
              )}
              <label className="flex-1 min-w-0">
                <span className="block text-surface-400 mb-1">{t('ds.logo')}</span>
                <input
                  type="file"
                  accept="image/*"
                  aria-label={t('ds.logo')}
                  onChange={(event) => handleLogoFile(event.target.files?.[0])}
                  className="w-full text-[11px] text-surface-300 file:mr-2 file:px-2 file:py-1 file:rounded file:border-0 file:bg-surface-700 file:text-surface-100"
                />
              </label>
            </div>
            {draft.brand_kit?.logo_data_url && (
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => void handleGeneratePalette()}
                  disabled={busy !== null}
                  className="px-2 py-1 rounded-md bg-surface-800 border border-line text-[11px] text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
                >
                  {busy === 'palette' ? t('ds.generatingPalette') : t('ds.paletteFromLogo')}
                </button>
                {(draft.brand_kit.palette || []).map((color) => (
                  <span
                    key={color}
                    title={color}
                    className="w-4 h-4 rounded border border-line"
                    style={{ backgroundColor: color }}
                  />
                ))}
              </div>
            )}
            <div className="grid grid-cols-2 gap-2">
              <label className="block">
                <span className="block text-surface-400 mb-1">{t('ds.logoAlt')}</span>
                <input
                  type="text"
                  value={draft.brand_kit?.logo_alt || ''}
                  onChange={(event) =>
                    setDraft((prev) => ({
                      ...prev,
                      brand_kit: {
                        logo_data_url: prev.brand_kit?.logo_data_url || '',
                        logo_alt: event.target.value,
                        palette: prev.brand_kit?.palette || [],
                      },
                    }))
                  }
                  className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
                />
              </label>
              <label className="block">
                <span className="block text-surface-400 mb-1">{t('ds.paletteFile')}</span>
                <input
                  type="file"
                  accept="application/json,.json"
                  aria-label={t('ds.paletteFile')}
                  onChange={(event) => handlePaletteFile(event.target.files?.[0])}
                  className="w-full text-[11px] text-surface-300 file:mr-2 file:px-2 file:py-1 file:rounded file:border-0 file:bg-surface-700 file:text-surface-100"
                />
              </label>
            </div>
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
                className="px-2.5 py-1.5 rounded-md bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
              >
                {busy === 'save' ? t('ds.saving') : t('ds.save')}
              </button>
              <button
                type="button"
                onClick={() => void handleApply()}
                disabled={!currentProject || busy !== null}
                className="px-2.5 py-1.5 rounded-md bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
              >
                {busy === 'apply' ? t('ds.applying') : t('ds.applyAll')}
              </button>
            </div>
            <div className="flex gap-2">
              <input
                type="text"
                value={presetName}
                onChange={(event) => setPresetName(event.target.value)}
                placeholder={t('ds.presetName')}
                aria-label={t('ds.presetName')}
                className="flex-1 min-w-0 rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
              />
              <button
                type="button"
                onClick={() => void handleSavePreset()}
                disabled={!currentProject || !presetName.trim() || busy !== null}
                className="px-2.5 py-1.5 rounded-md bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-40 focus-ring"
              >
                {busy === 'preset' ? t('ds.saving') : t('ds.savePreset')}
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
            <p className="exposure-label text-surface-500 mb-1.5">{t('ds.importFigma')}</p>
            <label className="block text-[11px] text-surface-400">
              <input
                type="file"
                accept="application/json,.json"
                aria-label={t('ds.importFigma')}
                disabled={!currentProject || busy !== null}
                onChange={(event) => handleImportFigma(event.target.files?.[0])}
                className="w-full text-[11px] text-surface-300 file:mr-2 file:px-2 file:py-1 file:rounded file:border-0 file:bg-surface-700 file:text-surface-100"
              />
            </label>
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
