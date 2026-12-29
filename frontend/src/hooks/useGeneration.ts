import { useCallback } from 'react';
import { connectGenerateSSE, connectIterateSSE, connectSiteSSE } from '../services/sse';
import {
  createMessage,
  getPages,
  getUsage,
  saveProjectVersion,
  updateComment,
} from '../services/api';
import { createSessionId, saveSession } from '../services/session';
import { useAppStore } from '../store/appStore';
import { useT } from '../i18n';
import { parseJson } from '../utils/json';
import type {
  ChatMessage,
  DesignSystem,
  PageSpec,
  ProjectPage,
  QaReport,
  SSEEvent,
  SitePlan,
} from '../types';

// Module-level run state: the Cancel button lives in a different component
// instance than the one that started the generation, so the active run id,
// AbortController and publisher must be shared across all useGeneration() callers.
let activeRunId = 0;
let activeController: AbortController | null = null;
let activePublisher: CodePublisher | null = null;

// How often the preview may refresh while a stream is running. Code chunks
// arrive far faster than the iframe can meaningfully re-render, and each
// srcDoc swap reloads the whole generated page — dozens of them per second
// read as a violent flicker. Accumulate locally, publish on a throttle.
const CODE_FLUSH_MS = 300;

interface CodePublisher {
  push: (chunk: string) => void;
  finalize: (html: string) => void;
  dispose: () => void;
}

function createCodePublisher(
  setCurrentCode: (code: string) => void,
  commitCode: (code: string) => void,
): CodePublisher {
  let accumulated = '';
  let timer: ReturnType<typeof setTimeout> | null = null;

  const flush = () => {
    if (timer !== null) {
      clearTimeout(timer);
      timer = null;
    }
    setCurrentCode(accumulated);
  };

  return {
    push(chunk) {
      accumulated += chunk;
      if (timer === null) {
        timer = setTimeout(flush, CODE_FLUSH_MS);
      }
    },
    finalize(html) {
      accumulated = html;
      flush();
      commitCode(html);
    },
    dispose() {
      if (timer !== null) {
        clearTimeout(timer);
        timer = null;
      }
    },
  };
}

function persistMessage(
  projectId: number | undefined,
  role: 'user' | 'assistant',
  content: string,
): void {
  if (!content.trim()) return;
  if (projectId) {
    if (typeof createMessage === 'function') {
      createMessage(projectId, role, content).catch(() => {});
    }
  } else {
    useAppStore.getState().addPendingMessage({ role, content });
  }
}

