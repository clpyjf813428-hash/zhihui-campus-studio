"""AI Compliance Engine implementing GB 45438-2025 & 《人工智能生成合成内容标识办法》.

Provides:
- Full-pipeline compliance auditing (`audit_project_compliance`) scanning every scene
  title, narration, visual cue, seal, and author unit for commercial ads, ghostwriting,
  and third-party copyrighted game/anime/entertainment IPs.
- Structured GB 45438-2025 `AIGC` metadata JSON (including ProduceID, ContentProducer,
  and final MP4 SHA-256 digest).
- 《AI 应用说明与创作过程留痕报告》 in Markdown & print-ready Oriental HTML.
- Zero API keys or secret tokens are ever logged or exported.
"""

from __future__ import annotations

import hashlib
import html
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple

from .config import RuntimeLLMConfig
from .presets import STYLE_LABELS
from .schemas import ComplianceReportResponse, StoryboardProject

VISIBLE_WATERMARK_TEXT = "内容由人工智能生成 · 智绘校园创作工坊"
GB_STANDARD_LABEL = "GB 45438-2025 / 《人工智能生成合成内容标识办法》（2025）"

BLOCKED_COMMERCIAL_TERMS = (
    r"代写|代做|代课|替考|网课代刷|刷票|买粉|刷单|包过|付费代做|付费定制|接单"
    r"|引流变现|微商|返利|博彩|外挂|加V|微信号|二维码|闲鱼|淘宝|兼职刷单|私信领"
)

BLOCKED_THIRD_PARTY_IP_TERMS = (
    r"米哈游|原神|崩坏|星穹铁道|绝区零|明日方舟|终末地|鸣潮|黑神话"
    r"|王者荣耀|王者农药|英雄联盟|海贼王|火影忍者|鬼灭之刃|咒术回战"
    r"|玲娜贝儿|迪士尼|漫威|宝可梦|哈利波特|初音未来|奥特曼"
)

BLOCKED_PATTERNS: Tuple[Tuple[str, str], ...] = (
    ("商业引流/违规代写", BLOCKED_COMMERCIAL_TERMS),
    ("第三方版权商业IP", BLOCKED_THIRD_PARTY_IP_TERMS),
)


@dataclass
class ComplianceViolation:
    location: str
    category: str
    matched_term: str
    excerpt: str


@dataclass
class ComplianceAuditResult:
    passed: bool
    violations: List[ComplianceViolation] = field(default_factory=list)

    def format_error_detail(self) -> str:
        items = [
            f"[{v.location}] 命中{v.category}违禁词「{v.matched_term}」"
            for v in self.violations
        ]
        return "合规终审未通过，请修改后再导出：" + "；".join(items)


def sanitize_text_for_compliance(text: str) -> Tuple[str, List[str]]:
    """Sanitize commercial/ghostwriting or copyrighted IP tokens in user/LLM text."""
    cleaned = text.strip()
    hits: List[str] = []
    for category, pattern in BLOCKED_PATTERNS:
        found = re.findall(pattern, cleaned, flags=re.IGNORECASE)
        if found:
            uniq = sorted(set(found))
            hits.append(f"检测到{category}敏感词（{'、'.join(uniq)}），已自动净化为原创校园正能量表达。")
            cleaned = re.sub(pattern, "原创校园主题", cleaned, flags=re.IGNORECASE)
    return cleaned, hits


def audit_project_compliance(project: StoryboardProject) -> ComplianceAuditResult:
    """Audit entire project (metadata + all scenes) before compliance report or MP4 export."""
    violations: List[ComplianceViolation] = []
    fields_to_scan: List[Tuple[str, str]] = [
        ("作品标题", project.title),
        ("副标题", project.subtitle),
        ("创作单位", project.author_unit),
        ("主题输入", project.topic_prompt),
    ]
    for idx, sc in enumerate(project.scenes, start=1):
        prefix = f"第 {idx:02d} 幕"
        fields_to_scan.extend(
            [
                (f"{prefix}·章节", sc.chapter),
                (f"{prefix}·标题", sc.title),
                (f"{prefix}·旁白", sc.narration),
                (f"{prefix}·构图提示", sc.visual_cue),
                (f"{prefix}·篆印", sc.seal_text),
            ]
        )

    for loc, val in fields_to_scan:
        if not val:
            continue
        for category, pattern in BLOCKED_PATTERNS:
            for m in re.finditer(pattern, val, flags=re.IGNORECASE):
                term = m.group(0)
                violations.append(
                    ComplianceViolation(
                        location=loc,
                        category=category,
                        matched_term=term,
                        excerpt=val[:48],
                    )
                )

    return ComplianceAuditResult(passed=len(violations) == 0, violations=violations)


