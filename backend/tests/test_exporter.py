"""End-to-end video export and ffprobe verification tests."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.config import RENDERS_DIR
from backend.app.main import app

client = TestClient(app)


def test_real_1080p_mp4_export_and_ffprobe() -> None:
    preset = client.get("/api/presets/anti-fraud").json()
    # Keep test brisk with 2 scenes while verifying full 1920x1080 H.264 + AAC + SRT + ZIP pipeline
    preset["scenes"] = preset["scenes"][:2]
    for s in preset["scenes"]:
        s["duration_sec"] = 3.0

    resp = client.post(
        "/api/export/bundle",
        json={
            "project": preset,
            "include_tts": False,  # Deterministic offline audio verification in unit test
            "fps": 24,
        },
    )
    assert resp.status_code == 200, resp.text
    bundle = resp.json()
    assert bundle["width"] == 1920
    assert bundle["height"] == 1080
    assert bundle["duration_sec"] >= 5.5
    assert bundle["file_size_bytes"] > 50_000

    mp4_path = RENDERS_DIR / bundle["job_id"] / "video.mp4"
    assert mp4_path.is_file()

    # Probe with ffprobe to assert exact 1920x1080 video stream, AAC audio stream, and compliance metadata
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
    tags = info["format"].get("tags", {})
    assert "人工智能生成" in tags.get("comment", "")

    # Verify download endpoints work for video, SRT, report, and ZIP
    for url_key in ("video_url", "srt_url", "script_url", "report_md_url", "report_html_url", "bundle_zip_url"):
        dl = client.get(bundle[url_key])
        assert dl.status_code == 200
        assert len(dl.content) > 100
