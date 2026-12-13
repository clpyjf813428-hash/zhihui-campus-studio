import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { X } from "lucide-react";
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
  const isYibanEmbed = useMemo(() => {
    try {
      const params = new URLSearchParams(window.location.search);
      return params.get("embed") === "yiban";
    } catch {
      return false;
    }
  }, []);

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
  const [generateError, setGenerateError] = useState<string | null>(null);
  const [llmModalOpen, setLlmModalOpen] = useState(false);
  const [complianceOpen, setComplianceOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const [quickExportSignal, setQuickExportSignal] = useState(0);
  const toastTimerRef = useRef<number | null>(null);
  const exportSectionRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  useEffect(() => {
    return () => {
      if (toastTimerRef.current !== null) {
        window.clearTimeout(toastTimerRef.current);
      }
    };
  }, []);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    if (toastTimerRef.current !== null) {
      window.clearTimeout(toastTimerRef.current);
    }
    toastTimerRef.current = window.setTimeout(() => {
      setToast((cur) => (cur === msg ? null : cur));
      toastTimerRef.current = null;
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
    setProject(JSON.parse(JSON.stringify(preset)));
    setActiveSceneIndex(0);
    setGenerateError(null);
    showToast(`已载入专题：${preset.title}`);
  };

  const handleGenerate = async (params: {
    topic: string;
    style: VisualStyle;
    aspect_ratio: AspectRatio;
    scene_count: number;
    author_unit: string;
  }) => {
    setIsGenerating(true);
    setGenerateError(null);
    setActiveStageIndex(0);

    const t1 = window.setTimeout(() => setActiveStageIndex(1), 420);
    const t2 = window.setTimeout(() => setActiveStageIndex(2), 1080);

    try {
      const generated = await generateStoryboard(params);
      setProject(generated);
      setActiveSceneIndex(0);
      showToast(
        `多智能体管线已完成：${generated.title}（共 ${generated.scenes.length} 幕）`
      );
    } catch (err) {
      const msg =
        err instanceof Error
          ? err.message
          : "当前为离线静态模式，请运行 start.ps1 启动本地服务后再生成自定义分镜。";
      setGenerateError(msg);
      showToast(`生成异常：${msg}`);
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

  const handleCalibrateDurations = () => {
    setProject((prev) => {
      const nextScenes = prev.scenes.map((sc) => {
        const charCount = sc.narration.replace(/\s+/g, "").length;
        const rawSec = Math.min(11.5, Math.max(3.0, charCount / 5.8 + 1.2));
        const snapped = Math.round(rawSec * 2) / 2;
        return { ...sc, duration_sec: snapped };
      });
      return {
        ...prev,
        scenes: nextScenes,
        compliance: {
          ...prev.compliance,
          human_edit_count: prev.compliance.human_edit_count + 1,
        },
      };
    });
    showToast("已按中文自然语速（约 5.8 字/秒）智能校准全部幕次停留时长");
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
          "在数字技艺与人文精神的交汇处，高校青年用原创影像讲述清朗向上的校园故事。",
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
    setActiveSceneIndex((cur) =>
      Math.max(0, Math.min(cur, project.scenes.length - 2))
    );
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

  const handleQuickExport = () => {
    exportSectionRef.current?.scrollIntoView({ behavior: "smooth", block: "center" });
    if (backendAvailable) {
      setQuickExportSignal((c) => c + 1);
    } else {
      showToast("当前为静态预览，运行 start.ps1 启动本地服务即可导出 1080p MP4");
    }
  };

  return (
    <div className="studio-shell" data-embed={isYibanEmbed ? "yiban" : undefined}>
      <HeaderBar
        theme={theme}
        isYibanEmbed={isYibanEmbed}
        onToggleTheme={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
        health={health}
        backendAvailable={backendAvailable}
        onOpenLlmModal={() => setLlmModalOpen(true)}
        onOpenCompliance={() => setComplianceOpen(true)}
        onQuickExport={handleQuickExport}
      />

      <main className="studio-main">
        <PresetGallery
          presets={presets}
          activePresetId={project.preset_id}
          onSelectPreset={handleSelectPreset}
        />

        <div className="workbench-grid">
          <GeneratorPanel
            projectId={project.project_id}
            projectTopic={project.topic_prompt}
            projectSceneCount={project.scenes.length}
            style={project.style}
            aspectRatio={project.aspect_ratio}
            authorUnit={project.author_unit}
            pipelineLogs={project.pipeline_logs}
            isGenerating={isGenerating}
            activeStageIndex={activeStageIndex}
            generateError={generateError}
            onClearError={() => setGenerateError(null)}
            onGenerate={handleGenerate}
            onStyleQuickChange={handleStyleQuickChange}
            onAspectRatioChange={handleAspectRatioChange}
            onAuthorUnitChange={handleAuthorUnitChange}
          />

          <div className="right-stack">
            <CinemaStage
              project={project}
              activeSceneIndex={activeSceneIndex}
              isGenerating={isGenerating}
              activeStageIndex={activeStageIndex}
              onSelectScene={setActiveSceneIndex}
              onAspectRatioChange={handleAspectRatioChange}
              onLoadDefaultPreset={() => handleSelectPreset(presets[0])}
              onAddScene={handleAddScene}
            />

            <SceneEditor
              project={project}
              activeSceneIndex={activeSceneIndex}
              onSelectScene={setActiveSceneIndex}
              onUpdateScene={handleUpdateScene}
              onAddScene={handleAddScene}
              onDeleteScene={handleDeleteScene}
              onMoveScene={handleMoveScene}
              onCalibrateDurations={handleCalibrateDurations}
            />

            <div ref={exportSectionRef} id="export-center">
              <ExportPanel
                project={project}
                health={health}
                backendAvailable={backendAvailable}
                quickExportSignal={quickExportSignal}
                onOpenCompliance={() => setComplianceOpen(true)}
              />
            </div>
          </div>
        </div>
      </main>

      <footer className="footer-note">
        <span>
          智绘校园（ZhiHui Campus Studio） · 曲阜师范大学校赛 · 第九届全国大学生网络文化节 · 数智新技艺
        </span>
        <span>
          纯代码原创东方矢量动效 · 支持易班轻应用（?embed=yiban） · 落实 GB 45438-2025 与《标识办法》
        </span>
      </footer>

      {toast && (
        <div role="status" aria-live="polite" className="studio-toast">
          <span>{toast}</span>
          <button
            type="button"
            className="studio-toast-close"
            onClick={() => setToast(null)}
            aria-label="关闭通知"
          >
            <X size={14} strokeWidth={1.75} />
          </button>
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
