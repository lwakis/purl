import { useEffect, useRef } from 'react';
import { useAppStore } from '../store/appStore';
import { getProject, getProjectVersions } from '../services/api';
import { loadProjectIntoStore } from '../services/projectLoader';

function readParams(): URLSearchParams {
  try {
    return new URLSearchParams(window.location.search);
  } catch {
    return new URLSearchParams();
  }
}

/**
 * Deep links: `?project=<id>&page=<slug>&version=<id>`.
 *
 * On mount the URL is parsed and the project/page/version is loaded; while the
 * user works the URL is kept in sync with the active project and page via
 * history.replaceState (no router dependency, no full reloads).
 */
export function useDeepLinks(): void {
  const currentProject = useAppStore((s) => s.currentProject);
  const activePageSlug = useAppStore((s) => s.activePageSlug);
  const sessionId = useAppStore((s) => s.sessionId);
  const restoredRef = useRef(false);

  useEffect(() => {
    if (restoredRef.current) return;
    restoredRef.current = true;
    const params = readParams();
    const projectParam = params.get('project');
    if (!projectParam) return;
    const projectId = Number(projectParam);
    if (!Number.isFinite(projectId)) return;
    const versionParam = params.get('version');
    const pageParam = params.get('page');

    const restore = async () => {
      try {
        if (typeof getProject !== 'function') return;
        const project = await getProject(projectId);
        await loadProjectIntoStore(project);
        if (versionParam && typeof getProjectVersions === 'function') {
          const versions = await getProjectVersions(projectId).catch(() => []);
          const version = versions.find((item) => String(item.id) === versionParam);
          if (version?.code) {
            const store = useAppStore.getState();
            store.commitCode(version.code);
          }
        }
        if (pageParam) {
          const store = useAppStore.getState();
          const page = store.pages.find((item) => item.slug === pageParam);
          if (page) {
            store.setActivePageSlug(page.slug);
            store.setCurrentCode(page.html, { resetHistory: true });
          }
        }
      } catch {
        // Stale or foreign link: leave the landing screen untouched.
      }
    };
    void restore();
  }, []);

  useEffect(() => {
    if (!sessionId) return;
    try {
      const url = new URL(window.location.href);
      if (currentProject) {
        url.searchParams.set('project', String(currentProject.id));
        if (activePageSlug) url.searchParams.set('page', activePageSlug);
        else url.searchParams.delete('page');
        url.searchParams.delete('version');
      } else {
        url.searchParams.delete('project');
        url.searchParams.delete('page');
        url.searchParams.delete('version');
      }
      const next = `${url.pathname}${url.search}${url.hash}`;
      const current = `${window.location.pathname}${window.location.search}${window.location.hash}`;
      if (next !== current) window.history.replaceState(null, '', next);
    } catch {
      // history API unavailable (tests/older browsers) — ignore.
    }
  }, [currentProject, activePageSlug, sessionId]);
}
