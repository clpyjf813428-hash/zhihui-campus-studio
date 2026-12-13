import React from "react";
import { Sparkles } from "lucide-react";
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
    <section className="panel-card" aria-label="高校网络育人专题预设">
      <div className="section-head" style={{ marginBottom: 10 }}>
        <h2 className="section-title">
          <Sparkles size={16} color="var(--accent-gold)" />
          四大高校网络育人精品专题预设
        </h2>
        <span style={{ fontSize: 12, color: "var(--text-muted)" }}>
          点击一键载入完整 6–8 幕矢量漫剧工程 · 零密钥即可全流程体验与导出 1080p 成片
        </span>
      </div>

      <div className="preset-grid">
        {presets.map((preset) => {
          const isActive = preset.preset_id && preset.preset_id === activePresetId;
          const styleLabel =
            STYLE_OPTIONS.find((s) => s.id === preset.style)?.label || preset.style;
          const coverScene = preset.scenes[0];
          return (
            <button
              key={preset.project_id}
              type="button"
              className={`preset-card ${isActive ? "active" : ""}`}
              onClick={() => onSelectPreset(preset)}
            >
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
