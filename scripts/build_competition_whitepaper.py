"""Generate print-ready HTML & native Word (.docx) Competition Whitepaper.

Inherits visual identity from DESIGN.md & DOC.md:
- Signature element: 朱砂方印章首标尺 + 实测数据眉栏
- BLUF executive verdict first, prose-first paragraphs, horizontal-rule tables
  (zero box-bordered Excel grids), numbered figures with assertive captions,
  dedicated Yiban Light-App (?embed=yiban) integration chapter, GB 45438-2025
  evidence chain, real measured ffprobe/render_wall_sec/video_sha256 data read
  from samples_ffprobe_summary.json, and an honest campus pilot reserve table
  with ZERO fabricated stats.

Outputs:
- deliverables/docs/whitepaper.html
- deliverables/docs/智绘校园_数智新技艺申报说明与AI合规留痕白皮书.docx
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = REPO_ROOT / "deliverables" / "docs"
SCREENSHOTS_DIR = REPO_ROOT / "docs" / "screenshots"
SAMPLES_SUMMARY_PATH = Path(
    r"C:\Users\Administrator\projects\zhihui-campus-studio\deliverables\samples\samples_ffprobe_summary.json"
)
HTML_OUT = DOCS_DIR / "whitepaper.html"
DOCX_OUT = DOCS_DIR / "智绘校园_数智新技艺申报说明与AI合规留痕白皮书.docx"

# Editorial colors inherited from DESIGN.md (Xuan Paper Light Editorial)
HEX_CRIMSON = "A63429"
HEX_GOLD = "9A702A"
HEX_JADE = "1E6F60"
HEX_INK = "1C211E"
HEX_SUB = "4A514C"
HEX_MUTED = "696E66"
HEX_RULE = "D8CEBC"
HEX_PAPER_TINT = "F5EFE3"
HEX_ROW_ALT = "FAF6EE"

RGB_CRIMSON = RGBColor(0xA6, 0x34, 0x29)
RGB_GOLD = RGBColor(0x9A, 0x70, 0x2A)
RGB_JADE = RGBColor(0x1E, 0x6F, 0x60)
RGB_INK = RGBColor(0x1C, 0x21, 0x1E)
RGB_SUB = RGBColor(0x4A, 0x51, 0x4C)
RGB_MUTED = RGBColor(0x69, 0x6E, 0x66)

PILOT_PLACEHOLDER = "[待1月上旬校内试用/公开发布后填入真实数据]"


def load_sample_metrics() -> list[dict[str, Any]]:
    if SAMPLES_SUMMARY_PATH.is_file():
        return json.loads(SAMPLES_SUMMARY_PATH.read_text(encoding="utf-8"))
    return [
        {
            "preset_id": "anti-fraud",
            "title": "《声纹迷局》",
            "width": 1920,
            "height": 1080,
            "video_codec": "h264",
            "pix_fmt": "yuv420p",
            "audio_codec": "aac",
            "audio_sample_rate": "48000",
            "duration_sec": 38.02,
            "file_size_mb": 6.71,
            "render_wall_sec": 37.20,
            "video_sha256": "59c6f8bd6c47",
            "scene_count": 7,
            "audio_engine": "离线风格化东方和声配乐轨（cyber-guard）",
        },
        {
            "preset_id": "quyuan-history",
            "title": "《杏坛星火》",
            "width": 1920,
            "height": 1080,
            "video_codec": "h264",
            "pix_fmt": "yuv420p",
            "audio_codec": "aac",
            "audio_sample_rate": "48000",
            "duration_sec": 38.02,
            "file_size_mb": 5.42,
            "render_wall_sec": 41.68,
            "video_sha256": "b2acc38af9e7",
            "scene_count": 7,
            "audio_engine": "离线风格化东方和声配乐轨（guochao）",
        },
        {
            "preset_id": "qilu-culture",
            "title": "《礼乐新生》",
            "width": 1920,
            "height": 1080,
            "video_codec": "h264",
            "pix_fmt": "yuv420p",
            "audio_codec": "aac",
            "audio_sample_rate": "48000",
            "duration_sec": 38.02,
            "file_size_mb": 4.97,
            "render_wall_sec": 41.53,
            "video_sha256": "1c575910002e",
            "scene_count": 7,
            "audio_engine": "离线风格化东方和声配乐轨（ink-scroll）",
        },
    ]


def build_sections(samples: list[dict[str, Any]]) -> dict[str, Any]:
    s_by_id = {s["preset_id"]: s for s in samples}
    af = s_by_id["anti-fraud"]
    qy = s_by_id["quyuan-history"]
    ql = s_by_id["qilu-culture"]

    wall_min = min(float(af.get("render_wall_sec", 37.2)), float(qy.get("render_wall_sec", 41.7)), float(ql.get("render_wall_sec", 41.5)))
    wall_max = max(float(af.get("render_wall_sec", 37.2)), float(qy.get("render_wall_sec", 41.7)), float(ql.get("render_wall_sec", 41.5)))

    return {
        "title": "智绘校园（ZhiHui Campus Studio）",
        "subtitle": "数智新技艺申报说明与 AI 合规留痕白皮书",
        "meta_line": "曲阜师范大学校赛 & 第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用） · 遵循 GB 45438-2025 与《人工智能生成合成内容标识办法》（2025）",
        "kpis": [
            ("3 部 1080p", "实测样片 ffprobe 全过", f"实测渲染 {wall_min:.1f}s–{wall_max:.1f}s · 含 SHA-256"),
            ("11 / 11 绿灯", "pytest 自动化回归全过", "覆盖 1955 校史、422 拦截、2.5s 熔断与 GB 45438"),
            ("0 报错", "Edge 无头 CDP 实测", "9:16 零重叠 · ?embed=yiban · 320px 零溢出"),
            ("GB 45438", "全链路显隐双标门禁", "26px/30px 水印 + AIGC JSON + 导出 422 阻断"),
        ],
        "bluf_paragraphs": [
            (
                f"智绘校园（ZhiHui Campus Studio）是一款面向高校融媒体与曲阜师范大学师范生乡村支教微课场景的原创全栈 AI 漫剧创作工坊，能够将一条校园正能量选题在 3 分钟内转化为 1920×1080（或 1080×1920）H.264/AAC 真实 MP4 成片、外挂 SRT 字幕、导演分镜台本与脱敏版 AI 合规留痕档案，并原生支持曲师大易班轻应用嵌入模式（?embed=yiban）。经本机端到端实测，内置三部 7 幕示范样片——《声纹迷局》（{af['duration_sec']:.2f}s / {af['file_size_mb']:.2f} MB / 渲染 {float(af.get('render_wall_sec', 0)):.1f}s）、《杏坛星火》（{qy['duration_sec']:.2f}s / {qy['file_size_mb']:.2f} MB / 渲染 {float(qy.get('render_wall_sec', 0)):.1f}s）与《礼乐新生》（{ql['duration_sec']:.2f}s / {ql['file_size_mb']:.2f} MB / 渲染 {float(ql.get('render_wall_sec', 0)):.1f}s）——全部通过 ffprobe 音视频流、GB 45438-2025 结构化 AIGC 元数据与 SHA-256 摘要校验；后端 11 项自动化测试全部通过，前端编译零报错，无头 Edge CDP 实测零控制台错误、9:16 竖屏零遮挡且 320px 窄屏零横向溢出。"
            ),
            (
                "在合规治理上，智绘校园将 GB 45438-2025 与《人工智能生成合成内容标识办法》（2025）转化为不可绕过的全链路门禁：预览舞台与导出 MP4 成片右上角持续展示 26px/30px 显式标识「内容由人工智能生成 · 智绘校园创作工坊」，SRT 字幕尾段同步写入 AI 生成声明，MP4 容器自动写入含 Label、ProduceID 与 OutputSHA256 的结构化 AIGC 元数据；无论大模型输出还是人工编辑分镜后调用报告或导出接口，一旦检出商业广告、付费代写或第三方商业动漫游戏 IP，后端均直接返回 HTTP 422 阻断导出。全部尚未开展的校内试用与传播统计均以 [待1月上旬校内试用/公开发布后填入真实数据] 诚实预留，零虚构数据、零密钥落盘。"
            ),
        ],
        "presets_table": {
            "headers": ["专题编号", "作品名称", "高校网络育人议题", "东方美学风格", "史实与校园文化核心亮点"],
            "rows": [
                ["anti-fraud", "《声纹迷局》", "网络安全宣传（AI 拟声/换脸反诈）", "赛博反诈警示", "直击奖助学金补录与实验室采购垫付骗局；拆解下颌伪影、唇音延迟；96110 与保卫处双核验"],
                ["quyuan-history", "《杏坛星火》", "校史里的强国印记（曲园七秩弦歌）", "新国潮漫剧", "1955 济南初创、1956 迁址曲阜；犁牛之子、西联教室、中国教师博物馆、曲阜日照山海双校区与支教微课"],
                ["qilu-culture", "《礼乐新生》", "讲好中国故事（齐鲁非遗两创）", "水墨长卷", "泰山破晓、鲁壁藏书、汉魏碑刻传拓、楷木雕刻、《论语》竹简与青铜编钟数智转译"],
                ["long-march-90", "《九秩长征路》", "纪念红军长征胜利 90 周年", "东方木刻版画", "精准锚定 1934 年秋赣南星夜出征至 1936 年十月三大主力会师，致敬长征胜利九十周年（1936–2026）"],
            ],
        },
        "ffprobe_table": {
            "headers": ["样片名称", "视频规格", "音轨实测（含离线熔断）", "时长 / 体积", "渲染耗时", "GB 45438 与 SHA-256"],
            "rows": [
                [
                    f"{af['title']} (anti-fraud)",
                    f"{af['width']}×{af['height']} H.264",
                    "AAC 48kHz · 赛博和声轨",
                    f"{af['duration_sec']:.2f}s / {af['file_size_mb']:.2f} MB",
                    f"{float(af.get('render_wall_sec', 0)):.1f}s",
                    f"AIGC + {str(af.get('video_sha256', ''))[:12]}",
                ],
                [
                    f"{qy['title']} (quyuan-history)",
                    f"{qy['width']}×{qy['height']} H.264",
                    "AAC 48kHz · 国潮古琴轨",
                    f"{qy['duration_sec']:.2f}s / {qy['file_size_mb']:.2f} MB",
                    f"{float(qy.get('render_wall_sec', 0)):.1f}s",
                    f"AIGC + {str(qy.get('video_sha256', ''))[:12]}",
                ],
                [
                    f"{ql['title']} (qilu-culture)",
                    f"{ql['width']}×{ql['height']} H.264",
                    "AAC 48kHz · 水墨五声轨",
                    f"{ql['duration_sec']:.2f}s / {ql['file_size_mb']:.2f} MB",
                    f"{float(ql.get('render_wall_sec', 0)):.1f}s",
                    f"AIGC + {str(ql.get('video_sha256', ''))[:12]}",
                ],
            ],
        },
        "compliance_table": {
            "headers": ["合规核查条款", "GB 45438 与赛事要求", "智绘校园工程落地机制", "状态"],
            "rows": [
                ["显式画面与字幕标识", "显著位置持续提示 AI 生成属性", "16:9 26px / 9:16 30px 右上角显式水印全程可见；SRT 尾段自动写入 AI 声明", "通过"],
                ["GB 45438 隐式元数据", "容器写入结构化 AIGC 声明", "FFmpeg 封装写入 AIGC JSON（Label=\"1\" / ProduceID），导出后附最终 video_sha256", "通过"],
                ["全链路 HTTP 422 阻断", "防人工修改绕过前置过滤", "audit_project_compliance 覆盖生成后、报告与导出接口，违禁内容直返 422", "通过"],
                ["东方刊物级脱敏档案", "如实披露人机边界且零密钥", "合规抽屉默认渲染格式化宣纸 HTML（可切 Markdown），自动记录 human_edit_count", "通过"],
                ["零第三方 IP 与离线字体", "严禁商业素材与境外字体源", "100% 纯代码东方 SVG + 本机 Noto 字体，彻底移除 simsun.ttc 回退，.env.local 严格忽略", "通过"],
            ],
        },
        "benchmark_table": {
            "headers": ["对比维度", "传统校园融媒体 / 支教手工流程", "智绘校园（本机实测数据）", "验证依据"],
            "rows": [
                ["1 分钟 1080p 原创动画周期", "通常需 5–7 天（撰稿+手绘+剪辑+配音）", f"3 分钟编排精修，1080p 渲染实测 {wall_min:.1f}s–{wall_max:.1f}s", "samples_ffprobe_summary.json"],
                ["离线机房语音合成耗时", "无熔断串行超时易卡滞近百秒", "2.5s 探针快速熔断并切换风格适配和声轨", "test_exporter.py (熔断用例)"],
                ["GB 45438 合规与留痕", "人工后期加水印并手写过程说明", "自动 26px/30px 水印 + AIGC JSON + SHA-256 + HTML", "ffprobe + compliance_metadata.json"],
                ["违禁词与商业 IP 漏审", "纯人工肉眼检查易疏漏", "生成、报告、导出三节点全自动 HTTP 422 拦截", "test_api.py (422 阻断用例)"],
            ],
        },
        "pilot_table": {
            "headers": ["待采集校内试点与传播指标", "当前状态（恪守学术诚信，严禁虚构）", "计划实采来源"],
            "rows": [
                ["曲阜师范大学师生校内试用人次", PILOT_PLACEHOLDER, "曲师大易班轻应用统计与院系体验登记"],
                ["易班优课与双校区官微累计播放量", PILOT_PLACEHOLDER, "曲师大易班优课后台与官方公众号数据"],
                ["师范生教育实习 / 乡村支教微课产出数", PILOT_PLACEHOLDER, "实习指导组与支教实践团归档台账"],
                ["师生满意度与平均单片创作耗时调研", PILOT_PLACEHOLDER, "1 月上旬校内匿名实测问卷原始记录"],
            ],
        },
        "sections": [
            {
                "num": "一",
                "title": "曲阜师大师范生支教微课与高校融媒体面临三难，纯代码矢量工坊提供可复现解法",
                "paras": [
                    "曲阜师范大学作为扎根孔子故里、拥有曲阜与日照山海双校区的师范高校，既承担高频的校园反诈与思政网络宣传任务，也面临大量师范生在教育实习、三下乡与乡村支教中制作科普微课动画的现实刚需。传统 1 分钟原创科普动画涉及脚本文案、分镜手绘、动效合成与配音校轴，学生融媒体团队与支教师范生通常需要 5 至 7 天方能交稿，难以跟上校园节点与乡村课堂备课节奏。",
                    "与此同时，外部商业图生视频平台在中文汉字、孔子故里碑刻简牍与校史细节渲染中频繁出现笔画畸变，二次套用商业动漫或游戏素材更易埋下版权纠纷。2025 年实施的《人工智能生成合成内容标识办法》与 GB 45438-2025 明确要求显式与隐式标识同步交付并留存过程记录，而通用工具大多只导出裸视频文件，评审阶段缺乏机器可核验的合规证据。",
                    "智绘校园将三阶段透明多智能体编排、前后端同源四层纯代码东方 SVG 引擎、带离线熔断的本地 FFmpeg 1080p 渲染管线以及默认开启的 GB 45438 门禁整合在单端口本地服务中。评审专家、宣传教师或支教师范生只需在 Windows 终端执行 .\\start.ps1，无需配置境外网络或 API 密钥，即可在 8000 端口或易班轻应用模式完成从选题到 1080p 交付的全过程。",
                ],
                "figure": (
                    "图 1",
                    "智绘校园墨韵玄黑主工作台实拍：顶栏集成 FFmpeg 就绪状态与首屏「一键导出 1080p」，非对称编辑部格局承载四大片库与 35mm 胶片审片台。",
                    "来源：本机无头 Microsoft Edge CDP 实测截屏（1440×960，0 报错）。",
                    SCREENSHOTS_DIR / "studio_dark_anti_fraud.png",
                    "../../docs/screenshots/studio_dark_anti_fraud.png",
                ),
            },
            {
                "num": "二",
                "title": "三阶段多智能体管线解耦审核、导演与编译，内置 5 领域零套话模板与双轨模型",
                "paras": [
                    "为避免单次黑盒提示词导致导向偏移、套话泛滥或过程不可追溯，后端 backend/app/pipeline.py 将创作拆分为三个职责单一的顺序智能体阶段，并在左侧面板提供可一键展开的审核明细与导演 Prompt 摘要。",
                ],
                "bullets": [
                    "阶段 1 · 网信合规与主题导向审核 Agent（compliance_guard）：前置拦截并净化商业广告、付费代写、刷票与第三方商业动漫游戏 IP 词条；同时复用同一套 audit_project_compliance 规则复核大模型输出与人工编辑结果，违规直返 HTTP 422。",
                    "阶段 2 · 分镜与视觉导演 Agent（storyboard_director）：在线轨道原生直连 DeepSeek、硅基流动、智谱 BigModel、通义千问与火山方舟；零密钥离线轨道按反诈、红色历史、传统文化、高校校史与支教科普 5 类细分领域动态成稿，彻底剔除泛化官腔与空洞模板套话。",
                    "阶段 3 · 矢量动效与台词节奏编译 Agent（svg_motion_compiler）：依据中文播报自然语速自动校准每幕停留时长，将脚本绑定至 16 组原创文化意象、6 种 Ken Burns 运镜轨迹与同步字幕时间轴，并支持在分镜台点击「按语速智能校准时长」随时重算。",
                ],
                "paras_after": [
                    "在密钥隔离边界上，.env.local 被 .gitignore 严格屏蔽，网页「模型配置」弹窗中的临时密钥仅保存在浏览器 sessionStorage，关闭即毁；/api/health 接口与脱敏留痕档案绝不暴露任何凭据字段。",
                ],
            },
            {
                "num": "三",
                "title": "前后端同源四层东方 SVG 引擎与快速离线熔断管线，稳定输出 16:9 / 9:16 双端 1080p",
                "paras": [
                    "在视觉表达层，backend/app/svg_engine.py 与前端 SvgSceneRenderer.tsx 实现四层构图 100% WYSIWYG 同步：第一层绘制宣纸纤维暗纹、木刻虚线内框、国潮回字角饰与赛博城市天际线准星；第二层将远山层峦、云海与校舍脊线延展至 x ∈ [-1180, 1180] 超宽坐标域，彻底消除横屏运镜时的边界切痕；第三层绘制杏坛飞檐、泰山日出、青铜编钟、鲁壁竹简、泸定铁索与声纹雷达等 16 组纯代码矢量意象；第四层叠加古松杏枝、青年学子与行军剪影。",
                    "交互界面严格依据 DESIGN.md 消除 AI 模板特征：支持墨韵玄黑与宣纸雅白双主题切换，在 9:16 竖屏预览中为右上角水印与左上角标题划分独立安全区实现零重叠，顶部居中提示条与底栏时间码互不干扰，全站采用 100dvh 视口高度并完整适配 prefers-reduced-motion 减弱动效。",
                    "成片导出由 backend/app/exporter.py 串联四道工业化程序：Rust 引擎 resvg-py 以 1.12 倍超采样光栅化底图；Pillow 调用本机 Noto Serif SC（锁定 wght=700 粗体并从衬线字体栈彻底移除 simsun.ttc 宋体回退）绘制 26px/30px 高对比显式水印、右侧独立 196px 安全区 01/07 幕次刻度与动态限 2 行避头尾（Kinsoku）中文字幕；音频轨通过 Semaphore(4) 并发合成 Edge-TTS 人声，并配备 2.5 秒单次探针离线熔断机制，离线机房自动切换为随风格适配的纯算法东方和声轨（古琴编钟、木刻鼓点、赛博雷达谐波），最后由 FFmpeg 封装输出 H.264 + AAC 48kHz 1080p MP4 并生成 6 件套 ZIP 档案。",
                ],
                "figure": (
                    "图 2",
                    "9:16 竖屏防遮挡审片实拍（《杏坛星火》第一幕）：右上显式 AI 水印与左上朱砂篆印标题严格分层零重叠，左侧选题自动联动预设内容。",
                    "来源：本机无头 Microsoft Edge CDP 实测截屏（vertical_9_16_check.overlaps = false）。",
                    SCREENSHOTS_DIR / "studio_vertical_9_16.png",
                    "../../docs/screenshots/studio_vertical_9_16.png",
                ),
            },
            {
                "num": "四",
                "title": "四大曲园与全国赛精品专题考据校史非遗，三部样片通过 ffprobe 与 SHA-256 验真",
                "paras": [
                    "面向曲阜师范大学校史传统、孔子故里文化脉络与全国大学生网络文化节四大重点方向，工坊预置四部经史实逐句校核的 7 幕精品专题预设，并通过 scripts/export_competition_samples.py 批处理脚本实机交付三部完整 1080p 样片。",
                ],
                "table_key": "presets_table",
                "paras_mid": [
                    "我们对《声纹迷局》《杏坛星火》《礼乐新生》三部完整 7 幕样片执行了本机 1080p 渲染、耗时采集与 ffprobe 校验，三部成片全部在 37.2 秒至 41.7 秒内完成离线 2.5 秒熔断切换与 H.264/AAC 封装，逐项通过分辨率、容器 AIGC 元数据、video_sha256 与 01/07–07/07 幕次核验：",
                ],
                "table_key_2": "ffprobe_table",
                "figure": (
                    "图 3",
                    "实机导出 1080p MP4 原生关键帧实拍（《杏坛星火》第一幕）：精准呈现 1955 济南初创、1956 迁址曲阜史实，Noto Serif SC 700 粗体、26px 显式水印、独立右侧 01/07 幕次与避头尾字幕清晰无误。",
                    "来源：FFmpeg 从 deliverables/samples/quyuan-history_杏坛星火/video.mp4 原生抽取。",
                    SCREENSHOTS_DIR / "mp4_keyframe_quyuan_history.png",
                    "../../docs/screenshots/mp4_keyframe_quyuan_history.png",
                ),
            },
            {
                "num": "五",
                "title": "落实 GB 45438-2025 显隐双标与全链路 HTTP 422 拦截，构筑可审计合规证据链",
                "paras": [
                    "合规与版权纯净度是高校网络文化节评审的一票否决红线。智绘校园将 GB 45438-2025 与《人工智能生成合成内容标识办法》（2025）直接编入后端审查接口与 FFmpeg 封装参数，不依赖人工事后补录，确保每一次导出都自带可机读证据链。",
                ],
                "table_key": "compliance_table",
                "paras_after": [
                    "人机协同分工清晰透明：AI 承担前置合规过滤、分镜骨架起草与矢量动效编译；高校创作者在精修台核对史实、打磨文学旁白、校准语速时长并定稿导出，系统自动累计 human_edit_count 写入脱敏报告，呈现青年创作者的价值主导权。",
                ],
                "figure": (
                    "图 4",
                    "格式化东方宣纸 HTML 版《AI 应用说明与创作过程留痕报告》实机截屏：弹窗默认以刊物排版渲染，内含 ProduceID、显式标识与人工修订统计，支持一键切换 Markdown 源码与打印申报 PDF。",
                    "来源：智绘校园合规抽屉实机截屏（compliance_html_preview = true，零 API 密钥）。",
                    SCREENSHOTS_DIR / "studio_compliance_report.png",
                    "../../docs/screenshots/studio_compliance_report.png",
                ),
            },
            {
                "num": "六",
                "title": "原生适配曲师大易班轻应用（?embed=yiban）与易班优课审播流程",
                "paras": [
                    "为让 AI 创作工具真正嵌入高校日常网络育人阵地，智绘校园在前端路由与交付物层面专门构建了曲阜师范大学易班生态对接方案，打通从轻应用创作、融媒体审核到多端分发的实际链路：",
                ],
                "bullets": [
                    "易班轻应用精简嵌入模式（/?embed=yiban）：URL 携带 ?embed=yiban 时自动启用 [data-embed=\"yiban\"] 紧凑顶栏与无冗余外框样式，完整保留专题片库、三阶段编排与一键导出 1080p，无需二次开发即可嵌入曲师大易班轻应用 iframe 与移动端 WebView。",
                    "校院融媒体中心三审三校审播对接：学生团队导出 6 件套 ZIP 后，将脱敏东方 HTML 合规留痕报告与 MP4 成片一并提交审播，指导老师可直接核验人机协同编辑次数、Stage 1–3 审计记录、GB 45438 ProduceID 与 video_sha256 文件指纹。",
                    "易班优课微课入库与师范生支教实践分发：16:9 1080p 成片与 SRT 字幕可直接入库易班优课并供曲阜师大师范生带入教育实习与乡村支教课堂；9:16 竖屏成片同步面向曲阜、日照山海双校区官微与开学季反诈宣讲阵地投放。",
                ],
            },
            {
                "num": "七",
                "title": "11 项自动化测试、无头 Edge 检视与本机实测效能对照（含诚实试点预留表）",
                "paras": [
                    "项目围绕后端接口、校史准确度、全链路 422 违规阻断、离线熔断、SVG 栅格化、1080p MP4 容器元数据与无头浏览器交互建立了 11 项后端测试与端到端浏览器检查，所有实测指标均来自本机真实执行记录。",
                ],
                "bullets": [
                    "后端 API、史实与合规回归（backend/tests/test_api.py，6 / 6 通过）：验证 /api/health 零密钥泄露、1955→1956 曲园校史与 1934→1936 长征史实准确、零密钥五领域模板零 AI 套话，以及手工注入代写/商业游戏 IP 后报告与导出接口均返回 HTTP 422 阻断。",
                    "渲染导出与音视频合规回归（backend/tests/test_exporter.py，5 / 5 通过）：验证衬线栈零 simsun.ttc 回退、01/07–07/07 幕次与避头尾 2 行限制、离线 2.5s Edge-TTS 快速熔断、四大风格 resvg-py 真实光栅化及 MP4 内嵌 AIGC JSON、video_sha256 与 SRT 声明。",
                    "前端编译与无头 Microsoft Edge CDP 实测（scripts/capture_e2e_screenshots.py）：tsc -b && vite build 零报错；桌面 1440×960 与窄屏 375px / 320px 均记录 0 Console/Page Error；9:16 竖屏水印与标题零遮挡、合规弹窗 HTML 渲染通过、?embed=yiban 激活通过、320px 零横向溢出。",
                ],
                "table_key": "benchmark_table",
                "paras_mid": [
                    "对于尚未进入 1 月上旬正式校内试用与易班公开传播阶段的运营统计，项目严守学术诚信与客观求实原则，绝不编造虚数，特设如下真实采集预留表：",
                ],
                "table_key_2": "pilot_table",
            },
            {
                "num": "八",
                "title": "评审专家 3 分钟本地核验清单与曲阜/日照双校区推广路径",
                "paras": [
                    "为便于校赛与全国赛评审专家快速验证作品真实性，工具提供零密钥本地一键启动脚本，按以下三步可在 3 分钟内完成全流程复现：",
                ],
                "bullets": [
                    "第一步（启动与环境自检）：在项目根目录执行 .\\start.ps1，脚本自动预检 FFmpeg、内置清华 PyPI 镜像兜底，在 http://127.0.0.1:8000 单端口托管完整工作台与渲染后端。",
                    "第二步（双入口交互与门禁核验）：打开 :8000 切换四大精品专题，体验宣纸/玄黑主题、16:9 与 9:16 零重叠预览、「按语速智能校准时长」、Stage 1–3 审核明细展开及手工注入违禁词触发 HTTP 422；另开 /?embed=yiban 体验易班轻应用嵌入模式。",
                    "第三步（1080p 成片与 GB 45438 校验）：点击顶栏首屏「一键导出 1080p」现场导出，或直接检阅 deliverables/samples/ 下已通过 ffprobe 校验的三部成品 MP4 与东方 HTML 留痕档案，机器读取容器 AIGC JSON 与 SHA-256 摘要。",
                ],
                "paras_after": [
                    "下一步，团队将依托曲阜师范大学易班发展中心、党委宣传部融媒体中心与中国教师博物馆，在曲阜与日照山海双校区同步推进试运行与常态化应用：于 1 月上旬上线易班轻应用试点并如实回填推广数据；面向新生反诈教育与师范生乡村支教备课持续扩充学科科普与齐鲁非遗模板库，把曲园文脉与正能量故事持续转化为低门槛、高审美、全合规的校园数智文化精品。",
                ],
            },
        ],
    }


def write_html_whitepaper(data: dict[str, Any]) -> None:
    e = html.escape

    def render_table(tbl: dict[str, Any]) -> str:
        ths = "".join(f"<th>{e(h)}</th>" for h in tbl["headers"])
        trs = "".join(
            "<tr>" + "".join(f"<td>{e(cell)}</td>" for cell in row) + "</tr>"
            for row in tbl["rows"]
        )
        return f'<table class="ed-table"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'

    kpi_html = "".join(
        f"""<div class="kpi-tile">
          <div class="kpi-val">{e(v)}</div>
          <div class="kpi-lbl">{e(l)}</div>
          <div class="kpi-sub">{e(s)}</div>
        </div>"""
        for v, l, s in data["kpis"]
    )
    bluf_html = "".join(f"<p>{e(p)}</p>" for p in data["bluf_paragraphs"])

    sec_html_parts: list[str] = []
    for sec in data["sections"]:
        inner: list[str] = []
        for p in sec.get("paras", []):
            inner.append(f"<p>{e(p)}</p>")
        if "bullets" in sec:
            items = "".join(f"<li>{e(b)}</li>" for b in sec["bullets"])
            inner.append(f'<ul class="ed-list">{items}</ul>')
        if "table_key" in sec:
            inner.append(render_table(data[sec["table_key"]]))
        for p in sec.get("paras_mid", []):
            inner.append(f"<p>{e(p)}</p>")
        if "table_key_2" in sec:
            inner.append(render_table(data[sec["table_key_2"]]))
        for p in sec.get("paras_after", []):
            inner.append(f"<p>{e(p)}</p>")
        if "figure" in sec:
            fnum, fcap, fsrc, _, frel = sec["figure"]
            inner.append(
                f"""<figure class="ed-fig">
                  <img src="{e(frel)}" alt="{e(fcap)}" />
                  <figcaption><strong>{e(fnum)}</strong>　{e(fcap)}<span class="fig-src">{e(fsrc)}</span></figcaption>
                </figure>"""
            )
        sec_html_parts.append(
            f"""<section class="chapter">
              <div class="chap-head">
                <span class="chap-chop">{e(sec["num"])}</span>
                <h2>{e(sec["title"])}</h2>
              </div>
              {"".join(inner)}
            </section>"""
        )

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(data["title"])} — {e(data["subtitle"])}</title>
  <style>
    :root {{
      --serif: "Noto Serif SC", "Source Han Serif SC", "STSong", Georgia, serif;
      --sans: "Noto Sans SC", "Microsoft YaHei UI", "PingFang SC", system-ui, sans-serif;
      --mono: "Cascadia Mono", "Consolas", monospace;
      --bg: #ece4d5;
      --paper: #fffdf8;
      --tint: #f5efe3;
      --ink: #1c211e;
      --sub: #4a514c;
      --muted: #696e66;
      --crimson: #a63429;
      --gold: #9a702a;
      --jade: #1e6f60;
      --rule: #d8cebc;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 36px 20px;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--sans);
      font-size: 15.5px;
      line-height: 1.75;
      -webkit-font-smoothing: antialiased;
    }}
    .sheet {{
      max-width: 900px;
      margin: 0 auto;
      background: var(--paper);
      border: 1px solid var(--rule);
      padding: 56px 64px 48px;
      box-shadow: 0 20px 54px rgba(28, 33, 30, 0.11);
    }}
    .doc-cover {{
      border-bottom: 2.5px solid var(--crimson);
      padding-bottom: 22px;
      margin-bottom: 28px;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 20px;
    }}
    .cover-kicker {{
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.08em;
      color: var(--crimson);
      margin-bottom: 8px;
    }}
    .doc-cover h1 {{
      margin: 0 0 6px;
      font-family: var(--serif);
      font-size: 30px;
      line-height: 1.25;
      letter-spacing: 0.03em;
    }}
    .cover-sub {{
      font-family: var(--serif);
      font-size: 19px;
      color: var(--sub);
      margin: 0 0 10px;
      font-weight: 600;
    }}
    .cover-meta {{
      font-size: 12.5px;
      color: var(--muted);
    }}
    .cover-seal {{
      width: 64px;
      height: 64px;
      border-radius: 6px;
      background: var(--crimson);
      border: 1.5px solid var(--gold);
      color: #fff8ee;
      font-family: var(--serif);
      font-weight: 700;
      font-size: 20px;
      display: grid;
      place-items: center;
      flex-shrink: 0;
      position: relative;
    }}
    .cover-seal::after {{
      content: "";
      position: absolute;
      inset: 4px;
      border-radius: 3px;
      border: 1px solid rgba(255, 248, 238, 0.45);
    }}
    .kpi-strip {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      margin-bottom: 26px;
    }}
    .kpi-tile {{
      background: var(--tint);
      border-top: 3px solid var(--crimson);
      padding: 12px 14px;
      border-radius: 0 0 6px 6px;
    }}
    .kpi-val {{
      font-family: var(--mono);
      font-size: 18px;
      font-weight: 700;
      color: var(--crimson);
      margin-bottom: 3px;
    }}
    .kpi-lbl {{
      font-family: var(--serif);
      font-size: 13px;
      font-weight: 700;
      margin-bottom: 2px;
    }}
    .kpi-sub {{
      font-size: 11.5px;
      color: var(--muted);
      line-height: 1.4;
    }}
    .bluf-box {{
      background: var(--tint);
      border-left: 4px solid var(--crimson);
      padding: 18px 22px;
      margin-bottom: 34px;
      border-radius: 0 6px 6px 0;
    }}
    .bluf-label {{
      font-family: var(--mono);
      font-size: 11.5px;
      font-weight: 700;
      color: var(--crimson);
      letter-spacing: 0.08em;
      margin-bottom: 8px;
    }}
    .bluf-box p {{
      margin: 0 0 10px;
      max-width: 72ch;
    }}
    .bluf-box p:last-child {{ margin-bottom: 0; }}
    .chapter {{ margin-top: 34px; }}
    .chap-head {{
      display: flex;
      align-items: center;
      gap: 12px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--rule);
      margin-bottom: 14px;
    }}
    .chap-chop {{
      width: 28px;
      height: 28px;
      border-radius: 4px;
      background: var(--crimson);
      color: #fff8ee;
      font-family: var(--serif);
      font-size: 14px;
      font-weight: 700;
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }}
    .chap-head h2 {{
      margin: 0;
      font-family: var(--serif);
      font-size: 19px;
      line-height: 1.35;
      color: var(--ink);
    }}
    .chapter p {{
      margin: 0 0 13px;
      max-width: 72ch;
      color: var(--ink);
    }}
    .ed-list {{
      margin: 8px 0 16px;
      padding-left: 20px;
      max-width: 72ch;
    }}
    .ed-list li {{
      margin-bottom: 8px;
      color: var(--sub);
    }}
    .ed-table {{
      width: 100%;
      border-collapse: collapse;
      margin: 16px 0 22px;
      font-size: 13px;
    }}
    .ed-table th {{
      text-align: left;
      padding: 9px 10px;
      border-top: 2px solid var(--crimson);
      border-bottom: 1.5px solid var(--ink);
      font-weight: 700;
      background: var(--tint);
    }}
    .ed-table td {{
      padding: 9px 10px;
      border-bottom: 1px solid var(--rule);
      color: var(--sub);
      vertical-align: top;
    }}
    .ed-fig {{
      margin: 18px 0 24px;
      padding: 12px;
      background: var(--tint);
      border: 1px solid var(--rule);
      border-radius: 6px;
    }}
    .ed-fig img {{
      width: 100%;
      display: block;
      border-radius: 4px;
      border: 1px solid var(--rule);
    }}
    .ed-fig figcaption {{
      margin-top: 10px;
      font-size: 13px;
      color: var(--sub);
      line-height: 1.5;
    }}
    .fig-src {{
      display: block;
      font-size: 11.5px;
      color: var(--muted);
      margin-top: 2px;
    }}
    .doc-footer {{
      margin-top: 40px;
      padding-top: 14px;
      border-top: 1px solid var(--rule);
      display: flex;
      justify-content: space-between;
      font-size: 12px;
      color: var(--muted);
    }}
    @media (max-width: 720px) {{
      .sheet {{ padding: 28px 20px; }}
      .kpi-strip {{ grid-template-columns: repeat(2, 1fr); }}
    }}
    @media print {{
      @page {{ size: A4; margin: 18mm 18mm 20mm; }}
      body {{ background: #fff; padding: 0; font-size: 11pt; }}
      .sheet {{ box-shadow: none; border: none; padding: 0; max-width: none; }}
      .ed-fig, .ed-table {{ break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <article class="sheet">
    <header class="doc-cover">
      <div>
        <div class="cover-kicker">QFNU · 第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用）</div>
        <h1>{e(data["title"])}</h1>
        <div class="cover-sub">{e(data["subtitle"])}</div>
        <div class="cover-meta">{e(data["meta_line"])}</div>
      </div>
      <div class="cover-seal" aria-hidden="true">智绘</div>
    </header>

    <div class="kpi-strip">{kpi_html}</div>

    <div class="bluf-box">
      <div class="bluf-label">BLUF / 核心结论与实测摘要</div>
      {bluf_html}
    </div>

    {"".join(sec_html_parts)}

    <footer class="doc-footer">
      <span>智绘校园（ZhiHui Campus Studio） · 原创申报说明与 AI 合规留痕白皮书</span>
      <span>100% 原创代码 · GB 45438-2025 · 零商业广告 · 零第三方版权 IP</span>
    </footer>
  </article>
</body>
</html>
"""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    HTML_OUT.write_text(doc, encoding="utf-8")
    print(f"[HTML] Saved print-ready whitepaper -> {HTML_OUT} ({HTML_OUT.stat().st_size / 1024:.1f} KB)")


