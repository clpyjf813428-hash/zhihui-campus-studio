"""High-craft multi-layered procedural SVG editorial engine for ZhiHui Campus Studio.

Generates 100% original, zero-external-IP Oriental & Editorial SVG artworks
with foreground, midground, background, architectural/landscape/character
silhouettes, and atmospheric materiality for all 4 visual styles
(woodblock, guochao, cyber-guard, ink-scroll) and 16 campus/cultural motifs.
Adapts cleanly to both 16:9 (1920x1080) and 9:16 (1080x1920) frames without
cut-off horizon edges.
"""

from __future__ import annotations

import html
import math

from .schemas import AspectRatio, StoryboardScene, VisualStyle


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _render_style_defs_and_backdrop(
    style: VisualStyle,
    scene: StoryboardScene,
    w: int,
    h: int,
) -> tuple[str, str]:
    """Build <defs> gradients/patterns and style-authentic atmospheric backdrop layers."""
    p = scene.palette
    cx = w / 2
    cy = h * (0.45 if w >= h else 0.41)
    is_light = style == "ink-scroll"

    defs = f"""
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p.bg_primary}" />
      <stop offset="55%" stop-color="{p.bg_secondary}" />
      <stop offset="100%" stop-color="{p.bg_primary}" />
    </linearGradient>
    <radialGradient id="focalGlow" cx="{cx/w*100:.1f}%" cy="{cy/h*100:.1f}%" r="58%">
      <stop offset="0%" stop-color="{p.highlight}" stop-opacity="{'0.34' if not is_light else '0.30'}" />
      <stop offset="48%" stop-color="{p.accent}" stop-opacity="{'0.16' if not is_light else '0.12'}" />
      <stop offset="100%" stop-color="{p.bg_primary}" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="horizonMist" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p.highlight}" stop-opacity="0" />
      <stop offset="55%" stop-color="{p.bg_secondary}" stop-opacity="{'0.42' if not is_light else '0.32'}" />
      <stop offset="100%" stop-color="{p.bg_primary}" stop-opacity="{'0.88' if not is_light else '0.72'}" />
    </linearGradient>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p.highlight}" />
      <stop offset="100%" stop-color="{p.accent}" />
    </linearGradient>
    <linearGradient id="waterReflect" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p.highlight}" stop-opacity="0.26" />
      <stop offset="45%" stop-color="{p.accent}" stop-opacity="0.14" />
      <stop offset="100%" stop-color="{p.bg_primary}" stop-opacity="0.82" />
    </linearGradient>
    <radialGradient id="vignette" cx="50%" cy="48%" r="72%">
      <stop offset="58%" stop-color="{p.bg_primary}" stop-opacity="0" />
      <stop offset="100%" stop-color="{p.bg_primary}" stop-opacity="{'0.52' if not is_light else '0.24'}" />
    </radialGradient>
    <pattern id="woodHatch" width="28" height="28" patternUnits="userSpaceOnUse" patternTransform="rotate(-26)">
      <line x1="0" y1="0" x2="0" y2="28" stroke="{p.ink}" stroke-width="1.3" stroke-opacity="0.09" />
      <line x1="9" y1="0" x2="9" y2="28" stroke="{p.accent}" stroke-width="0.9" stroke-opacity="0.08" />
      <line x1="19" y1="4" x2="19" y2="24" stroke="{p.highlight}" stroke-width="0.7" stroke-opacity="0.06" />
    </pattern>
    <pattern id="guochaoLattice" width="72" height="72" patternUnits="userSpaceOnUse">
      <path d="M 36 0 L 72 36 L 36 72 L 0 36 Z" fill="none" stroke="{p.highlight}" stroke-width="0.8" stroke-opacity="0.07" />
      <circle cx="36" cy="36" r="2.2" fill="{p.highlight}" fill-opacity="0.08" />
    </pattern>
    <pattern id="cyberGrid" width="60" height="60" patternUnits="userSpaceOnUse">
      <path d="M 60 0 L 0 0 0 60" fill="none" stroke="{p.accent}" stroke-width="1" stroke-opacity="0.13" />
      <circle cx="0" cy="0" r="1.6" fill="{p.accent}" fill-opacity="0.22" />
    </pattern>
    <pattern id="paperGrain" width="64" height="64" patternUnits="userSpaceOnUse">
      <circle cx="10" cy="14" r="1.1" fill="{p.ink}" fill-opacity="0.055" />
      <circle cx="34" cy="30" r="1.2" fill="{p.highlight}" fill-opacity="0.08" />
      <circle cx="52" cy="12" r="0.9" fill="{p.accent}" fill-opacity="0.05" />
      <line x1="4" y1="42" x2="28" y2="43" stroke="{p.ink}" stroke-width="0.7" stroke-opacity="0.045" />
      <line x1="36" y1="54" x2="58" y2="53" stroke="{p.ink}" stroke-width="0.6" stroke-opacity="0.04" />
    </pattern>
    """

    layers = [
        f'<rect width="{w}" height="{h}" fill="url(#bgGrad)" />',
        f'<rect width="{w}" height="{h}" fill="url(#focalGlow)" />',
    ]

    if style == "woodblock":
        layers.append(f'<rect width="{w}" height="{h}" fill="url(#woodHatch)" />')
        # Carved sun-ray woodcut burst
        rays = []
        for deg in range(0, 360, 10):
            rad = math.radians(deg)
            x2 = cx + math.cos(rad) * max(w, h) * 0.92
            y2 = cy + math.sin(rad) * max(w, h) * 0.92
            sw = 2.4 if deg % 30 == 0 else 1.2
            op = 0.13 if deg % 30 == 0 else 0.06
            rays.append(
                f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{p.highlight}" stroke-width="{sw}" stroke-opacity="{op}" />'
            )
        layers.append(f'<g>{"".join(rays)}</g>')
        # Distant woodcut mountain range spanning full canvas width
        layers.append(
            f'<path d="M 0 {h*0.76:.0f} L {w*0.12:.0f} {h*0.58:.0f} L {w*0.24:.0f} {h*0.68:.0f} '
            f'L {w*0.38:.0f} {h*0.52:.0f} L {w*0.54:.0f} {h*0.64:.0f} L {w*0.72:.0f} {h*0.50:.0f} '
            f'L {w*0.88:.0f} {h*0.62:.0f} L {w} {h*0.56:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.bg_primary}" fill-opacity="0.52" />'
        )

    elif style == "guochao":
        layers.append(f'<rect width="{w}" height="{h}" fill="url(#guochaoLattice)" />')
        # Concentric gilded astronomical & solar rings
        for r, op, dash in (
            (min(w, h) * 0.30, 0.24, ""),
            (min(w, h) * 0.42, 0.16, 'stroke-dasharray="14 8"'),
            (min(w, h) * 0.55, 0.10, ""),
        ):
            layers.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" '
                f'stroke="{p.highlight}" stroke-width="1.8" stroke-opacity="{op}" {dash} />'
            )
        # Layered distant mountain & cloud ribbons spanning 0..w
        layers.append(
            f'<path d="M 0 {h*0.68:.0f} Q {w*0.16:.0f} {h*0.54:.0f} {w*0.33:.0f} {h*0.64:.0f} '
            f'T {w*0.68:.0f} {h*0.58:.0f} T {w} {h*0.65:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.ink}" fill-opacity="0.11" />'
        )
        cloud_y = h * 0.74
        layers.append(
            f'<path d="M 0 {cloud_y:.0f} Q {w*0.18:.0f} {cloud_y-58:.0f} {w*0.36:.0f} {cloud_y-14:.0f} '
            f'T {w*0.72:.0f} {cloud_y-24:.0f} T {w} {cloud_y-6:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.bg_primary}" fill-opacity="0.52" />'
        )
        layers.append(
            f'<path d="M 0 {cloud_y+36:.0f} Q {w*0.25:.0f} {cloud_y-12:.0f} {w*0.52:.0f} {cloud_y+20:.0f} '
            f'T {w} {cloud_y+18:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.accent}" fill-opacity="0.14" />'
        )

    elif style == "cyber-guard":
        layers.append(f'<rect width="{w}" height="{h}" fill="url(#cyberGrid)" />')
        # Distant campus/city digital skyline across full width
        skyline_pts = [
            f"0,{h*0.73:.0f}",
            f"{w*0.06:.0f},{h*0.73:.0f}", f"{w*0.06:.0f},{h*0.63:.0f}", f"{w*0.11:.0f},{h*0.63:.0f}", f"{w*0.11:.0f},{h*0.70:.0f}",
            f"{w*0.17:.0f},{h*0.70:.0f}", f"{w*0.17:.0f},{h*0.58:.0f}", f"{w*0.23:.0f},{h*0.58:.0f}", f"{w*0.23:.0f},{h*0.72:.0f}",
            f"{w*0.34:.0f},{h*0.72:.0f}", f"{w*0.34:.0f},{h*0.65:.0f}", f"{w*0.42:.0f},{h*0.65:.0f}", f"{w*0.42:.0f},{h*0.73:.0f}",
            f"{w*0.58:.0f},{h*0.73:.0f}", f"{w*0.58:.0f},{h*0.64:.0f}", f"{w*0.66:.0f},{h*0.64:.0f}", f"{w*0.66:.0f},{h*0.72:.0f}",
            f"{w*0.77:.0f},{h*0.72:.0f}", f"{w*0.77:.0f},{h*0.57:.0f}", f"{w*0.84:.0f},{h*0.57:.0f}", f"{w*0.84:.0f},{h*0.69:.0f}",
            f"{w*0.91:.0f},{h*0.69:.0f}", f"{w*0.91:.0f},{h*0.61:.0f}", f"{w*0.96:.0f},{h*0.61:.0f}", f"{w*0.96:.0f},{h*0.73:.0f}",
            f"{w},{h*0.73:.0f}", f"{w},{h}", f"0,{h}",
        ]
        layers.append(f'<polygon points="{" ".join(skyline_pts)}" fill="{p.bg_primary}" fill-opacity="0.62" />')
        # Perspective horizon grid lines
        hy = h * 0.73
        layers.append(
            f'<line x1="0" y1="{hy:.0f}" x2="{w}" y2="{hy:.0f}" stroke="{p.accent}" stroke-width="1.6" stroke-opacity="0.45" />'
        )
        for i in range(-8, 9):
            bx = cx + i * (w * 0.13)
            layers.append(
                f'<line x1="{cx + i*44:.1f}" y1="{hy:.0f}" x2="{bx:.1f}" y2="{h}" '
                f'stroke="{p.accent}" stroke-width="1" stroke-opacity="0.24" />'
            )
        for row in (0.78, 0.84, 0.91):
            layers.append(
                f'<line x1="0" y1="{h*row:.0f}" x2="{w}" y2="{h*row:.0f}" '
                f'stroke="{p.accent}" stroke-width="0.9" stroke-opacity="0.18" />'
            )

    else:  # ink-scroll
        layers.append(f'<rect width="{w}" height="{h}" fill="url(#paperGrain)" />')
        # Far, mid, and lower misty ink wash mountains spanning edge-to-edge
        layers.append(
            f'<path d="M 0 {h*0.66:.0f} Q {w*0.14:.0f} {h*0.44:.0f} {w*0.30:.0f} {h*0.58:.0f} '
            f'T {w*0.62:.0f} {h*0.48:.0f} T {w} {h*0.58:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.ink}" fill-opacity="0.07" />'
        )
        layers.append(
            f'<path d="M 0 {h*0.74:.0f} Q {w*0.22:.0f} {h*0.54:.0f} {w*0.44:.0f} {h*0.68:.0f} '
            f'T {w*0.82:.0f} {h*0.58:.0f} L {w} {h*0.66:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.ink}" fill-opacity="0.12" />'
        )
        layers.append(
            f'<path d="M 0 {h*0.82:.0f} Q {w*0.28:.0f} {h*0.72:.0f} {w*0.56:.0f} {h*0.80:.0f} '
            f'T {w} {h*0.76:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.bg_primary}" fill-opacity="0.58" />'
        )

    # Ambient golden/accent floating embers or paper petals (deterministic from scene index)
    sparks = []
    seed = scene.index * 41
    for i in range(26):
        px = ((seed + i * 197) % 90 + 5) / 100.0 * w
        py = ((seed * 3 + i * 131) % 68 + 8) / 100.0 * h
        r = 1.8 + (i % 4) * 1.3
        op = 0.20 + (i % 3) * 0.16
        col = p.highlight if i % 2 == 0 else p.accent
        sparks.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r:.1f}" fill="{col}" fill-opacity="{op:.2f}" />')
    layers.append(f'<g>{"".join(sparks)}</g>')

    return defs, "\n".join(layers)


