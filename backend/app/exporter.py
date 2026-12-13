"""Real 1080p MP4, SRT, script, compliance report, and ZIP bundle exporter.

Uses:
- resvg-py (pure Rust SVG rasterizer) for crisp vector-to-PNG rendering
- Pillow for razor-sharp Chinese typography overlays (subtitles, title, seal,
  and visible AI compliance watermark)
- edge-tts for natural Chinese voiceover with automatic pure-Python pentatonic
  ambient soundtrack fallback when offline
- FFmpeg for Ken Burns motion, H.264/AAC 1080p encoding, and implicit AI
  compliance metadata embedding
"""

from __future__ import annotations

import asyncio
import io
import json
import math
import shutil
import struct
import subprocess
import uuid
import wave
import zipfile
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from .compliance import (
    VISIBLE_WATERMARK_TEXT,
    generate_compliance_report,
    generate_storyboard_script_md,
)
from .config import RENDERS_DIR, RuntimeLLMConfig
from .schemas import ExportBundleResponse, ExportRequest, StoryboardProject, StoryboardScene
from .svg_engine import render_scene_svg

try:
    import resvg_py  # type: ignore
except ImportError:  # pragma: no cover
    resvg_py = None

try:
    import edge_tts  # type: ignore
except ImportError:  # pragma: no cover
    edge_tts = None


FONT_CANDIDATES_BOLD = [
    r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\msyh.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
]

FONT_CANDIDATES_SERIF = [
    r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
]

FONT_CANDIDATES_REGULAR = [
    r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]

FONT_CANDIDATES_MONO = [
    r"C:\Windows\Fonts\consolab.ttf",
    r"C:\Windows\Fonts\consola.ttf",
    r"C:\Windows\Fonts\msyhbd.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
]


def _load_font(
    candidates: List[str],
    size: int,
    weight: Optional[int] = None,
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).is_file():
            try:
                font = ImageFont.truetype(path, size=size)
                if weight is not None and hasattr(font, "set_variation_by_axes"):
                    try:
                        font.set_variation_by_axes([weight])
                    except (OSError, ValueError):
                        pass
                return font
            except OSError:
                continue
    return ImageFont.load_default()


def format_scene_counter(scene_number: int, total_scenes: int) -> str:
    """Return calibrated 1-based tabular scene counter such as '01 / 07'."""
    total = max(1, int(total_scenes))
    current = max(1, min(int(scene_number), total))
    return f"{current:02d} / {total:02d}"


def _hex_to_rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return (200, 62, 43, alpha)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


KINSOKU_NO_LINE_START = set("。，、；：！？》」』）】”’…·.,;:!?)]}")


def _wrap_chinese_text(
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
    draw: ImageDraw.ImageDraw,
) -> List[str]:
    """Kinsoku-aware Chinese subtitle line-wrapper (prevents orphan punctuation & balances 2-line wraps)."""
    clean = text.strip()
    if not clean:
        return [""]
    full_bbox = draw.textbbox((0, 0), clean, font=font)
    if full_bbox[2] - full_bbox[0] <= max_width:
        return [clean]

    lines: List[str] = []
    current = ""
    for ch in clean:
        candidate = current + ch
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] - bbox[0] <= max_width or not current:
            current = candidate
        elif ch in KINSOKU_NO_LINE_START:
            # Keep hanging punctuation on current line rather than starting next line with orphan '。'
            current = candidate
        else:
            lines.append(current)
            current = ch
    if current:
        lines.append(current)

    # Avoid an awkward trailing 1-3 character stub line by balancing across comma/midpoint
    if len(lines) == 2 and len(lines[1]) <= 4:
        mid = len(clean) // 2
        best_split = mid
        for offset in range(0, min(10, mid)):
            for idx in (mid + offset, mid - offset):
                if 4 < idx < len(clean) - 3 and clean[idx - 1] in "，、；：！？。":
                    best_split = idx
                    break
            else:
                continue
            break
        left_part, right_part = clean[:best_split], clean[best_split:]
        lb = draw.textbbox((0, 0), left_part, font=font)
        rb = draw.textbbox((0, 0), right_part, font=font)
        if (lb[2] - lb[0]) <= max_width and (rb[2] - rb[0]) <= max_width:
            return [left_part, right_part]

    return lines