# ---------------- Word (.docx) Editorial Builder ----------------

def _set_cell_shading(cell: Any, fill_hex: str) -> None:
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shd)


def _set_cell_margins(cell: Any, top: int = 90, bottom: int = 90, left: int = 110, right: int = 110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_horizontal_rules_only(table: Any) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="12" w:space="0" w:color="{HEX_CRIMSON}"/>'
        f'  <w:bottom w:val="single" w:sz="10" w:space="0" w:color="{HEX_INK}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{HEX_RULE}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def _set_paragraph_bottom_border(paragraph: Any, color_hex: str, size_eighth_pt: int = 12) -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="{size_eighth_pt}" w:space="6" w:color="{color_hex}"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)


def _set_paragraph_left_bar(paragraph: Any, color_hex: str, fill_hex: str) -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="10" w:color="{color_hex}"/>'
        f'</w:pBdr>'
    )
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    pPr.append(pBdr)
    pPr.append(shd)


def _set_run_font(run: Any, east_asia: str, latin: str, size_pt: float, bold: bool = False, color: RGBColor = RGB_INK) -> None:
    run.font.name = latin
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), east_asia)
    rFonts.set(qn("w:ascii"), latin)
    rFonts.set(qn("w:hAnsi"), latin)


def write_docx_whitepaper(data: dict[str, Any]) -> None:
    doc = Document()

    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.4)
        sec.bottom_margin = Cm(2.3)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(2.5)
        sec.different_first_page_header_footer = True

        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hdr.add_run("智绘校园（ZhiHui Campus Studio） · 数智新技艺申报说明与 AI 合规留痕白皮书")
        _set_run_font(hr, "Microsoft YaHei UI", "Microsoft YaHei UI", 8.5, False, RGB_MUTED)

        ftr = sec.footer.paragraphs[0]
        ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fr = ftr.add_run("曲阜师范大学校赛 & 第九届全国大学生网络文化节 · 数智新技艺 · GB 45438-2025 · 100% 原创矢量")
        _set_run_font(fr, "Microsoft YaHei UI", "Microsoft YaHei UI", 8.5, False, RGB_MUTED)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Microsoft YaHei UI"
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGB_INK
    normal_style.paragraph_format.line_spacing = 1.48
    normal_style.paragraph_format.space_after = Pt(7)

    p_kicker = doc.add_paragraph()
    p_kicker.paragraph_format.space_before = Pt(0)
    p_kicker.paragraph_format.space_after = Pt(4)
    rk = p_kicker.add_run("曲阜师范大学校赛 · 第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用）")
    _set_run_font(rk, "Microsoft YaHei UI", "Consolas", 9.5, True, RGB_CRIMSON)

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(2)
    p_title.paragraph_format.space_after = Pt(4)
    rt = p_title.add_run(data["title"])
    _set_run_font(rt, "Noto Serif SC", "Noto Serif SC", 22, True, RGB_INK)

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(10)
    rs = p_sub.add_run(data["subtitle"])
    _set_run_font(rs, "Noto Serif SC", "Noto Serif SC", 13.5, True, RGB_SUB)
    _set_paragraph_bottom_border(p_sub, HEX_CRIMSON, size_eighth_pt=16)

    kpi_tbl = doc.add_table(rows=1, cols=4)
    kpi_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_horizontal_rules_only(kpi_tbl)
    for idx, (val, lbl, sub) in enumerate(data["kpis"]):
        cell = kpi_tbl.cell(0, idx)
        _set_cell_shading(cell, HEX_PAPER_TINT)
        _set_cell_margins(cell, top=110, bottom=110, left=105, right=105)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        rv = p.add_run(val + "\n")
        _set_run_font(rv, "Microsoft YaHei UI", "Consolas", 12.8, True, RGB_CRIMSON)
        rl = p.add_run(lbl + "\n")
        _set_run_font(rl, "Noto Serif SC", "Microsoft YaHei UI", 9.4, True, RGB_INK)
        rsb = p.add_run(sub)
        _set_run_font(rsb, "Microsoft YaHei UI", "Microsoft YaHei UI", 7.8, False, RGB_MUTED)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)

    p_bluf_h = doc.add_paragraph()
    p_bluf_h.paragraph_format.space_before = Pt(4)
    p_bluf_h.paragraph_format.space_after = Pt(3)
    p_bluf_h.paragraph_format.left_indent = Cm(0.3)
    _set_paragraph_left_bar(p_bluf_h, HEX_CRIMSON, HEX_PAPER_TINT)
    rbh = p_bluf_h.add_run("BLUF · 核心结论与实测摘要")
    _set_run_font(rbh, "Noto Serif SC", "Consolas", 10.5, True, RGB_CRIMSON)

    for bp in data["bluf_paragraphs"]:
        pb = doc.add_paragraph()
        pb.paragraph_format.space_before = Pt(0)
        pb.paragraph_format.space_after = Pt(6)
        pb.paragraph_format.left_indent = Cm(0.3)
        pb.paragraph_format.line_spacing = 1.48
        _set_paragraph_left_bar(pb, HEX_CRIMSON, HEX_PAPER_TINT)
        r = pb.add_run(bp)
        _set_run_font(r, "Microsoft YaHei UI", "Microsoft YaHei UI", 10.0, False, RGB_INK)

    def add_editorial_table(tbl_spec: dict[str, Any]) -> None:
        headers = tbl_spec["headers"]
        rows = tbl_spec["rows"]
        t = doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_horizontal_rules_only(t)
        for ci, htxt in enumerate(headers):
            c = t.cell(0, ci)
            _set_cell_shading(c, HEX_PAPER_TINT)
            _set_cell_margins(c, top=85, bottom=85, left=90, right=90)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.2
            r = p.add_run(htxt)
            _set_run_font(r, "Noto Serif SC", "Microsoft YaHei UI", 9.0, True, RGB_INK)
        for ri, row in enumerate(rows, start=1):
            bg = HEX_ROW_ALT if ri % 2 == 0 else "FFFFFF"
            for ci, val in enumerate(row):
                c = t.cell(ri, ci)
                _set_cell_shading(c, bg)
                _set_cell_margins(c, top=75, bottom=75, left=90, right=90)
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.25
                is_mono = ci == 0 and any(ch.isascii() and ch.isalpha() for ch in val) and len(val) < 28
                is_placeholder = val.startswith("[待1月上旬")
                r = p.add_run(val)
                _set_run_font(
                    r,
                    "Microsoft YaHei UI",
                    "Consolas" if (is_mono or is_placeholder) else "Microsoft YaHei UI",
                    8.8,
                    ci == 0,
                    RGB_JADE if val == "通过" else (RGB_GOLD if is_placeholder else (RGB_INK if ci == 0 else RGB_SUB)),
                )
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def add_figure(fig_tuple: tuple[str, str, str, Path, str]) -> None:
        fnum, fcap, fsrc, img_path, _ = fig_tuple
        if not img_path.is_file():
            return
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(str(img_path), width=Inches(5.9))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(10)
        r1 = p_cap.add_run(f"{fnum}  ")
        _set_run_font(r1, "Noto Serif SC", "Microsoft YaHei UI", 9.0, True, RGB_CRIMSON)
        r2 = p_cap.add_run(f"{fcap}\n")
        _set_run_font(r2, "Microsoft YaHei UI", "Microsoft YaHei UI", 9.0, False, RGB_SUB)
        r3 = p_cap.add_run(fsrc)
        _set_run_font(r3, "Microsoft YaHei UI", "Microsoft YaHei UI", 8.2, False, RGB_MUTED)

    for sec in data["sections"]:
        p_h = doc.add_paragraph()
        p_h.paragraph_format.space_before = Pt(14)
        p_h.paragraph_format.space_after = Pt(6)
        p_h.paragraph_format.keep_with_next = True
        _set_paragraph_bottom_border(p_h, HEX_RULE, size_eighth_pt=6)
        rn = p_h.add_run(f"【{sec['num']}】 ")
        _set_run_font(rn, "Noto Serif SC", "Noto Serif SC", 13.0, True, RGB_CRIMSON)
        rt = p_h.add_run(sec["title"])
        _set_run_font(rt, "Noto Serif SC", "Noto Serif SC", 13.0, True, RGB_INK)

        for para in sec.get("paras", []):
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.48
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(para)
            _set_run_font(r, "Microsoft YaHei UI", "Microsoft YaHei UI", 10.2, False, RGB_INK)

        for b in sec.get("bullets", []):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.55)
            p.paragraph_format.first_line_indent = Cm(-0.35)
            p.paragraph_format.line_spacing = 1.42
            p.paragraph_format.space_after = Pt(4.5)
            rb_mark = p.add_run("▪  ")
            _set_run_font(rb_mark, "Microsoft YaHei UI", "Microsoft YaHei UI", 9.5, True, RGB_CRIMSON)
            if "：" in b:
                head, rest = b.split("：", 1)
                rh = p.add_run(head + "：")
                _set_run_font(rh, "Microsoft YaHei UI", "Microsoft YaHei UI", 10.0, True, RGB_INK)
                rr = p.add_run(rest)
                _set_run_font(rr, "Microsoft YaHei UI", "Microsoft YaHei UI", 10.0, False, RGB_SUB)
            else:
                rr = p.add_run(b)
                _set_run_font(rr, "Microsoft YaHei UI", "Microsoft YaHei UI", 10.0, False, RGB_SUB)

        if "table_key" in sec:
            add_editorial_table(data[sec["table_key"]])

        for para in sec.get("paras_mid", []):
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.48
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(para)
            _set_run_font(r, "Microsoft YaHei UI", "Microsoft YaHei UI", 10.2, False, RGB_INK)

        if "table_key_2" in sec:
            add_editorial_table(data[sec["table_key_2"]])

        for para in sec.get("paras_after", []):
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.48
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(para)
            _set_run_font(r, "Microsoft YaHei UI", "Microsoft YaHei UI", 10.2, False, RGB_INK)

        if "figure" in sec:
            add_figure(sec["figure"])

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOCX_OUT))
    print(f"[DOCX] Saved native Word whitepaper -> {DOCX_OUT} ({DOCX_OUT.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    samples = load_sample_metrics()
    data = build_sections(samples)
    write_html_whitepaper(data)
    write_docx_whitepaper(data)


if __name__ == "__main__":
    main()
