import React from "react";
import { Film, ShieldCheck, SlidersHorizontal, Sun, Moon } from "lucide-react";
import type { HealthResponse } from "../types/studio";

interface Props {
  theme: "dark" | "light";
  isYibanEmbed?: boolean;
  onToggleTheme: () => void;
  health: HealthResponse | null;
  backendAvailable: boolean;
  onOpenLlmModal: () => void;
  onOpenCompliance: () => void;
  onQuickExport: () => void;
}

export const HeaderBar: React.FC<Props> = ({
  theme,
  isYibanEmbed = false,
  onToggleTheme,
  health,
  backendAvailable,
  onOpenLlmModal,
  onOpenCompliance,
  onQuickExport,
}) => {
  const isLive = health?.runtime.llm_configured ?? false;
  const ffmpegReady = health?.capabilities.ffmpeg ?? false;

  return (
    <header className="header-bar">
      <div className="header-inner">
        <div className="brand-group">
          <div className="brand-seal" aria-hidden="true">
            智绘
          </div>
          <div>
            <div className="brand-title-row">
              <h1 className="brand-title">智绘校园</h1>
              <span className="brand-en">ZhiHui Campus Studio</span>
              <span className="tag tag-crimson">
                {isYibanEmbed
                  ? "易班轻应用嵌入模式 · 数智新技艺"
                  : "第九届全国大学生网络文化节 · 数智新技艺"}
              </span>
            </div>
            <div className="brand-sub">
              高校网络文化与 AI 漫剧自动化创作工坊 · 纯代码原创东方矢量动效 · GB 45438-2025 显隐双标识留痕
            </div>
          </div>
        </div>

        <div className="header-actions">
          <div
            className="status-pill"
            title={
              ffmpegReady
                ? "本地 FFmpeg + resvg 1080p 渲染引擎已就绪"
                : health?.runtime.model || "零密钥本地演练引擎"
            }
          >
            <span className={`status-dot ${isLive || ffmpegReady ? "" : "demo"}`} />
            <span>
              {isLive
                ? `实时模型：${health?.runtime.model}`
                : ffmpegReady
                  ? "零密钥演练 · FFmpeg 1080p 就绪"
                  : "零密钥本地演练模式（开箱即用）"}
            </span>
          </div>

          <button
            type="button"
            className="btn btn-sm btn-primary"
            onClick={onQuickExport}
            title={
              backendAvailable
                ? "立即跳转并导出当前 1080p MP4 与全套合规交付包"
                : "查看 1080p 成片导出选项"
            }
          >
            <Film size={14} strokeWidth={1.75} />
            一键导出 1080p
          </button>

          <button type="button" className="btn btn-sm" onClick={onOpenLlmModal}>
            <SlidersHorizontal size={14} strokeWidth={1.75} />
            模型配置
          </button>

          <button type="button" className="btn btn-sm btn-gold" onClick={onOpenCompliance}>
            <ShieldCheck size={14} strokeWidth={1.75} />
            AI 合规留痕报告
          </button>

          <button
            type="button"
            className="btn btn-sm"
            onClick={onToggleTheme}
            title="切换墨韵玄黑 / 宣纸雅白主题"
          >
            {theme === "dark" ? (
              <Sun size={14} strokeWidth={1.75} />
            ) : (
              <Moon size={14} strokeWidth={1.75} />
            )}
            {theme === "dark" ? "宣纸雅白" : "墨韵玄黑"}
          </button>
        </div>
      </div>
    </header>
  );
};
