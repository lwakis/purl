export interface GenerateRequest {
  prompt: string;
  session_id?: string | null;
  model?: string | null;
  plan?: boolean;
  images?: string[];
  preset?: string | null;
  project_id?: number | null;
  design_system?: DesignSystem | null;
  auto_qa?: boolean | null;
  use_browser?: boolean | null;
  use_vision?: boolean | null;
  structured?: boolean | null;
}

export interface IterateRequest {
  session_id: string;
  message: string;
  current_code: string;
  history: ChatMessage[];
  model?: string | null;
  plan?: boolean;
  images?: string[];
  selected_element?: string | null;
  preset?: string | null;
  project_id?: number | null;
  section_id?: string | null;
  design_system?: DesignSystem | null;
  auto_qa?: boolean | null;
  use_browser?: boolean | null;
  structured?: boolean | null;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  id?: number;
  created_at?: string;
}

// Code and prompt come from the API as nullable (str | None): a project can be
// created empty and only later receive generated HTML. The UI normalizes them
// to '' at the store boundary (see ProjectSidebar.handleLoadProject), so callers
// can rely on the store keeping plain strings.
export interface ProjectBrief {
  audience?: string;
  goal?: string;
  tone?: string;
  must_have?: string[];
  avoid?: string;
  references?: string;
}

export interface Project {
  id: number;
  name: string;
  prompt: string | null;
  current_code: string | null;
  session_id: string;
  preset: string | null;
  design_system?: DesignSystem | null;
  qa_report?: QaReport | null;
  site_plan?: SitePlan | null;
  locked_sections?: string[];
  redirects?: SiteRedirect[];
  quality_gate?: QualityGate | null;
  tags?: string[];
  favorite?: boolean;
  brief?: ProjectBrief | null;
  created_at: string;
  updated_at: string;
}

export interface PresetInfo {
  id: string;
  name: { ru: string; en: string };
  description: { ru: string; en: string };
  swatch: [string, string, string];
}

export interface CustomPreset {
  id: string;
  name: string;
  description: string;
  swatch: string[];
  fragment: string;
  custom: true;
}

export interface ProjectVersion {
  id: number;
  project_id: number;
  version_num: number;
  code: string | null;
  message: string;
  created_at: string;
}

export interface ProjectPage {
  id: number;
  project_id: number;
  slug: string;
  title: string;
  html: string;
  order: number;
  is_home: boolean;
  created_at?: string;
  updated_at?: string;
}

export type SSEEventType =
  | 'analysis'
  | 'design'
  | 'code'
  | 'complete'
  | 'error'
  | 'plan'
  | 'spec'
  | 'design_system'
  | 'qa'
  | 'repair'
  | 'truncated'
  | 'section'
  | 'site_plan'
  | 'page_start'
  | 'page_complete'
  | 'site_complete';

export interface SSEEvent {
  type: SSEEventType;
  content: string;
}

export type PreviewSize = 'desktop' | 'tablet' | 'mobile';
export type WorkspaceView = 'preview' | 'code';
export type Locale = 'ru' | 'en';

export interface ModelInfo {
  id: string;
  label: string;
}

export interface ProviderInfo {
  id: string;
  name: string;
  models: ModelInfo[];
  ready: boolean;
}

export interface ProviderTestResult {
  ok: boolean;
  reason: 'ok' | 'mock' | 'error';
  provider: string | null;
  model: string | null;
}

export interface Attachment {
  id: string;
  name: string;
  type: string;
  dataUrl: string;
}

export interface SelectedElement {
  tag: string;
  id: string | null;
  classes: string[];
  text: string;
  selector: string;
  outerHTML?: string;
  alt?: string | null;
  tabIndex?: string | null;
  styles?: Record<string, string>;
  rect?: { width: number; height: number };
  sectionId?: string | null;
}

export interface TokenUsage {
  input: number;
  output: number;
  total: number;
}

export interface PaginatedProjects {
  items: Project[];
  total: number;
  page: number;
  page_size: number;
}

export interface InstanceInfo {
  auth_required: boolean;
  authenticated: boolean;
  version: string;
}

// ── Structured pipeline / QA / design system ─────────────────────────────────

export interface SectionSpec {
  id: string;
  type: string;
  title: string;
  purpose: string;
  content: string;
}

export interface PageSpec {
  page_type: string;
  title: string;
  language: string;
  brand: string;
  audience: string;
  goal: string;
  layout: string;
  sections: SectionSpec[];
  interactions: string[];
  imagery: string;
}

export interface DesignSystemTokens {
  colors: Record<string, string>;
  fonts: { display: string; body: string; google_fonts?: string[] };
  spacing: string[];
  radii: string[];
  shadows: string[];
  type_scale: Record<string, string>;
}

export interface BrandKit {
  logo_data_url: string;
  logo_alt: string;
  palette: string[];
}

export interface DesignSystem {
  name: string;
  source: string;
  locked: boolean;
  tokens: DesignSystemTokens;
  components: string[];
  notes: string;
  brand_kit?: BrandKit;
}

export interface QualityGate {
  enabled: boolean;
  block_on_error: boolean;
  max_weight_kb: number | null;
  max_lcp_ms: number | null;
  max_cls: number | null;
  max_requests: number | null;
  fail_on_categories: string[];
}

export interface QualityGateViolation {
  rule: string;
  severity: string;
  message: string;
}

export interface QualityGateEvaluation {
  enabled: boolean;
  passed: boolean;
  violations: QualityGateViolation[];
  metrics: {
    weight_kb: number | null;
    lcp_ms: number | null;
    cls: number | null;
    requests: number | null;
  };
}

