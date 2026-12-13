export type VisualStyle = "woodblock" | "guochao" | "cyber-guard" | "ink-scroll";
export type AspectRatio = "16:9" | "9:16";
export type CameraMotion =
  | "zoom-in"
  | "zoom-out"
  | "pan-left"
  | "pan-right"
  | "crane-up"
  | "dramatic-push";

export type SceneMotif =
  | "voiceprint-wave"
  | "deepfake-split"
  | "campus-shield"
  | "cyber-alert"
  | "apricot-altar"
  | "campus-gate"
  | "torch-beacon"
  | "scroll-archive"
  | "bronze-chimes"
  | "taishan-sunrise"
  | "bamboo-slips"
  | "guochao-pavilion"
  | "luding-bridge"
  | "snowy-ridge"
  | "red-banner"
  | "starry-lantern";

export interface ScenePalette {
  bg_primary: string;
  bg_secondary: string;
  accent: string;
  highlight: string;
  ink: string;
}

export interface StoryboardScene {
  id: string;
  index: number;
  chapter: string;
  title: string;
  narration: string;
  visual_cue: string;
  motif: SceneMotif;
  camera_motion: CameraMotion;
  duration_sec: number;
  mood: string;
  seal_text: string;
  palette: ScenePalette;
}

export interface PipelineStageLog {
  stage_id: "compliance_guard" | "storyboard_director" | "svg_motion_compiler";
  agent_name: string;
  status: "passed" | "adjusted" | "completed";
  summary: string;
  details: string[];
  duration_ms: number;
}

export interface ComplianceMeta {
  standard: string;
  visible_label: string;
  implicit_metadata_embedded: boolean;
  originality_statement: string;
  human_edit_count: number;
  reviewed_at: string;
}

export interface StoryboardProject {
  project_id: string;
  preset_id?: string | null;
  title: string;
  subtitle: string;
  theme_category: string;
  topic_prompt: string;
  style: VisualStyle;
  aspect_ratio: AspectRatio;
  author_unit: string;
  scenes: StoryboardScene[];
  pipeline_logs: PipelineStageLog[];
  compliance: ComplianceMeta;
  generation_mode: "preset" | "live_llm" | "zero_key_demo";
  model_display: string;
  created_at: string;
}

export interface HealthResponse {
  status: string;
  service: string;
  runtime: {
    llm_configured: boolean;
    mode: "live_llm" | "zero_key_demo";
    source: string;
    base_url: string;
    model: string;
    tts_voice: string;
  };
  capabilities: {
    ffmpeg: boolean;
    ffprobe: boolean;
    resvg: boolean;
    pillow: boolean;
    edge_tts: boolean;
  };
}

export interface ComplianceReportResponse {
  markdown: string;
  html: string;
  metadata_json: Record<string, unknown>;
}

export interface ExportBundleResponse {
  job_id: string;
  video_url: string;
  srt_url: string;
  script_url: string;
  report_md_url: string;
  report_html_url: string;
  bundle_zip_url: string;
  duration_sec: number;
  width: number;
  height: number;
  audio_engine: string;
  file_size_bytes: number;
  compliance_label: string;
}

export interface SessionLlmSettings {
  baseUrl: string;
  apiKey: string;
  model: string;
}
