import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { XMarkIcon } from '@heroicons/react/24/outline';
import { useAppStore } from '../store/appStore';
import { patchElement, saveProjectVersion } from '../services/api';
import { connectSectionSSE } from '../services/sse';
import { useT } from '../i18n';
import { PREVIEW_SIZE_CYCLE as BREAKPOINTS } from '../constants';
import { DEFAULT_DESIGN_COLORS } from '../utils/designTokens';
import SectionVariantsDialog from './SectionVariantsDialog';

const STYLE_FIELDS = [
  { key: 'color', labelKey: 'inspector.color', placeholder: DEFAULT_DESIGN_COLORS.text },
  {
    key: 'background-color',
    labelKey: 'inspector.background',
    placeholder: DEFAULT_DESIGN_COLORS.background,
  },
  { key: 'font-size', labelKey: 'inspector.fontSize', placeholder: '1.125rem' },
  { key: 'font-weight', labelKey: 'inspector.fontWeight', placeholder: '600' },
  { key: 'line-height', labelKey: 'inspector.lineHeight', placeholder: '1.5' },
  { key: 'letter-spacing', labelKey: 'inspector.letterSpacing', placeholder: '0.02em' },
  { key: 'text-align', labelKey: 'inspector.textAlign', placeholder: 'left' },
  { key: 'padding', labelKey: 'inspector.padding', placeholder: '12px 20px' },
  { key: 'margin', labelKey: 'inspector.margin', placeholder: '0 0 16px' },
  { key: 'border-radius', labelKey: 'inspector.radius', placeholder: '8px' },
  { key: 'width', labelKey: 'inspector.width', placeholder: '100%' },
  { key: 'max-width', labelKey: 'inspector.maxWidth', placeholder: '72rem' },
  { key: 'gap', labelKey: 'inspector.gap', placeholder: '16px' },
  {
    key: 'border',
    labelKey: 'inspector.border',
    placeholder: `1px solid ${DEFAULT_DESIGN_COLORS.border}`,
  },
  { key: 'box-shadow', labelKey: 'inspector.shadow', placeholder: '0 8px 30px rgba(0,0,0,.12)' },
  { key: 'opacity', labelKey: 'inspector.opacity', placeholder: '1' },
] as const;

const STATES = ['default', 'hover', 'focus'] as const;

