import type {
  AspectRatio,
  ComplianceReportResponse,
  ExportBundleResponse,
  HealthResponse,
  SessionLlmSettings,
  StoryboardProject,
  VisualStyle,
} from "../types/studio";

const SESSION_KEY = "zhihui_campus_llm_session_v1";

export function loadSessionLlm(): SessionLlmSettings {
  try {
    const raw = window.sessionStorage.getItem(SESSION_KEY);
    if (!raw) return { baseUrl: "", apiKey: "", model: "" };
    const parsed = JSON.parse(raw);
    return {
      baseUrl: String(parsed.baseUrl || ""),
      apiKey: String(parsed.apiKey || ""),
      model: String(parsed.model || ""),
    };
  } catch {
    return { baseUrl: "", apiKey: "", model: "" };
  }
}

export function saveSessionLlm(settings: SessionLlmSettings): void {
  try {
    if (!settings.apiKey.trim()) {
      window.sessionStorage.removeItem(SESSION_KEY);
      return;
    }
    window.sessionStorage.setItem(SESSION_KEY, JSON.stringify(settings));
  } catch {
    // Ignore storage restriction errors
  }
}

function buildHeaders(): Record<string, string> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  const cfg = loadSessionLlm();
  if (cfg.apiKey.trim()) {
    headers["X-LLM-Api-Key"] = cfg.apiKey.trim();
    if (cfg.baseUrl.trim()) headers["X-LLM-Base-Url"] = cfg.baseUrl.trim();
    if (cfg.model.trim()) headers["X-LLM-Model"] = cfg.model.trim();
  }
  return headers;
}

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch("/api/health", { headers: buildHeaders() });
  if (!res.ok) throw new Error("Backend unreachable");
  return res.json();
}

export async function fetchPresets(): Promise<StoryboardProject[]> {
  const res = await fetch("/api/presets");
  if (!res.ok) throw new Error("Failed to fetch presets");
  const data = await res.json();
  return data.presets as StoryboardProject[];
}

async function extractErrorDetail(res: Response, fallback: string): Promise<string> {
  try {
    const text = await res.text();
    if (!text) return fallback;
    try {
      const parsed = JSON.parse(text);
      if (typeof parsed.detail === "string" && parsed.detail.trim()) {
        return parsed.detail;
      }
    } catch {
      // Plain text error body
    }
    return text;
  } catch {
    return fallback;
  }
}

export async function generateStoryboard(params: {
  topic: string;
  style: VisualStyle;
  aspect_ratio: AspectRatio;
  scene_count: number;
  author_unit: string;
  prefer_demo?: boolean;
}): Promise<StoryboardProject> {
  const res = await fetch("/api/pipeline/generate", {
    method: "POST",
    headers: buildHeaders(),
    body: JSON.stringify(params),
  });
  if (!res.ok) {
    throw new Error(await extractErrorDetail(res, "生成失败"));
  }
  return res.json();
}

export async function fetchComplianceReport(
  project: StoryboardProject
): Promise<ComplianceReportResponse> {
  const res = await fetch("/api/compliance/report", {
    method: "POST",
    headers: buildHeaders(),
    body: JSON.stringify(project),
  });
  if (!res.ok) {
    const err = new Error(await extractErrorDetail(res, "合规报告生成失败")) as Error & { status?: number };
    err.status = res.status;
    throw err;
  }
  return res.json();
}

export async function fetchMarkdownScript(project: StoryboardProject): Promise<string> {
  const res = await fetch("/api/script/markdown", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(project),
  });
  if (!res.ok) throw new Error("分镜脚本导出失败");
  return res.text();
}

export async function fetchSrtSubtitles(project: StoryboardProject): Promise<string> {
  const res = await fetch("/api/subtitles/srt", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(project),
  });
  if (!res.ok) throw new Error("SRT 字幕生成失败");
  return res.text();
}

export async function exportVideoBundle(params: {
  project: StoryboardProject;
  include_tts: boolean;
  fps: number;
}): Promise<ExportBundleResponse> {
  const res = await fetch("/api/export/bundle", {
    method: "POST",
    headers: buildHeaders(),
    body: JSON.stringify(params),
  });
  if (!res.ok) {
    throw new Error(await extractErrorDetail(res, "视频渲染失败"));
  }
  return res.json();
}

export function triggerTextDownload(content: string, filename: string, mime: string): void {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function buildLocalSrtFallback(project: StoryboardProject): string {
  const fmt = (s: number) => {
    const ms = Math.max(0, Math.round(s * 1000));
    const h = Math.floor(ms / 3600000);
    const m = Math.floor((ms % 3600000) / 60000);
    const sec = Math.floor((ms % 60000) / 1000);
    const rem = ms % 1000;
    return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(sec).padStart(
      2,
      "0"
    )},${String(rem).padStart(3, "0")}`;
  };
  let cur = 0;
  return project.scenes
    .map((sc, i) => {
      const start = cur + 0.15;
      const end = cur + sc.duration_sec - 0.12;
      cur += sc.duration_sec;
      return `${i + 1}\n${fmt(start)} --> ${fmt(end)}\n${sc.narration}\n`;
    })
    .join("\n");
}
