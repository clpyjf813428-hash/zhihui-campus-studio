import React, { useState } from "react";
import {
  Archive,
  Download,
  FileCode2,
  FileText,
  Film,
  Loader2,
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
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "渲染失败，请确认后端服务已启动");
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
        .map((s) => `## ${s.index}. ${s.chapter} ${s.title}\n\n${s.narration}\n`)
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

  return (
    <section className="panel-card" aria-label="成片渲染与多格式交付导出">
      <div className="section-head">
        <h2 className="section-title">
          <Film size={16} color="var(--accent-crimson)" />
          工业化多格式成片渲染与交付中心
        </h2>
        <span className="tag">FFmpeg 1080p · H.264 + AAC · 显隐双标识</span>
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
            disabled={isExporting || !backendAvailable}
            title={
              backendAvailable
                ? "使用后端 SVG + Pillow + FFmpeg 管线渲染真实 1080p MP4 与全套交付包"
                : "当前为纯静态演示模式，启动 FastAPI 后端即可本地渲染真实 1080p MP4"
            }
          >
            {isExporting ? (
              <Loader2 size={15} className="spin" />
            ) : (
              <Film size={15} />
            )}
            {isExporting
              ? `正在渲染 ${resolutionLabel} MP4 与全套交付包...`
              : `一键渲染导出 ${resolutionLabel} MP4 + 全套交付包`}
          </button>

          <label
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 6,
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
            优先合成 Edge-TTS 中文配音（离线自动切换五声调和声配乐轨）
          </label>
        </div>

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button type="button" className="btn btn-sm" onClick={handleQuickSrt}>
            <Subtitles size={13} />
            导出 SRT 字幕
          </button>
          <button type="button" className="btn btn-sm" onClick={handleQuickScript}>
            <FileText size={13} />
            导出分镜脚本 (.md)
          </button>
          <button
            type="button"
            className="btn btn-sm btn-gold"
            onClick={handleQuickComplianceHtml}
          >
            <ShieldCheck size={13} />
            导出合规报告 (.html)
          </button>
        </div>
      </div>

      {!backendAvailable && (
        <div style={{ marginTop: 10, fontSize: 12, color: "var(--accent-gold)" }}>
          提示：当前前端处于纯静态演示模式。运行根目录 <code>.\start.ps1</code> 启动 FastAPI 服务后，即可一键渲染真实 1080p MP4 成片。
        </div>
      )}

      {errorMsg && (
        <div style={{ marginTop: 10, fontSize: 12, color: "#ff7b72" }}>
          渲染异常：{errorMsg}
        </div>
      )}

      {bundle && (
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
            <div style={{ fontSize: 13, fontWeight: 600 }}>
              成片渲染完成：{bundle.width}×{bundle.height} · 时长{" "}
              {bundle.duration_sec.toFixed(1)}s · 大小{" "}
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
              <Download size={13} />
              下载 1080p MP4
            </a>
            <a className="btn btn-gold btn-sm" href={bundle.bundle_zip_url} download>
              <Archive size={13} />
              一键下载全套 ZIP 交付包
            </a>
            <a className="btn btn-sm" href={bundle.srt_url} download>
              <Subtitles size={13} />
              SRT 字幕
            </a>
            <a className="btn btn-sm" href={bundle.script_url} download>
              <FileText size={13} />
              分镜脚本 MD
            </a>
            <a className="btn btn-sm" href={bundle.report_html_url} target="_blank" rel="noreferrer">
              <FileCode2 size={13} />
              打印版合规留痕 HTML
            </a>
            <a className="btn btn-sm" href={bundle.report_md_url} download>
              <ShieldCheck size={13} />
              合规报告 MD
            </a>
          </div>
        </div>
      )}
    </section>
  );
};
