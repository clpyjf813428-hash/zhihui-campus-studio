"""Real 1080p MP4, SRT, script, compliance report, and ZIP bundle exporter.

Uses:
- resvg-py (pure Rust SVG rasterizer) for crisp vector-to-PNG rendering
- Pillow for razor-sharp Chinese typography overlays (Noto Serif SC Bold 700,
  Kinsoku subtitle wrapping, accurate 01/07 scene counter, Cinnabar seal, and
  GB 45438-2025 visible AI compliance watermark)
- edge-tts with a fast 2.0s offline circuit breaker + bounded concurrency
  (Semaphore(4)), falling back immediately to style-adapted pure-Python
  Chinese pentatonic / guqin / drum / cyber harmonic audio when offline
- FFmpeg for Ken Burns motion, H.264/AAC 1080p encoding, GB 45438-2025 AIGC
  implicit metadata embedding, and SHA-256 provenance digest calculation
"""

from __future__ import annotations

import asyncio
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
    GB_STANDARD_LABEL,
    VISIBLE_WATERMARK_TEXT,
    audit_project_compliance,
    build_gb45438_aigc_payload,
    compute_file_sha256,
    generate_compliance_report,
    generate_storyboard_script_md,
)
from .config import RENDERS_DIR, RuntimeLLMConfig
from .schemas import ExportBundleResponse, ExportRequest, StoryboardProject, StoryboardScene, VisualStyle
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

