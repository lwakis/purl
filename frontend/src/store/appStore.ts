import { create } from 'zustand';
import { createJSONStorage, persist } from 'zustand/middleware';
import type { StateStorage } from 'zustand/middleware';
import type {
  ChatMessage,
  Project,
  ProjectPage,
  PreviewSize,
  WorkspaceView,
  Locale,
  Attachment,
  SelectedElement,
  TokenUsage,
  DesignSystem,
  QaReport,
  PageSpec,
  SitePlan,
  CustomPreset,
  ThemeId,
  ReviewComment,
  ProjectBrief,
} from '../types';

interface AppState {
  projects: Project[];
  currentProject: Project | null;
  currentCode: string;
  sessionId: string;
  chatHistory: ChatMessage[];
  isGenerating: boolean;
  generationStatus: string;
  generationError: string | null;
  prompt: string;
  sidebarOpen: boolean;
  previewSize: PreviewSize;
  workspaceView: WorkspaceView;
  previewRefreshKey: number;
  locale: Locale;
  theme: ThemeId;
  selectedModel: string | null;
  preset: string | null;
  planOn: boolean;
  selectMode: boolean;
  selectedElement: SelectedElement | null;
  attachments: Attachment[];
  tokenUsage: TokenUsage | null;
  projectSearch: string;
  projectPage: number;
  projectTotal: number;
  generationPlan: string;
  generationSpec: PageSpec | null;
  generationPage: { slug: string; title: string; index: number; total: number } | null;
  designSystem: DesignSystem | null;
  brief: ProjectBrief | null;
  briefOpen: boolean;
  qaReport: QaReport | null;
  sitePlan: SitePlan | null;
  pages: ProjectPage[];
  activePageSlug: string | null;
  dirtyPages: string[];
  lockedSections: string[];
  templatesOpen: boolean;
  shareOpen: boolean;
  designSystemOpen: boolean;
  qaPanelOpen: boolean;
  pluginsOpen: boolean;
  variantsOpen: boolean;
  assetsOpen: boolean;
  contentOpen: boolean;
  reviewMode: boolean;
  reviewComments: ReviewComment[];
  pendingReviewCommentIds: number[];
  editMode: boolean;
  codeDirty: boolean;
  codeHistory: string[];
  codeHistoryIndex: number;
  customPresets: CustomPreset[];
  pendingMessages: ChatMessage[];

  setPrompt: (prompt: string) => void;
  setCurrentCode: (code: string, options?: { history?: boolean; resetHistory?: boolean }) => void;
  commitCode: (code: string) => void;
  undoCode: () => void;
  redoCode: () => void;
  setChatHistory: (history: ChatMessage[]) => void;
  addChatMessage: (message: ChatMessage) => void;
  setGenerating: (isGenerating: boolean) => void;
  setGenerationStatus: (status: string) => void;
  setGenerationError: (error: string | null) => void;
  setSessionId: (id: string) => void;
  setCurrentProject: (project: Project | null) => void;
  addProject: (project: Project) => void;
  setProjects: (projects: Project[]) => void;
  setSidebarOpen: (open: boolean) => void;
  setPreviewSize: (size: PreviewSize) => void;
  setWorkspaceView: (view: WorkspaceView) => void;
  bumpPreviewRefresh: () => void;
  setLocale: (locale: Locale) => void;
  setTheme: (theme: ThemeId) => void;
  setSelectedModel: (model: string | null) => void;
  setPreset: (preset: string | null) => void;
  setPlanOn: (on: boolean) => void;
  setSelectMode: (on: boolean) => void;
  setSelectedElement: (element: SelectedElement | null) => void;
  clearSelectedElement: () => void;
  addAttachment: (attachment: Attachment) => void;
  removeAttachment: (id: string) => void;
  clearAttachments: () => void;
  setTokenUsage: (usage: TokenUsage | null) => void;
  setProjectSearch: (search: string) => void;
  setProjectPage: (page: number) => void;
  setProjectTotal: (total: number) => void;
  setGenerationPlan: (plan: string) => void;
  appendGenerationPlan: (chunk: string) => void;
  setGenerationSpec: (spec: PageSpec | null) => void;
  setGenerationPage: (
    page: { slug: string; title: string; index: number; total: number } | null,
  ) => void;
  setDesignSystem: (designSystem: DesignSystem | null) => void;
  setBrief: (brief: ProjectBrief | null) => void;
  setBriefOpen: (open: boolean) => void;
  setQaReport: (report: QaReport | null) => void;
  setSitePlan: (plan: SitePlan | null) => void;
  setPages: (pages: ProjectPage[]) => void;
  upsertPage: (page: ProjectPage) => void;
  setActivePageSlug: (slug: string | null) => void;
  clearDirtyPages: (slugs?: string[]) => void;
  setLockedSections: (sections: string[]) => void;
  setTemplatesOpen: (open: boolean) => void;
  setShareOpen: (open: boolean) => void;
  setDesignSystemOpen: (open: boolean) => void;
  setQaPanelOpen: (open: boolean) => void;
  setPluginsOpen: (open: boolean) => void;
  setVariantsOpen: (open: boolean) => void;
  setAssetsOpen: (open: boolean) => void;
  setContentOpen: (open: boolean) => void;
  setReviewMode: (on: boolean) => void;
  setReviewComments: (comments: ReviewComment[]) => void;
  setPendingReviewCommentIds: (ids: number[]) => void;
  setEditMode: (on: boolean) => void;
  setCodeDirty: (dirty: boolean) => void;
  setCustomPresets: (presets: CustomPreset[]) => void;
  setPendingMessages: (messages: ChatMessage[]) => void;
  addPendingMessage: (message: ChatMessage) => void;
  clearPendingMessages: () => void;
  reset: () => void;
}

