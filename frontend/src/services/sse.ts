import type { ChatMessage, SSEEvent } from '../types';
import { BASE_URL } from './api';
import { instanceAuthHeaders, notifyUnauthorized } from './instanceAuth';
import { t, type TranslationKey } from '../i18n';
import { parseJson } from '../utils/json';

// Backend sends machine-readable error codes in an `error` event's content
// (e.g. `llm_provider_error:401`) rather than a localized string, so the
// frontend can render them in the active locale. Codes are resolved through
// this map; anything unrecognized passes through as-is.
const ERROR_CODES: Record<string, TranslationKey> = {
  llm_provider_error: 'errors.llmProviderError',
};

function translateErrorContent(content: string): string {
  const [code, param] = content.split(':', 2);
  const key = ERROR_CODES[code];
  return key ? t(key, param !== undefined ? { status: param } : undefined) : content;
}

interface SSEOptions {
  onEvent: (event: SSEEvent) => void;
  onError: (error: Error) => void;
  onComplete: (finalHtml: string) => void;
  /** Optional caller-owned signal used to cancel the in-flight request. */
  signal?: AbortSignal;
}

// Optional extra fields forwarded into the request body. Kept separate from
// the positional args so existing callers stay source-compatible.
export interface GenerateSSEExtras {
  session_id?: string | null;
  model?: string | null;
  plan?: boolean;
  images?: string[];
  preset?: string | null;
  project_id?: number | null;
  design_system?: unknown;
  brief?: unknown;
  auto_qa?: boolean | null;
  use_browser?: boolean | null;
  use_vision?: boolean | null;
  structured?: boolean | null;
}

export interface IterateSSEExtras {
  model?: string | null;
  plan?: boolean;
  images?: string[];
  selected_element?: string | null;
  preset?: string | null;
  project_id?: number | null;
  page_slug?: string | null;
  section_id?: string | null;
  design_system?: unknown;
  brief?: unknown;
  auto_qa?: boolean | null;
  use_browser?: boolean | null;
  structured?: boolean | null;
}

export interface SiteSSEExtras {
  session_id?: string | null;
  model?: string | null;
  preset?: string | null;
  project_id?: number | null;
  design_system?: unknown;
  brief?: unknown;
  auto_qa?: boolean | null;
}

const INACTIVITY_TIMEOUT_MS = 120_000;
const RETRY_BACKOFF_MS = 800;

/**
 * Streams an SSE POST response to `onEvent`/`onComplete`, reporting failures
 * through `onError`.
 *
 * Transient network failures get exactly one automatic retry after a short
 * backoff when no event has been delivered yet: fetch() rejecting with a
 * network-level error (TypeError) or an HTTP status >= 500. Once any event has
 * reached onEvent the attempt is never replayed, because partial state (code,
 * plan, status) would be duplicated. Never retried: 4xx responses (429 keeps
 * its rate-limit message), aborted requests, and the inactivity timeout.
 */
function parseSSELine(line: string): SSEEvent | null {
  const trimmed = line.trim();
  if (!trimmed.startsWith('data: ')) return null;

  const jsonStr = trimmed.slice(6).trim();
  if (!jsonStr) return null;
  return parseJson<SSEEvent>(jsonStr);
}

