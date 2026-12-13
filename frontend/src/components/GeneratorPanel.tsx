import React, { useState } from "react";
import {
  Bot,
  CheckCircle2,
  Clapperboard,
  Cpu,
  Monitor,
  Smartphone,
  ShieldCheck,
  Wand2,
} from "lucide-react";
import type {
  AspectRatio,
  PipelineStageLog,
  VisualStyle,
} from "../types/studio";
import { STYLE_OPTIONS, TOPIC_SUGGESTIONS } from "../data/presets";

interface Props {
  style: VisualStyle;
  aspectRatio: AspectRatio;
  authorUnit: string;
  pipelineLogs: PipelineStageLog[];
  isGenerating: boolean;
  activeStageIndex: number;
  onGenerate: (params: {
    topic: string;
    style: VisualStyle;
    aspect_ratio: AspectRatio;
    scene_count: number;
    author_unit: string;
  }) => void;
  onStyleQuickChange: (style: VisualStyle) => void;
  onAspectRatioChange: (ratio: AspectRatio) => void;
  onAuthorUnitChange: (unit: string) => void;
}

const DEFAULT_STAGES: Array<{
  id: PipelineStageLog["stage_id"];
  name: string;
  desc: string;
}> = [
  {
    id: "compliance_guard",
    name: "网信合规与主题导向审核 Agent",
    desc: "校验正能量导向、屏蔽商业引流与第三方版权 IP，强制启用 AI 标识。",
  },
  {
    id: "storyboard_director",
    name: "电影级分镜与视觉导演 Agent",
    desc: "编排 6–8 幕文学旁白、景别镜头运动与东方美学色板。",
  },
  {
    id: "svg_motion_compiler",
    name: "矢量动效与台词节奏编译 Agent",
    desc: "编译纯代码 SVG 构图、Ken Burns 运镜轨迹与字幕播报时长。",
  },
];