export function useGeneration() {
  const { t } = useT();
  const {
    setGenerating,
    setGenerationStatus,
    setGenerationError,
    setCurrentCode,
    commitCode,
    addChatMessage,
    sessionId,
    setSessionId,
    currentCode,
    chatHistory,
    isGenerating,
    generationStatus,
    generationError,
  } = useAppStore();

  const ensureSession = useCallback((): string => {
    if (sessionId) return sessionId;
    const sid = createSessionId();
    setSessionId(sid);
    saveSession(sid);
    return sid;
  }, [sessionId, setSessionId]);

  const refreshUsage = useCallback(async (sid: string) => {
    try {
      const usage = await getUsage(sid);
      // Best-effort: refresh the badge when the backend has recorded usage;
      // ignore failures so a transient network hiccup never breaks generation.
      if (usage) useAppStore.getState().setTokenUsage(usage);
    } catch {
      // Ignore transient usage-fetch failures.
    }
  }, []);

  const handleStructuredEvent = useCallback((event: SSEEvent): boolean => {
    const store = useAppStore.getState();
    switch (event.type) {
      case 'plan':
        store.appendGenerationPlan(event.content);
        return true;
      case 'spec': {
        const spec = parseJson<PageSpec>(event.content);
        if (spec) store.setGenerationSpec(spec);
        return true;
      }
      case 'design_system': {
        const ds = parseJson<DesignSystem>(event.content);
        if (ds) store.setDesignSystem(ds);
        return true;
      }
      case 'qa': {
        const report = parseJson<QaReport>(event.content);
        if (report) store.setQaReport(report);
        return true;
      }
      case 'repair':
        store.setGenerationStatus('status.repairing');
        return true;
      case 'site_plan': {
        const plan = parseJson<SitePlan>(event.content);
        if (plan) store.setSitePlan(plan);
        return true;
      }
      case 'page_start': {
        const page = parseJson<{ slug: string; title: string; index: number; total: number }>(
          event.content,
        );
        if (page) {
          store.setGenerationPage(page);
          store.setGenerationStatus('status.generatingPage');
        }
        return true;
      }
      case 'page_complete': {
        const page = parseJson<{
          slug: string;
          title: string;
          html: string;
          index: number;
          total: number;
        }>(event.content);
        if (page) {
          const projectId = store.currentProject?.id ?? 0;
          store.upsertPage({
            id: 0,
            project_id: projectId,
            slug: page.slug,
            title: page.title,
            html: page.html,
            order: page.index,
            is_home: page.index === 0,
          });
        }
        return true;
      }
      case 'site_complete': {
        const site = parseJson<{
          site_plan: SitePlan;
          design_system: DesignSystem;
          pages: { slug: string; title: string; html: string }[];
        }>(event.content);
        if (site) {
          const projectId = store.currentProject?.id ?? 0;
          const pages: ProjectPage[] = site.pages.map((page, index) => ({
            id: 0,
            project_id: projectId,
            slug: page.slug,
            title: page.title,
            html: page.html,
            order: index,
            is_home: index === 0,
          }));
          store.setPages(pages);
          store.setSitePlan(site.site_plan);
          if (site.design_system) store.setDesignSystem(site.design_system);
          if (pages.length) store.setActivePageSlug(pages[0].slug);
          if (store.currentProject && typeof getPages === 'function') {
            const projectId = store.currentProject.id;
            const expectedSlugs = new Set(pages.map((page) => page.slug));
            void getPages(projectId)
              .then((saved) => {
                if (!saved.length) return;
                const current = useAppStore.getState();
                if (current.currentProject?.id !== projectId) return;
                if (
                  !Array.from(expectedSlugs).every((slug) =>
                    saved.some((page) => page.slug === slug),
                  )
                ) {
                  return;
                }
                current.setPages(saved);
                const home = saved.find((page) => page.is_home) ?? saved[0];
                if (home && !current.activePageSlug) current.setActivePageSlug(home.slug);
              })
              .catch(() => {});
          }
        }
        return true;
      }
      case 'section':
        return true;
      default:
        return false;
    }
  }, []);

  const generate = useCallback(
    async (prompt: string) => {
      const sid = ensureSession();
      const runId = ++activeRunId;
      const isActive = () => runId === activeRunId;
      const controller = new AbortController();
      activeController = controller;
      setGenerationError(null);
      setGenerating(true);
      setGenerationStatus('status.analysis');
      setCurrentCode('', { resetHistory: true });
      const store = useAppStore.getState();
      store.setGenerationPlan('');
      store.setGenerationSpec(null);
      store.setQaReport(null);
      store.setGenerationPage(null);
      store.setSitePlan(null);
      store.setPages([]);
      store.setActivePageSlug(null);

      const userMessage: ChatMessage = { role: 'user', content: prompt };
      addChatMessage(userMessage);
      persistMessage(store.currentProject?.id, 'user', prompt);

      const publisher = createCodePublisher(
        (code) => setCurrentCode(code, { history: false }),
        commitCode,
      );
      activePublisher = publisher;

      const handleEvent = (event: SSEEvent) => {
        if (!isActive()) return;
        if (handleStructuredEvent(event)) return;

        switch (event.type) {
          case 'analysis':
            setGenerationStatus('status.analysis');
            break;
          case 'design':
            setGenerationStatus('status.design');
            break;
          case 'code':
            setGenerationStatus('status.code');
            publisher.push(event.content);
            break;
        }
      };

      const handleError = (err: Error) => {
        if (!isActive()) return;
        if (activeController === controller) activeController = null;
        activePublisher = null;
        publisher.dispose();
        setGenerationError(err.message);
        setGenerating(false);
        setGenerationStatus('');
      };

      const handleComplete = (finalHtml: string) => {
        if (!isActive()) return;
        if (activeController === controller) activeController = null;
        activePublisher = null;
        publisher.finalize(finalHtml);
        setGenerating(false);
        setGenerationStatus('status.done');
        const assistantMessage: ChatMessage = { role: 'assistant', content: t('chat.designReady') };
        addChatMessage(assistantMessage);
        persistMessage(
          useAppStore.getState().currentProject?.id,
          'assistant',
          assistantMessage.content,
        );
        void refreshUsage(sid);
      };

      const { selectedModel, planOn, attachments, preset, currentProject, designSystem, brief } =
        useAppStore.getState();
      // A fresh generation starts a new visual context: consume the current
      // attachments for this request only, so stale images never leak into
      // an unrelated page created later.
      useAppStore.getState().clearAttachments();
      const extras: Parameters<typeof connectGenerateSSE>[2] = {
        session_id: sid,
        model: selectedModel,
        plan: planOn,
        images: attachments.map((a) => a.dataUrl),
        preset,
      };
      if (currentProject) extras.project_id = currentProject.id;
      if (designSystem) extras.design_system = designSystem;
      if (brief) extras.brief = brief;
      await connectGenerateSSE(
        prompt,
        {
          onEvent: handleEvent,
          onError: handleError,
          onComplete: handleComplete,
          signal: controller.signal,
        },
        extras,
      );
    },
    [
      ensureSession,
      setGenerating,
      setGenerationStatus,
      setGenerationError,
      setCurrentCode,
      commitCode,
      addChatMessage,
      handleStructuredEvent,
      refreshUsage,
      t,
    ],
  );

  const generateSite = useCallback(
    async (prompt: string) => {
      const sid = ensureSession();
      const runId = ++activeRunId;
      const isActive = () => runId === activeRunId;
      const controller = new AbortController();
      activeController = controller;
      setGenerationError(null);
      setGenerating(true);
      setGenerationStatus('status.analysis');
      setCurrentCode('', { resetHistory: true });
      const store = useAppStore.getState();
      store.setGenerationPlan('');
      store.setGenerationSpec(null);
      store.setQaReport(null);
      store.setGenerationPage(null);
      store.setSitePlan(null);
      store.setPages([]);
      store.setActivePageSlug(null);

      const userMessage: ChatMessage = { role: 'user', content: prompt };
      addChatMessage(userMessage);
      persistMessage(store.currentProject?.id, 'user', prompt);

      const publisher = createCodePublisher(
        (code) => setCurrentCode(code, { history: false }),
        commitCode,
      );
      activePublisher = publisher;

      const handleEvent = (event: SSEEvent) => {
        if (!isActive()) return;
        if (handleStructuredEvent(event)) return;
        switch (event.type) {
          case 'analysis':
            setGenerationStatus('status.analysis');
            break;
          case 'design':
            setGenerationStatus('status.design');
            break;
          case 'code':
            setGenerationStatus('status.code');
            publisher.push(event.content);
            break;
        }
      };

      const handleError = (err: Error) => {
        if (!isActive()) return;
        if (activeController === controller) activeController = null;
        activePublisher = null;
        publisher.dispose();
        setGenerationError(err.message);
        setGenerating(false);
        setGenerationStatus('');
      };

      const handleComplete = (finalHtml: string) => {
        if (!isActive()) return;
        if (activeController === controller) activeController = null;
        activePublisher = null;
        publisher.finalize(finalHtml);
        setGenerating(false);
        setGenerationStatus('status.done');
        const assistantMessage: ChatMessage = { role: 'assistant', content: t('chat.siteReady') };
        addChatMessage(assistantMessage);
        persistMessage(
          useAppStore.getState().currentProject?.id,
          'assistant',
          assistantMessage.content,
        );
        void refreshUsage(sid);
      };

      const { selectedModel, preset, currentProject, designSystem, brief } = useAppStore.getState();
      useAppStore.getState().clearAttachments();
      const extras: Parameters<typeof connectSiteSSE>[2] = {
        session_id: sid,
        model: selectedModel,
        preset,
        auto_qa: true,
      };
      if (currentProject) extras.project_id = currentProject.id;
      if (designSystem) extras.design_system = designSystem;
      if (brief) extras.brief = brief;
      await connectSiteSSE(
        prompt,
        {
          onEvent: handleEvent,
          onError: handleError,
          onComplete: handleComplete,
          signal: controller.signal,
        },
        extras,
      );
    },
    [
      ensureSession,
      setGenerating,
      setGenerationStatus,
      setGenerationError,
      setCurrentCode,
      commitCode,
      addChatMessage,
      handleStructuredEvent,
      refreshUsage,
      t,
    ],
  );

  const iterate = useCallback(
    async (message: string) => {
      const sid = ensureSession();
      const runId = ++activeRunId;
      const isActive = () => runId === activeRunId;
      const controller = new AbortController();
      activeController = controller;
      setGenerationError(null);
      setGenerating(true);
      setGenerationStatus('status.processingEdits');
      const store = useAppStore.getState();
      store.setGenerationPlan('');
      store.setQaReport(null);

      const userMessage: ChatMessage = { role: 'user', content: message };
      addChatMessage(userMessage);
      persistMessage(store.currentProject?.id, 'user', message);

      const updatedHistory = [...chatHistory, userMessage];

      const publisher = createCodePublisher(
        (code) => setCurrentCode(code, { history: false }),
        commitCode,
      );
      activePublisher = publisher;

      const handleEvent = (event: SSEEvent) => {
        if (!isActive()) return;
        if (handleStructuredEvent(event)) return;

        switch (event.type) {
          case 'analysis':
            setGenerationStatus('status.analysisEdits');
            break;
          case 'design':
            setGenerationStatus('status.designEdits');
            break;
          case 'code':
            setGenerationStatus('status.code');
            publisher.push(event.content);
            break;
        }
      };

      const handleError = (err: Error) => {
        if (!isActive()) return;
        if (activeController === controller) activeController = null;
        activePublisher = null;
        publisher.dispose();
        setGenerationError(err.message);
        setGenerating(false);
        setGenerationStatus('');
        const assistantMessage: ChatMessage = {
          role: 'assistant',
          content: t('chat.errorOccurred', { message: err.message }),
        };
        addChatMessage(assistantMessage);
        persistMessage(
          useAppStore.getState().currentProject?.id,
          'assistant',
          assistantMessage.content,
        );
        useAppStore.getState().setPendingReviewCommentIds([]);
      };

      const handleComplete = (finalHtml: string) => {
        if (!isActive()) return;
        if (activeController === controller) activeController = null;
        activePublisher = null;
        publisher.finalize(finalHtml);
        setGenerating(false);
        setGenerationStatus('');

        // The selected element is a one-shot hint for this iteration; drop it
        // so a later chat message does not silently re-target the same node.
        useAppStore.getState().clearSelectedElement();

        const assistantMessage: ChatMessage = {
          role: 'assistant',
          content: t('chat.designUpdated'),
        };
        addChatMessage(assistantMessage);

        // Auto-save a version when iterating on a saved project so the
        // version history stays meaningful.
        const project = useAppStore.getState().currentProject;
        if (project) {
          saveProjectVersion(project.id, finalHtml, message).catch(() => {});
          persistMessage(project.id, 'assistant', assistantMessage.content);
          const pendingIds = useAppStore.getState().pendingReviewCommentIds;
          if (pendingIds.length && typeof updateComment === 'function') {
            const resolved = new Set(pendingIds);
            for (const commentId of pendingIds) {
              updateComment(project.id, commentId, { status: 'resolved' }).catch(() => {});
            }
            const current = useAppStore.getState();
            current.setReviewComments(
              current.reviewComments.map((item) =>
                resolved.has(item.id) ? { ...item, status: 'resolved' } : item,
              ),
            );
            current.setPendingReviewCommentIds([]);
          }
        } else {
          persistMessage(undefined, 'assistant', assistantMessage.content);
        }

        void refreshUsage(sid);
      };

      const {
        selectedModel,
        planOn,
        attachments,
        selectedElement,
        preset,
        currentProject,
        activePageSlug,
        designSystem,
        brief,
      } = useAppStore.getState();
      const selectedElementJson = selectedElement
        ? JSON.stringify({
            tag: selectedElement.tag,
            id: selectedElement.id,
            classes: selectedElement.classes,
            text: selectedElement.text,
            selector: selectedElement.selector,
            outerHTML: selectedElement.outerHTML,
            styles: selectedElement.styles,
            sectionId: selectedElement.sectionId,
          })
        : null;

      const extras: Parameters<typeof connectIterateSSE>[5] = {
        model: selectedModel,
        plan: planOn,
        images: attachments.map((a) => a.dataUrl),
        selected_element: selectedElementJson,
        preset,
      };
      if (currentProject) extras.project_id = currentProject.id;
      if (activePageSlug) extras.page_slug = activePageSlug;
      if (designSystem) extras.design_system = designSystem;
      if (brief) extras.brief = brief;

      await connectIterateSSE(
        sid,
        message,
        currentCode,
        updatedHistory,
        {
          onEvent: handleEvent,
          onError: handleError,
          onComplete: handleComplete,
          signal: controller.signal,
        },
        extras,
      );
    },
    [
      ensureSession,
      sessionId,
      currentCode,
      chatHistory,
      addChatMessage,
      setGenerating,
      setGenerationStatus,
      setGenerationError,
      setCurrentCode,
      commitCode,
      handleStructuredEvent,
      refreshUsage,
      t,
    ],
  );

  const cancel = useCallback(() => {
    activeRunId += 1;
    activeController?.abort();
    activeController = null;
    activePublisher?.dispose();
    activePublisher = null;
    setGenerating(false);
    setGenerationStatus('');
  }, [setGenerating, setGenerationStatus]);

  return {
    generate,
    generateSite,
    iterate,
    cancel,
    error: generationError,
    isGenerating,
    status: generationStatus,
  };
}
