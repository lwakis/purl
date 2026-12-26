import { useCallback, useRef, useState } from 'react';
import {
  PlusIcon,
  XMarkIcon,
  TrashIcon,
  DocumentTextIcon,
  DocumentDuplicateIcon,
  ClockIcon,
  MagnifyingGlassIcon,
  ChevronLeftIcon,
  ChevronRightIcon,
  ArrowDownTrayIcon,
  ArrowUpTrayIcon,
  StarIcon,
  TagIcon,
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';
import { useAppStore } from '../store/appStore';
import { useProjects } from '../hooks/useProjects';
import {
  duplicateProject,
  exportProjectZip,
  getProjectVersions,
  importProjectZip,
} from '../services/api';
import { loadProjectIntoStore, resetProjectState } from '../services/projectLoader';
import { useT } from '../i18n';
import type { Project, ProjectVersion } from '../types';

export default function ProjectSidebar() {
  const {
    sidebarOpen,
    setSidebarOpen,
    currentProject,
    setCurrentProject,
    commitCode,
    setPrompt,
    setChatHistory,
    setSessionId,
    setPreset,
    sessionId,
    addProject,
    setDesignSystem,
    setBrief,
    setQaReport,
    setSitePlan,
    setPages,
    setActivePageSlug,
  } = useAppStore();
  const {
    projects,
    loading,
    remove,
    update,
    search,
    setSearch,
    page,
    setPage,
    totalPages,
    fetchProjects,
  } = useProjects();
  const { t } = useT();
  const [versionsOpen, setVersionsOpen] = useState<number | null>(null);
  const [versions, setVersions] = useState<ProjectVersion[]>([]);
  const [versionsLoading, setVersionsLoading] = useState(false);
  const [tagEditId, setTagEditId] = useState<number | null>(null);
  const [tagDraft, setTagDraft] = useState('');

  const fileInputRef = useRef<HTMLInputElement>(null);
  const [importing, setImporting] = useState(false);

  const handleNewProject = useCallback(() => {
    resetProjectState();
    setSessionId('');
    setSidebarOpen(false);
  }, [setSessionId, setSidebarOpen]);

  const handleLoadProject = useCallback(
    (project: Project) => {
      void loadProjectIntoStore(project);
      setSidebarOpen(false);
    },
    [setSidebarOpen],
  );

  const handleExportProject = useCallback(
    async (e: React.MouseEvent, project: Project) => {
      e.stopPropagation();
      if (typeof exportProjectZip !== 'function') return;
      try {
        const blob = await exportProjectZip(project.id);
        const url = URL.createObjectURL(blob);
        const anchor = document.createElement('a');
        anchor.href = url;
        anchor.download = `${project.name || 'project'}.zip`;
        anchor.click();
        URL.revokeObjectURL(url);
        toast.success(t('sidebar.exported'));
      } catch (err) {
        toast.error(err instanceof Error ? err.message : t('sidebar.exportFailed'));
      }
    },
    [t],
  );

  const handleImportFile = useCallback(
    async (file: File | null) => {
      if (!file || importing) return;
      if (typeof importProjectZip !== 'function') return;
      setImporting(true);
      try {
        const project = await importProjectZip(file, sessionId || undefined);
        addProject(project);
        await loadProjectIntoStore(project);
        setSidebarOpen(false);
        toast.success(t('sidebar.imported'));
      } catch (err) {
        toast.error(err instanceof Error ? err.message : t('sidebar.importFailed'));
      } finally {
        setImporting(false);
        if (fileInputRef.current) fileInputRef.current.value = '';
      }
    },
    [importing, sessionId, addProject, setSidebarOpen, t],
  );

  const handleDelete = useCallback(
    (e: React.MouseEvent, id: number) => {
      e.stopPropagation();
      if (!window.confirm(t('sidebar.deleteConfirm'))) return;
      remove(id);
    },
    [remove, t],
  );

  // Duplicate, then refresh the list so the copy shows up. The user stays on
  // the project they had open — the new copy is not activated.
  const handleDuplicate = useCallback(
    async (e: React.MouseEvent, project: Project) => {
      e.stopPropagation();
      try {
        await duplicateProject(project.id, `${project.name}${t('sidebar.copySuffix')}`);
        await fetchProjects();
        toast.success(t('toasts.projectDuplicated'));
      } catch {
        toast.error(t('errors.duplicateProject'));
      }
    },
    [fetchProjects, t],
  );

  const handleToggleFavorite = useCallback(
    async (e: React.MouseEvent, project: Project) => {
      e.stopPropagation();
      const next = !project.favorite;
      const updated = await update(project.id, { favorite: next });
      if (updated && currentProject?.id === project.id) {
        setCurrentProject({ ...currentProject, favorite: next });
      }
    },
    [update, currentProject, setCurrentProject],
  );

  const startTagEdit = useCallback((e: React.MouseEvent, project: Project) => {
    e.stopPropagation();
    setTagEditId(project.id);
    setTagDraft((project.tags ?? []).join(', '));
  }, []);

  const saveTags = useCallback(
    async (project: Project) => {
      const tags = tagDraft
        .split(',')
        .map((item) => item.trim())
        .filter(Boolean)
        .slice(0, 10);
      const updated = await update(project.id, { tags });
      if (updated && currentProject?.id === project.id) {
        setCurrentProject({ ...currentProject, tags });
      }
      setTagEditId(null);
      setTagDraft('');
    },
    [tagDraft, update, currentProject, setCurrentProject],
  );

  const toggleVersions = useCallback(
    async (e: React.MouseEvent, projectId: number) => {
      e.stopPropagation();
      if (versionsOpen === projectId) {
        setVersionsOpen(null);
        return;
      }
      setVersionsOpen(projectId);
      setVersionsLoading(true);
      try {
        const data = await getProjectVersions(projectId);
        setVersions(data);
      } catch {
        setVersions([]);
      } finally {
        setVersionsLoading(false);
      }
    },
    [versionsOpen],
  );

  const handleLoadVersion = useCallback(
    (project: Project, version: ProjectVersion) => {
      setCurrentProject(project);
      commitCode(version.code ?? '');
      setPrompt(project.prompt ?? '');
      setSessionId(project.session_id);
      setPreset(project.preset ?? null);
      setChatHistory([]);
      setDesignSystem(project.design_system ?? null);
      setBrief(project.brief ?? null);
      setQaReport(project.qa_report ?? null);
      setSitePlan(project.site_plan ?? null);
      setPages([]);
      setActivePageSlug(null);
      setSidebarOpen(false);
    },
    [
      setCurrentProject,
      commitCode,
      setPrompt,
      setSessionId,
      setPreset,
      setChatHistory,
      setDesignSystem,
      setQaReport,
      setSitePlan,
      setPages,
      setActivePageSlug,
      setSidebarOpen,
    ],
  );

  const isEmpty = !loading && projects.length === 0;
  const noSearchResults = !loading && projects.length === 0 && search.trim() !== '';

  return (
    <>
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-surface-950/60 z-30 lg:hidden animate-fade-in"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <div
        className={`fixed top-0 left-0 h-full z-40 bg-surface-900 border-r border-line transition-all duration-300 ease-out overflow-hidden flex-shrink-0 shadow-overlay lg:shadow-none ${
          sidebarOpen ? 'translate-x-0 w-72' : '-translate-x-full w-72'
        } lg:translate-x-0 lg:static lg:z-auto ${
          sidebarOpen ? 'lg:w-72 lg:opacity-100 lg:border-r' : 'lg:w-0 lg:opacity-0 lg:border-r-0'
        }`}
      >
        <div className="flex flex-col h-full">
          <div className="flex items-center justify-between px-4 py-3 border-b border-line">
            <h2 className="exposure-label text-surface-500">{t('sidebar.title')}</h2>
            <div className="flex items-center gap-1.5">
              <button
                onClick={handleNewProject}
                className={`inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-medium transition-colors focus-ring ${
                  isEmpty
                    ? 'bg-primary-600 text-white shadow-cta hover:bg-primary-700 active:bg-primary-700'
                    : 'border border-line text-surface-200 hover:border-line-strong hover:text-surface-100 hover:bg-surface-800 active:bg-surface-700'
                }`}
                title={t('sidebar.newProject')}
                aria-label={t('sidebar.newProject')}
              >
                <PlusIcon className="w-3.5 h-3.5" />
                <span className="hidden sm:inline">{t('sidebar.newProject')}</span>
              </button>
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={importing}
                title={t('sidebar.importProject')}
                aria-label={t('sidebar.importProject')}
                className="p-2 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-800 active:bg-surface-700 transition-colors focus-ring disabled:opacity-40"
              >
                <ArrowUpTrayIcon className="w-4 h-4" />
              </button>
              <input
                ref={fileInputRef}
                type="file"
                accept=".zip,application/zip"
                className="hidden"
                onChange={(event) => void handleImportFile(event.target.files?.[0] ?? null)}
              />
              <button
                onClick={() => setSidebarOpen(false)}
                className="p-2 rounded-md text-surface-400 hover:text-surface-100 hover:bg-surface-800 active:bg-surface-700 transition-colors focus-ring lg:hidden"
                aria-label={t('sidebar.closeAria')}
              >
                <XMarkIcon className="w-4 h-4" />
              </button>
            </div>
          </div>

          <div className="px-3 pt-3">
            <div className="relative">
              <MagnifyingGlassIcon className="w-3.5 h-3.5 text-surface-500 absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder={t('sidebar.searchPlaceholder')}
                aria-label={t('sidebar.searchAria')}
                className="w-full pl-8 pr-7 py-1.5 rounded-md bg-surface-800 border border-line text-sm text-surface-100 placeholder:text-surface-500 focus:border-primary-500 focus:outline-none"
              />
              {search && (
                <button
                  onClick={() => setSearch('')}
                  className="absolute right-1.5 top-1/2 -translate-y-1/2 p-1 rounded text-surface-500 hover:text-surface-100 focus-ring"
                  aria-label={t('sidebar.clearSearch')}
                >
                  <XMarkIcon className="w-3 h-3" />
                </button>
              )}
            </div>
          </div>

          <div
            role="region"
            className="flex-1 overflow-y-auto p-3 space-y-1.5"
            tabIndex={0}
            aria-label={t('sidebar.title')}
          >
            {loading ? (
              <div className="space-y-2">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="skeleton h-14" />
                ))}
              </div>
            ) : noSearchResults ? (
              <div className="flex flex-col items-center justify-center h-40 text-center border border-dashed border-line-subtle rounded-md px-4">
                <DocumentTextIcon className="w-8 h-8 text-surface-700 mb-2" />
                <p className="text-surface-400 text-xs">{t('sidebar.noResultsTitle')}</p>
                <p className="text-surface-400 text-xs mt-1">{t('sidebar.noResultsSubtitle')}</p>
              </div>
            ) : isEmpty ? (
              <div className="flex flex-col items-center justify-center h-40 text-center border border-dashed border-line-subtle rounded-md px-4">
                <DocumentTextIcon className="w-8 h-8 text-surface-700 mb-2" />
                <p className="text-surface-400 text-xs">{t('sidebar.emptyTitle')}</p>
                <p className="text-surface-400 text-xs mt-1">{t('sidebar.emptySubtitle')}</p>
              </div>
            ) : (
              projects.map((project) => (
                <div
                  key={project.id}
                  className={`rounded-md transition-colors group shadow-segment-inset ${
                    currentProject?.id === project.id
                      ? 'bg-primary-600/10 border border-primary-500/70'
                      : 'bg-surface-800 border border-line hover:border-line-strong'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2 p-3">
                    <button
                      onClick={() => handleLoadProject(project)}
                      className="min-w-0 flex-1 text-left focus-ring"
                    >
                      <p className="text-sm font-medium text-surface-100 truncate">
                        {project.name}
                      </p>
                      <p className="text-xs text-surface-400 mt-0.5 truncate">{project.prompt}</p>
                      <p className="exposure-label text-surface-500 mt-1">
                        {new Date(project.updated_at || project.created_at).toLocaleDateString()}
                      </p>
                    </button>
                    <div className="flex items-center gap-1 flex-shrink-0">
                      <button
                        onClick={(e) => void handleToggleFavorite(e, project)}
                        className={`p-1.5 rounded-md border transition-colors focus-ring ${
                          project.favorite
                            ? 'text-amber-400 bg-amber-500/10 border-amber-500/40'
                            : 'text-surface-400 border-line opacity-60 group-hover:opacity-100 group-focus-within:opacity-100 hover:text-surface-100 hover:bg-surface-900/50 hover:border-line-strong'
                        }`}
                        aria-label={
                          project.favorite ? t('sidebar.unfavorite') : t('sidebar.favorite')
                        }
                        aria-pressed={Boolean(project.favorite)}
                        title={project.favorite ? t('sidebar.unfavorite') : t('sidebar.favorite')}
                      >
                        <StarIcon
                          className="w-3.5 h-3.5"
                          fill={project.favorite ? 'currentColor' : 'none'}
                        />
                      </button>
                      <button
                        onClick={(e) => startTagEdit(e, project)}
                        className="p-1.5 rounded-md border border-line text-surface-400 opacity-60 group-hover:opacity-100 group-focus-within:opacity-100 hover:text-surface-100 hover:bg-surface-900/50 hover:border-line-strong transition-colors focus-ring"
                        aria-label={t('sidebar.editTags')}
                        title={t('sidebar.editTags')}
                      >
                        <TagIcon className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={(e) => toggleVersions(e, project.id)}
                        className={`p-1.5 rounded-md border transition-colors focus-ring ${
                          versionsOpen === project.id
                            ? 'text-primary-400 bg-primary-600/10 border-primary-500/40'
                            : 'text-surface-400 border-line opacity-60 group-hover:opacity-100 group-focus-within:opacity-100 hover:text-surface-100 hover:bg-surface-900/50 hover:border-line-strong'
                        }`}
                        aria-label={t('sidebar.versionsAria')}
                        aria-expanded={versionsOpen === project.id}
                      >
                        <ClockIcon className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={(e) => handleDuplicate(e, project)}
                        className="p-1.5 rounded-md border border-line text-surface-400 opacity-60 group-hover:opacity-100 group-focus-within:opacity-100 hover:text-surface-100 hover:bg-surface-900/50 hover:border-line-strong transition-colors focus-ring"
                        aria-label={t('sidebar.duplicate')}
                        title={t('sidebar.duplicate')}
                      >
                        <DocumentDuplicateIcon className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={(e) => void handleExportProject(e, project)}
                        className="p-1.5 rounded-md border border-line text-surface-400 opacity-60 group-hover:opacity-100 group-focus-within:opacity-100 hover:text-surface-100 hover:bg-surface-900/50 hover:border-line-strong transition-colors focus-ring"
                        aria-label={t('sidebar.exportProject')}
                        title={t('sidebar.exportProject')}
                      >
                        <ArrowDownTrayIcon className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={(e) => handleDelete(e, project.id)}
                        className="p-1.5 rounded-md border border-line text-surface-400 opacity-60 group-hover:opacity-100 group-focus-within:opacity-100 hover:text-status-error hover:bg-status-error/10 hover:border-line-strong transition-colors focus-ring"
                        aria-label={t('sidebar.deleteAria')}
                      >
                        <TrashIcon className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>

                  {tagEditId === project.id ? (
                    <div className="mx-3 mb-3 flex items-center gap-1.5">
                      <input
                        autoFocus
                        type="text"
                        value={tagDraft}
                        onChange={(event) => setTagDraft(event.target.value)}
                        onKeyDown={(event) => {
                          if (event.key === 'Enter') void saveTags(project);
                          if (event.key === 'Escape') {
                            setTagEditId(null);
                            setTagDraft('');
                          }
                        }}
                        placeholder={t('sidebar.tagsPlaceholder')}
                        aria-label={t('sidebar.tagsPlaceholder')}
                        className="min-w-0 flex-1 px-2 py-1 rounded-md bg-surface-900 border border-line text-xs text-surface-100 placeholder:text-surface-500 focus:border-primary-500 focus:outline-none"
                      />
                      <button
                        type="button"
                        onClick={() => void saveTags(project)}
                        className="px-2 py-1 rounded-md bg-primary-600 text-white text-xs font-medium hover:bg-primary-700 focus-ring"
                      >
                        {t('sidebar.tagsSave')}
                      </button>
                    </div>
                  ) : (
                    project.tags &&
                    project.tags.length > 0 && (
                      <div className="mx-3 mb-2 flex flex-wrap gap-1">
                        {project.tags.map((tag) => (
                          <span
                            key={tag}
                            className="px-1.5 py-0.5 rounded bg-surface-900 border border-line text-[10px] text-surface-400"
                          >
                            {tag}
                          </span>
                        ))}
                      </div>
                    )
                  )}

                  {versionsOpen === project.id && (
                    <div className="mx-3 mb-3 p-2 space-y-0.5 rounded-md bg-surface-900/50 border border-line-subtle animate-fade-in">
                      {versionsLoading ? (
                        <div className="skeleton h-7" />
                      ) : versions.length === 0 ? (
                        <p className="exposure-label text-surface-500 px-1 py-1">
                          {t('sidebar.noVersions')}
                        </p>
                      ) : (
                        versions.map((version) => (
                          <button
                            key={version.id}
                            onClick={() => handleLoadVersion(project, version)}
                            className="w-full text-left px-2 py-1.5 rounded-sm text-xs text-surface-400 hover:text-surface-100 hover:bg-surface-800 transition-colors focus-ring"
                          >
                            <span className="font-mono text-surface-300">
                              {t('sidebar.version', { num: version.version_num })}
                            </span>
                            <span className="exposure-label text-surface-500 ml-2">
                              {new Date(version.created_at).toLocaleDateString()}
                            </span>
                          </button>
                        ))
                      )}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>

          {totalPages > 1 && (
            <div className="flex items-center justify-between px-3 py-2 border-t border-line">
              <button
                onClick={() => setPage(page - 1)}
                disabled={page <= 1}
                className="p-1.5 rounded-md border border-line text-surface-400 hover:text-surface-100 hover:bg-surface-800 disabled:opacity-40 disabled:pointer-events-none transition-colors focus-ring"
                aria-label={t('sidebar.prevPage')}
              >
                <ChevronLeftIcon className="w-4 h-4" />
              </button>
              <span className="exposure-label text-surface-500">
                {t('sidebar.pageInfo', { page, total: totalPages })}
              </span>
              <button
                onClick={() => setPage(page + 1)}
                disabled={page >= totalPages}
                className="p-1.5 rounded-md border border-line text-surface-400 hover:text-surface-100 hover:bg-surface-800 disabled:opacity-40 disabled:pointer-events-none transition-colors focus-ring"
                aria-label={t('sidebar.nextPage')}
              >
                <ChevronRightIcon className="w-4 h-4" />
              </button>
            </div>
          )}
        </div>
      </div>
    </>
  );
}
