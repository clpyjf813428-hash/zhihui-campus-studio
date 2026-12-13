"""End-to-end video export, scene counter, offline circuit breaker, GB 45438 metadata, and SVG tests."""

from __future__ import annotations

import asyncio
import json
import shutil
import subprocess
import time
from pathlib import Path
from unittest.mock import AsyncMock, patch

import resvg_py
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from backend.app.config import RENDERS_DIR
from backend.app.exporter import (
    FONT_CANDIDATES_BOLD,
    FONT_CANDIDATES_SERIF,
    KINSOKU_NO_LINE_START,
    _load_font,
    _wrap_chinese_text,
    build_scene_hud_overlay,
    format_scene_counter,
    synthesize_project_audio_tracks,
)
from backend.app.main import app
from backend.app.presets import PRESETS_BY_ID
from backend.app.svg_engine import render_scene_svg

client = TestClient(app)


def test_no_simsun_fallback_in_serif_font_stack() -> None:
    """P0-2: Ensure raw simsun.ttc is never used for editorial titles."""
    assert all("simsun" not in p.lower() for p in FONT_CANDIDATES_SERIF)


def test_scene_counter_format_and_hud_overlay_accuracy(tmp_path: Path) -> None:
    """Verify every scene renders accurate '01 / 07'..'07 / 07' in 16:9 and 9:16 with Kinsoku wrapping."""
    assert format_scene_counter(1, 7) == "01 / 07"
    assert format_scene_counter(7, 7) == "07 / 07"
    assert format_scene_counter(0, 7) == "01 / 07"

    project = PRESETS_BY_ID["quyuan-history"].model_copy(deep=True)
    assert len(project.scenes) == 7

    # Deliberately corrupt scene.index to 1 on all scenes to prove HUD resolves true 1-based position
    for sc in project.scenes:
        sc.index = 1

    labels = []
    for idx, sc in enumerate(project.scenes, start=1):
        out_png = tmp_path / f"hud_{idx:02d}.png"
        label = build_scene_hud_overlay(sc, project, 1920, 1080, out_png)
        assert out_png.is_file() and out_png.stat().st_size > 15_000
        labels.append(label)

    # Also verify 9:16 vertical HUD renders cleanly
    v_png = tmp_path / "hud_vertical.png"
    assert build_scene_hud_overlay(project.scenes[0], project, 1080, 1920, v_png, 1, 7) == "01 / 07"
    assert v_png.is_file() and v_png.stat().st_size > 15_000

    assert labels == [
        "01 / 07",
        "02 / 07",
        "03 / 07",
        "04 / 07",
        "05 / 07",
        "06 / 07",
        "07 / 07",
    ]

    # Verify Kinsoku Chinese wrapping never leaves orphan punctuation on a new line
    img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    sub_font = _load_font(FONT_CANDIDATES_BOLD, 34, weight=600)
    for sc in project.scenes:
        wrapped = _wrap_chinese_text(sc.narration, sub_font, 1460, draw)
        assert all(line and line[0] not in KINSOKU_NO_LINE_START for line in wrapped)


def test_offline_edge_tts_circuit_breaker_fast_fallback(tmp_path: Path) -> None:
    """P0-4: Offline campus network MUST trip circuit breaker after 1 failed probe instead of hanging 7x14s."""
    project = PRESETS_BY_ID["anti-fraud"].model_copy(deep=True)
    for sc in project.scenes:
        sc.duration_sec = 0.4  # Tiny duration so WAV synthesis is instantaneous in unit test

    mock_tts = AsyncMock(return_value=False)
    t0 = time.perf_counter()
    with patch("backend.app.exporter._try_edge_tts", mock_tts):
        audio_paths, is_tts_flags, durations, tts_count, tripped = asyncio.run(
            synthesize_project_audio_tracks(
                scenes=project.scenes,
                work_dir=tmp_path,
                voice="zh-CN-YunxiNeural",
                style=project.style,
                include_tts=True,
                probe_timeout_sec=1.0,
            )
        )
    elapsed = time.perf_counter() - t0

    assert tripped is True
    assert tts_count == 0
    # Must ONLY call Edge-TTS ONCE (scene 1 probe), never 7 times!
    assert mock_tts.await_count == 1
    assert len(audio_paths) == 7
    assert all(p.is_file() and p.suffix == ".wav" and p.stat().st_size > 1000 for p in audio_paths)
    assert all(f is False for f in is_tts_flags)
    assert elapsed < 3.0, f"Offline circuit breaker took too long: {elapsed:.2f}s"


