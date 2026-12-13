"""Pydantic v2 domain models for ZhiHui Campus Studio."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal, Optional

from pydantic import BaseModel, Field

VisualStyle = Literal[
    "woodblock",       # 东方木刻版画
    "guochao",         # 新国潮漫剧
    "cyber-guard",     # 赛博反诈警示
    "ink-scroll",      # 水墨长卷
]

AspectRatio = Literal["16:9", "9:16"]

CameraMotion = Literal[
    "zoom-in",
    "zoom-out",
    "pan-left",
    "pan-right",
    "crane-up",
    "dramatic-push",
]

SceneMotif = Literal[
    "voiceprint-wave",
    "deepfake-split",
    "campus-shield",
    "cyber-alert",
    "apricot-altar",
    "campus-gate",
    "torch-beacon",
    "scroll-archive",
    "bronze-chimes",
    "taishan-sunrise",
    "bamboo-slips",
    "guochao-pavilion",
    "luding-bridge",
    "snowy-ridge",
    "red-banner",
    "starry-lantern",
]


class ScenePalette(BaseModel):
    bg_primary: str = Field(..., description="Primary canvas background hex")
    bg_secondary: str = Field(..., description="Secondary gradient background hex")
    accent: str = Field(..., description="Primary accent color hex")
    highlight: str = Field(..., description="Highlight / gold / glow color hex")
    ink: str = Field(..., description="Ink / foreground stroke color hex")


class StoryboardScene(BaseModel):
    id: str
    index: int = Field(..., ge=1)
    chapter: str = Field(..., description="Short poetic chapter tag, e.g. 序幕 · 破晓")
    title: str = Field(..., min_length=1, max_length=60)
    narration: str = Field(..., min_length=4, max_length=240)
    visual_cue: str = Field(..., description="Visual director staging note")
    motif: SceneMotif = "apricot-altar"
    camera_motion: CameraMotion = "zoom-in"
    duration_sec: float = Field(5.0, ge=2.5, le=12.0)
    mood: str = Field("庄重清朗", max_length=24)
    seal_text: str = Field("智绘", max_length=4)
    palette: ScenePalette


class PipelineStageLog(BaseModel):
    stage_id: Literal["compliance_guard", "storyboard_director", "svg_motion_compiler"]
    agent_name: str
    status: Literal["passed", "adjusted", "completed"]
    summary: str
    details: list[str] = Field(default_factory=list)
    duration_ms: int = 0


class ComplianceMeta(BaseModel):
    standard: str = "《人工智能生成合成内容标识办法》（2025）"
    visible_label: str = "内容由人工智能生成 · 智绘校园创作工坊"
    implicit_metadata_embedded: bool = True
    originality_statement: str = "100% 原创矢量图形与正能量校园脚本，零第三方商业版权 IP、零商业广告引流。"
    human_edit_count: int = 0
    reviewed_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class StoryboardProject(BaseModel):
    project_id: str
    preset_id: Optional[str] = None
    title: str
    subtitle: str
    theme_category: str
    topic_prompt: str
    style: VisualStyle = "guochao"
    aspect_ratio: AspectRatio = "16:9"
    author_unit: str = "高校融媒体与网络文化工作室"
    scenes: list[StoryboardScene]
    pipeline_logs: list[PipelineStageLog] = Field(default_factory=list)
    compliance: ComplianceMeta = Field(default_factory=ComplianceMeta)
    generation_mode: Literal["preset", "live_llm", "zero_key_demo"] = "preset"
    model_display: str = "内置精品预设引擎"
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class GenerateRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=300)
    style: VisualStyle = "guochao"
    aspect_ratio: AspectRatio = "16:9"
    scene_count: int = Field(6, ge=4, le=8)
    author_unit: str = Field("高校融媒体与网络文化工作室", max_length=80)
    prefer_demo: bool = False


class ComplianceReportResponse(BaseModel):
    markdown: str
    html: str
    metadata_json: dict


class ExportRequest(BaseModel):
    project: StoryboardProject
    include_tts: bool = True
    fps: int = Field(24, ge=15, le=30)


class ExportBundleResponse(BaseModel):
    job_id: str
    video_url: str
    srt_url: str
    script_url: str
    report_md_url: str
    report_html_url: str
    bundle_zip_url: str
    duration_sec: float
    width: int
    height: int
    audio_engine: str
    file_size_bytes: int
    compliance_label: str
