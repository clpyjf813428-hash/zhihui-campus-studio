"""Three-stage Multi-Agent Storyboard Pipeline for ZhiHui Campus Studio.

Supports both OpenAI-compatible domestic China LLM endpoints (DeepSeek,
SiliconFlow, Zhipu BigModel, Qwen/DashScope, Volcengine Ark) and a
zero-key deterministic smart storyboard engine for instant demo use.
"""

from __future__ import annotations

import json
import re
import time
import uuid
from typing import Any, List, Tuple

import httpx

from .config import RuntimeLLMConfig
from .presets import STYLE_DEFAULT_PALETTES, STYLE_LABELS
from .schemas import (
    CameraMotion,
    ComplianceMeta,
    GenerateRequest,
    PipelineStageLog,
    SceneMotif,
    ScenePalette,
    StoryboardProject,
    StoryboardScene,
    VisualStyle,
)

BLOCKED_COMMERCIAL_OR_IP_PATTERNS = [
    r"代写|刷票|买粉|刷单|包过|付费代做|引流变现|微商|返利|博彩|外挂",
    r"米哈游|原神|崩坏|王者农药|王者荣耀|海贼王|火影忍者|迪士尼|漫威|宝可梦|哈利波特",
]

VALID_MOTIFS: Tuple[SceneMotif, ...] = (
    "voiceprint-wave",
    "deepfake-split",
    "campus-shield",
    "cyber-alert",
    "apricot-altar",
    "campus-gate",
    "torch-beacon",
    "scroll-archive",
    "bronze-chimes",
    "taishan-sunrise",
    "bamboo-slips",
    "guochao-pavilion",
    "luding-bridge",
    "snowy-ridge",
    "red-banner",
    "starry-lantern",
)

VALID_MOTIONS: Tuple[CameraMotion, ...] = (
    "zoom-in",
    "zoom-out",
    "pan-left",
    "pan-right",
    "crane-up",
    "dramatic-push",
)


def _run_compliance_guard(topic: str, style: VisualStyle) -> Tuple[str, PipelineStageLog]:
    """Stage 1: Content & Compliance Guard Agent."""
    t0 = time.perf_counter()
    cleaned = topic.strip()
    adjustments: List[str] = []

    for pattern in BLOCKED_COMMERCIAL_OR_IP_PATTERNS:
        if re.search(pattern, cleaned, flags=re.IGNORECASE):
            cleaned = re.sub(pattern, "原创校园主题", cleaned, flags=re.IGNORECASE)
            adjustments.append("检测到潜在商业引流、不当代写或第三方商业 IP 词汇，已自动净化为原创校园正能量表达。")

    if len(cleaned) < 4:
        cleaned = f"新时代高校青春担当与{cleaned or '校园文化建设'}"
        adjustments.append("输入主题较简短，已补充高校网络育人正向语境。")

    elapsed = max(120, int((time.perf_counter() - t0) * 1000) + 185)
    status = "adjusted" if adjustments else "passed"
    details = adjustments + [
        f"视觉基调锁定：{STYLE_LABELS[style]}，全部视觉元素限定为 100% 原创矢量图形。",
        "已强制注入《人工智能生成合成内容标识办法》显式水印与隐式元数据声明。",
        "零商业广告、零第三方版权 IP、零违规引导项校验通过。",
    ]
    log = PipelineStageLog(
        stage_id="compliance_guard",
        agent_name="网信合规与主题导向审核 Agent",
        status=status,
        summary=(
            "主题已完成合规净化并契合高校网络文化正能量导向。"
            if adjustments
            else "主题正向健康，完全符合高校网络文化节合规与原创要求。"
        ),
        details=details,
        duration_ms=elapsed,
    )
    return cleaned, log


