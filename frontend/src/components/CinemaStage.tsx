import React, { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  Film,
  Monitor,
  Pause,
  Play,
  Plus,
  RotateCcw,
  SkipBack,
  SkipForward,
  Smartphone,
  Volume2,
  VolumeX,
} from "lucide-react";
import type { AspectRatio, StoryboardProject } from "../types/studio";
import { SvgSceneRenderer } from "./SvgSceneRenderer";

interface Props {
  project: StoryboardProject;
  activeSceneIndex: number;
  isGenerating?: boolean;
  activeStageIndex?: number;
  onSelectScene: (idx: number) => void;
  onAspectRatioChange: (ratio: AspectRatio) => void;
  onLoadDefaultPreset?: () => void;
  onAddScene?: () => void;
}

const STAGE_LABELS = [
  "阶段 1 / 3：网信合规与导向审核 Agent 校验中...",
  "阶段 2 / 3：分镜与视觉导演 Agent 规划构图中...",
  "阶段 3 / 3：矢量动效与字幕节奏编译 Agent 封装中...",
];

function formatClock(sec: number): string {
  const s = Math.max(0, sec);
  const mins = Math.floor(s / 60);
  const rem = s % 60;
  return `${String(mins).padStart(2, "0")}:${rem.toFixed(1).padStart(4, "0")}`;
}

