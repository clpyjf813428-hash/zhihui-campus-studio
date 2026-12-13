import React, { useId } from "react";
import type { AspectRatio, StoryboardScene, VisualStyle } from "../types/studio";

interface Props {
  scene: StoryboardScene;
  style: VisualStyle;
  aspectRatio?: AspectRatio;
  animate?: boolean;
}

export const SvgSceneRenderer: React.FC<Props> = ({
  scene,
  style,
  aspectRatio = "16:9",
  animate = true,
}) => {
  const uid = useId().replace(/:/g, "");
  const w = aspectRatio === "16:9" ? 1920 : 1080;
  const h = aspectRatio === "16:9" ? 1080 : 1920;
  const cx = w / 2;
  const cy = h * (w >= h ? 0.44 : 0.4);
  const scale = Math.min(w, h) / 1080;
  const p = scene.palette;
  const isLight = style === "ink-scroll";

  const sparks = Array.from({ length: 16 }, (_, i) => {
    const seed = scene.index * 37;
    const px = (((seed + i * 197) % 86) + 7) * 0.01 * w;
    const py = (((seed * 3 + i * 131) % 62) + 10) * 0.01 * h;
    const r = 2.2 + (i % 4) * 1.4;
    const op = 0.22 + (i % 3) * 0.16;
    const col = i % 2 === 0 ? p.highlight : p.accent;
    return { px, py, r, op, col };
  });

  const renderMotif = () => {
    switch (scene.motif) {
      case "voiceprint-wave": {
        const bars = Array.from({ length: 35 }, (_, idx) => {
          const i = idx - 17;
          const amp = Math.round(
            36 + 145 * Math.abs(Math.sin(i * 0.42 + scene.index)) * Math.exp(-Math.abs(i) / 15)
          );
          const isSpike = Math.abs(i - 4) <= 2;
          return { x: i * 22, amp, isSpike };
        });
        const wavePts = Array.from({ length: 56 }, (_, k) => {
          const x = -440 + k * 16;
          const y = Math.sin(x * 0.025 + scene.index) * 84;
          return `${x},${y.toFixed(1)}`;
        }).join(" ");
        return (
          <>
            <circle cx="0" cy="0" r="245" fill={p.bg_primary} fillOpacity="0.55" stroke={p.accent} strokeWidth="2.5" strokeOpacity="0.45" />
            <circle className={animate ? "svg-pulse" : undefined} cx="0" cy="0" r="192" fill="none" stroke={p.accent} strokeWidth="1.8" strokeDasharray="10 8" />
            {bars.map((b, idx) => (
              <rect
                key={idx}
                x={b.x - 6}
                y={-b.amp}
                width={12}
                height={b.amp * 2}
                rx={6}
                fill={b.isSpike ? p.highlight : p.accent}
                fillOpacity={b.isSpike ? 0.94 : 0.78}
              />
            ))}
            <polyline points={wavePts} fill="none" stroke={p.ink} strokeWidth="3" strokeOpacity="0.74" />
            <circle cx="88" cy="-148" r="34" fill="none" stroke={p.highlight} strokeWidth="3" />
            <line x1="112" y1="-172" x2="185" y2="-218" stroke={p.highlight} strokeWidth="2.5" />
            <circle cx="190" cy="-220" r="6" fill={p.highlight} />
          </>
        );
      }

      case "deepfake-split": {
        const mesh: Array<[number, number, number, number]> = [
          [0, -220, 72, -95],
          [72, -95, 178, -45],
          [0, -60, 72, -95],
          [0, -60, 125, 35],
          [72, -95, 125, 35],
          [125, 35, 152, 105],
          [0, 80, 125, 35],
          [0, 80, 80, 190],
          [125, 35, 80, 190],
        ];
        return (
          <>
            <ellipse cx="0" cy="-10" rx="195" ry="235" fill={p.bg_primary} fillOpacity="0.65" stroke={p.ink} strokeWidth="2.5" strokeOpacity="0.4" />
            <path d="M 0 -220 C -135 -220 -185 -115 -170 25 C -155 135 -85 210 0 220 Z" fill={p.accent} fillOpacity="0.22" stroke={p.accent} strokeWidth="3.5" />
            <path d="M -98 -35 Q -62 -60 -28 -35" fill="none" stroke={p.ink} strokeWidth="4.5" strokeLinecap="round" />
            <path d="M -86 92 Q -42 115 0 112" fill="none" stroke={p.ink} strokeWidth="4" strokeLinecap="round" />
            <path d="M 0 -220 L 120 -165 L 178 -45 L 152 105 L 80 190 L 0 220 Z" fill={p.highlight} fillOpacity="0.18" stroke={p.highlight} strokeWidth="3" />
            {mesh.map(([x1, y1, x2, y2], idx) => (
              <g key={idx}>
                <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={p.highlight} strokeWidth="1.8" strokeOpacity="0.75" />
                <circle cx={x2} cy={y2} r="5" fill={p.ink} />
              </g>
            ))}
            <line x1="0" y1="-275" x2="0" y2="265" stroke={p.highlight} strokeWidth="4" />
            <rect className={animate ? "svg-pulse" : undefined} x="-260" y="-14" width="520" height="8" fill={p.accent} fillOpacity="0.5" />
          </>
        );
      }

      case "campus-shield":
        return (
          <>
            <circle className={animate ? "svg-pulse" : undefined} cx="0" cy="-10" r="260" fill="none" stroke={p.accent} strokeWidth="2" strokeDasharray="14 10" />
            <path
              d="M 0 -245 L 205 -165 L 185 35 C 165 148 85 215 0 255 C -85 215 -165 148 -185 35 L -205 -165 Z"
              fill={p.bg_primary}
              fillOpacity="0.78"
              stroke={`url(#accentGrad-${uid})`}
              strokeWidth="6"
            />
            <path
              d="M 0 -205 L 165 -140 L 148 25 C 132 118 68 175 0 208 C -68 175 -132 118 -148 25 L -165 -140 Z"
              fill={p.accent}
              fillOpacity="0.16"
              stroke={p.accent}
              strokeWidth="2"
            />
            <path d="M -110 25 L 0 -55 L 110 25 L 92 25 L 92 95 L -92 95 L -92 25 Z" fill={p.ink} fillOpacity="0.9" />
            {[-62, -22, 22, 62].map((x) => (
              <rect key={x} x={x - 8} y="35" width="16" height="58" fill={p.bg_primary} />
            ))}
            <circle cx="0" cy="-115" r="36" fill={p.accent} fillOpacity="0.28" stroke={p.highlight} strokeWidth="3" />
            <path d="M -16 -115 L -4 -102 L 18 -128" fill="none" stroke={p.highlight} strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
          </>
        );

      case "cyber-alert":
        return (
          <>
            {[95, 165, 235].map((r) => (
              <circle key={r} cx="0" cy="-10" r={r} fill="none" stroke={p.accent} strokeWidth="2" strokeOpacity="0.42" />
            ))}
            <path className={animate ? "svg-pulse" : undefined} d="M 0 -10 L 180 -155 A 235 235 0 0 1 232 22 Z" fill={p.highlight} fillOpacity="0.24" />
            <line x1="-260" y1="-10" x2="260" y2="-10" stroke={p.accent} strokeWidth="1.5" strokeOpacity="0.4" />
            <line x1="0" y1="-265" x2="0" y2="245" stroke={p.accent} strokeWidth="1.5" strokeOpacity="0.4" />
            <polygon points="0,-135 128,85 -128,85" fill={p.bg_primary} fillOpacity="0.85" stroke={p.highlight} strokeWidth="6" strokeLinejoin="round" />
            <line x1="0" y1="-65" x2="0" y2="20" stroke={p.highlight} strokeWidth="12" strokeLinecap="round" />
            <circle cx="0" cy="52" r="8" fill={p.highlight} />
            {[
              [-155, -95],
              [148, -110],
              [168, 72],
            ].map(([bx, by], idx) => (
              <g key={idx}>
                <circle cx={bx} cy={by} r="10" fill={p.accent} />
                <circle cx={bx} cy={by} r="22" fill="none" stroke={p.accent} strokeWidth="2" strokeOpacity="0.55" />
              </g>
            ))}
          </>
        );

      case "apricot-altar":
        return (
          <>
            <circle cx="0" cy="-45" r="210" fill={p.highlight} fillOpacity="0.22" />
            <circle cx="0" cy="-45" r="165" fill={p.accent} fillOpacity="0.25" />
            <path d="M 0 -225 L 18 -195 C 65 -148 130 -122 195 -112 L 160 -92 L -160 -92 L -195 -112 C -130 -122 -65 -148 -18 -195 Z" fill={p.ink} />
            <circle cx="0" cy="-232" r="10" fill={p.highlight} />
            <path d="M -155 -60 L 155 -60 C 205 -48 242 -34 275 -22 L 238 0 L -238 0 L -275 -22 C -242 -34 -205 -48 -155 -60 Z" fill={p.accent} />
            <rect x="-152" y="-92" width="304" height="32" fill={p.highlight} fillOpacity="0.82" />
            {[-145, -52, 52, 145].map((x) => (
              <rect key={x} x={x - 11} y="0" width="22" height="158" fill={p.accent} />
            ))}
            <rect x="-220" y="155" width="440" height="24" rx="4" fill={p.ink} fillOpacity="0.88" />
            <rect x="-265" y="179" width="530" height="26" rx="4" fill={p.ink} fillOpacity="0.72" />
            <path d="M -390 120 Q -280 40 -175 68 T -75 20" fill="none" stroke={p.ink} strokeWidth="6" strokeLinecap="round" strokeOpacity="0.75" />
            {[
              [-310, 66],
              [-250, 48],
              [-195, 65],
              [-135, 42],
              [-85, 22],
            ].map(([bx, by], idx) => (
              <g key={idx}>
                <circle cx={bx} cy={by} r="11" fill={p.highlight} />
                <circle cx={bx + 6} cy={by - 5} r="7" fill={p.accent} fillOpacity="0.85" />
              </g>
            ))}
          </>
        );

      case "campus-gate":
        return (
          <>
            <circle cx="0" cy="-55" r="205" fill={p.highlight} fillOpacity="0.24" />
            <polygon points="-70,175 70,175 290,280 -290,280" fill={p.highlight} fillOpacity="0.22" />
            <path d="M -180 -125 Q 0 -170 180 -125 L 210 -92 L -210 -92 Z" fill={p.accent} />
            <path d="M -320 -55 Q -235 -85 -155 -55 L -145 -32 L -338 -32 Z" fill={p.ink} fillOpacity="0.9" />
            <path d="M 155 -55 Q 235 -85 320 -55 L 338 -32 L 145 -32 Z" fill={p.ink} fillOpacity="0.9" />
            <rect x="-172" y="-92" width="344" height="44" fill={p.highlight} fillOpacity="0.9" />
            {[-275, -135, 135, 275].map((x) => (
              <rect key={x} x={x - 16} y="-48" width="32" height="225" fill={p.ink} fillOpacity="0.9" />
            ))}
            <path d="M -95 177 L -95 25 A 95 95 0 0 1 95 25 L 95 177 Z" fill={p.highlight} fillOpacity="0.16" stroke={p.highlight} strokeWidth="3" />
            <rect x="-345" y="175" width="690" height="24" fill={p.ink} fillOpacity="0.85" />
          </>
        );

      case "torch-beacon":
        return (
          <>
            {Array.from({ length: 11 }, (_, idx) => {
              const deg = -75 + idx * 15;
              const rad = ((deg - 90) * Math.PI) / 180;
              return (
                <line
                  key={idx}
                  x1="0"
                  y1="-80"
                  x2={Math.cos(rad) * 320}
                  y2={-80 + Math.sin(rad) * 320}
                  stroke={p.highlight}
                  strokeWidth="4"
                  strokeOpacity="0.28"
                />
              );
            })}
            <g className={animate ? "svg-float" : undefined}>
              <path d="M 0 -265 C 88 -185 112 -95 62 -20 C 38 14 14 25 0 28 C -14 25 -38 14 -62 -20 C -112 -95 -88 -185 0 -265 Z" fill={p.accent} />
              <path d="M 0 -205 C 52 -145 64 -80 34 -24 C 18 2 6 12 0 14 C -6 12 -18 2 -34 -24 C -64 -80 -52 -145 0 -205 Z" fill={p.highlight} />
              <path d="M 0 -138 C 24 -100 28 -55 12 -18 L 0 0 L -12 -18 C -28 -55 -24 -100 0 -138 Z" fill={p.ink} fillOpacity="0.85" />
            </g>
            <polygon points="-76,12 76,12 52,58 -52,58" fill={p.ink} />
            <polygon points="-34,58 34,58 18,240 -18,240" fill={p.ink} fillOpacity="0.92" />
            <rect x="-86" y="12" width="172" height="12" rx="4" fill={p.highlight} />
          </>
        );

      case "scroll-archive":
        return (
          <>
            <rect x="-270" y="-150" width="540" height="300" rx="8" fill={p.ink} fillOpacity="0.92" stroke={p.highlight} strokeWidth="4" />
            <rect x="-245" y="-128" width="490" height="256" fill="none" stroke={p.accent} strokeWidth="2" strokeOpacity="0.6" />
            {[-286, 260].map((rx) => (
              <g key={rx}>
                <rect x={rx} y="-178" width="26" height="356" rx="10" fill={p.accent} stroke={p.highlight} strokeWidth="2.5" />
                <circle cx={rx + 13} cy="-178" r="14" fill={p.highlight} />
                <circle cx={rx + 13} cy="178" r="14" fill={p.highlight} />
              </g>
            ))}
            {Array.from({ length: 10 }, (_, idx) => {
              const colX = -195 + idx * 42;
              return (
                <g key={colX}>
                  <line x1={colX} y1="-112" x2={colX} y2="112" stroke={p.accent} strokeWidth="1.2" strokeOpacity="0.35" />
                  {[-92, -64, -36, -8, 20, 48, 76].map((ry) => (
                    <rect
                      key={ry}
                      x={colX - 14}
                      y={ry}
                      width="8"
                      height={(colX + ry) % 3 !== 0 ? 16 : 10}
                      rx="2"
                      fill={p.bg_primary}
                      fillOpacity="0.65"
                    />
                  ))}
                </g>
              );
            })}
            <circle cx="155" cy="-45" r="78" fill={p.highlight} fillOpacity="0.34" />
            <rect x="-215" y="42" width="46" height="46" rx="4" fill={p.accent} />
          </>
        );

      case "bronze-chimes":
        return (
          <>
            {[120, 200, 280].map((r) => (
              <circle key={r} className={animate ? "svg-pulse" : undefined} cx="0" cy="10" r={r} fill="none" stroke={p.highlight} strokeWidth="2" strokeOpacity="0.3" strokeDasharray="10 10" />
            ))}
            <rect x="-295" y="-175" width="590" height="22" rx="6" fill={p.accent} />
            <rect x="-265" y="-20" width="530" height="18" rx="5" fill={p.accent} />
            <rect x="-260" y="-175" width="24" height="365" fill={p.ink} fillOpacity="0.88" />
            <rect x="236" y="-175" width="24" height="365" fill={p.ink} fillOpacity="0.88" />
            <rect x="-315" y="185" width="630" height="22" rx="6" fill={p.ink} />
            {[-180, -120, -60, 0, 60, 120, 180].map((bx, idx) => {
              const bh = 86 + (3 - Math.abs(idx - 3)) * 10;
              return (
                <g key={bx}>
                  <line x1={bx} y1="-153" x2={bx} y2="-132" stroke={p.highlight} strokeWidth="3" />
                  <polygon points={`${bx - 16},-132 ${bx + 16},-132 ${bx + 22},${-132 + bh} ${bx - 22},${-132 + bh}`} fill={p.highlight} stroke={p.ink} strokeWidth="2.5" />
                </g>
              );
            })}
            {[-175, -88, 0, 88, 175].map((bx, idx) => {
              const bh = 128 + (2 - Math.abs(idx - 2)) * 14;
              return (
                <g key={bx}>
                  <line x1={bx} y1="-2" x2={bx} y2="20" stroke={p.highlight} strokeWidth="4" />
                  <polygon points={`${bx - 24},20 ${bx + 24},20 ${bx + 34},${20 + bh} ${bx - 34},${20 + bh}`} fill={p.accent} fillOpacity="0.88" stroke={p.highlight} strokeWidth="3" />
                  <line x1={bx - 20} y1={20 + bh * 0.55} x2={bx + 20} y2={20 + bh * 0.55} stroke={p.highlight} strokeWidth="3" />
                </g>
              );
            })}
          </>
        );

      case "taishan-sunrise":
        return (
          <>
            <circle cx="85" cy="-125" r="115" fill={p.accent} fillOpacity="0.88" />
            <circle cx="85" cy="-125" r="152" fill={p.highlight} fillOpacity="0.22" />
            <path d="M -460 190 L -250 -65 L -95 55 L 70 -95 L 255 40 L 460 -35 L 460 220 L -460 220 Z" fill={p.ink} fillOpacity="0.34" />
            <path d="M -390 220 L -155 -25 L -18 -170 L 125 -10 L 365 220 Z" fill={p.ink} fillOpacity="0.78" />
            <path d="M -18 -170 L 38 -55 L -58 -15 Z" fill={p.highlight} fillOpacity="0.52" />
            <path d="M -450 118 Q -280 65 -115 112 T 195 102 T 450 125 L 450 230 L -450 230 Z" fill={p.bg_primary} fillOpacity="0.72" />
            <path d="M -420 155 Q -210 105 0 148 T 420 150" fill="none" stroke={p.highlight} strokeWidth="4" strokeOpacity="0.65" />
            {[
              [-185, -155],
              [-125, -188],
              [-235, -115],
            ].map(([cx0, cy0], idx) => (
              <path key={idx} d={`M ${cx0 - 22} ${cy0 + 6} Q ${cx0 - 8} ${cy0 - 10} ${cx0} ${cy0} Q ${cx0 + 10} ${cy0 - 12} ${cx0 + 24} ${cy0 + 4}`} fill="none" stroke={p.ink} strokeWidth="3.2" strokeLinecap="round" />
            ))}
          </>
        );

      case "bamboo-slips":
        return (
          <>
            <circle cx="0" cy="-10" r="225" fill={p.highlight} fillOpacity="0.16" />
            {Array.from({ length: 11 }, (_, idx) => {
              const i = idx - 5;
              const bx = i * 44;
              const cy0 = i * i * 1.4;
              return (
                <g key={i}>
                  <rect x={bx - 15} y={-175 + cy0} width="30" height="335" rx="5" fill={p.highlight} fillOpacity="0.82" stroke={p.ink} strokeWidth="2.2" />
                  {[0, 1, 2, 3, 4].map((r) => (
                    <line
                      key={r}
                      x1={bx}
                      y1={-135 + cy0 + r * 52}
                      x2={bx}
                      y2={-113 + cy0 + r * 52}
                      stroke={p.ink}
                      strokeWidth="3.5"
                      strokeOpacity="0.65"
                      strokeLinecap="round"
                    />
                  ))}
                </g>
              );
            })}
            <path d="M -255 -95 Q 0 -130 255 -95" fill="none" stroke={p.accent} strokeWidth="8" strokeLinecap="round" />
            <path d="M -255 92 Q 0 58 255 92" fill="none" stroke={p.accent} strokeWidth="8" strokeLinecap="round" />
          </>
        );

      case "guochao-pavilion":
        return (
          <>
            <ellipse cx="0" cy="-20" rx="310" ry="118" transform="rotate(-14)" fill="none" stroke={p.highlight} strokeWidth="3" strokeOpacity="0.68" />
            <ellipse cx="0" cy="-20" rx="285" ry="102" transform="rotate(16)" fill="none" stroke={p.accent} strokeWidth="2.5" strokeDasharray="14 8" strokeOpacity="0.72" />
            {[
              [-255, -88],
              [245, -72],
              [185, 95],
              [-205, 82],
            ].map(([ox, oy], idx) => (
              <g key={idx}>
                <circle cx={ox} cy={oy} r="11" fill={p.highlight} />
                <circle cx={ox} cy={oy} r="22" fill="none" stroke={p.highlight} strokeWidth="2" strokeOpacity="0.5" />
              </g>
            ))}
            <path d="M 0 -225 L 118 -135 L -118 -135 Z" fill={p.accent} />
            <rect x="-78" y="-135" width="156" height="62" fill={p.ink} fillOpacity="0.88" />
            <path d="M -165 -68 Q 0 -105 165 -68 L 145 -45 L -145 -45 Z" fill={p.highlight} />
            <rect x="-112" y="-45" width="224" height="92" fill={p.ink} fillOpacity="0.88" />
            <path d="M -215 48 Q 0 14 215 48 L 190 74 L -190 74 Z" fill={p.accent} />
            <rect x="-148" y="74" width="296" height="96" fill={p.ink} fillOpacity="0.85" />
            <rect x="-42" y="102" width="84" height="68" rx="40" fill={p.highlight} fillOpacity="0.85" />
          </>
        );

      case "luding-bridge":
        return (
          <>
            <polygon points="-460,-230 -255,-175 -210,240 -460,240" fill={p.ink} fillOpacity="0.88" />
            <polygon points="460,-230 255,-175 210,240 460,240" fill={p.ink} fillOpacity="0.88" />
            <path d="M -335 -175 L -235 -175 L -220 -198 L -350 -198 Z" fill={p.accent} />
            <path d="M 235 -175 L 335 -175 L 350 -198 L 220 -198 Z" fill={p.accent} />
            {[-95, -62, -28, 6, 38, 68].map((dy, idx) => (
              <path
                key={dy}
                d={`M -255 ${dy} Q 0 ${dy + 64 + idx * 9} 255 ${dy}`}
                fill="none"
                stroke={idx === 1 || idx === 4 ? p.highlight : p.ink}
                strokeWidth={idx < 2 ? 6 : 4.5}
                strokeDasharray="18 6"
              />
            ))}
            <circle className={animate ? "svg-pulse" : undefined} cx="0" cy="-22" r="56" fill={p.accent} fillOpacity="0.45" />
            <circle cx="0" cy="-22" r="24" fill={p.highlight} />
            {[148, 184, 218].map((wy) => (
              <path key={wy} d={`M -260 ${wy} Q -180 ${wy - 30} -100 ${wy} T 60 ${wy} T 260 ${wy}`} fill="none" stroke={p.highlight} strokeWidth="5" strokeOpacity="0.72" />
            ))}
          </>
        );

      case "snowy-ridge":
        return (
          <>
            <circle cx="-110" cy="-155" r="95" fill={p.highlight} fillOpacity="0.28" />
            <polygon points="-440,220 -190,-130 40,220" fill={p.ink} fillOpacity="0.45" />
            <polygon points="-160,220 75,-210 390,220" fill={p.ink} fillOpacity="0.92" />
            <polygon points="75,-210 155,220 390,220" fill={p.bg_primary} fillOpacity="0.72" />
            <polygon points="-190,-130 -120,220 40,220" fill={p.bg_primary} fillOpacity="0.58" />
            <line x1="75" y1="-210" x2="75" y2="-295" stroke={p.highlight} strokeWidth="5" />
            <path d="M 75 -292 Q 132 -310 182 -278 Q 140 -255 75 -242 Z" fill={p.accent} />
            {[-90, -15, 65].map((wy) => (
              <path key={wy} d={`M -380 ${wy} Q -120 ${wy - 35} 180 ${wy + 10} T 410 ${wy - 20}`} fill="none" stroke={p.ink} strokeWidth="3" strokeOpacity="0.35" strokeDasharray="42 18" />
            ))}
          </>
        );

      case "red-banner": {
        const starPts = Array.from({ length: 10 }, (_, k) => {
          const ang = ((k * 36 - 90) * Math.PI) / 180;
          const rad = k % 2 === 0 ? 42 : 17;
          return `${(45 + Math.cos(ang) * rad).toFixed(1)},${(-135 + Math.sin(ang) * rad).toFixed(1)}`;
        }).join(" ");
        return (
          <>
            {Array.from({ length: 10 }, (_, idx) => {
              const deg = -150 + idx * 12;
              const rad = (deg * Math.PI) / 180;
              return (
                <line
                  key={idx}
                  x1="-140"
                  y1="160"
                  x2={-140 + Math.cos(rad) * 560}
                  y2={160 + Math.sin(rad) * 560}
                  stroke={p.highlight}
                  strokeWidth="5"
                  strokeOpacity="0.22"
                />
              );
            })}
            <line x1="-220" y1="225" x2="-70" y2="-235" stroke={p.highlight} strokeWidth="10" strokeLinecap="round" />
            <circle cx="-68" cy="-244" r="14" fill={p.highlight} />
            <path d="M -72 -225 C 35 -265 160 -175 295 -215 L 250 -25 C 125 18 10 -65 -112 -25 Z" fill={p.accent} stroke={p.highlight} strokeWidth="3" />
            <path d="M -88 -125 C 25 -158 145 -80 272 -118" fill="none" stroke={p.highlight} strokeWidth="5" strokeOpacity="0.6" />
            <polygon points={starPts} fill={p.highlight} />
            <path d="M -420 225 L -240 110 L -70 185 L 115 95 L 320 175 L 430 225 Z" fill={p.ink} fillOpacity="0.82" />
          </>
        );
      }

      case "starry-lantern":
      default: {
        const stars: Array<[number, number]> = [
          [-260, -145],
          [-145, -205],
          [10, -175],
          [165, -210],
          [275, -125],
        ];
        return (
          <>
            <polyline points={stars.map(([x, y]) => `${x},${y}`).join(" ")} fill="none" stroke={p.highlight} strokeWidth="2" strokeDasharray="8 8" strokeOpacity="0.55" />
            {stars.map(([sx, sy], idx) => (
              <circle key={idx} cx={sx} cy={sy} r="6" fill={p.highlight} />
            ))}
            {[
              [-165, 25, 0.72],
              [0, -55, 1.15],
              [175, 10, 0.82],
            ].map(([lx, ly, ls], idx) => (
              <g key={idx} className={animate ? "svg-float" : undefined} transform={`translate(${lx},${ly}) scale(${ls})`}>
                <circle cx="0" cy="0" r="95" fill={p.highlight} fillOpacity="0.2" />
                <line x1="0" y1="-108" x2="0" y2="-68" stroke={p.highlight} strokeWidth="3" />
                <rect x="-28" y="-72" width="56" height="14" rx="4" fill={p.ink} />
                <ellipse cx="0" cy="0" rx="58" ry="66" fill={p.accent} stroke={p.highlight} strokeWidth="3" />
                <ellipse cx="0" cy="0" rx="28" ry="64" fill="none" stroke={p.highlight} strokeWidth="2" strokeOpacity="0.7" />
                <rect x="-24" y="58" width="48" height="14" rx="4" fill={p.ink} />
                <line x1="0" y1="72" x2="0" y2="112" stroke={p.highlight} strokeWidth="4" />
              </g>
            ))}
            <path d="M -420 220 L -420 155 L -290 155 L -250 115 L -210 155 L -90 155 L -90 125 L 90 125 L 90 155 L 220 155 L 265 110 L 310 155 L 420 155 L 420 220 Z" fill={p.ink} fillOpacity="0.75" />
          </>
        );
      }
    }
  };

  return (
    <svg
      viewBox={`0 0 ${w} ${h}`}
      width="100%"
      height="100%"
      preserveAspectRatio="xMidYMid slice"
      aria-label={scene.title}
    >
      <defs>
        <linearGradient id={`bgGrad-${uid}`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor={p.bg_primary} />
          <stop offset="100%" stopColor={p.bg_secondary} />
        </linearGradient>
        <radialGradient
          id={`focalGlow-${uid}`}
          cx={`${(cx / w) * 100}%`}
          cy={`${(cy / h) * 100}%`}
          r="52%"
        >
          <stop offset="0%" stopColor={p.highlight} stopOpacity={isLight ? 0.26 : 0.34} />
          <stop offset="55%" stopColor={p.accent} stopOpacity={isLight ? 0.1 : 0.14} />
          <stop offset="100%" stopColor={p.bg_primary} stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`accentGrad-${uid}`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor={p.highlight} />
          <stop offset="100%" stopColor={p.accent} />
        </linearGradient>
        <pattern
          id={`woodHatch-${uid}`}
          width="24"
          height="24"
          patternUnits="userSpaceOnUse"
          patternTransform="rotate(-28)"
        >
          <line x1="0" y1="0" x2="0" y2="24" stroke={p.ink} strokeWidth="1.3" strokeOpacity="0.09" />
          <line x1="12" y1="0" x2="12" y2="24" stroke={p.accent} strokeWidth="0.8" strokeOpacity="0.07" />
        </pattern>
        <pattern id={`cyberGrid-${uid}`} width="64" height="64" patternUnits="userSpaceOnUse">
          <path d="M 64 0 L 0 0 0 64" fill="none" stroke={p.accent} strokeWidth="1" strokeOpacity="0.14" />
        </pattern>
      </defs>

      <rect width={w} height={h} fill={`url(#bgGrad-${uid})`} />
      <rect width={w} height={h} fill={`url(#focalGlow-${uid})`} />

      {style === "woodblock" && (
        <>
          <rect width={w} height={h} fill={`url(#woodHatch-${uid})`} />
          {Array.from({ length: 24 }, (_, idx) => {
            const rad = ((idx * 15) * Math.PI) / 180;
            return (
              <line
                key={idx}
                x1={cx}
                y1={cy}
                x2={cx + Math.cos(rad) * Math.max(w, h) * 0.9}
                y2={cy + Math.sin(rad) * Math.max(w, h) * 0.9}
                stroke={p.highlight}
                strokeWidth="2"
                strokeOpacity="0.09"
              />
            );
          })}
          <rect x="34" y="34" width={w - 68} height={h - 68} fill="none" stroke={p.ink} strokeWidth="3" strokeOpacity="0.3" />
        </>
      )}

      {style === "guochao" && (
        <>
          {[0.34, 0.45, 0.56].map((ratio, idx) => (
            <circle
              key={idx}
              cx={cx}
              cy={cy}
              r={Math.min(w, h) * ratio}
              fill="none"
              stroke={p.highlight}
              strokeWidth="1.8"
              strokeOpacity={0.22 - idx * 0.06}
            />
          ))}
          <path
            d={`M 0 ${h * 0.72} Q ${w * 0.18} ${h * 0.67} ${w * 0.36} ${h * 0.71} T ${w * 0.72} ${h * 0.7} T ${w} ${h * 0.72} L ${w} ${h} L 0 ${h} Z`}
            fill={p.bg_primary}
            fillOpacity="0.48"
          />
        </>
      )}

      {style === "cyber-guard" && (
        <>
          <rect width={w} height={h} fill={`url(#cyberGrid-${uid})`} />
          <line x1="0" y1={h * 0.72} x2={w} y2={h * 0.72} stroke={p.accent} strokeWidth="1.6" strokeOpacity="0.42" />
          {Array.from({ length: 13 }, (_, idx) => {
            const i = idx - 6;
            return (
              <line
                key={i}
                x1={cx + i * 48}
                y1={h * 0.72}
                x2={cx + i * w * 0.14}
                y2={h}
                stroke={p.accent}
                strokeWidth="1"
                strokeOpacity="0.22"
              />
            );
          })}
        </>
      )}

      {style === "ink-scroll" && (
        <>
          <path
            d={`M 0 ${h * 0.72} Q ${w * 0.16} ${h * 0.5} ${w * 0.34} ${h * 0.64} T ${w * 0.68} ${h * 0.55} T ${w} ${h * 0.66} L ${w} ${h} L 0 ${h} Z`}
            fill={p.ink}
            fillOpacity="0.09"
          />
          <path
            d={`M 0 ${h * 0.78} Q ${w * 0.24} ${h * 0.6} ${w * 0.48} ${h * 0.72} T ${w * 0.85} ${h * 0.64} L ${w} ${h * 0.72} L ${w} ${h} L 0 ${h} Z`}
            fill={p.ink}
            fillOpacity="0.14"
          />
          <rect x="32" y="32" width={w - 64} height={h - 64} fill="none" stroke={p.accent} strokeWidth="1.5" strokeOpacity="0.34" />
        </>
      )}

      <g>
        {sparks.map((s, idx) => (
          <circle key={idx} cx={s.px} cy={s.py} r={s.r} fill={s.col} fillOpacity={s.op} />
        ))}
      </g>

      <g transform={`translate(${cx},${cy}) scale(${scale})`}>{renderMotif()}</g>
    </svg>
  );
};
