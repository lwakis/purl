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
    pendingMessages,
    clearPendingMessages,
    setPages,
    designSystem,
    brief,
    qaReport,
    sitePlan,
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
      const homePage = pages.find((page) => page.is_home) ?? pages[0];
      const isHomeActive = !pages.length || !activePageSlug || activePageSlug === homePage?.slug;
      const activePage = activePageSlug
        ? pages.find((page) => page.slug === activePageSlug)
        : undefined;
      const pageDirty = Boolean(activePage && activePage.html !== currentCode);
      const expectedProjectCode = isHomeActive
        ? currentCode
        : homePage?.html || currentProject?.current_code || currentCode;
      const effectiveDesignSystem = designSystem ?? currentProject?.design_system ?? null;
      const effectiveBrief = brief ?? currentProject?.brief ?? null;
      const effectiveQaReport = qaReport ?? currentProject?.qa_report ?? null;
      const effectiveSitePlan = sitePlan ?? currentProject?.site_plan ?? null;
      if (
        currentProject &&
        currentProject.current_code === expectedProjectCode &&
        (currentProject.preset ?? null) === preset &&
        sameJson(currentProject.design_system, effectiveDesignSystem) &&
        sameJson(currentProject.brief, effectiveBrief) &&
        sameJson(currentProject.qa_report, effectiveQaReport) &&
        sameJson(currentProject.site_plan, effectiveSitePlan) &&
        !pageDirty
      )
        return;

      inFlightRef.current = true;
      setStatus('saving');
      try {
        if (!currentProject) {
          const createPayload: Parameters<typeof createProject>[0] = {
            name: prompt.trim().slice(0, 40) || 'Untitled',
            prompt,
            current_code: expectedProjectCode,
            session_id: sessionId,
            preset,
          };
          if (effectiveDesignSystem) createPayload.design_system = effectiveDesignSystem;
          if (effectiveBrief) createPayload.brief = effectiveBrief;
          if (effectiveQaReport) createPayload.qa_report = effectiveQaReport;
          if (effectiveSitePlan) createPayload.site_plan = effectiveSitePlan;
          const created = await createProject(createPayload);
          setCurrentProject(created);
          addProject(created);
          if (pendingMessages.length && typeof createMessage === 'function') {
            for (const message of pendingMessages) {
              await createMessage(created.id, message.role, message.content).catch(() => {});
            }
            clearPendingMessages();
          }
          if (pages.length && typeof createPage === 'function') {
            const savedPages = [];
            for (const page of pages) {
              const html = page.slug === activePageSlug ? currentCode : page.html;
              const saved = await createPage(created.id, {
                slug: page.slug,
                title: page.title,
                html,
                order: page.order,
                is_home: page.is_home,
              }).catch(() => null);
              savedPages.push(saved ?? page);
            }
            setPages(savedPages);
          }
        } else {
          const updatePayload: Parameters<typeof updateProject>[1] = {
            current_code: expectedProjectCode,
            prompt,
            preset,
          };
          if (effectiveDesignSystem) updatePayload.design_system = effectiveDesignSystem;
          if (effectiveBrief) updatePayload.brief = effectiveBrief;
          if (effectiveQaReport) updatePayload.qa_report = effectiveQaReport;
          if (effectiveSitePlan) updatePayload.site_plan = effectiveSitePlan;
          const updated = await updateProject(currentProject.id, updatePayload);
          setCurrentProject(updated);
          setProjects(projects.map((p) => (p.id === updated.id ? updated : p)));
          if (activePageSlug && pages.length) {
            const page = pages.find((item) => item.slug === activePageSlug);
            if (page && page.html !== currentCode) {
              if (page.id > 0 && typeof updatePage === 'function') {
                await updatePage(currentProject.id, page.id, { html: currentCode }).catch(() => {});
                setPages(
                  pages.map((item) =>
                    item.slug === page.slug ? { ...item, html: currentCode } : item,
                  ),
                );
              } else if (typeof createPage === 'function') {
                const saved = await createPage(currentProject.id, {
                  slug: page.slug,
                  title: page.title,
                  html: currentCode,
                  order: page.order,
                  is_home: page.is_home,
                }).catch(() => null);
                if (saved) {
                  setPages(pages.map((item) => (item.slug === page.slug ? saved : item)));
                } else if (typeof getPages === 'function') {
                  const fresh = await getPages(currentProject.id).catch(() => []);
                  if (fresh.length) setPages(fresh);
                }
              }
            }
          }
        }
        setStatus('saved');
        scheduleStatusReset(SAVED_RESET_MS);
      } catch (err) {
        setStatus('error');
        const fallback = currentProject ? t('errors.updateProject') : t('errors.createProject');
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
    pendingMessages,
    clearPendingMessages,
    setPages,
    designSystem,
    brief,
    qaReport,
    sitePlan,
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
