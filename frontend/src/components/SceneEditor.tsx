import React from "react";
import { ArrowLeft, ArrowRight, Clock, Layers, Plus, Trash2 } from "lucide-react";
import type {
  CameraMotion,
  SceneMotif,
  ScenePalette,
  StoryboardProject,
  StoryboardScene,
} from "../types/studio";
import {
  CURATED_PALETTES,
  MOTIF_OPTIONS,
  MOTION_OPTIONS,
} from "../data/presets";
import { SvgSceneRenderer } from "./SvgSceneRenderer";

interface Props {
  project: StoryboardProject;
  activeSceneIndex: number;
  onSelectScene: (idx: number) => void;
  onUpdateScene: (idx: number, patch: Partial<StoryboardScene>) => void;
  onAddScene: () => void;
  onDeleteScene: (idx: number) => void;
  onMoveScene: (idx: number, delta: -1 | 1) => void;
  onCalibrateDurations: () => void;
}

export const SceneEditor: React.FC<Props> = ({
  project,
  activeSceneIndex,
  onSelectScene,
  onUpdateScene,
  onAddScene,
  onDeleteScene,
  onMoveScene,
  onCalibrateDurations,
}) => {
  const scenes = project.scenes;
  const safeIdx = Math.min(activeSceneIndex, Math.max(0, scenes.length - 1));
  const scene = scenes[safeIdx];

  if (!scene) {
    return (
      <section className="panel-card" aria-label="分镜时间轴与实时精修编辑器">
        <div className="empty-stage-box">
          <h3 className="empty-stage-title">尚无可编辑分镜</h3>
          <p className="empty-stage-desc">添加第一幕分镜后，即可逐幕调整旁白台词、构图意象、运镜节奏与东方色板。</p>
          <button type="button" className="btn btn-primary btn-sm" onClick={onAddScene}>
            <Plus size={14} strokeWidth={1.75} />
            新增首幕分镜
          </button>
        </div>
      </section>
    );
  }

  const updatePalette = (patch: Partial<ScenePalette>) => {
    onUpdateScene(safeIdx, {
      palette: { ...scene.palette, ...patch },
    });
  };

  return (
    <section className="panel-card" aria-label="分镜时间轴与实时精修编辑器">
      <div className="section-head">
        <h2 className="section-title">
          <Layers size={16} strokeWidth={1.75} color="var(--accent-gold)" />
          分镜脚本与实时精修工作台
          <span className="tag tag-mono">
            人工修订 {project.compliance.human_edit_count} 次
          </span>
        </h2>

        <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
          <button
            type="button"
            className="btn btn-sm"
            onClick={onCalibrateDurations}
            title="按中文自然播报语速（约 5.8 字/秒 + 1.2s 呼吸停顿）一键校准全片每幕时长"
          >
            <Clock size={13} strokeWidth={1.75} />
            按语速智能校准时长
          </button>
          <button
            type="button"
            className="btn btn-sm"
            onClick={() => onMoveScene(safeIdx, -1)}
            disabled={safeIdx === 0}
            title="前移一幕"
            aria-label="前移一幕"
          >
            <ArrowLeft size={13} strokeWidth={1.75} />
          </button>
          <button
            type="button"
            className="btn btn-sm"
            onClick={() => onMoveScene(safeIdx, 1)}
            disabled={safeIdx === scenes.length - 1}
            title="后移一幕"
            aria-label="后移一幕"
          >
            <ArrowRight size={13} strokeWidth={1.75} />
          </button>
          <button
            type="button"
            className="btn btn-sm btn-gold"
            onClick={onAddScene}
            disabled={scenes.length >= 10}
          >
            <Plus size={13} strokeWidth={1.75} />
            新增分镜
          </button>
          <button
            type="button"
            className="btn btn-sm"
            onClick={() => onDeleteScene(safeIdx)}
            disabled={scenes.length <= 2}
            title="删除当前分镜"
            aria-label="删除当前分镜"
          >
            <Trash2 size={13} strokeWidth={1.75} />
          </button>
        </div>
      </div>

      {/* Horizontal Filmstrip Storyboard Thumbnail Strip */}
      <div className="scene-strip">
        {scenes.map((sc, idx) => (
          <button
            key={sc.id}
            type="button"
            className={`scene-card-mini ${idx === safeIdx ? "active" : ""}`}
            onClick={() => onSelectScene(idx)}
            aria-pressed={idx === safeIdx}
          >
            <div className="scene-mini-svg">
              <SvgSceneRenderer
                scene={sc}
                style={project.style}
                aspectRatio="16:9"
                animate={false}
              />
            </div>
            <div
              className="tag-mono"
              style={{
                display: "flex",
                justifyContent: "space-between",
                fontSize: 11,
                color: idx === safeIdx ? "var(--accent-crimson)" : "var(--accent-gold)",
              }}
            >
              <span>
                {String(idx + 1).padStart(2, "0")} / {String(scenes.length).padStart(2, "0")}
              </span>
              <span>{sc.duration_sec.toFixed(1)}s</span>
            </div>
            <div
              style={{
                fontSize: 12,
                fontWeight: 600,
                whiteSpace: "nowrap",
                overflow: "hidden",
                textOverflow: "ellipsis",
              }}
            >
              {sc.title}
            </div>
          </button>
        ))}
      </div>

      {/* Live Inspector for Current Scene */}
      <div className="scene-editor-grid">
        <div className="field-group" style={{ marginBottom: 0 }}>
          <label className="field-label" htmlFor="scene-chapter">
            幕次章节标签
          </label>
          <input
            id="scene-chapter"
            className="input"
            value={scene.chapter}
            onChange={(e) => onUpdateScene(safeIdx, { chapter: e.target.value })}
          />
        </div>

        <div className="field-group" style={{ marginBottom: 0 }}>
          <label className="field-label" htmlFor="scene-title">
            分镜画面标题（实时刷新舞台）
          </label>
          <input
            id="scene-title"
            className="input"
            value={scene.title}
            onChange={(e) => onUpdateScene(safeIdx, { title: e.target.value })}
          />
        </div>

        <div
          className="field-group"
          style={{ gridColumn: "1 / -1", marginBottom: 0 }}
        >
          <label className="field-label" htmlFor="scene-narration">
            <span>中文旁白字幕（同步驱动配音与 SRT 时间轴）</span>
            <span className="tag-mono" style={{ color: "var(--text-muted)", fontWeight: 400 }}>
              {scene.narration.length} 字
            </span>
          </label>
          <textarea
            id="scene-narration"
            className="textarea"
            style={{ minHeight: 62 }}
            value={scene.narration}
            onChange={(e) => onUpdateScene(safeIdx, { narration: e.target.value })}
          />
        </div>

        <div className="field-group" style={{ marginBottom: 0 }}>
          <label className="field-label" htmlFor="scene-motif">
            核心原创矢量视觉意象
          </label>
          <select
            id="scene-motif"
            className="select"
            value={scene.motif}
            onChange={(e) =>
              onUpdateScene(safeIdx, { motif: e.target.value as SceneMotif })
            }
          >
            {MOTIF_OPTIONS.map((m) => (
              <option key={m.id} value={m.id}>
                [{m.group}] {m.label}
              </option>
            ))}
          </select>
        </div>

        <div className="field-group" style={{ marginBottom: 0 }}>
          <label className="field-label" htmlFor="scene-motion">
            Ken Burns 运镜方式
          </label>
          <select
            id="scene-motion"
            className="select"
            value={scene.camera_motion}
            onChange={(e) =>
              onUpdateScene(safeIdx, {
                camera_motion: e.target.value as CameraMotion,
              })
            }
          >
            {MOTION_OPTIONS.map((m) => (
              <option key={m.id} value={m.id}>
                {m.label}
              </option>
            ))}
          </select>
        </div>

        <div className="field-group" style={{ marginBottom: 0 }}>
          <label className="field-label" htmlFor="scene-duration">
            <span>镜头停留时长</span>
            <span className="tag-mono" style={{ color: "var(--accent-crimson)" }}>
              {scene.duration_sec.toFixed(1)} 秒
            </span>
          </label>
          <input
            id="scene-duration"
            type="range"
            min={2.5}
            max={12}
            step={0.5}
            value={scene.duration_sec}
            onChange={(e) =>
              onUpdateScene(safeIdx, { duration_sec: Number(e.target.value) })
            }
          />
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 110px",
            gap: 8,
          }}
        >
          <div className="field-group" style={{ marginBottom: 0 }}>
            <label className="field-label" htmlFor="scene-mood">
              画面氛围气质
            </label>
            <input
              id="scene-mood"
              className="input"
              value={scene.mood}
              onChange={(e) => onUpdateScene(safeIdx, { mood: e.target.value })}
            />
          </div>
          <div className="field-group" style={{ marginBottom: 0 }}>
            <label className="field-label" htmlFor="scene-seal">
              朱砂篆印
            </label>
            <input
              id="scene-seal"
              className="input"
              maxLength={4}
              value={scene.seal_text}
              onChange={(e) =>
                onUpdateScene(safeIdx, { seal_text: e.target.value })
              }
            />
          </div>
        </div>

        {/* Palette Mood Switcher */}
        <div
          className="field-group"
          style={{ gridColumn: "1 / -1", marginBottom: 0 }}
        >
          <span className="field-label">东方色板预设与自定义主色</span>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 10,
              flexWrap: "wrap",
            }}
          >
            <div className="chip-row">
              {CURATED_PALETTES.map((cp) => (
                <button
                  key={cp.name}
                  type="button"
                  className="chip"
                  onClick={() => onUpdateScene(safeIdx, { palette: cp.palette })}
                >
                  <span
                    style={{
                      display: "inline-block",
                      width: 9,
                      height: 9,
                      borderRadius: 2,
                      background: cp.palette.accent,
                      marginRight: 5,
                    }}
                  />
                  {cp.name}
                </button>
              ))}
            </div>
            <div style={{ display: "flex", gap: 8, alignItems: "center", fontSize: 12 }}>
              <label>
                底色{" "}
                <input
                  type="color"
                  value={scene.palette.bg_primary}
                  onChange={(e) => updatePalette({ bg_primary: e.target.value })}
                />
              </label>
              <label>
                主色{" "}
                <input
                  type="color"
                  value={scene.palette.accent}
                  onChange={(e) => updatePalette({ accent: e.target.value })}
                />
              </label>
              <label>
                高光{" "}
                <input
                  type="color"
                  value={scene.palette.highlight}
                  onChange={(e) => updatePalette({ highlight: e.target.value })}
                />
              </label>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