# Strictly NO simsun.ttc (ugly unstyled SimSun fallback banned per DESIGN.md & P0-2)
FONT_CANDIDATES_SERIF = [
    r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
    r"C:\Windows\Fonts\STZHONGS.TTF",
    r"C:\Windows\Fonts\simfang.ttf",
    r"C:\Windows\Fonts\STKAITI.TTF",
    r"C:\Windows\Fonts\simkai.ttf",
    r"C:\Windows\Fonts\msyhbd.ttc",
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

KINSOKU_NO_LINE_START = set("。，、；：！？》」』）】”’…·.,;:!?)]}")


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


def _wrap_chinese_text(
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
    draw: ImageDraw.ImageDraw,
) -> List[str]:
    """Kinsoku-aware Chinese subtitle line-wrapper (no orphan punctuation, balanced 2-line splits)."""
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
            current = candidate
        else:
            lines.append(current)
            current = ch
    if current:
        lines.append(current)

    # Balance awkward 1-4 character trailing stub onto two harmonious lines
    if len(lines) == 2 and len(lines[1]) <= 4:
        mid = len(clean) // 2
        best_split = mid
        for offset in range(0, min(12, mid)):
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


def build_srt(
    scenes: List[StoryboardScene],
    durations: List[float],
    compliance_label: str = VISIBLE_WATERMARK_TEXT,
) -> str:
    """Generate UTF-8 SRT subtitles aligned to actual scene durations with AI notice."""
    blocks: List[str] = []
    cursor = 0.0
    for idx, (sc, dur) in enumerate(zip(scenes, durations), start=1):
        start_s = cursor + 0.15
        end_s = max(start_s + 0.5, cursor + dur - 0.12)
        blocks.append(
            f"{idx}\n{format_srt_timestamp(start_s)} --> {format_srt_timestamp(end_s)}\n{sc.narration.strip()}\n"
        )
        cursor += dur
    # GB 45438-2025 AI notice cue at closing tail
    tail_idx = len(scenes) + 1
    tail_start = max(0.0, cursor - 0.10)
    blocks.append(
        f"{tail_idx}\n{format_srt_timestamp(tail_start)} --> {format_srt_timestamp(cursor + 0.40)}\n"
        f"[{compliance_label} | {GB_STANDARD_LABEL}]\n"
    )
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
    if resvg_py is not None:
        png_bytes = resvg_py.svg_to_bytes(
            svg_string=svg_str,
            width=target_w,
            height=target_h,
            skip_system_fonts=False,
        )
        out_png.write_bytes(png_bytes)
        return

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
    """Draw GB 45438-2025 legible watermark, Cinnabar seal, title, and non-overlapping subtitle bar."""
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    is_vertical = height > width
    is_light = project.style == "ink-scroll"

    p = scene.palette
    accent_rgba = _hex_to_rgba(p.accent, 240)
    highlight_rgba = _hex_to_rgba(p.highlight, 245)
    ink_rgba = _hex_to_rgba(p.ink, 252)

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

    # 1. Top-right GB 45438-2025 visible AI compliance watermark (26px 16:9 / 30px 9:16)
    wm_text = project.compliance.visible_label or VISIBLE_WATERMARK_TEXT
    wm_font = _load_font(FONT_CANDIDATES_BOLD, 26 if not is_vertical else 30, weight=600)
    wm_bbox = draw.textbbox((0, 0), wm_text, font=wm_font)
    wm_tw = wm_bbox[2] - wm_bbox[0]
    wm_th = wm_bbox[3] - wm_bbox[1]
    pad_x, pad_y = (22, 12) if not is_vertical else (20, 13)
    dot_space = 24
    pill_w = wm_tw + pad_x * 2 + dot_space
    pill_h = wm_th + pad_y * 2
    pill_x2 = width - 40
    pill_x1 = max(40, pill_x2 - pill_w)
    pill_y1 = 34
    pill_y2 = pill_y1 + pill_h

    pill_bg = (13, 17, 23, 212) if not is_light else (28, 25, 22, 215)
    draw.rounded_rectangle(
        (pill_x1, pill_y1, pill_x2, pill_y2),
        radius=pill_h // 2,
        fill=pill_bg,
        outline=(255, 255, 255, 92),
        width=2,
    )
    dot_cx = pill_x1 + pad_x + 6
    dot_cy = (pill_y1 + pill_y2) // 2
    draw.ellipse((dot_cx - 6, dot_cy - 6, dot_cx + 6, dot_cy + 6), fill=highlight_rgba)
    draw.text(
        (pill_x1 + pad_x + dot_space, pill_y1 + pad_y - wm_bbox[1]),
        wm_text,
        font=wm_font,
        fill=(252, 249, 242, 252),
    )

    # 2. Top-left Signature Cinnabar Square Seal + Editorial Chapter & Title
    # In 9:16 vertical mode, push title block BELOW watermark pill so they NEVER collide!
    seal_x = 52 if not is_vertical else 44
    seal_y = 38 if not is_vertical else (pill_y2 + 24)
    seal_size = 64 if not is_vertical else 60
    draw.rounded_rectangle(
        (seal_x, seal_y, seal_x + seal_size, seal_y + seal_size),
        radius=8,
        fill=accent_rgba,
        outline=highlight_rgba,
        width=2,
    )
    draw.rounded_rectangle(
        (seal_x + 4, seal_y + 4, seal_x + seal_size - 4, seal_y + seal_size - 4),
        radius=5,
        fill=None,
        outline=(255, 248, 238, 138),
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

    ch_font = _load_font(FONT_CANDIDATES_BOLD, 24 if not is_vertical else 24, weight=600)
    title_font = _load_font(FONT_CANDIDATES_SERIF, 40 if not is_vertical else 34, weight=700)
    tx = seal_x + seal_size + 18
    title_max_w = max(360, pill_x1 - tx - 32) if not is_vertical else (width - tx - 44)
    ch_text = f"{scene.chapter}  ·  {project.title}"
    draw.text(
        (tx + 2, seal_y + 2),
        ch_text,
        font=ch_font,
        fill=(8, 12, 18, 120) if not is_light else (255, 250, 240, 180),
    )
    draw.text((tx, seal_y), ch_text, font=ch_font, fill=highlight_rgba if not is_light else accent_rgba)

    title_lines = _wrap_chinese_text(scene.title, title_font, title_max_w, draw)[:1]
    draw.text(
        (tx + 2, seal_y + 34),
        title_lines[0],
        font=title_font,
        fill=(8, 12, 18, 140) if not is_light else (255, 250, 240, 185),
    )
    draw.text((tx, seal_y + 32), title_lines[0], font=title_font, fill=ink_rgba)

    # 3. Bottom Cinema Subtitle Bar with Dedicated Right Safe Zone (>= 180px) & Dynamic Font Scaling
    margin_x = 104 if not is_vertical else 44
    bar_x1 = margin_x
    bar_x2 = width - margin_x
    bar_w = bar_x2 - bar_x1
    badge_zone_w = 196 if not is_vertical else 148
    text_area_x1 = bar_x1 + 38
    text_area_x2 = bar_x2 - badge_zone_w
    inner_max_w = max(240, text_area_x2 - text_area_x1 - 24)

    # Dynamically step down font size if long narration exceeds 2 lines so it NEVER crowds artwork
    sub_size = 34 if not is_vertical else 30
    min_sub_size = 26 if not is_vertical else 24
    sub_font = _load_font(FONT_CANDIDATES_BOLD, sub_size, weight=600)
    lines = _wrap_chinese_text(scene.narration, sub_font, inner_max_w, draw)
    while len(lines) > 2 and sub_size > min_sub_size:
        sub_size -= 2
        sub_font = _load_font(FONT_CANDIDATES_BOLD, sub_size, weight=600)
        lines = _wrap_chinese_text(scene.narration, sub_font, inner_max_w, draw)

    line_h = int(sub_size * 1.42)
    box_h = max(112, len(lines) * line_h + 44)
    box_y2 = height - (52 if not is_vertical else 110)
    box_y1 = box_y2 - box_h

    draw.rounded_rectangle(
        (bar_x1, box_y1, bar_x2, box_y2),
        radius=16,
        fill=(13, 17, 23, 218),
        outline=(255, 255, 255, 62),
        width=2,
    )
    # Left Vermilion/Gold bar
    draw.rounded_rectangle(
        (bar_x1 + 16, box_y1 + 18, bar_x1 + 22, box_y2 - 18),
        radius=3,
        fill=highlight_rgba,
    )
    # Subtle vertical separator isolating right-hand scene counter safe zone
    div_x = bar_x2 - badge_zone_w + 10
    draw.line((div_x, box_y1 + 20, div_x, box_y2 - 20), fill=(255, 255, 255, 42), width=1)

    # Center subtitle lines inside the left text safe zone (guaranteed zero overlap with right counter!)
    text_zone_center = (text_area_x1 + text_area_x2) // 2
    cur_y = box_y1 + (box_h - len(lines) * line_h) // 2
    for line in lines:
        lb = draw.textbbox((0, 0), line, font=sub_font)
        lw = lb[2] - lb[0]
        lx = max(text_area_x1, text_zone_center - lw // 2)
        draw.text((lx, cur_y), line, font=sub_font, fill=(252, 249, 242, 255))
        cur_y += line_h

    # Dedicated right-hand scene counter ('01 / 07') + progress dots
    meta_font = _load_font(FONT_CANDIDATES_MONO, 22 if not is_vertical else 20)
    cb = draw.textbbox((0, 0), idx_label, font=meta_font)
    cw = cb[2] - cb[0]
    zone_cx = (div_x + bar_x2) // 2
    draw.text((zone_cx - cw // 2, box_y1 + 24), idx_label, font=meta_font, fill=highlight_rgba)

    dot_count = min(resolved_total, 10)
    dot_gap = 12
    dots_w = (dot_count - 1) * dot_gap
    dot_start_x = zone_cx - dots_w // 2
    dot_y = box_y2 - 30
    for d_idx in range(1, dot_count + 1):
        dx = dot_start_x + (d_idx - 1) * dot_gap
        is_cur = d_idx == resolved_num
        is_past = d_idx < resolved_num
        dot_col = accent_rgba if is_cur else (highlight_rgba if is_past else (255, 255, 255, 76))
        r = 4.0 if is_cur else 2.6
        draw.ellipse((dx - r, dot_y - r, dx + r, dot_y + r), fill=dot_col)

    overlay.save(out_png, format="PNG")
    return idx_label


def synthesize_pentatonic_wav(
    duration_sec: float,
    scene_index: int,
    out_wav: Path,
    sample_rate: int = 48000,
    style: VisualStyle = "guochao",
) -> None:
    """Generate style-adapted Oriental harmonic audio (guqin/bianzhong/drum/cyber pulse) when offline."""
    # C major pentatonic scale (宫商角徵羽)
    scale = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33]
    base_idx = (scene_index - 1) % len(scale)
    root = scale[base_idx]
    third_p = scale[(base_idx + 2) % len(scale)]
    fifth_p = scale[(base_idx + 3) % len(scale)]
    octave = root * 2.0
    total_samples = int(duration_sec * sample_rate)

    # Pre-plan plucked arpeggio strike times for organic musicality
    arpeggio = [
        (0.05, root, 0.24),
        (0.65, third_p, 0.19),
        (1.30, fifth_p, 0.20),
        (2.10, octave, 0.16),
        (3.20, fifth_p, 0.17),
        (4.15, third_p, 0.15),
    ]

    frames = bytearray()
    for i in range(total_samples):
        t = i / sample_rate
        fade_in = min(1.0, t / 0.25)
        fade_out = min(1.0, max(0.0, (duration_sec - t) / 0.45))
        env = fade_in * fade_out

        sig_l = 0.0
        sig_r = 0.0

        if style == "woodblock":
            # Deep Chinese ceremonial drum rhythmic pulse + bright fifth bell
            beat_t = t % 1.1
            drum_env = math.exp(-beat_t * 7.5)
            drum = 0.28 * drum_env * math.sin(2 * math.pi * (88.0 + 36.0 * drum_env) * beat_t)
            bell_env = math.exp(-t * 1.4)
            bell = 0.18 * bell_env * (
                math.sin(2 * math.pi * root * t) + 0.42 * math.sin(2 * math.pi * (root * 1.5) * t)
            )
            pad = 0.08 * math.sin(2 * math.pi * (root * 0.5) * t)
            sig_l = drum + bell + pad
            sig_r = drum * 0.96 + bell * 1.04 + pad
        elif style == "cyber-guard":
            # Crisp clean electronic radar pulse + airy harmonic fifth pad
            pulse_t = t % 0.75
            pulse_env = math.exp(-pulse_t * 11.0)
            blip = 0.18 * pulse_env * math.sin(2 * math.pi * octave * pulse_t)
            sub_pulse = 0.14 * math.exp(-(t % 1.5) * 4.5) * math.sin(2 * math.pi * (root * 0.5) * t)
            pad = 0.10 * math.sin(2 * math.pi * root * t) + 0.06 * math.sin(2 * math.pi * (root * 1.5) * t + 0.3)
            sig_l = blip * 0.9 + sub_pulse + pad
            sig_r = blip * 1.1 + sub_pulse + pad * 0.95
        else:
            # Guqin / Bianzhong plucked pentatonic arpeggio with rich overtone decay (guochao / ink-scroll)
            pluck = 0.0
            for onset, freq, amp in arpeggio:
                if t >= onset:
                    dt = t - onset
                    decay = math.exp(-dt * 2.6)
                    overtone = math.exp(-dt * 6.0)
                    pluck += amp * (
                        decay * math.sin(2 * math.pi * freq * dt)
                        + 0.38 * overtone * math.sin(2 * math.pi * freq * 2.0 * dt)
                        + 0.15 * overtone * math.sin(2 * math.pi * freq * 3.0 * dt)
                    )
            warm_pad = 0.07 * math.sin(2 * math.pi * (root * 0.5) * t) + 0.05 * math.sin(2 * math.pi * root * t)
            sig_l = pluck * 0.98 + warm_pad
            sig_r = pluck * 1.02 + warm_pad * 0.96

        left = max(-0.92, min(0.92, sig_l * env))
        right = max(-0.92, min(0.92, sig_r * env))
        frames.extend(struct.pack("<hh", int(left * 25000), int(right * 25000)))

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


async def _try_edge_tts(
    text: str,
    voice: str,
    out_mp3: Path,
    timeout_sec: float = 10.0,
) -> bool:
    if edge_tts is None:
        return False
    try:
        communicator = edge_tts.Communicate(text=text, voice=voice)
        await asyncio.wait_for(communicator.save(str(out_mp3)), timeout=timeout_sec)
        return out_mp3.is_file() and out_mp3.stat().st_size > 1000
    except Exception:  # noqa: BLE001
        return False


async def synthesize_project_audio_tracks(
    scenes: List[StoryboardScene],
    work_dir: Path,
    voice: str,
    style: VisualStyle,
    include_tts: bool,
    probe_timeout_sec: float = 2.5,
) -> Tuple[List[Path], List[bool], List[float], int, bool]:
    """Synthesize all scene audio tracks with a fast offline circuit breaker + bounded concurrency.

    - Probes scene 1 with a tight timeout (`probe_timeout_sec`, default 2.5s).
    - If offline / restricted campus network fails the first probe, trips `circuit_tripped=True`
      immediately so remaining scenes NEVER hang (avoids 7 x 14s = 98s stall!).
    - When online, synthesizes remaining scenes concurrently with Semaphore(4).
    """
    n = len(scenes)
    audio_paths: List[Path] = [work_dir / f"scene_{i:02d}.wav" for i in range(1, n + 1)]
    is_tts_flags: List[bool] = [False] * n
    durations: List[float] = [float(sc.duration_sec) for sc in scenes]
    circuit_tripped = False

    if include_tts and n > 0:
        # Fast probe on scene 1 (2.5s timeout trips circuit immediately on offline networks)
        first_mp3 = work_dir / "scene_01.mp3"
        first_ok = await _try_edge_tts(
            scenes[0].narration,
            voice,
            first_mp3,
            timeout_sec=probe_timeout_sec,
        )
        if first_ok:
            audio_paths[0] = first_mp3
            is_tts_flags[0] = True
            tts_dur = _probe_duration(first_mp3)
            if tts_dur and tts_dur > 0.5:
                durations[0] = round(max(durations[0], tts_dur + 0.5), 2)

            # Bounded concurrency for remaining scenes (limit 4)
            sem = asyncio.Semaphore(4)

            async def _synth_one(idx0: int) -> None:
                nonlocal circuit_tripped
                if circuit_tripped:
                    return
                async with sem:
                    if circuit_tripped:
                        return
                    mp3_p = work_dir / f"scene_{idx0 + 1:02d}.mp3"
                    ok = await _try_edge_tts(scenes[idx0].narration, voice, mp3_p, timeout_sec=10.0)
                    if ok:
                        audio_paths[idx0] = mp3_p
                        is_tts_flags[idx0] = True
                        d = _probe_duration(mp3_p)
                        if d and d > 0.5:
                            durations[idx0] = round(max(durations[idx0], d + 0.5), 2)
                    else:
                        circuit_tripped = True

            if n > 1:
                await asyncio.gather(*(_synth_one(i) for i in range(1, n)))
        else:
            circuit_tripped = True

    # Generate style-adapted offline harmonic WAV for any scene without TTS
    for i in range(n):
        if not is_tts_flags[i]:
            wav_p = work_dir / f"scene_{i + 1:02d}.wav"
            await asyncio.to_thread(synthesize_pentatonic_wav, durations[i], i + 1, wav_p, 48000, style)
            audio_paths[i] = wav_p

    tts_success_count = sum(1 for f in is_tts_flags if f)
    return audio_paths, is_tts_flags, durations, tts_success_count, circuit_tripped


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
    """Render full 1080p MP4, SRT, script, GB 45438 compliance report, and ZIP bundle."""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("FFmpeg 未安装或不在系统 PATH 中，无法渲染 MP4 成片。")

    project = req.project
    audit = audit_project_compliance(project)
    if not audit.passed:
        raise ValueError(audit.format_error_detail())

    out_w, out_h = (1920, 1080) if project.aspect_ratio == "16:9" else (1080, 1920)
    art_w, art_h = int(out_w * 1.12), int(out_h * 1.12)
    fps = req.fps

    job_id = f"render-{uuid.uuid4().hex[:10]}"
    job_dir = RENDERS_DIR / job_id
    work_dir = job_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Fast-probe & concurrent audio synthesis (circuit-breaks immediately when offline)
    audio_paths, is_tts_flags, actual_durations, tts_success_count, _ = (
        await synthesize_project_audio_tracks(
            scenes=project.scenes,
            work_dir=work_dir,
            voice=llm_cfg.tts_voice,
            style=project.style,
            include_tts=req.include_tts,
        )
    )

    # 2. Rasterize SVG artwork + Pillow HUD overlay + FFmpeg Ken Burns segment render
    segment_paths: List[Path] = []
    total_scenes = len(project.scenes)
    for idx0, sc in enumerate(project.scenes):
        scene_num = idx0 + 1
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

        await asyncio.to_thread(
            _render_scene_segment,
            art_png,
            hud_png,
            audio_paths[idx0],
            is_tts_flags[idx0],
            sc.camera_motion,
            actual_durations[idx0],
            out_w,
            out_h,
            fps,
            seg_mp4,
        )
        segment_paths.append(seg_mp4)

    # 3. Concatenate segments with GB 45438-2025 structured AIGC implicit metadata
    concat_file = work_dir / "concat.txt"
    concat_lines = [f"file '{p.as_posix()}'" for p in segment_paths]
    concat_file.write_text("\n".join(concat_lines), encoding="utf-8")

    final_mp4 = job_dir / "video.mp4"
    compliance_label = project.compliance.visible_label or VISIBLE_WATERMARK_TEXT
    aigc_json = json.dumps(
        build_gb45438_aigc_payload(project, job_id=job_id),
        ensure_ascii=False,
        separators=(",", ":"),
    )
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
        f"comment={compliance_label} | AIGC={aigc_json}",
        "-metadata",
        f"description={project.subtitle}（{project.theme_category}） | {GB_STANDARD_LABEL}",
        str(final_mp4),
    ]
    res = await asyncio.to_thread(
        subprocess.run, concat_cmd, capture_output=True, text=True, check=False
    )
    if res.returncode != 0 or not final_mp4.is_file():
        raise RuntimeError(f"FFmpeg concat failed: {res.stderr.strip()}")

    # Compute final MP4 SHA-256 digest for provenance integrity in report & metadata JSON
    video_sha256 = compute_file_sha256(final_mp4)

    # 4. Export SRT (with AI notice), Markdown script, Compliance Report (MD + HTML + JSON), and ZIP
    srt_text = build_srt(project.scenes, actual_durations, compliance_label=compliance_label)
    script_md = generate_storyboard_script_md(project)
    report = generate_compliance_report(
        project,
        llm_cfg,
        job_id=job_id,
        video_sha256=video_sha256,
    )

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

    shutil.rmtree(work_dir, ignore_errors=True)

    probed_dur = _probe_duration(final_mp4) or round(sum(actual_durations), 2)
    audio_engine = (
        f"Edge-TTS 中文配音 ({llm_cfg.tts_voice})"
        if tts_success_count == len(project.scenes)
        else (
            f"Edge-TTS + 风格化五声调和声混合轨 ({tts_success_count}/{len(project.scenes)} 幕人声)"
            if tts_success_count > 0
            else f"离线风格化东方和声配乐轨（{project.style} · 纯算法合成）"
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