def _render_foreground_frame(style: VisualStyle, scene: StoryboardScene, w: int, h: int) -> str:
    """Subtle editorial framing overlay (vignette + style-authentic border motifs)."""
    p = scene.palette
    parts: list[str] = [f'<rect width="{w}" height="{h}" fill="url(#vignette)" />']

    if style == "woodblock":
        m = 30
        parts.append(
            f'<rect x="{m}" y="{m}" width="{w-2*m}" height="{h-2*m}" fill="none" '
            f'stroke="{p.ink}" stroke-width="3.2" stroke-opacity="0.34" />'
        )
        parts.append(
            f'<rect x="{m+10}" y="{m+10}" width="{w-2*(m+10)}" height="{h-2*(m+10)}" fill="none" '
            f'stroke="{p.accent}" stroke-width="1.5" stroke-opacity="0.48" stroke-dasharray="20 8" />'
        )
    elif style == "guochao":
        pad = 32
        arm = 68
        for (x0, y0, dx, dy) in (
            (pad, pad, 1, 1),
            (w - pad, pad, -1, 1),
            (pad, h - pad, 1, -1),
            (w - pad, h - pad, -1, -1),
        ):
            parts.append(
                f'<path d="M {x0} {y0 + dy*arm} L {x0} {y0} L {x0 + dx*arm} {y0} '
                f'M {x0 + dx*14} {y0 + dy*arm*0.66} L {x0 + dx*14} {y0 + dy*14} L {x0 + dx*arm*0.66} {y0 + dy*14}" '
                f'fill="none" stroke="{p.highlight}" stroke-width="2.2" stroke-opacity="0.48" />'
            )
    elif style == "cyber-guard":
        m = 32
        parts.append(
            f'<path d="M {m} {m+54} L {m} {m} L {m+76} {m} M {w-m-76} {m} L {w-m} {m} L {w-m} {m+54} '
            f'M {m} {h-m-54} L {m} {h-m} L {m+76} {h-m} M {w-m-76} {h-m} L {w-m} {h-m} L {w-m} {h-m-54}" '
            f'fill="none" stroke="{p.accent}" stroke-width="2.4" stroke-opacity="0.56" />'
        )
    else:  # ink-scroll
        m = 30
        parts.append(
            f'<rect x="{m}" y="{m}" width="{w-2*m}" height="{h-2*m}" fill="none" '
            f'stroke="{p.accent}" stroke-width="1.5" stroke-opacity="0.38" />'
        )
        parts.append(
            f'<rect x="{m+8}" y="{m+8}" width="{w-2*(m+8)}" height="{h-2*(m+8)}" fill="none" '
            f'stroke="{p.ink}" stroke-width="0.9" stroke-opacity="0.24" />'
        )
    return "\n".join(parts)


def _render_pine_silhouette(cx: float, base_y: float, scale: float, fill: str, opacity: float = 0.85) -> str:
    """Stylized Oriental pine tree silhouette for landscape/campus framing."""
    return (
        f'<g transform="translate({cx:.1f},{base_y:.1f}) scale({scale:.2f})" fill="{fill}" fill-opacity="{opacity:.2f}">'
        f'<path d="M -7 0 C -5 -55 -2 -110 2 -165 L 10 -165 C 8 -108 11 -52 14 0 Z" />'
        f'<ellipse cx="-24" cy="-148" rx="44" ry="15" />'
        f'<ellipse cx="28" cy="-164" rx="48" ry="16" />'
        f'<ellipse cx="4" cy="-192" rx="54" ry="18" />'
        f'<ellipse cx="-32" cy="-112" rx="38" ry="13" />'
        f'<ellipse cx="34" cy="-124" rx="40" ry="13" />'
        f'</g>'
    )


def _render_student_silhouette(cx: float, base_y: float, scale: float, fill: str, opacity: float = 0.85) -> str:
    """Minimal editorial silhouette of a university student walking/holding a book."""
    return (
        f'<g transform="translate({cx:.1f},{base_y:.1f}) scale({scale:.2f})" fill="{fill}" fill-opacity="{opacity:.2f}">'
        f'<circle cx="0" cy="-94" r="13" />'
        f'<path d="M -16 -76 C -16 -82 16 -82 16 -76 L 22 -30 L 12 -30 L 14 0 L 3 0 L 0 -32 L -4 -32 L -8 0 L -19 0 L -14 -32 L -22 -34 Z" />'
        f'<rect x="11" y="-58" width="16" height="22" rx="2" transform="rotate(-10 11 -58)" />'
        f'</g>'
    )