def format_srt_timestamp(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def build_srt(scenes: List[StoryboardScene], durations: List[float]) -> str:
    """Generate standards-compliant UTF-8 SRT subtitles aligned to actual scene durations."""
    blocks: List[str] = []
    cursor = 0.0
    for idx, (sc, dur) in enumerate(zip(scenes, durations), start=1):
        start_s = cursor + 0.15
        end_s = max(start_s + 0.5, cursor + dur - 0.12)
        blocks.append(
            f"{idx}\n{format_srt_timestamp(start_s)} --> {format_srt_timestamp(end_s)}\n{sc.narration.strip()}\n"
        )
        cursor += dur
    return "\n".join(blocks)


def rasterize_scene_artwork(
    scene: StoryboardScene,
    project: StoryboardProject,
    target_w: int,
    target_h: int,
    out_png: Path,
) -> None:
    """Render scene SVG artwork (without text HUD) to crisp oversampled PNG."""
    svg_str = render_scene_svg(
        scene=scene,
        style=project.style,
        aspect_ratio=project.aspect_ratio,
        include_chapter_header=False,
        include_seal=False,
    )
    # Strip the text tag inside seal so Pillow draws ultra-crisp Chinese text in HUD overlay
    svg_clean = svg_str
    if resvg_py is not None:
        png_bytes = resvg_py.svg_to_bytes(
            svg_string=svg_clean,
            width=target_w,
            height=target_h,
            skip_system_fonts=False,
        )
        out_png.write_bytes(png_bytes)
        return

    # Pure-Pillow graceful fallback if resvg_py were unavailable
    img = Image.new("RGBA", (target_w, target_h), _hex_to_rgba(scene.palette.bg_primary))
    draw = ImageDraw.Draw(img)
    cx, cy = target_w // 2, int(target_h * 0.44)
    r = int(min(target_w, target_h) * 0.25)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=_hex_to_rgba(scene.palette.accent, 140))
    img.save(out_png, format="PNG")


