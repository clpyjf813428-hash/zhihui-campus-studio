"""Automated API, historical accuracy, anti-cliché, and full-pipeline compliance tests."""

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


def test_four_flagship_presets_present_and_historically_accurate() -> None:
    resp = client.get("/api/presets")
    assert resp.status_code == 200
    presets = resp.json()["presets"]
    by_id = {p["preset_id"]: p for p in presets}
    assert set(by_id.keys()) == {
        "anti-fraud",
        "quyuan-history",
        "qilu-culture",
        "long-march-90",
    }

    for p in presets:
        assert 6 <= len(p["scenes"]) <= 8
        assert "人工智能生成" in p["compliance"]["visible_label"]
        assert len(p["pipeline_logs"]) == 3

    # P0-1: Long March 90th anniversary exact dates (1934 autumn departure -> Oct 1936 victory)
    lm1 = by_id["long-march-90"]["scenes"][0]
    assert "一九三四" in lm1["narration"] and "一九三六" in lm1["narration"]

    # P0-1: Authentic QFNU school history (1955 Jinan -> 1956 Qufu + landmarks + no stale 七十载)
    qy_all = " ".join(
        s["title"] + " " + s["narration"] for s in by_id["quyuan-history"]["scenes"]
    )
    assert "济南" in qy_all and "一九五六" in qy_all
    assert "犁牛之子" in qy_all
    assert "西联" in qy_all
    assert "中国教师博物馆" in qy_all
    assert "日照" in qy_all
    assert "七十载" not in qy_all

    # P1-1: Enriched Qilu culture & campus anti-fraud details
    ql_all = " ".join(s["title"] + " " + s["narration"] for s in by_id["qilu-culture"]["scenes"])
    assert "鲁壁" in ql_all and "碑刻传拓" in ql_all and "楷木" in ql_all
    af_all = " ".join(s["title"] + " " + s["narration"] for s in by_id["anti-fraud"]["scenes"])
    assert "奖助学金" in af_all and "唇音" in af_all and "96110" in af_all


def test_three_stage_pipeline_demo_mode_compliance_guard_and_zero_cliches() -> None:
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
    assert "代写" not in project["topic_prompt"]
    assert "原神" not in project["topic_prompt"]

    # P1-1: Zero Chinese AI boilerplate clichés across generated scenes
    all_text = " ".join(s["title"] + s["narration"] for s in project["scenes"])
    for cliche in ("双向奔赴", "同频共振", "时代强音", "精彩答卷", "赋能千行百业"):
        assert cliche not in all_text, f"Found banned cliché: {cliche}"


def test_full_pipeline_audit_blocks_manual_scene_editor_injection() -> None:
    """P0-4: Manual SceneEditor injection of commercial ads or copyrighted IPs MUST fail with 422."""
    preset = client.get("/api/presets/anti-fraud").json()
    preset["scenes"][2]["narration"] = "兼职刷单加V私信领资料，明日方舟终末地代课包过！"

    rep_resp = client.post("/api/compliance/report", json=preset)
    assert rep_resp.status_code == 422
    assert "合规终审未通过" in rep_resp.json()["detail"]
    assert "第 03 幕" in rep_resp.json()["detail"]

    exp_resp = client.post(
        "/api/export/bundle",
        json={"project": preset, "include_tts": False, "fps": 24},
    )
    assert exp_resp.status_code == 422
    assert "合规终审未通过" in exp_resp.json()["detail"]


def test_compliance_report_and_script_and_srt() -> None:
    preset = client.get("/api/presets/long-march-90").json()

    rep = client.post("/api/compliance/report", json=preset)
    assert rep.status_code == 200
    rep_json = rep.json()
    assert "AI 应用说明与创作过程留痕报告" in rep_json["markdown"]
    assert "GB 45438-2025" in rep_json["html"]
    assert rep_json["metadata_json"]["zero_copyright_ip_verified"] is True
    assert rep_json["metadata_json"]["AIGC"]["Label"] == "1"
    assert rep_json["metadata_json"]["AIGC"]["ProduceID"].startswith("ZHCS-")

    script = client.post("/api/script/markdown", json=preset)
    assert script.status_code == 200
    assert "九秩长征路" in script.text

    srt = client.post("/api/subtitles/srt", json=preset)
    assert srt.status_code == 200
    assert "00:00:00,150 -->" in srt.text
    assert "内容由人工智能生成" in srt.text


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
