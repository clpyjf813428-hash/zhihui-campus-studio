"""Batch renderer for ZhiHui Campus Studio 1080p competition showcase bundles.

Renders the 3 flagship 7-scene presets:
- anti-fraud     (《声纹迷局》)
- quyuan-history (《杏坛星火》)
- qilu-culture   (《礼乐新生》)

Outputs full 1920x1080 H.264 + AAC MP4s, SRT subtitles, Markdown scripts,
compliance reports (MD + HTML + JSON), and ZIP archives into
`C:\\Users\\Administrator\\projects\\zhihui-campus-studio\\deliverables\\samples\\`
(outside Git tracking), verifies every MP4 via `ffprobe`, and extracts 3 crisp
keyframe PNG screenshots into `docs/screenshots/` for the deck and README.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.app.config import RENDERS_DIR, resolve_llm_config
from backend.app.exporter import export_project_bundle
from backend.app.presets import PRESETS_BY_ID
from backend.app.schemas import ExportRequest

DEFAULT_OUTPUT_DIR = Path(
    r"C:\Users\Administrator\projects\zhihui-campus-studio\deliverables\samples"
)
SCREENSHOTS_DIR = REPO_ROOT / "docs" / "screenshots"

SHOWCASE_SPECS = [
    {
        "preset_id": "anti-fraud",
        "folder": "anti-fraud_声纹迷局",
        "keyframe_png": "mp4_keyframe_anti_fraud.png",
        "keyframe_sec": 2.2,
    },
    {
        "preset_id": "quyuan-history",
        "folder": "quyuan-history_杏坛星火",
        "keyframe_png": "mp4_keyframe_quyuan_history.png",
        "keyframe_sec": 2.2,
    },
    {
        "preset_id": "qilu-culture",
        "folder": "qilu-culture_礼乐新生",
        "keyframe_png": "mp4_keyframe_qilu_culture.png",
        "keyframe_sec": 2.2,
    },
]


def probe_mp4(mp4_path: Path) -> dict[str, Any]:
    """Run ffprobe and extract verified stream/format/compliance metadata."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(mp4_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    info = json.loads(res.stdout)
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v_stream or not a_stream:
        raise RuntimeError(f"Missing video or audio stream in {mp4_path}")

    fmt = info.get("format", {})
    tags = fmt.get("tags", {})
    width = int(v_stream["width"])
    height = int(v_stream["height"])
    v_codec = str(v_stream["codec_name"])
    a_codec = str(a_stream["codec_name"])
    duration = round(float(fmt.get("duration", 0.0)), 2)
    size_bytes = int(fmt.get("size", mp4_path.stat().st_size))
    comment = str(tags.get("comment", ""))

    assert width == 1920 and height == 1080, f"Unexpected resolution {width}x{height}"
    assert v_codec == "h264", f"Unexpected video codec {v_codec}"
    assert a_codec == "aac", f"Unexpected audio codec {a_codec}"
    assert duration >= 30.0, f"Unexpectedly short duration {duration}s"
    assert "人工智能生成" in comment, f"Missing AI compliance comment tag: {comment}"

    return {
        "file": str(mp4_path),
        "width": width,
        "height": height,
        "video_codec": v_codec,
        "pix_fmt": v_stream.get("pix_fmt"),
        "audio_codec": a_codec,
        "audio_sample_rate": a_stream.get("sample_rate"),
        "duration_sec": duration,
        "file_size_bytes": size_bytes,
        "file_size_mb": round(size_bytes / (1024 * 1024), 2),
        "compliance_comment": comment,
        "title_tag": tags.get("title", ""),
        "artist_tag": tags.get("artist", ""),
    }