def build_scene_hud_overlay(
    scene: StoryboardScene,
    project: StoryboardProject,
    width: int,
    height: int,
    out_png: Path,
    scene_number: Optional[int] = None,
    total_scenes: Optional[int] = None,
) -> str:
    """Draw razor-sharp Chinese title, seal badge, subtitle bar, and AI watermark overlay.

    Returns the rendered scene counter string (e.g. '01 / 07') for testability and audit logs.
    """
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    is_vertical = height > width
    is_light = project.style == "ink-scroll"

    p = scene.palette
    accent_rgba = _hex_to_rgba(p.accent, 238)
    highlight_rgba = _hex_to_rgba(p.highlight, 245)
    ink_rgba = _hex_to_rgba(p.ink, 252)

    # Resolve accurate 1-based scene_number / total_scenes even if caller omits them or scene.index drifted
    resolved_total = max(1, total_scenes if total_scenes is not None else len(project.scenes))
    if scene_number is None:
        matched = next(
            (idx for idx, item in enumerate(project.scenes, start=1) if item.id == scene.id),
            None,
        )
        resolved_num = matched if matched is not None else scene.index
    else:
        resolved_num = scene_number
    idx_label = format_scene_counter(resolved_num, resolved_total)

    # 1. Top-right visible AI compliance watermark pill (mandatory under 《人工智能生成合成内容标识办法》)
    wm_text = project.compliance.visible_label or VISIBLE_WATERMARK_TEXT
    wm_font = _load_font(FONT_CANDIDATES_REGULAR, 22 if not is_vertical else 20, weight=500)
    wm_bbox = draw.textbbox((0, 0), wm_text, font=wm_font)
    wm_tw = wm_bbox[2] - wm_bbox[0]
    wm_th = wm_bbox[3] - wm_bbox[1]
    pad_x, pad_y = 20, 11
    dot_space = 22
    pill_w = wm_tw + pad_x * 2 + dot_space
    pill_h = wm_th + pad_y * 2
    pill_x2 = width - 42
    pill_x1 = pill_x2 - pill_w
    pill_y1 = 36
    pill_y2 = pill_y1 + pill_h

    pill_bg = (16, 20, 28, 186) if not is_light else (28, 26, 23, 192)
    draw.rounded_rectangle(
        (pill_x1, pill_y1, pill_x2, pill_y2),
        radius=pill_h // 2,
        fill=pill_bg,
        outline=(255, 255, 255, 78),
        width=1,
    )
    dot_cx = pill_x1 + pad_x + 5
    dot_cy = (pill_y1 + pill_y2) // 2
    draw.ellipse((dot_cx - 5, dot_cy - 5, dot_cx + 5, dot_cy + 5), fill=highlight_rgba)
    draw.text(
        (pill_x1 + pad_x + dot_space, pill_y1 + pad_y - 2),
        wm_text,
        font=wm_font,
        fill=(248, 246, 240, 246),
    )

    # 2. Top-left Signature Cinnabar Square Seal (朱砂方印) + Editorial Chapter & Scene Title
    seal_x, seal_y = 54, 40
    seal_size = 62
    draw.rounded_rectangle(
        (seal_x, seal_y, seal_x + seal_size, seal_y + seal_size),
        radius=8,
        fill=accent_rgba,
        outline=highlight_rgba,
        width=2,
    )
    # Embossed inner hairline chop border
    draw.rounded_rectangle(
        (seal_x + 4, seal_y + 4, seal_x + seal_size - 4, seal_y + seal_size - 4),
        radius=5,
        fill=None,
        outline=(255, 248, 238, 130),
        width=1,
    )
    seal_font = _load_font(FONT_CANDIDATES_SERIF, 24, weight=700)
    seal_txt = (scene.seal_text or "智绘")[:2]
    sb = draw.textbbox((0, 0), seal_txt, font=seal_font)
    draw.text(
        (
            seal_x + (seal_size - (sb[2] - sb[0])) // 2 - sb[0],
            seal_y + (seal_size - (sb[3] - sb[1])) // 2 - sb[1],
        ),
        seal_txt,
        font=seal_font,
        fill=(255, 248, 238, 255),
    )

    ch_font = _load_font(FONT_CANDIDATES_BOLD, 24 if not is_vertical else 22, weight=600)
    title_font = _load_font(FONT_CANDIDATES_SERIF, 40 if not is_vertical else 32, weight=700)
    tx = seal_x + seal_size + 18
    title_max_w = max(360, pill_x1 - tx - 28) if not is_vertical else width - tx - 48
    ch_text = f"{scene.chapter}  ·  {project.title}"
    draw.text(
        (tx + 2, seal_y + 2),
        ch_text,
        font=ch_font,
        fill=(8, 12, 18, 120) if not is_light else (255, 250, 240, 175),
    )
    draw.text((tx, seal_y), ch_text, font=ch_font, fill=highlight_rgba if not is_light else accent_rgba)

    title_lines = _wrap_chinese_text(scene.title, title_font, title_max_w, draw)[:1]
    draw.text(
        (tx + 2, seal_y + 34),
        title_lines[0],
        font=title_font,
        fill=(8, 12, 18, 135) if not is_light else (255, 250, 240, 180),
    )
    draw.text((tx, seal_y + 32), title_lines[0], font=title_font, fill=ink_rgba)

    # 3. Bottom Cinema Subtitle Bar with accurate tabular scene counter ('01 / 07' .. '07 / 07')
    sub_font = _load_font(FONT_CANDIDATES_BOLD, 34 if not is_vertical else 30, weight=600)
    margin_x = 112 if not is_vertical else 52
    bar_w = width - margin_x * 2
    # Reserve clean right-hand zone for the '01 / 07' scene counter so text never collides
    inner_max_w = bar_w - 210 if not is_vertical else bar_w - 130
    lines = _wrap_chinese_text(scene.narration, sub_font, inner_max_w, draw)
    line_h = 48 if not is_vertical else 44
    box_h = max(112, len(lines) * line_h + 44)
    box_y2 = height - (54 if not is_vertical else 110)
    box_y1 = box_y2 - box_h

    draw.rounded_rectangle(
        (margin_x, box_y1, width - margin_x, box_y2),
        radius=16,
        fill=(13, 17, 23, 212),
        outline=(255, 255, 255, 58),
        width=2,
    )
    # Left gold/crimson accent bar inside subtitle card
    draw.rounded_rectangle(
        (margin_x + 18, box_y1 + 18, margin_x + 24, box_y2 - 18),
        radius=3,
        fill=highlight_rgba,
    )

    cur_y = box_y1 + (box_h - len(lines) * line_h) // 2 + 1
    for line in lines:
        lb = draw.textbbox((0, 0), line, font=sub_font)
        lw = lb[2] - lb[0]
        lx = (width - lw) // 2
        draw.text((lx, cur_y), line, font=sub_font, fill=(252, 249, 242, 255))
        cur_y += line_h

    # Tabular-nums scene counter pill at top-right of subtitle bar + subtle progress dots
    meta_font = _load_font(FONT_CANDIDATES_MONO, 20 if not is_vertical else 18)
    cb = draw.textbbox((0, 0), idx_label, font=meta_font)
    cw = cb[2] - cb[0]
    cx_pos = width - margin_x - cw - 24
    draw.text((cx_pos, box_y1 + 16), idx_label, font=meta_font, fill=highlight_rgba)

    # Filmstrip scene progress dots right beneath the counter
    dot_count = min(resolved_total, 10)
    dot_gap = 10
    dots_w = dot_count * dot_gap
    dot_start_x = width - margin_x - dots_w - 22
    dot_y = box_y2 - 22
    for d_idx in range(1, dot_count + 1):
        dx = dot_start_x + (d_idx - 1) * dot_gap
        is_cur = d_idx == resolved_num
        is_past = d_idx < resolved_num
        dot_col = accent_rgba if is_cur else (highlight_rgba if is_past else (255, 255, 255, 72))
        r = 3.5 if is_cur else 2.5
        draw.ellipse((dx - r, dot_y - r, dx + r, dot_y + r), fill=dot_col)

    overlay.save(out_png, format="PNG")
    return idx_label


