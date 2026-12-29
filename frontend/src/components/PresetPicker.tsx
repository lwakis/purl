import { useCallback, useEffect, useRef, useState } from 'react';
import {
  CheckIcon,
  ChevronDownIcon,
  PlusIcon,
  TrashIcon,
  XMarkIcon,
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';
import { useAppStore } from '../store/appStore';
import { createCustomPreset, deleteCustomPreset, getPresets } from '../services/api';
import { useT } from '../i18n';
import { useEscapeKey } from '../hooks/useEscapeKey';
import { BRAND_COLORS } from '../theme';
import type { PresetInfo } from '../types';

interface PresetPickerProps {
  /** A single trigger with a popover — for the workspace composer. */
  compact?: boolean;
  className?: string;
}

const AUTO_VALUE = 'auto';
const DEFAULT_SWATCH: string[] = [BRAND_COLORS.surface, BRAND_COLORS.paper, BRAND_COLORS.primary];

function presetName(preset: PresetInfo, locale: 'ru' | 'en'): string {
  return preset.name[locale] || preset.name.en;
}

function presetDescription(preset: PresetInfo, locale: 'ru' | 'en'): string {
  return preset.description[locale] || preset.description.en;
}

/** Three-colour swatch; a neutral stack stands in for Auto. */
function Swatch({
  colors,
  selected = false,
}: {
  colors: readonly string[] | null;
  selected?: boolean;
}) {
  return (
    <span
      aria-hidden="true"
      className={`flex h-3.5 w-3.5 shrink-0 overflow-hidden rounded-[3px] border ${
        selected ? 'border-white/20' : 'border-line'
      }`}
    >
      {colors ? (
        colors.map((color, index) => (
          <span
            key={`${color}-${index}`}
            className="h-full flex-1"
            style={{ backgroundColor: color }}
          />
        ))
      ) : (
        <>
          <span className="h-full flex-1 bg-surface-600" />
          <span className="h-full flex-1 bg-surface-500" />
          <span className="h-full flex-1 bg-surface-400" />
        </>
      )}
    </span>
  );
}

/**
 * Curated style direction for the next exposure. This is a product choice, not
 * a system prompt editor: the API supplies names, descriptions and swatches,
 * and the internal prompt text never reaches the UI.
 */
export default function PresetPicker({ compact = false, className = '' }: PresetPickerProps) {
  const preset = useAppStore((state) => state.preset);
  const setPreset = useAppStore((state) => state.setPreset);
  const isGenerating = useAppStore((state) => state.isGenerating);
  const { t, locale } = useT();

  // null while the catalogue is in flight. A failed request degrades to the
  // Auto chip only — room for the control stays, no toast, no layout collapse.
  const [presets, setPresets] = useState<PresetInfo[] | null>(null);
  const [open, setOpen] = useState(false);
  const [creatorOpen, setCreatorOpen] = useState(false);
  useEscapeKey(creatorOpen, () => setCreatorOpen(false));
  const [form, setForm] = useState({
    name: '',
    description: '',
    fragment: '',
    swatch: DEFAULT_SWATCH,
  });
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState<string | null>(null);
  const rowRef = useRef<HTMLDivElement>(null);
  const triggerRef = useRef<HTMLButtonElement>(null);
  const popoverRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let alive = true;
    getPresets()
      .then((data) => {
        if (alive) setPresets(Array.isArray(data) ? data : []);
      })
      .catch(() => {
        if (alive) setPresets([]);
      });
    return () => {
      alive = false;
    };
  }, []);

  const options = presets ?? [];
  const selectedPreset = preset ? (options.find((item) => item.id === preset) ?? null) : null;
  const autoSelected = preset === null;
  const description = autoSelected
    ? t('preset.autoDescription')
    : selectedPreset
      ? presetDescription(selectedPreset, locale)
      : '';
  const disabled = isGenerating;
  const customOptions = options.filter((item) => item.id.startsWith('custom-'));

  const reloadPresets = useCallback(() => {
    getPresets()
      .then((data) => setPresets(Array.isArray(data) ? data : []))
      .catch(() => {});
  }, []);

  useEffect(() => {
    const handleChanged = () => reloadPresets();
    window.addEventListener('purl:presets-changed', handleChanged);
    return () => window.removeEventListener('purl:presets-changed', handleChanged);
  }, [reloadPresets]);

  const handleCreate = async () => {
    if (saving || !form.name.trim() || !form.fragment.trim()) return;
    setSaving(true);
    try {
      const created = await createCustomPreset({
        name: form.name.trim(),
        description: form.description.trim(),
        swatch: form.swatch,
        fragment: form.fragment.trim(),
      });
      toast.success(t('preset.created'));
      setPreset(created.id);
      setCreatorOpen(false);
      setForm({
        name: '',
        description: '',
        fragment: '',
        swatch: DEFAULT_SWATCH,
      });
      window.dispatchEvent(new Event('purl:presets-changed'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('preset.createFailed'));
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (deleting) return;
    if (!window.confirm(t('preset.deleteConfirm'))) return;
    setDeleting(id);
    try {
      await deleteCustomPreset(id);
      if (preset === id) setPreset(null);
      toast.success(t('preset.deleted'));
      window.dispatchEvent(new Event('purl:presets-changed'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('preset.deleteFailed'));
    } finally {
      setDeleting(null);
    }
  };

  const creatorModal = creatorOpen ? (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-surface-950/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('preset.createTitle')}
      onClick={(event) => {
        if (event.target === event.currentTarget) setCreatorOpen(false);
      }}
    >
      <div className="w-full max-w-md max-h-[85vh] overflow-auto rounded-xl bg-surface-900 border border-line shadow-overlay p-4 text-xs">
        <div className="flex items-start justify-between gap-3 mb-3">
          <p className="exposure-label text-surface-500">{t('preset.createTitle')}</p>
          <button
            type="button"
            onClick={() => setCreatorOpen(false)}
            aria-label={t('common.close')}
            className="p-1 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
          >
            <XMarkIcon className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>
        <div className="space-y-2">
          <label className="block">
            <span className="block text-surface-400 mb-1">{t('preset.name')}</span>
            <input
              type="text"
              value={form.name}
              onChange={(event) => setForm((prev) => ({ ...prev, name: event.target.value }))}
              placeholder={t('preset.namePlaceholder')}
              className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
            />
          </label>
          <label className="block">
            <span className="block text-surface-400 mb-1">{t('preset.description')}</span>
            <input
              type="text"
              value={form.description}
              onChange={(event) =>
                setForm((prev) => ({ ...prev, description: event.target.value }))
              }
              placeholder={t('preset.descriptionPlaceholder')}
              className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring"
            />
          </label>
          <label className="block">
            <span className="block text-surface-400 mb-1">{t('preset.fragment')}</span>
            <textarea
              value={form.fragment}
              onChange={(event) => setForm((prev) => ({ ...prev, fragment: event.target.value }))}
              placeholder={t('preset.fragmentPlaceholder')}
              rows={3}
              className="w-full rounded-md bg-surface-800 border border-line px-2 py-1.5 text-surface-100 focus-ring resize-y"
            />
          </label>
          <div>
            <span className="block text-surface-400 mb-1">{t('preset.colors')}</span>
            <div className="flex gap-2">
              {form.swatch.map((color, index) => (
                <input
                  key={index}
                  type="color"
                  value={color}
                  aria-label={`${t('preset.colors')} ${index + 1}`}
                  onChange={(event) =>
                    setForm((prev) => ({
                      ...prev,
                      swatch: prev.swatch.map((item, i) =>
                        i === index ? event.target.value : item,
                      ),
                    }))
                  }
                  className="w-8 h-8 rounded border border-line bg-transparent p-0"
                />
              ))}
            </div>
          </div>
          {customOptions.length > 0 && (
            <div className="border-t border-line pt-2">
              <p className="exposure-label text-surface-500 mb-1.5">{t('preset.custom')}</p>
              <ul className="space-y-1">
                {customOptions.map((item) => (
                  <li key={item.id} className="flex items-center justify-between gap-2">
                    <span className="flex items-center gap-1.5 truncate text-surface-200">
                      <Swatch colors={item.swatch} />
                      <span className="truncate">{presetName(item, locale)}</span>
                    </span>
                    <button
                      type="button"
                      onClick={() => void handleDelete(item.id)}
                      disabled={deleting !== null}
                      aria-label={`${t('preset.delete')}: ${presetName(item, locale)}`}
                      title={t('preset.delete')}
                      className="p-1 rounded text-surface-400 hover:text-status-error hover:bg-surface-700 disabled:opacity-40 focus-ring"
                    >
                      <TrashIcon className="w-3.5 h-3.5" aria-hidden="true" />
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setCreatorOpen(false)}
              className="px-3 py-1.5 rounded-md bg-surface-800 border border-line text-surface-300 hover:text-surface-100 focus-ring"
            >
              {t('preset.cancel')}
            </button>
            <button
              type="button"
              onClick={() => void handleCreate()}
              disabled={saving || !form.name.trim() || !form.fragment.trim()}
              className="px-3 py-1.5 rounded-md font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
            >
              {saving ? t('preset.saving') : t('preset.save')}
            </button>
          </div>
        </div>
      </div>
    </div>
  ) : null;

  // Close the compact popover on outside click or Escape.
  useEffect(() => {
    if (!compact || !open) return;
    const handleMouseDown = (event: MouseEvent) => {
      if (popoverRef.current?.contains(event.target as Node)) return;
      if (triggerRef.current?.contains(event.target as Node)) return;
      setOpen(false);
    };
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key !== 'Escape') return;
      setOpen(false);
      triggerRef.current?.focus();
    };
    document.addEventListener('mousedown', handleMouseDown);
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('mousedown', handleMouseDown);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [compact, open]);

  // Shared arrow-key selection for both the chip row and the compact listbox.
  const selectByKeyboard = useCallback(
    (event: React.KeyboardEvent<HTMLElement>, container: HTMLElement | null) => {
      if (disabled) return;
      const navigationKeys = ['ArrowRight', 'ArrowDown', 'ArrowLeft', 'ArrowUp', 'Home', 'End'];
      if (!navigationKeys.includes(event.key)) return;
      event.preventDefault();

      const values: (string | null)[] = [null, ...options.map((item) => item.id)];
      const current = values.indexOf(preset);
      let nextIndex: number;
      if (event.key === 'Home') {
        nextIndex = 0;
      } else if (event.key === 'End') {
        nextIndex = values.length - 1;
      } else if (current === -1) {
        nextIndex = 0;
      } else {
        const delta = event.key === 'ArrowLeft' || event.key === 'ArrowUp' ? -1 : 1;
        nextIndex = (current + delta + values.length) % values.length;
      }

      const next = values[nextIndex];
      container
        ?.querySelector<HTMLButtonElement>(`[data-preset-value="${next ?? AUTO_VALUE}"]`)
        ?.focus();
      setPreset(next);
    },
    [disabled, options, preset, setPreset],
  );

  if (compact) {
    const triggerName = autoSelected
      ? t('preset.auto')
      : selectedPreset
        ? presetName(selectedPreset, locale)
        : t('preset.auto');

    return (
      <div className={`relative ${className}`}>
        <button
          ref={triggerRef}
          type="button"
          onClick={() => setOpen((value) => !value)}
          disabled={disabled}
          aria-haspopup="listbox"
          aria-expanded={open}
          aria-label={`${t('preset.label')}: ${triggerName}`}
          title={description || t('preset.label')}
          className="h-8 flex items-center gap-1.5 px-2 rounded-md text-xs text-surface-300 hover:text-surface-100 hover:bg-surface-700 transition-colors focus-ring active:scale-[0.98] disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Swatch colors={autoSelected ? null : (selectedPreset?.swatch ?? null)} />
          <span className="max-w-[150px] truncate">{triggerName}</span>
          <ChevronDownIcon className="w-3 h-3 text-surface-500" />
        </button>

        {open && (
          <div
            ref={popoverRef}
            className="absolute bottom-full left-0 mb-2 w-60 rounded-lg bg-surface-800 border border-line shadow-overlay z-30 flex flex-col overflow-hidden animate-fade-in"
          >
            <div
              role="listbox"
              aria-label={t('preset.groupAria')}
              onKeyDown={(event) => selectByKeyboard(event, popoverRef.current)}
              className="overflow-y-auto max-h-64 p-1"
            >
              <button
                type="button"
                role="option"
                aria-selected={autoSelected}
                data-preset-value={AUTO_VALUE}
                onClick={() => {
                  setPreset(null);
                  setOpen(false);
                }}
                className={`w-full text-left text-xs px-2.5 py-1.5 rounded-md transition-colors focus-ring flex items-center justify-between gap-2 ${
                  autoSelected ? 'text-primary-400' : 'text-surface-100 hover:bg-surface-700'
                }`}
              >
                <span className="flex items-center gap-1.5">
                  <Swatch colors={null} />
                  {t('preset.auto')}
                </span>
                {autoSelected && <CheckIcon className="w-3 h-3 text-primary-400 shrink-0" />}
              </button>
              {options.map((item) => {
                const selected = preset === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    role="option"
                    aria-selected={selected}
                    data-preset-value={item.id}
                    onClick={() => {
                      setPreset(item.id);
                      setOpen(false);
                    }}
                    className={`w-full text-left text-xs px-2.5 py-1.5 rounded-md transition-colors focus-ring flex items-center justify-between gap-2 ${
                      selected ? 'text-primary-400' : 'text-surface-100 hover:bg-surface-700'
                    }`}
                  >
                    <span className="flex items-center gap-1.5 truncate">
                      <Swatch colors={item.swatch} selected={selected} />
                      <span className="truncate">{presetName(item, locale)}</span>
                    </span>
                    {selected && <CheckIcon className="w-3 h-3 text-primary-400 shrink-0" />}
                  </button>
                );
              })}
            </div>
            {description && (
              <p className="border-t border-line px-2.5 py-1.5 text-[11px] leading-relaxed text-surface-500">
                {description}
              </p>
            )}
            <button
              type="button"
              onClick={() => {
                setOpen(false);
                setCreatorOpen(true);
              }}
              className="border-t border-line px-2.5 py-1.5 text-left text-xs text-surface-400 hover:text-surface-100 hover:bg-surface-700 flex items-center gap-1.5 focus-ring"
            >
              <PlusIcon className="w-3.5 h-3.5" aria-hidden="true" />
              {t('preset.create')}
            </button>
          </div>
        )}
        {creatorModal}
      </div>
    );
  }

  const chipClass = (selected: boolean) =>
    `inline-flex items-center gap-1.5 rounded-md border px-2.5 py-1.5 text-xs transition-colors focus-ring active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-50 ${
      selected
        ? 'border-primary-500/50 bg-primary-600/15 text-primary-300'
        : 'border-line text-surface-400 hover:border-line-strong hover:bg-surface-800 hover:text-surface-200'
    }`;

  return (
    <div className={`flex flex-col gap-1.5 ${className}`}>
      <span className="exposure-label text-surface-500">{t('preset.label')}</span>

      <div
        ref={rowRef}
        role="radiogroup"
        aria-label={t('preset.groupAria')}
        aria-busy={presets === null}
        onKeyDown={(event) => selectByKeyboard(event, rowRef.current)}
        className="flex flex-wrap gap-1.5"
      >
        <button
          type="button"
          role="radio"
          aria-checked={autoSelected}
          aria-label={t('preset.auto')}
          data-testid="preset-auto"
          data-preset-value={AUTO_VALUE}
          tabIndex={autoSelected || (!selectedPreset && presets === null) ? 0 : -1}
          disabled={disabled}
          onClick={() => setPreset(null)}
          className={chipClass(autoSelected)}
        >
          <Swatch colors={null} selected={autoSelected} />
          <span>{t('preset.auto')}</span>
        </button>

        {options.map((item) => {
          const selected = preset === item.id;
          return (
            <button
              key={item.id}
              type="button"
              role="radio"
              aria-checked={selected}
              aria-label={presetName(item, locale)}
              data-testid={`preset-${item.id}`}
              data-preset-value={item.id}
              tabIndex={selected ? 0 : -1}
              disabled={disabled}
              onClick={() => setPreset(item.id)}
              className={chipClass(selected)}
            >
              <Swatch colors={item.swatch} selected={selected} />
              <span>{presetName(item, locale)}</span>
            </button>
          );
        })}
      </div>

      <div className="flex items-center gap-2">
        <p
          aria-live="polite"
          data-testid="preset-description"
          className="min-h-[1.125rem] flex-1 text-xs leading-relaxed text-surface-500"
        >
          {description}
        </p>
        <button
          type="button"
          onClick={() => setCreatorOpen(true)}
          disabled={disabled}
          className="inline-flex items-center gap-1 rounded-md px-1.5 py-0.5 text-[11px] text-surface-500 hover:text-surface-100 hover:bg-surface-800 disabled:opacity-40 focus-ring"
        >
          <PlusIcon className="w-3 h-3" aria-hidden="true" />
          {t('preset.create')}
        </button>
      </div>
      {creatorModal}
    </div>
  );
}