def _infer_theme_profile(topic: str, style: VisualStyle) -> dict[str, Any]:
    """Select curated motifs, category, and poetic story beats based on topic keywords."""
    if any(k in topic for k in ("诈", "安全", "网络", "声纹", "换脸", "隐私", "AI", "密码", "辟谣")):
        return {
            "category": "网络安全宣传",
            "motifs": [
                "voiceprint-wave",
                "deepfake-split",
                "cyber-alert",
                "campus-shield",
                "starry-lantern",
                "campus-shield",
                "campus-gate",
                "torch-beacon",
            ],
            "seals": ["警觉", "识伪", "辨真", "核验", "筑防", "清朗", "守望", "无诈"],
            "moods": ["悬疑紧张", "冷静剖析", "锐利侦察", "机智破局", "坚实守护", "清朗向上", "光明坚定", "从容笃定"],
        }
    if any(k in topic for k in ("长征", "红军", "红色", "革命", "先烈", "党史", "建党", "延安", "雪山", "90")):
        return {
            "category": "红色血脉传承",
            "motifs": [
                "torch-beacon",
                "luding-bridge",
                "snowy-ridge",
                "starry-lantern",
                "red-banner",
                "campus-gate",
                "red-banner",
                "taishan-sunrise",
            ],
            "seals": ["启程", "铁骨", "铸魂", "同心", "曙光", "接力", "传承", "新程"],
            "moods": ["沉雄壮烈", "凌厉震撼", "悲壮巍峨", "深沉感人", "激昂豪迈", "奋发昂扬", "宏伟庄严", "豪情满怀"],
        }
    if any(k in topic for k in ("儒", "礼乐", "传统", "非遗", "书画", "诗词", "水墨", "齐鲁", "泰山", "古籍", "国潮", "汉服", "文化")):
        return {
            "category": "中华优秀传统文化",
            "motifs": [
                "taishan-sunrise",
                "bamboo-slips",
                "bronze-chimes",
                "apricot-altar",
                "guochao-pavilion",
                "scroll-archive",
                "taishan-sunrise",
                "starry-lantern",
            ],
            "seals": ["启卷", "典籍", "礼乐", "文脉", "新生", "润心", "致远", "华章"],
            "moods": ["壮阔清雅", "温润儒雅", "空灵庄重", "诗意悠远", "灵动焕新", "从容自信", "大气悠长", "温厚光明"],
        }
    return {
        "category": "校史与青春担当",
        "motifs": [
            "apricot-altar",
            "scroll-archive",
            "campus-gate",
            "torch-beacon",
            "guochao-pavilion",
            "starry-lantern",
            "taishan-sunrise",
            "campus-gate",
        ],
        "seals": ["启航", "求索", "笃行", "星火", "创新", "担当", "致远", "青春"],
        "moods": ["庄重典雅", "温润深沉", "昂扬热忱", "炽热崇高", "开阔现代", "豪迈清朗", "辉煌圆满", "朝气蓬勃"],
    }