def synthesize_pentatonic_wav(
    duration_sec: float,
    scene_index: int,
    out_wav: Path,
    sample_rate: int = 48000,
) -> None:
    """Generate a clean, pleasant Chinese pentatonic chime + warm ambient stereo WAV."""
    # C major pentatonic frequencies (宫商角徵羽)
    scale = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33]
    root = scale[(scene_index - 1) % len(scale)]
    fifth = root * 1.5
    octave = root * 2.0
    total_samples = int(duration_sec * sample_rate)

    frames = bytearray()
    for i in range(total_samples):
        t = i / sample_rate
        # Smooth overall fade in/out
        fade_in = min(1.0, t / 0.35)
        fade_out = min(1.0, max(0.0, (duration_sec - t) / 0.45))
        env = fade_in * fade_out

        # Initial soft chime strike + warm sustained pad
        chime_env = math.exp(-t * 2.2)
        pad = (
            0.14 * math.sin(2 * math.pi * root * t)
            + 0.08 * math.sin(2 * math.pi * fifth * t + 0.4)
            + 0.04 * math.sin(2 * math.pi * (root * 0.5) * t)
        )
        chime = 0.16 * chime_env * math.sin(2 * math.pi * octave * t)
        # Subtle stereo spread
        left = max(-0.9, min(0.9, (pad + chime) * env))
        right = max(-0.9, min(0.9, (pad * 0.96 + chime * 1.04) * env))
        frames.extend(struct.pack("<hh", int(left * 24000), int(right * 24000)))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))


def _probe_duration(media_path: Path) -> Optional[float]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        return None
    try:
        return float(res.stdout.strip())
    except ValueError:
        return None


async def _try_edge_tts(text: str, voice: str, out_mp3: Path) -> bool:
    if edge_tts is None:
        return False
    try:
        communicator = edge_tts.Communicate(text=text, voice=voice)
        await asyncio.wait_for(communicator.save(str(out_mp3)), timeout=14.0)
        return out_mp3.is_file() and out_mp3.stat().st_size > 1000
    except Exception:  # noqa: BLE001
        return False