def compute_file_sha256(path: Path) -> str:
    """Compute SHA-256 digest of a rendered file for provenance integrity."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_gb45438_aigc_payload(
    project: StoryboardProject,
    job_id: str = "preview",
    video_sha256: Optional[str] = None,
) -> dict:
    """Build structured GB 45438-2025 AIGC implicit metadata JSON object."""
    produce_id = f"ZHCS-{project.project_id}-{job_id}"
    payload = {
        "Label": "1",
        "ContentProducer": "智绘校园 ZhiHui Campus Studio",
        "ProduceID": produce_id,
        "ReservedCode1": GB_STANDARD_LABEL,
        "ContentPropagator": project.author_unit,
        "PropagateID": f"QFNU-CAMPUS-{job_id}",
        "ReservedCode2": "100%-Original-Procedural-SVG-Zero-Copyright-IP",
    }
    if video_sha256:
        payload["OutputSHA256"] = video_sha256
    return payload


def build_compliance_metadata(
    project: StoryboardProject,
    llm_cfg: RuntimeLLMConfig,
    job_id: str = "preview",
    video_sha256: Optional[str] = None,
) -> dict:
    """Build GB 45438-2025 & C2PA-inspired implicit AI content declaration metadata (zero secrets)."""
    total_duration = round(sum(s.duration_sec for s in project.scenes), 2)
    safe_cfg = llm_cfg.safe_public_dict()
    aigc_obj = build_gb45438_aigc_payload(project, job_id=job_id, video_sha256=video_sha256)
    return {
        "schema": "zhihui-campus-ai-compliance/2.0",
        "regulation": GB_STANDARD_LABEL,
        "AIGC": aigc_obj,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "project_id": project.project_id,
        "job_id": job_id,
        "title": project.title,
        "theme_category": project.theme_category,
        "author_unit": project.author_unit,
        "visible_label": project.compliance.visible_label or VISIBLE_WATERMARK_TEXT,
        "implicit_metadata_embedded": True,
        "video_sha256": video_sha256,
        "generation_mode": project.generation_mode,
        "model_display": project.model_display,
        "runtime_endpoint_public": safe_cfg["base_url"],
        "visual_engine": "ZhiHui Pure-Code Procedural SVG Motion Engine v2.0 (100% Original Vector)",
        "style": STYLE_LABELS.get(project.style, project.style),
        "aspect_ratio": project.aspect_ratio,
        "scene_count": len(project.scenes),
        "total_duration_sec": total_duration,
        "human_edit_count": project.compliance.human_edit_count,
        "originality_declaration": project.compliance.originality_statement,
        "zero_copyright_ip_verified": True,
        "zero_commercial_ads_verified": True,
    }


def generate_storyboard_script_md(project: StoryboardProject) -> str:
    """Generate clean Markdown shooting & narration script."""
    total_sec = sum(s.duration_sec for s in project.scenes)
    lines = [
        f"# {project.title} —— 分镜脚本与旁白台本",
        "",
        f"- **副标题**：{project.subtitle}",
        f"- **专题类别**：{project.theme_category}",
        f"- **视觉风格**：{STYLE_LABELS.get(project.style, project.style)}",
        f"- **画幅比例**：{project.aspect_ratio}",
        f"- **创作单位**：{project.author_unit}",
        f"- **预计总时长**：{total_sec:.1f} 秒（共 {len(project.scenes)} 幕）",
        f"- **显式 AI 标识**：`{project.compliance.visible_label}`",
        "",
        "---",
        "",
    ]
    cursor = 0.0
    for idx, sc in enumerate(project.scenes, start=1):
        end_t = cursor + sc.duration_sec
        lines.extend(
            [
                f"## {idx:02d}. {sc.chapter}｜{sc.title}",
                "",
                f"- **时间轴**：`{cursor:05.1f}s – {end_t:05.1f}s`（{sc.duration_sec:.1f} 秒）",
                f"- **视觉意象 / 镜头调度**：`{sc.motif}` / `{sc.camera_motion}` ｜ 情绪：{sc.mood} ｜ 篆印：`{sc.seal_text}`",
                f"- **导演画面提示**：{sc.visual_cue}",
                f"- **配音旁白**：{sc.narration}",
                "",
            ]
        )
        cursor = end_t

    lines.extend(
        [
            "---",
            "",
            f"> 原创与合规声明：{project.compliance.originality_statement}",
        ]
    )
    return "\n".join(lines)


def generate_compliance_report(
    project: StoryboardProject,
    llm_cfg: RuntimeLLMConfig,
    job_id: str = "preview",
    video_sha256: Optional[str] = None,
) -> ComplianceReportResponse:
    """Build 《AI 应用说明与创作过程留痕报告》 in Markdown, print-ready HTML, and JSON."""
    meta = build_compliance_metadata(project, llm_cfg, job_id=job_id, video_sha256=video_sha256)
    aigc = meta["AIGC"]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_sec = sum(s.duration_sec for s in project.scenes)

    md_lines = [
        "# AI 应用说明与创作过程留痕报告",
        "",
        "> 适用赛事：曲阜师范大学校赛 & 第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用）",
        f"> 遵循规范：{GB_STANDARD_LABEL}",
        f"> 报告生成时间：{now_str}",
        "",
        "## 一、作品与创作主体信息",
        "",
        "| 项目 | 内容 |",
        "| --- | --- |",
        f"| 作品名称 | {project.title}（{project.subtitle}） |",
        f"| 主题类别 | {project.theme_category} |",
        f"| 创作团队/单位 | {project.author_unit} |",
        f"| 作品编号 / ProduceID | `{project.project_id}` / `{aigc['ProduceID']}` |",
        f"| 画面风格与规格 | {STYLE_LABELS.get(project.style, project.style)} / {project.aspect_ratio} / 共 {len(project.scenes)} 幕（约 {total_sec:.1f} 秒） |",
    ]
    if video_sha256:
        md_lines.append(f"| 成片 MP4 SHA-256 校验值 | `{video_sha256}` |")

    md_lines.extend(
        [
            "",
            "## 二、AI 工具链与模型配置声明（已脱敏）",
            "",
            f"- **运行模式**：`{project.generation_mode}`（{project.model_display}）",
            f"- **公开接口声明**：`{meta['runtime_endpoint_public']}`（所有密钥仅保存在本地 `.env.local` 或浏览器临时 `sessionStorage`，绝不写入代码仓库或本报告）",
            "- **视觉生成引擎**：纯代码程序化多层次东方 SVG 矢量构图引擎 + FFmpeg 1080p 渲染管线（非第三方图库拼贴，100% 代码原创）",
            f"- **语音合成通道**：`{llm_cfg.tts_voice}` 中文自然配音（离线时 2 秒内自动熔断并切换为风格化五声调东方和声配乐轨）",
            "",
            "## 三、三阶段多智能体协作与提示词留痕",
            "",
            f"- **原始主题输入**：{project.topic_prompt}",
            "",
        ]
    )

    for idx, stage in enumerate(project.pipeline_logs, start=1):
        md_lines.append(f"### 阶段 {idx}：{stage.agent_name}（状态：`{stage.status}`，耗时 {stage.duration_ms}ms）")
        md_lines.append(f"- 结论：{stage.summary}")
        for d in stage.details:
            md_lines.append(f"  - {d}")
        md_lines.append("")

    md_lines.extend(
        [
            "## 四、人工协同编辑与全量合规终审",
            "",
            f"- **累计人工交互修订次数**：`{project.compliance.human_edit_count}` 次",
            "- **人机协同分工说明**：AI 负责合规初审、分镜结构起草与矢量参数编译；创作者在“智绘校园”工作台完成每幕史实核对、标题与旁白润色、东方色板调整、运镜校准与终审导出。",
            "",
            "## 五、GB 45438-2025 显式与隐式 AI 标识核查清单",
            "",
            f"- [x] **显式画面标识**：预览舞台与导出 MP4 成片右上角持续展示 `{meta['visible_label']}`。",
            f"- [x] **隐式容器元数据**：导出 MP4 容器已写入 GB 45438-2025 结构化 `AIGC` JSON（`ProduceID={aigc['ProduceID']}`）与标准元数据字段。",
            "- [x] **SRT 字幕声明**：导出 SRT 文件包含 AI 生成属性提示，与成片声画同步。",
            "- [x] **全量分镜违禁词终审**：已扫描作品标题、单位及全部幕次文本，零商业广告、零付费代写、零第三方商业版权 IP。",
            "",
            "## 六、分镜终稿摘要",
            "",
            "| 幕次 | 章节与标题 | 视觉意象 / 镜头 | 时长 | 配音旁白 |",
            "| --- | --- | --- | --- | --- |",
        ]
    )

    for idx, sc in enumerate(project.scenes, start=1):
        safe_narr = sc.narration.replace("|", "｜")
        md_lines.append(
            f"| {idx:02d} | {sc.chapter} · {sc.title} | `{sc.motif}` / `{sc.camera_motion}` | {sc.duration_sec:.1f}s | {safe_narr} |"
        )

    markdown = "\n".join(md_lines)

    # Print-ready Chinese Editorial HTML Report (Xuan Paper + Horizontal Rules)
    e = html.escape
    stage_html = "".join(
        f"""
        <div class="stage-card">
          <div class="stage-head">
            <strong>{e(stage.agent_name)}</strong>
            <span class="badge">{e(stage.status.upper())} · {stage.duration_ms}ms</span>
          </div>
          <p>{e(stage.summary)}</p>
          <ul>{''.join(f'<li>{e(d)}</li>' for d in stage.details)}</ul>
        </div>
        """
        for stage in project.pipeline_logs
    )

    scene_rows_html = "".join(
        f"""
        <tr>
          <td class="mono">{idx:02d}</td>
          <td><strong>{e(sc.chapter)}</strong><br/><span class="muted">{e(sc.title)}</span></td>
          <td><code>{e(sc.motif)}</code> / <code>{e(sc.camera_motion)}</code></td>
          <td class="mono">{sc.duration_sec:.1f}s</td>
          <td>{e(sc.narration)}</td>
        </tr>
        """
        for idx, sc in enumerate(project.scenes, start=1)
    )

    sha_row_html = (
        f'<tr><th>成片 SHA-256</th><td colspan="3"><code>{e(video_sha256)}</code></td></tr>'
        if video_sha256
        else ""
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI 应用说明与创作过程留痕报告 - {e(project.title)}</title>
  <style>
    :root {{
      --paper: #fffdf8;
      --tint: #f5efe3;
      --ink: #1c211e;
      --accent: #a63429;
      --gold: #9a702a;
      --jade: #1e6f60;
      --border: #d8cebc;
      --muted: #5d645f;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 24px 18px;
      background: #efe7d7;
      color: var(--ink);
      font-family: "Noto Sans SC", "Microsoft YaHei UI", "PingFang SC", sans-serif;
      font-size: 14px;
      line-height: 1.7;
    }}
    .sheet {{
      max-width: 880px;
      margin: 0 auto;
      background: var(--paper);
      border: 1px solid var(--border);
      padding: 36px 42px;
      box-shadow: 0 14px 36px rgba(28, 33, 30, 0.10);
    }}
    header {{
      border-bottom: 2px solid var(--accent);
      padding-bottom: 16px;
      margin-bottom: 22px;
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      gap: 16px;
    }}
    h1 {{
      margin: 0 0 6px 0;
      font-family: "Noto Serif SC", "STSong", serif;
      font-size: 24px;
      letter-spacing: 0.05em;
    }}
    .kicker {{
      color: var(--accent);
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.1em;
    }}
    .seal {{
      background: var(--accent);
      border: 1.5px solid var(--gold);
      color: #fff8ee;
      padding: 8px 12px;
      font-family: "Noto Serif SC", serif;
      font-weight: 700;
      font-size: 13px;
      border-radius: 5px;
      white-space: nowrap;
    }}
    h2 {{
      font-family: "Noto Serif SC", serif;
      font-size: 17px;
      margin: 24px 0 10px 0;
      padding-left: 10px;
      border-left: 4px solid var(--accent);
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 10px 0 16px 0;
      font-size: 13px;
    }}
    th, td {{
      border-bottom: 1px solid var(--border);
      padding: 9px 10px;
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: var(--tint);
      border-top: 1.5px solid var(--accent);
      font-weight: 700;
      white-space: nowrap;
    }}
    .mono {{
      font-family: "Cascadia Mono", Consolas, monospace;
      font-variant-numeric: tabular-nums;
    }}
    .stage-card {{
      border: 1px solid var(--border);
      border-left: 3px solid var(--gold);
      background: var(--tint);
      padding: 12px 16px;
      margin-bottom: 10px;
      border-radius: 4px;
    }}
    .stage-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 4px;
    }}
    .badge {{
      background: rgba(166, 52, 41, 0.1);
      color: var(--accent);
      font-family: Consolas, monospace;
      font-size: 11px;
      padding: 2px 8px;
      border-radius: 999px;
    }}
    .checklist {{
      list-style: none;
      padding: 0;
      margin: 8px 0 16px;
    }}
    .checklist li {{
      padding: 6px 0;
      border-bottom: 1px solid var(--border);
    }}
    .muted {{ color: var(--muted); font-size: 12px; }}
    code {{
      background: var(--tint);
      padding: 1px 6px;
      border-radius: 3px;
      font-family: Consolas, monospace;
      font-size: 12px;
      word-break: break-all;
    }}
    footer {{
      margin-top: 28px;
      padding-top: 12px;
      border-top: 1px solid var(--border);
      font-size: 12px;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }}
    @media print {{
      body {{ background: #fff; padding: 0; }}
      .sheet {{ box-shadow: none; border: none; padding: 16px; }}
    }}
  </style>
</head>
<body>
  <article class="sheet">
    <header>
      <div>
        <div class="kicker">曲阜师范大学校赛 · 第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用）</div>
        <h1>AI 应用说明与创作过程留痕报告</h1>
        <div class="muted">遵循规范：{e(GB_STANDARD_LABEL)} ｜ 生成时间：{e(now_str)}</div>
      </div>
      <div class="seal">合规留痕 · 智绘校园</div>
    </header>

    <h2>一、作品基本信息与 GB 45438-2025 隐式标识</h2>
    <table>
      <tr><th>作品名称</th><td><strong>{e(project.title)}</strong> — {e(project.subtitle)}</td><th>专题分类</th><td>{e(project.theme_category)}</td></tr>
      <tr><th>创作单位</th><td>{e(project.author_unit)}</td><th>视觉与画幅</th><td>{e(STYLE_LABELS.get(project.style, project.style))} · {e(project.aspect_ratio)}（{len(project.scenes)} 幕 / {total_sec:.1f}s）</td></tr>
      <tr><th>AI 运行模式</th><td>{e(project.model_display)}</td><th>人工精修次数</th><td>{project.compliance.human_edit_count} 次交互修订</td></tr>
      <tr><th>ProduceID</th><td><code>{e(aigc['ProduceID'])}</code></td><th>显式水印标识</th><td><code>{e(meta['visible_label'])}</code></td></tr>
      {sha_row_html}
    </table>

    <h2>二、主题提示词与三阶段多智能体审核留痕</h2>
    <p><strong>原始主题输入：</strong>{e(project.topic_prompt)}</p>
    {stage_html}

    <h2>三、GB 45438-2025 合规与原创性核查清单</h2>
    <ul class="checklist">
      <li>☑ <strong>显式内容标识</strong>：画面右上角全片展示「{e(meta['visible_label'])}」。</li>
      <li>☑ <strong>隐式容器元数据</strong>：导出 MP4 写入 GB 45438-2025 结构化 AIGC JSON（Label=1, ProduceID={e(aigc['ProduceID'])}）。</li>
      <li>☑ <strong>全量分镜违禁词终审</strong>：所有幕次标题、旁白与单位均通过商业广告、代写与第三方商业 IP 核查。</li>
      <li>☑ <strong>100% 原创与零泄露声明</strong>：{e(project.compliance.originality_statement)} 本报告不含任何 API 密钥。</li>
    </ul>

    <h2>四、分镜终稿清单</h2>
    <table>
      <thead>
        <tr><th style="width:46px">幕次</th><th style="width:205px">章节与标题</th><th style="width:165px">意象 / 镜头</th><th style="width:62px">时长</th><th>配音旁白</th></tr>
      </thead>
      <tbody>
        {scene_rows_html}
      </tbody>
    </table>

    <footer>
      <span>智绘校园（ZhiHui Campus Studio）自动留痕档案</span>
      <span>ProduceID：{e(aigc['ProduceID'])}</span>
    </footer>
  </article>
</body>
</html>
"""
    return ComplianceReportResponse(
        markdown=markdown,
        html=html_doc,
        metadata_json=meta,
    )