// The slice of state that survives reloads.
interface PersistedUIState {
  locale: Locale;
  theme: ThemeId;
}

const initialState = {
  projects: [],
  currentProject: null,
  currentCode: '',
  sessionId: '',
  chatHistory: [] as ChatMessage[],
  isGenerating: false,
  generationStatus: '',
  generationError: null,
  prompt: '',
  sidebarOpen: false,
  previewSize: 'desktop' as PreviewSize,
  workspaceView: 'preview' as WorkspaceView,
  previewRefreshKey: 0,
  locale: 'ru' as Locale,
  theme: 'darkroom' as ThemeId,
  selectedModel: null,
  preset: null as string | null,
  planOn: false,
  selectMode: false,
  selectedElement: null,
  attachments: [] as Attachment[],
  tokenUsage: null,
  projectSearch: '',
  projectPage: 1,
  projectTotal: 0,
  generationPlan: '',
  generationSpec: null as PageSpec | null,
  generationPage: null as { slug: string; title: string; index: number; total: number } | null,
  designSystem: null as DesignSystem | null,
  brief: null as ProjectBrief | null,
  briefOpen: false,
  qaReport: null as QaReport | null,
  sitePlan: null as SitePlan | null,
  pages: [] as ProjectPage[],
  activePageSlug: null as string | null,
  dirtyPages: [] as string[],
  lockedSections: [] as string[],
  templatesOpen: false,
  shareOpen: false,
  designSystemOpen: false,
  qaPanelOpen: false,
  pluginsOpen: false,
  variantsOpen: false,
  assetsOpen: false,
  contentOpen: false,
  reviewMode: false,
  reviewComments: [] as ReviewComment[],
  pendingReviewCommentIds: [] as number[],
  editMode: false,
  codeDirty: false,
  codeHistory: [] as string[],
  codeHistoryIndex: -1,
  customPresets: [] as CustomPreset[],
  pendingMessages: [] as ChatMessage[],
};