def _zoompan_expr(motion: str, frames: int, out_w: int, out_h: int, fps: int) -> str:
    """Build smooth Ken Burns zoompan filter expression."""
    f = max(1, frames)
    if motion == "zoom-in":
        return f"zoompan=z='1+0.08*(on/{f})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={f}:s={out_w}x{out_h}:fps={fps}"
    if motion == "zoom-out":
        return f"zoompan=z='1.09-0.08*(on/{f})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={f}:s={out_w}x{out_h}:fps={fps}"
    if motion == "pan-left":
        return f"zoompan=z='1.08':x='(iw-iw/zoom)*(1-on/{f})':y='ih/2-(ih/zoom/2)':d={f}:s={out_w}x{out_h}:fps={fps}"
    if motion == "pan-right":
        return f"zoompan=z='1.08':x='(iw-iw/zoom)*(on/{f})':y='ih/2-(ih/zoom/2)':d={f}:s={out_w}x{out_h}:fps={fps}"
    if motion == "crane-up":
        return f"zoompan=z='1.08':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{f})':d={f}:s={out_w}x{out_h}:fps={fps}"
    # dramatic-push
    return f"zoompan=z='1+0.12*(on/{f})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={f}:s={out_w}x{out_h}:fps={fps}"


def _render_scene_segment(
    art_png: Path,
    hud_png: Path,
    audio_path: Path,
    is_tts_audio: bool,
    motion: str,
    duration_sec: float,
    out_w: int,
    out_h: int,
    fps: int,
    out_mp4: Path,
) -> None:
    frames = max(fps, int(round(duration_sec * fps)))
    fade_out_start = max(0.0, duration_sec - 0.32)
    zp = _zoompan_expr(motion, frames, out_w, out_h, fps)
    vfilter = (
        f"[0:v]{zp},format=rgba,"
        f"fade=t=in:st=0:d=0.30,fade=t=out:st={fade_out_start:.2f}:d=0.30[bg];"
        f"[bg][1:v]overlay=0:0:shortest=1,format=yuv420p[vout]"
    )
    afilter = (
        f"[2:a]apad=whole_dur={duration_sec:.2f},atrim=0:{duration_sec:.2f},"
        f"aresample=48000,aformat=channel_layouts=stereo[aout]"
        if is_tts_audio
        else f"[2:a]atrim=0:{duration_sec:.2f},aresample=48000,aformat=channel_layouts=stereo[aout]"
    )

    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(art_png),
        "-loop",
        "1",
        "-t",
        f"{duration_sec:.2f}",
        "-i",
        str(hud_png),
        "-i",
        str(audio_path),
        "-filter_complex",
        f"{vfilter};{afilter}",
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-t",
        f"{duration_sec:.2f}",
        "-r",
        str(fps),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "21",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg scene render failed: {res.stderr.strip()}")