def extract_keyframe(mp4_path: Path, timestamp_sec: float, out_png: Path) -> None:
    """Extract a crisp 1920x1080 PNG frame from the rendered MP4."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-ss",
        f"{timestamp_sec:.2f}",
        "-i",
        str(mp4_path),
        "-frames:v",
        "1",
        str(out_png),
    ]
    subprocess.run(cmd, check=True)
    if not out_png.is_file() or out_png.stat().st_size < 10_000:
        raise RuntimeError(f"Failed to extract crisp keyframe to {out_png}")


async def render_all_samples(
    output_dir: Path,
    include_tts: bool = True,
    fps: int = 24,
    only: set[str] | None = None,
) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    llm_cfg = resolve_llm_config()
    summary_path = output_dir / "samples_ffprobe_summary.json"
    existing_by_id: dict[str, dict[str, Any]] = {}
    if only and summary_path.is_file():
        for item in json.loads(summary_path.read_text(encoding="utf-8")):
            existing_by_id[item["preset_id"]] = item
    results: list[dict[str, Any]] = []

    for spec in SHOWCASE_SPECS:
        preset_id = spec["preset_id"]
        if only and preset_id not in only:
            if preset_id in existing_by_id:
                results.append(existing_by_id[preset_id])
            continue
        preset = PRESETS_BY_ID[preset_id].model_copy(deep=True)
        print(f"[EXPORT] Rendering {preset.title} ({preset_id}, {len(preset.scenes)} scenes, 1080p)...")
        t_start = time.perf_counter()

        req = ExportRequest(project=preset, include_tts=include_tts, fps=fps)
        bundle = await export_project_bundle(req, llm_cfg)
        wall_sec = round(time.perf_counter() - t_start, 2)

        src_dir = RENDERS_DIR / bundle.job_id
        dst_dir = output_dir / spec["folder"]
        if dst_dir.exists():
            shutil.rmtree(dst_dir)
        dst_dir.mkdir(parents=True, exist_ok=True)

        for fname in (
            "video.mp4",
            "subtitles.srt",
            "storyboard_script.md",
            "ai_compliance_report.md",
            "ai_compliance_report.html",
            "compliance_metadata.json",
            "zhihui_deliverables_bundle.zip",
        ):
            shutil.copy2(src_dir / fname, dst_dir / fname)

        # Also copy convenience named MP4 & ZIP directly in output_dir root
        flat_mp4 = output_dir / f"{spec['folder']}_1080p.mp4"
        shutil.copy2(dst_dir / "video.mp4", flat_mp4)

        mp4_path = dst_dir / "video.mp4"
        probe = probe_mp4(mp4_path)
        probe["preset_id"] = preset_id
        probe["title"] = preset.title
        probe["scene_count"] = len(preset.scenes)
        probe["audio_engine"] = bundle.audio_engine
        probe["render_wall_sec"] = wall_sec
        meta_json = json.loads((dst_dir / "compliance_metadata.json").read_text(encoding="utf-8"))
        probe["video_sha256"] = meta_json.get("video_sha256", "")
        probe["produce_id"] = meta_json.get("AIGC", {}).get("ProduceID", "")
        probe["bundle_dir"] = str(dst_dir)
        probe["flat_mp4"] = str(flat_mp4)

        kf_path = SCREENSHOTS_DIR / spec["keyframe_png"]
        extract_keyframe(mp4_path, spec["keyframe_sec"], kf_path)
        probe["keyframe_screenshot"] = str(kf_path)

        # Keep primary README keyframe updated with accurate 01 / 07 frame
        if preset_id == "quyuan-history":
            shutil.copy2(kf_path, SCREENSHOTS_DIR / "rendered_mp4_1080p_keyframe.png")

        # Clean up temporary renders/<job_id> folder after archiving to deliverables/samples
        shutil.rmtree(src_dir, ignore_errors=True)

        results.append(probe)
        print(
            f"[OK] {preset.title}: {probe['width']}x{probe['height']} "
            f"{probe['video_codec']}/{probe['audio_codec']} "
            f"{probe['duration_sec']}s ({probe['file_size_mb']} MB) | {bundle.audio_engine}"
        )

    summary_path = output_dir / "samples_ffprobe_summary.json"
    summary_path.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[DONE] Verification summary written to: {summary_path}")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render 3 flagship 1080p MP4 showcase bundles for ZhiHui Campus Studio."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Destination folder for rendered MP4 & ZIP showcase bundles.",
    )
    parser.add_argument(
        "--no-tts",
        action="store_true",
        help="Skip Edge-TTS and use deterministic offline pentatonic soundtrack.",
    )
    parser.add_argument("--fps", type=int, default=24, help="Output frame rate (default 24).")
    parser.add_argument(
        "--only",
        type=str,
        default="",
        help="Optional comma-separated preset_ids to re-render while preserving summary.",
    )
    args = parser.parse_args()
    only_set = {x.strip() for x in args.only.split(",") if x.strip()} or None

    asyncio.run(
        render_all_samples(
            output_dir=args.output_dir,
            include_tts=not args.no_tts,
            fps=args.fps,
            only=only_set,
        )
    )


if __name__ == "__main__":
    main()