// Resolve localStorage lazily on every call. In the test environment the
// store module is imported before the setup file swaps in jsdom's real
// localStorage, so an eager `createJSONStorage(() => localStorage)` would
// capture Node's undefined accessor and crash every `set()`.
// Persistence is best-effort: if storage is unavailable, silently skip.
const lazyStorage: StateStorage = {
  getItem: (name) => {
    try {
      return globalThis.localStorage?.getItem(name) ?? null;
    } catch {
      return null;
    }
  },
  setItem: (name, value) => {
    try {
      globalThis.localStorage?.setItem(name, value);
    } catch {
      // storage unavailable — ignore
    }
  },
  removeItem: (name) => {
    try {
      globalThis.localStorage?.removeItem(name);
    } catch {
      // storage unavailable — ignore
    }
  },
};

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      ...initialState,

      setPrompt: (prompt) => set({ prompt }),
      setCurrentCode: (currentCode, options) =>
        set((state) => {
          const activePage = state.activePageSlug
            ? state.pages.find((page) => page.slug === state.activePageSlug)
            : undefined;
          const dirtyPages =
            activePage &&
            activePage.html !== currentCode &&
            !state.dirtyPages.includes(activePage.slug)
              ? [...state.dirtyPages, activePage.slug]
              : state.dirtyPages;
          if (options?.resetHistory) {
            return { currentCode, codeHistory: [currentCode], codeHistoryIndex: 0, dirtyPages };
          }
          if (options?.history) {
            const history = state.codeHistory.slice(0, state.codeHistoryIndex + 1);
            if (history[history.length - 1] !== currentCode) history.push(currentCode);
            return {
              currentCode,
              codeHistory: history,
              codeHistoryIndex: history.length - 1,
              dirtyPages,
            };
          }
          return { currentCode, dirtyPages };
        }),
      commitCode: (code) =>
        set((state) => {
          const activePage = state.activePageSlug
            ? state.pages.find((page) => page.slug === state.activePageSlug)
            : undefined;
          const dirtyPages =
            activePage && activePage.html !== code && !state.dirtyPages.includes(activePage.slug)
              ? [...state.dirtyPages, activePage.slug]
              : state.dirtyPages;
          if (code === state.currentCode && state.codeHistory[state.codeHistoryIndex] === code) {
            return dirtyPages === state.dirtyPages ? state : { dirtyPages };
          }
          const history = state.codeHistory.slice(0, state.codeHistoryIndex + 1);
          if (history.length === 1 && history[0] === '' && code !== '') {
            history[0] = code;
          } else if (history[history.length - 1] !== code) {
            history.push(code);
          }
          const pages = state.activePageSlug
            ? state.pages.map((page) =>
                page.slug === state.activePageSlug ? { ...page, html: code } : page,
              )
            : state.pages;
          return {
            currentCode: code,
            codeHistory: history,
            codeHistoryIndex: history.length - 1,
            pages,
            dirtyPages,
          };
        }),
      undoCode: () =>
        set((state) => {
          if (state.codeHistoryIndex <= 0) return state;
          const index = state.codeHistoryIndex - 1;
          const code = state.codeHistory[index];
          const activePage = state.activePageSlug
            ? state.pages.find((page) => page.slug === state.activePageSlug)
            : undefined;
          const pages = state.activePageSlug
            ? state.pages.map((page) =>
                page.slug === state.activePageSlug ? { ...page, html: code } : page,
              )
            : state.pages;
          const dirtyPages =
            activePage && activePage.html !== code && !state.dirtyPages.includes(activePage.slug)
              ? [...state.dirtyPages, activePage.slug]
              : state.dirtyPages;
          return { currentCode: code, codeHistoryIndex: index, pages, dirtyPages, codeDirty: true };
        }),
      redoCode: () =>
        set((state) => {
          if (state.codeHistoryIndex >= state.codeHistory.length - 1) return state;
          const index = state.codeHistoryIndex + 1;
          const code = state.codeHistory[index];
          const activePage = state.activePageSlug
            ? state.pages.find((page) => page.slug === state.activePageSlug)
            : undefined;
          const pages = state.activePageSlug
            ? state.pages.map((page) =>
                page.slug === state.activePageSlug ? { ...page, html: code } : page,
              )
            : state.pages;
          const dirtyPages =
            activePage && activePage.html !== code && !state.dirtyPages.includes(activePage.slug)
              ? [...state.dirtyPages, activePage.slug]
              : state.dirtyPages;
          return { currentCode: code, codeHistoryIndex: index, pages, dirtyPages, codeDirty: true };
        }),
      setChatHistory: (chatHistory) => set({ chatHistory }),
      addChatMessage: (message) =>
        set((state) => ({ chatHistory: [...state.chatHistory, message] })),
      setGenerating: (isGenerating) => set({ isGenerating }),
      setGenerationStatus: (generationStatus) => set({ generationStatus }),
      setGenerationError: (generationError) => set({ generationError }),
      setSessionId: (sessionId) => set({ sessionId }),
      setCurrentProject: (currentProject) => set({ currentProject }),
      addProject: (project) => set((state) => ({ projects: [project, ...state.projects] })),
      setProjects: (projects) => set({ projects }),
      setSidebarOpen: (sidebarOpen) => set({ sidebarOpen }),
      setPreviewSize: (previewSize) => set({ previewSize }),
      setWorkspaceView: (workspaceView) => set({ workspaceView }),
      bumpPreviewRefresh: () =>
        set((state) => ({ previewRefreshKey: state.previewRefreshKey + 1 })),
      setLocale: (locale) => set({ locale }),
      setTheme: (theme) => set({ theme }),
      setSelectedModel: (selectedModel) => set({ selectedModel }),
      setPreset: (preset) => set({ preset }),
      setPlanOn: (planOn) => set({ planOn }),
      setSelectMode: (selectMode) => set({ selectMode }),
      setSelectedElement: (selectedElement) => set({ selectedElement }),
      clearSelectedElement: () => set({ selectedElement: null }),
      addAttachment: (attachment) =>
        set((state) => {
          if (state.attachments.some((a) => a.name === attachment.name)) return state;
          if (state.attachments.length >= 8) return state;
          return { attachments: [...state.attachments, attachment] };
        }),
      removeAttachment: (id) =>
        set((state) => ({ attachments: state.attachments.filter((a) => a.id !== id) })),
      clearAttachments: () => set({ attachments: [] }),
      setTokenUsage: (tokenUsage) => set({ tokenUsage }),
      setProjectSearch: (projectSearch) => set({ projectSearch }),
      setProjectPage: (projectPage) => set({ projectPage }),
      setProjectTotal: (projectTotal) => set({ projectTotal }),
      setGenerationPlan: (generationPlan) => set({ generationPlan }),
      appendGenerationPlan: (chunk) =>
        set((state) => ({ generationPlan: state.generationPlan + chunk })),
      setGenerationSpec: (generationSpec) => set({ generationSpec }),
      setGenerationPage: (generationPage) => set({ generationPage }),
      setDesignSystem: (designSystem) => set({ designSystem }),
      setBrief: (brief) => set({ brief }),
      setBriefOpen: (briefOpen) => set({ briefOpen }),
      setQaReport: (qaReport) => set({ qaReport }),
      setSitePlan: (sitePlan) => set({ sitePlan }),
      setPages: (pages) =>
        set((state) => ({
          pages,
          dirtyPages: state.dirtyPages.filter((slug) => pages.some((page) => page.slug === slug)),
        })),
      upsertPage: (page) =>
        set((state) => {
          const existing = state.pages.findIndex((item) => item.slug === page.slug);
          if (existing === -1) return { pages: [...state.pages, page] };
          const next = [...state.pages];
          const current = next[existing];
          next[existing] = {
            ...current,
            ...page,
            id: page.id || current.id,
            project_id: page.project_id || current.project_id,
          };
          const dirtyPages =
            current.html !== page.html && !state.dirtyPages.includes(current.slug)
              ? [...state.dirtyPages, current.slug]
              : state.dirtyPages;
          return { pages: next, dirtyPages };
        }),
      setActivePageSlug: (activePageSlug) => set({ activePageSlug }),
      clearDirtyPages: (slugs) =>
        set((state) => ({
          dirtyPages: slugs ? state.dirtyPages.filter((slug) => !slugs.includes(slug)) : [],
        })),
      setLockedSections: (lockedSections) => set({ lockedSections }),
      setTemplatesOpen: (templatesOpen) => set({ templatesOpen }),
      setShareOpen: (shareOpen) => set({ shareOpen }),
      setDesignSystemOpen: (designSystemOpen) => set({ designSystemOpen }),
      setQaPanelOpen: (qaPanelOpen) => set({ qaPanelOpen }),
      setPluginsOpen: (pluginsOpen) => set({ pluginsOpen }),
      setVariantsOpen: (variantsOpen) => set({ variantsOpen }),
      setAssetsOpen: (assetsOpen) => set({ assetsOpen }),
      setContentOpen: (contentOpen) => set({ contentOpen }),
      setReviewMode: (reviewMode) => set({ reviewMode }),
      setReviewComments: (reviewComments) => set({ reviewComments }),
      setPendingReviewCommentIds: (pendingReviewCommentIds) => set({ pendingReviewCommentIds }),
      setEditMode: (editMode) => set({ editMode }),
      setCodeDirty: (codeDirty) => set({ codeDirty }),
      setCustomPresets: (customPresets) => set({ customPresets }),
      setPendingMessages: (pendingMessages) => set({ pendingMessages }),
      addPendingMessage: (message) =>
        set((state) => ({ pendingMessages: [...state.pendingMessages, message] })),
      clearPendingMessages: () => set({ pendingMessages: [] }),
      reset: () => set(initialState),
    }),
    {
      // Persist only the UI language choice; everything else is runtime state.
      name: 'purl-ui',
      storage: createJSONStorage<PersistedUIState>(() => lazyStorage),
      partialize: (state) => ({ locale: state.locale, theme: state.theme }),
    },
  ),
);
