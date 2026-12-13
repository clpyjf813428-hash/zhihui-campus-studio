"""FastAPI entry point for 智绘校园（ZhiHui Campus Studio）."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .compliance import (
    audit_project_compliance,
    generate_compliance_report,
    generate_storyboard_script_md,
)
from .config import (
    FRONTEND_DIST_DIR,
    RENDERS_DIR,
    get_system_capabilities,
    resolve_llm_config,
)
from .exporter import build_srt, export_project_bundle
from .pipeline import run_storyboard_pipeline
from .presets import PRESETS_BY_ID, STYLE_LABELS, build_presets
from .schemas import (
    AspectRatio,
    ComplianceReportResponse,
    ExportBundleResponse,
    ExportRequest,
    GenerateRequest,
    StoryboardProject,
    StoryboardScene,
    VisualStyle,
)
from .svg_engine import render_scene_svg

app = FastAPI(
    title="智绘校园 ZhiHui Campus Studio API",
    description="高校网络文化与 AI 漫剧自动化创作工坊（第九届全国大学生网络文化节 · 数智新技艺）",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SceneSvgRequest(BaseModel):
    scene: StoryboardScene
    style: VisualStyle = "guochao"
    aspect_ratio: AspectRatio = "16:9"


@app.get("/api/health")
async def health_check(
    x_llm_base_url: Optional[str] = Header(default=None),
    x_llm_api_key: Optional[str] = Header(default=None),
    x_llm_model: Optional[str] = Header(default=None),
) -> dict:
    llm_cfg = resolve_llm_config(x_llm_base_url, x_llm_api_key, x_llm_model)
    return {
        "status": "ok",
        "service": "zhihui-campus-studio",
        "runtime": llm_cfg.safe_public_dict(),
        "capabilities": get_system_capabilities(),
    }


@app.get("/api/presets")
async def list_presets() -> dict:
    presets = build_presets()
    return {
        "presets": [p.model_dump() for p in presets],
        "styles": [
            {"id": k, "label": v}
            for k, v in STYLE_LABELS.items()
        ],
    }


@app.get("/api/presets/{preset_id}", response_model=StoryboardProject)
async def get_preset(preset_id: str) -> StoryboardProject:
    preset = PRESETS_BY_ID.get(preset_id)
    if not preset:
        raise HTTPException(status_code=404, detail=f"未找到预设专题：{preset_id}")
    return preset


@app.post("/api/pipeline/generate", response_model=StoryboardProject)
async def generate_storyboard(
    req: GenerateRequest,
    x_llm_base_url: Optional[str] = Header(default=None),
    x_llm_api_key: Optional[str] = Header(default=None),
    x_llm_model: Optional[str] = Header(default=None),
) -> StoryboardProject:
    llm_cfg = resolve_llm_config(x_llm_base_url, x_llm_api_key, x_llm_model)
    return await run_storyboard_pipeline(req, llm_cfg)


@app.post("/api/compliance/report", response_model=ComplianceReportResponse)
async def create_compliance_report(
    project: StoryboardProject,
    x_llm_base_url: Optional[str] = Header(default=None),
    x_llm_api_key: Optional[str] = Header(default=None),
    x_llm_model: Optional[str] = Header(default=None),
) -> ComplianceReportResponse:
    audit = audit_project_compliance(project)
    if not audit.passed:
        raise HTTPException(status_code=422, detail=audit.format_error_detail())
    llm_cfg = resolve_llm_config(x_llm_base_url, x_llm_api_key, x_llm_model)
    return generate_compliance_report(project, llm_cfg)


@app.post("/api/script/markdown", response_class=PlainTextResponse)
async def create_markdown_script(project: StoryboardProject) -> PlainTextResponse:
    return PlainTextResponse(
        content=generate_storyboard_script_md(project),
        media_type="text/markdown; charset=utf-8",
    )


@app.post("/api/subtitles/srt", response_class=PlainTextResponse)
async def create_srt_subtitles(project: StoryboardProject) -> PlainTextResponse:
    durations = [float(s.duration_sec) for s in project.scenes]
    return PlainTextResponse(
        content=build_srt(project.scenes, durations),
        media_type="text/plain; charset=utf-8",
    )


@app.post("/api/scenes/render-svg")
async def render_single_scene_svg(req: SceneSvgRequest) -> Response:
    svg_str = render_scene_svg(req.scene, req.style, req.aspect_ratio)
    return Response(content=svg_str, media_type="image/svg+xml; charset=utf-8")


@app.post("/api/export/bundle", response_model=ExportBundleResponse)
@app.post("/api/export/video", response_model=ExportBundleResponse)
async def export_video_bundle(
    req: ExportRequest,
    x_llm_base_url: Optional[str] = Header(default=None),
    x_llm_api_key: Optional[str] = Header(default=None),
    x_llm_model: Optional[str] = Header(default=None),
) -> ExportBundleResponse:
    audit = audit_project_compliance(req.project)
    if not audit.passed:
        raise HTTPException(status_code=422, detail=audit.format_error_detail())
    llm_cfg = resolve_llm_config(x_llm_base_url, x_llm_api_key, x_llm_model)
    try:
        return await export_project_bundle(req, llm_cfg)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"导出失败：{exc}") from exc


SAFE_JOB_RE = re.compile(r"^render-[a-f0-9]{10}$")
ALLOWED_RENDER_FILES = {
    "video.mp4": "video/mp4",
    "subtitles.srt": "text/plain; charset=utf-8",
    "storyboard_script.md": "text/markdown; charset=utf-8",
    "ai_compliance_report.md": "text/markdown; charset=utf-8",
    "ai_compliance_report.html": "text/html; charset=utf-8",
    "compliance_metadata.json": "application/json; charset=utf-8",
    "zhihui_deliverables_bundle.zip": "application/zip",
}


@app.get("/api/renders/{job_id}/{filename}")
async def download_render_file(job_id: str, filename: str) -> FileResponse:
    if not SAFE_JOB_RE.match(job_id) or filename not in ALLOWED_RENDER_FILES:
        raise HTTPException(status_code=400, detail="非法的交付物路径")
    target = (RENDERS_DIR / job_id / filename).resolve()
    if not target.is_file() or RENDERS_DIR.resolve() not in target.parents:
        raise HTTPException(status_code=404, detail="交付物不存在或已清理")
    return FileResponse(
        path=target,
        media_type=ALLOWED_RENDER_FILES[filename],
        filename=filename,
    )


# Serve built frontend bundle on the same port when frontend/dist exists
if (FRONTEND_DIST_DIR / "index.html").is_file():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str) -> FileResponse:
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")
        candidate = (FRONTEND_DIST_DIR / full_path).resolve()
        if (
            full_path
            and candidate.is_file()
            and FRONTEND_DIST_DIR.resolve() in candidate.parents
        ):
            return FileResponse(path=candidate)
        return FileResponse(path=FRONTEND_DIST_DIR / "index.html")
