import React, { useEffect, useRef, useState } from "react";
import {
  Monitor,
  Pause,
  Play,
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
  onSelectScene: (idx: number) => void;
  onAspectRatioChange: (ratio: AspectRatio) => void;
}

function formatClock(sec: number): string {
  const s = Math.max(0, sec);
  const mins = Math.floor(s / 60);
  const rem = s % 60;
  return `${String(mins).padStart(2, "0")}:${rem.toFixed(1).padStart(4, "0")}`;
}

export const CinemaStage: React.FC<Props> = ({
  project,
  activeSceneIndex,
  onSelectScene,
  onAspectRatioChange,
}) => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [sceneElapsed, setSceneElapsed] = useState(0);
  const [voicePreview, setVoicePreview] = useState(false);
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

  // Reset elapsed when project or selected scene changes manually
  useEffect(() => {
    setSceneElapsed(0);
    lastTsRef.current = null;
  }, [project.project_id, safeIndex]);

  // Optional browser Web Speech preview when playing
  useEffect(() => {
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    if (isPlaying && voicePreview && currentScene) {
      const utter = new SpeechSynthesisUtterance(currentScene.narration);
      utter.lang = "zh-CN";
      utter.rate = 1.05;
      window.speechSynthesis.speak(utter);
    }
    return () => {
      if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, [isPlaying, voicePreview, safeIndex, project.project_id]);

  // Smooth RAF playback clock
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

  if (!currentScene) return null;

  const isLightScene = project.style === "ink-scroll";

  return (
    <section className="panel-card cinema-wrap" aria-label="交互式矢量动效放映厅">
      <div className="section-head" style={{ marginBottom: 4 }}>
        <div>
          <h2 className="section-title">
            {project.title}
            <span className="tag">{project.theme_category}</span>
            <span className="tag tag-crimson">
              第 {currentScene.index} / {scenes.length} 幕
            </span>
          </h2>
          <div style={{ fontSize: 12, color: "var(--text-muted)", marginTop: 2 }}>
            {project.subtitle} · 实时 SVG 矢量运镜预览（导出 1080p MP4 同步嵌入显式 AI 标识与中文字幕）
          </div>
        </div>

        <div className="header-actions">
          <button
            type="button"
            className={`btn btn-sm ${project.aspect_ratio === "16:9" ? "btn-gold" : ""}`}
            onClick={() => onAspectRatioChange("16:9")}
          >
            <Monitor size={13} />
            16:9
          </button>
          <button
            type="button"
            className={`btn btn-sm ${project.aspect_ratio === "9:16" ? "btn-gold" : ""}`}
            onClick={() => onAspectRatioChange("9:16")}
          >
            <Smartphone size={13} />
            9:16
          </button>
        </div>
      </div>

      <div className="cinema-viewport-shell">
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

          {/* Editorial Top-Left Seal & Chapter Header */}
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
                    ? "0 1px 2px rgba(255,250,240,0.85)"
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
                    ? "0 1px 3px rgba(255,250,240,0.9)"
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

          {/* Synchronized Bottom Chinese Subtitles */}
          <div className="cinema-subtitle-bar">
            <span
              className="cinema-subtitle-accent"
              style={{ background: currentScene.palette.highlight }}
            />
            {currentScene.narration}
          </div>
        </div>
      </div>

      {/* Multi-Segment Scrubbable Timeline & Transport Bar */}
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
                className="timeline-seg"
                style={{ flexGrow: sc.duration_sec }}
                title={`第 ${sc.index} 幕：${sc.title}（${sc.duration_sec}s）`}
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
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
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
              {isPlaying ? <Pause size={14} /> : <Play size={14} />}
              {isPlaying ? "暂停放映" : "播放预览"}
            </button>

            <button
              type="button"
              className="btn btn-sm"
              onClick={() => onSelectScene(Math.max(0, safeIndex - 1))}
              disabled={safeIndex === 0}
              title="上一幕"
            >
              <SkipBack size={14} />
            </button>

            <button
              type="button"
              className="btn btn-sm"
              onClick={() =>
                onSelectScene(Math.min(scenes.length - 1, safeIndex + 1))
              }
              disabled={safeIndex === scenes.length - 1}
              title="下一幕"
            >
              <SkipForward size={14} />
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
            >
              <RotateCcw size={13} />
            </button>

            <button
              type="button"
              className={`btn btn-sm ${voicePreview ? "btn-gold" : ""}`}
              onClick={() => setVoicePreview((v) => !v)}
              title="开启或关闭浏览器本地朗读试听（导出 MP4 使用服务端 Edge-TTS 中文配音）"
            >
              {voicePreview ? <Volume2 size={14} /> : <VolumeX size={14} />}
              {voicePreview ? "朗读试听：开" : "朗读试听：关"}
            </button>
          </div>

          <div className="timecode">
            {formatClock(globalElapsed)} / {formatClock(totalDuration)} · 运镜：
            {currentScene.camera_motion} · 情绪：{currentScene.mood}
          </div>
        </div>
      </div>
    </section>
  );
};
