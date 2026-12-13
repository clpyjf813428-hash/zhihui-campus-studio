import { useCallback, useEffect, useState } from "react";
import type {
  AspectRatio,
  HealthResponse,
  StoryboardProject,
  StoryboardScene,
  VisualStyle,
} from "./types/studio";
import {
  fetchHealth,
  fetchPresets,
  generateStoryboard,
} from "./api/client";
import { STATIC_FALLBACK_PRESETS } from "./data/presets";
import { HeaderBar } from "./components/HeaderBar";
import { PresetGallery } from "./components/PresetGallery";
import { GeneratorPanel } from "./components/GeneratorPanel";
import { CinemaStage } from "./components/CinemaStage";
import { SceneEditor } from "./components/SceneEditor";
import { ExportPanel } from "./components/ExportPanel";
import { ComplianceDrawer } from "./components/ComplianceDrawer";
import { LlmConfigModal } from "./components/LlmConfigModal";

export function App() {
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [backendAvailable, setBackendAvailable] = useState(false);
  const [presets, setPresets] = useState<StoryboardProject[]>(
    STATIC_FALLBACK_PRESETS
  );
  const [project, setProject] = useState<StoryboardProject>(
    STATIC_FALLBACK_PRESETS[0]
  );
  const [activeSceneIndex, setActiveSceneIndex] = useState(0);

  const [isGenerating, setIsGenerating] = useState(false);
  const [activeStageIndex, setActiveStageIndex] = useState(0);
  const [llmModalOpen, setLlmModalOpen] = useState(false);
  const [complianceOpen, setComplianceOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    window.setTimeout(() => {
      setToast((cur) => (cur === msg ? null : cur));
    }, 3600);
  }, []);

  const refreshHealth = useCallback(async () => {
    try {
      const h = await fetchHealth();
      setHealth(h);
      setBackendAvailable(true);
    } catch {
      setBackendAvailable(false);
    }
  }, []);

  useEffect(() => {
    refreshHealth();
    fetchPresets()
      .then((list) => {
        if (list.length > 0) {
          setPresets(list);
          setProject(list[0]);
          setActiveSceneIndex(0);
        }
      })
      .catch(() => {
        // Stay cleanly on static demo presets
      });
  }, [refreshHealth]);

  const handleSelectPreset = (preset: StoryboardProject) => {
    // Deep clone so user edits never mutate cached preset template
    setProject(JSON.parse(JSON.stringify(preset)));
    setActiveSceneIndex(0);
    showToast(`已载入精品专题：${preset.title}`);
  };

  const handleGenerate = async (params: {
    topic: string;
    style: VisualStyle;
    aspect_ratio: AspectRatio;
    scene_count: number;
    author_unit: string;
  }) => {
    setIsGenerating(true);
    setActiveStageIndex(0);

    const t1 = window.setTimeout(() => setActiveStageIndex(1), 450);
    const t2 = window.setTimeout(() => setActiveStageIndex(2), 1150);

    try {
      const generated = await generateStoryboard(params);
      setProject(generated);
      setActiveSceneIndex(0);
      showToast(
        `多智能体管线已完成：${generated.title}（${generated.scenes.length} 幕）`
      );
    } catch (err) {
      showToast(
        err instanceof Error
          ? `生成失败：${err.message}`
          : "当前为离线静态模式，请启动后端服务以调用管线"
      );
    } finally {
      window.clearTimeout(t1);
      window.clearTimeout(t2);
      setIsGenerating(false);
    }
  };

  const handleUpdateScene = (
    idx: number,
    patch: Partial<StoryboardScene>
  ) => {
    setProject((prev) => {
      const nextScenes = prev.scenes.map((s, i) =>
        i === idx ? { ...s, ...patch } : s
      );
      return {
        ...prev,
        scenes: nextScenes,
        compliance: {
          ...prev.compliance,
          human_edit_count: prev.compliance.human_edit_count + 1,
        },
      };
    });
  };

  const handleAddScene = () => {
    setProject((prev) => {
      const base = prev.scenes[prev.scenes.length - 1];
      const nextIndex = prev.scenes.length + 1;
      const newScene: StoryboardScene = {
        id: `custom-${Date.now()}`,
        index: nextIndex,
        chapter: `第${nextIndex}幕 · 新篇`,
        title: "青春接力，续写时代华章",
        narration:
          "在数字时代与人文精神的交汇点，高校学子用原创影像传递清朗向上的青春力量。",
        visual_cue: "主体意象居中明亮呈现，东方光影柔和铺展。",
        motif: base?.motif || "starry-lantern",
        camera_motion: "zoom-in",
        duration_sec: 5.0,
        mood: "清朗昂扬",
        seal_text: "新篇",
        palette: base?.palette || {
          bg_primary: "#12232E",
          bg_secondary: "#214252",
          accent: "#D9533B",
          highlight: "#F2C572",
          ink: "#FAF3E3",
        },
      };
      return {
        ...prev,
        scenes: [...prev.scenes, newScene],
        compliance: {
          ...prev.compliance,
          human_edit_count: prev.compliance.human_edit_count + 1,
        },
      };
    });
    setActiveSceneIndex(project.scenes.length);
  };

  const handleDeleteScene = (idx: number) => {
    if (project.scenes.length <= 2) return;
    setProject((prev) => {
      const filtered = prev.scenes
        .filter((_, i) => i !== idx)
        .map((s, newI) => ({ ...s, index: newI + 1 }));
      return {
        ...prev,
        scenes: filtered,
        compliance: {
          ...prev.compliance,
          human_edit_count: prev.compliance.human_edit_count + 1,
        },
      };
    });
    setActiveSceneIndex((cur) => Math.max(0, Math.min(cur, project.scenes.length - 2)));
  };

  const handleMoveScene = (idx: number, delta: -1 | 1) => {
    const target = idx + delta;
    if (target < 0 || target >= project.scenes.length) return;
    setProject((prev) => {
      const copy = [...prev.scenes];
      const [moved] = copy.splice(idx, 1);
      copy.splice(target, 0, moved);
      const reindexed = copy.map((s, i) => ({ ...s, index: i + 1 }));
      return {
        ...prev,
        scenes: reindexed,
        compliance: {
          ...prev.compliance,
          human_edit_count: prev.compliance.human_edit_count + 1,
        },
      };
    });
    setActiveSceneIndex(target);
  };

  const handleStyleQuickChange = (nextStyle: VisualStyle) => {
    setProject((prev) => ({
      ...prev,
      style: nextStyle,
      compliance: {
        ...prev.compliance,
        human_edit_count: prev.compliance.human_edit_count + 1,
      },
    }));
  };

  const handleAspectRatioChange = (nextRatio: AspectRatio) => {
    setProject((prev) => ({
      ...prev,
      aspect_ratio: nextRatio,
    }));
  };

  const handleAuthorUnitChange = (unit: string) => {
    setProject((prev) => ({
      ...prev,
      author_unit: unit,
    }));
  };

  return (
    <div className="studio-shell">
      <HeaderBar
        theme={theme}
        onToggleTheme={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
        health={health}
        onOpenLlmModal={() => setLlmModalOpen(true)}
        onOpenCompliance={() => setComplianceOpen(true)}
      />

      <main className="studio-main">
        <PresetGallery
          presets={presets}
          activePresetId={project.preset_id}
          onSelectPreset={handleSelectPreset}
        />

        <div className="workbench-grid">
          <GeneratorPanel
            style={project.style}
            aspectRatio={project.aspect_ratio}
            authorUnit={project.author_unit}
            pipelineLogs={project.pipeline_logs}
            isGenerating={isGenerating}
            activeStageIndex={activeStageIndex}
            onGenerate={handleGenerate}
            onStyleQuickChange={handleStyleQuickChange}
            onAspectRatioChange={handleAspectRatioChange}
            onAuthorUnitChange={handleAuthorUnitChange}
          />

          <div className="right-stack">
            <CinemaStage
              project={project}
              activeSceneIndex={activeSceneIndex}
              onSelectScene={setActiveSceneIndex}
              onAspectRatioChange={handleAspectRatioChange}
            />

            <SceneEditor
              project={project}
              activeSceneIndex={activeSceneIndex}
              onSelectScene={setActiveSceneIndex}
              onUpdateScene={handleUpdateScene}
              onAddScene={handleAddScene}
              onDeleteScene={handleDeleteScene}
              onMoveScene={handleMoveScene}
            />

            <ExportPanel
              project={project}
              backendAvailable={backendAvailable}
              onOpenCompliance={() => setComplianceOpen(true)}
            />
          </div>
        </div>
      </main>

      <footer className="footer-note">
        <span>
          智绘校园（ZhiHui Campus Studio） · 第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用）
        </span>
        <span>
          100% 原创纯代码矢量动效 · 零商业广告 · 零第三方版权 IP · 遵循《人工智能生成合成内容标识办法》
        </span>
      </footer>

      {toast && (
        <div
          role="status"
          style={{
            position: "fixed",
            bottom: 22,
            right: 22,
            zIndex: 70,
            padding: "10px 16px",
            borderRadius: 10,
            background: "var(--bg-elevated)",
            border: "1px solid var(--accent-gold)",
            boxShadow: "0 12px 28px rgba(0,0,0,0.45)",
            fontSize: 13,
          }}
        >
          {toast}
        </div>
      )}

      <ComplianceDrawer
        open={complianceOpen}
        project={project}
        onClose={() => setComplianceOpen(false)}
      />

      <LlmConfigModal
        open={llmModalOpen}
        onClose={() => setLlmModalOpen(false)}
        onSaved={refreshHealth}
      />
    </div>
  );
}

export default App;
