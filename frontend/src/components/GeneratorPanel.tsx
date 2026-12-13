import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  Bot,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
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
  projectId: string;
  projectTopic: string;
  projectSceneCount: number;
  style: VisualStyle;
  aspectRatio: AspectRatio;
  authorUnit: string;
  pipelineLogs: PipelineStageLog[];
  isGenerating: boolean;
  activeStageIndex: number;
  generateError: string | null;
  onClearError: () => void;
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
  promptNote: string;
}> = [
  {
    id: "compliance_guard",
    name: "网信合规与主题导向审核 Agent",
    desc: "校验正能量导向、拦截商业广告与第三方版权 IP，强制开启 GB 45438-2025 显隐双标识。",
    promptNote: "规则审计范围：作品标题、副标题、创作单位与全部幕次台本，阻断代写引流及第三方商业动漫/游戏 IP。",
  },
  {
    id: "storyboard_director",
    name: "分镜与视觉导演 Agent",
    desc: "编排 4–8 幕文学旁白、景别运镜与东方美学色板。",
    promptNote: "双轨输出约束：严格 JSON 分镜结构，禁用空洞套话，按五大校园领域匹配真实校史与科普叙事弧光。",
  },
  {
    id: "svg_motion_compiler",
    name: "矢量动效与台词节奏编译 Agent",
    desc: "编译纯代码 SVG 层次构图、Ken Burns 轨迹与中文语速停留时长。",
    promptNote: "节奏编译算法：按 ~5.8 字/秒 + 1.2s 呼吸停顿校准时长，绑定 16 组全幅无切边 SVG 与避头尾断行。",
  },
];