export const CinemaStage: React.FC<Props> = ({
  project,
  activeSceneIndex,
  isGenerating = false,
  activeStageIndex = 0,
  onSelectScene,
  onAspectRatioChange,
  onLoadDefaultPreset,
  onAddScene,
}) => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [sceneElapsed, setSceneElapsed] = useState(0);
  const [voicePreview, setVoicePreview] = useState(false);
  const [playbackNotice, setPlaybackNotice] = useState<string | null>(null);
  const rafRef = useRef<number | null>(null);
  const lastTsRef = useRef<number | null>(null);

  const scenes = project.scenes;
  const safeIndex = Math.min(activeSceneIndex, Math.max(0, scenes.length - 1));
  const currentScene = scenes[safeIndex];

  const totalDuration = scenes.reduce((acc, s) => acc + s.duration_sec, 0);
  const elapsedBeforeCurrent = scenes
    .slice(0, safeIndex)
    .reduce((acc, s) => acc + s.duration_sec, 0);
  const globalElapsed = Math.min(totalDuration, elapsedBeforeCurrent + sceneElapsed);

  useEffect(() => {
    setSceneElapsed(0);
    lastTsRef.current = null;
  }, [project.project_id, safeIndex]);

  useEffect(() => {
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    if (isPlaying && voicePreview && currentScene) {
      try {
        const utter = new SpeechSynthesisUtterance(currentScene.narration);
        utter.lang = "zh-CN";
        utter.rate = 1.04;
        utter.onerror = () => {
          setPlaybackNotice("浏览器本地语音朗读暂不可用，导出 1080p MP4 将自动使用服务端 Edge-TTS 或五声调和声配乐轨。");
        };
        window.speechSynthesis.speak(utter);
      } catch {
        setPlaybackNotice("当前浏览器未启用语音合成，可静音预览或直接导出 MP4。");
      }
    }
    return () => {
      if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, [isPlaying, voicePreview, safeIndex, project.project_id, currentScene]);

  useEffect(() => {
    if (!isPlaying || !currentScene) {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      lastTsRef.current = null;
      return;
    }

    const tick = (ts: number) => {
      if (lastTsRef.current === null) {
        lastTsRef.current = ts;
      }
      const dt = (ts - lastTsRef.current) / 1000;
      lastTsRef.current = ts;

      setSceneElapsed((prev) => {
        const next = prev + dt;
        if (next >= currentScene.duration_sec) {
          if (safeIndex + 1 < scenes.length) {
            onSelectScene(safeIndex + 1);
            return 0;
          }
          setIsPlaying(false);
          return currentScene.duration_sec;
        }
        return next;
      });
      rafRef.current = requestAnimationFrame(tick);
    };

    rafRef.current = requestAnimationFrame(tick);
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [isPlaying, currentScene, safeIndex, scenes.length, onSelectScene]);

  const handleToggleVoice = () => {
    if (!("speechSynthesis" in window)) {
      setPlaybackNotice("当前浏览器不支持 Web Speech 朗读试听，导出 MP4 时服务端会自动合成配音或五声调和声轨。");
      return;
    }
    setPlaybackNotice(null);
    setVoicePreview((v) => !v);
  };

  // Explicit Empty State (Anti-Slop: guides user how to populate)
  if (!currentScene) {
    return (
      <section className="panel-card cinema-wrap" aria-label="交互式矢量动效放映厅">
        <div className="empty-stage-box">
          <Film size={28} strokeWidth={1.75} color="var(--accent-crimson)" />
          <h2 className="empty-stage-title">当前工程尚无分镜画幅</h2>
          <p className="empty-stage-desc">
            可一键载入四大高校网络育人精品专题，或手动新增首幕分镜开始矢量漫剧编排。
          </p>
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
            {onLoadDefaultPreset && (
              <button
                type="button"
                className="btn btn-primary btn-sm"
                onClick={onLoadDefaultPreset}
              >
                载入《声纹迷局》专题
              </button>
            )}
            {onAddScene && (
              <button type="button" className="btn btn-sm" onClick={onAddScene}>
                <Plus size={14} strokeWidth={1.75} />
                新增首幕分镜
              </button>
            )}
          </div>
        </div>
      </section>
    );
  }

  const isLightScene = project.style === "ink-scroll";
  const sceneNumLabel = `${String(safeIndex + 1).padStart(2, "0")} / ${String(scenes.length).padStart(2, "0")}`;

  return (
    <section className="panel-card cinema-wrap" aria-label="交互式矢量动效放映厅">
      <div className="section-head" style={{ marginBottom: 4 }}>
        <div>
          <h2 className="section-title">
            {project.title}
            <span className="tag">{project.theme_category}</span>
            <span className="tag tag-crimson tag-mono">
              第 {sceneNumLabel} 幕
            </span>
          </h2>
          <div style={{ fontSize: 12, color: "var(--text-muted)", marginTop: 2 }}>
            {project.subtitle} · 矢量运镜实时审片台（导出 1080p MP4 同步烧录显式 AI 标识与精确幕次字幕）
          </div>
        </div>

        <div className="header-actions">
          <button
            type="button"
            className={`btn btn-sm ${project.aspect_ratio === "16:9" ? "btn-gold" : ""}`}
            onClick={() => onAspectRatioChange("16:9")}
            aria-pressed={project.aspect_ratio === "16:9"}
          >
            <Monitor size={13} strokeWidth={1.75} />
            16:9
          </button>
          <button
            type="button"
            className={`btn btn-sm ${project.aspect_ratio === "9:16" ? "btn-gold" : ""}`}
            onClick={() => onAspectRatioChange("9:16")}
            aria-pressed={project.aspect_ratio === "9:16"}
          >
            <Smartphone size={13} strokeWidth={1.75} />
            9:16
          </button>
        </div>
      </div>

      {/* Signature Element: Filmstrip Timeline Frame (胶片时间轴画框) */}
      <div className="cinema-viewport-shell">
        <div className="filmstrip-sprockets" aria-hidden="true">
          <span className="filmstrip-meta-code">ZHIHUI · 35MM</span>
          <div style={{ display: "flex", gap: 14, flex: 1, justifyContent: "center", overflow: "hidden" }}>
            {Array.from({ length: 12 }, (_, idx) => (
              <span key={idx} className="filmstrip-hole" />
            ))}
          </div>
          <span className="filmstrip-meta-code">
            {project.aspect_ratio === "16:9" ? "1920×1080" : "1080×1920"} · {sceneNumLabel}
          </span>
        </div>

        <div
          className={`cinema-frame ${
            project.aspect_ratio === "16:9" ? "ratio-16-9" : "ratio-9-16"
          }`}
        >
          {/* Animated Ken Burns SVG Layer */}
          <div
            key={`${project.project_id}-${currentScene.id}-${currentScene.camera_motion}-${isPlaying}`}
            className={`cinema-svg-layer ${
              isPlaying ? `playing motion-${currentScene.camera_motion}` : ""
            }`}
            style={
              {
                "--scene-dur": `${currentScene.duration_sec}s`,
              } as React.CSSProperties
            }
          >
            <SvgSceneRenderer
              scene={currentScene}
              style={project.style}
              aspectRatio={project.aspect_ratio}
              animate={true}
            />
          </div>

          {/* Editorial Top-Left Cinnabar Seal & Chapter Header */}
          <div className="cinema-title-overlay">
            <div
              className="cinema-seal-box"
              style={{
                background: currentScene.palette.accent,
                border: `1.5px solid ${currentScene.palette.highlight}`,
              }}
            >
              {(currentScene.seal_text || "智绘").slice(0, 2)}
            </div>
            <div>
              <div
                className="cinema-chapter"
                style={{
                  color: isLightScene
                    ? currentScene.palette.accent
                    : currentScene.palette.highlight,
                  textShadow: isLightScene
                    ? "0 1px 2px rgba(255,250,240,0.88)"
                    : undefined,
                }}
              >
                {currentScene.chapter}
              </div>
              <div
                className="cinema-scene-title"
                style={{
                  color: currentScene.palette.ink,
                  textShadow: isLightScene
                    ? "0 1px 3px rgba(255,250,240,0.92)"
                    : undefined,
                }}
              >
                {currentScene.title}
              </div>
            </div>
          </div>

          {/* Mandatory Visible AI Compliance Badge */}
          <div className="cinema-ai-badge" data-testid="ai-compliance-badge">
            <span className="cinema-ai-dot" />
            <span>{project.compliance.visible_label}</span>
          </div>

          {/* Synchronized Bottom Chinese Subtitles + Calibrated Scene Counter */}
          <div className="cinema-subtitle-bar">
            <span
              className="cinema-subtitle-accent"
              style={{ background: currentScene.palette.highlight }}
            />
            <span className="cinema-subtitle-counter">{sceneNumLabel}</span>
            {currentScene.narration}
          </div>

          {/* Real-Shape Generation Skeleton Overlay (Anti-Slop Loading State) */}
          {isGenerating && (
            <div
              className="cinema-skeleton-overlay"
              role="status"
              aria-live="polite"
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
                  <div className="skeleton-block" style={{ width: 38, height: 38 }} />
                  <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                    <div className="skeleton-block" style={{ width: 120, height: 12 }} />
                    <div className="skeleton-block" style={{ width: 210, height: 18 }} />
                  </div>
                </div>
                <div className="skeleton-block" style={{ width: 180, height: 24, borderRadius: 999 }} />
              </div>

              <div style={{ textAlign: "center", padding: "0 20px" }}>
                <div
                  style={{
                    fontFamily: "var(--font-serif)",
                    fontSize: 16,
                    color: "#f4efe6",
                    marginBottom: 8,
                  }}
                >
                  {STAGE_LABELS[Math.min(activeStageIndex, STAGE_LABELS.length - 1)]}
                </div>
                <div
                  className="skeleton-block"
                  style={{ width: "62%", height: 8, margin: "0 auto" }}
                />
              </div>

              <div className="skeleton-block" style={{ width: "90%", height: 52, margin: "0 auto" }} />
            </div>
          )}
        </div>

        <div className="filmstrip-sprockets bottom" aria-hidden="true">
          <span className="filmstrip-meta-code">MOTIF · {currentScene.motif.toUpperCase()}</span>
          <div style={{ display: "flex", gap: 14, flex: 1, justifyContent: "center", overflow: "hidden" }}>
            {Array.from({ length: 12 }, (_, idx) => (
              <span key={idx} className="filmstrip-hole" />
            ))}
          </div>
          <span className="filmstrip-meta-code">CAM · {currentScene.camera_motion.toUpperCase()}</span>
        </div>
      </div>

      {/* Multi-Segment Scrubbable Film Timeline & Transport Bar */}
      <div className="transport-bar">
        <div className="timeline-track" role="group" aria-label="分镜时间轴">
          {scenes.map((sc, idx) => {
            const pct =
              idx < safeIndex
                ? 100
                : idx > safeIndex
                  ? 0
                  : Math.min(100, (sceneElapsed / sc.duration_sec) * 100);
            return (
              <div
                key={sc.id}
                className={`timeline-seg ${idx === safeIndex ? "active" : ""}`}
                style={{ flexGrow: sc.duration_sec }}
                title={`第 ${idx + 1} 幕：${sc.title}（${sc.duration_sec}s）`}
                onClick={(e) => {
                  const rect = e.currentTarget.getBoundingClientRect();
                  const ratio = Math.max(
                    0,
                    Math.min(1, (e.clientX - rect.left) / rect.width)
                  );
                  onSelectScene(idx);
                  setSceneElapsed(ratio * sc.duration_sec);
                }}
              >
                <div className="timeline-seg-fill" style={{ width: `${pct}%` }} />
              </div>
            );
          })}
        </div>

        <div className="transport-controls">
          <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={() => {
                if (
                  !isPlaying &&
                  safeIndex === scenes.length - 1 &&
                  sceneElapsed >= currentScene.duration_sec - 0.1
                ) {
                  onSelectScene(0);
                  setSceneElapsed(0);
                }
                setIsPlaying((v) => !v);
              }}
            >
              {isPlaying ? (
                <Pause size={14} strokeWidth={1.75} />
              ) : (
                <Play size={14} strokeWidth={1.75} />
              )}
              {isPlaying ? "暂停放映" : "播放预览"}
            </button>

            <button
              type="button"
              className="btn btn-sm"
              onClick={() => onSelectScene(Math.max(0, safeIndex - 1))}
              disabled={safeIndex === 0}
              title="上一幕"
              aria-label="上一幕"
            >
              <SkipBack size={14} strokeWidth={1.75} />
            </button>

            <button
              type="button"
              className="btn btn-sm"
              onClick={() =>
                onSelectScene(Math.min(scenes.length - 1, safeIndex + 1))
              }
              disabled={safeIndex === scenes.length - 1}
              title="下一幕"
              aria-label="下一幕"
            >
              <SkipForward size={14} strokeWidth={1.75} />
            </button>

            <button
              type="button"
              className="btn btn-sm"
              onClick={() => {
                setIsPlaying(false);
                onSelectScene(0);
                setSceneElapsed(0);
              }}
              title="回到片头"
              aria-label="回到片头"
            >
              <RotateCcw size={13} strokeWidth={1.75} />
            </button>

            <button
              type="button"
              className={`btn btn-sm ${voicePreview ? "btn-gold" : ""}`}
              onClick={handleToggleVoice}
              title="开启或关闭浏览器本地朗读试听（导出 MP4 使用服务端 Edge-TTS 中文配音）"
            >
              {voicePreview ? (
                <Volume2 size={14} strokeWidth={1.75} />
              ) : (
                <VolumeX size={14} strokeWidth={1.75} />
              )}
              {voicePreview ? "朗读试听：开" : "朗读试听：关"}
            </button>
          </div>

          <div className="timecode">
            {formatClock(globalElapsed)} / {formatClock(totalDuration)} · 运镜：
            {currentScene.camera_motion} · 情绪：{currentScene.mood}
          </div>
        </div>

        {playbackNotice && (
          <div className="inline-notice-banner" role="status">
            <AlertTriangle
              size={13}
              strokeWidth={1.75}
              style={{ verticalAlign: "-2px", marginRight: 6 }}
            />
            {playbackNotice}
          </div>
        )}
      </div>
    </section>
  );
};