def test_upgraded_svg_artistry_richness_and_resvg_rasterization() -> None:
    """Verify all 4 flagship presets emit rich full-bleed multi-layered SVG and rasterize cleanly."""
    for preset_id in ("anti-fraud", "quyuan-history", "qilu-culture", "long-march-90"):
        project = PRESETS_BY_ID[preset_id]
        for ratio, (exp_w, exp_h) in (("16:9", (1920, 1080)), ("9:16", (1080, 1920))):
            scene = project.scenes[0]
            svg = render_scene_svg(
                scene=scene,
                style=project.style,
                aspect_ratio=ratio,
                include_chapter_header=False,
                include_seal=False,
            )
            assert f'viewBox="0 0 {exp_w} {exp_h}"' in svg
            assert 'id="vignette"' in svg
            primitive_count = (
                svg.count("<path")
                + svg.count("<rect")
                + svg.count("<circle")
                + svg.count("<polygon")
                + svg.count("<line")
                + svg.count("<ellipse")
            )
            assert primitive_count >= 25, f"{preset_id} ({ratio}) SVG too sparse: {primitive_count}"

            png_bytes = resvg_py.svg_to_bytes(
                svg_string=svg,
                width=exp_w,
                height=exp_h,
                skip_system_fonts=False,
            )
            assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n"
            assert len(png_bytes) > 25_000


def test_real_1080p_mp4_export_gb45438_hash_and_ffprobe() -> None:
    preset = client.get("/api/presets/anti-fraud").json()
    preset["scenes"] = preset["scenes"][:2]
    for s in preset["scenes"]:
        s["duration_sec"] = 3.0

    resp = client.post(
        "/api/export/bundle",
        json={
            "project": preset,
            "include_tts": False,
            "fps": 24,
        },
    )
    assert resp.status_code == 200, resp.text
    bundle = resp.json()
    assert bundle["width"] == 1920
    assert bundle["height"] == 1080
    assert bundle["duration_sec"] >= 5.5
    assert bundle["file_size_bytes"] > 50_000

    job_dir = RENDERS_DIR / bundle["job_id"]
    mp4_path = job_dir / "video.mp4"
    meta_path = job_dir / "compliance_metadata.json"
    srt_path = job_dir / "subtitles.srt"
    assert mp4_path.is_file() and meta_path.is_file() and srt_path.is_file()

    try:
        probe = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(mp4_path),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        info = json.loads(probe.stdout)
        streams = info["streams"]
        v_streams = [s for s in streams if s["codec_type"] == "video"]
        a_streams = [s for s in streams if s["codec_type"] == "audio"]
        assert len(v_streams) == 1
        assert len(a_streams) == 1
        assert v_streams[0]["width"] == 1920
        assert v_streams[0]["height"] == 1080
        assert a_streams[0]["codec_name"] == "aac"

        # GB 45438-2025 structured AIGC implicit metadata inside MP4 comment & JSON + SHA-256 hash
        tags = info["format"].get("tags", {})
        comment = tags.get("comment", "")
        assert "人工智能生成" in comment
        assert "AIGC=" in comment and "ProduceID" in comment

        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        assert meta["AIGC"]["Label"] == "1"
        assert len(meta["video_sha256"]) == 64
        assert meta["AIGC"]["OutputSHA256"] == meta["video_sha256"]

        # SRT contains AI generation notice
        assert "内容由人工智能生成" in srt_path.read_text(encoding="utf-8")

        for url_key in ("video_url", "srt_url", "script_url", "report_md_url", "report_html_url", "bundle_zip_url"):
            dl = client.get(bundle[url_key])
            assert dl.status_code == 200
            assert len(dl.content) > 100
    finally:
        shutil.rmtree(job_dir, ignore_errors=True)
