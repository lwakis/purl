import { useCallback, useEffect, useRef, useState } from 'react';
import {
  SparklesIcon,
  GlobeAltIcon,
  Squares2X2Icon,
  RectangleStackIcon,
  DocumentTextIcon,
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';
import { useAppStore } from '../store/appStore';
import { useGeneration } from '../hooks/useGeneration';
import { enhancePrompt, importUrl } from '../services/api';
import GenerationProgress from './GenerationProgress';
import ErrorAlert from './ErrorAlert';
import PresetPicker from './PresetPicker';
import { useT } from '../i18n';
import { MAX_PROMPT_LENGTH } from '../constants';

export default function PromptInput() {
  const {
    prompt,
    setPrompt,
    generationError,
    setGenerationError,
    selectedModel,
    brief,
    setBriefOpen,
    setDesignSystem,
    setTemplatesOpen,
    setVariantsOpen,
  } = useAppStore();
  const { generate, generateSite, isGenerating } = useGeneration();
  const { t } = useT();

  const [focused, setFocused] = useState(false);
  const [exampleIndex, setExampleIndex] = useState(0);
  const [isImproving, setIsImproving] = useState(false);
  const [siteMode, setSiteMode] = useState(false);
  const [urlOpen, setUrlOpen] = useState(false);
  const [url, setUrl] = useState('');
  const [importing, setImporting] = useState(false);

  const textareaRef = useRef<HTMLTextAreaElement>(null);
  // Guards against a second click landing while a request is in flight, and
  // against writing state after the component has unmounted (React 19-safe).
  const improvingRef = useRef(false);
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const examples = [
    t('prompt.example1'),
    t('prompt.example2'),
    t('prompt.example3'),
    t('prompt.example4'),
  ];

  // Rotating placeholder examples only while idle: empty, unfocused, and not
  // generating. Focused/typed states fall back to the static question.
  const idle = !focused && prompt.trim() === '' && !isGenerating;
  const placeholder = idle ? examples[exampleIndex] : t('prompt.placeholder');

  useEffect(() => {
    if (!idle) return;
    if (
      typeof window !== 'undefined' &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches
    )
      return;
    const id = setInterval(() => setExampleIndex((i) => (i + 1) % examples.length), 3500);
    return () => clearInterval(id);
  }, [idle, examples.length]);

  const handlePromptChange = useCallback(
    (e: React.ChangeEvent<HTMLTextAreaElement>) => {
      const value = e.target.value;
      setPrompt(value.length > MAX_PROMPT_LENGTH ? value.slice(0, MAX_PROMPT_LENGTH) : value);
    },
    [setPrompt],
  );

  const handleGenerate = useCallback(() => {
    if (!prompt.trim() || isGenerating) return;
    if (siteMode) {
      generateSite(prompt.trim());
    } else {
      generate(prompt.trim());
    }
  }, [prompt, generate, generateSite, isGenerating, siteMode]);

  const handleImportUrl = useCallback(async () => {
    const value = url.trim();
    if (!value || importing || isGenerating) return;
    if (typeof importUrl !== 'function') return;
    setImporting(true);
    try {
      const result = await importUrl(value);
      if (!mountedRef.current) return;
      setPrompt(result.prompt);
      setDesignSystem(result.design_system);
      setUrlOpen(false);
      toast.success(t('prompt.urlImported'));
    } catch (err) {
      if (mountedRef.current) {
        toast.error(err instanceof Error ? err.message : t('prompt.urlImportFailed'));
      }
    } finally {
      if (mountedRef.current) setImporting(false);
    }
  }, [url, importing, isGenerating, setPrompt, setDesignSystem, t]);

  const handleImprove = useCallback(async () => {
    const value = prompt.trim();
    if (!value || isGenerating || improvingRef.current) return;
    improvingRef.current = true;
    setIsImproving(true);
    try {
      const improved = await enhancePrompt(value, selectedModel);
      if (!mountedRef.current) return;
      setPrompt(improved);
      textareaRef.current?.focus();
    } catch {
      // The raw backend detail is technical; surface the localized message.
      if (mountedRef.current) toast.error(t('errors.enhancePrompt'));
    } finally {
      improvingRef.current = false;
      if (mountedRef.current) setIsImproving(false);
    }
  }, [prompt, isGenerating, selectedModel, setPrompt, t]);

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
      if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        handleGenerate();
      }
    },
    [handleGenerate],
  );

  return (
    <div className="space-y-6 animate-fade-in">
      {generationError && (
        <ErrorAlert message={generationError} onDismiss={() => setGenerationError(null)} />
      )}

      <div className="space-y-2">
        <h1 className="text-2xl lg:text-3xl font-extrabold tracking-tight text-surface-100 text-balance">
          {t('prompt.title')}
        </h1>
        <p className="text-sm lg:text-base text-surface-400 text-balance">{t('prompt.subtitle')}</p>
      </div>

      <div className="relative">
        <textarea
          ref={textareaRef}
          value={prompt}
          onChange={handlePromptChange}
          onKeyDown={handleKeyDown}
          onFocus={() => setFocused(true)}
          onBlur={() => setFocused(false)}
          aria-label={t('prompt.aria')}
          data-testid="prompt-input"
          disabled={isGenerating}
          placeholder={placeholder}
          className="w-full bg-surface-900 border border-line rounded-xl px-5 pt-4 pb-14 text-base text-surface-100 placeholder:text-surface-500 focus:border-primary-500/60 focus:ring-2 focus:ring-primary-500/30 focus:outline-none transition-shadow resize-none min-h-[200px] leading-relaxed pr-20"
          rows={4}
        />

        {prompt.length > MAX_PROMPT_LENGTH - 200 && (
          <span
            className={`pointer-events-none absolute top-2 right-3 font-mono text-[10px] ${
              prompt.length >= MAX_PROMPT_LENGTH ? 'text-status-warning' : 'text-surface-500'
            }`}
            aria-live="polite"
          >
            {prompt.length}/{MAX_PROMPT_LENGTH}
          </span>
        )}

        <button
          type="button"
          onClick={handleImprove}
          disabled={!prompt.trim() || isGenerating || isImproving}
          aria-busy={isImproving}
          data-testid="improve-button"
          aria-label={t('prompt.improve')}
          className={`absolute bottom-3 left-3 z-10 flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium border transition-all focus-ring ${
            isImproving
              ? 'bg-surface-800 text-primary-400 border-primary-500/40 cursor-progress'
              : prompt.trim() && !isGenerating
                ? 'bg-surface-800 text-surface-300 border-line hover:text-surface-100 hover:border-line-strong active:scale-[0.98]'
                : 'bg-surface-800 text-surface-500 border-line cursor-not-allowed'
          }`}
        >
          {isImproving ? (
            <span
              className="w-3.5 h-3.5 rounded-full border-2 border-current border-t-transparent animate-spin"
              aria-hidden="true"
            />
          ) : (
            <SparklesIcon className="w-3.5 h-3.5" aria-hidden="true" />
          )}
          <span>{isImproving ? t('prompt.improving') : t('prompt.improve')}</span>
        </button>

        <button
          onClick={handleGenerate}
          disabled={!prompt.trim() || isGenerating}
          data-testid="generate-button"
          aria-label={t('prompt.generate')}
          className={`absolute bottom-3 right-3 z-10 flex items-center justify-center gap-2 p-3 rounded-lg transition-all focus-ring ${
            isGenerating
              ? 'bg-primary-600 text-white shadow-cta animate-safelight-breathe'
              : prompt.trim()
                ? 'bg-primary-600 text-white shadow-cta hover:bg-primary-700 active:scale-[0.98]'
                : 'bg-surface-800 text-surface-500 border-line cursor-not-allowed'
          }`}
        >
          {isGenerating ? (
            <>
              <span className="loading-dot" />
              <span className="loading-dot" />
              <span className="loading-dot" />
            </>
          ) : (
            <SparklesIcon className="w-5 h-5" />
          )}
        </button>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => setBriefOpen(true)}
          disabled={isGenerating}
          className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors focus-ring disabled:opacity-40 ${
            brief
              ? 'bg-primary-600/15 border-primary-500/50 text-primary-300'
              : 'bg-surface-900 border-line text-surface-300 hover:text-surface-100 hover:border-line-strong'
          }`}
        >
          <DocumentTextIcon className="w-3.5 h-3.5" />
          {t('brief.open')}
        </button>
        <button
          type="button"
          onClick={() => setTemplatesOpen(true)}
          disabled={isGenerating}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-surface-900 border border-line text-surface-300 hover:text-surface-100 hover:border-line-strong transition-colors focus-ring disabled:opacity-40"
        >
          <Squares2X2Icon className="w-3.5 h-3.5" />
          {t('prompt.templates')}
        </button>
        <button
          type="button"
          onClick={() => setVariantsOpen(true)}
          disabled={isGenerating}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-surface-900 border border-line text-surface-300 hover:text-surface-100 hover:border-line-strong transition-colors focus-ring disabled:opacity-40"
        >
          <SparklesIcon className="w-3.5 h-3.5" />
          {t('prompt.variants')}
        </button>
        <button
          type="button"
          onClick={() => setUrlOpen((open) => !open)}
          disabled={isGenerating}
          aria-expanded={urlOpen}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-surface-900 border border-line text-surface-300 hover:text-surface-100 hover:border-line-strong transition-colors focus-ring disabled:opacity-40"
        >
          <GlobeAltIcon className="w-3.5 h-3.5" />
          {t('prompt.fromUrl')}
        </button>
        <button
          type="button"
          onClick={() => setSiteMode((on) => !on)}
          disabled={isGenerating}
          aria-pressed={siteMode}
          className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors focus-ring disabled:opacity-40 ${
            siteMode
              ? 'bg-primary-600/15 border-primary-500/50 text-primary-300'
              : 'bg-surface-900 border-line text-surface-300 hover:text-surface-100 hover:border-line-strong'
          }`}
        >
          <RectangleStackIcon className="w-3.5 h-3.5" />
          {t('prompt.siteMode')}
        </button>
      </div>

      {urlOpen && (
        <div className="flex gap-2">
          <input
            type="url"
            value={url}
            onChange={(event) => setUrl(event.target.value)}
            placeholder="https://example.com"
            aria-label={t('prompt.urlPlaceholder')}
            className="flex-1 min-w-0 rounded-lg bg-surface-900 border border-line px-3 py-2 text-sm text-surface-100 placeholder:text-surface-500 focus:border-primary-500/60 focus:ring-2 focus:ring-primary-500/30 focus:outline-none"
          />
          <button
            type="button"
            onClick={() => void handleImportUrl()}
            disabled={!url.trim() || importing || isGenerating}
            className="px-3 py-2 rounded-lg text-xs font-medium bg-primary-600 text-white hover:bg-primary-700 disabled:opacity-40 focus-ring"
          >
            {importing ? t('prompt.importing') : t('prompt.importUrl')}
          </button>
        </div>
      )}

      <PresetPicker />

      <GenerationProgress />
    </div>
  );
}