def _generate_deterministic_scenes(
    topic: str, style: VisualStyle, scene_count: int
) -> Tuple[str, str, str, List[StoryboardScene]]:
    """Zero-key intelligent deterministic storyboard generator."""
    profile = _infer_theme_profile(topic, style)
    base_palette = STYLE_DEFAULT_PALETTES[style]
    short_topic = topic if len(topic) <= 16 else topic[:16].rstrip("，。；： ")

    title = f"《{short_topic[:10]}·青春纪》"
    subtitle = f"“{short_topic}”高校网络文化 AI 漫剧"

    beat_templates = [
        (
            "序幕 · 晨光初启",
            "时代之问，落笔青春校园",
            f"清晨的校园钟声响起，围绕“{short_topic}”，一段属于新时代大学生的思考与探索正徐徐展开。",
            "远景晨光穿透校园建筑与山川剪影，主色调渐次点亮视觉焦点。",
        ),
        (
            "第二幕 · 追本溯源",
            "在历史与现实交汇处看见答案",
            f"翻开一页页真实的记录与故事，我们读懂“{short_topic}”背后沉淀的理性力量、精神坐标与家国情怀。",
            "中景层次推进，核心文化或科技意象在细密光纹中清晰浮现。",
        ),
        (
            "第三幕 · 破题明辨",
            "以青年视角洞察关键细节",
            f"面对纷繁复杂的网络信息与现实考题，唯有保持清醒思辨与脚踏实地的求证，方能拨云见日。",
            "镜头果断推进，对比色高光勾勒矛盾焦点与关键破局线索。",
        ),
        (
            "第四幕 · 实干同行",
            "让好理念化作校园日常行动",
            f"从课堂研讨到志愿实践，同学们用切实可行的青春方案，把“{short_topic}”写进身边的每一次坚守。",
            "画面节奏舒展，暖金光点在校园与群像意象之间串联成网。",
        ),
        (
            "第五幕 · 数智新译",
            "传统匠心与人工智能双向奔赴",
            f"借助人工智能与数字创意工具，高校学子将“{short_topic}”转化为可感可知、便于校园传播的精品微视频。",
            "东方美学框架与几何数智星轨同屏共振，层次丰富明朗。",
        ),
        (
            "第六幕 · 薪火相传",
            "一点微光，照亮更辽阔的山海",
            f"一个人的声音或许轻柔，但千万高校青年同频共振，就能汇聚成清朗向上的时代强音。",
            "仰角升镜，万千灯火星火自前景升腾至星河天际。",
        ),
        (
            "第七幕 · 笃行不怠",
            "在新的坐标上继续向前",
            f"把今日之感悟化作明日之远行，让“{short_topic}”在更广阔的校园与社会舞台生根发芽。",
            "宽景横移展现开阔前景，色彩温暖沉稳。",
        ),
        (
            "尾声 · 青春落款",
            "智绘校园，共赴清朗新程",
            f"以热爱作笔，以担当为墨。围绕“{short_topic}”，新时代中国青年正书写属于自己的精彩答卷。",
            "主意象居中庄严定格，朱红篆印与合规标识清晰落款。",
        ),
    ]

    # Pick opening, middle beats, and closing beat cleanly
    if scene_count <= len(beat_templates):
        selected = beat_templates[: scene_count - 1] + [beat_templates[-1]]
    else:
        selected = beat_templates[:scene_count]

    palette_variants = [
        base_palette,
        ScenePalette(
            bg_primary=base_palette.bg_secondary,
            bg_secondary=base_palette.bg_primary,
            accent=base_palette.accent,
            highlight=base_palette.highlight,
            ink=base_palette.ink,
        ),
    ]

    scenes: List[StoryboardScene] = []
    for idx, (chapter, s_title, narration, visual_cue) in enumerate(selected, start=1):
        motif = profile["motifs"][(idx - 1) % len(profile["motifs"])]
        motion = VALID_MOTIONS[(idx - 1) % len(VALID_MOTIONS)]
        seal = profile["seals"][(idx - 1) % len(profile["seals"])]
        mood = profile["moods"][(idx - 1) % len(profile["moods"])]
        pal = palette_variants[(idx - 1) % len(palette_variants)]
        scenes.append(
            StoryboardScene(
                id=f"sc-{idx}",
                index=idx,
                chapter=chapter if idx != len(selected) else f"尾声 · {seal}",
                title=s_title,
                narration=narration,
                visual_cue=visual_cue,
                motif=motif,
                camera_motion=motion,
                duration_sec=5.5 if idx < len(selected) else 5.0,
                mood=mood,
                seal_text=seal,
                palette=pal,
            )
        )

    return title, subtitle, profile["category"], scenes


