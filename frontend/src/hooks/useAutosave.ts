import { useEffect, useRef, useState } from 'react';
import {
  createMessage,
  createPage,
  createProject,
  getPages,
  updatePage,
  updateProject,
} from '../services/api';
import { useAppStore } from '../store/appStore';
import { useT } from '../i18n';
import toast from 'react-hot-toast';

export type AutosaveStatus = 'idle' | 'saving' | 'saved' | 'error';

const DEBOUNCE_MS = 1500;
const SAVED_RESET_MS = 2000;
const ERROR_RESET_MS = 4000;

/**
 * Autosaves the current design, like chats in AI apps: after the user stops
 * typing (debounce) the latest code is persisted to the current project, or
 * a new project is created on first save. Skipped while streaming and when
 * there is nothing to save yet.
 */
export function useAutosave() {
  const { t } = useT();
  const {
    currentCode,
    currentProject,
    prompt,
    sessionId,
    isGenerating,
    preset,
    projects,
    setCurrentProject,
    addProject,
    setProjects,
    pages,
    activePageSlug,
    dirtyPages,
    pendingMessages,
    clearPendingMessages,
    setPages,
    designSystem,
    brief,
    qaReport,
    sitePlan,
    lockedSections,
  } = useAppStore();

  const [status, setStatus] = useState<AutosaveStatus>('idle');
  const [retryTick, setRetryTick] = useState(0);
  const inFlightRef = useRef(false);
  const pendingSaveRef = useRef(false);
  const statusResetTimerRef = useRef<number | null>(null);

  const scheduleStatusReset = (ms: number) => {
    if (statusResetTimerRef.current !== null) {
      window.clearTimeout(statusResetTimerRef.current);
    }
    statusResetTimerRef.current = window.setTimeout(() => setStatus('idle'), ms);
  };

  useEffect(() => {
    if (isGenerating || !currentCode.trim()) return;
    if (!sessionId && !currentProject) return;

    const timer = window.setTimeout(async () => {
      if (inFlightRef.current) {
        pendingSaveRef.current = true;
        return;
      }
      const sameJson = (a: unknown, b: unknown) =>
        JSON.stringify(a ?? null) === JSON.stringify(b ?? null);
      const live = useAppStore.getState();
      const livePages = live.pages;
      const liveActiveSlug = live.activePageSlug;
      const liveCode = live.currentCode;
      const liveProject = live.currentProject;
      const livePrompt = live.prompt;
      const liveSessionId = live.sessionId;
      const livePreset = live.preset;
      const liveDesignSystem = live.designSystem;
      const liveBrief = live.brief;
      const liveQaReport = live.qaReport ?? null;
      const liveSitePlan = live.sitePlan ?? null;
      const liveLockedSections = live.lockedSections;
      const liveDirtyPages = live.dirtyPages;
      const livePendingMessages = live.pendingMessages;

      const homePage = livePages.find((page) => page.is_home) ?? livePages[0];
      const isHomeActive =
        !livePages.length || !liveActiveSlug || liveActiveSlug === homePage?.slug;
      const activePage = liveActiveSlug
        ? livePages.find((page) => page.slug === liveActiveSlug)
        : undefined;
      const expectedProjectCode = isHomeActive
        ? liveCode
        : homePage?.html || liveProject?.current_code || liveCode;
      const effectiveDesignSystem = liveDesignSystem ?? liveProject?.design_system ?? null;
      const effectiveBrief = liveBrief ?? liveProject?.brief ?? null;

      const pageUpdates = new Map<string, string>();
      for (const slug of liveDirtyPages) {
        const page = livePages.find((item) => item.slug === slug);
        if (page) pageUpdates.set(slug, page.html);
      }
      if (activePage && activePage.html !== liveCode) {
        pageUpdates.set(activePage.slug, liveCode);
      }

      if (
        liveProject &&
        liveProject.current_code === expectedProjectCode &&
        (liveProject.preset ?? null) === livePreset &&
        sameJson(liveProject.design_system, effectiveDesignSystem) &&
        sameJson(liveProject.brief, effectiveBrief) &&
        sameJson(liveProject.qa_report, liveQaReport) &&
        sameJson(liveProject.site_plan, liveSitePlan) &&
        sameJson(liveProject.locked_sections ?? [], liveLockedSections) &&
        pageUpdates.size === 0
      )
        return;

      inFlightRef.current = true;
      setStatus('saving');
      try {
        if (!liveProject) {
          const createPayload: Parameters<typeof createProject>[0] = {
            name: livePrompt.trim().slice(0, 40) || 'Untitled',
            prompt: livePrompt,
            current_code: expectedProjectCode,
            session_id: liveSessionId,
            preset: livePreset,
          };
          if (effectiveDesignSystem) createPayload.design_system = effectiveDesignSystem;
          if (effectiveBrief) createPayload.brief = effectiveBrief;
          if (liveQaReport) createPayload.qa_report = liveQaReport;
          if (liveSitePlan) createPayload.site_plan = liveSitePlan;
          if (liveLockedSections.length) createPayload.locked_sections = liveLockedSections;
          const created = await createProject(createPayload);
          setCurrentProject(created);
          addProject(created);
          if (livePendingMessages.length && typeof createMessage === 'function') {
            for (const message of livePendingMessages) {
              await createMessage(created.id, message.role, message.content).catch(() => {});
            }
            clearPendingMessages();
          }
          if (livePages.length && typeof createPage === 'function') {
            const savedPages = [];
            const savedSlugs: string[] = [];
            for (const page of livePages) {
              const html =
                page.slug === liveActiveSlug || (isHomeActive && page.is_home)
                  ? liveCode
                  : page.html;
              const saved = await createPage(created.id, {
                slug: page.slug,
                title: page.title,
                html,
                order: page.order,
                is_home: page.is_home,
              }).catch(() => null);
              savedPages.push(saved ?? page);
              if (saved) savedSlugs.push(page.slug);
            }
            setPages(savedPages);
            if (savedSlugs.length) {
              useAppStore.getState().clearDirtyPages(savedSlugs);
            }
          }
        } else {
          const qaChanged = !sameJson(liveProject.qa_report, liveQaReport);
          const sitePlanChanged = !sameJson(liveProject.site_plan, liveSitePlan);
          const lockedChanged = !sameJson(liveProject.locked_sections ?? [], liveLockedSections);
          const updatePayload: Parameters<typeof updateProject>[1] = {
            current_code: expectedProjectCode,
            prompt: livePrompt,
            preset: livePreset,
          };
          if (effectiveDesignSystem) updatePayload.design_system = effectiveDesignSystem;
          if (effectiveBrief) updatePayload.brief = effectiveBrief;
          if (qaChanged) updatePayload.qa_report = liveQaReport;
          if (sitePlanChanged) updatePayload.site_plan = liveSitePlan;
          if (lockedChanged) updatePayload.locked_sections = liveLockedSections;
          const updated = await updateProject(liveProject.id, updatePayload);
          const afterProject = useAppStore.getState();
          if (afterProject.currentProject?.id === liveProject.id) {
            afterProject.setCurrentProject(updated);
            afterProject.setProjects(
              afterProject.projects.map((p) => (p.id === updated.id ? updated : p)),
            );
          }
          if (pageUpdates.size) {
            const savedPages = new Map<
              string,
              { id?: number; project_id?: number; updated_at?: string }
            >();
            for (const [slug, html] of pageUpdates) {
              const page = livePages.find((item) => item.slug === slug);
              if (!page) continue;
              if (page.id > 0 && typeof updatePage === 'function') {
                const saved = await updatePage(liveProject.id, page.id, { html });
                savedPages.set(slug, saved);
              } else if (typeof createPage === 'function') {
                let saved = await createPage(liveProject.id, {
                  slug: page.slug,
                  title: page.title,
                  html,
                  order: page.order,
                  is_home: page.is_home,
                }).catch(() => null);
                if (!saved && typeof getPages === 'function') {
                  const fresh = await getPages(liveProject.id).catch(() => []);
                  saved = fresh.find((item) => item.slug === slug) ?? null;
                }
                if (!saved) throw new Error(t('errors.updateProject'));
                savedPages.set(slug, saved);
              }
            }
            const afterPages = useAppStore.getState();
            if (afterPages.currentProject?.id === liveProject.id && savedPages.size) {
              const merged = afterPages.pages.map((page) => {
                const saved = savedPages.get(page.slug);
                if (!saved) return page;
                return {
                  ...page,
                  id: saved.id || page.id,
                  project_id: saved.project_id || page.project_id,
                  updated_at: saved.updated_at ?? page.updated_at,
                };
              });
              afterPages.setPages(merged);
              const cleanSlugs = Array.from(pageUpdates.entries())
                .filter(([slug, html]) => {
                  const current = useAppStore.getState().pages.find((item) => item.slug === slug);
                  return current?.html === html;
                })
                .map(([slug]) => slug);
              if (cleanSlugs.length) {
                useAppStore.getState().clearDirtyPages(cleanSlugs);
              }
            }
          }
        }
        setStatus('saved');
        scheduleStatusReset(SAVED_RESET_MS);
      } catch (err) {
        setStatus('error');
        const fallback = liveProject ? t('errors.updateProject') : t('errors.createProject');
        toast.error(err instanceof Error ? err.message : fallback);
        scheduleStatusReset(ERROR_RESET_MS);
      } finally {
        inFlightRef.current = false;
        if (pendingSaveRef.current) {
          pendingSaveRef.current = false;
          setRetryTick((tick) => tick + 1);
        }
      }
    }, DEBOUNCE_MS);

    return () => window.clearTimeout(timer);
  }, [
    currentCode,
    currentProject,
    prompt,
    sessionId,
    isGenerating,
    preset,
    projects,
    setCurrentProject,
    addProject,
    setProjects,
    pages,
    activePageSlug,
    dirtyPages,
    pendingMessages,
    clearPendingMessages,
    setPages,
    designSystem,
    brief,
    qaReport,
    sitePlan,
    lockedSections,
    retryTick,
    t,
  ]);

  useEffect(() => {
    return () => {
      if (statusResetTimerRef.current !== null) {
        window.clearTimeout(statusResetTimerRef.current);
      }
    };
  }, []);

  return { status };
}