async function connectSSE(url: string, body: unknown, options: SSEOptions): Promise<void> {
  const { onEvent, onError, onComplete, signal: externalSignal } = options;
  let finalHtml = '';
  let completed = false;
  let settled = false;
  let retried = false;
  let delivered = false;
  let abortRequested = false;
  const controller = new AbortController();
  let inactivityTimer: ReturnType<typeof setTimeout> | null = null;

  const abortFromExternal = () => controller.abort();
  if (externalSignal) {
    if (externalSignal.aborted) controller.abort();
    else externalSignal.addEventListener('abort', abortFromExternal, { once: true });
  }
  const detachExternal = () => {
    externalSignal?.removeEventListener('abort', abortFromExternal);
  };

  const clearTimer = () => {
    if (inactivityTimer) {
      clearTimeout(inactivityTimer);
      inactivityTimer = null;
    }
  };

  const resetTimer = () => {
    clearTimer();
    inactivityTimer = setTimeout(() => {
      controller.abort();
      settle(() => onError(new Error(t('errors.timeout'))));
    }, INACTIVITY_TIMEOUT_MS);
  };

  const settle = (fn: () => void) => {
    if (settled) return;
    settled = true;
    clearTimer();
    detachExternal();
    fn();
  };

  const isAborted = () => abortRequested || controller.signal.aborted;

  const isRetryable = (error: unknown, status?: number): boolean => {
    if (retried || settled || isAborted() || delivered) return false;
    if (status !== undefined) return status >= 500;
    // fetch() rejects with a TypeError on network-level failures.
    return error instanceof TypeError;
  };

  // Runs one attempt; returns true when a retry should be performed. A
  // retryable failure on the retry attempt itself settles with the underlying
  // error instead of returning true (retried is already set).
  const runAttempt = async (): Promise<boolean> => {
    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...instanceAuthHeaders() },
        body: JSON.stringify(body),
        signal: controller.signal,
      });

      if (response.status === 401) {
        notifyUnauthorized();
        throw new Error(t('errors.unauthorized'));
      }

      if (response.status >= 500) {
        if (isRetryable(undefined, response.status)) return true;
        throw new Error(t('errors.serverError', { status: response.status }));
      }

      if (!response.ok) {
        throw new Error(
          response.status === 429
            ? t('errors.rateLimit')
            : t('errors.serverError', { status: response.status }),
        );
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error(t('errors.bodyUnreadable'));
      }

      const decoder = new TextDecoder();
      let buffer = '';
      resetTimer();

      while (true) {
        let done: boolean;
        let value: Uint8Array | undefined;
        try {
          ({ done, value } = await reader.read());
        } catch (error) {
          // Stream failed mid-read (connection dropped, proxy reset).
          if (isRetryable(error)) return true;
          throw error;
        }
        if (done) break;
        resetTimer();

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          const event = parseSSELine(line);
          if (!event) continue;

          delivered = true;
          onEvent(event);

          if (event.type === 'code') {
            finalHtml += event.content;
          } else if (event.type === 'complete') {
            completed = true;
            if (event.content) {
              finalHtml = event.content;
            }
            settle(() => onComplete(finalHtml));
          } else if (event.type === 'error') {
            settle(() => onError(new Error(translateErrorContent(event.content))));
          }
        }
      }

      // Clean EOF without a `complete` event means the stream was cut short —
      // surface an error so the loading state never hangs forever.
      if (!completed) {
        settle(() => onError(new Error(t('errors.connectionLost'))));
      }
      return false;
    } catch (error) {
      if (error instanceof DOMException && error.name === 'AbortError') {
        // User-initiated cancel (or inactivity timeout, already settled above).
        settle(() => onError(new Error(t('errors.cancelled'))));
        return false;
      }
      if (isRetryable(error)) return true;
      settle(() => onError(error instanceof Error ? error : new Error(t('errors.network'))));
      return false;
    }
  };

  if (await runAttempt()) {
    retried = true;
    clearTimer();
    await new Promise((resolve) => setTimeout(resolve, RETRY_BACKOFF_MS));
    if (settled || isAborted()) {
      clearTimer();
      detachExternal();
      return;
    }
    // Discard any partial output from the failed attempt before retrying.
    finalHtml = '';
    await runAttempt();
  }
  clearTimer();
  detachExternal();
}

export function connectGenerateSSE(
  prompt: string,
  options: SSEOptions,
  extras?: GenerateSSEExtras,
): Promise<void> {
  return connectSSE(`${BASE_URL}/api/generate`, { prompt, ...(extras ?? {}) }, options);
}

export function connectIterateSSE(
  sessionId: string | undefined,
  message: string,
  currentCode: string,
  history: ChatMessage[],
  options: SSEOptions,
  extras?: IterateSSEExtras,
): Promise<void> {
  return connectSSE(
    `${BASE_URL}/api/iterate`,
    {
      session_id: sessionId,
      message,
      current_code: currentCode,
      history: history.slice(-10),
      ...(extras ?? {}),
    },
    options,
  );
}

export function connectSiteSSE(
  prompt: string,
  options: SSEOptions,
  extras?: SiteSSEExtras,
): Promise<void> {
  return connectSSE(`${BASE_URL}/api/generate-site`, { prompt, ...(extras ?? {}) }, options);
}

export function connectSectionSSE(
  code: string,
  sectionId: string,
  instruction: string,
  options: SSEOptions,
  extras?: {
    model?: string | null;
    preset?: string | null;
    design_system?: unknown;
    session_id?: string | null;
    project_id?: number | null;
    page_slug?: string | null;
  },
): Promise<void> {
  return connectSSE(
    `${BASE_URL}/api/sections/regenerate`,
    { code, section_id: sectionId, instruction, ...(extras ?? {}) },
    options,
  );
}
