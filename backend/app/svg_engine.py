"""High-craft procedural SVG composition engine for ZhiHui Campus Studio.

Generates 100% original, zero-external-IP Oriental & Editorial SVG artworks
for all four visual styles (woodblock, guochao, cyber-guard, ink-scroll) and
sixteen campus/cultural motifs, adapting cleanly to both 16:9 and 9:16 frames.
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
    """Build <defs> gradients/patterns and style-authentic background layers."""
    p = scene.palette
    cx = w / 2
    cy = h * (0.43 if w >= h else 0.39)
    is_light = style == "ink-scroll"

    defs = f"""
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p.bg_primary}" />
      <stop offset="100%" stop-color="{p.bg_secondary}" />
    </linearGradient>
    <radialGradient id="focalGlow" cx="{cx/w*100:.1f}%" cy="{cy/h*100:.1f}%" r="52%">
      <stop offset="0%" stop-color="{p.highlight}" stop-opacity="{'0.32' if not is_light else '0.26'}" />
      <stop offset="55%" stop-color="{p.accent}" stop-opacity="{'0.14' if not is_light else '0.10'}" />
      <stop offset="100%" stop-color="{p.bg_primary}" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="accentGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p.highlight}" />
      <stop offset="100%" stop-color="{p.accent}" />
    </linearGradient>
    <linearGradient id="inkFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p.ink}" stop-opacity="0.22" />
      <stop offset="100%" stop-color="{p.ink}" stop-opacity="0.02" />
    </linearGradient>
    <pattern id="woodHatch" width="24" height="24" patternUnits="userSpaceOnUse" patternTransform="rotate(-28)">
      <line x1="0" y1="0" x2="0" y2="24" stroke="{p.ink}" stroke-width="1.3" stroke-opacity="0.09" />
      <line x1="12" y1="0" x2="12" y2="24" stroke="{p.accent}" stroke-width="0.8" stroke-opacity="0.07" />
    </pattern>
    <pattern id="cyberGrid" width="64" height="64" patternUnits="userSpaceOnUse">
      <path d="M 64 0 L 0 0 0 64" fill="none" stroke="{p.accent}" stroke-width="1" stroke-opacity="0.13" />
    </pattern>
    <pattern id="paperGrain" width="48" height="48" patternUnits="userSpaceOnUse">
      <circle cx="10" cy="14" r="1.2" fill="{p.ink}" fill-opacity="0.045" />
      <circle cx="34" cy="30" r="1.0" fill="{p.highlight}" fill-opacity="0.07" />
      <line x1="4" y1="40" x2="26" y2="41" stroke="{p.ink}" stroke-width="0.6" stroke-opacity="0.04" />
    </pattern>
    """

    layers = [
        f'<rect width="{w}" height="{h}" fill="url(#bgGrad)" />',
        f'<rect width="{w}" height="{h}" fill="url(#focalGlow)" />',
    ]

    if style == "woodblock":
        layers.append(f'<rect width="{w}" height="{h}" fill="url(#woodHatch)" />')
        # Dramatic carved sun-ray woodcut burst
        rays = []
        for deg in range(0, 360, 15):
            rad = math.radians(deg)
            x2 = cx + math.cos(rad) * max(w, h) * 0.9
            y2 = cy + math.sin(rad) * max(w, h) * 0.9
            rays.append(
                f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{p.highlight}" stroke-width="2" stroke-opacity="0.09" />'
            )
        layers.append(f'<g>{"".join(rays)}</g>')
        # Bold carved border frame
        m = 36
        layers.append(
            f'<rect x="{m}" y="{m}" width="{w-2*m}" height="{h-2*m}" fill="none" '
            f'stroke="{p.ink}" stroke-width="3" stroke-opacity="0.32" />'
        )
        layers.append(
            f'<rect x="{m+10}" y="{m+10}" width="{w-2*(m+10)}" height="{h-2*(m+10)}" fill="none" '
            f'stroke="{p.accent}" stroke-width="1.4" stroke-opacity="0.45" stroke-dasharray="18 8" />'
        )

    elif style == "guochao":
        # Concentric gilded solar rings + auspicious clouds
        for r, op in ((min(w, h) * 0.34, 0.22), (min(w, h) * 0.44, 0.14), (min(w, h) * 0.56, 0.08)):
            layers.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" '
                f'stroke="{p.highlight}" stroke-width="1.8" stroke-opacity="{op}" />'
            )
        # Cloud ribbon silhouettes
        cloud_y = h * 0.72
        layers.append(
            f'<path d="M 0 {cloud_y:.0f} Q {w*0.18:.0f} {cloud_y-55:.0f} {w*0.36:.0f} {cloud_y-12:.0f} '
            f'T {w*0.72:.0f} {cloud_y-22:.0f} T {w} {cloud_y-5:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.bg_primary}" fill-opacity="0.48" />'
        )
        layers.append(
            f'<path d="M 0 {cloud_y+35:.0f} Q {w*0.25:.0f} {cloud_y-15:.0f} {w*0.52:.0f} {cloud_y+18:.0f} '
            f'T {w} {cloud_y+20:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.accent}" fill-opacity="0.12" />'
        )
        # Corner traditional fretwork brackets
        pad = 34
        arm = 62
        for (x0, y0, dx, dy) in (
            (pad, pad, 1, 1),
            (w - pad, pad, -1, 1),
            (pad, h - pad, 1, -1),
            (w - pad, h - pad, -1, -1),
        ):
            layers.append(
                f'<path d="M {x0} {y0 + dy*arm} L {x0} {y0} L {x0 + dx*arm} {y0} '
                f'M {x0 + dx*14} {y0 + dy*arm*0.65} L {x0 + dx*14} {y0 + dy*14} L {x0 + dx*arm*0.65} {y0 + dy*14}" '
                f'fill="none" stroke="{p.highlight}" stroke-width="2.2" stroke-opacity="0.45" />'
            )

    elif style == "cyber-guard":
        layers.append(f'<rect width="{w}" height="{h}" fill="url(#cyberGrid)" />')
        # Perspective horizon lines
        hy = h * 0.72
        layers.append(
            f'<line x1="0" y1="{hy:.0f}" x2="{w}" y2="{hy:.0f}" stroke="{p.accent}" stroke-width="1.5" stroke-opacity="0.4" />'
        )
        for i in range(-6, 7):
            bx = cx + i * (w * 0.14)
            layers.append(
                f'<line x1="{cx + i*48:.1f}" y1="{hy:.0f}" x2="{bx:.1f}" y2="{h}" '
                f'stroke="{p.accent}" stroke-width="1" stroke-opacity="0.22" />'
            )
        # HUD brackets
        m = 36
        layers.append(
            f'<path d="M {m} {m+50} L {m} {m} L {m+70} {m} M {w-m-70} {m} L {w-m} {m} L {w-m} {m+50} '
            f'M {m} {h-m-50} L {m} {h-m} L {m+70} {h-m} M {w-m-70} {h-m} L {w-m} {h-m} L {w-m} {h-m-50}" '
            f'fill="none" stroke="{p.accent}" stroke-width="2.4" stroke-opacity="0.55" />'
        )

    else:  # ink-scroll
        layers.append(f'<rect width="{w}" height="{h}" fill="url(#paperGrain)" />')
        # Distant layered ink wash mountains
        layers.append(
            f'<path d="M 0 {h*0.72:.0f} Q {w*0.16:.0f} {h*0.50:.0f} {w*0.34:.0f} {h*0.64:.0f} '
            f'T {w*0.68:.0f} {h*0.55:.0f} T {w} {h*0.66:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.ink}" fill-opacity="0.09" />'
        )
        layers.append(
            f'<path d="M 0 {h*0.78:.0f} Q {w*0.24:.0f} {h*0.60:.0f} {w*0.48:.0f} {h*0.72:.0f} '
            f'T {w*0.85:.0f} {h*0.64:.0f} L {w} {h*0.72:.0f} L {w} {h} L 0 {h} Z" '
            f'fill="{p.ink}" fill-opacity="0.14" />'
        )
        # Subtle silk scroll ruling border
        m = 34
        layers.append(
            f'<rect x="{m}" y="{m}" width="{w-2*m}" height="{h-2*m}" fill="none" '
            f'stroke="{p.accent}" stroke-width="1.4" stroke-opacity="0.35" />'
        )
        layers.append(
            f'<rect x="{m+8}" y="{m+8}" width="{w-2*(m+8)}" height="{h-2*(m+8)}" fill="none" '
            f'stroke="{p.ink}" stroke-width="0.9" stroke-opacity="0.22" />'
        )

    # Ambient golden/accent floating sparks (deterministic positions from scene index)
    sparks = []
    seed = scene.index * 37
    for i in range(18):
        px = ((seed + i * 197) % 86 + 7) / 100.0 * w
        py = ((seed * 3 + i * 131) % 62 + 10) / 100.0 * h
        r = 2.0 + (i % 4) * 1.4
        op = 0.22 + (i % 3) * 0.16
        col = p.highlight if i % 2 == 0 else p.accent
        sparks.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r:.1f}" fill="{col}" fill-opacity="{op:.2f}" />')
    layers.append(f'<g>{"".join(sparks)}</g>')

    return defs, "\n".join(layers)


def _render_motif(scene: StoryboardScene, w: int, h: int) -> str:
    """Render bespoke multi-layer vector artwork centered around the stage focus."""
    p = scene.palette
    cx = w / 2
    cy = h * (0.43 if w >= h else 0.39)
    scale = min(w, h) / 1080.0
    m = scene.motif

    parts: list[str] = [f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">']

    if m == "voiceprint-wave":
        # Concentric acoustic aura + high-density voiceprint spectrum + anomaly alert
        parts.append(f'<circle cx="0" cy="0" r="245" fill="{p.bg_primary}" fill-opacity="0.55" stroke="{p.accent}" stroke-width="2.5" stroke-opacity="0.45" />')
        parts.append(f'<circle cx="0" cy="0" r="190" fill="none" stroke="{p.accent}" stroke-width="1.5" stroke-dasharray="10 8" stroke-opacity="0.45" />')
        for i in range(-18, 19):
            x = i * 22
            amp = int(38 + 145 * abs(math.sin(i * 0.42 + scene.index)) * math.exp(-abs(i) / 15.0))
            is_spike = abs(i - 4) <= 2
            col = p.highlight if is_spike else p.accent
            parts.append(
                f'<rect x="{x-6}" y="{-amp}" width="12" height="{amp*2}" rx="6" '
                f'fill="{col}" fill-opacity="{"0.92" if is_spike else "0.78"}" />'
            )
        # Smooth harmonic sine overlay
        pts = " ".join(
            f"{x},{math.sin(x*0.025 + scene.index)*85:.1f}" for x in range(-440, 441, 16)
        )
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{p.ink}" stroke-width="3" stroke-opacity="0.72" />')
        parts.append(f'<circle cx="88" cy="-148" r="34" fill="none" stroke="{p.highlight}" stroke-width="3" />')
        parts.append(f'<line x1="112" y1="-172" x2="185" y2="-218" stroke="{p.highlight}" stroke-width="2.5" />')
        parts.append(f'<circle cx="190" cy="-220" r="6" fill="{p.highlight}" />')

    elif m == "deepfake-split":
        # Split real-vs-algorithmic mask with scan laser
        parts.append(f'<ellipse cx="0" cy="-10" rx="195" ry="235" fill="{p.bg_primary}" fill-opacity="0.65" stroke="{p.ink}" stroke-width="2.5" stroke-opacity="0.4" />')
        # Left organic silhouette half
        parts.append(f'<path d="M 0 -220 C -135 -220 -185 -115 -170 25 C -155 135 -85 210 0 220 Z" fill="{p.accent}" fill-opacity="0.22" stroke="{p.accent}" stroke-width="3.5" />')
        parts.append(f'<path d="M -98 -35 Q -62 -60 -28 -35" fill="none" stroke="{p.ink}" stroke-width="4.5" stroke-linecap="round" />')
        parts.append(f'<path d="M -86 92 Q -42 115 0 112" fill="none" stroke="{p.ink}" stroke-width="4" stroke-linecap="round" />')
        # Right algorithmic triangulated wireframe half
        parts.append(f'<path d="M 0 -220 L 120 -165 L 178 -45 L 152 105 L 80 190 L 0 220 Z" fill="{p.highlight}" fill-opacity="0.18" stroke="{p.highlight}" stroke-width="3" />')
        mesh = [
            (0, -220, 72, -95), (72, -95, 178, -45), (0, -60, 72, -95),
            (0, -60, 125, 35), (72, -95, 125, 35), (125, 35, 152, 105),
            (0, 80, 125, 35), (0, 80, 80, 190), (125, 35, 80, 190),
        ]
        for x1, y1, x2, y2 in mesh:
            parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{p.highlight}" stroke-width="1.8" stroke-opacity="0.75" />')
            parts.append(f'<circle cx="{x2}" cy="{y2}" r="5" fill="{p.ink}" />')
        # Central vertical glitch laser beam
        parts.append(f'<line x1="0" y1="-275" x2="0" y2="265" stroke="{p.highlight}" stroke-width="4" />')
        parts.append(f'<rect x="-260" y="-14" width="520" height="8" fill="{p.accent}" fill-opacity="0.45" />')

    elif m == "campus-shield":
        # Glowing polygonal security shield with inner matrix & protected campus roof
        parts.append(f'<circle cx="0" cy="-10" r="260" fill="none" stroke="{p.accent}" stroke-width="2" stroke-dasharray="14 10" stroke-opacity="0.4" />')
        parts.append(
            f'<path d="M 0 -245 L 205 -165 L 185 35 C 165 148 85 215 0 255 '
            f'C -85 215 -165 148 -185 35 L -205 -165 Z" '
            f'fill="{p.bg_primary}" fill-opacity="0.78" stroke="url(#accentGrad)" stroke-width="6" />'
        )
        parts.append(
            f'<path d="M 0 -205 L 165 -140 L 148 25 C 132 118 68 175 0 208 '
            f'C -68 175 -132 118 -148 25 L -165 -140 Z" '
            f'fill="{p.accent}" fill-opacity="0.16" stroke="{p.accent}" stroke-width="2" />'
        )
        # Protected Chinese academy silhouette inside shield
        parts.append(f'<path d="M -110 25 L 0 -55 L 110 25 L 92 25 L 92 95 L -92 95 L -92 25 Z" fill="{p.ink}" fill-opacity="0.88" />')
        for x in (-62, -22, 22, 62):
            parts.append(f'<rect x="{x-8}" y="35" width="16" height="58" fill="{p.bg_primary}" />')
        # Radiant check crest at top
        parts.append(f'<circle cx="0" cy="-115" r="36" fill="{p.accent}" fill-opacity="0.28" stroke="{p.highlight}" stroke-width="3" />')
        parts.append(f'<path d="M -16 -115 L -4 -102 L 18 -128" fill="none" stroke="{p.highlight}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" />')

    elif m == "cyber-alert":
        # Radar scanner + warning crest + signal verification nodes
        for r in (95, 165, 235):
            parts.append(f'<circle cx="0" cy="-10" r="{r}" fill="none" stroke="{p.accent}" stroke-width="2" stroke-opacity="0.42" />')
        parts.append(f'<path d="M 0 -10 L 180 -155 A 235 235 0 0 1 232 22 Z" fill="{p.highlight}" fill-opacity="0.22" />')
        parts.append(f'<line x1="-260" y1="-10" x2="260" y2="-10" stroke="{p.accent}" stroke-width="1.5" stroke-opacity="0.4" />')
        parts.append(f'<line x1="0" y1="-265" x2="0" y2="245" stroke="{p.accent}" stroke-width="1.5" stroke-opacity="0.4" />')
        # Precision warning triangle
        parts.append(f'<polygon points="0,-135 128,85 -128,85" fill="{p.bg_primary}" fill-opacity="0.85" stroke="{p.highlight}" stroke-width="6" stroke-linejoin="round" />')
        parts.append(f'<line x1="0" y1="-65" x2="0" y2="20" stroke="{p.highlight}" stroke-width="12" stroke-linecap="round" />')
        parts.append(f'<circle cx="0" cy="52" r="8" fill="{p.highlight}" />')
        # Orbiting anomaly blips
        for bx, by in ((-155, -95), (148, -110), (168, 72)):
            parts.append(f'<circle cx="{bx}" cy="{by}" r="10" fill="{p.accent}" />')
            parts.append(f'<circle cx="{bx}" cy="{by}" r="22" fill="none" stroke="{p.accent}" stroke-width="2" stroke-opacity="0.55" />')

    elif m == "apricot-altar":
        # Classic double-eave Apricot Altar Pavilion (杏坛) + solar halo + apricot blossom branch
        parts.append(f'<circle cx="0" cy="-45" r="210" fill="{p.highlight}" fill-opacity="0.22" />')
        parts.append(f'<circle cx="0" cy="-45" r="165" fill="{p.accent}" fill-opacity="0.25" />')
        # Upper octagonal upturned roof
        parts.append(f'<path d="M 0 -225 L 18 -195 C 65 -148 130 -122 195 -112 L 160 -92 L -160 -92 L -195 -112 C -130 -122 -65 -148 -18 -195 Z" fill="{p.ink}" />')
        parts.append(f'<circle cx="0" cy="-232" r="10" fill="{p.highlight}" />')
        # Lower sweeping eaves
        parts.append(f'<path d="M -155 -60 L 155 -60 C 205 -48 242 -34 275 -22 L 238 0 L -238 0 L -275 -22 C -242 -34 -205 -48 -155 -60 Z" fill="{p.accent}" />')
        parts.append(f'<rect x="-152" y="-92" width="304" height="32" fill="{p.highlight}" fill-opacity="0.82" />')
        # Vermilion columns
        for x in (-145, -52, 52, 145):
            parts.append(f'<rect x="{x-11}" y="0" width="22" height="158" fill="{p.accent}" />')
        # Stone plinth & tiered steps
        parts.append(f'<rect x="-220" y="155" width="440" height="24" rx="4" fill="{p.ink}" fill-opacity="0.88" />')
        parts.append(f'<rect x="-265" y="179" width="530" height="26" rx="4" fill="{p.ink}" fill-opacity="0.72" />')
        # Apricot blossom branch sweeping from left
        parts.append(f'<path d="M -390 120 Q -280 40 -175 68 T -75 20" fill="none" stroke="{p.ink}" stroke-width="6" stroke-linecap="round" stroke-opacity="0.75" />')
        for bx, by in ((-310, 66), (-250, 48), (-195, 65), (-135, 42), (-85, 22)):
            parts.append(f'<circle cx="{bx}" cy="{by}" r="11" fill="{p.highlight}" />')
            parts.append(f'<circle cx="{bx+6}" cy="{by-5}" r="7" fill="{p.accent}" fill-opacity="0.85" />')

    elif m == "campus-gate":
        # Monumental ceremonial university archway & sunlit avenue
        parts.append(f'<circle cx="0" cy="-55" r="205" fill="{p.highlight}" fill-opacity="0.24" />')
        # Perspective avenue
        parts.append(f'<polygon points="-70,175 70,175 290,280 -290,280" fill="{p.highlight}" fill-opacity="0.22" />')
        # Central grand roof + side wing roofs
        parts.append(f'<path d="M -180 -125 Q 0 -170 180 -125 L 210 -92 L -210 -92 Z" fill="{p.accent}" />')
        parts.append(f'<path d="M -320 -55 Q -235 -85 -155 -55 L -145 -32 L -338 -32 Z" fill="{p.ink}" fill-opacity="0.9" />')
        parts.append(f'<path d="M 155 -55 Q 235 -85 320 -55 L 338 -32 L 145 -32 Z" fill="{p.ink}" fill-opacity="0.9" />')
        # Entablature & pillars
        parts.append(f'<rect x="-172" y="-92" width="344" height="44" fill="{p.highlight}" fill-opacity="0.9" />')
        for x in (-275, -135, 135, 275):
            parts.append(f'<rect x="{x-16}" y="-48" width="32" height="225" fill="{p.ink}" fill-opacity="0.9" />')
        # Central archway
        parts.append(f'<path d="M -95 177 L -95 25 A 95 95 0 0 1 95 25 L 95 177 Z" fill="{p.highlight}" fill-opacity="0.16" stroke="{p.highlight}" stroke-width="3" />')
        parts.append(f'<rect x="-345" y="175" width="690" height="24" fill="{p.ink}" fill-opacity="0.85" />')

    elif m == "torch-beacon":
        # Sculptural blazing beacon torch with radiating rays
        for deg in range(-75, 76, 15):
            rad = math.radians(deg - 90)
            parts.append(
                f'<line x1="0" y1="-80" x2="{math.cos(rad)*320:.1f}" y2="{-80 + math.sin(rad)*320:.1f}" '
                f'stroke="{p.highlight}" stroke-width="4" stroke-opacity="0.28" />'
            )
        # Outer & inner sculpted flames
        parts.append(f'<path d="M 0 -265 C 88 -185 112 -95 62 -20 C 38 14 14 25 0 28 C -14 25 -38 14 -62 -20 C -112 -95 -88 -185 0 -265 Z" fill="{p.accent}" />')
        parts.append(f'<path d="M 0 -205 C 52 -145 64 -80 34 -24 C 18 2 6 12 0 14 C -6 12 -18 2 -34 -24 C -64 -80 -52 -145 0 -205 Z" fill="{p.highlight}" />')
        parts.append(f'<path d="M 0 -138 C 24 -100 28 -55 12 -18 L 0 0 L -12 -18 C -28 -55 -24 -100 0 -138 Z" fill="{p.ink}" fill-opacity="0.85" />')
        # Torch bowl & fluted handle
        parts.append(f'<polygon points="-76,12 76,12 52,58 -52,58" fill="{p.ink}" />')
        parts.append(f'<polygon points="-34,58 34,58 18,240 -18,240" fill="{p.ink}" fill-opacity="0.92" />')
        parts.append(f'<rect x="-86" y="12" width="172" height="12" rx="4" fill="{p.highlight}" />')

    elif m == "scroll-archive":
        # Illuminated classical unfurled scroll + warm scholar lantern
        parts.append(f'<rect x="-270" y="-150" width="540" height="300" rx="8" fill="{p.ink}" fill-opacity="0.92" stroke="{p.highlight}" stroke-width="4" />')
        parts.append(f'<rect x="-245" y="-128" width="490" height="256" fill="none" stroke="{p.accent}" stroke-width="2" stroke-opacity="0.6" />')
        # Wooden scroll rollers left & right
        for rx in (-286, 260):
            parts.append(f'<rect x="{rx}" y="-178" width="26" height="356" rx="10" fill="{p.accent}" stroke="{p.highlight}" stroke-width="2.5" />')
            parts.append(f'<circle cx="{rx+13}" cy="-178" r="14" fill="{p.highlight}" />')
            parts.append(f'<circle cx="{rx+13}" cy="178" r="14" fill="{p.highlight}" />')
        # Vertical classical ink columns
        for col_x in range(-195, 200, 42):
            parts.append(f'<line x1="{col_x}" y1="-112" x2="{col_x}" y2="112" stroke="{p.accent}" stroke-width="1.2" stroke-opacity="0.35" />')
            for row_y in range(-92, 95, 28):
                bar_h = 16 if (col_x + row_y) % 3 != 0 else 10
                parts.append(f'<rect x="{col_x-14}" y="{row_y}" width="8" height="{bar_h}" rx="2" fill="{p.bg_primary}" fill-opacity="0.65" />')
        # Warm glowing seal & lamp halo
        parts.append(f'<circle cx="155" cy="-45" r="78" fill="{p.highlight}" fill-opacity="0.34" />')
        parts.append(f'<rect x="-215" y="42" width="46" height="46" rx="4" fill="{p.accent}" />')

    elif m == "bronze-chimes":
        # Ceremonial Qilu Bronze Chime Rack (编钟) + concentric acoustic ripples
        for r in (120, 200, 280):
            parts.append(f'<circle cx="0" cy="10" r="{r}" fill="none" stroke="{p.highlight}" stroke-width="2" stroke-opacity="0.28" stroke-dasharray="10 10" />')
        # Ornate lacquered frame beams
        parts.append(f'<rect x="-295" y="-175" width="590" height="22" rx="6" fill="{p.accent}" />')
        parts.append(f'<rect x="-265" y="-20" width="530" height="18" rx="5" fill="{p.accent}" />')
        parts.append(f'<rect x="-260" y="-175" width="24" height="365" fill="{p.ink}" fill-opacity="0.88" />')
        parts.append(f'<rect x="236" y="-175" width="24" height="365" fill="{p.ink}" fill-opacity="0.88" />')
        parts.append(f'<rect x="-315" y="185" width="630" height="22" rx="6" fill="{p.ink}" />')
        # Upper row of smaller bells
        for idx, bx in enumerate(range(-180, 181, 60)):
            bh = 86 + (3 - abs(idx - 3)) * 10
            parts.append(f'<line x1="{bx}" y1="-153" x2="{bx}" y2="-132" stroke="{p.highlight}" stroke-width="3" />')
            parts.append(f'<polygon points="{bx-16},-132 {bx+16},-132 {bx+22},{-132+bh} {bx-22},{-132+bh}" fill="{p.highlight}" stroke="{p.ink}" stroke-width="2.5" />')
        # Lower row of grand bronze bells
        for idx, bx in enumerate(range(-175, 176, 87)):
            bh = 128 + (2 - abs(idx - 2)) * 14
            parts.append(f'<line x1="{bx}" y1="-2" x2="{bx}" y2="20" stroke="{p.highlight}" stroke-width="4" />')
            parts.append(f'<polygon points="{bx-24},20 {bx+24},20 {bx+34},{20+bh} {bx-34},{20+bh}" fill="{p.accent}" fill-opacity="0.88" stroke="{p.highlight}" stroke-width="3" />')
            parts.append(f'<line x1="{bx-20}" y1="{20+bh*0.55:.0f}" x2="{bx+20}" y2="{20+bh*0.55:.0f}" stroke="{p.highlight}" stroke-width="3" />')

    elif m == "taishan-sunrise":
        # Mount Tai layered peaks piercing clouds + bold vermilion sunrise + gliding cranes
        parts.append(f'<circle cx="85" cy="-125" r="115" fill="{p.accent}" fill-opacity="0.88" />')
        parts.append(f'<circle cx="85" cy="-125" r="152" fill="{p.highlight}" fill-opacity="0.22" />')
        # Far mountain range
        parts.append(f'<path d="M -460 190 L -250 -65 L -95 55 L 70 -95 L 255 40 L 460 -35 L 460 220 L -460 220 Z" fill="{p.ink}" fill-opacity="0.34" />')
        # Central steep Mount Tai peak
        parts.append(f'<path d="M -390 220 L -155 -25 L -18 -170 L 125 -10 L 365 220 Z" fill="{p.ink}" fill-opacity="0.78" />')
        parts.append(f'<path d="M -18 -170 L 38 -55 L -58 -15 L -18 -170 Z" fill="{p.highlight}" fill-opacity="0.52" />')
        # Swirling cloud sea ribbons
        parts.append(f'<path d="M -450 118 Q -280 65 -115 112 T 195 102 T 450 125 L 450 230 L -450 230 Z" fill="{p.bg_primary}" fill-opacity="0.72" />')
        parts.append(f'<path d="M -420 155 Q -210 105 0 148 T 420 150" fill="none" stroke="{p.highlight}" stroke-width="4" stroke-opacity="0.65" />')
        # Gliding cranes
        for cx0, cy0 in ((-185, -155), (-125, -188), (-235, -115)):
            parts.append(f'<path d="M {cx0-22} {cy0+6} Q {cx0-8} {cy0-10} {cx0} {cy0} Q {cx0+10} {cy0-12} {cx0+24} {cy0+4}" fill="none" stroke="{p.ink}" stroke-width="3.2" stroke-linecap="round" />')

    elif m == "bamboo-slips":
        # Curved fan of bound classical bamboo slips (简牍)
        parts.append(f'<circle cx="0" cy="-10" r="225" fill="{p.highlight}" fill-opacity="0.16" />')
        for i in range(-5, 6):
            bx = i * 44
            curve_y = (i * i) * 1.4
            parts.append(
                f'<rect x="{bx-15}" y="{-175+curve_y:.1f}" width="30" height="335" rx="5" '
                f'fill="{p.highlight}" fill-opacity="0.82" stroke="{p.ink}" stroke-width="2.2" />'
            )
            # Stylized brush strokes on each slip
            for r in range(5):
                sy = -135 + curve_y + r * 52
                parts.append(f'<line x1="{bx}" y1="{sy:.1f}" x2="{bx}" y2="{sy+22:.1f}" stroke="{p.ink}" stroke-width="3.5" stroke-opacity="0.65" stroke-linecap="round" />')
        # Twin crimson silk binding cords
        parts.append(f'<path d="M -255 -95 Q 0 -130 255 -95" fill="none" stroke="{p.accent}" stroke-width="8" stroke-linecap="round" />')
        parts.append(f'<path d="M -255 92 Q 0 58 255 92" fill="none" stroke="{p.accent}" stroke-width="8" stroke-linecap="round" />')

    elif m == "guochao-pavilion":
        # Stylized Chinese pavilion fused with golden digital constellation orbits
        parts.append(f'<ellipse cx="0" cy="-20" rx="310" ry="118" transform="rotate(-14)" fill="none" stroke="{p.highlight}" stroke-width="3" stroke-opacity="0.68" />')
        parts.append(f'<ellipse cx="0" cy="-20" rx="285" ry="102" transform="rotate(16)" fill="none" stroke="{p.accent}" stroke-width="2.5" stroke-dasharray="14 8" stroke-opacity="0.72" />')
        # Orbiting data nodes
        for ox, oy in ((-255, -88), (245, -72), (185, 95), (-205, 82)):
            parts.append(f'<circle cx="{ox}" cy="{oy}" r="11" fill="{p.highlight}" />')
            parts.append(f'<circle cx="{ox}" cy="{oy}" r="22" fill="none" stroke="{p.highlight}" stroke-width="2" stroke-opacity="0.5" />')
        # 3-tier pagoda / pavilion core
        parts.append(f'<path d="M 0 -225 L 118 -135 L -118 -135 Z" fill="{p.accent}" />')
        parts.append(f'<rect x="-78" y="-135" width="156" height="62" fill="{p.ink}" fill-opacity="0.88" />')
        parts.append(f'<path d="M -165 -68 Q 0 -105 165 -68 L 145 -45 L -145 -45 Z" fill="{p.highlight}" />')
        parts.append(f'<rect x="-112" y="-45" width="224" height="92" fill="{p.ink}" fill-opacity="0.88" />')
        parts.append(f'<path d="M -215 48 Q 0 14 215 48 L 190 74 L -190 74 Z" fill="{p.accent}" />')
        parts.append(f'<rect x="-148" y="74" width="296" height="96" fill="{p.ink}" fill-opacity="0.85" />')
        parts.append(f'<rect x="-42" y="102" width="84" height="68" rx="40" fill="{p.highlight}" fill-opacity="0.85" />')

    elif m == "luding-bridge":
        # Precipitous gorge walls + 13 catenary iron chains + churning woodcut waves
        # Left & right steep rocky cliffs
        parts.append(f'<polygon points="-460,-230 -255,-175 -210,240 -460,240" fill="{p.ink}" fill-opacity="0.88" />')
        parts.append(f'<polygon points="460,-230 255,-175 210,240 460,240" fill="{p.ink}" fill-opacity="0.88" />')
        # Bridgehead timber towers
        parts.append(f'<path d="M -335 -175 L -235 -175 L -220 -198 L -350 -198 Z" fill="{p.accent}" />')
        parts.append(f'<path d="M 235 -175 L 335 -175 L 350 -198 L 220 -198 Z" fill="{p.accent}" />')
        # Dramatic catenary iron chains
        for idx, dy in enumerate((-95, -62, -28, 6, 38, 68)):
            sag = 64 + idx * 9
            col = p.highlight if idx in (1, 4) else p.ink
            parts.append(
                f'<path d="M -255 {dy} Q 0 {dy+sag} 255 {dy}" fill="none" '
                f'stroke="{col}" stroke-width="{6 if idx < 2 else 4.5}" stroke-dasharray="18 6" />'
            )
        # Burning embers / glowing beacon at bridge center
        parts.append(f'<circle cx="0" cy="-22" r="56" fill="{p.accent}" fill-opacity="0.45" />')
        parts.append(f'<circle cx="0" cy="-22" r="24" fill="{p.highlight}" />')
        # Raging river waves below
        for wy in (148, 184, 218):
            parts.append(
                f'<path d="M -260 {wy} Q -180 {wy-30} -100 {wy} T 60 {wy} T 260 {wy}" '
                f'fill="none" stroke="{p.highlight}" stroke-width="5" stroke-opacity="0.72" />'
            )

    elif m == "snowy-ridge":
        # Jagged alpine woodblock peaks + wind lines + red banner on crest
        parts.append(f'<circle cx="-110" cy="-155" r="95" fill="{p.highlight}" fill-opacity="0.28" />')
        # Back & main mountain ridges with dramatic chiaroscuro snow faces
        parts.append(f'<polygon points="-440,220 -190,-130 40,220" fill="{p.ink}" fill-opacity="0.45" />')
        parts.append(f'<polygon points="-160,220 75,-210 390,220" fill="{p.ink}" fill-opacity="0.92" />')
        # Shadow facet for woodcut contrast
        parts.append(f'<polygon points="75,-210 155,220 390,220" fill="{p.bg_primary}" fill-opacity="0.72" />')
        parts.append(f'<polygon points="-190,-130 -120,220 40,220" fill="{p.bg_primary}" fill-opacity="0.58" />')
        # Bold crimson expedition flag at summit
        parts.append(f'<line x1="75" y1="-210" x2="75" y2="-295" stroke="{p.highlight}" stroke-width="5" />')
        parts.append(f'<path d="M 75 -292 Q 132 -310 182 -278 Q 140 -255 75 -242 Z" fill="{p.accent}" />')
        # Sweeping alpine snow wind trails
        for wy in (-90, -15, 65):
            parts.append(f'<path d="M -380 {wy} Q -120 {wy-35} 180 {wy+10} T 410 {wy-20}" fill="none" stroke="{p.ink}" stroke-width="3" stroke-opacity="0.35" stroke-dasharray="42 18" />')

    elif m == "red-banner":
        # Sweeping multi-fold crimson banner + radiant star + golden dawn rays
        for deg in range(-150, -30, 12):
            rad = math.radians(deg)
            parts.append(
                f'<line x1="-140" y1="160" x2="{-140 + math.cos(rad)*560:.1f}" y2="{160 + math.sin(rad)*560:.1f}" '
                f'stroke="{p.highlight}" stroke-width="5" stroke-opacity="0.22" />'
            )
        # Diagonal flagpole
        parts.append(f'<line x1="-220" y1="225" x2="-70" y2="-235" stroke="{p.highlight}" stroke-width="10" stroke-linecap="round" />')
        parts.append(f'<circle cx="-68" cy="-244" r="14" fill="{p.highlight}" />')
        # Billowing silk banner folds
        parts.append(
            f'<path d="M -72 -225 C 35 -265 160 -175 295 -215 L 250 -25 C 125 18 10 -65 -112 -25 Z" '
            f'fill="{p.accent}" stroke="{p.highlight}" stroke-width="3" />'
        )
        parts.append(
            f'<path d="M -88 -125 C 25 -158 145 -80 272 -118" fill="none" stroke="{p.highlight}" stroke-width="5" stroke-opacity="0.6" />'
        )
        # Five-pointed golden star emblem on banner
        star_pts = []
        sx, sy = 45, -135
        for k in range(10):
            ang = math.radians(k * 36 - 90)
            rad = 42 if k % 2 == 0 else 17
            star_pts.append(f"{sx + math.cos(ang)*rad:.1f},{sy + math.sin(ang)*rad:.1f}")
        parts.append(f'<polygon points="{" ".join(star_pts)}" fill="{p.highlight}" />')
        # Rugged mountain horizon base
        parts.append(f'<path d="M -420 225 L -240 110 L -70 185 L 115 95 L 320 175 L 430 225 Z" fill="{p.ink}" fill-opacity="0.82" />')

    else:  # starry-lantern
        # Constellation sky + ascending warm palace lanterns + campus silhouette
        # Star constellation arcs
        stars = [(-260, -145), (-145, -205), (10, -175), (165, -210), (275, -125)]
        pts = " ".join(f"{x},{y}" for x, y in stars)
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{p.highlight}" stroke-width="2" stroke-dasharray="8 8" stroke-opacity="0.55" />')
        for sx, sy in stars:
            parts.append(f'<circle cx="{sx}" cy="{sy}" r="6" fill="{p.highlight}" />')
        # Three ascending glowing lanterns
        for lx, ly, ls in ((-165, 25, 0.72), (0, -55, 1.15), (175, 10, 0.82)):
            parts.append(f'<g transform="translate({lx},{ly}) scale({ls})">')
            parts.append(f'<circle cx="0" cy="0" r="95" fill="{p.highlight}" fill-opacity="0.2" />')
            parts.append(f'<line x1="0" y1="-108" x2="0" y2="-68" stroke="{p.highlight}" stroke-width="3" />')
            parts.append(f'<rect x="-28" y="-72" width="56" height="14" rx="4" fill="{p.ink}" />')
            parts.append(f'<ellipse cx="0" cy="0" rx="58" ry="66" fill="{p.accent}" stroke="{p.highlight}" stroke-width="3" />')
            parts.append(f'<ellipse cx="0" cy="0" rx="28" ry="64" fill="none" stroke="{p.highlight}" stroke-width="2" stroke-opacity="0.7" />')
            parts.append(f'<rect x="-24" y="58" width="48" height="14" rx="4" fill="{p.ink}" />')
            parts.append(f'<line x1="0" y1="72" x2="0" y2="112" stroke="{p.highlight}" stroke-width="4" />')
            parts.append("</g>")
        # Distant campus skyline
        parts.append(f'<path d="M -420 220 L -420 155 L -290 155 L -250 115 L -210 155 L -90 155 L -90 125 L 90 125 L 90 155 L 220 155 L 265 110 L 310 155 L 420 155 L 420 220 Z" fill="{p.ink}" fill-opacity="0.75" />')

    parts.append("</g>")
    return "\n".join(parts)


def render_scene_svg(
    scene: StoryboardScene,
    style: VisualStyle,
    aspect_ratio: AspectRatio = "16:9",
    include_chapter_header: bool = True,
    include_seal: bool = True,
) -> str:
    """Render a complete, standalone high-craft SVG string for a storyboard scene."""
    w, h = (1920, 1080) if aspect_ratio == "16:9" else (1080, 1920)
    p = scene.palette
    defs, backdrop = _render_style_defs_and_backdrop(style, scene, w, h)
    motif_svg = _render_motif(scene, w, h)

    # Traditional Chinese red seal stamp (left-top editorial zone, clear of top-right AI badge)
    seal_svg = ""
    if include_seal:
        seal_x = 68
        seal_y = 66
        seal_chars = (scene.seal_text or "智绘")[:2]
        seal_svg = f"""
    <g transform="translate({seal_x},{seal_y})">
      <rect x="0" y="0" width="56" height="56" rx="6" fill="{p.accent}" fill-opacity="0.92" stroke="{p.highlight}" stroke-width="1.8" />
      <rect x="4" y="4" width="48" height="48" rx="4" fill="none" stroke="{p.ink}" stroke-width="1" stroke-opacity="0.55" />
      <text x="28" y="36" text-anchor="middle" fill="#FFF8EE" font-family="Noto Serif SC, Microsoft YaHei, serif" font-size="22" font-weight="700">{_esc(seal_chars)}</text>
    </g>
    """

    header_svg = ""
    if include_chapter_header:
        header_svg = f"""
        <g transform="translate(142, 86)">
          <text x="0" y="0" fill="{p.highlight}" font-family="Noto Sans SC, Microsoft YaHei, sans-serif" font-size="24" font-weight="600" letter-spacing="3">{_esc(scene.chapter)}</text>
          <text x="0" y="40" fill="{p.ink}" font-family="Noto Serif SC, Microsoft YaHei, serif" font-size="36" font-weight="700" letter-spacing="2">{_esc(scene.title)}</text>
        </g>
        """

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    {defs}
  </defs>
  {backdrop}
  {motif_svg}
  {seal_svg}
  {header_svg}
</svg>
"""