export interface SiteRedirect {
  from: string;
  to: string;
}

export interface SiteStructure {
  pages: Pick<ProjectPage, 'id' | 'slug' | 'title' | 'order' | 'is_home'>[];
  redirects: SiteRedirect[];
  locked_sections: string[];
  quality_gate: QualityGate;
}

export interface SectionInfo {
  id: string;
  title: string;
  html: string;
  index: number;
}

export interface QaIssue {
  severity: 'error' | 'warning' | 'info';
  category: string;
  message: string;
  selector?: string;
}

export interface QaVisualEntry {
  name: string;
  width?: number;
  status: 'match' | 'mismatch' | 'missing' | 'updated' | string;
  diffRatio?: number;
  changedPixels?: number;
  totalPixels?: number;
}

export interface QaVisualImages {
  current?: string;
  baseline?: string;
  diff?: string;
}

export interface QaBrowserResult {
  report: QaReport;
  visual_images: Record<string, QaVisualImages>;
  baselines: QaBaselineInfo[];
}

export interface QaBaselineInfo {
  id: number;
  project_id: number;
  page_slug: string;
  viewport: string;
  updated_at: string;
}

export interface QaDesignIssue {
  severity: 'error' | 'warning' | 'info';
  category: string;
  message: string;
  fix?: string;
  selector?: string;
}

export interface QaDesignCritique {
  score: number;
  verdict: 'strong' | 'solid' | 'needs-work' | string;
  strengths: string[];
  issues: QaDesignIssue[];
  metrics: Record<string, number>;
}

export interface QaReport {
  score: number;
  passed: boolean;
  issues: QaIssue[];
  design?: QaDesignCritique;
  checks?: Record<string, unknown>;
  duration_ms?: number;
}

export interface SitePlanPage {
  slug: string;
  title: string;
  purpose: string;
  sections: string[];
}

export interface SitePlan {
  brand: string;
  language: string;
  page_type?: string;
  pages: SitePlanPage[];
  nav: { label: string; slug: string }[];
}

export interface TemplateInfo {
  id: number;
  slug: string;
  name: string;
  description: string;
  category: string;
  tags: string[];
  preset: string | null;
  prompt: string;
  html?: string;
  custom?: boolean;
  source_project_id?: number | null;
}

export interface ShareLink {
  id: number;
  token: string;
  project_id: number;
  page_id: number | null;
  version_id?: number | null;
  site?: boolean;
  url: string;
  path: string;
  custom_domain?: string | null;
  views: number;
  expires_at: string | null;
  created_at: string;
}

export interface CustomDomain {
  id: number;
  project_id: number;
  domain: string;
  verified: boolean;
  token: string;
  url: string;
  dns: {
    txt_name: string;
    txt_value: string;
    cname_name: string;
    cname_target: string;
  };
  created_at: string;
  reason?: string;
}

export interface PluginInfo {
  id: number;
  slug: string;
  name: string;
  version: string;
  description: string;
  manifest: Record<string, unknown>;
  preset_slugs: string[];
  template_slugs: string[];
  enabled: boolean;
  builtin: boolean;
  category?: string;
  group?: string;
  created_at: string;
}

export interface PluginList {
  plugins: PluginInfo[];
  catalog: PluginInfo[];
  active: string[];
}

export interface PluginApplyResult {
  pages: ProjectPage[];
  applied: string[];
  current_code: string | null;
}

export interface DesignVariant {
  id: string;
  index: number;
  html: string;
  qa?: QaReport | null;
  design?: QaDesignCritique | null;
  design_system?: DesignSystem | null;
  spec?: PageSpec | null;
}

export interface VariantsResponse {
  variants: DesignVariant[];
}

export interface SectionTemplate {
  id: string;
  name: string;
  description: string;
  category: string;
  html: string;
  custom?: boolean;
}

export interface ContentItem {
  selector: string;
  tag: string;
  text: string;
  section_id: string;
}

export interface ContentAuditIssue {
  severity: 'error' | 'warning' | 'info';
  category: string;
  message: string;
  selector?: string;
}

export interface SectionVariant {
  id: string;
  index: number;
  label: string;
  directive: string;
  section_html: string;
  html: string;
}

export interface SectionVariantsResponse {
  variants: SectionVariant[];
}

export interface ReviewComment {
  id: number;
  project_id: number;
  page_slug: string;
  version_id?: number | null;
  x: number;
  y: number;
  selector?: string | null;
  text: string;
  author: string;
  status: 'open' | 'resolved';
  severity: 'low' | 'medium' | 'high';
  category: string;
  created_at?: string;
  updated_at?: string;
}

export interface Asset {
  id: number;
  project_id: number;
  name: string;
  mime: string;
  data_url: string;
  width?: number | null;
  height?: number | null;
  note?: string | null;
  kind?: 'asset' | 'reference';
  created_at?: string;
}

export type ThemeId = 'darkroom' | 'graphite' | 'amber' | 'midnight' | 'daylight' | 'contrast';

export interface Deployment {
  id: number;
  provider: string;
  url: string | null;
  status: string;
  site_id?: string | null;
  deploy_id?: string | null;
  commit?: string | null;
  repo?: string | null;
  branch?: string | null;
  version_id?: number | null;
  created_at: string;
}

export type ExportFormat = 'html' | 'react' | 'vue' | 'svelte' | 'astro' | 'tailwind' | 'figma';