def _render_motif(scene: StoryboardScene, w: int, h: int) -> str:
    """Render full-bleed multi-layered editorial illustration for all 16 motifs."""
    p = scene.palette
    cx = w / 2
    cy = h * (0.45 if w >= h else 0.41)
    scale = min(w, h) / 1080.0
    m = scene.motif

    parts: list[str] = [f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">']

    if m == "voiceprint-wave":
        # Environmental framing: nocturnal dorm windows on left + telemetry signal tower on right
        parts.append(f'<rect x="-920" y="-260" width="230" height="440" rx="14" fill="{p.bg_primary}" fill-opacity="0.52" stroke="{p.accent}" stroke-width="1.5" stroke-opacity="0.28" />')
        for r_idx in range(4):
            for c_idx in range(3):
                lit = (r_idx + c_idx + scene.index) % 3 == 0
                wx = -892 + c_idx * 64
                wy = -225 + r_idx * 76
                parts.append(
                    f'<rect x="{wx}" y="{wy}" width="42" height="48" rx="4" '
                    f'fill="{p.highlight if lit else p.accent}" fill-opacity="{"0.24" if lit else "0.08"}" />'
                )
        # Right-side biometric telemetry readout card
        parts.append(f'<rect x="650" y="-235" width="245" height="360" rx="12" fill="{p.bg_primary}" fill-opacity="0.58" stroke="{p.highlight}" stroke-width="1.6" stroke-opacity="0.38" />')
        for li in range(7):
            ly = -195 + li * 42
            lw = 110 + ((li * 37 + scene.index * 19) % 90)
            col = p.highlight if li in (2, 5) else p.accent
            parts.append(f'<rect x="676" y="{ly}" width="{lw}" height="10" rx="5" fill="{col}" fill-opacity="0.52" />')
            parts.append(f'<rect x="676" y="{ly+16}" width="190" height="3" fill="{p.ink}" fill-opacity="0.16" />')
        # Wide panoramic acoustic rings + equalizer spanning midground
        parts.append(f'<circle cx="0" cy="-10" r="285" fill="{p.bg_primary}" fill-opacity="0.48" stroke="{p.accent}" stroke-width="2.2" stroke-opacity="0.42" />')
        parts.append(f'<circle cx="0" cy="-10" r="220" fill="none" stroke="{p.accent}" stroke-width="1.6" stroke-dasharray="10 8" stroke-opacity="0.48" />')
        parts.append(f'<line x1="-880" y1="-10" x2="880" y2="-10" stroke="{p.accent}" stroke-width="1.5" stroke-opacity="0.30" />')
        for i in range(-28, 29):
            x = i * 24
            amp = int(28 + 168 * abs(math.sin(i * 0.38 + scene.index)) * math.exp(-abs(i) / 18.0))
            is_spike = abs(i - 5) <= 3
            col = p.highlight if is_spike else p.accent
            parts.append(
                f'<rect x="{x-6}" y="{-10-amp}" width="12" height="{amp*2}" rx="6" '
                f'fill="{col}" fill-opacity="{"0.94" if is_spike else "0.74"}" />'
            )
        # Dual harmonic sine carrier waves across full frame
        pts_main = " ".join(f"{x},{-10 + math.sin(x*0.02 + scene.index)*92:.1f}" for x in range(-860, 861, 20))
        pts_sub = " ".join(f"{x},{-10 + math.cos(x*0.015 - scene.index)*54:.1f}" for x in range(-860, 861, 20))
        parts.append(f'<polyline points="{pts_sub}" fill="none" stroke="{p.accent}" stroke-width="2" stroke-opacity="0.45" />')
        parts.append(f'<polyline points="{pts_main}" fill="none" stroke="{p.ink}" stroke-width="3.2" stroke-opacity="0.78" />')
        # Anomaly loupe & callout vector
        parts.append(f'<circle cx="120" cy="-152" r="46" fill="{p.highlight}" fill-opacity="0.16" stroke="{p.highlight}" stroke-width="3.5" />')
        parts.append(f'<line x1="154" y1="-182" x2="265" y2="-238" stroke="{p.highlight}" stroke-width="2.5" />')
        parts.append(f'<line x1="265" y1="-238" x2="415" y2="-238" stroke="{p.highlight}" stroke-width="2.5" />')
        parts.append(f'<circle cx="265" cy="-238" r="6" fill="{p.highlight}" />')
        parts.append(f'<rect x="285" y="-262" width="120" height="16" rx="4" fill="{p.highlight}" fill-opacity="0.72" />')

    elif m == "deepfake-split":
        # Left zone: Authentic warm campus study & portrait silhouette
        parts.append(f'<rect x="-920" y="-295" width="905" height="620" fill="{p.accent}" fill-opacity="0.06" />')
        # Right zone: Synthetic algorithmic grid + falling pixel shards
        parts.append(f'<rect x="15" y="-295" width="905" height="620" fill="{p.highlight}" fill-opacity="0.07" />')
        for k in range(14):
            rx = 220 + (k * 53) % 640
            ry = -245 + (k * 71) % 440
            rw = 24 + (k % 4) * 16
            parts.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="12" rx="2" fill="{p.highlight}" fill-opacity="0.28" />')
            lx = -840 + (k * 49) % 520
            parts.append(f'<circle cx="{lx}" cy="{ry}" r="{6 + (k % 3)*4}" fill="{p.accent}" fill-opacity="0.18" />')
        # Central biometric dual-mask frame
        parts.append(f'<circle cx="0" cy="-15" r="285" fill="none" stroke="{p.accent}" stroke-width="1.8" stroke-dasharray="14 10" stroke-opacity="0.45" />')
        parts.append(f'<ellipse cx="0" cy="-15" rx="205" ry="248" fill="{p.bg_primary}" fill-opacity="0.72" stroke="{p.ink}" stroke-width="2.5" stroke-opacity="0.42" />')
        # Left authentic face silhouette + shoulder
        parts.append(f'<path d="M 0 -235 C -145 -235 -195 -120 -178 24 C -162 140 -88 218 0 228 Z" fill="{p.accent}" fill-opacity="0.24" stroke="{p.accent}" stroke-width="3.6" />')
        parts.append(f'<path d="M -108 -42 Q -68 -68 -32 -42" fill="none" stroke="{p.ink}" stroke-width="4.5" stroke-linecap="round" />')
        parts.append(f'<circle cx="-72" cy="-12" r="10" fill="{p.ink}" fill-opacity="0.88" />')
        parts.append(f'<path d="M -90 95 Q -44 120 0 116" fill="none" stroke="{p.ink}" stroke-width="4.2" stroke-linecap="round" />')
        parts.append(f'<path d="M -320 325 C -270 218 -140 198 0 198 L 0 325 Z" fill="{p.accent}" fill-opacity="0.22" />')
        # Right triangulated synthetic wireframe mask + shoulder
        parts.append(f'<path d="M 0 -235 L 128 -178 L 190 -48 L 160 110 L 84 198 L 0 228 Z" fill="{p.highlight}" fill-opacity="0.20" stroke="{p.highlight}" stroke-width="3.2" />')
        mesh = [
            (0, -235, 76, -100), (76, -100, 190, -48), (0, -64, 76, -100),
            (0, -64, 134, 36), (76, -100, 134, 36), (134, 36, 160, 110),
            (0, 84, 134, 36), (0, 84, 84, 198), (134, 36, 84, 198),
            (76, -100, 145, -135), (134, 36, 225, 18),
        ]
        for x1, y1, x2, y2 in mesh:
            parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{p.highlight}" stroke-width="2" stroke-opacity="0.78" />')
            parts.append(f'<circle cx="{x2}" cy="{y2}" r="5.2" fill="{p.ink}" />')
        # Sweeping vertical split laser + horizontal biometric scan bar
        parts.append(f'<line x1="0" y1="-320" x2="0" y2="335" stroke="{p.highlight}" stroke-width="4.2" />')
        parts.append(f'<rect x="-460" y="-16" width="920" height="8" fill="{p.accent}" fill-opacity="0.46" />')
        # Corner biometric reticles
        for sx, sy in ((-380, -195), (380, -195), (-380, 175), (380, 175)):
            dx = 28 if sx < 0 else -28
            dy = 28 if sy < 0 else -28
            parts.append(f'<path d="M {sx} {sy+dy} L {sx} {sy} L {sx+dx} {sy}" fill="none" stroke="{p.ink}" stroke-width="2.5" stroke-opacity="0.6" />')

    elif m == "campus-shield":
        # Full-bleed horizon campus skyline & trees sheltered by geodesic digital dome
        parts.append(
            f'<path d="M -1080 285 L -1080 185 L -840 185 L -790 120 L -740 185 L -580 185 '
            f'L -580 140 L -410 140 L -410 185 L 410 185 L 410 135 L 590 135 L 590 185 '
            f'L 760 185 L 810 118 L 860 185 L 1080 185 L 1080 720 L -1080 720 Z" '
            f'fill="{p.bg_primary}" fill-opacity="0.76" />'
        )
        # Panoramic protective geodesic arc spanning wide campus
        parts.append(f'<path d="M -780 245 A 780 560 0 0 1 780 245" fill="{p.accent}" fill-opacity="0.08" stroke="{p.accent}" stroke-width="2.6" stroke-dasharray="16 10" stroke-opacity="0.58" />')
        parts.append(f'<path d="M -610 245 A 610 430 0 0 1 610 245" fill="none" stroke="{p.highlight}" stroke-width="1.8" stroke-opacity="0.42" />')
        # Central hero polygonal security shield
        parts.append(f'<circle cx="0" cy="-15" r="275" fill="none" stroke="{p.accent}" stroke-width="2" stroke-dasharray="12 10" stroke-opacity="0.45" />')
        parts.append(
            f'<path d="M 0 -260 L 218 -175 L 196 38 C 175 156 90 226 0 268 '
            f'C -90 226 -175 156 -196 38 L -218 -175 Z" '
            f'fill="{p.bg_primary}" fill-opacity="0.84" stroke="url(#accentGrad)" stroke-width="6.5" />'
        )
        parts.append(
            f'<path d="M 0 -218 L 175 -148 L 156 26 C 140 124 72 184 0 218 '
            f'C -72 184 -140 124 -156 26 L -175 -148 Z" '
            f'fill="{p.accent}" fill-opacity="0.18" stroke="{p.accent}" stroke-width="2.2" />'
        )
        # Protected Chinese academy hall inside shield
        parts.append(f'<path d="M -126 30 Q 0 -18 126 30 L 106 30 L 106 106 L -106 106 L -106 30 Z" fill="{p.ink}" fill-opacity="0.90" />')
        parts.append(f'<path d="M -144 30 Q 0 -64 144 30 L 118 38 L -118 38 Z" fill="{p.highlight}" />')
        for x in (-68, -24, 24, 68):
            parts.append(f'<rect x="{x-9}" y="42" width="18" height="62" fill="{p.bg_primary}" />')
        # Checkmark badge crest
        parts.append(f'<circle cx="0" cy="-120" r="38" fill="{p.accent}" fill-opacity="0.30" stroke="{p.highlight}" stroke-width="3.2" />')
        parts.append(f'<path d="M -17 -120 L -4 -106 L 19 -134" fill="none" stroke="{p.highlight}" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round" />')
        # Safe student silhouettes walking along protected campus avenue
        parts.append(_render_student_silhouette(-430, 265, 1.05, p.ink, 0.78))
        parts.append(_render_student_silhouette(-360, 272, 0.92, p.accent, 0.72))
        parts.append(_render_student_silhouette(390, 268, 1.0, p.ink, 0.78))
        parts.append(_render_pine_silhouette(-660, 270, 1.15, p.ink, 0.42))
        parts.append(_render_pine_silhouette(665, 270, 1.1, p.ink, 0.42))

    elif m == "cyber-alert":
        # Wide cyber-defense command radar + intercepted threat vectors
        for r in (105, 185, 265, 360):
            parts.append(f'<circle cx="0" cy="-12" r="{r}" fill="none" stroke="{p.accent}" stroke-width="1.8" stroke-opacity="{0.46 if r < 300 else 0.24}" />')
        parts.append(f'<path d="M 0 -12 L 235 -215 A 315 315 0 0 1 312 34 Z" fill="{p.highlight}" fill-opacity="0.24" />')
        parts.append(f'<line x1="-880" y1="-12" x2="880" y2="-12" stroke="{p.accent}" stroke-width="1.4" stroke-opacity="0.34" />')
        parts.append(f'<line x1="0" y1="-340" x2="0" y2="320" stroke="{p.accent}" stroke-width="1.4" stroke-opacity="0.34" />')
        # Left & right signal relay towers + blocked threat lines
        for tx in (-660, 660):
            parts.append(f'<polygon points="{tx-28},260 {tx+28},260 {tx+8},-110 {tx-8},-110" fill="{p.ink}" fill-opacity="0.32" />')
            parts.append(f'<circle cx="{tx}" cy="-120" r="14" fill="{p.accent}" />')
            parts.append(f'<circle cx="{tx}" cy="-120" r="34" fill="none" stroke="{p.accent}" stroke-width="2" stroke-opacity="0.45" />')
            parts.append(f'<line x1="{tx}" y1="-120" x2="{0 if tx < 0 else 185}" y2="{-12 if tx < 0 else -115}" stroke="{p.highlight}" stroke-width="2" stroke-dasharray="10 8" stroke-opacity="0.58" />')
        # Central precision warning prism
        parts.append(f'<polygon points="0,-152 146,96 -146,96" fill="{p.bg_primary}" fill-opacity="0.88" stroke="{p.highlight}" stroke-width="6.5" stroke-linejoin="round" />')
        parts.append(f'<polygon points="0,-116 106,74 -106,74" fill="{p.highlight}" fill-opacity="0.12" />')
        parts.append(f'<line x1="0" y1="-72" x2="0" y2="24" stroke="{p.highlight}" stroke-width="13" stroke-linecap="round" />')
        parts.append(f'<circle cx="0" cy="58" r="9" fill="{p.highlight}" />')
        # Tracked anomaly blips with callout brackets
        for bx, by in ((-225, -135), (218, -142), (242, 92), (-255, 108)):
            parts.append(f'<circle cx="{bx}" cy="{by}" r="10" fill="{p.highlight}" />')
            parts.append(f'<circle cx="{bx}" cy="{by}" r="24" fill="none" stroke="{p.accent}" stroke-width="2" stroke-opacity="0.62" />')
            parts.append(f'<line x1="{bx+26 if bx > 0 else bx-26}" y1="{by}" x2="{bx+110 if bx > 0 else bx-110}" y2="{by}" stroke="{p.accent}" stroke-width="1.8" stroke-opacity="0.52" />')

    elif m == "apricot-altar":
        # Full-bleed Qufu temple courtyard base + distant ancient roof silhouettes
        parts.append(
            f'<path d="M -1080 210 L -1080 140 L -780 140 L -710 95 L -640 140 L 640 140 '
            f'L 715 92 L 790 140 L 1080 140 L 1080 720 L -1080 720 Z" '
            f'fill="{p.ink}" fill-opacity="0.16" />'
        )
        # Radiant gilded sunrise halo behind Apricot Altar
        parts.append(f'<circle cx="0" cy="-58" r="248" fill="{p.highlight}" fill-opacity="0.22" />')
        parts.append(f'<circle cx="0" cy="-58" r="188" fill="{p.accent}" fill-opacity="0.26" />')
        # Upper octagonal upturned Confucian roof with ridge finial
        parts.append(
            f'<path d="M 0 -248 L 22 -214 C 76 -160 148 -130 222 -118 L 182 -94 L -182 -94 '
            f'L -222 -118 C -148 -130 -76 -160 -22 -214 Z" fill="{p.ink}" />'
        )
        parts.append(f'<circle cx="0" cy="-258" r="12" fill="{p.highlight}" />')
        # Gilded upper plaque & bracket beams (斗拱)
        parts.append(f'<rect x="-172" y="-94" width="344" height="34" fill="{p.highlight}" fill-opacity="0.86" />')
        parts.append(f'<rect x="-48" y="-88" width="96" height="24" rx="3" fill="{p.accent}" />')
        # Sweeping lower double eaves
        parts.append(
            f'<path d="M -178 -60 L 178 -60 C 234 -46 278 -30 318 -16 L 274 8 L -274 8 '
            f'L -318 -16 C -278 -30 -234 -46 -178 -60 Z" fill="{p.accent}" />'
        )
        # Vermilion colonnade pillars + glowing stone tablet inside pavilion
        parts.append(f'<rect x="-32" y="34" width="64" height="128" rx="6" fill="{p.highlight}" fill-opacity="0.32" stroke="{p.highlight}" stroke-width="2.5" />')
        for x in (-168, -68, 68, 168):
            parts.append(f'<rect x="{x-12}" y="8" width="24" height="156" fill="{p.accent}" />')
            parts.append(f'<rect x="{x-16}" y="156" width="32" height="10" fill="{p.highlight}" />')
        # Tiered marble plinth, balustrade, and wide courtyard terrace spanning full frame
        parts.append(f'<rect x="-265" y="164" width="530" height="24" rx="4" fill="{p.ink}" fill-opacity="0.88" />')
        parts.append(f'<rect x="-330" y="188" width="660" height="28" rx="4" fill="{p.ink}" fill-opacity="0.72" />')
        parts.append(f'<rect x="-1080" y="216" width="2160" height="500" fill="{p.bg_primary}" fill-opacity="0.54" />')
        # Framing ancient cypress/pine trees on far flanks
        parts.append(_render_pine_silhouette(-760, 224, 1.45, p.ink, 0.56))
        parts.append(_render_pine_silhouette(770, 224, 1.38, p.ink, 0.52))
        # Sweeping gnarled apricot blossom branches (古杏花枝) from left & right foreground
        parts.append(f'<path d="M -980 120 Q -740 10 -530 62 T -230 -18" fill="none" stroke="{p.ink}" stroke-width="10" stroke-linecap="round" stroke-opacity="0.82" />')
        parts.append(f'<path d="M 980 85 Q 760 -20 550 38 T 275 -32" fill="none" stroke="{p.ink}" stroke-width="8" stroke-linecap="round" stroke-opacity="0.76" />')
        blossoms = [
            (-790, 58), (-680, 32), (-560, 56), (-445, 22), (-330, 8), (-245, -18),
            (760, 28), (640, 12), (520, 34), (395, -4), (295, -28),
        ]
        for bx, by in blossoms:
            parts.append(f'<circle cx="{bx}" cy="{by}" r="14" fill="{p.highlight}" fill-opacity="0.92" />')
            parts.append(f'<circle cx="{bx+8}" cy="{by-7}" r="9" fill="{p.accent}" fill-opacity="0.88" />')
        # Scholar/student silhouettes approaching Apricot Altar
        parts.append(_render_student_silhouette(-430, 232, 0.92, p.ink, 0.72))
        parts.append(_render_student_silhouette(445, 234, 0.88, p.ink, 0.68))

    elif m == "campus-gate":
        # Full-bleed dawn horizon + perspective avenue + side campus buildings
        parts.append(f'<circle cx="0" cy="-70" r="245" fill="{p.highlight}" fill-opacity="0.25" />')
        parts.append(f'<rect x="-1080" y="185" width="2160" height="535" fill="{p.bg_primary}" fill-opacity="0.62" />')
        parts.append(f'<polygon points="-105,185 105,185 480,420 -480,420" fill="{p.highlight}" fill-opacity="0.20" />')
        parts.append(f'<line x1="0" y1="185" x2="0" y2="420" stroke="{p.highlight}" stroke-width="2" stroke-dasharray="18 14" stroke-opacity="0.45" />')
        # Grand central ceremonial archway + sweeping side wing gates
        parts.append(f'<path d="M -215 -140 Q 0 -192 215 -140 L 252 -102 L -252 -102 Z" fill="{p.accent}" />')
        parts.append(f'<path d="M -420 -66 Q -310 -104 -188 -66 L -175 -38 L -445 -38 Z" fill="{p.ink}" fill-opacity="0.92" />')
        parts.append(f'<path d="M 188 -66 Q 310 -104 420 -66 L 445 -38 L 175 -38 Z" fill="{p.ink}" fill-opacity="0.92" />')
        parts.append(f'<rect x="-204" y="-102" width="408" height="48" fill="{p.highlight}" fill-opacity="0.92" />')
        parts.append(f'<rect x="-118" y="-92" width="236" height="28" rx="4" fill="{p.accent}" />')
        for x in (-360, -162, 162, 360):
            parts.append(f'<rect x="{x-18}" y="-54" width="36" height="240" fill="{p.ink}" fill-opacity="0.92" />')
            parts.append(f'<rect x="{x-24}" y="176" width="48" height="14" fill="{p.highlight}" />')
        # Central grand sunlit portal arch
        parts.append(f'<path d="M -110 186 L -110 22 A 110 110 0 0 1 110 22 L 110 186 Z" fill="{p.highlight}" fill-opacity="0.18" stroke="{p.highlight}" stroke-width="3.5" />')
        # Flanking campus pines & brick wall extending across full frame
        parts.append(f'<rect x="-1080" y="135" width="700" height="52" fill="{p.ink}" fill-opacity="0.48" />')
        parts.append(f'<rect x="380" y="135" width="700" height="52" fill="{p.ink}" fill-opacity="0.48" />')
        parts.append(_render_pine_silhouette(-620, 186, 1.35, p.ink, 0.72))
        parts.append(_render_pine_silhouette(-790, 188, 1.15, p.ink, 0.54))
        parts.append(_render_pine_silhouette(610, 186, 1.38, p.ink, 0.72))
        parts.append(_render_pine_silhouette(785, 188, 1.12, p.ink, 0.54))
        # Dynamic university student silhouettes walking into campus dawn
        parts.append(_render_student_silhouette(-180, 278, 1.12, p.ink, 0.84))
        parts.append(_render_student_silhouette(165, 286, 1.05, p.ink, 0.80))
        parts.append(_render_student_silhouette(238, 270, 0.92, p.accent, 0.78))
        # Soaring dawn birds
        for bx, by in ((-360, -175), (-295, -210), (315, -195), (385, -162)):
            parts.append(f'<path d="M {bx-18} {by+5} Q {bx-6} {by-9} {bx} {by} Q {bx+7} {by-10} {bx+20} {by+4}" fill="none" stroke="{p.highlight}" stroke-width="2.8" stroke-linecap="round" />')

    elif m == "torch-beacon":
        # Rich woodcut/heroic landscape + blazing torch + pioneer trail of light (NEVER a bare floating icon!)
        # Full-bleed rugged mountain silhouettes below & around
        parts.append(
            f'<path d="M -1080 285 L -820 45 L -590 160 L -360 15 L -160 155 L 155 148 '
            f'L 395 22 L 640 152 L 860 55 L 1080 185 L 1080 720 L -1080 720 Z" '
            f'fill="{p.ink}" fill-opacity="0.28" />'
        )
        parts.append(
            f'<path d="M -1080 325 L -740 145 L -460 225 L -215 110 L 0 205 L 220 115 '
            f'L 510 218 L 780 132 L 1080 265 L 1080 720 L -1080 720 Z" '
            f'fill="{p.bg_primary}" fill-opacity="0.82" />'
        )
        # Radiant sculpted dawn rays behind flame
        for deg in range(-88, 89, 11):
            rad = math.radians(deg - 90)
            r_len = 520 if abs(deg) % 22 == 0 else 360
            parts.append(
                f'<line x1="0" y1="-95" x2="{math.cos(rad)*r_len:.1f}" y2="{-95 + math.sin(rad)*r_len:.1f}" '
                f'stroke="{p.highlight}" stroke-width="{4.5 if r_len > 400 else 2.2}" stroke-opacity="0.26" />'
            )
        # Glowing circular halo behind blazing flame
        parts.append(f'<circle cx="0" cy="-120" r="195" fill="{p.accent}" fill-opacity="0.22" />')
        parts.append(f'<circle cx="0" cy="-120" r="128" fill="{p.highlight}" fill-opacity="0.24" />')
        # Multi-layered sculpted flame tongues
        parts.append(f'<path d="M 0 -295 C 102 -205 130 -105 72 -18 C 44 18 16 32 0 36 C -16 32 -44 18 -72 -18 C -130 -105 -102 -205 0 -295 Z" fill="{p.accent}" />')
        parts.append(f'<path d="M -42 -210 C -84 -155 -88 -82 -44 -20 L 0 18 L 44 -20 C 88 -82 84 -155 42 -210 C 32 -152 14 -128 0 -232 C -14 -128 -32 -152 -42 -210 Z" fill="{p.highlight}" />')
        parts.append(f'<path d="M 0 -158 C 28 -112 34 -58 14 -16 L 0 8 L -14 -16 C -34 -58 -28 -112 0 -158 Z" fill="{p.ink}" fill-opacity="0.90" />')
        # Sculpted ceremonial torch brazier & carved stone pillar
        parts.append(f'<rect x="-98" y="16" width="196" height="16" rx="4" fill="{p.highlight}" />')
        parts.append(f'<polygon points="-86,32 86,32 58,82 -58,82" fill="{p.ink}" />')
        parts.append(f'<polygon points="-38,82 38,82 24,290 -24,290" fill="{p.ink}" fill-opacity="0.94" />')
        parts.append(f'<line x1="0" y1="82" x2="0" y2="270" stroke="{p.accent}" stroke-width="4" stroke-opacity="0.65" />')
        # Winding trail of companion lanterns & pioneer silhouettes along mountain ridge
        trail_pts = [(-680, 175), (-520, 198), (-370, 158), (360, 165), (535, 196), (710, 168)]
        for tx, ty in trail_pts:
            parts.append(f'<circle cx="{tx}" cy="{ty-24}" r="18" fill="{p.highlight}" fill-opacity="0.28" />')
            parts.append(f'<circle cx="{tx}" cy="{ty-24}" r="5.5" fill="{p.highlight}" />')
            parts.append(_render_student_silhouette(tx, ty + 48, 0.72, p.ink, 0.76))

    elif m == "scroll-archive":
        # Classical study backdrop: round moon-gate lattice window + bamboo shadow + warm oil lamp
        parts.append(f'<circle cx="-540" cy="-120" r="185" fill="{p.highlight}" fill-opacity="0.14" stroke="{p.highlight}" stroke-width="3" stroke-opacity="0.38" />')
        # Bamboo shadows across the moon window
        parts.append(f'<path d="M -620 45 Q -570 -85 -505 -255" fill="none" stroke="{p.ink}" stroke-width="6" stroke-opacity="0.32" />')
        parts.append(f'<path d="M -555 55 Q -515 -65 -445 -225" fill="none" stroke="{p.ink}" stroke-width="4.5" stroke-opacity="0.24" />')
        # Warm brass scholar's desk lamp on the right casting light cone
        parts.append(f'<circle cx="620" cy="-65" r="165" fill="{p.highlight}" fill-opacity="0.24" />')
        parts.append(f'<path d="M 555 190 L 685 190 L 645 148 L 595 148 Z" fill="{p.ink}" fill-opacity="0.84" />')
        parts.append(f'<rect x="614" y="10" width="12" height="140" fill="{p.highlight}" />')
        parts.append(f'<path d="M 548 16 L 692 16 L 664 -74 L 576 -74 Z" fill="{p.accent}" fill-opacity="0.88" stroke="{p.highlight}" stroke-width="3" />')
        # Full-bleed wooden scholar desk horizon
        parts.append(f'<rect x="-1080" y="185" width="2160" height="535" fill="{p.bg_primary}" fill-opacity="0.72" />')
        parts.append(f'<line x1="-1080" y1="185" x2="1080" y2="185" stroke="{p.highlight}" stroke-width="2.5" stroke-opacity="0.45" />')
        # Stacked classical thread-bound books on left desk
        for bi in range(3):
            by = 148 - bi * 26
            parts.append(f'<rect x="-780" y="{by}" width="175" height="22" rx="3" fill="{p.accent if bi == 1 else p.ink}" fill-opacity="0.82" stroke="{p.highlight}" stroke-width="1.5" />')
        # Hero unfurled illuminated handscroll in center
        parts.append(f'<rect x="-330" y="-168" width="660" height="332" rx="8" fill="{p.ink}" fill-opacity="0.94" stroke="{p.highlight}" stroke-width="4.5" />')
        parts.append(f'<rect x="-302" y="-144" width="604" height="284" fill="none" stroke="{p.accent}" stroke-width="2" stroke-opacity="0.62" />')
        for rx in (-350, 322):
            parts.append(f'<rect x="{rx}" y="-198" width="28" height="392" rx="11" fill="{p.accent}" stroke="{p.highlight}" stroke-width="2.5" />')
            parts.append(f'<circle cx="{rx+14}" cy="-198" r="15" fill="{p.highlight}" />')
            parts.append(f'<circle cx="{rx+14}" cy="194" r="15" fill="{p.highlight}" />')
        # Classical vertical calligraphy strokes + miniature landscape sketch inside scroll
        for col_x in range(-250, 255, 44):
            parts.append(f'<line x1="{col_x}" y1="-126" x2="{col_x}" y2="124" stroke="{p.accent}" stroke-width="1.2" stroke-opacity="0.34" />')
            for row_y in range(-104, 102, 28):
                bar_h = 17 if (col_x + row_y) % 3 != 0 else 10
                parts.append(f'<rect x="{col_x-15}" y="{row_y}" width="8" height="{bar_h}" rx="2" fill="{p.bg_primary}" fill-opacity="0.68" />')
        parts.append(f'<rect x="-272" y="54" width="48" height="48" rx="4" fill="{p.accent}" />')

    elif m == "bronze-chimes":
        # Full-bleed ritual music hall floor + flanking lacquered columns & palace lanterns
        parts.append(f'<rect x="-1080" y="210" width="2160" height="510" fill="{p.bg_primary}" fill-opacity="0.62" />')
        parts.append(f'<line x1="-1080" y1="210" x2="1080" y2="210" stroke="{p.highlight}" stroke-width="2.2" stroke-opacity="0.42" />')
        for colx in (-790, 750):
            parts.append(f'<rect x="{colx}" y="-380" width="42" height="590" fill="{p.accent}" fill-opacity="0.32" />')
        # Expansive acoustic sound ripples radiating across hall
        for r in (140, 240, 350, 470):
            parts.append(f'<circle cx="0" cy="8" r="{r}" fill="none" stroke="{p.highlight}" stroke-width="2" stroke-opacity="{0.34 if r < 300 else 0.16}" stroke-dasharray="12 10" />')
        # Ceremonial lacquered double-tier chime rack with upturned dragon-finial beam ends
        parts.append(f'<path d="M -385 -186 Q -350 -220 -318 -182 L 318 -182 Q 350 -220 385 -186 L 355 -158 L -355 -158 Z" fill="{p.accent}" />')
        parts.append(f'<rect x="-320" y="-22" width="640" height="20" rx="6" fill="{p.accent}" />')
        parts.append(f'<rect x="-305" y="-175" width="26" height="385" fill="{p.ink}" fill-opacity="0.90" />')
        parts.append(f'<rect x="279" y="-175" width="26" height="385" fill="{p.ink}" fill-opacity="0.90" />')
        parts.append(f'<rect x="-375" y="196" width="750" height="24" rx="6" fill="{p.ink}" />')
        # Hanging silk tassels on beam ends
        for tx in (-360, 360):
            parts.append(f'<line x1="{tx}" y1="-158" x2="{tx}" y2="-48" stroke="{p.highlight}" stroke-width="3.5" />')
            parts.append(f'<ellipse cx="{tx}" cy="-44" rx="12" ry="18" fill="{p.accent}" stroke="{p.highlight}" stroke-width="2" />')
        # Upper tier bronze bells (9 bells)
        for idx, bx in enumerate(range(-224, 225, 56)):
            bh = 86 + (4 - abs(idx - 4)) * 9
            parts.append(f'<line x1="{bx}" y1="-158" x2="{bx}" y2="-135" stroke="{p.highlight}" stroke-width="3" />')
            parts.append(f'<polygon points="{bx-16},-135 {bx+16},-135 {bx+22},{-135+bh} {bx-22},{-135+bh}" fill="{p.highlight}" stroke="{p.ink}" stroke-width="2.4" />')
        # Lower tier grand bronze bells (5 bells)
        for idx, bx in enumerate(range(-208, 209, 104)):
            bh = 134 + (2 - abs(idx - 2)) * 14
            parts.append(f'<line x1="{bx}" y1="-2" x2="{bx}" y2="20" stroke="{p.highlight}" stroke-width="4" />')
            parts.append(f'<polygon points="{bx-26},20 {bx+26},20 {bx+38},{20+bh} {bx-38},{20+bh}" fill="{p.accent}" fill-opacity="0.90" stroke="{p.highlight}" stroke-width="3" />')
            parts.append(f'<line x1="{bx-22}" y1="{20+bh*0.56:.0f}" x2="{bx+22}" y2="{20+bh*0.56:.0f}" stroke="{p.highlight}" stroke-width="3" />')

    elif m == "taishan-sunrise":
        # Full-bleed panoramic Mount Tai (ZERO cut-off vertical edges: spans -1080..+1080!)
        # Bold vermilion rising sun + layered halo rings
        parts.append(f'<circle cx="140" cy="-150" r="175" fill="{p.highlight}" fill-opacity="0.22" />')
        parts.append(f'<circle cx="140" cy="-150" r="126" fill="{p.accent}" fill-opacity="0.90" />')
        # Stratum 1: Far misty mountain chain edge-to-edge
        parts.append(
            f'<path d="M -1080 185 L -840 -10 L -610 85 L -375 -75 L -165 48 L 65 -112 '
            f'L 285 30 L 540 -78 L 795 36 L 1080 -35 L 1080 720 L -1080 720 Z" '
            f'fill="{p.ink}" fill-opacity="0.24" />'
        )
        # Stratum 2: Towering central Mount Tai peak + sunlit facet + South Heaven Gate (南天门) silhouette
        parts.append(
            f'<path d="M -1080 260 L -690 60 L -360 155 L -140 -35 L -10 -205 L 155 -20 '
            f'L 425 130 L 745 20 L 1080 195 L 1080 720 L -1080 720 Z" '
            f'fill="{p.ink}" fill-opacity="0.72" />'
        )
        parts.append(f'<path d="M -10 -205 L 55 -68 L -62 -22 Z" fill="{p.highlight}" fill-opacity="0.54" />')
        # Tiny iconic South Heaven Gate temple crown near summit
        parts.append(f'<path d="M -42 -192 Q -10 -216 22 -192 L 16 -184 L -36 -184 Z" fill="{p.accent}" />')
        parts.append(f'<rect x="-30" y="-184" width="40" height="16" fill="{p.ink}" />')
        # Stratum 3: Edge-to-edge flowing golden-rimmed sea of clouds (泰山云海)
        parts.append(
            f'<path d="M -1080 128 Q -780 62 -460 118 T 140 104 T 740 126 T 1080 102 '
            f'L 1080 720 L -1080 720 Z" fill="{p.bg_primary}" fill-opacity="0.76" />'
        )
        parts.append(
            f'<path d="M -1080 165 Q -720 112 -360 154 T 340 144 T 1080 158" '
            f'fill="none" stroke="{p.highlight}" stroke-width="4.2" stroke-opacity="0.68" />'
        )
        parts.append(
            f'<path d="M -1080 225 Q -620 175 -220 218 T 520 205 T 1080 220 L 1080 720 L -1080 720 Z" '
            f'fill="{p.ink}" fill-opacity="0.16" />'
        )
        # Foreground cliff & iconic welcoming pine (迎客松) on left edge
        parts.append(f'<polygon points="-1080,340 -680,175 -560,340" fill="{p.ink}" fill-opacity="0.86" />')
        parts.append(_render_pine_silhouette(-710, 190, 1.5, p.ink, 0.90))
        # V-formation of gliding cranes
        for cx0, cy0 in ((-295, -165), (-220, -205), (-355, -120), (-150, -172)):
            parts.append(f'<path d="M {cx0-24} {cy0+7} Q {cx0-9} {cy0-11} {cx0} {cy0} Q {cx0+10} {cy0-13} {cx0+26} {cy0+5}" fill="none" stroke="{p.ink}" stroke-width="3.2" stroke-linecap="round" />')

    elif m == "bamboo-slips":
        # Flanking graceful ink bamboo stalks & leaves (青竹剪影) on left & right
        for side in (-1, 1):
            bx0 = side * 660
            parts.append(f'<path d="M {bx0} 360 Q {bx0 - side*55} 20 {bx0 - side*125} -340" fill="none" stroke="{p.ink}" stroke-width="10" stroke-opacity="0.46" />')
            parts.append(f'<path d="M {bx0 + side*115} 360 Q {bx0 + side*75} 40 {bx0 + side*30} -310" fill="none" stroke="{p.ink}" stroke-width="7" stroke-opacity="0.32" />')
            for ly in (-210, -95, 25, 135):
                lx = bx0 - side * (55 - ly * 0.18)
                parts.append(f'<ellipse cx="{lx - side*42:.0f}" cy="{ly}" rx="48" ry="11" transform="rotate({-22*side} {lx - side*42:.0f} {ly})" fill="{p.ink}" fill-opacity="0.42" />')
                parts.append(f'<ellipse cx="{lx + side*36:.0f}" cy="{ly-18}" rx="42" ry="9" transform="rotate({26*side} {lx + side*36:.0f} {ly-18})" fill="{p.accent}" fill-opacity="0.28" />')
        # Luminous scholar halo behind bamboo slips
        parts.append(f'<circle cx="0" cy="-12" r="265" fill="{p.highlight}" fill-opacity="0.18" />')
        # Curved fan of 13 bound classical bamboo slips (简牍)
        for i in range(-6, 7):
            bx = i * 44
            curve_y = (i * i) * 1.25
            parts.append(
                f'<rect x="{bx-16}" y="{-185+curve_y:.1f}" width="32" height="352" rx="5" '
                f'fill="{p.highlight}" fill-opacity="0.86" stroke="{p.ink}" stroke-width="2.2" />'
            )
            for r in range(5):
                sy = -142 + curve_y + r * 54
                parts.append(f'<line x1="{bx}" y1="{sy:.1f}" x2="{bx}" y2="{sy+24:.1f}" stroke="{p.ink}" stroke-width="3.6" stroke-opacity="0.68" stroke-linecap="round" />')
        # Twin crimson silk binding cords
        parts.append(f'<path d="M -305 -102 Q 0 -140 305 -102" fill="none" stroke="{p.accent}" stroke-width="8.5" stroke-linecap="round" />')
        parts.append(f'<path d="M -305 96 Q 0 58 305 96" fill="none" stroke="{p.accent}" stroke-width="8.5" stroke-linecap="round" />')

    elif m == "guochao-pavilion":
        # Full-bleed golden cloud base + distant modern university lab towers flanking classical pavilion
        parts.append(
            f'<path d="M -1080 225 L -880 225 L -880 85 L -720 85 L -720 225 L 710 225 '
            f'L 710 72 L 875 72 L 875 225 L 1080 225 L 1080 720 L -1080 720 Z" '
            f'fill="{p.ink}" fill-opacity="0.18" />'
        )
        # Luminous digital constellation orbits embracing the pavilion
        parts.append(f'<ellipse cx="0" cy="-24" rx="410" ry="145" transform="rotate(-14)" fill="none" stroke="{p.highlight}" stroke-width="3.2" stroke-opacity="0.70" />')
        parts.append(f'<ellipse cx="0" cy="-24" rx="368" ry="126" transform="rotate(16)" fill="none" stroke="{p.accent}" stroke-width="2.6" stroke-dasharray="16 9" stroke-opacity="0.74" />')
        for ox, oy in ((-340, -108), (330, -86), (255, 118), (-270, 96), (0, -245)):
            parts.append(f'<circle cx="{ox}" cy="{oy}" r="11" fill="{p.highlight}" />')
            parts.append(f'<circle cx="{ox}" cy="{oy}" r="24" fill="none" stroke="{p.highlight}" stroke-width="2" stroke-opacity="0.52" />')
        # 3-tier Song/Ming academy pavilion core
        parts.append(f'<path d="M 0 -248 L 134 -146 L -134 -146 Z" fill="{p.accent}" />')
        parts.append(f'<rect x="-86" y="-146" width="172" height="66" fill="{p.ink}" fill-opacity="0.90" />')
        parts.append(f'<path d="M -188 -76 Q 0 -116 188 -76 L 162 -48 L -162 -48 Z" fill="{p.highlight}" />')
        parts.append(f'<rect x="-124" y="-48" width="248" height="96" fill="{p.ink}" fill-opacity="0.90" />')
        parts.append(f'<path d="M -242 48 Q 0 12 242 48 L 214 78 L -214 78 Z" fill="{p.accent}" />')
        parts.append(f'<rect x="-166" y="78" width="332" height="106" fill="{p.ink}" fill-opacity="0.88" />')
        parts.append(f'<rect x="-46" y="108" width="92" height="76" rx="44" fill="{p.highlight}" fill-opacity="0.88" />')
        # Sweeping golden cloud bank edge-to-edge
        parts.append(
            f'<path d="M -1080 218 Q -720 156 -360 202 T 360 194 T 1080 214 L 1080 720 L -1080 720 Z" '
            f'fill="{p.bg_primary}" fill-opacity="0.72" />'
        )
        parts.append(_render_pine_silhouette(-510, 224, 1.25, p.ink, 0.56))
        parts.append(_render_pine_silhouette(525, 224, 1.22, p.ink, 0.56))

    elif m == "luding-bridge":
        # Full-bleed precipitous Dadu River gorge cliffs spanning -1080..+1080
        parts.append(f'<polygon points="-1080,-360 -420,-245 -320,-185 -268,420 -1080,420" fill="{p.ink}" fill-opacity="0.90" />')
        parts.append(f'<polygon points="1080,-360 420,-245 320,-185 268,420 1080,420" fill="{p.ink}" fill-opacity="0.90" />')
        # Carved woodcut shadow facets on cliffs
        parts.append(f'<polygon points="-420,-245 -320,-185 -268,420 -485,420" fill="{p.bg_primary}" fill-opacity="0.52" />')
        parts.append(f'<polygon points="420,-245 320,-185 268,420 485,420" fill="{p.bg_primary}" fill-opacity="0.52" />')
        # Bridgehead timber watchtowers
        parts.append(f'<rect x="-415" y="-235" width="115" height="62" fill="{p.bg_primary}" stroke="{p.ink}" stroke-width="3" />')
        parts.append(f'<path d="M -445 -235 Q -358 -278 -270 -235 L -290 -215 L -425 -215 Z" fill="{p.accent}" />')
        parts.append(f'<rect x="300" y="-235" width="115" height="62" fill="{p.bg_primary}" stroke="{p.ink}" stroke-width="3" />')
        parts.append(f'<path d="M 270 -235 Q 358 -278 445 -235 L 425 -215 L 290 -215 Z" fill="{p.accent}" />')
        # Glowing battle-fire beacon & dramatic catenary iron chains
        parts.append(f'<circle cx="0" cy="-35" r="108" fill="{p.accent}" fill-opacity="0.34" />')
        parts.append(f'<circle cx="0" cy="-35" r="42" fill="{p.highlight}" fill-opacity="0.72" />')
        for idx, dy in enumerate((-115, -78, -40, -2, 34, 68, 98)):
            sag = 68 + idx * 10
            col = p.highlight if idx in (1, 4) else p.ink
            parts.append(
                f'<path d="M -325 {dy} Q 0 {dy+sag} 325 {dy}" fill="none" '
                f'stroke="{col}" stroke-width="{6.5 if idx < 2 else 4.5}" stroke-dasharray="20 6" />'
            )
        # Heroic charging pioneer silhouettes along the chains
        for sx, sy in ((-125, -4), (-32, 16), (68, 4)):
            parts.append(f'<circle cx="{sx}" cy="{sy-34}" r="9" fill="{p.highlight}" />')
            parts.append(f'<path d="M {sx-12} {sy-24} L {sx+16} {sy-20} L {sx+24} {sy+14} L {sx-4} {sy+10} Z" fill="{p.accent}" />')
        # Churning woodcut river rapids spanning bottom gorge
        parts.append(f'<rect x="-320" y="160" width="640" height="400" fill="{p.bg_primary}" fill-opacity="0.75" />')
        for wy in (165, 205, 245, 285):
            parts.append(
                f'<path d="M -320 {wy} Q -215 {wy-32} -110 {wy} T 110 {wy} T 320 {wy}" '
                f'fill="none" stroke="{p.highlight}" stroke-width="5.2" stroke-opacity="0.76" />'
            )

    elif m == "snowy-ridge":
        # Full-bleed Jiajinshan woodcut snow peaks spanning -1080..+1080
        parts.append(f'<circle cx="-180" cy="-185" r="115" fill="{p.highlight}" fill-opacity="0.30" />')
        # Distant alpine range edge-to-edge
        parts.append(
            f'<polygon points="-1080,320 -780,-95 -460,185 -195,-160 85,220 435,-125 760,165 1080,-45 1080,720 -1080,720" '
            f'fill="{p.ink}" fill-opacity="0.38" />'
        )
        # Main monumental snow ridge + sharp woodcut shadow facets
        parts.append(f'<polygon points="-1080,380 -560,260 -195,-145 120,260 -1080,720" fill="{p.ink}" fill-opacity="0.70" />')
        parts.append(f'<polygon points="-240,340 95,-235 580,340 1080,340 1080,720 -1080,720" fill="{p.ink}" fill-opacity="0.94" />')
        parts.append(f'<polygon points="95,-235 195,340 580,340" fill="{p.bg_primary}" fill-opacity="0.76" />')
        parts.append(f'<polygon points="-195,-145 -110,260 120,260" fill="{p.bg_primary}" fill-opacity="0.60" />')
        # Bold crimson expedition banner planted at summit
        parts.append(f'<line x1="95" y1="-235" x2="95" y2="-332" stroke="{p.highlight}" stroke-width="5.5" />')
        parts.append(f'<path d="M 95 -328 Q 168 -350 232 -310 Q 178 -282 95 -268 Z" fill="{p.accent}" />')
        # Resilient marching silhouettes climbing the sunlit snow crest
        for mx, my in ((-145, 215), (-85, 118), (-25, 18), (32, -82)):
            parts.append(f'<circle cx="{mx}" cy="{my-22}" r="7" fill="{p.accent}" />')
            parts.append(f'<path d="M {mx-7} {my-14} L {mx+9} {my-10} L {mx+12} {my+14} L {mx-6} {my+14} Z" fill="{p.bg_primary}" />')
        # Sweeping alpine blizzard wind lines across full frame
        for wy in (-130, -45, 45, 130):
            parts.append(f'<path d="M -980 {wy} Q -340 {wy-42} 280 {wy+14} T 980 {wy-28}" fill="none" stroke="{p.ink}" stroke-width="3.2" stroke-opacity="0.34" stroke-dasharray="52 22" />')

    elif m == "red-banner":
        # Radiant woodcut dawn rays across entire sky
        for deg in range(-162, -18, 9):
            rad = math.radians(deg)
            parts.append(
                f'<line x1="-180" y1="185" x2="{-180 + math.cos(rad)*920:.1f}" y2="{185 + math.sin(rad)*920:.1f}" '
                f'stroke="{p.highlight}" stroke-width="{5.5 if deg % 18 == 0 else 2.5}" stroke-opacity="0.24" />'
            )
        # Monumental diagonal flagpole & multi-fold billowing crimson banner
        parts.append(f'<line x1="-265" y1="265" x2="-92" y2="-268" stroke="{p.highlight}" stroke-width="11" stroke-linecap="round" />')
        parts.append(f'<circle cx="-89" cy="-278" r="15" fill="{p.highlight}" />')
        parts.append(
            f'<path d="M -94 -258 C 45 -306 205 -196 395 -246 L 336 -22 C 165 32 18 -72 -142 -22 Z" '
            f'fill="{p.accent}" stroke="{p.highlight}" stroke-width="3.4" />'
        )
        parts.append(
            f'<path d="M -115 -142 C 35 -182 185 -90 364 -136" fill="none" stroke="{p.highlight}" stroke-width="5.5" stroke-opacity="0.65" />'
        )
        # Golden five-pointed star emblem
        star_pts = []
        sx, sy = 58, -152
        for k in range(10):
            ang = math.radians(k * 36 - 90)
            rad = 48 if k % 2 == 0 else 19
            star_pts.append(f"{sx + math.cos(ang)*rad:.1f},{sy + math.sin(ang)*rad:.1f}")
        parts.append(f'<polygon points="{" ".join(star_pts)}" fill="{p.highlight}" />')
        # Full-bleed layered mountain ridge & gathered silhouettes below
        parts.append(
            f'<path d="M -1080 285 L -740 120 L -460 205 L -210 108 L 55 190 L 310 92 '
            f'L 620 175 L 880 112 L 1080 215 L 1080 720 L -1080 720 Z" '
            f'fill="{p.ink}" fill-opacity="0.84" />'
        )
        for px, py in ((-460, 212), (-395, 220), (315, 198), (385, 206), (450, 215)):
            parts.append(_render_student_silhouette(px, py + 24, 0.78, p.bg_primary, 0.85))

    else:  # starry-lantern
        # Constellation starry sky spanning wide horizon
        stars = [(-620, -185), (-410, -235), (-220, -165), (-20, -225), (185, -180), (415, -240), (630, -165)]
        pts = " ".join(f"{x},{y}" for x, y in stars)
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{p.highlight}" stroke-width="2" stroke-dasharray="10 9" stroke-opacity="0.52" />')
        for sx, sy in stars:
            parts.append(f'<circle cx="{sx}" cy="{sy}" r="6.5" fill="{p.highlight}" />')
            parts.append(f'<circle cx="{sx}" cy="{sy}" r="14" fill="{p.highlight}" fill-opacity="0.22" />')
        # Depth-layered procession of 7 warm ascending palace lanterns (孔明灯/宫灯)
        lanterns = [
            (-540, 45, 0.56), (-335, -35, 0.72), (-165, 22, 0.84),
            (0, -68, 1.18),
            (185, 12, 0.88), (370, -45, 0.70), (565, 32, 0.58),
        ]
        for lx, ly, ls in lanterns:
            parts.append(f'<g transform="translate({lx},{ly}) scale({ls})">')
            parts.append(f'<circle cx="0" cy="0" r="102" fill="{p.highlight}" fill-opacity="0.20" />')
            parts.append(f'<line x1="0" y1="-112" x2="0" y2="-68" stroke="{p.highlight}" stroke-width="3" />')
            parts.append(f'<rect x="-28" y="-72" width="56" height="14" rx="4" fill="{p.ink}" />')
            parts.append(f'<ellipse cx="0" cy="0" rx="58" ry="66" fill="{p.accent}" stroke="{p.highlight}" stroke-width="3" />')
            parts.append(f'<ellipse cx="0" cy="0" rx="28" ry="64" fill="none" stroke="{p.highlight}" stroke-width="2" stroke-opacity="0.72" />')
            parts.append(f'<rect x="-24" y="58" width="48" height="14" rx="4" fill="{p.ink}" />')
            parts.append(f'<line x1="0" y1="72" x2="0" y2="114" stroke="{p.highlight}" stroke-width="4" />')
            parts.append("</g>")
        # Full-bleed twilight campus skyline + calm reflective lake
        parts.append(
            f'<path d="M -1080 235 L -1080 165 L -820 165 L -765 112 L -710 165 L -510 165 '
            f'L -510 132 L -310 132 L -310 165 L -115 165 L -115 120 L 115 120 L 115 165 '
            f'L 320 165 L 320 130 L 520 130 L 520 165 L 725 165 L 778 108 L 832 165 '
            f'L 1080 165 L 1080 235 Z" fill="{p.ink}" fill-opacity="0.78" />'
        )
        parts.append(f'<rect x="-1080" y="235" width="2160" height="485" fill="url(#waterReflect)" />')
        for ry in (260, 292, 330):
            parts.append(f'<line x1="-420" y1="{ry}" x2="420" y2="{ry}" stroke="{p.highlight}" stroke-width="2" stroke-opacity="0.32" stroke-dasharray="48 26" />')

    parts.append("</g>")
    return "\n".join(parts)


def render_scene_svg(
    scene: StoryboardScene,
    style: VisualStyle,
    aspect_ratio: AspectRatio = "16:9",
    include_chapter_header: bool = True,
    include_seal: bool = True,
) -> str:
    """Render a complete, standalone high-craft multi-layered SVG string for a storyboard scene."""
    w, h = (1920, 1080) if aspect_ratio == "16:9" else (1080, 1920)
    p = scene.palette
    defs, backdrop = _render_style_defs_and_backdrop(style, scene, w, h)
    motif_svg = _render_motif(scene, w, h)
    fg_frame = _render_foreground_frame(style, scene, w, h)

    seal_svg = ""
    if include_seal:
        seal_x = 64
        seal_y = 60
        seal_chars = (scene.seal_text or "智绘")[:2]
        seal_svg = f"""
    <g transform="translate({seal_x},{seal_y})">
      <rect x="0" y="0" width="58" height="58" rx="6" fill="{p.accent}" fill-opacity="0.94" stroke="{p.highlight}" stroke-width="2" />
      <rect x="4" y="4" width="50" height="50" rx="4" fill="none" stroke="#FFF8EE" stroke-width="1" stroke-opacity="0.52" />
      <text x="29" y="37" text-anchor="middle" fill="#FFF8EE" font-family="Noto Serif SC, Microsoft YaHei, serif" font-size="22" font-weight="700">{_esc(seal_chars)}</text>
    </g>
    """

    header_svg = ""
    if include_chapter_header:
        header_svg = f"""
        <g transform="translate(140, 82)">
          <text x="0" y="0" fill="{p.highlight}" font-family="Noto Sans SC, Microsoft YaHei, sans-serif" font-size="24" font-weight="600" letter-spacing="3">{_esc(scene.chapter)}</text>
          <text x="0" y="42" fill="{p.ink}" font-family="Noto Serif SC, Microsoft YaHei, serif" font-size="36" font-weight="700" letter-spacing="2">{_esc(scene.title)}</text>
        </g>
        """

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    {defs}
  </defs>
  {backdrop}
  {motif_svg}
  {fg_frame}
  {seal_svg}
  {header_svg}
</svg>
"""