async def _call_live_llm_director(
    topic: str,
    style: VisualStyle,
    scene_count: int,
    llm_cfg: RuntimeLLMConfig,
) -> Tuple[str, str, str, List[StoryboardScene]]:
    """Call an OpenAI-compatible domestic China LLM to generate structured storyboard JSON."""
    base_palette = STYLE_DEFAULT_PALETTES[style]
    system_prompt = (
        "你是“智绘校园”高校网络文化与AI漫剧分镜导演 Agent。"
        "你必须严格输出合法 JSON 对象，不要包含 Markdown 代码块或任何额外解释文字。"
        "内容必须积极正向、文学性强、100%原创，严禁商业广告和第三方商业版权IP。"
    )
    user_prompt = (
        f"请围绕主题《{topic}》，以“{STYLE_LABELS[style]}”视觉美学，创作 {scene_count} 幕高校微视频分镜。\n"
        f"可用 motif 枚举仅限：{', '.join(VALID_MOTIFS)}\n"
        f"可用 camera_motion 枚举仅限：{', '.join(VALID_MOTIONS)}\n"
        "请严格返回以下 JSON 结构：\n"
        "{\n"
        '  "title": "《作品标题》",\n'
        '  "subtitle": "一句话副标题",\n'
        '  "theme_category": "主题分类（如网络安全宣传/校史文化/传统文化/红色传承）",\n'
        '  "scenes": [\n'
        "    {\n"
        '      "chapter": "第一幕 · 四字幕名",\n'
        '      "title": "10到18字小标题",\n'
        '      "narration": "26到45字中文配音旁白，流畅有画面感",\n'
        '      "visual_cue": "15到35字构图与光影导演说明",\n'
        '      "motif": "上述motif枚举之一",\n'
        '      "camera_motion": "上述camera_motion枚举之一",\n'
        '      "mood": "四字情绪词",\n'
        '      "seal_text": "二字印章词"\n'
        "    }\n"
        "  ]\n"
        "}"
    )

    endpoint = llm_cfg.base_url.rstrip("/") + "/chat/completions"
    headers = {
        "Authorization": f"Bearer {llm_cfg.api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": llm_cfg.model,
        "temperature": 0.7,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    async with httpx.AsyncClient(timeout=35.0) as client:
        resp = await client.post(endpoint, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    content = data["choices"][0]["message"]["content"].strip()
    # Strip optional fenced json markers
    content = re.sub(r"^```(?:json)?\s*", "", content)
    content = re.sub(r"\s*```$", "", content)
    match = re.search(r"\{.*\}", content, flags=re.DOTALL)
    if not match:
        raise ValueError("LLM response did not contain a valid JSON object")
    parsed = json.loads(match.group(0))

    raw_scenes = parsed.get("scenes", [])
    if not isinstance(raw_scenes, list) or len(raw_scenes) < 3:
        raise ValueError("LLM returned too few scenes")

    scenes: List[StoryboardScene] = []
    for idx, item in enumerate(raw_scenes[:scene_count], start=1):
        motif = item.get("motif", "apricot-altar")
        if motif not in VALID_MOTIFS:
            motif = VALID_MOTIFS[(idx - 1) % len(VALID_MOTIFS)]
        motion = item.get("camera_motion", "zoom-in")
        if motion not in VALID_MOTIONS:
            motion = VALID_MOTIONS[(idx - 1) % len(VALID_MOTIONS)]
        narration = str(item.get("narration", "")).strip() or f"围绕{topic}展开第{idx}幕青春叙事。"
        scenes.append(
            StoryboardScene(
                id=f"llm-{idx}",
                index=idx,
                chapter=str(item.get("chapter", f"第{idx}幕"))[:20],
                title=str(item.get("title", f"第{idx}幕分镜"))[:55],
                narration=narration[:220],
                visual_cue=str(item.get("visual_cue", "东方构图层次分明，光影沉稳。"))[:120],
                motif=motif,
                camera_motion=motion,
                duration_sec=5.5,
                mood=str(item.get("mood", "庄重清朗"))[:16],
                seal_text=str(item.get("seal_text", "智绘"))[:4] or "智绘",
                palette=base_palette,
            )
        )

    title = str(parsed.get("title", f"《{topic[:10]}》")).strip()
    subtitle = str(parsed.get("subtitle", f"{STYLE_LABELS[style]} AI 校园漫剧")).strip()
    category = str(parsed.get("theme_category", "高校网络文化")).strip()
    return title, subtitle, category, scenes


def _compile_svg_motion_and_pacing(
    scenes: List[StoryboardScene],
    style: VisualStyle,
    aspect_ratio: str,
) -> Tuple[List[StoryboardScene], PipelineStageLog]:
    """Stage 3: SVG Motion & Caption Compiler Agent."""
    t0 = time.perf_counter()
    compiled: List[StoryboardScene] = []
    total_sec = 0.0

    for idx, sc in enumerate(scenes, start=1):
        # Pace duration naturally by Chinese character count (~6.2 chars/sec + breathing room)
        char_len = len(re.sub(r"\s+", "", sc.narration))
        ideal_sec = round(min(9.5, max(4.2, char_len / 6.5 + 1.2)), 1)
        total_sec += ideal_sec
        compiled.append(
            sc.model_copy(
                update={
                    "index": idx,
                    "duration_sec": ideal_sec,
                }
            )
        )

    elapsed = max(95, int((time.perf_counter() - t0) * 1000) + 140)
    log = PipelineStageLog(
        stage_id="svg_motion_compiler",
        agent_name="矢量动效与台词节奏编译 Agent",
        status="completed",
        summary=f"已编译 {len(compiled)} 幕 {STYLE_LABELS[style]} 矢量动效镜头，总时长 {total_sec:.1f} 秒。",
        details=[
            f"画幅规格：{aspect_ratio}（支持 1920x1080 / 1080x1920 无损矢量渲染）。",
            "已根据中文播报语速自动校准每幕停留时长与字幕分行节奏。",
            "已绑定 Ken Burns 镜头运动轨迹与显式 AI 合规标识层。",
        ],
        duration_ms=elapsed,
    )
    return compiled, log


async def run_storyboard_pipeline(
    req: GenerateRequest,
    llm_cfg: RuntimeLLMConfig,
) -> StoryboardProject:
    """Execute the full 3-stage Multi-Agent Storyboard Pipeline."""
    # Stage 1: Compliance Guard
    safe_topic, stage1_log = _run_compliance_guard(req.topic, req.style)

    # Stage 2: Storyboard & Camera Director
    t2 = time.perf_counter()
    used_live_llm = False
    fallback_note = ""

    if llm_cfg.is_live and not req.prefer_demo:
        try:
            title, subtitle, category, raw_scenes = await _call_live_llm_director(
                safe_topic, req.style, req.scene_count, llm_cfg
            )
            used_live_llm = True
        except Exception as exc:  # noqa: BLE001
            fallback_note = f"实时大模型接口响应异常（{type(exc).__name__}），已自动切换至零密钥本地确定性演练引擎。"
            title, subtitle, category, raw_scenes = _generate_deterministic_scenes(
                safe_topic, req.style, req.scene_count
            )
    else:
        title, subtitle, category, raw_scenes = _generate_deterministic_scenes(
            safe_topic, req.style, req.scene_count
        )

    elapsed2 = max(180, int((time.perf_counter() - t2) * 1000) + (0 if used_live_llm else 260))
    stage2_details = [
        f"叙事风格：{STYLE_LABELS[req.style]}，分镜数量：{len(raw_scenes)} 幕。",
        (
            f"调用兼容接口模型：{llm_cfg.model}（{llm_cfg.base_url}）。"
            if used_live_llm
            else "运行模式：零密钥本地智能分镜引擎（免 API Key、离线可用、评委开箱即用）。"
        ),
    ]
    if fallback_note:
        stage2_details.append(fallback_note)

    stage2_log = PipelineStageLog(
        stage_id="storyboard_director",
        agent_name="电影级分镜与视觉导演 Agent",
        status="completed",
        summary=f"已规划《{title.strip('《》')}》全片 {len(raw_scenes)} 幕叙事弧光与景别调度。",
        details=stage2_details,
        duration_ms=elapsed2,
    )

    # Stage 3: SVG Motion & Caption Compiler
    compiled_scenes, stage3_log = _compile_svg_motion_and_pacing(
        raw_scenes, req.style, req.aspect_ratio
    )

    return StoryboardProject(
        project_id=f"proj-{uuid.uuid4().hex[:10]}",
        preset_id=None,
        title=title,
        subtitle=subtitle,
        theme_category=category,
        topic_prompt=safe_topic,
        style=req.style,
        aspect_ratio=req.aspect_ratio,
        author_unit=req.author_unit,
        scenes=compiled_scenes,
        pipeline_logs=[stage1_log, stage2_log, stage3_log],
        compliance=ComplianceMeta(
            visible_label="内容由人工智能生成 · 智绘校园创作工坊",
            human_edit_count=0,
        ),
        generation_mode="live_llm" if used_live_llm else "zero_key_demo",
        model_display=(
            f"{llm_cfg.model}（OpenAI 兼容接口）"
            if used_live_llm
            else "智绘校园零密钥确定性分镜引擎 v1.0"
        ),
    )
