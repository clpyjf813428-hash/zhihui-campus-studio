import React, { memo, useId } from "react";
import type { AspectRatio, StoryboardScene, VisualStyle } from "../types/studio";

interface Props {
  scene: StoryboardScene;
  style: VisualStyle;
  aspectRatio?: AspectRatio;
  animate?: boolean;
}

const PineSilhouette: React.FC<{
  cx: number;
  baseY: number;
  scale: number;
  fill: string;
  opacity?: number;
}> = ({ cx, baseY, scale, fill, opacity = 0.85 }) => (
  <g transform={`translate(${cx},${baseY}) scale(${scale})`} fill={fill} fillOpacity={opacity}>
    <path d="M -7 0 C -5 -55 -2 -110 2 -165 L 10 -165 C 8 -108 11 -52 14 0 Z" />
    <ellipse cx="-24" cy="-148" rx="44" ry="15" />
    <ellipse cx="28" cy="-164" rx="48" ry="16" />
    <ellipse cx="4" cy="-192" rx="54" ry="18" />
    <ellipse cx="-32" cy="-112" rx="38" ry="13" />
    <ellipse cx="34" cy="-124" rx="40" ry="13" />
  </g>
);

const StudentSilhouette: React.FC<{
  cx: number;
  baseY: number;
  scale: number;
  fill: string;
  opacity?: number;
}> = ({ cx, baseY, scale, fill, opacity = 0.82 }) => (
  <g transform={`translate(${cx},${baseY}) scale(${scale})`} fill={fill} fillOpacity={opacity}>
    <circle cx="0" cy="-94" r="13" />
    <path d="M -16 -76 C -16 -82 16 -82 16 -76 L 22 -30 L 12 -30 L 14 0 L 3 0 L 0 -32 L -4 -32 L -8 0 L -19 0 L -14 -32 L -22 -34 Z" />
    <rect x="11" y="-58" width="16" height="22" rx="2" transform="rotate(-10 11 -58)" />
  </g>
);