export const GeneratorPanel: React.FC<Props> = ({
  projectId,
  projectTopic,
  projectSceneCount,
  style,
  aspectRatio,
  authorUnit,
  pipelineLogs,
  isGenerating,
  activeStageIndex,
  generateError,
  onClearError,
  onGenerate,
  onStyleQuickChange,
  onAspectRatioChange,
  onAuthorUnitChange,
}) => {
  const [topic, setTopic] = useState(projectTopic);
  const [sceneCount, setSceneCount] = useState(
    Math.min(8, Math.max(4, projectSceneCount || 7))
  );
  const [validationError, setValidationError] = useState<string | null>(null);
  const [expandedStages, setExpandedStages] = useState<Record<string, boolean>>({});

  // Sync left form topic & sceneCount whenever user switches presets (P0-3)
  useEffect(() => {
    setTopic(projectTopic);
    setSceneCount(Math.min(8, Math.max(4, projectSceneCount || 7)));
    setValidationError(null);
  }, [projectId, projectTopic, projectSceneCount]);

  const toggleStageDetail = (id: string) => {
    setExpandedStages((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const cleaned = topic.trim();
    if (cleaned.length < 2) {
      setValidationError("请输入至少 2 个字的校园主题描述，或点击下方选题快捷填入。");
      return;
    }
    if (isGenerating) return;
    setValidationError(null);
    onGenerate({
      topic: cleaned,
      style,
      aspect_ratio: aspectRatio,
      scene_count: sceneCount,
      author_unit: authorUnit.trim() || "曲阜师范大学融媒体与网络文化创作团队",
    });
  };

  return (
    <div className="left-stack">
      <form className="panel-card" onSubmit={handleSubmit} noValidate>
        <div className="section-head">
          <h2 className="section-title">
            <Wand2 size={16} strokeWidth={1.75} color="var(--accent-crimson)" />
            自定义主题分镜编排
          </h2>
          <span className="tag">双轨引擎</span>
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="topic-input">
            <span>校园网络文化 / 思政科普主题</span>
            <span className="tag-mono" style={{ fontWeight: 400, color: "var(--text-muted)" }}>
              {topic.length} / 300
            </span>
          </label>
          <textarea
            id="topic-input"
            className="textarea"
            value={topic}
            maxLength={300}
            aria-invalid={Boolean(validationError)}
            onChange={(e) => {
              setTopic(e.target.value);
              if (validationError) setValidationError(null);
              if (generateError) onClearError();
            }}
            placeholder="输入想创作的校园正能量主题，例如：曲园西联星火、乡村支教微课、AI拟声反诈、齐鲁非遗传拓..."
          />
          {validationError && (
            <p className="field-error" role="alert">
              {validationError}
            </p>
          )}
          <div className="chip-row">
            {TOPIC_SUGGESTIONS.map((s) => (
              <button
                key={s.label}
                type="button"
                className="chip"
                onClick={() => {
                  setTopic(s.prompt);
                  setValidationError(null);
                }}
              >
                {s.label}
              </button>
            ))}
          </div>
        </div>

        <div className="field-group">
          <span className="field-label">视觉美学风格（纯代码原创矢量）</span>
          <div className="style-grid">
            {STYLE_OPTIONS.map((opt) => (
              <button
                key={opt.id}
                type="button"
                className={`style-tile ${style === opt.id ? "active" : ""}`}
                onClick={() => onStyleQuickChange(opt.id)}
                aria-pressed={style === opt.id}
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
          <span className="field-label">画幅比例（预览与 1080p 导出同步）</span>
          <div className="ratio-toggle">
            <button
              type="button"
              className={`ratio-btn ${aspectRatio === "16:9" ? "active" : ""}`}
              onClick={() => onAspectRatioChange("16:9")}
              aria-pressed={aspectRatio === "16:9"}
              title="1920×1080 全高清横屏"
            >
              <Monitor size={14} strokeWidth={1.75} />
              16:9 横屏 1080p
            </button>
            <button
              type="button"
              className={`ratio-btn ${aspectRatio === "9:16" ? "active" : ""}`}
              onClick={() => onAspectRatioChange("9:16")}
              aria-pressed={aspectRatio === "9:16"}
              title="1080×1920 竖屏短视频"
            >
              <Smartphone size={14} strokeWidth={1.75} />
              9:16 竖屏 1080p
            </button>
          </div>
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="scene-count-range">
            <span>分镜幕数</span>
            <span className="tag-mono" style={{ color: "var(--accent-crimson)" }}>
              {sceneCount} 幕
            </span>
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
            创作团队 / 申报单位（自动写入留痕报告）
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
          disabled={isGenerating}
        >
          <Bot size={16} strokeWidth={1.75} />
          {isGenerating
            ? `正在执行阶段 ${activeStageIndex + 1} / 3...`
            : "运行三阶段多智能体创作管线"}
        </button>

        {generateError && (
          <div className="inline-error-banner" role="alert">
            <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
              <AlertTriangle size={14} strokeWidth={1.75} color="var(--accent-danger)" />
              {generateError}
            </span>
            <button type="button" className="btn btn-sm" onClick={onClearError}>
              已知悉
            </button>
          </div>
        )}
      </form>

      {/* Transparent 3-stage Multi-Agent Pipeline View (Expandable Audit Details) */}
      <section className="panel-card" aria-label="三阶段多智能体管线透明留痕">
        <div className="section-head">
          <h2 className="section-title">
            <Cpu size={16} strokeWidth={1.75} color="var(--accent-gold)" />
            三阶段多智能体透明管线
          </h2>
          <span className="tag">可审计留痕</span>
        </div>

        <div className="pipeline-steps">
          {DEFAULT_STAGES.map((tpl, idx) => {
            const log = pipelineLogs.find((l) => l.stage_id === tpl.id);
            const isRunning = isGenerating && activeStageIndex === idx;
            const isExpanded = Boolean(expandedStages[tpl.id]);
            const icon =
              idx === 0 ? (
                <ShieldCheck size={14} strokeWidth={1.75} color="var(--accent-jade)" />
              ) : idx === 1 ? (
                <Clapperboard size={14} strokeWidth={1.75} color="var(--accent-gold)" />
              ) : (
                <Cpu size={14} strokeWidth={1.75} color="var(--accent-crimson)" />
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
                  <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                    <span className="tag tag-mono">
                      {isRunning ? (
                        "执行中..."
                      ) : log ? (
                        <>
                          <CheckCircle2 size={11} strokeWidth={1.75} />
                          {log.status === "adjusted" ? "已净化" : "通过"} · {log.duration_ms}ms
                        </>
                      ) : (
                        "就绪"
                      )}
                    </span>
                    <button
                      type="button"
                      className="studio-toast-close"
                      onClick={() => toggleStageDetail(tpl.id)}
                      aria-expanded={isExpanded}
                      aria-label={`展开或收起 ${tpl.name} 审计详情`}
                      title="展开提示词约束与审计细项"
                    >
                      {isExpanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
                    </button>
                  </div>
                </div>
                <p className="stage-summary">{log ? log.summary : tpl.desc}</p>
                {log && log.details.length > 0 && (
                  <ul className="stage-details">
                    {log.details.map((d, di) => (
                      <li key={di}>{d}</li>
                    ))}
                  </ul>
                )}
                {isExpanded && (
                  <div
                    style={{
                      marginTop: 8,
                      paddingTop: 8,
                      borderTop: "1px dashed var(--border-subtle)",
                      fontSize: 11,
                      color: "var(--text-muted)",
                    }}
                  >
                    <strong>提示词与审计机制：</strong>
                    {tpl.promptNote}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
};
