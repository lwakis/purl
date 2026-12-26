import type {
  InstanceInfo,
  Project,
  ProjectVersion,
  ProjectPage,
  PresetInfo,
  CustomPreset,
  ProviderInfo,
  ProviderTestResult,
  TokenUsage,
  PaginatedProjects,
  DesignSystem,
  QaReport,
  TemplateInfo,
  ShareLink,
  Deployment,
  ExportFormat,
  ChatMessage,
  SitePlan,
  QualityGate,
  QualityGateEvaluation,
  SiteStructure,
  SiteRedirect,
  QaBrowserResult,
  QaBaselineInfo,
  CustomDomain,
  PluginInfo,
  PluginList,
  PluginApplyResult,
  DesignVariant,
  VariantsResponse,
  ReviewComment,
  Asset,
  ProjectBrief,
  SectionVariant,
  SectionVariantsResponse,
  ContentAuditIssue,
  ContentItem,
  SectionTemplate,
} from '../types';
import { t } from '../i18n';
import { instanceAuthHeaders, notifyUnauthorized, setInstanceToken } from './instanceAuth';

// API base URL. Empty (default) = same origin as the frontend
// (Vite dev proxy or a reverse proxy in production).
export const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  let response: Response;
  const isFormData = typeof FormData !== 'undefined' && options?.body instanceof FormData;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      ...options,
      headers: {
        ...(isFormData ? {} : { 'Content-Type': 'application/json' }),
        ...instanceAuthHeaders(),
        ...(options?.headers as Record<string, string> | undefined),
      },
    });
  } catch {
    throw new Error(t('errors.network'));
  }

  if (response.status === 401) {
    notifyUnauthorized();
    throw new Error(t('errors.unauthorized'));
  }

  if (!response.ok) {
    const raw = await response.text().catch(() => '');
    if (response.status === 429) {
      throw new Error(t('errors.rateLimit'));
    }
    let detail = '';
    try {
      const parsed = JSON.parse(raw);
      if (typeof parsed.detail === 'string') detail = parsed.detail;
    } catch {
      // body is not JSON — ignore raw technical body
    }
    throw new Error(detail || t('errors.serverError', { status: response.status }));
  }

  if (response.status === 204) return undefined as T;
  const raw = await response.text();
  if (!raw) return undefined as T;
  return JSON.parse(raw) as T;
}

export async function getInstanceInfo(token?: string): Promise<InstanceInfo> {
  return request<InstanceInfo>(
    '/api/instance',
    token ? { headers: { Authorization: `Bearer ${token}` } } : undefined,
  );
}

/**
 * Validate a token against the running backend before storing it.
 * A backend without INSTANCE_TOKEN configured accepts anything (auth not
 * required), so the token is simply not persisted.
 */
export async function unlockInstance(token: string): Promise<void> {
  const info = await getInstanceInfo(token);
  if (!info.auth_required) return;
  if (!info.authenticated) {
    throw new Error(t('gate.invalidToken'));
  }
  setInstanceToken(token);
}