export default function ElementInspector() {
  const { t } = useT();
  const {
    selectedElement,
    clearSelectedElement,
    currentCode,
    commitCode,
    currentProject,
    activePageSlug,
    pages,
    upsertPage,
    selectedModel,
    preset,
    designSystem,
    sessionId,
  } = useAppStore();

  const [text, setText] = useState('');
  const [alt, setAlt] = useState('');
  const [tabIndex, setTabIndex] = useState('');
  const [styles, setStyles] = useState<Record<string, string>>({});
  const [breakpoint, setBreakpoint] = useState<(typeof BREAKPOINTS)[number]>('desktop');
  const [state, setState] = useState<(typeof STATES)[number]>('default');
  const [instruction, setInstruction] = useState('');
  const [busy, setBusy] = useState<'apply' | 'section' | null>(null);
  const [variantsOpen, setVariantsOpen] = useState(false);

  useEffect(() => {
    if (!selectedElement) return;
    setText(selectedElement.text || '');
    setAlt(selectedElement.alt ?? '');
    setTabIndex(selectedElement.tabIndex ?? '');
    const initial: Record<string, string> = {};
    for (const field of STYLE_FIELDS) {
      initial[field.key] = selectedElement.styles?.[field.key] || '';
    }
    setStyles(initial);
    setBreakpoint('desktop');
    setState('default');
    setInstruction('');
    setVariantsOpen(false);
  }, [selectedElement]);

  if (!selectedElement) return null;

  const persistCode = (code: string, message: string) => {
    commitCode(code);
    if (currentProject) {
      saveProjectVersion(currentProject.id, code, message).catch(() => {});
    }
    if (activePageSlug) {
      const page = pages.find((item) => item.slug === activePageSlug);
      if (page) upsertPage({ ...page, html: code });
    }
  };

  const handleApply = async () => {
    if (busy) return;
    setBusy('apply');
    try {
      const styleChanges: Record<string, string | null> = {};
      for (const field of STYLE_FIELDS) {
        const value = (styles[field.key] || '').trim();
        const original = (selectedElement.styles?.[field.key] || '').trim();
        if (value !== original) styleChanges[field.key] = value || null;
      }
      const changes: Record<string, unknown> = {};
      if (text !== (selectedElement.text || '')) changes.text = text;
      const attributeChanges: Record<string, string | null> = {};
      if (selectedElement.tag === 'img' && alt !== (selectedElement.alt ?? '')) {
        attributeChanges.alt = alt;
      }
      if (tabIndex.trim() !== (selectedElement.tabIndex ?? '').trim()) {
        attributeChanges.tabindex = tabIndex.trim() || null;
      }
      if (Object.keys(attributeChanges).length) changes.attributes = attributeChanges;
      if (Object.keys(styleChanges).length) {
        if (state !== 'default') {
          changes.states = { [state]: styleChanges };
        } else if (breakpoint === 'desktop') {
          changes.styles = styleChanges;
        } else {
          changes.responsive = { [breakpoint]: styleChanges };
        }
      }
      if (!Object.keys(changes).length) {
        toast(t('inspector.noChanges'));
        return;
      }
      const patched = await patchElement(currentCode, selectedElement.selector, changes);
      persistCode(patched, `Edit ${selectedElement.selector}`);
      toast.success(t('inspector.applied'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('inspector.failed'));
    } finally {
      setBusy(null);
    }
  };

  const handleRegenerateSection = async () => {
    if (busy || !selectedElement.sectionId) return;
    const prompt = instruction.trim() || t('inspector.regenerateDefault');
    setBusy('section');
    try {
      await connectSectionSSE(
        currentCode,
        selectedElement.sectionId,
        prompt,
        {
          onEvent: () => {},
          onError: (err) => {
            toast.error(err.message);
            setBusy(null);
          },
          onComplete: (html) => {
            persistCode(html, `Regenerate ${selectedElement.sectionId}`);
            toast.success(t('inspector.regenerated'));
            setBusy(null);
          },
        },
        {
          model: selectedModel,
          preset,
          design_system: designSystem,
          session_id: sessionId,
          project_id: currentProject?.id ?? null,
          page_slug: activePageSlug ?? null,
        },
      );
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('inspector.failed'));
      setBusy(null);
    }
  };

  return (
    <div
      data-testid="element-inspector"
      className="absolute top-3 right-3 z-30 w-72 max-w-[calc(100%-1.5rem)] max-h-[calc(100%-1.5rem)] overflow-y-auto rounded-lg bg-surface-800 border border-line shadow-overlay p-3 text-xs text-surface-200"
    >
      <div className="flex items-start justify-between gap-2 mb-2">
        <div className="min-w-0">
          <p className="exposure-label text-surface-500">{t('inspector.title')}</p>
          <p
            className="font-mono text-[11px] text-surface-100 truncate"
            title={selectedElement.selector}
          >
            {selectedElement.selector}
          </p>
        </div>
        <button
          type="button"
          onClick={clearSelectedElement}
          aria-label={t('inspector.close')}
          className="p-1 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-700 focus-ring"
        >
          <XMarkIcon className="w-4 h-4" aria-hidden="true" />
        </button>
      </div>

      <label className="block mb-2">
        <span className="block text-surface-400 mb-1">{t('inspector.text')}</span>
        <input
          type="text"
          value={text}
          onChange={(event) => setText(event.target.value)}
          className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
        />
      </label>

      {selectedElement.tag === 'img' && (
        <label className="block mb-2">
          <span className="block text-surface-400 mb-1">{t('inspector.altText')}</span>
          <input
            type="text"
            value={alt}
            onChange={(event) => setAlt(event.target.value)}
            placeholder={t('inspector.altPlaceholder')}
            className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
          />
        </label>
      )}

      <label className="block mb-2">
        <span className="block text-surface-400 mb-1">{t('inspector.focusOrder')}</span>
        <input
          type="text"
          inputMode="numeric"
          value={tabIndex}
          onChange={(event) => setTabIndex(event.target.value)}
          aria-label={t('inspector.focusOrder')}
          placeholder={t('inspector.focusOrderPlaceholder')}
          className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
        />
        <span className="block text-[10px] text-surface-500 mt-1">
          {t('inspector.focusOrderHint')}
        </span>
      </label>

      <label className="block mb-2">
        <span className="block text-surface-400 mb-1">{t('inspector.state')}</span>
        <select
          value={state}
          onChange={(event) => setState(event.target.value as (typeof STATES)[number])}
          className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
        >
          {STATES.map((item) => (
            <option key={item} value={item}>
              {t(`inspector.state_${item}` as never)}
            </option>
          ))}
        </select>
        {state !== 'default' && (
          <span className="block text-[10px] text-surface-500 mt-1">
            {t('inspector.stateHint')}
          </span>
        )}
      </label>

      <label className="block mb-2">
        <span className="block text-surface-400 mb-1">{t('inspector.breakpoint')}</span>
        <select
          value={breakpoint}
          disabled={state !== 'default'}
          onChange={(event) => setBreakpoint(event.target.value as (typeof BREAKPOINTS)[number])}
          className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring disabled:opacity-50"
        >
          {BREAKPOINTS.map((item) => (
            <option key={item} value={item}>
              {t(`inspector.${item}` as never)}
            </option>
          ))}
        </select>
        {breakpoint !== 'desktop' && (
          <span className="block text-[10px] text-surface-500 mt-1">
            {t('inspector.responsiveHint')}
          </span>
        )}
      </label>

      <div className="grid grid-cols-2 gap-2 mb-2">
        {STYLE_FIELDS.map((field) => (
          <label key={field.key} className="block">
            <span className="block text-surface-400 mb-1">{t(field.labelKey)}</span>
            <input
              type="text"
              value={styles[field.key] || ''}
              placeholder={field.placeholder}
              onChange={(event) =>
                setStyles((prev) => ({ ...prev, [field.key]: event.target.value }))
              }
              className="w-full rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
            />
          </label>
        ))}
      </div>

      <div className="flex items-center gap-2 mb-3">
        <button
          type="button"
          onClick={handleApply}
          disabled={busy !== null}
          className="flex-1 px-2.5 py-1.5 rounded-md font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-50 focus-ring"
        >
          {busy === 'apply' ? t('inspector.applying') : t('inspector.apply')}
        </button>
      </div>

      {selectedElement.sectionId ? (
        <div className="border-t border-line pt-2">
          <p className="exposure-label text-surface-500 mb-1">
            {t('inspector.section', { id: selectedElement.sectionId })}
          </p>
          <div className="flex gap-2">
            <input
              type="text"
              value={instruction}
              onChange={(event) => setInstruction(event.target.value)}
              placeholder={t('inspector.regeneratePlaceholder')}
              className="flex-1 min-w-0 rounded-md bg-surface-900 border border-line px-2 py-1.5 text-surface-100 focus-ring"
            />
            <button
              type="button"
              onClick={handleRegenerateSection}
              disabled={busy !== null}
              className="px-2.5 py-1.5 rounded-md font-medium bg-surface-700 text-surface-100 hover:bg-surface-600 disabled:opacity-50 focus-ring"
            >
              {busy === 'section' ? t('inspector.regenerating') : t('inspector.regenerate')}
            </button>
          </div>
          <button
            type="button"
            onClick={() => setVariantsOpen(true)}
            disabled={busy !== null}
            className="w-full mt-2 px-2.5 py-1.5 rounded-md font-medium bg-surface-800 border border-line text-surface-200 hover:border-line-strong disabled:opacity-50 focus-ring"
          >
            {t('inspector.variants')}
          </button>
        </div>
      ) : (
        <p className="text-surface-500">{t('inspector.noSection')}</p>
      )}

      {variantsOpen && selectedElement.sectionId && (
        <SectionVariantsDialog
          code={currentCode}
          sectionId={selectedElement.sectionId}
          instruction={instruction.trim() || t('inspector.regenerateDefault')}
          onApply={(html) => persistCode(html, `Variant for ${selectedElement.sectionId}`)}
          onClose={() => setVariantsOpen(false)}
        />
      )}
    </div>
  );
}