async def export_project_bundle(
    req: ExportRequest,
    llm_cfg: RuntimeLLMConfig,
) -> ExportBundleResponse:
    """Render full 1080p MP4, SRT, script, compliance report, and ZIP bundle."""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("FFmpeg 未安装或不在系统 PATH 中，无法渲染 MP4 成片。")

    project = req.project
    out_w, out_h = (1920, 1080) if project.aspect_ratio == "16:9" else (1080, 1920)
    # Oversample slightly for smooth Ken Burns zoompan
    art_w, art_h = int(out_w * 1.12), int(out_h * 1.12)
    fps = req.fps

    job_id = f"render-{uuid.uuid4().hex[:10]}"
    job_dir = RENDERS_DIR / job_id
    work_dir = job_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    segment_paths: List[Path] = []
    actual_durations: List[float] = []
    tts_success_count = 0

    total_scenes = len(project.scenes)
    for scene_num, sc in enumerate(project.scenes, start=1):
        art_png = work_dir / f"scene_{scene_num:02d}_art.png"
        hud_png = work_dir / f"scene_{scene_num:02d}_hud.png"
        seg_mp4 = work_dir / f"scene_{scene_num:02d}.mp4"

        rasterize_scene_artwork(sc, project, art_w, art_h, art_png)
        build_scene_hud_overlay(
            sc,
            project,
            out_w,
            out_h,
            hud_png,
            scene_number=scene_num,
            total_scenes=total_scenes,
        )

        # Dual-track audio: try Edge-TTS first, fallback gracefully to pentatonic ambient WAV
        audio_path = work_dir / f"scene_{scene_num:02d}.mp3"
        is_tts = False
        dur = float(sc.duration_sec)
        if req.include_tts:
            is_tts = await _try_edge_tts(sc.narration, llm_cfg.tts_voice, audio_path)
            if is_tts:
                tts_dur = _probe_duration(audio_path)
                if tts_dur and tts_dur > 0.5:
                    dur = round(max(dur, tts_dur + 0.5), 2)
                tts_success_count += 1

        if not is_tts:
            audio_path = work_dir / f"scene_{scene_num:02d}.wav"
            synthesize_pentatonic_wav(dur, scene_num, audio_path)

        await asyncio.to_thread(
            _render_scene_segment,
            art_png,
            hud_png,
            audio_path,
            is_tts,
            sc.camera_motion,
            dur,
            out_w,
            out_h,
            fps,
            seg_mp4,
        )
        segment_paths.append(seg_mp4)
        actual_durations.append(dur)

    # Concatenate all rendered scene segments into final 1080p MP4 with compliance metadata
    concat_file = work_dir / "concat.txt"
    concat_lines = [f"file '{p.as_posix()}'" for p in segment_paths]
    concat_file.write_text("\n".join(concat_lines), encoding="utf-8")

    final_mp4 = job_dir / "video.mp4"
    compliance_label = project.compliance.visible_label or VISIBLE_WATERMARK_TEXT
    concat_cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_file),
        "-c",
        "copy",
        "-movflags",
        "+faststart",
        "-metadata",
        f"title={project.title}",
        "-metadata",
        "artist=智绘校园 ZhiHui Campus Studio",
        "-metadata",
        f"comment={compliance_label} | AI-Generated Content | {project.compliance.standard}",
        "-metadata",
        f"description={project.subtitle}（{project.theme_category}）",
        str(final_mp4),
    ]
    res = await asyncio.to_thread(
        subprocess.run, concat_cmd, capture_output=True, text=True, check=False
    )
    if res.returncode != 0 or not final_mp4.is_file():
        raise RuntimeError(f"FFmpeg concat failed: {res.stderr.strip()}")

    # Export SRT, Markdown script, Compliance Report (MD + HTML + JSON), and ZIP bundle
    srt_text = build_srt(project.scenes, actual_durations)
    script_md = generate_storyboard_script_md(project)
    report = generate_compliance_report(project, llm_cfg)

    srt_path = job_dir / "subtitles.srt"
    script_path = job_dir / "storyboard_script.md"
    report_md_path = job_dir / "ai_compliance_report.md"
    report_html_path = job_dir / "ai_compliance_report.html"
    meta_json_path = job_dir / "compliance_metadata.json"
    zip_path = job_dir / "zhihui_deliverables_bundle.zip"

    srt_path.write_text(srt_text, encoding="utf-8")
    script_path.write_text(script_md, encoding="utf-8")
    report_md_path.write_text(report.markdown, encoding="utf-8")
    report_html_path.write_text(report.html, encoding="utf-8")
    meta_json_path.write_text(
        json.dumps(report.metadata_json, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fp in (
            final_mp4,
            srt_path,
            script_path,
            report_md_path,
            report_html_path,
            meta_json_path,
        ):
            zf.write(fp, arcname=fp.name)

    # Clean intermediate work files to keep renders dir tidy
    shutil.rmtree(work_dir, ignore_errors=True)

    probed_dur = _probe_duration(final_mp4) or round(sum(actual_durations), 2)
    audio_engine = (
        f"Edge-TTS 中文配音 ({llm_cfg.tts_voice})"
        if tts_success_count == len(project.scenes)
        else (
            f"Edge-TTS + 五声调和声混合轨 ({tts_success_count}/{len(project.scenes)} 幕人声)"
            if tts_success_count > 0
            else "离线五声调东方和声配乐轨（纯算法合成）"
        )
    )

    return ExportBundleResponse(
        job_id=job_id,
        video_url=f"/api/renders/{job_id}/video.mp4",
        srt_url=f"/api/renders/{job_id}/subtitles.srt",
        script_url=f"/api/renders/{job_id}/storyboard_script.md",
        report_md_url=f"/api/renders/{job_id}/ai_compliance_report.md",
        report_html_url=f"/api/renders/{job_id}/ai_compliance_report.html",
        bundle_zip_url=f"/api/renders/{job_id}/zhihui_deliverables_bundle.zip",
        duration_sec=round(probed_dur, 2),
        width=out_w,
        height=out_h,
        audio_engine=audio_engine,
        file_size_bytes=final_mp4.stat().st_size,
        compliance_label=compliance_label,
    )