export async function createProject(data: {
  name: string;
  prompt: string;
  current_code: string;
  session_id: string;
  preset?: string | null;
  design_system?: DesignSystem | null;
  brief?: ProjectBrief | null;
  qa_report?: QaReport | null;
  site_plan?: SitePlan | null;
}): Promise<Project> {
  return request<Project>('/api/projects', {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

export async function duplicateProject(projectId: number, name?: string): Promise<Project> {
  return request<Project>(`/api/projects/${projectId}/duplicate`, {
    method: 'POST',
    body: JSON.stringify({ name: name ?? null }),
  });
}

export async function getProjects(
  sessionId?: string,
  params?: { search?: string; page?: number; pageSize?: number },
): Promise<PaginatedProjects> {
  const query = new URLSearchParams();
  if (sessionId) query.set('session_id', sessionId);
  if (params?.search) query.set('q', params.search);
  if (params?.page && params.page > 1) query.set('page', String(params.page));
  if (params?.pageSize) query.set('page_size', String(params.pageSize));
  const qs = query.toString();
  return request<PaginatedProjects>(`/api/projects${qs ? `?${qs}` : ''}`);
}

export async function getModels(): Promise<ProviderInfo[]> {
  const data = await request<{ providers: ProviderInfo[] }>('/api/models');
  return data.providers;
}

export async function getPresets(): Promise<PresetInfo[]> {
  const data = await request<{ presets: PresetInfo[] }>('/api/presets');
  return data.presets;
}

export async function testProvider(model: string | null): Promise<ProviderTestResult> {
  return request<ProviderTestResult>('/api/models/test', {
    method: 'POST',
    body: JSON.stringify({ model }),
  });
}

export async function getProject(id: number): Promise<Project> {
  return request<Project>(`/api/projects/${id}`);
}

export async function updateProject(id: number, data: Partial<Project>): Promise<Project> {
  return request<Project>(`/api/projects/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  });
}

export async function deleteProject(id: number): Promise<void> {
  await request<void>(`/api/projects/${id}`, {
    method: 'DELETE',
  });
}

export async function getProjectVersions(id: number): Promise<ProjectVersion[]> {
  return request<ProjectVersion[]>(`/api/projects/${id}/versions`);
}

export async function saveProjectVersion(
  projectId: number,
  code: string,
  message?: string,
): Promise<ProjectVersion> {
  return request<ProjectVersion>(`/api/projects/${projectId}/versions`, {
    method: 'POST',
    body: JSON.stringify({ code, message }),
  });
}

export async function branchFromVersion(
  projectId: number,
  versionId: number,
  name?: string,
): Promise<Project> {
  return request<Project>(`/api/projects/${projectId}/versions/${versionId}/branch`, {
    method: 'POST',
    body: JSON.stringify({ name: name ?? null }),
  });
}

export async function enhancePrompt(prompt: string, model?: string | null): Promise<string> {
  const data = await request<{ prompt: string }>('/api/enhance-prompt', {
    method: 'POST',
    body: JSON.stringify(model ? { prompt, model } : { prompt }),
  });
  return data.prompt;
}

export async function exportReactProject(code: string, model?: string | null): Promise<Blob> {
  let response: Response;
  try {
    response = await fetch(`${BASE_URL}/api/export-react`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...instanceAuthHeaders() },
      body: JSON.stringify({ code, model: model ?? null }),
    });
  } catch {
    throw new Error(t('errors.network'));
  }

  if (response.status === 401) {
    notifyUnauthorized();
    throw new Error(t('errors.unauthorized'));
  }

  if (!response.ok) {
    const raw = await response.text().catch(() => '');
    if (response.status === 429) {
      throw new Error(t('errors.rateLimit'));
    }
    let detail = '';
    try {
      const parsed = JSON.parse(raw);
      if (typeof parsed.detail === 'string') detail = parsed.detail;
    } catch {
      // body is not JSON — ignore raw technical body
    }
    throw new Error(detail || t('errors.serverError', { status: response.status }));
  }

  return response.blob();
}

export async function getUsage(sessionId: string): Promise<TokenUsage | null> {
  const path = `/api/usage?session_id=${encodeURIComponent(sessionId)}`;
  const data = await request<Partial<TokenUsage>>(path);
  if (data.input === undefined && data.output === undefined) {
    return null;
  }
  return {
    input: data.input ?? 0,
    output: data.output ?? 0,
    total: data.total ?? (data.input ?? 0) + (data.output ?? 0),
  };
}

// ── Chat messages ────────────────────────────────────────────────────────────

export async function getMessages(projectId: number): Promise<ChatMessage[]> {
  return request<ChatMessage[]>(`/api/projects/${projectId}/messages`);
}

export async function createMessage(
  projectId: number,
  role: 'user' | 'assistant',
  content: string,
): Promise<ChatMessage> {
  return request<ChatMessage>(`/api/projects/${projectId}/messages`, {
    method: 'POST',
    body: JSON.stringify({ role, content }),
  });
}

export async function clearMessages(projectId: number): Promise<void> {
  await request<void>(`/api/projects/${projectId}/messages`, { method: 'DELETE' });
}

// ── Pages ────────────────────────────────────────────────────────────────────

export async function getPages(projectId: number): Promise<ProjectPage[]> {
  return request<ProjectPage[]>(`/api/projects/${projectId}/pages`);
}

export async function createPage(
  projectId: number,
  data: { slug: string; title: string; html?: string; order?: number; is_home?: boolean },
): Promise<ProjectPage> {
  return request<ProjectPage>(`/api/projects/${projectId}/pages`, {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

export async function updatePage(
  projectId: number,
  pageId: number,
  data: Partial<Pick<ProjectPage, 'slug' | 'title' | 'html' | 'order' | 'is_home'>>,
): Promise<ProjectPage> {
  return request<ProjectPage>(`/api/projects/${projectId}/pages/${pageId}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  });
}

export async function deletePage(projectId: number, pageId: number): Promise<void> {
  await request<void>(`/api/projects/${projectId}/pages/${pageId}`, { method: 'DELETE' });
}

// ── Templates ────────────────────────────────────────────────────────────────

export async function getTemplates(): Promise<TemplateInfo[]> {
  const data = await request<{ templates: TemplateInfo[] }>('/api/templates');
  return data.templates;
}

export async function getTemplate(slug: string): Promise<TemplateInfo> {
  return request<TemplateInfo>(`/api/templates/${encodeURIComponent(slug)}`);
}

export async function useTemplate(
  slug: string,
  sessionId?: string | null,
  name?: string,
): Promise<Project> {
  return request<Project>(`/api/templates/${encodeURIComponent(slug)}/use`, {
    method: 'POST',
    body: JSON.stringify({ session_id: sessionId ?? null, name: name ?? null }),
  });
}

// ── Custom presets ───────────────────────────────────────────────────────────

export async function getCustomPresets(): Promise<CustomPreset[]> {
  const data = await request<{ presets: CustomPreset[] }>('/api/presets/custom');
  return data.presets;
}

export async function createCustomPreset(data: {
  name: string;
  description: string;
  swatch: string[];
  fragment: string;
}): Promise<CustomPreset> {
  return request<CustomPreset>('/api/presets/custom', {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

export async function deleteCustomPreset(slug: string): Promise<void> {
  await request<void>(`/api/presets/custom/${encodeURIComponent(slug)}`, { method: 'DELETE' });
}

// ── Design system ────────────────────────────────────────────────────────────

export async function getDesignSystem(projectId: number): Promise<DesignSystem | null> {
  const data = await request<{ design_system: DesignSystem | null }>(
    `/api/projects/${projectId}/design-system`,
  );
  return data.design_system;
}

export async function updateDesignSystem(
  projectId: number,
  designSystem: DesignSystem,
): Promise<DesignSystem> {
  const data = await request<{ design_system: DesignSystem }>(
    `/api/projects/${projectId}/design-system`,
    { method: 'PUT', body: JSON.stringify({ design_system: designSystem }) },
  );
  return data.design_system;
}

export async function extractDesignSystem(
  projectId: number,
  payload: { url?: string; code?: string; name?: string },
): Promise<{ design_system: DesignSystem; meta: Record<string, unknown> }> {
  return request<{ design_system: DesignSystem; meta: Record<string, unknown> }>(
    `/api/projects/${projectId}/design-system/extract`,
    { method: 'POST', body: JSON.stringify(payload) },
  );
}

async function requestBlob(
  path: string,
  options?: RequestInit,
): Promise<{ blob: Blob; response: Response }> {
  let response: Response;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...instanceAuthHeaders(),
        ...(options?.headers as Record<string, string> | undefined),
      },
    });
  } catch {
    throw new Error(t('errors.network'));
  }
  if (response.status === 401) {
    notifyUnauthorized();
    throw new Error(t('errors.unauthorized'));
  }
  if (!response.ok) {
    const raw = await response.text().catch(() => '');
    if (response.status === 429) throw new Error(t('errors.rateLimit'));
    let detail = '';
    try {
      const parsed = JSON.parse(raw);
      if (typeof parsed.detail === 'string') detail = parsed.detail;
    } catch {
      // ignore
    }
    throw new Error(detail || t('errors.serverError', { status: response.status }));
  }
  return { blob: await response.blob(), response };
}

export async function exportPresentation(
  code: string,
  format: 'png' | 'pdf',
  fullPage = true,
): Promise<Blob> {
  const { blob } = await requestBlob('/api/export/presentation', {
    method: 'POST',
    body: JSON.stringify({ code, format, full_page: fullPage }),
  });
  return blob;
}

export async function exportPresentationDeck(
  pages: { title: string; html: string }[],
): Promise<Blob> {
  const { blob } = await requestBlob('/api/export/presentation-deck', {
    method: 'POST',
    body: JSON.stringify({ pages }),
  });
  return blob;
}

export async function importDesignSystem(
  projectId: number,
  payload: Record<string, unknown>,
): Promise<DesignSystem> {
  const data = await request<{ design_system: DesignSystem }>(
    `/api/projects/${projectId}/design-system/import`,
    { method: 'POST', body: JSON.stringify({ payload }) },
  );
  return data.design_system;
}

export async function importDesignSystemCss(projectId: number, css: string): Promise<DesignSystem> {
  const data = await request<{ design_system: DesignSystem }>(
    `/api/projects/${projectId}/design-system/import-css`,
    { method: 'POST', body: JSON.stringify({ css }) },
  );
  return data.design_system;
}

export async function exportDesignSystem(projectId: number, format: string): Promise<Blob> {
  const { blob } = await requestBlob(
    `/api/projects/${projectId}/design-system/export?format=${encodeURIComponent(format)}`,
  );
  return blob;
}

// ── Design platform: variants, review comments, assets ───────────────────────

export async function generateVariants(data: {
  prompt: string;
  count?: number;
  session_id?: string | null;
  model?: string | null;
  preset?: string | null;
  project_id?: number | null;
  design_system?: DesignSystem | null;
  brief?: ProjectBrief | null;
}): Promise<DesignVariant[]> {
  const response = await request<VariantsResponse>('/api/variants', {
    method: 'POST',
    body: JSON.stringify(data),
  });
  return response.variants;
}

export async function listSectionTemplates(
  designSystem?: DesignSystem | null,
  projectId?: number | null,
): Promise<SectionTemplate[]> {
  const response = await request<{ templates: SectionTemplate[] }>('/api/sections/library', {
    method: 'POST',
    body: JSON.stringify({
      design_system: designSystem ?? null,
      project_id: projectId ?? null,
    }),
  });
  return response.templates;
}

export async function insertSectionTemplate(
  code: string,
  templateId: string,
  options?: {
    afterSectionId?: string | null;
    designSystem?: DesignSystem | null;
    projectId?: number | null;
  },
): Promise<string> {
  const response = await request<{ code: string }>('/api/sections/insert', {
    method: 'POST',
    body: JSON.stringify({
      code,
      template_id: templateId,
      after_section_id: options?.afterSectionId ?? null,
      design_system: options?.designSystem ?? null,
      project_id: options?.projectId ?? null,
    }),
  });
  return response.code;
}

export async function listCustomSections(projectId: number): Promise<SectionTemplate[]> {
  const response = await request<{
    sections: Array<{
      id: number;
      name: string;
      description: string;
      category: string;
      html: string;
    }>;
  }>(`/api/projects/${projectId}/sections`);
  return response.sections.map((section) => ({
    id: `custom-${section.id}`,
    name: section.name,
    description: section.description,
    category: section.category,
    html: section.html,
    custom: true,
  }));
}

export async function createCustomSection(
  projectId: number,
  data: { name: string; description?: string; category?: string; html: string },
): Promise<SectionTemplate> {
  const section = await request<{
    id: number;
    name: string;
    description: string;
    category: string;
    html: string;
  }>(`/api/projects/${projectId}/sections`, { method: 'POST', body: JSON.stringify(data) });
  return {
    id: `custom-${section.id}`,
    name: section.name,
    description: section.description,
    category: section.category,
    html: section.html,
    custom: true,
  };
}

export async function deleteCustomSection(projectId: number, sectionId: string): Promise<void> {
  const numericId = sectionId.replace(/^custom-/, '');
  await request<void>(`/api/projects/${projectId}/sections/${numericId}`, { method: 'DELETE' });
}

export async function extractContent(code: string): Promise<ContentItem[]> {
  const response = await request<{ items: ContentItem[] }>('/api/content/extract', {
    method: 'POST',
    body: JSON.stringify({ code }),
  });
  return response.items;
}

export async function auditContent(code: string): Promise<ContentAuditIssue[]> {
  const response = await request<{ issues: ContentAuditIssue[] }>('/api/content/audit', {
    method: 'POST',
    body: JSON.stringify({ code }),
  });
  return response.issues;
}

export async function applyContent(
  code: string,
  edits: { selector: string; text: string }[],
): Promise<{ code: string; updated: number }> {
  return request<{ code: string; updated: number }>('/api/content/apply', {
    method: 'POST',
    body: JSON.stringify({ code, edits }),
  });
}

export async function generateSectionVariants(data: {
  code: string;
  section_id: string;
  instruction?: string;
  count?: number;
  model?: string | null;
  preset?: string | null;
  design_system?: DesignSystem | null;
  session_id?: string | null;
  project_id?: number | null;
  brief?: ProjectBrief | null;
}): Promise<SectionVariant[]> {
  const response = await request<SectionVariantsResponse>('/api/sections/variants', {
    method: 'POST',
    body: JSON.stringify(data),
  });
  return response.variants;
}

export async function listComments(
  projectId: number,
  options?: { pageSlug?: string | null; status?: string | null },
): Promise<ReviewComment[]> {
  const query = new URLSearchParams();
  if (options?.pageSlug !== undefined && options?.pageSlug !== null) {
    query.set('page_slug', options.pageSlug);
  }
  if (options?.status) query.set('status', options.status);
  const qs = query.toString();
  const data = await request<{ comments: ReviewComment[] }>(
    `/api/projects/${projectId}/comments${qs ? `?${qs}` : ''}`,
  );
  return data.comments;
}

export async function createComment(
  projectId: number,
  data: {
    page_slug?: string;
    version_id?: number | null;
    x: number;
    y: number;
    selector?: string | null;
    text: string;
    author?: string;
    severity?: 'low' | 'medium' | 'high';
    category?: string;
  },
): Promise<ReviewComment> {
  return request<ReviewComment>(`/api/projects/${projectId}/comments`, {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

export async function updateComment(
  projectId: number,
  commentId: number,
  data: {
    text?: string;
    status?: 'open' | 'resolved';
    severity?: 'low' | 'medium' | 'high';
    category?: string;
  },
): Promise<ReviewComment> {
  return request<ReviewComment>(`/api/projects/${projectId}/comments/${commentId}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  });
}

export async function deleteComment(projectId: number, commentId: number): Promise<void> {
  await request<void>(`/api/projects/${projectId}/comments/${commentId}`, { method: 'DELETE' });
}

export async function listAssets(projectId: number): Promise<Asset[]> {
  const data = await request<{ assets: Asset[] }>(`/api/projects/${projectId}/assets`);
  return data.assets;
}

export async function createAsset(
  projectId: number,
  data: {
    name: string;
    mime: string;
    data_url: string;
    width?: number | null;
    height?: number | null;
    note?: string | null;
    kind?: 'asset' | 'reference';
  },
): Promise<Asset> {
  return request<Asset>(`/api/projects/${projectId}/assets`, {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

export async function deleteAsset(projectId: number, assetId: number): Promise<void> {
  await request<void>(`/api/projects/${projectId}/assets/${assetId}`, { method: 'DELETE' });
}

// ── QA / patch ───────────────────────────────────────────────────────────────

export async function runQa(
  code: string,
  options?: {
    design_system?: DesignSystem | null;
    model?: string | null;
    use_browser?: boolean;
    use_vision?: boolean;
    screenshots?: boolean;
  },
): Promise<QaReport> {
  return request<QaReport>('/api/qa', {
    method: 'POST',
    body: JSON.stringify({ code, ...(options ?? {}) }),
  });
}

export async function patchElement(
  code: string,
  selector: string,
  changes: Record<string, unknown>,
): Promise<string> {
  const data = await request<{ code: string }>('/api/patch', {
    method: 'POST',
    body: JSON.stringify({ code, selector, changes }),
  });
  return data.code;
}

export async function reorderSections(code: string, order: string[]): Promise<string> {
  const data = await request<{ code: string }>('/api/sections/reorder', {
    method: 'POST',
    body: JSON.stringify({ code, order }),
  });
  return data.code;
}

export async function transferSection(
  sourceCode: string,
  targetCode: string,
  sectionId: string,
  targetIndex?: number | null,
): Promise<string> {
  const data = await request<{ code: string }>('/api/sections/transfer', {
    method: 'POST',
    body: JSON.stringify({
      source_code: sourceCode,
      target_code: targetCode,
      section_id: sectionId,
      target_index: targetIndex ?? null,
    }),
  });
  return data.code;
}

export async function autoFixQa(code: string): Promise<{ code: string; fixes: string[] }> {
  return request<{ code: string; fixes: string[] }>('/api/qa/autofix', {
    method: 'POST',
    body: JSON.stringify({ code }),
  });
}

export async function runProjectBrowserQa(
  projectId: number,
  options?: { code?: string | null; page_slug?: string | null; update_baseline?: boolean },
): Promise<QaBrowserResult> {
  return request<QaBrowserResult>(`/api/projects/${projectId}/qa/browser`, {
    method: 'POST',
    body: JSON.stringify(options ?? {}),
  });
}

export async function listQaBaselines(
  projectId: number,
  pageSlug?: string | null,
): Promise<QaBaselineInfo[]> {
  const query = pageSlug ? `?page_slug=${encodeURIComponent(pageSlug)}` : '';
  const data = await request<{ baselines: QaBaselineInfo[] }>(
    `/api/projects/${projectId}/qa/baselines${query}`,
  );
  return data.baselines;
}

export async function deleteQaBaselines(
  projectId: number,
  pageSlug?: string | null,
): Promise<void> {
  const query = pageSlug ? `?page_slug=${encodeURIComponent(pageSlug)}` : '';
  await request<void>(`/api/projects/${projectId}/qa/baselines${query}`, { method: 'DELETE' });
}

// ── Quality gate / site structure ────────────────────────────────────────────

export async function getQualityGate(projectId: number): Promise<QualityGate> {
  const data = await request<{ quality_gate: QualityGate }>(
    `/api/projects/${projectId}/quality-gate`,
  );
  return data.quality_gate;
}

export async function updateQualityGate(
  projectId: number,
  gate: QualityGate,
): Promise<QualityGate> {
  const data = await request<{ quality_gate: QualityGate }>(
    `/api/projects/${projectId}/quality-gate`,
    { method: 'PUT', body: JSON.stringify(gate) },
  );
  return data.quality_gate;
}

export async function evaluateQualityGate(
  projectId: number,
  code?: string,
): Promise<{ quality_gate: QualityGateEvaluation; report: QaReport }> {
  return request<{ quality_gate: QualityGateEvaluation; report: QaReport }>(
    `/api/projects/${projectId}/quality-gate/evaluate`,
    { method: 'POST', body: JSON.stringify({ code: code ?? null }) },
  );
}

export async function getSiteStructure(projectId: number): Promise<SiteStructure> {
  return request<SiteStructure>(`/api/projects/${projectId}/site-structure`);
}

export async function updateSiteStructure(
  projectId: number,
  data: { redirects?: SiteRedirect[]; page_order?: string[]; home_slug?: string | null },
): Promise<SiteStructure> {
  return request<SiteStructure>(`/api/projects/${projectId}/site-structure`, {
    method: 'PUT',
    body: JSON.stringify(data),
  });
}

export async function reorderPages(projectId: number, slugs: string[]): Promise<ProjectPage[]> {
  return request<ProjectPage[]>(`/api/projects/${projectId}/pages/reorder`, {
    method: 'POST',
    body: JSON.stringify({ slugs }),
  });
}

export async function transferSectionToPage(
  projectId: number,
  data: {
    source_slug: string;
    target_slug: string;
    section_id: string;
    target_index?: number | null;
  },
): Promise<{ pages: ProjectPage[]; target_slug: string }> {
  return request<{ pages: ProjectPage[]; target_slug: string }>(
    `/api/projects/${projectId}/pages/transfer-section`,
    { method: 'POST', body: JSON.stringify(data) },
  );
}

export async function syncSectionToPages(
  projectId: number,
  data: { source_slug: string; section_id: string; target_slugs?: string[] | null },
): Promise<{ pages: ProjectPage[]; updated: string[] }> {
  return request<{ pages: ProjectPage[]; updated: string[] }>(
    `/api/projects/${projectId}/pages/sync-section`,
    { method: 'POST', body: JSON.stringify(data) },
  );
}

export async function getSiteFiles(projectId: number): Promise<Record<string, string>> {
  const data = await request<{ files: Record<string, string> }>(
    `/api/projects/${projectId}/site-files`,
  );
  return data.files;
}

export async function downloadSiteFiles(projectId: number): Promise<Blob> {
  const { blob } = await requestBlob(`/api/projects/${projectId}/site-files.zip`);
  return blob;
}

// ── Templates / presets from project ─────────────────────────────────────────

export async function saveProjectAsTemplate(
  projectId: number,
  data: { name: string; description?: string; category?: string; tags?: string[] },
): Promise<TemplateInfo> {
  return request<TemplateInfo>(`/api/templates/from-project/${projectId}`, {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

export async function deleteTemplate(slug: string): Promise<void> {
  await request<void>(`/api/templates/${encodeURIComponent(slug)}`, { method: 'DELETE' });
}

export async function saveProjectAsPreset(
  projectId: number,
  data: { name: string; description?: string },
): Promise<CustomPreset> {
  return request<CustomPreset>(`/api/projects/${projectId}/save-as-preset`, {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

// ── Version preview / deploy rollback ────────────────────────────────────────

export async function createVersionPreview(
  projectId: number,
  versionId: number,
): Promise<ShareLink> {
  return request<ShareLink>(`/api/projects/${projectId}/versions/${versionId}/preview`, {
    method: 'POST',
  });
}

export async function rollbackDeployment(
  projectId: number,
  deploymentId: number,
): Promise<{ url: string; provider: string; [key: string]: unknown }> {
  return request<{ url: string; provider: string; [key: string]: unknown }>(
    `/api/projects/${projectId}/deployments/${deploymentId}/rollback`,
    { method: 'POST' },
  );
}

export async function applyDesignSystem(
  projectId: number,
  designSystem: DesignSystem,
): Promise<{ design_system: DesignSystem; pages: ProjectPage[]; current_code: string | null }> {
  return request<{
    design_system: DesignSystem;
    pages: ProjectPage[];
    current_code: string | null;
  }>(`/api/projects/${projectId}/design-system/apply`, {
    method: 'POST',
    body: JSON.stringify({ design_system: designSystem }),
  });
}

// ── Exports / project archive ────────────────────────────────────────────────

export async function exportProjectArchive(
  code: string,
  format: ExportFormat,
  designSystem?: DesignSystem | null,
  model?: string | null,
  options?: { force?: boolean; projectId?: number | null },
): Promise<{ blob: Blob; verified: boolean }> {
  const { blob, response } = await requestBlob('/api/export', {
    method: 'POST',
    body: JSON.stringify({
      code,
      format,
      design_system: designSystem ?? null,
      model: model ?? null,
      project_id: options?.projectId ?? null,
      force: options?.force ?? false,
    }),
  });
  return { blob, verified: response.headers.get('X-Purl-Build-Verified') !== 'false' };
}

export async function exportProjectZip(projectId: number): Promise<Blob> {
  const { blob } = await requestBlob(`/api/projects/${projectId}/export`);
  return blob;
}

export async function importProjectZip(file: File, sessionId?: string | null): Promise<Project> {
  const form = new FormData();
  form.append('file', file);
  const query = sessionId ? `?session_id=${encodeURIComponent(sessionId)}` : '';
  return request<Project>(`/api/projects/import${query}`, { method: 'POST', body: form });
}

// ── Plugins / custom domains ─────────────────────────────────────────────────

export async function listPlugins(): Promise<PluginList> {
  return request<PluginList>('/api/plugins');
}

export async function installPlugin(manifest: Record<string, unknown>): Promise<PluginInfo> {
  return request<PluginInfo>('/api/plugins/install', {
    method: 'POST',
    body: JSON.stringify({ manifest }),
  });
}

export async function enablePlugin(slug: string): Promise<PluginInfo> {
  return request<PluginInfo>(`/api/plugins/${encodeURIComponent(slug)}/enable`, {
    method: 'POST',
  });
}

export async function disablePlugin(slug: string): Promise<PluginInfo> {
  return request<PluginInfo>(`/api/plugins/${encodeURIComponent(slug)}/disable`, {
    method: 'POST',
  });
}

export async function uninstallPlugin(slug: string): Promise<void> {
  await request<void>(`/api/plugins/${encodeURIComponent(slug)}`, { method: 'DELETE' });
}

export async function applyPluginsToProject(projectId: number): Promise<PluginApplyResult> {
  return request<PluginApplyResult>(`/api/projects/${projectId}/plugins/apply`, {
    method: 'POST',
  });
}

export async function getExamplePlugin(): Promise<Record<string, unknown>> {
  const data = await request<{ manifest: Record<string, unknown> }>('/api/plugins/example');
  return data.manifest;
}

export async function listDomains(projectId: number): Promise<CustomDomain[]> {
  const data = await request<{ domains: CustomDomain[] }>(`/api/projects/${projectId}/domains`);
  return data.domains;
}

export async function addDomain(projectId: number, domain: string): Promise<CustomDomain> {
  return request<CustomDomain>(`/api/projects/${projectId}/domains`, {
    method: 'POST',
    body: JSON.stringify({ domain }),
  });
}

export async function verifyDomain(projectId: number, domainId: number): Promise<CustomDomain> {
  return request<CustomDomain>(`/api/projects/${projectId}/domains/${domainId}/verify`, {
    method: 'POST',
  });
}

export async function deleteDomain(projectId: number, domainId: number): Promise<void> {
  await request<void>(`/api/projects/${projectId}/domains/${domainId}`, { method: 'DELETE' });
}

// ── Share / deploy / URL import ──────────────────────────────────────────────

export async function createShare(
  projectId: number,
  options?: {
    page_slug?: string | null;
    expires_in_hours?: number | null;
    domain_id?: number | null;
  },
): Promise<ShareLink> {
  return request<ShareLink>(`/api/projects/${projectId}/share`, {
    method: 'POST',
    body: JSON.stringify(options ?? {}),
  });
}

export async function listShares(projectId: number): Promise<ShareLink[]> {
  return request<ShareLink[]>(`/api/projects/${projectId}/shares`);
}

export async function deleteShare(shareId: number): Promise<void> {
  await request<void>(`/api/share/${shareId}`, { method: 'DELETE' });
}

export async function deployProject(
  projectId: number,
  options: {
    provider: 'netlify' | 'github_pages';
    page_slug?: string | null;
    site_id?: string | null;
    repo?: string | null;
    all_pages?: boolean;
    force?: boolean;
  },
): Promise<{ url: string; provider: string; [key: string]: unknown }> {
  return request<{ url: string; provider: string; [key: string]: unknown }>(
    `/api/projects/${projectId}/deploy`,
    { method: 'POST', body: JSON.stringify(options) },
  );
}

export async function listDeployments(projectId: number): Promise<Deployment[]> {
  return request<Deployment[]>(`/api/projects/${projectId}/deployments`);
}

export async function importUrl(url: string): Promise<{
  url: string;
  design_system: DesignSystem;
  prompt: string;
  meta: Record<string, unknown>;
}> {
  return request('/api/import/url', { method: 'POST', body: JSON.stringify({ url }) });
}
