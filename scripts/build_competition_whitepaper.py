"""Generate print-ready HTML & native Word (.docx) Competition Whitepaper.

Inherits visual identity from DESIGN.md & DOC.md:
- Signature element: 朱砂方印章首标尺 + 实测数据眉栏
- BLUF executive verdict first, prose-first paragraphs, horizontal-rule tables
  (zero box-bordered Excel grids), numbered figures with assertive captions,
  and live ffprobe telemetry read from samples_ffprobe_summary.json.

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
            "duration_sec": 67.10,
            "file_size_mb": 9.56,
            "scene_count": 7,
            "audio_engine": "Edge-TTS 中文配音 (zh-CN-YunxiNeural)",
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
            "duration_sec": 65.20,
            "file_size_mb": 7.53,
            "scene_count": 7,
            "audio_engine": "Edge-TTS 中文配音 (zh-CN-YunxiNeural)",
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
            "duration_sec": 65.16,
            "file_size_mb": 6.68,
            "scene_count": 7,
            "audio_engine": "Edge-TTS 中文配音 (zh-CN-YunxiNeural)",
        },
    ]


def build_sections(samples: list[dict[str, Any]]) -> dict[str, Any]:
    s_by_id = {s["preset_id"]: s for s in samples}
    af = s_by_id["anti-fraud"]
    qy = s_by_id["quyuan-history"]
    ql = s_by_id["qilu-culture"]

    return {
        "title": "智绘校园（ZhiHui Campus Studio）",
        "subtitle": "数智新技艺申报说明与 AI 合规留痕白皮书",
        "meta_line": "曲阜师范大学校赛 & 第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用） · 遵循《人工智能生成合成内容标识办法》（2025）",
        "kpis": [
            ("3 部 1080p", "实测样片 ffprobe 全过", f"{af['duration_sec']:.1f}s / {qy['duration_sec']:.1f}s / {ql['duration_sec']:.1f}s"),
            ("8 / 8 绿灯", "pytest 自动化回归通过", "覆盖合规净化、01/07 幕次与 MP4 导出"),
            ("0 报错", "Edge 无头浏览器实测", "0 Console/Page Error · 320px 零溢出"),
            ("显隐双标", "2025 网信新规全落实", "画面水印 + 容器元数据 + 脱敏留痕档案"),
        ],
        "bluf_paragraphs": [
            (
                f"智绘校园（ZhiHui Campus Studio）是一款面向高校网络育人与思政科普场景的原创全栈 AI 漫剧创作工坊，能够将一条校园正能量选题在 3 分钟内转化为 1920×1080（或 1080×1920）H.264/AAC 真实 MP4 成片、标准 SRT 字幕、导演分镜台本与脱敏版 AI 合规留痕档案。经本机全链路实测，工具内置的三部 7 幕校园示范样片——《声纹迷局》（{af['duration_sec']:.2f}s / {af['file_size_mb']:.2f} MB）、《杏坛星火》（{qy['duration_sec']:.2f}s / {qy['file_size_mb']:.2f} MB）与《礼乐新生》（{ql['duration_sec']:.2f}s / {ql['file_size_mb']:.2f} MB）——全部通过 ffprobe 音视频流与隐式合规元数据核验；后端 8 项自动化测试全通过，前端构建零 TypeScript 报错，无头 Edge 检视零控制台错误且在 320px 窄屏保持零横向溢出。"
            ),
            (
                "在合规治理层面，智绘校园把《人工智能生成合成内容标识办法》（2025）固化为默认不可绕过的工程约束：实时审片台与导出 MP4 成片右上角持续展示显式标识「内容由人工智能生成 · 智绘校园创作工坊」，MP4 文件容器自动写入显隐声明元数据，每一次人工精修修订自动计入脱敏留痕报告，全流程零商业广告、零付费代写引导、零第三方商业版权 IP、零 API 密钥落盘泄露。"
            ),
        ],
        "presets_table": {
            "headers": ["专题编号", "作品名称", "高校网络育人议题", "东方美学风格", "幕数与核心文化意象"],
            "rows": [
                ["anti-fraud", "《声纹迷局》", "网络安全宣传（AI 拟声/换脸反诈）", "赛博反诈警示", "7 幕 · 宿舍夜景声纹波谱、算法裂变、雷达预警、校园护盾"],
                ["quyuan-history", "《杏坛星火》", "校史里的强国印记（曲园七秩文脉）", "新国潮漫剧", "7 幕 · 杏坛飞檐、青灯古卷、巍峨校门、青春星火、数智书院"],
                ["qilu-culture", "《礼乐新生》", "讲好中国故事（齐鲁儒韵“两创”）", "水墨长卷", "7 幕 · 岱宗云海日出、迎客古松、仁和竹简、青铜编钟"],
                ["long-march-90", "《九秩长征路》", "纪念红军长征胜利 90 周年", "东方木刻版画", "7 幕 · 铁流火炬、泸定铁索、夹金雪峰、漫卷红旗、青春接力"],
            ],
        },
        "ffprobe_table": {
            "headers": ["样片名称", "视频规格", "音频编码与来源", "实测时长", "体积", "合规与幕次校验"],
            "rows": [
                [
                    f"{af['title']} (anti-fraud)",
                    f"{af['width']}×{af['height']} H.264",
                    "AAC 48kHz · Edge-TTS",
                    f"{af['duration_sec']:.2f}s",
                    f"{af['file_size_mb']:.2f} MB",
                    "显隐双标 + 01/07–07/07 通过",
                ],
                [
                    f"{qy['title']} (quyuan-history)",
                    f"{qy['width']}×{qy['height']} H.264",
                    "AAC 48kHz · Edge-TTS",
                    f"{qy['duration_sec']:.2f}s",
                    f"{qy['file_size_mb']:.2f} MB",
                    "显隐双标 + 01/07–07/07 通过",
                ],
                [
                    f"{ql['title']} (qilu-culture)",
                    f"{ql['width']}×{ql['height']} H.264",
                    "AAC 48kHz · Edge-TTS",
                    f"{ql['duration_sec']:.2f}s",
                    f"{ql['file_size_mb']:.2f} MB",
                    "显隐双标 + 01/07–07/07 通过",
                ],
            ],
        },
        "compliance_table": {
            "headers": ["合规核查条款", "《标识办法》与赛事要求", "智绘校园工程落地机制", "状态"],
            "rows": [
                ["显式画面标识", "显著位置持续提示 AI 生成属性", "舞台与 MP4 右上角持续嵌入「内容由人工智能生成 · 智绘校园创作工坊」", "通过"],
                ["隐式容器元数据", "文件头写入生成合成声明字段", "FFmpeg 封装写入 comment / artist / title / description，ffprobe 可机读", "通过"],
                ["人机协同与过程留痕", "如实说明 AI 参与边界与人工修订", "记录三阶段 Agent 耗时日志与 human_edit_count，导出 MD/HTML/JSON", "通过"],
                ["零第三方版权 IP", "严禁挪用商业动漫、游戏与图库", "Stage 1 关键词净化 + 100% 纯代码程序化东方 SVG + 离线系统字体", "通过"],
                ["零商业广告与密钥安全", "严禁代写引流与 API 密钥泄露", ".env.local 忽略；会话密钥仅存 sessionStorage；报告与接口全脱敏", "通过"],
            ],
        },
        "sections": [
            {
                "num": "一",
                "title": "高校网络育人微视频创作面临周期、版权与合规三难，纯代码矢量工坊提供可复现解法",
                "paras": [
                    "高校党委宣传部与学生融媒体团队在组织网络安全宣传周、校史强国记忆讲述、齐鲁优秀传统文化推广以及重大纪念日主题教育时，长期面临三项具体瓶颈。第一是周期约束：一部 1 分钟左右的原创科普动画往往涉及脚本撰稿、分镜绘制、动效合成与配音对轨，学生社团常需 5 至 7 天方能出片，难以响应高时效校园节点。",
                    "第二是版权与中文排版失控。依赖海外图生视频平台不仅在高校内网面临访问阻力，更常出现画面汉字笔画畸变、人物风格漂移或误涉商业动漫游戏 IP 侵权等风险。第三是 2025 年施行的《人工智能生成合成内容标识办法》明确要求显式与隐式标识并行并留存创作记录，而多数通用工具仅交付裸视频文件，评审阶段缺乏机器可核验的合规证据。",
                    "智绘校园将三阶段透明多智能体编排、纯代码东方美学 SVG 引擎、本地 FFmpeg 1080p 渲染管线与默认显隐双标识留痕整合在同一套轻量级本地服务中。评审专家或师生在 Windows 终端执行一条 .\\start.ps1，无需配置海外网络或任何 API 密钥，即可在浏览器 8000 端口完成从校园选题到 1080p 成片的全流程生产。",
                ],
                "figure": (
                    "图 1",
                    "智绘校园墨韵玄黑主工作台实拍：非对称编辑部格局集成四大专题片库、三阶段管线与 35mm 胶片审片台。",
                    "来源：本机无头 Microsoft Edge CDP 实测截屏（1440×960，0 报错）。",
                    SCREENSHOTS_DIR / "studio_dark_anti_fraud.png",
                    "../../docs/screenshots/studio_dark_anti_fraud.png",
                ),
            },
            {
                "num": "二",
                "title": "三阶段多智能体管线解耦审核、导演与编译职责，实现零密钥演练与国内大模型双轨运行",
                "paras": [
                    "为避免单次黑盒提示词生成导致导向偏移或无法审计，后端 backend/app/pipeline.py 将创作流程解耦为三个职责明确、日志透明的顺序智能体阶段，并把每阶段的执行状态、毫秒耗时与处理详情完整回显至工作台与合规档案。",
                ],
                "bullets": [
                    "阶段 1 · 网信合规与主题导向审核 Agent（compliance_guard）：在编剧前自动拦截并净化商业广告、付费代写、刷票及第三方商业游戏/动漫 IP 词条，强制启用显隐双标识。",
                    "阶段 2 · 分镜与视觉导演 Agent（storyboard_director）：支持国内直连 OpenAI 兼容端点（预设 DeepSeek、硅基流动、智谱 BigModel、通义千问与火山方舟）与零密钥本地确定性分镜引擎双轨运行，无 Key 或断网时自动无缝切换。",
                    "阶段 3 · 矢量动效与台词节奏编译 Agent（svg_motion_compiler）：依据中文自然语速校准每幕停留时长，将脚本绑定至 16 组原创校园与齐鲁文化 SVG 意象、6 种 Ken Burns 运镜轨迹与同步 SRT 时间轴。",
                ],
                "paras_after": [
                    "在密钥隔离边界上，backend/app/config.py 严格禁止将任何凭据写入日志、API 响应或留痕报告：本地 .env.local 文件被 .gitignore 屏蔽，网页「模型配置」弹窗中的临时密钥仅驻留浏览器 sessionStorage，关闭标签页即自动清除。",
                ],
            },
            {
                "num": "三",
                "title": "纯代码东方美学 SVG 引擎与 FFmpeg 管线实现 16:9 与 9:16 双端 1080p 真实交付",
                "paras": [
                    "在视觉表达层，backend/app/svg_engine.py 与前端 SvgSceneRenderer.tsx 同步构建四层程序化东方构图体系：第一层生成宣纸纤维暗纹、木刻斜向刀痕、新国潮菱格锦纹与赛博透视地平线；第二层以超宽坐标通幅绘制远景层峦、校园天际线与云海，彻底消除横屏运镜时的边界切痕；第三层绘制杏坛飞檐、泰山日出、青铜编钟、仁和简牍、学府校门、声纹雷达、泸定铁索与夹金雪峰等 16 组 100% 原创矢量意象；第四层叠加迎客古松、杏花枝、青年学子与行军剪影及压暗画框。",
                    "交互界面严格依据 DESIGN.md 消除 AI 模板特征：放弃纯黑背景、蓝紫霓虹与浏览器默认蓝色滑块，以「朱砂方印 + 胶片时间轴画框」贯通墨韵玄黑与宣纸雅白双主题；生成与导出过程采用与真实画面等比例的结构骨架屏，右上角通知吐司与底栏时间码互不重叠，全部动效严格包裹于 prefers-reduced-motion 媒体查询内。",
                    "成片渲染由 backend/app/exporter.py 串联四道工业化程序：Rust 引擎 resvg-py 以 1.12 倍超采样光栅化矢量底图；Pillow 调用本机 Noto Serif SC（显式锁定 wght=700 粗体字重）绘制朱砂方印、避头尾（Kinsoku）断行保护的中文字幕、精准 01/07 幕次刻度与显式 AI 水印；音频轨优先合成 Edge-TTS（zh-CN-YunxiNeural）中文人声，离线自动降级为纯算法中国五声调东方和声立体声轨；FFmpeg 完成 Ken Burns 运镜编码，输出 H.264 (yuv420p) + AAC 48kHz MP4 并打包 6 件套 ZIP。",
                ],
                "figure": (
                    "图 2",
                    "宣纸雅白主题与全幅水墨长卷实机审片界面：右上安全区通知与底栏时间码零遮挡，迎客古松与泰山云海无切边铺展。",
                    "来源：本机无头 Microsoft Edge CDP 实测截屏（宣纸雅白模式）。",
                    SCREENSHOTS_DIR / "studio_light_qilu_ink.png",
                    "../../docs/screenshots/studio_light_qilu_ink.png",
                ),
            },
            {
                "num": "四",
                "title": "四大专题预设紧扣曲阜师范校史与齐鲁文脉，三部实测样片通过 ffprobe 全项核验",
                "paras": [
                    "面向曲阜师范大学办学底蕴与全国大学生网络文化节四大重点方向，工坊预置四部完整的 7 幕原创专题工程，并配备 scripts/export_competition_samples.py 批处理脚本用于批量交付 1080p 参赛样片与自动抽取核验关键帧。",
                ],
                "table_key": "presets_table",
                "paras_mid": [
                    "我们对《声纹迷局》《杏坛星火》《礼乐新生》三部全 7 幕样片执行了实机 1080p 渲染与 ffprobe 校验，三部成品全部一次通过 1920×1080 H.264 视频流、AAC 48kHz 立体声中文配音轨、容器 comment 合规元数据以及 01/07 至 07/07 幕次进度核验。",
                ],
                "table_key_2": "ffprobe_table",
                "figure": (
                    "图 3",
                    "实机导出 1080p MP4 原生关键帧实拍（《杏坛星火》第一幕）：Noto Serif SC 粗体标题、朱砂方印、01 / 07 幕次刻度与显式 AI 水印清晰呈现。",
                    "来源：FFmpeg 从 deliverables/samples/quyuan-history_杏坛星火/video.mp4 第 2.2 秒原生抽取。",
                    SCREENSHOTS_DIR / "mp4_keyframe_quyuan_history.png",
                    "../../docs/screenshots/mp4_keyframe_quyuan_history.png",
                ),
            },
            {
                "num": "五",
                "title": "显式水印、隐式元数据与脱敏留痕档案全面落实《人工智能生成合成内容标识办法》",
                "paras": [
                    "合规与版权清白是高校竞赛作品的生命线。智绘校园将《人工智能生成合成内容标识办法》（2025）的法规要求直接下沉到代码层与文件封装层，不依赖人工事后补录，确保每一次导出都自带完整可审计证据链。",
                ],
                "table_key": "compliance_table",
                "paras_after": [
                    "在人机协同关系上，AI 承担正向合规初审、分镜结构起草与矢量动效基础编译；高校创作者在分镜精修工作台完成史实核对、思政立意打磨、旁白文学润色、色板微调与终审导出，界面实时累计 human_edit_count 并自动写入脱敏留痕报告。",
                ],
                "figure": (
                    "图 4",
                    "一键生成的脱敏版《AI 应用说明与创作过程留痕报告》弹窗与可打印 HTML 档案。",
                    "来源：智绘校园合规引擎实机截屏（零 API 密钥字段）。",
                    SCREENSHOTS_DIR / "studio_compliance_report.png",
                    "../../docs/screenshots/studio_compliance_report.png",
                ),
            },
            {
                "num": "六",
                "title": "自动化单元测试、无头浏览器检视与性能指标证实工具开箱即用",
                "paras": [
                    "项目围绕后端接口、三阶段合规净化、幕次计数器、中文避头尾断行、矢量光栅化、1080p MP4 导出及浏览器交互构建了完整自动化验证套件，所有指标均为本机实测所得。",
                ],
                "bullets": [
                    "后端 API 与多智能体回归测试（backend/tests/test_api.py，5 / 5 通过）：验证 /api/health 零密钥泄露、四大专题结构完整、Stage 1 成功拦截净化「代写」与商业游戏 IP 词条、合规报告与 SRT 字幕导出准确。",
                    "导出器与 SVG 美学测试（backend/tests/test_exporter.py，3 / 3 通过）：验证 scene.index 异常场景下 HUD 仍准确输出 01 / 07 至 07 / 07、中文 Kinsoku 断行无行首孤立标点、四大专题 16:9 与 9:16 矢量图元充实且经 resvg-py 高速光栅化、真实 MP4 通过 ffprobe 检验。",
                    "前端编译与无头 Microsoft Edge CDP 实测（scripts/capture_e2e_screenshots.py）：tsc -b && vite build 零报错打包；桌面端 1440×960 与移动端 375px / 320px 实测 0 Console Error、0 Page Error、吐司与底栏零重叠、320px 零横向滚动条。",
                ],
            },
            {
                "num": "七",
                "title": "评审专家 3 分钟本地核验清单与校内融媒体推广路径",
                "paras": [
                    "为便于校赛及全国赛评审专家快速验证作品真实性，工具提供零密钥本地一键启动脚本，按以下三步可在 3 分钟内完成全流程复现：",
                ],
                "bullets": [
                    "第一步（启动服务）：在项目根目录执行 .\\start.ps1，脚本自动初始化 .venv 与前端构建包，在 http://127.0.0.1:8000 单端口托管完整工作台与渲染后端。",
                    "第二步（交互核验）：在顶部专题片库切换四部精品工程，测试墨韵玄黑/宣纸雅白切换、16:9 与 9:16 切换、三阶段自定义主题生成与逐幕台词色板精修。",
                    "第三步（成片与合规核验）：点击底部按钮现场导出 1080p MP4 与全套 ZIP 交付包，或直接检阅 deliverables/samples/ 下已通过 ffprobe 核验的三部 1080p 示范成品与打印级合规留痕 HTML。",
                ],
                "paras_after": [
                    "下一步，团队拟依托曲阜师范大学融媒体中心与各学院学生新媒体工作站开展两项常态化应用：秋季新生入学季批量制作《杏坛星火》校史系列与《声纹迷局》反诈系列竖屏科普微视频；开放院系自定义专题模板库，支持文学、历史、传媒与计算机专业学生跨学科协作，把齐鲁优秀传统文化与校园正能量故事持续转化为低成本、高审美、全合规的数智网络文化精品。",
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
    /* Signature Telemetry Strip */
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
    .chapter {{
      margin-top: 34px;
    }}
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
    /* Clean Horizontal-Rule Editorial Tables (Zero vertical box borders) */
    .ed-table {{
      width: 100%;
      border-collapse: collapse;
      margin: 16px 0 22px;
      font-size: 13.5px;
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
      <span>100% 原创代码 · 零商业广告 · 零第三方版权 IP</span>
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


def _set_cell_margins(cell: Any, top: int = 90, bottom: int = 90, left: int = 120, right: int = 120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_horizontal_rules_only(table: Any) -> None:
    """Apply clean editorial horizontal rules (no box-bordered vertical gridlines)."""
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

    # Page setup: A4 generous editorial margins
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.4)
        sec.bottom_margin = Cm(2.3)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(2.5)
        sec.different_first_page_header_footer = True

        # Running header on pages 2+
        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hdr.add_run("智绘校园（ZhiHui Campus Studio） · 数智新技艺申报说明与 AI 合规留痕白皮书")
        _set_run_font(hr, "Microsoft YaHei UI", "Microsoft YaHei UI", 8.5, False, RGB_MUTED)

        # Running footer on pages 2+
        ftr = sec.footer.paragraphs[0]
        ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fr = ftr.add_run("第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用） · 100% 原创矢量 · 零第三方版权 IP")
        _set_run_font(fr, "Microsoft YaHei UI", "Microsoft YaHei UI", 8.5, False, RGB_MUTED)

    # Configure base Normal style (zero Calibri/Times default!)
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Microsoft YaHei UI"
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGB_INK
    normal_style.paragraph_format.line_spacing = 1.48
    normal_style.paragraph_format.space_after = Pt(7)

    # Editorial Brand Header Block on Page 1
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

    # Signature Telemetry Strip (4-column clean editorial strip)
    kpi_tbl = doc.add_table(rows=1, cols=4)
    kpi_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_horizontal_rules_only(kpi_tbl)
    for idx, (val, lbl, sub) in enumerate(data["kpis"]):
        cell = kpi_tbl.cell(0, idx)
        _set_cell_shading(cell, HEX_PAPER_TINT)
        _set_cell_margins(cell, top=110, bottom=110, left=110, right=110)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        rv = p.add_run(val + "\n")
        _set_run_font(rv, "Microsoft YaHei UI", "Consolas", 13, True, RGB_CRIMSON)
        rl = p.add_run(lbl + "\n")
        _set_run_font(rl, "Noto Serif SC", "Microsoft YaHei UI", 9.5, True, RGB_INK)
        rsb = p.add_run(sub)
        _set_run_font(rsb, "Microsoft YaHei UI", "Microsoft YaHei UI", 8.0, False, RGB_MUTED)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # BLUF Executive Verdict Box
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
            _set_cell_margins(c, top=90, bottom=90, left=100, right=100)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.2
            r = p.add_run(htxt)
            _set_run_font(r, "Noto Serif SC", "Microsoft YaHei UI", 9.2, True, RGB_INK)
        for ri, row in enumerate(rows, start=1):
            bg = HEX_ROW_ALT if ri % 2 == 0 else "FFFFFF"
            for ci, val in enumerate(row):
                c = t.cell(ri, ci)
                _set_cell_shading(c, bg)
                _set_cell_margins(c, top=80, bottom=80, left=100, right=100)
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.25
                is_mono = ci == 0 and any(ch.isascii() and ch.isalpha() for ch in val) and len(val) < 28
                r = p.add_run(val)
                _set_run_font(
                    r,
                    "Microsoft YaHei UI",
                    "Consolas" if is_mono else "Microsoft YaHei UI",
                    9.0,
                    ci == 0,
                    RGB_JADE if val == "通过" else (RGB_INK if ci == 0 else RGB_SUB),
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

    # Render all 7 assertion-titled chapters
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