export const GeneratorPanel: React.FC<Props> = ({
  style,
  aspectRatio,
  authorUnit,
  pipelineLogs,
  isGenerating,
  activeStageIndex,
  onGenerate,
  onStyleQuickChange,
  onAspectRatioChange,
  onAuthorUnitChange,
}) => {
  const [topic, setTopic] = useState(
    "大学生识破校园 AI 换脸与拟声视频诈骗，共筑清朗校园网络空间"
  );
  const [sceneCount, setSceneCount] = useState(6);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!topic.trim() || isGenerating) return;
    onGenerate({
      topic: topic.trim(),
      style,
      aspect_ratio: aspectRatio,
      scene_count: sceneCount,
      author_unit: authorUnit.trim() || "高校融媒体与网络文化工作室",
    });
  };

  return (
    <div className="left-stack">
      <form className="panel-card" onSubmit={handleSubmit}>
        <div className="section-head">
          <h2 className="section-title">
            <Wand2 size={16} color="var(--accent-crimson)" />
            自定义主题 AI 漫剧生成
          </h2>
          <span className="tag">双轨引擎</span>
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="topic-input">
            <span>校园网络文化 / 思政科普主题</span>
            <span style={{ fontWeight: 400, color: "var(--text-muted)" }}>
              {topic.length} / 300
            </span>
          </label>
          <textarea
            id="topic-input"
            className="textarea"
            value={topic}
            maxLength={300}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="输入想创作的校园正能量主题，例如：校史故事、反诈防骗、齐鲁非遗、长征精神..."
          />
          <div className="chip-row">
            {TOPIC_SUGGESTIONS.map((s, idx) => (
              <button
                key={idx}
                type="button"
                className="chip"
                onClick={() => setTopic(s)}
              >
                灵感 {idx + 1}
              </button>
            ))}
          </div>
        </div>

        <div className="field-group">
          <span className="field-label">视觉美学风格（100% 原创矢量）</span>
          <div className="style-grid">
            {STYLE_OPTIONS.map((opt) => (
              <button
                key={opt.id}
                type="button"
                className={`style-tile ${style === opt.id ? "active" : ""}`}
                onClick={() => onStyleQuickChange(opt.id)}
              >
                <div className="style-swatches">
                  {opt.swatches.map((hex) => (
                    <span
                      key={hex}
                      className="swatch-dot"
                      style={{ background: hex }}
                    />
                  ))}
                </div>
                <div style={{ fontSize: 13, fontWeight: 600 }}>{opt.label}</div>
                <div style={{ fontSize: 11, color: "var(--text-muted)" }}>
                  {opt.desc}
                </div>
              </button>
            ))}
          </div>
        </div>

        <div className="field-group">
          <span className="field-label">画幅比例（同步影响预览与 1080p 导出）</span>
          <div className="ratio-toggle">
            <button
              type="button"
              className={`ratio-btn ${aspectRatio === "16:9" ? "active" : ""}`}
              onClick={() => onAspectRatioChange("16:9")}
            >
              <Monitor size={14} />
              16:9 横屏 (1920×1080)
            </button>
            <button
              type="button"
              className={`ratio-btn ${aspectRatio === "9:16" ? "active" : ""}`}
              onClick={() => onAspectRatioChange("9:16")}
            >
              <Smartphone size={14} />
              9:16 竖屏 (1080×1920)
            </button>
          </div>
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="scene-count-range">
            <span>分镜幕数</span>
            <span style={{ color: "var(--accent-gold)" }}>{sceneCount} 幕</span>
          </label>
          <input
            id="scene-count-range"
            type="range"
            min={4}
            max={8}
            value={sceneCount}
            onChange={(e) => setSceneCount(Number(e.target.value))}
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="author-unit-input">
            创作团队 / 申报单位（写入合规留痕报告）
          </label>
          <input
            id="author-unit-input"
            className="input"
            value={authorUnit}
            onChange={(e) => onAuthorUnitChange(e.target.value)}
            placeholder="例如：曲阜师范大学融媒体中心"
          />
        </div>

        <button
          type="submit"
          className="btn btn-primary"
          style={{ width: "100%", padding: "11px 16px" }}
          disabled={isGenerating || !topic.trim()}
        >
          <Bot size={16} />
          {isGenerating
            ? "三阶段多智能体管线创作中..."
            : "启动三阶段多智能体创作管线"}
        </button>
      </form>

      {/* Transparent 3-stage Multi-Agent Pipeline View */}
      <section className="panel-card" aria-label="三阶段多智能体管线透明留痕">
        <div className="section-head">
          <h2 className="section-title">
            <Cpu size={16} color="var(--accent-gold)" />
            三阶段多智能体透明管线
          </h2>
          <span className="tag">可审计留痕</span>
        </div>

        <div className="pipeline-steps">
          {DEFAULT_STAGES.map((tpl, idx) => {
            const log = pipelineLogs.find((l) => l.stage_id === tpl.id);
            const isRunning = isGenerating && activeStageIndex === idx;
            const icon =
              idx === 0 ? (
                <ShieldCheck size={14} color="var(--accent-jade)" />
              ) : idx === 1 ? (
                <Clapperboard size={14} color="var(--accent-gold)" />
              ) : (
                <Cpu size={14} color="var(--accent-crimson)" />
              );

            return (
              <div
                key={tpl.id}
                className={`pipeline-stage ${isRunning ? "running" : ""}`}
              >
                <div className="stage-top">
                  <span className="stage-name">
                    {icon}
                    {idx + 1}. {tpl.name}
                  </span>
                  <span className="tag">
                    {isRunning ? (
                      "执行中..."
                    ) : log ? (
                      <>
                        <CheckCircle2 size={11} />
                        {log.status === "adjusted" ? "已合规净化" : "通过"} ·{" "}
                        {log.duration_ms}ms
                      </>
                    ) : (
                      "就绪"
                    )}
                  </span>
                </div>
                <p className="stage-summary">{log ? log.summary : tpl.desc}</p>
                {log && log.details.length > 0 && (
                  <ul className="stage-details">
                    {log.details.map((d, di) => (
                      <li key={di}>{d}</li>
                    ))}
                  </ul>
                )}
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
};
