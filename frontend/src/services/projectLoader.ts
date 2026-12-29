import { useAppStore } from '../store/appStore';
import { getMessages, getPages } from './api';
import type { Project } from '../types';

/** Reset all project-scoped UI state when starting a new design. */
export function resetProjectState(): void {
  const store = useAppStore.getState();
  store.setCurrentProject(null);
  store.setCurrentCode('', { resetHistory: true });
  store.setPrompt('');
  store.setChatHistory([]);
  store.setPreset(null);
  store.setDesignSystem(null);
  store.setBrief(null);
  store.setBriefOpen(false);
  store.setQaReport(null);
  store.setSitePlan(null);
  store.setPages([]);
  store.setActivePageSlug(null);
  store.clearDirtyPages();
  store.setLockedSections([]);
  store.setGenerationPlan('');
  store.setGenerationSpec(null);
  store.setGenerationPage(null);
  store.setGenerationError(null);
  store.setReviewComments([]);
  store.setPendingReviewCommentIds([]);
  store.setReviewMode(false);
  store.setSelectedElement(null);
  store.setSelectMode(false);
  store.setEditMode(false);
  store.setCodeDirty(false);
  store.clearAttachments();
  store.clearPendingMessages();
}

/**
 * Load a project into the store: synchronous fields first (so the workspace
 * renders immediately), then chat messages and pages from the API.
 */
export async function loadProjectIntoStore(project: Project): Promise<void> {
  const store = useAppStore.getState();
  store.setCurrentProject(project);
  store.setCurrentCode(project.current_code ?? '', { resetHistory: true });
  store.setPrompt(project.prompt ?? '');
  store.setSessionId(project.session_id);
  store.setPreset(project.preset ?? null);
  store.setDesignSystem(project.design_system ?? null);
  store.setBrief(project.brief ?? null);
  store.setQaReport(project.qa_report ?? null);
  store.setSitePlan(project.site_plan ?? null);
  store.setChatHistory([]);
  store.setPages([]);
  store.setActivePageSlug(null);
  store.clearDirtyPages();
  store.setLockedSections(project.locked_sections ?? []);
  store.setGenerationPlan('');
  store.setGenerationSpec(null);
  store.setGenerationPage(null);
  store.setGenerationError(null);
  store.setReviewComments([]);
  store.setPendingReviewCommentIds([]);
  store.setReviewMode(false);
  store.setSelectedElement(null);
  store.setSelectMode(false);
  store.setEditMode(false);
  store.setCodeDirty(false);
  store.clearAttachments();
  store.clearPendingMessages();

  const [messages, pages] = await Promise.all([
    typeof getMessages === 'function'
      ? getMessages(project.id).catch(() => [])
      : Promise.resolve([]),
    typeof getPages === 'function' ? getPages(project.id).catch(() => []) : Promise.resolve([]),
  ]);
  const current = useAppStore.getState();
  if (current.currentProject?.id !== project.id) return;
  if (messages.length) {
    current.setChatHistory(
      messages.map((message) => ({
        role: message.role,
        content: message.content,
        id: message.id,
        created_at: message.created_at,
      })),
    );
  }
  if (pages.length) {
    current.setPages(pages);
    const home = pages.find((page) => page.is_home) ?? pages[0];
    current.setActivePageSlug(home.slug);
    if (home.html) current.setCurrentCode(home.html, { resetHistory: true });
  }
}
