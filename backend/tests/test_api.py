"""Automated API tests for ZhiHui Campus Studio."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_never_exposes_secrets() -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "api_key" not in str(body).lower()
    assert body["capabilities"]["ffmpeg"] is True
    assert body["capabilities"]["resvg"] is True


def test_four_flagship_presets_present_and_rich() -> None:
    resp = client.get("/api/presets")
    assert resp.status_code == 200
    data = resp.json()
    presets = data["presets"]
    preset_ids = {p["preset_id"] for p in presets}
    assert preset_ids == {
        "anti-fraud",
        "quyuan-history",
        "qilu-culture",
        "long-march-90",
    }
    for p in presets:
        assert 6 <= len(p["scenes"]) <= 8
        assert "人工智能生成" in p["compliance"]["visible_label"]
        assert len(p["pipeline_logs"]) == 3


def test_three_stage_pipeline_demo_mode_and_compliance_guard() -> None:
    resp = client.post(
        "/api/pipeline/generate",
        json={
            "topic": "校园防电信诈骗与清朗网络文化建设，抵制代写与原神侵权素材",
            "style": "cyber-guard",
            "aspect_ratio": "9:16",
            "scene_count": 6,
            "prefer_demo": True,
        },
    )
    assert resp.status_code == 200
    project = resp.json()
    assert project["generation_mode"] == "zero_key_demo"
    assert project["aspect_ratio"] == "9:16"
    assert len(project["scenes"]) == 6
    assert len(project["pipeline_logs"]) == 3
    assert project["pipeline_logs"][0]["stage_id"] == "compliance_guard"
    assert project["pipeline_logs"][0]["status"] == "adjusted"
    # Verify blocked words were sanitized
    assert "代写" not in project["topic_prompt"]
    assert "原神" not in project["topic_prompt"]


def test_compliance_report_and_script_and_srt() -> None:
    preset = client.get("/api/presets/long-march-90").json()

    rep = client.post("/api/compliance/report", json=preset)
    assert rep.status_code == 200
    rep_json = rep.json()
    assert "AI 应用说明与创作过程留痕报告" in rep_json["markdown"]
    assert "《人工智能生成合成内容标识办法》" in rep_json["html"]
    assert rep_json["metadata_json"]["zero_copyright_ip_verified"] is True

    script = client.post("/api/script/markdown", json=preset)
    assert script.status_code == 200
    assert "九秩长征路" in script.text

    srt = client.post("/api/subtitles/srt", json=preset)
    assert srt.status_code == 200
    assert "00:00:00,150 -->" in srt.text


def test_render_single_scene_svg() -> None:
    preset = client.get("/api/presets/qilu-culture").json()
    resp = client.post(
        "/api/scenes/render-svg",
        json={
            "scene": preset["scenes"][0],
            "style": preset["style"],
            "aspect_ratio": "16:9",
        },
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("image/svg+xml")
    assert "<svg" in resp.text and "1920" in resp.text
