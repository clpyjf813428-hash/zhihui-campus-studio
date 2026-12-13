import React from "react";
import { Clapperboard } from "lucide-react";
import type { StoryboardProject } from "../types/studio";
import { STYLE_OPTIONS } from "../data/presets";
import { SvgSceneRenderer } from "./SvgSceneRenderer";

interface Props {
  presets: StoryboardProject[];
  activePresetId?: string | null;
  onSelectPreset: (preset: StoryboardProject) => void;
}

export const PresetGallery: React.FC<Props> = ({
  presets,
  activePresetId,
  onSelectPreset,
}) => {
  return (
    <section className="panel-card" aria-label="高校网络育人专题预设片库">
      <div className="section-head" style={{ marginBottom: 10 }}>
        <h2 className="section-title">
          <Clapperboard size={16} strokeWidth={1.75} color="var(--accent-crimson)" />
          四大高校网络育人精品专题片库
        </h2>
        <span style={{ fontSize: 12, color: "var(--text-muted)" }}>
          点击载入 7 幕原创矢量分镜工程，无需密钥即可放映并导出 1080p MP4
        </span>
      </div>

      <div className="preset-grid">
        {presets.map((preset, idx) => {
          const isActive = preset.preset_id && preset.preset_id === activePresetId;
          const styleLabel =
            STYLE_OPTIONS.find((s) => s.id === preset.style)?.label || preset.style;
          const coverScene = preset.scenes[0];
          const reelCode = `REEL ${String(idx + 1).padStart(2, "0")}`;
          return (
            <button
              key={preset.project_id}
              type="button"
              className={`preset-card ${isActive ? "active" : ""}`}
              onClick={() => onSelectPreset(preset)}
              aria-pressed={Boolean(isActive)}
            >
              <span className="preset-reel-num">{reelCode}</span>
              <div className="preset-thumb">
                {coverScene && (
                  <SvgSceneRenderer
                    scene={coverScene}
                    style={preset.style}
                    aspectRatio="16:9"
                    animate={false}
                  />
                )}
              </div>
              <div className="preset-meta">
                <div className="preset-name">{preset.title}</div>
                <div className="preset-desc">{preset.subtitle}</div>
                <div className="chip-row">
                  <span className="tag tag-crimson">{preset.theme_category}</span>
                  <span className="tag">{styleLabel}</span>
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </section>
  );
};
