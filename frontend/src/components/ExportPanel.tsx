import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  Archive,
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
  backendAvailable: boolean;
  onOpenCompliance: () => void;
}

export const ExportPanel: React.FC<Props> = ({
  project,
  backendAvailable,
  onOpenCompliance,
}) => {
  const [includeTts, setIncludeTts] = useState(true);
  const [isExporting, setIsExporting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [bundle, setBundle] = useState<ExportBundleResponse | null>(null);
  const [bundleProjectId, setBundleProjectId] = useState<string | null>(null);

  // Clear stale bundle preview if user switches to a different project
  useEffect(() => {
    if (bundleProjectId && bundleProjectId !== project.project_id) {
      setBundle(null);
      setBundleProjectId(null);
      setErrorMsg(null);
    }
  }, [project.project_id, bundleProjectId]);

  const handleRenderMp4 = async () => {
    setIsExporting(true);
    setErrorMsg(null);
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
      setIsExporting(false);
    }
  };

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
    } catch {
      onOpenCompliance();
    }
  };

  const resolutionLabel =
    project.aspect_ratio === "16:9" ? "1920×1080 横屏" : "1080×1920 竖屏";
  const totalSec = project.scenes.reduce((acc, s) => acc + s.duration_sec, 0);

  return (
    <section className="panel-card" aria-label="成片渲染与多格式交付导出">
      <div className="section-head">
        <h2 className="section-title">
          <Film size={16} strokeWidth={1.75} color="var(--accent-crimson)" />
          成片渲染与多格式交付中心
        </h2>
        <span className="tag tag-mono">FFmpeg 1080p · H.264 + AAC · 显隐双标识</span>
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
            优先合成 Edge-TTS 中文配音（离线自动降级五声调东方和声轨）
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

      {/* Real-Shape Render Loading Skeleton */}
      {isExporting && (
        <div className="export-skeleton-grid" role="status" aria-live="polite">
          <div
            className="skeleton-block"
            style={{
              width: "100%",
              aspectRatio: project.aspect_ratio === "16:9" ? "16 / 9" : "9 / 16",
              maxHeight: 140,
            }}
          />
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            <div style={{ fontSize: 13, fontWeight: 600 }}>
              正在执行多幕光栅化、中文字幕烧录与 FFmpeg H.264/AAC 编码...
            </div>
            <div style={{ fontSize: 12, color: "var(--text-muted)" }}>
              目标规格：{resolutionLabel} · 24fps · 共 {project.scenes.length} 幕（预计总时长 {totalSec.toFixed(1)}s）
            </div>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              <div className="skeleton-block" style={{ width: 112, height: 28 }} />
              <div className="skeleton-block" style={{ width: 136, height: 28 }} />
              <div className="skeleton-block" style={{ width: 92, height: 28 }} />
              <div className="skeleton-block" style={{ width: 118, height: 28 }} />
            </div>
          </div>
        </div>
      )}

      {/* Clear Inline Error State with Retry */}
      {errorMsg && (
        <div className="inline-error-banner" role="alert">
          <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
            <AlertTriangle size={14} strokeWidth={1.75} color="var(--accent-danger)" />
            渲染异常：{errorMsg}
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

      {/* Informative Ready/Empty State before first export */}
      {!isExporting && !bundle && !errorMsg && (
        <div className="export-ready-strip">
          <div className="export-ready-item">
            <strong>1080p MP4 视频成片</strong>
            H.264 yuv420p + AAC 48kHz · 含幕次 01/{String(project.scenes.length).padStart(2, "0")}
          </div>
          <div className="export-ready-item">
            <strong>SRT 外挂字幕 + 台本</strong>
            对齐实际音轨时长，可直接导入剪映 / Premiere
          </div>
          <div className="export-ready-item">
            <strong>AI 标识与合规留痕</strong>
            画面右上水印 + 容器元数据 + 打印级留痕 HTML
          </div>
          <div className="export-ready-item">
            <strong>竞赛 ZIP 打包交付</strong>
            单次点击归档全部 6 项材料，适配网文节申报提交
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
