import React, { useCallback, useEffect, useState } from "react";
import {
  AlertTriangle,
  Archive,
  CheckCircle2,
  Download,
  FileCode2,
  FileText,
  Film,
  RotateCcw,
  ShieldCheck,
  Subtitles,
} from "lucide-react";
import type {
  ExportBundleResponse,
  HealthResponse,
  StoryboardProject,
} from "../types/studio";
import {
  buildLocalSrtFallback,
  exportVideoBundle,
  fetchComplianceReport,
  fetchMarkdownScript,
  fetchSrtSubtitles,
  triggerTextDownload,
} from "../api/client";

interface Props {
  project: StoryboardProject;
  health: HealthResponse | null;
  backendAvailable: boolean;
  quickExportSignal?: number;
  onOpenCompliance: () => void;
}

const EXPORT_PHASES = [
  "1. 全量合规终审 & SVG 矢量超采样光栅化",
  "2. Noto Serif SC 粗体标题、避头尾字幕与水印叠加",
  "3. 音轨合成（Edge-TTS 中文配音 / 离线五声调和声）",
  "4. FFmpeg 1080p H.264/AAC 封装与 SHA-256 归档",
];

export const ExportPanel: React.FC<Props> = ({
  project,
  health,
  backendAvailable,
  quickExportSignal = 0,
  onOpenCompliance,
}) => {
  const [includeTts, setIncludeTts] = useState(true);
  const [isExporting, setIsExporting] = useState(false);
  const [exportPhase, setExportPhase] = useState(0);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [bundle, setBundle] = useState<ExportBundleResponse | null>(null);
  const [bundleProjectId, setBundleProjectId] = useState<string | null>(null);

  useEffect(() => {
    if (bundleProjectId && bundleProjectId !== project.project_id) {
      setBundle(null);
      setBundleProjectId(null);
      setErrorMsg(null);
    }
  }, [project.project_id, bundleProjectId]);

  const handleRenderMp4 = useCallback(async () => {
    if (isExporting || !backendAvailable || project.scenes.length === 0) return;
    setIsExporting(true);
    setErrorMsg(null);
    setExportPhase(0);
    const t1 = window.setTimeout(() => setExportPhase(1), 1600);
    const t2 = window.setTimeout(() => setExportPhase(2), 3800);
    const t3 = window.setTimeout(() => setExportPhase(3), 6800);

    try {
      const res = await exportVideoBundle({
        project,
        include_tts: includeTts,
        fps: 24,
      });
      setBundle(res);
      setBundleProjectId(project.project_id);
    } catch (err) {
      setErrorMsg(
        err instanceof Error ? err.message : "渲染失败，请确认 FastAPI 后端与 FFmpeg 可用。"
      );
    } finally {
      window.clearTimeout(t1);
      window.clearTimeout(t2);
      window.clearTimeout(t3);
      setIsExporting(false);
    }
  }, [isExporting, backendAvailable, project, includeTts]);

  // Allow HeaderBar above-the-fold quick export button to kick off rendering
  useEffect(() => {
    if (quickExportSignal > 0 && backendAvailable && !isExporting) {
      handleRenderMp4();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [quickExportSignal]);

  const handleQuickSrt = async () => {
    try {
      const text = backendAvailable
        ? await fetchSrtSubtitles(project)
        : buildLocalSrtFallback(project);
      triggerTextDownload(text, `${project.project_id}_subtitles.srt`, "text/plain;charset=utf-8");
    } catch {
      triggerTextDownload(
        buildLocalSrtFallback(project),
        `${project.project_id}_subtitles.srt`,
        "text/plain;charset=utf-8"
      );
    }
  };

  const handleQuickScript = async () => {
    try {
      const md = await fetchMarkdownScript(project);
      triggerTextDownload(md, `${project.project_id}_script.md`, "text/markdown;charset=utf-8");
    } catch {
      const fallback = `# ${project.title}\n\n${project.scenes
        .map((s, idx) => `## ${idx + 1}. ${s.chapter} ${s.title}\n\n${s.narration}\n`)
        .join("\n")}`;
      triggerTextDownload(fallback, `${project.project_id}_script.md`, "text/markdown;charset=utf-8");
    }
  };

  const handleQuickComplianceHtml = async () => {
    try {
      const rep = await fetchComplianceReport(project);
      triggerTextDownload(
        rep.html,
        `${project.project_id}_AI合规留痕报告.html`,
        "text/html;charset=utf-8"
      );
    } catch (err) {
      if (err instanceof Error && err.message.includes("合规终审未通过")) {
        setErrorMsg(err.message);
        return;
      }
      onOpenCompliance();
    }
  };

  const resolutionLabel =
    project.aspect_ratio === "16:9" ? "1920×1080 横屏" : "1080×1920 竖屏";
  const totalSec = project.scenes.reduce((acc, s) => acc + s.duration_sec, 0);
  const ffmpegOk = health?.capabilities.ffmpeg ?? false;
  const resvgOk = health?.capabilities.resvg ?? false;

  return (
    <section className="panel-card" aria-label="成片渲染与多格式交付导出">
      <div className="section-head">
        <h2 className="section-title">
          <Film size={16} strokeWidth={1.75} color="var(--accent-crimson)" />
          成片渲染与多格式交付中心
        </h2>
        <div className="chip-row">
          <span className="tag tag-mono">
            {ffmpegOk && resvgOk ? "FFmpeg + resvg 1080p 就绪" : "H.264 + AAC · GB 45438-2025"}
          </span>
          <span className="tag tag-crimson">支持易班优课 / 易班轻应用发布</span>
        </div>
      </div>

      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 12,
          flexWrap: "wrap",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 14, flexWrap: "wrap" }}>
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleRenderMp4}
            disabled={isExporting || !backendAvailable || project.scenes.length === 0}
            title={
              backendAvailable
                ? "使用后端 resvg + Pillow + FFmpeg 管线渲染真实 1080p MP4 与全套交付包"
                : "当前为纯静态演示模式，启动 FastAPI 后端即可本地渲染真实 1080p MP4"
            }
          >
            <Film size={15} strokeWidth={1.75} />
            {isExporting
              ? `正在渲染 ${resolutionLabel} MP4（共 ${project.scenes.length} 幕）...`
              : `渲染导出 ${resolutionLabel} MP4 + 全套交付包`}
          </button>

          <label
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 7,
              fontSize: 12,
              color: "var(--text-secondary)",
              cursor: "pointer",
            }}
          >
            <input
              type="checkbox"
              checked={includeTts}
              onChange={(e) => setIncludeTts(e.target.checked)}
            />
            优先合成 Edge-TTS 中文配音（离线 2 秒熔断切换风格化五声调和声轨）
          </label>
        </div>

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button type="button" className="btn btn-sm" onClick={handleQuickSrt}>
            <Subtitles size={13} strokeWidth={1.75} />
            导出 SRT 字幕
          </button>
          <button type="button" className="btn btn-sm" onClick={handleQuickScript}>
            <FileText size={13} strokeWidth={1.75} />
            导出分镜脚本 (.md)
          </button>
          <button
            type="button"
            className="btn btn-sm btn-gold"
            onClick={handleQuickComplianceHtml}
          >
            <ShieldCheck size={13} strokeWidth={1.75} />
            导出合规报告 (.html)
          </button>
        </div>
      </div>

      {!backendAvailable && (
        <div className="inline-notice-banner">
          当前前端运行在静态演示模式。运行项目根目录 <code>.\start.ps1</code> 启动本地 FastAPI 服务后，即可直接渲染导出 1080p MP4 成片与 ZIP 交付包。
        </div>
      )}

      {/* Phased Real-Shape Render Loading Skeleton */}
      {isExporting && (
        <div className="export-skeleton-grid" role="status" aria-live="polite">
          <div
            className="skeleton-block"
            style={{
              width: "100%",
              aspectRatio: project.aspect_ratio === "16:9" ? "16 / 9" : "9 / 16",
              maxHeight: 148,
            }}
          />
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <div style={{ fontSize: 13, fontWeight: 600 }}>
              正在执行 1080p 工业渲染管线（{resolutionLabel} · 24fps · {project.scenes.length} 幕 / 约 {totalSec.toFixed(1)}s）
            </div>
            <div className="export-phase-list">
              {EXPORT_PHASES.map((label, idx) => (
                <div
                  key={label}
                  className={`export-phase-pill ${
                    idx < exportPhase ? "done" : idx === exportPhase ? "active" : ""
                  }`}
                >
                  {idx < exportPhase && (
                    <CheckCircle2
                      size={11}
                      strokeWidth={2}
                      style={{ verticalAlign: "-1px", marginRight: 5 }}
                    />
                  )}
                  {label}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Clear Inline Error State with Retry */}
      {errorMsg && (
        <div className="inline-error-banner" role="alert">
          <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
            <AlertTriangle size={14} strokeWidth={1.75} color="var(--accent-danger)" />
            {errorMsg}
          </span>
          <button
            type="button"
            className="btn btn-sm"
            onClick={handleRenderMp4}
            disabled={isExporting || !backendAvailable}
          >
            <RotateCcw size={13} strokeWidth={1.75} />
            重试渲染
          </button>
        </div>
      )}

      {/* Ready Checklist + Yiban Guidance before first render */}
      {!isExporting && !bundle && !errorMsg && (
        <div className="export-ready-strip">
          <div className="export-ready-item">
            <strong>1080p MP4 视频成片</strong>
            H.264 + AAC 48kHz · 精准幕次 01/{String(project.scenes.length).padStart(2, "0")} 与 GB 45438 标识
          </div>
          <div className="export-ready-item">
            <strong>SRT 外挂字幕 + 台本</strong>
            对齐实际音轨并含 AI 属性尾注，适配剪映 / 易班优课
          </div>
          <div className="export-ready-item">
            <strong>SHA-256 留痕档案</strong>
            导出 ProduceID + 视频哈希校验值 + 打印级 HTML 报告
          </div>
          <div className="export-ready-item">
            <strong>易班轻应用 / 竞赛 ZIP</strong>
            支持 <code>?embed=yiban</code> 嵌入与 6 件套一键归档提交
          </div>
        </div>
      )}

      {bundle && !isExporting && (
        <div className="export-result-box">
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              flexWrap: "wrap",
              gap: 8,
            }}
          >
            <div className="tag-mono" style={{ fontSize: 13, fontWeight: 600 }}>
              成片已就绪：{bundle.width}×{bundle.height} · 时长{" "}
              {bundle.duration_sec.toFixed(2)}s · 大小{" "}
              {(bundle.file_size_bytes / 1024 / 1024).toFixed(2)} MB
            </div>
            <span className="tag">音轨：{bundle.audio_engine}</span>
          </div>

          <video
            className="rendered-video-preview"
            src={bundle.video_url}
            controls
            preload="metadata"
          />

          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <a className="btn btn-primary btn-sm" href={bundle.video_url} download>
              <Download size={13} strokeWidth={1.75} />
              下载 1080p MP4
            </a>
            <a className="btn btn-gold btn-sm" href={bundle.bundle_zip_url} download>
              <Archive size={13} strokeWidth={1.75} />
              下载全套 ZIP 交付包
            </a>
            <a className="btn btn-sm" href={bundle.srt_url} download>
              <Subtitles size={13} strokeWidth={1.75} />
              SRT 字幕
            </a>
            <a className="btn btn-sm" href={bundle.script_url} download>
              <FileText size={13} strokeWidth={1.75} />
              分镜脚本 MD
            </a>
            <a className="btn btn-sm" href={bundle.report_html_url} target="_blank" rel="noreferrer">
              <FileCode2 size={13} strokeWidth={1.75} />
              打印版合规留痕 HTML
            </a>
            <a className="btn btn-sm" href={bundle.report_md_url} download>
              <ShieldCheck size={13} strokeWidth={1.75} />
              合规报告 MD
            </a>
          </div>
        </div>
      )}
    </section>
  );
};