const SvgSceneRendererImpl: React.FC<Props> = ({
  scene,
  style,
  aspectRatio = "16:9",
  animate = true,
}) => {
  const uid = useId().replace(/:/g, "");
  const w = aspectRatio === "16:9" ? 1920 : 1080;
  const h = aspectRatio === "16:9" ? 1080 : 1920;
  const cx = w / 2;
  const cy = h * (w >= h ? 0.45 : 0.41);
  const scale = Math.min(w, h) / 1080;
  const p = scene.palette;
  const isLight = style === "ink-scroll";

  const sparks = Array.from({ length: 24 }, (_, i) => {
    const seed = scene.index * 41;
    const px = (((seed + i * 197) % 90) + 5) * 0.01 * w;
    const py = (((seed * 3 + i * 131) % 68) + 8) * 0.01 * h;
    const r = 1.8 + (i % 4) * 1.3;
    const op = 0.2 + (i % 3) * 0.16;
    const col = i % 2 === 0 ? p.highlight : p.accent;
    return { px, py, r, op, col };
  });

  const renderMotif = () => {
    switch (scene.motif) {
      case "voiceprint-wave": {
        const bars = Array.from({ length: 57 }, (_, idx) => {
          const i = idx - 28;
          const amp = Math.round(
            28 + 168 * Math.abs(Math.sin(i * 0.38 + scene.index)) * Math.exp(-Math.abs(i) / 18)
          );
          const isSpike = Math.abs(i - 5) <= 3;
          return { x: i * 24, amp, isSpike };
        });
        const waveMain = Array.from({ length: 87 }, (_, k) => {
          const x = -860 + k * 20;
          const y = -10 + Math.sin(x * 0.02 + scene.index) * 92;
          return `${x},${y.toFixed(1)}`;
        }).join(" ");
        const waveSub = Array.from({ length: 87 }, (_, k) => {
          const x = -860 + k * 20;
          const y = -10 + Math.cos(x * 0.015 - scene.index) * 54;
          return `${x},${y.toFixed(1)}`;
        }).join(" ");
        return (
          <>
            <rect x="-920" y="-260" width="230" height="440" rx="14" fill={p.bg_primary} fillOpacity="0.52" stroke={p.accent} strokeWidth="1.5" strokeOpacity="0.28" />
            {Array.from({ length: 12 }, (_, idx) => {
              const rIdx = Math.floor(idx / 3);
              const cIdx = idx % 3;
              const lit = (rIdx + cIdx + scene.index) % 3 === 0;
              return (
                <rect
                  key={idx}
                  x={-892 + cIdx * 64}
                  y={-225 + rIdx * 76}
                  width="42"
                  height="48"
                  rx="4"
                  fill={lit ? p.highlight : p.accent}
                  fillOpacity={lit ? 0.24 : 0.08}
                />
              );
            })}
            <rect x="650" y="-235" width="245" height="360" rx="12" fill={p.bg_primary} fillOpacity="0.58" stroke={p.highlight} strokeWidth="1.6" strokeOpacity="0.38" />
            {Array.from({ length: 7 }, (_, li) => {
              const ly = -195 + li * 42;
              const lw = 110 + ((li * 37 + scene.index * 19) % 90);
              return (
                <g key={li}>
                  <rect x="676" y={ly} width={lw} height="10" rx="5" fill={li === 2 || li === 5 ? p.highlight : p.accent} fillOpacity="0.52" />
                  <rect x="676" y={ly + 16} width="190" height="3" fill={p.ink} fillOpacity="0.16" />
                </g>
              );
            })}
            <circle cx="0" cy="-10" r="285" fill={p.bg_primary} fillOpacity="0.48" stroke={p.accent} strokeWidth="2.2" strokeOpacity="0.42" />
            <circle className={animate ? "svg-pulse" : undefined} cx="0" cy="-10" r="220" fill="none" stroke={p.accent} strokeWidth="1.6" strokeDasharray="10 8" />
            <line x1="-880" y1="-10" x2="880" y2="-10" stroke={p.accent} strokeWidth="1.5" strokeOpacity="0.3" />
            {bars.map((b, idx) => (
              <rect
                key={idx}
                x={b.x - 6}
                y={-10 - b.amp}
                width={12}
                height={b.amp * 2}
                rx={6}
                fill={b.isSpike ? p.highlight : p.accent}
                fillOpacity={b.isSpike ? 0.94 : 0.74}
              />
            ))}
            <polyline points={waveSub} fill="none" stroke={p.accent} strokeWidth="2" strokeOpacity="0.45" />
            <polyline points={waveMain} fill="none" stroke={p.ink} strokeWidth="3.2" strokeOpacity="0.78" />
            <circle cx="120" cy="-152" r="46" fill={p.highlight} fillOpacity="0.16" stroke={p.highlight} strokeWidth="3.5" />
            <line x1="154" y1="-182" x2="265" y2="-238" stroke={p.highlight} strokeWidth="2.5" />
            <line x1="265" y1="-238" x2="415" y2="-238" stroke={p.highlight} strokeWidth="2.5" />
            <circle cx="265" cy="-238" r="6" fill={p.highlight} />
            <rect x="285" y="-262" width="120" height="16" rx="4" fill={p.highlight} fillOpacity="0.72" />
          </>
        );
      }

      case "deepfake-split": {
        const mesh: Array<[number, number, number, number]> = [
          [0, -235, 76, -100],
          [76, -100, 190, -48],
          [0, -64, 76, -100],
          [0, -64, 134, 36],
          [76, -100, 134, 36],
          [134, 36, 160, 110],
          [0, 84, 134, 36],
          [0, 84, 84, 198],
          [134, 36, 84, 198],
          [76, -100, 145, -135],
          [134, 36, 225, 18],
        ];
        return (
          <>
            <rect x="-920" y="-295" width="905" height="620" fill={p.accent} fillOpacity="0.06" />
            <rect x="15" y="-295" width="905" height="620" fill={p.highlight} fillOpacity="0.07" />
            {Array.from({ length: 14 }, (_, k) => {
              const rx = 220 + ((k * 53) % 640);
              const ry = -245 + ((k * 71) % 440);
              const rw = 24 + (k % 4) * 16;
              const lx = -840 + ((k * 49) % 520);
              return (
                <g key={k}>
                  <rect x={rx} y={ry} width={rw} height="12" rx="2" fill={p.highlight} fillOpacity="0.28" />
                  <circle cx={lx} cy={ry} r={6 + (k % 3) * 4} fill={p.accent} fillOpacity="0.18" />
                </g>
              );
            })}
            <circle cx="0" cy="-15" r="285" fill="none" stroke={p.accent} strokeWidth="1.8" strokeDasharray="14 10" strokeOpacity="0.45" />
            <ellipse cx="0" cy="-15" rx="205" ry="248" fill={p.bg_primary} fillOpacity="0.72" stroke={p.ink} strokeWidth="2.5" strokeOpacity="0.42" />
            <path d="M 0 -235 C -145 -235 -195 -120 -178 24 C -162 140 -88 218 0 228 Z" fill={p.accent} fillOpacity="0.24" stroke={p.accent} strokeWidth="3.6" />
            <path d="M -108 -42 Q -68 -68 -32 -42" fill="none" stroke={p.ink} strokeWidth="4.5" strokeLinecap="round" />
            <circle cx="-72" cy="-12" r="10" fill={p.ink} fillOpacity="0.88" />
            <path d="M -90 95 Q -44 120 0 116" fill="none" stroke={p.ink} strokeWidth="4.2" strokeLinecap="round" />
            <path d="M -320 325 C -270 218 -140 198 0 198 L 0 325 Z" fill={p.accent} fillOpacity="0.22" />
            <path d="M 0 -235 L 128 -178 L 190 -48 L 160 110 L 84 198 L 0 228 Z" fill={p.highlight} fillOpacity="0.2" stroke={p.highlight} strokeWidth="3.2" />
            {mesh.map(([x1, y1, x2, y2], idx) => (
              <g key={idx}>
                <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={p.highlight} strokeWidth="2" strokeOpacity="0.78" />
                <circle cx={x2} cy={y2} r="5.2" fill={p.ink} />
              </g>
            ))}
            <line x1="0" y1="-320" x2="0" y2="335" stroke={p.highlight} strokeWidth="4.2" />
            <rect className={animate ? "svg-pulse" : undefined} x="-460" y="-16" width="920" height="8" fill={p.accent} fillOpacity="0.46" />
          </>
        );
      }

      case "campus-shield":
        return (
          <>
            <path
              d="M -1180 285 L -1180 185 L -840 185 L -790 120 L -740 185 L -580 185 L -580 140 L -410 140 L -410 185 L 410 185 L 410 135 L 590 135 L 590 185 L 760 185 L 810 118 L 860 185 L 1180 185 L 1180 720 L -1180 720 Z"
              fill={p.bg_primary}
              fillOpacity="0.76"
            />
            <path d="M -780 245 A 780 560 0 0 1 780 245" fill={p.accent} fillOpacity="0.08" stroke={p.accent} strokeWidth="2.6" strokeDasharray="16 10" strokeOpacity="0.58" />
            <path d="M -610 245 A 610 430 0 0 1 610 245" fill="none" stroke={p.highlight} strokeWidth="1.8" strokeOpacity="0.42" />
            <circle className={animate ? "svg-pulse" : undefined} cx="0" cy="-15" r="275" fill="none" stroke={p.accent} strokeWidth="2" strokeDasharray="12 10" />
            <path
              d="M 0 -260 L 218 -175 L 196 38 C 175 156 90 226 0 268 C -90 226 -175 156 -196 38 L -218 -175 Z"
              fill={p.bg_primary}
              fillOpacity="0.84"
              stroke={`url(#accentGrad-${uid})`}
              strokeWidth="6.5"
            />
            <path
              d="M 0 -218 L 175 -148 L 156 26 C 140 124 72 184 0 218 C -72 184 -140 124 -156 26 L -175 -148 Z"
              fill={p.accent}
              fillOpacity="0.18"
              stroke={p.accent}
              strokeWidth="2.2"
            />
            <path d="M -126 30 Q 0 -18 126 30 L 106 30 L 106 106 L -106 106 L -106 30 Z" fill={p.ink} fillOpacity="0.9" />
            <path d="M -144 30 Q 0 -64 144 30 L 118 38 L -118 38 Z" fill={p.highlight} />
            {[-68, -24, 24, 68].map((x) => (
              <rect key={x} x={x - 9} y="42" width="18" height="62" fill={p.bg_primary} />
            ))}
            <circle cx="0" cy="-120" r="38" fill={p.accent} fillOpacity="0.3" stroke={p.highlight} strokeWidth="3.2" />
            <path d="M -17 -120 L -4 -106 L 19 -134" fill="none" stroke={p.highlight} strokeWidth="6.5" strokeLinecap="round" strokeLinejoin="round" />
            <StudentSilhouette cx={-430} baseY={265} scale={1.05} fill={p.ink} opacity={0.78} />
            <StudentSilhouette cx={-360} baseY={272} scale={0.92} fill={p.accent} opacity={0.72} />
            <StudentSilhouette cx={390} baseY={268} scale={1.0} fill={p.ink} opacity={0.78} />
            <PineSilhouette cx={-660} baseY={270} scale={1.15} fill={p.ink} opacity={0.42} />
            <PineSilhouette cx={665} baseY={270} scale={1.1} fill={p.ink} opacity={0.42} />
          </>
        );

      case "cyber-alert":
        return (
          <>
            {[105, 185, 265, 360].map((r) => (
              <circle key={r} cx="0" cy="-12" r={r} fill="none" stroke={p.accent} strokeWidth="1.8" strokeOpacity={r < 300 ? 0.46 : 0.24} />
            ))}
            <path className={animate ? "svg-pulse" : undefined} d="M 0 -12 L 235 -215 A 315 315 0 0 1 312 34 Z" fill={p.highlight} fillOpacity="0.24" />
            <line x1="-880" y1="-12" x2="880" y2="-12" stroke={p.accent} strokeWidth="1.4" strokeOpacity="0.34" />
            <line x1="0" y1="-340" x2="0" y2="320" stroke={p.accent} strokeWidth="1.4" strokeOpacity="0.34" />
            {[-660, 660].map((tx) => (
              <g key={tx}>
                <polygon points={`${tx - 28},260 ${tx + 28},260 ${tx + 8},-110 ${tx - 8},-110`} fill={p.ink} fillOpacity="0.32" />
                <circle cx={tx} cy="-120" r="14" fill={p.accent} />
                <circle cx={tx} cy="-120" r="34" fill="none" stroke={p.accent} strokeWidth="2" strokeOpacity="0.45" />
                <line x1={tx} y1="-120" x2={tx < 0 ? 0 : 185} y2={tx < 0 ? -12 : -115} stroke={p.highlight} strokeWidth="2" strokeDasharray="10 8" strokeOpacity="0.58" />
              </g>
            ))}
            <polygon points="0,-152 146,96 -146,96" fill={p.bg_primary} fillOpacity="0.88" stroke={p.highlight} strokeWidth="6.5" strokeLinejoin="round" />
            <polygon points="0,-116 106,74 -106,74" fill={p.highlight} fillOpacity="0.12" />
            <line x1="0" y1="-72" x2="0" y2="24" stroke={p.highlight} strokeWidth="13" strokeLinecap="round" />
            <circle cx="0" cy="58" r="9" fill={p.highlight} />
            {[
              [-225, -135],
              [218, -142],
              [242, 92],
              [-255, 108],
            ].map(([bx, by], idx) => (
              <g key={idx}>
                <circle cx={bx} cy={by} r="10" fill={p.highlight} />
                <circle cx={bx} cy={by} r="24" fill="none" stroke={p.accent} strokeWidth="2" strokeOpacity="0.62" />
                <line x1={bx > 0 ? bx + 26 : bx - 26} y1={by} x2={bx > 0 ? bx + 110 : bx - 110} y2={by} stroke={p.accent} strokeWidth="1.8" strokeOpacity="0.52" />
              </g>
            ))}
          </>
        );

      case "apricot-altar":
        return (
          <>
            <path
              d="M -1180 210 L -1180 140 L -780 140 L -710 95 L -640 140 L 640 140 L 715 92 L 790 140 L 1180 140 L 1180 720 L -1180 720 Z"
              fill={p.ink}
              fillOpacity="0.16"
            />
            <circle cx="0" cy="-58" r="248" fill={p.highlight} fillOpacity="0.22" />
            <circle cx="0" cy="-58" r="188" fill={p.accent} fillOpacity="0.26" />
            <path d="M 0 -248 L 22 -214 C 76 -160 148 -130 222 -118 L 182 -94 L -182 -94 L -222 -118 C -148 -130 -76 -160 -22 -214 Z" fill={p.ink} />
            <circle cx="0" cy="-258" r="12" fill={p.highlight} />
            <rect x="-172" y="-94" width="344" height="34" fill={p.highlight} fillOpacity="0.86" />
            <rect x="-48" y="-88" width="96" height="24" rx="3" fill={p.accent} />
            <path d="M -178 -60 L 178 -60 C 234 -46 278 -30 318 -16 L 274 8 L -274 8 L -318 -16 C -278 -30 -234 -46 -178 -60 Z" fill={p.accent} />
            <rect x="-32" y="34" width="64" height="128" rx="6" fill={p.highlight} fillOpacity="0.32" stroke={p.highlight} strokeWidth="2.5" />
            {[-168, -68, 68, 168].map((x) => (
              <g key={x}>
                <rect x={x - 12} y="8" width="24" height="156" fill={p.accent} />
                <rect x={x - 16} y="156" width="32" height="10" fill={p.highlight} />
              </g>
            ))}
            <rect x="-265" y="164" width="530" height="24" rx="4" fill={p.ink} fillOpacity="0.88" />
            <rect x="-330" y="188" width="660" height="28" rx="4" fill={p.ink} fillOpacity="0.72" />
            <rect x="-1180" y="216" width="2360" height="500" fill={p.bg_primary} fillOpacity="0.54" />
            <PineSilhouette cx={-760} baseY={224} scale={1.45} fill={p.ink} opacity={0.56} />
            <PineSilhouette cx={770} baseY={224} scale={1.38} fill={p.ink} opacity={0.52} />
            <path d="M -980 120 Q -740 10 -530 62 T -230 -18" fill="none" stroke={p.ink} strokeWidth="10" strokeLinecap="round" strokeOpacity="0.82" />
            <path d="M 980 85 Q 760 -20 550 38 T 275 -32" fill="none" stroke={p.ink} strokeWidth="8" strokeLinecap="round" strokeOpacity="0.76" />
            {[
              [-790, 58], [-680, 32], [-560, 56], [-445, 22], [-330, 8], [-245, -18],
              [760, 28], [640, 12], [520, 34], [395, -4], [295, -28],
            ].map(([bx, by], idx) => (
              <g key={idx}>
                <circle cx={bx} cy={by} r="14" fill={p.highlight} fillOpacity="0.92" />
                <circle cx={bx + 8} cy={by - 7} r="9" fill={p.accent} fillOpacity="0.88" />
              </g>
            ))}
            <StudentSilhouette cx={-430} baseY={232} scale={0.92} fill={p.ink} opacity={0.72} />
            <StudentSilhouette cx={445} baseY={234} scale={0.88} fill={p.ink} opacity={0.68} />
          </>
        );

      case "campus-gate":
        return (
          <>
            <circle cx="0" cy="-70" r="245" fill={p.highlight} fillOpacity="0.25" />
            <rect x="-1180" y="185" width="2360" height="535" fill={p.bg_primary} fillOpacity="0.62" />
            <polygon points="-105,185 105,185 480,420 -480,420" fill={p.highlight} fillOpacity="0.2" />
            <line x1="0" y1="185" x2="0" y2="420" stroke={p.highlight} strokeWidth="2" strokeDasharray="18 14" strokeOpacity="0.45" />
            <path d="M -215 -140 Q 0 -192 215 -140 L 252 -102 L -252 -102 Z" fill={p.accent} />
            <path d="M -420 -66 Q -310 -104 -188 -66 L -175 -38 L -445 -38 Z" fill={p.ink} fillOpacity="0.92" />
            <path d="M 188 -66 Q 310 -104 420 -66 L 445 -38 L 175 -38 Z" fill={p.ink} fillOpacity="0.92" />
            <rect x="-204" y="-102" width="408" height="48" fill={p.highlight} fillOpacity="0.92" />
            <rect x="-118" y="-92" width="236" height="28" rx="4" fill={p.accent} />
            {[-360, -162, 162, 360].map((x) => (
              <g key={x}>
                <rect x={x - 18} y="-54" width="36" height="240" fill={p.ink} fillOpacity="0.92" />
                <rect x={x - 24} y="176" width="48" height="14" fill={p.highlight} />
              </g>
            ))}
            <path d="M -110 186 L -110 22 A 110 110 0 0 1 110 22 L 110 186 Z" fill={p.highlight} fillOpacity="0.18" stroke={p.highlight} strokeWidth="3.5" />
            <rect x="-1180" y="135" width="700" height="52" fill={p.ink} fillOpacity="0.48" />
            <rect x="380" y="135" width="700" height="52" fill={p.ink} fillOpacity="0.48" />
            <PineSilhouette cx={-620} baseY={186} scale={1.35} fill={p.ink} opacity={0.72} />
            <PineSilhouette cx={-790} baseY={188} scale={1.15} fill={p.ink} opacity={0.54} />
            <PineSilhouette cx={610} baseY={186} scale={1.38} fill={p.ink} opacity={0.72} />
            <PineSilhouette cx={785} baseY={188} scale={1.12} fill={p.ink} opacity={0.54} />
            <StudentSilhouette cx={-180} baseY={278} scale={1.12} fill={p.ink} opacity={0.84} />
            <StudentSilhouette cx={165} baseY={286} scale={1.05} fill={p.ink} opacity={0.8} />
            <StudentSilhouette cx={238} baseY={270} scale={0.92} fill={p.accent} opacity={0.78} />
            {[
              [-360, -175], [-295, -210], [315, -195], [385, -162],
            ].map(([bx, by], idx) => (
              <path key={idx} d={`M ${bx - 18} ${by + 5} Q ${bx - 6} ${by - 9} ${bx} ${by} Q ${bx + 7} ${by - 10} ${bx + 20} ${by + 4}`} fill="none" stroke={p.highlight} strokeWidth="2.8" strokeLinecap="round" />
            ))}
          </>
        );

      case "torch-beacon":
        return (
          <>
            <path d="M -1180 285 L -820 45 L -590 160 L -360 15 L -160 155 L 155 148 L 395 22 L 640 152 L 860 55 L 1180 185 L 1180 720 L -1180 720 Z" fill={p.ink} fillOpacity="0.28" />
            <path d="M -1180 325 L -740 145 L -460 225 L -215 110 L 0 205 L 220 115 L 510 218 L 780 132 L 1180 265 L 1180 720 L -1180 720 Z" fill={p.bg_primary} fillOpacity="0.82" />
            {Array.from({ length: 17 }, (_, idx) => {
              const deg = -88 + idx * 11;
              const rad = ((deg - 90) * Math.PI) / 180;
              const rLen = Math.abs(deg) % 22 === 0 ? 520 : 360;
              return (
                <line
                  key={idx}
                  x1="0"
                  y1="-95"
                  x2={Math.cos(rad) * rLen}
                  y2={-95 + Math.sin(rad) * rLen}
                  stroke={p.highlight}
                  strokeWidth={rLen > 400 ? 4.5 : 2.2}
                  strokeOpacity="0.26"
                />
              );
            })}
            <circle cx="0" cy="-120" r="195" fill={p.accent} fillOpacity="0.22" />
            <circle cx="0" cy="-120" r="128" fill={p.highlight} fillOpacity="0.24" />
            <g className={animate ? "svg-float" : undefined}>
              <path d="M 0 -295 C 102 -205 130 -105 72 -18 C 44 18 16 32 0 36 C -16 32 -44 18 -72 -18 C -130 -105 -102 -205 0 -295 Z" fill={p.accent} />
              <path d="M -42 -210 C -84 -155 -88 -82 -44 -20 L 0 18 L 44 -20 C 88 -82 84 -155 42 -210 C 32 -152 14 -128 0 -232 C -14 -128 -32 -152 -42 -210 Z" fill={p.highlight} />
              <path d="M 0 -158 C 28 -112 34 -58 14 -16 L 0 8 L -14 -16 C -34 -58 -28 -112 0 -158 Z" fill={p.ink} fillOpacity="0.9" />
            </g>
            <rect x="-98" y="16" width="196" height="16" rx="4" fill={p.highlight} />
            <polygon points="-86,32 86,32 58,82 -58,82" fill={p.ink} />
            <polygon points="-38,82 38,82 24,290 -24,290" fill={p.ink} fillOpacity="0.94" />
            <line x1="0" y1="82" x2="0" y2="270" stroke={p.accent} strokeWidth="4" strokeOpacity="0.65" />
            {[
              [-680, 175], [-520, 198], [-370, 158], [360, 165], [535, 196], [710, 168],
            ].map(([tx, ty], idx) => (
              <g key={idx}>
                <circle cx={tx} cy={ty - 24} r="18" fill={p.highlight} fillOpacity="0.28" />
                <circle cx={tx} cy={ty - 24} r="5.5" fill={p.highlight} />
                <StudentSilhouette cx={tx} baseY={ty + 48} scale={0.72} fill={p.ink} opacity={0.76} />
              </g>
            ))}
          </>
        );

      case "scroll-archive":
        return (
          <>
            <circle cx="-540" cy="-120" r="185" fill={p.highlight} fillOpacity="0.14" stroke={p.highlight} strokeWidth="3" strokeOpacity="0.38" />
            <path d="M -620 45 Q -570 -85 -505 -255" fill="none" stroke={p.ink} strokeWidth="6" strokeOpacity="0.32" />
            <path d="M -555 55 Q -515 -65 -445 -225" fill="none" stroke={p.ink} strokeWidth="4.5" strokeOpacity="0.24" />
            <circle cx="620" cy="-65" r="165" fill={p.highlight} fillOpacity="0.24" />
            <path d="M 555 190 L 685 190 L 645 148 L 595 148 Z" fill={p.ink} fillOpacity="0.84" />
            <rect x="614" y="10" width="12" height="140" fill={p.highlight} />
            <path d="M 548 16 L 692 16 L 664 -74 L 576 -74 Z" fill={p.accent} fillOpacity="0.88" stroke={p.highlight} strokeWidth="3" />
            <rect x="-1180" y="185" width="2360" height="535" fill={p.bg_primary} fillOpacity="0.72" />
            <line x1="-1180" y1="185" x2="1080" y2="185" stroke={p.highlight} strokeWidth="2.5" strokeOpacity="0.45" />
            {[0, 1, 2].map((bi) => (
              <rect
                key={bi}
                x="-780"
                y={148 - bi * 26}
                width="175"
                height="22"
                rx="3"
                fill={bi === 1 ? p.accent : p.ink}
                fillOpacity="0.82"
                stroke={p.highlight}
                strokeWidth="1.5"
              />
            ))}
            <rect x="-330" y="-168" width="660" height="332" rx="8" fill={p.ink} fillOpacity="0.94" stroke={p.highlight} strokeWidth="4.5" />
            <rect x="-302" y="-144" width="604" height="284" fill="none" stroke={p.accent} strokeWidth="2" strokeOpacity="0.62" />
            {[-350, 322].map((rx) => (
              <g key={rx}>
                <rect x={rx} y="-198" width="28" height="392" rx="11" fill={p.accent} stroke={p.highlight} strokeWidth="2.5" />
                <circle cx={rx + 14} cy="-198" r="15" fill={p.highlight} />
                <circle cx={rx + 14} cy="194" r="15" fill={p.highlight} />
              </g>
            ))}
            {Array.from({ length: 12 }, (_, idx) => {
              const colX = -250 + idx * 44;
              return (
                <g key={colX}>
                  <line x1={colX} y1="-126" x2={colX} y2="124" stroke={p.accent} strokeWidth="1.2" strokeOpacity="0.34" />
                  {[-104, -76, -48, -20, 8, 36, 64, 92].map((ry) => (
                    <rect key={ry} x={colX - 15} y={ry} width="8" height={(colX + ry) % 3 !== 0 ? 17 : 10} rx="2" fill={p.bg_primary} fillOpacity="0.68" />
                  ))}
                </g>
              );
            })}
            <rect x="-272" y="54" width="48" height="48" rx="4" fill={p.accent} />
          </>
        );

      case "bronze-chimes":
        return (
          <>
            <rect x="-1180" y="210" width="2360" height="510" fill={p.bg_primary} fillOpacity="0.62" />
            <line x1="-1180" y1="210" x2="1080" y2="210" stroke={p.highlight} strokeWidth="2.2" strokeOpacity="0.42" />
            {[-790, 750].map((colx) => (
              <rect key={colx} x={colx} y="-380" width="42" height="590" fill={p.accent} fillOpacity="0.32" />
            ))}
            {[140, 240, 350, 470].map((r) => (
              <circle key={r} className={animate ? "svg-pulse" : undefined} cx="0" cy="8" r={r} fill="none" stroke={p.highlight} strokeWidth="2" strokeOpacity={r < 300 ? 0.34 : 0.16} strokeDasharray="12 10" />
            ))}
            <path d="M -385 -186 Q -350 -220 -318 -182 L 318 -182 Q 350 -220 385 -186 L 355 -158 L -355 -158 Z" fill={p.accent} />
            <rect x="-320" y="-22" width="640" height="20" rx="6" fill={p.accent} />
            <rect x="-305" y="-175" width="26" height="385" fill={p.ink} fillOpacity="0.9" />
            <rect x="279" y="-175" width="26" height="385" fill={p.ink} fillOpacity="0.9" />
            <rect x="-375" y="196" width="750" height="24" rx="6" fill={p.ink} />
            {[-360, 360].map((tx) => (
              <g key={tx}>
                <line x1={tx} y1="-158" x2={tx} y2="-48" stroke={p.highlight} strokeWidth="3.5" />
                <ellipse cx={tx} cy="-44" rx="12" ry="18" fill={p.accent} stroke={p.highlight} strokeWidth="2" />
              </g>
            ))}
            {Array.from({ length: 9 }, (_, idx) => {
              const bx = -224 + idx * 56;
              const bh = 86 + (4 - Math.abs(idx - 4)) * 9;
              return (
                <g key={bx}>
                  <line x1={bx} y1="-158" x2={bx} y2="-135" stroke={p.highlight} strokeWidth="3" />
                  <polygon points={`${bx - 16},-135 ${bx + 16},-135 ${bx + 22},${-135 + bh} ${bx - 22},${-135 + bh}`} fill={p.highlight} stroke={p.ink} strokeWidth="2.4" />
                </g>
              );
            })}
            {[-208, -104, 0, 104, 208].map((bx, idx) => {
              const bh = 134 + (2 - Math.abs(idx - 2)) * 14;
              return (
                <g key={bx}>
                  <line x1={bx} y1="-2" x2={bx} y2="20" stroke={p.highlight} strokeWidth="4" />
                  <polygon points={`${bx - 26},20 ${bx + 26},20 ${bx + 38},${20 + bh} ${bx - 38},${20 + bh}`} fill={p.accent} fillOpacity="0.9" stroke={p.highlight} strokeWidth="3" />
                  <line x1={bx - 22} y1={20 + bh * 0.56} x2={bx + 22} y2={20 + bh * 0.56} stroke={p.highlight} strokeWidth="3" />
                </g>
              );
            })}
          </>
        );

      case "taishan-sunrise":
        return (
          <>
            <circle cx="140" cy="-150" r="175" fill={p.highlight} fillOpacity="0.22" />
            <circle cx="140" cy="-150" r="126" fill={p.accent} fillOpacity="0.9" />
            <path d="M -1180 185 L -840 -10 L -610 85 L -375 -75 L -165 48 L 65 -112 L 285 30 L 540 -78 L 795 36 L 1180 -35 L 1180 720 L -1180 720 Z" fill={p.ink} fillOpacity="0.24" />
            <path d="M -1180 260 L -690 60 L -360 155 L -140 -35 L -10 -205 L 155 -20 L 425 130 L 745 20 L 1180 195 L 1180 720 L -1180 720 Z" fill={p.ink} fillOpacity="0.72" />
            <path d="M -10 -205 L 55 -68 L -62 -22 Z" fill={p.highlight} fillOpacity="0.54" />
            <path d="M -42 -192 Q -10 -216 22 -192 L 16 -184 L -36 -184 Z" fill={p.accent} />
            <rect x="-30" y="-184" width="40" height="16" fill={p.ink} />
            <path d="M -1180 128 Q -780 62 -460 118 T 140 104 T 740 126 T 1180 102 L 1180 720 L -1180 720 Z" fill={p.bg_primary} fillOpacity="0.76" />
            <path d="M -1180 165 Q -720 112 -360 154 T 340 144 T 1180 158" fill="none" stroke={p.highlight} strokeWidth="4.2" strokeOpacity="0.68" />
            <path d="M -1180 225 Q -620 175 -220 218 T 520 205 T 1180 220 L 1180 720 L -1180 720 Z" fill={p.ink} fillOpacity="0.16" />
            <polygon points="-1180,340 -680,175 -560,340" fill={p.ink} fillOpacity="0.86" />
            <PineSilhouette cx={-710} baseY={190} scale={1.5} fill={p.ink} opacity={0.9} />
            {[
              [-295, -165], [-220, -205], [-355, -120], [-150, -172],
            ].map(([cx0, cy0], idx) => (
              <path key={idx} d={`M ${cx0 - 24} ${cy0 + 7} Q ${cx0 - 9} ${cy0 - 11} ${cx0} ${cy0} Q ${cx0 + 10} ${cy0 - 13} ${cx0 + 26} ${cy0 + 5}`} fill="none" stroke={p.ink} strokeWidth="3.2" strokeLinecap="round" />
            ))}
          </>
        );

      case "bamboo-slips":
        return (
          <>
            {[-1, 1].map((side) => {
              const bx0 = side * 660;
              return (
                <g key={side}>
                  <path d={`M ${bx0} 360 Q ${bx0 - side * 55} 20 ${bx0 - side * 125} -340`} fill="none" stroke={p.ink} strokeWidth="10" strokeOpacity="0.46" />
                  <path d={`M ${bx0 + side * 115} 360 Q ${bx0 + side * 75} 40 ${bx0 + side * 30} -310`} fill="none" stroke={p.ink} strokeWidth="7" strokeOpacity="0.32" />
                  {[-210, -95, 25, 135].map((ly) => {
                    const lx = bx0 - side * (55 - ly * 0.18);
                    return (
                      <g key={ly}>
                        <ellipse cx={lx - side * 42} cy={ly} rx="48" ry="11" transform={`rotate(${-22 * side} ${lx - side * 42} ${ly})`} fill={p.ink} fillOpacity="0.42" />
                        <ellipse cx={lx + side * 36} cy={ly - 18} rx="42" ry="9" transform={`rotate(${26 * side} ${lx + side * 36} ${ly - 18})`} fill={p.accent} fillOpacity="0.28" />
                      </g>
                    );
                  })}
                </g>
              );
            })}
            <circle cx="0" cy="-12" r="265" fill={p.highlight} fillOpacity="0.18" />
            {Array.from({ length: 13 }, (_, idx) => {
              const i = idx - 6;
              const bx = i * 44;
              const cy0 = i * i * 1.25;
              return (
                <g key={i}>
                  <rect x={bx - 16} y={-185 + cy0} width="32" height="352" rx="5" fill={p.highlight} fillOpacity="0.86" stroke={p.ink} strokeWidth="2.2" />
                  {[0, 1, 2, 3, 4].map((r) => (
                    <line key={r} x1={bx} y1={-142 + cy0 + r * 54} x2={bx} y2={-118 + cy0 + r * 54} stroke={p.ink} strokeWidth="3.6" strokeOpacity="0.68" strokeLinecap="round" />
                  ))}
                </g>
              );
            })}
            <path d="M -305 -102 Q 0 -140 305 -102" fill="none" stroke={p.accent} strokeWidth="8.5" strokeLinecap="round" />
            <path d="M -305 96 Q 0 58 305 96" fill="none" stroke={p.accent} strokeWidth="8.5" strokeLinecap="round" />
          </>
        );

      case "guochao-pavilion":
        return (
          <>
            <path d="M -1180 225 L -880 225 L -880 85 L -720 85 L -720 225 L 710 225 L 710 72 L 875 72 L 875 225 L 1180 225 L 1180 720 L -1180 720 Z" fill={p.ink} fillOpacity="0.18" />
            <ellipse cx="0" cy="-24" rx="410" ry="145" transform="rotate(-14)" fill="none" stroke={p.highlight} strokeWidth="3.2" strokeOpacity="0.7" />
            <ellipse cx="0" cy="-24" rx="368" ry="126" transform="rotate(16)" fill="none" stroke={p.accent} strokeWidth="2.6" strokeDasharray="16 9" strokeOpacity="0.74" />
            {[
              [-340, -108], [330, -86], [255, 118], [-270, 96], [0, -245],
            ].map(([ox, oy], idx) => (
              <g key={idx}>
                <circle cx={ox} cy={oy} r="11" fill={p.highlight} />
                <circle cx={ox} cy={oy} r="24" fill="none" stroke={p.highlight} strokeWidth="2" strokeOpacity="0.52" />
              </g>
            ))}
            <path d="M 0 -248 L 134 -146 L -134 -146 Z" fill={p.accent} />
            <rect x="-86" y="-146" width="172" height="66" fill={p.ink} fillOpacity="0.9" />
            <path d="M -188 -76 Q 0 -116 188 -76 L 162 -48 L -162 -48 Z" fill={p.highlight} />
            <rect x="-124" y="-48" width="248" height="96" fill={p.ink} fillOpacity="0.9" />
            <path d="M -242 48 Q 0 12 242 48 L 214 78 L -214 78 Z" fill={p.accent} />
            <rect x="-166" y="78" width="332" height="106" fill={p.ink} fillOpacity="0.88" />
            <rect x="-46" y="108" width="92" height="76" rx="44" fill={p.highlight} fillOpacity="0.88" />
            <path d="M -1180 218 Q -720 156 -360 202 T 360 194 T 1180 214 L 1180 720 L -1180 720 Z" fill={p.bg_primary} fillOpacity="0.72" />
            <PineSilhouette cx={-510} baseY={224} scale={1.25} fill={p.ink} opacity={0.56} />
            <PineSilhouette cx={525} baseY={224} scale={1.22} fill={p.ink} opacity={0.56} />
          </>
        );

      case "luding-bridge":
        return (
          <>
            <polygon points="-1180,-360 -420,-245 -320,-185 -268,420 -1180,420" fill={p.ink} fillOpacity="0.9" />
            <polygon points="1080,-360 420,-245 320,-185 268,420 1180,420" fill={p.ink} fillOpacity="0.9" />
            <polygon points="-420,-245 -320,-185 -268,420 -485,420" fill={p.bg_primary} fillOpacity="0.52" />
            <polygon points="420,-245 320,-185 268,420 485,420" fill={p.bg_primary} fillOpacity="0.52" />
            <rect x="-415" y="-235" width="115" height="62" fill={p.bg_primary} stroke={p.ink} strokeWidth="3" />
            <path d="M -445 -235 Q -358 -278 -270 -235 L -290 -215 L -425 -215 Z" fill={p.accent} />
            <rect x="300" y="-235" width="115" height="62" fill={p.bg_primary} stroke={p.ink} strokeWidth="3" />
            <path d="M 270 -235 Q 358 -278 445 -235 L 425 -215 L 290 -215 Z" fill={p.accent} />
            <circle className={animate ? "svg-pulse" : undefined} cx="0" cy="-35" r="108" fill={p.accent} fillOpacity="0.34" />
            <circle cx="0" cy="-35" r="42" fill={p.highlight} fillOpacity="0.72" />
            {[-115, -78, -40, -2, 34, 68, 98].map((dy, idx) => (
              <path
                key={dy}
                d={`M -325 ${dy} Q 0 ${dy + 68 + idx * 10} 325 ${dy}`}
                fill="none"
                stroke={idx === 1 || idx === 4 ? p.highlight : p.ink}
                strokeWidth={idx < 2 ? 6.5 : 4.5}
                strokeDasharray="20 6"
              />
            ))}
            {[
              [-125, -4], [-32, 16], [68, 4],
            ].map(([sx, sy], idx) => (
              <g key={idx}>
                <circle cx={sx} cy={sy - 34} r="9" fill={p.highlight} />
                <path d={`M ${sx - 12} ${sy - 24} L ${sx + 16} ${sy - 20} L ${sx + 24} ${sy + 14} L ${sx - 4} ${sy + 10} Z`} fill={p.accent} />
              </g>
            ))}
            <rect x="-320" y="160" width="640" height="400" fill={p.bg_primary} fillOpacity="0.75" />
            {[165, 205, 245, 285].map((wy) => (
              <path key={wy} d={`M -320 ${wy} Q -215 ${wy - 32} -110 ${wy} T 110 ${wy} T 320 ${wy}`} fill="none" stroke={p.highlight} strokeWidth="5.2" strokeOpacity="0.76" />
            ))}
          </>
        );

      case "snowy-ridge":
        return (
          <>
            <circle cx="-180" cy="-185" r="115" fill={p.highlight} fillOpacity="0.3" />
            <polygon points="-1180,320 -780,-95 -460,185 -195,-160 85,220 435,-125 760,165 1180,-45 1180,720 -1180,720" fill={p.ink} fillOpacity="0.38" />
            <polygon points="-1180,380 -560,260 -195,-145 120,260 -1180,720" fill={p.ink} fillOpacity="0.7" />
            <polygon points="-240,340 95,-235 580,340 1180,340 1180,720 -1180,720" fill={p.ink} fillOpacity="0.94" />
            <polygon points="95,-235 195,340 580,340" fill={p.bg_primary} fillOpacity="0.76" />
            <polygon points="-195,-145 -110,260 120,260" fill={p.bg_primary} fillOpacity="0.6" />
            <line x1="95" y1="-235" x2="95" y2="-332" stroke={p.highlight} strokeWidth="5.5" />
            <path d="M 95 -328 Q 168 -350 232 -310 Q 178 -282 95 -268 Z" fill={p.accent} />
            {[
              [-145, 215], [-85, 118], [-25, 18], [32, -82],
            ].map(([mx, my], idx) => (
              <g key={idx}>
                <circle cx={mx} cy={my - 22} r="7" fill={p.accent} />
                <path d={`M ${mx - 7} ${my - 14} L ${mx + 9} ${my - 10} L ${mx + 12} ${my + 14} L ${mx - 6} ${my + 14} Z`} fill={p.bg_primary} />
              </g>
            ))}
            {[-130, -45, 45, 130].map((wy) => (
              <path key={wy} d={`M -980 ${wy} Q -340 ${wy - 42} 280 ${wy + 14} T 980 ${wy - 28}`} fill="none" stroke={p.ink} strokeWidth="3.2" strokeOpacity="0.34" strokeDasharray="52 22" />
            ))}
          </>
        );

      case "red-banner": {
        const starPts = Array.from({ length: 10 }, (_, k) => {
          const ang = ((k * 36 - 90) * Math.PI) / 180;
          const rad = k % 2 === 0 ? 48 : 19;
          return `${(58 + Math.cos(ang) * rad).toFixed(1)},${(-152 + Math.sin(ang) * rad).toFixed(1)}`;
        }).join(" ");
        return (
          <>
            {Array.from({ length: 17 }, (_, idx) => {
              const deg = -162 + idx * 9;
              const rad = (deg * Math.PI) / 180;
              return (
                <line
                  key={idx}
                  x1="-180"
                  y1="185"
                  x2={-180 + Math.cos(rad) * 920}
                  y2={185 + Math.sin(rad) * 920}
                  stroke={p.highlight}
                  strokeWidth={deg % 18 === 0 ? 5.5 : 2.5}
                  strokeOpacity="0.24"
                />
              );
            })}
            <line x1="-265" y1="265" x2="-92" y2="-268" stroke={p.highlight} strokeWidth="11" strokeLinecap="round" />
            <circle cx="-89" cy="-278" r="15" fill={p.highlight} />
            <path d="M -94 -258 C 45 -306 205 -196 395 -246 L 336 -22 C 165 32 18 -72 -142 -22 Z" fill={p.accent} stroke={p.highlight} strokeWidth="3.4" />
            <path d="M -115 -142 C 35 -182 185 -90 364 -136" fill="none" stroke={p.highlight} strokeWidth="5.5" strokeOpacity="0.65" />
            <polygon points={starPts} fill={p.highlight} />
            <path d="M -1180 285 L -740 120 L -460 205 L -210 108 L 55 190 L 310 92 L 620 175 L 880 112 L 1180 215 L 1180 720 L -1180 720 Z" fill={p.ink} fillOpacity="0.84" />
            {[
              [-460, 212], [-395, 220], [315, 198], [385, 206], [450, 215],
            ].map(([px, py], idx) => (
              <StudentSilhouette key={idx} cx={px} baseY={py + 24} scale={0.78} fill={p.bg_primary} opacity={0.85} />
            ))}
          </>
        );
      }

      case "starry-lantern":
      default: {
        const stars: Array<[number, number]> = [
          [-620, -185], [-410, -235], [-220, -165], [-20, -225], [185, -180], [415, -240], [630, -165],
        ];
        const lanterns: Array<[number, number, number]> = [
          [-540, 45, 0.56], [-335, -35, 0.72], [-165, 22, 0.84],
          [0, -68, 1.18],
          [185, 12, 0.88], [370, -45, 0.7], [565, 32, 0.58],
        ];
        return (
          <>
            <polyline points={stars.map(([x, y]) => `${x},${y}`).join(" ")} fill="none" stroke={p.highlight} strokeWidth="2" strokeDasharray="10 9" strokeOpacity="0.52" />
            {stars.map(([sx, sy], idx) => (
              <g key={idx}>
                <circle cx={sx} cy={sy} r="6.5" fill={p.highlight} />
                <circle cx={sx} cy={sy} r="14" fill={p.highlight} fillOpacity="0.22" />
              </g>
            ))}
            {lanterns.map(([lx, ly, ls], idx) => (
              <g key={idx} className={animate ? "svg-float" : undefined} transform={`translate(${lx},${ly}) scale(${ls})`}>
                <circle cx="0" cy="0" r="102" fill={p.highlight} fillOpacity="0.2" />
                <line x1="0" y1="-112" x2="0" y2="-68" stroke={p.highlight} strokeWidth="3" />
                <rect x="-28" y="-72" width="56" height="14" rx="4" fill={p.ink} />
                <ellipse cx="0" cy="0" rx="58" ry="66" fill={p.accent} stroke={p.highlight} strokeWidth="3" />
                <ellipse cx="0" cy="0" rx="28" ry="64" fill="none" stroke={p.highlight} strokeWidth="2" strokeOpacity="0.72" />
                <rect x="-24" y="58" width="48" height="14" rx="4" fill={p.ink} />
                <line x1="0" y1="72" x2="0" y2="114" stroke={p.highlight} strokeWidth="4" />
              </g>
            ))}
            <path d="M -1180 235 L -1180 165 L -820 165 L -765 112 L -710 165 L -510 165 L -510 132 L -310 132 L -310 165 L -115 165 L -115 120 L 115 120 L 115 165 L 320 165 L 320 130 L 520 130 L 520 165 L 725 165 L 778 108 L 832 165 L 1180 165 L 1180 235 Z" fill={p.ink} fillOpacity="0.78" />
            <rect x="-1180" y="235" width="2360" height="485" fill={`url(#waterReflect-${uid})`} />
            {[260, 292, 330].map((ry) => (
              <line key={ry} x1="-420" y1={ry} x2="420" y2={ry} stroke={p.highlight} strokeWidth="2" strokeOpacity="0.32" strokeDasharray="48 26" />
            ))}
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
          <stop offset="55%" stopColor={p.bg_secondary} />
          <stop offset="100%" stopColor={p.bg_primary} />
        </linearGradient>
        <radialGradient id={`focalGlow-${uid}`} cx={`${(cx / w) * 100}%`} cy={`${(cy / h) * 100}%`} r="58%">
          <stop offset="0%" stopColor={p.highlight} stopOpacity={isLight ? 0.3 : 0.34} />
          <stop offset="48%" stopColor={p.accent} stopOpacity={isLight ? 0.12 : 0.16} />
          <stop offset="100%" stopColor={p.bg_primary} stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`accentGrad-${uid}`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor={p.highlight} />
          <stop offset="100%" stopColor={p.accent} />
        </linearGradient>
        <linearGradient id={`waterReflect-${uid}`} x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor={p.highlight} stopOpacity="0.26" />
          <stop offset="45%" stopColor={p.accent} stopOpacity="0.14" />
          <stop offset="100%" stopColor={p.bg_primary} stopOpacity="0.82" />
        </linearGradient>
        <radialGradient id={`vignette-${uid}`} cx="50%" cy="48%" r="72%">
          <stop offset="58%" stopColor={p.bg_primary} stopOpacity="0" />
          <stop offset="100%" stopColor={p.bg_primary} stopOpacity={isLight ? 0.22 : 0.5} />
        </radialGradient>
        <pattern id={`woodHatch-${uid}`} width="28" height="28" patternUnits="userSpaceOnUse" patternTransform="rotate(-26)">
          <line x1="0" y1="0" x2="0" y2="28" stroke={p.ink} strokeWidth="1.3" strokeOpacity="0.09" />
          <line x1="9" y1="0" x2="9" y2="28" stroke={p.accent} strokeWidth="0.9" strokeOpacity="0.08" />
        </pattern>
        <pattern id={`guochaoLattice-${uid}`} width="72" height="72" patternUnits="userSpaceOnUse">
          <path d="M 36 0 L 72 36 L 36 72 L 0 36 Z" fill="none" stroke={p.highlight} strokeWidth="0.8" strokeOpacity="0.07" />
        </pattern>
        <pattern id={`cyberGrid-${uid}`} width="60" height="60" patternUnits="userSpaceOnUse">
          <path d="M 60 0 L 0 0 0 60" fill="none" stroke={p.accent} strokeWidth="1" strokeOpacity="0.13" />
          <circle cx="0" cy="0" r="1.6" fill={p.accent} fillOpacity="0.22" />
        </pattern>
        <pattern id={`paperGrain-${uid}`} width="64" height="64" patternUnits="userSpaceOnUse">
          <circle cx="10" cy="14" r="1.1" fill={p.ink} fillOpacity="0.055" />
          <circle cx="34" cy="30" r="1.2" fill={p.highlight} fillOpacity="0.08" />
          <line x1="4" y1="42" x2="28" y2="43" stroke={p.ink} strokeWidth="0.7" strokeOpacity="0.045" />
        </pattern>
      </defs>

      <rect width={w} height={h} fill={`url(#bgGrad-${uid})`} />
      <rect width={w} height={h} fill={`url(#focalGlow-${uid})`} />

      {style === "woodblock" && (
        <>
          <rect width={w} height={h} fill={`url(#woodHatch-${uid})`} />
          {Array.from({ length: 36 }, (_, idx) => {
            const rad = ((idx * 10) * Math.PI) / 180;
            return (
              <line
                key={idx}
                x1={cx}
                y1={cy}
                x2={cx + Math.cos(rad) * Math.max(w, h) * 0.92}
                y2={cy + Math.sin(rad) * Math.max(w, h) * 0.92}
                stroke={p.highlight}
                strokeWidth={idx % 3 === 0 ? 2.4 : 1.2}
                strokeOpacity={idx % 3 === 0 ? 0.13 : 0.06}
              />
            );
          })}
          <path
            d={`M 0 ${h * 0.76} L ${w * 0.12} ${h * 0.58} L ${w * 0.24} ${h * 0.68} L ${w * 0.38} ${h * 0.52} L ${w * 0.54} ${h * 0.64} L ${w * 0.72} ${h * 0.5} L ${w * 0.88} ${h * 0.62} L ${w} ${h * 0.56} L ${w} ${h} L 0 ${h} Z`}
            fill={p.bg_primary}
            fillOpacity="0.52"
          />
        </>
      )}

      {style === "guochao" && (
        <>
          <rect width={w} height={h} fill={`url(#guochaoLattice-${uid})`} />
          {[0.3, 0.42, 0.55].map((ratio, idx) => (
            <circle
              key={idx}
              cx={cx}
              cy={cy}
              r={Math.min(w, h) * ratio}
              fill="none"
              stroke={p.highlight}
              strokeWidth="1.8"
              strokeDasharray={idx === 1 ? "14 8" : undefined}
              strokeOpacity={0.24 - idx * 0.07}
            />
          ))}
          <path
            d={`M 0 ${h * 0.68} Q ${w * 0.16} ${h * 0.54} ${w * 0.33} ${h * 0.64} T ${w * 0.68} ${h * 0.58} T ${w} ${h * 0.65} L ${w} ${h} L 0 ${h} Z`}
            fill={p.ink}
            fillOpacity="0.11"
          />
          <path
            d={`M 0 ${h * 0.74} Q ${w * 0.18} ${h * 0.68} ${w * 0.36} ${h * 0.72} T ${w * 0.72} ${h * 0.71} T ${w} ${h * 0.73} L ${w} ${h} L 0 ${h} Z`}
            fill={p.bg_primary}
            fillOpacity="0.52"
          />
        </>
      )}

      {style === "cyber-guard" && (
        <>
          <rect width={w} height={h} fill={`url(#cyberGrid-${uid})`} />
          <polygon
            points={`0,${h * 0.73} ${w * 0.06},${h * 0.73} ${w * 0.06},${h * 0.63} ${w * 0.11},${h * 0.63} ${w * 0.11},${h * 0.7} ${w * 0.17},${h * 0.7} ${w * 0.17},${h * 0.58} ${w * 0.23},${h * 0.58} ${w * 0.23},${h * 0.72} ${w * 0.34},${h * 0.72} ${w * 0.34},${h * 0.65} ${w * 0.42},${h * 0.65} ${w * 0.42},${h * 0.73} ${w * 0.58},${h * 0.73} ${w * 0.58},${h * 0.64} ${w * 0.66},${h * 0.64} ${w * 0.66},${h * 0.72} ${w * 0.77},${h * 0.72} ${w * 0.77},${h * 0.57} ${w * 0.84},${h * 0.57} ${w * 0.84},${h * 0.69} ${w * 0.91},${h * 0.69} ${w * 0.91},${h * 0.61} ${w * 0.96},${h * 0.61} ${w * 0.96},${h * 0.73} ${w},${h * 0.73} ${w},${h} 0,${h}`}
            fill={p.bg_primary}
            fillOpacity="0.62"
          />
          <line x1="0" y1={h * 0.73} x2={w} y2={h * 0.73} stroke={p.accent} strokeWidth="1.6" strokeOpacity="0.45" />
          {Array.from({ length: 17 }, (_, idx) => {
            const i = idx - 8;
            return (
              <line
                key={i}
                x1={cx + i * 44}
                y1={h * 0.73}
                x2={cx + i * w * 0.13}
                y2={h}
                stroke={p.accent}
                strokeWidth="1"
                strokeOpacity="0.24"
              />
            );
          })}
          {[0.78, 0.84, 0.91].map((row) => (
            <line key={row} x1="0" y1={h * row} x2={w} y2={h * row} stroke={p.accent} strokeWidth="0.9" strokeOpacity="0.18" />
          ))}
        </>
      )}

      {style === "ink-scroll" && (
        <>
          <rect width={w} height={h} fill={`url(#paperGrain-${uid})`} />
          <path
            d={`M 0 ${h * 0.66} Q ${w * 0.14} ${h * 0.44} ${w * 0.3} ${h * 0.58} T ${w * 0.62} ${h * 0.48} T ${w} ${h * 0.58} L ${w} ${h} L 0 ${h} Z`}
            fill={p.ink}
            fillOpacity="0.07"
          />
          <path
            d={`M 0 ${h * 0.74} Q ${w * 0.22} ${h * 0.54} ${w * 0.44} ${h * 0.68} T ${w * 0.82} ${h * 0.58} L ${w} ${h * 0.66} L ${w} ${h} L 0 ${h} Z`}
            fill={p.ink}
            fillOpacity="0.12"
          />
          <path
            d={`M 0 ${h * 0.82} Q ${w * 0.28} ${h * 0.72} ${w * 0.56} ${h * 0.8} T ${w} ${h * 0.76} L ${w} ${h} L 0 ${h} Z`}
            fill={p.bg_primary}
            fillOpacity="0.58"
          />
        </>
      )}

      <g>
        {sparks.map((s, idx) => (
          <circle key={idx} cx={s.px} cy={s.py} r={s.r} fill={s.col} fillOpacity={s.op} />
        ))}
      </g>

      <g transform={`translate(${cx},${cy}) scale(${scale})`}>{renderMotif()}</g>

      <rect width={w} height={h} fill={`url(#vignette-${uid})`} />
      {style === "woodblock" && (
        <>
          <rect x="30" y="30" width={w - 60} height={h - 60} fill="none" stroke={p.ink} strokeWidth="3.2" strokeOpacity="0.34" />
          <rect x="40" y="40" width={w - 80} height={h - 80} fill="none" stroke={p.accent} strokeWidth="1.5" strokeOpacity="0.48" strokeDasharray="20 8" />
        </>
      )}
      {style === "guochao" && (
        <>
          {[
            [32, 32, 1, 1],
            [w - 32, 32, -1, 1],
            [32, h - 32, 1, -1],
            [w - 32, h - 32, -1, -1],
          ].map(([x0, y0, dx, dy], idx) => (
            <path
              key={idx}
              d={`M ${x0} ${y0 + dy * 68} L ${x0} ${y0} L ${x0 + dx * 68} ${y0} M ${x0 + dx * 14} ${y0 + dy * 45} L ${x0 + dx * 14} ${y0 + dy * 14} L ${x0 + dx * 45} ${y0 + dy * 14}`}
              fill="none"
              stroke={p.highlight}
              strokeWidth="2.2"
              strokeOpacity="0.48"
            />
          ))}
        </>
      )}
      {style === "cyber-guard" && (
        <path
          d={`M 32 86 L 32 32 L 108 32 M ${w - 108} 32 L ${w - 32} 32 L ${w - 32} 86 M 32 ${h - 86} L 32 ${h - 32} L 108 ${h - 32} M ${w - 108} ${h - 32} L ${w - 32} ${h - 32} L ${w - 32} ${h - 86}`}
          fill="none"
          stroke={p.accent}
          strokeWidth="2.4"
          strokeOpacity="0.56"
        />
      )}
      {style === "ink-scroll" && (
        <>
          <rect x="30" y="30" width={w - 60} height={h - 60} fill="none" stroke={p.accent} strokeWidth="1.5" strokeOpacity="0.38" />
          <rect x="38" y="38" width={w - 76} height={h - 76} fill="none" stroke={p.ink} strokeWidth="0.9" strokeOpacity="0.24" />
        </>
      )}
    </svg>
  );
};

export const SvgSceneRenderer = memo(SvgSceneRendererImpl);
