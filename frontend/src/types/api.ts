export type FeatureType = 'eda' | 'visualization' | 'resume' | 'cover_letter' | 'interview' | 'meeting';

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
  model_configured: string;
  openai_key_configured?: boolean;
  environment?: string;
  cache_status?: string;
}

export interface CacheStats {
  size: number;
  max_size: number;
  hits: number;
  misses: number;
  hit_ratio_percent: number;
}

export interface SystemMetricsResponse {
  status: string;
  service: string;
  version: string;
  uptime_seconds: number;
  python_version: string;
  configured_model: string;
  active_endpoints: number;
  cache?: CacheStats;
}

export interface CacheClearResponse {
  status: string;
  cleared_entries: number;
}

export interface UsageMetadata {
  estimated_tokens?: number;
  prompt_tokens?: number;
  completion_tokens?: number;
  estimated_cost_usd?: number;
  character_count: number;
  cached?: boolean;
}

export interface FeatureResponse {
  success: boolean;
  feature: FeatureType | string;
  result: string;
  usage?: UsageMetadata;
}

export interface ErrorDetail {
  code: string;
  message: string;
}

export interface ErrorResponse {
  success: false;
  error: ErrorDetail;
}

export interface BaseGenerationPayload {
  temperature?: number;
}

export interface EDAPayload extends BaseGenerationPayload {
  dataset_description: string;
  filename?: string;
  analysis_goals?: string;
  eda_mode?: string;
}

export interface VisualizationPayload extends BaseGenerationPayload {
  dataset_description: string;
  dataframe_name?: string;
  visualization_goal?: string;
  columns?: string;
}

export type ResumeStyle = 'concise' | 'standard' | 'detailed';

export interface ResumePayload extends BaseGenerationPayload {
  experience: string;
  target_role?: string;
  style?: ResumeStyle;
}

export interface CoverLetterPayload extends BaseGenerationPayload {
  experience_text: string;
  job_description: string;
  company_name?: string;
  tone?: string;
}

export type InterviewDifficulty = 'Beginner' | 'Intermediate' | 'Advanced';

export interface InterviewPayload extends BaseGenerationPayload {
  language: string;
  difficulty: InterviewDifficulty;
  count: number;
  topic?: string;
  include_answers?: boolean;
}

export type MeetingStyle = 'concise' | 'standard' | 'action-focused';

export interface MeetingPayload extends BaseGenerationPayload {
  notes: string;
  style?: MeetingStyle;
}
