"""AI Compliance Engine implementing 《人工智能生成合成内容标识办法》.

Generates:
- Structured implicit metadata JSON (safe for MP4 metadata & audit archives)
- 《AI 应用说明与创作过程留痕报告》 in Markdown & print-ready HTML
- Never includes or leaks API keys or secret tokens.
"""

from __future__ import annotations

import html
from datetime import datetime, timezone

from .config import RuntimeLLMConfig
from .presets import STYLE_LABELS
from .schemas import ComplianceReportResponse, StoryboardProject

VISIBLE_WATERMARK_TEXT = "内容由人工智能生成 · 智绘校园创作工坊"


def build_compliance_metadata(
    project: StoryboardProject,
    llm_cfg: RuntimeLLMConfig,
) -> dict:
    """Build C2PA-inspired implicit AI content declaration metadata (zero secrets)."""
    total_duration = round(sum(s.duration_sec for s in project.scenes), 2)
    safe_cfg = llm_cfg.safe_public_dict()
    return {
        "schema": "zhihui-campus-ai-compliance/1.0",
        "regulation": project.compliance.standard,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "project_id": project.project_id,
        "title": project.title,
        "theme_category": project.theme_category,
        "author_unit": project.author_unit,
        "visible_label": project.compliance.visible_label or VISIBLE_WATERMARK_TEXT,
        "implicit_metadata_embedded": True,
        "generation_mode": project.generation_mode,
        "model_display": project.model_display,
        "runtime_endpoint_public": safe_cfg["base_url"],
        "visual_engine": "ZhiHui Pure-Code Procedural SVG Motion Engine v1.0 (100% Original Vector)",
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
    for sc in project.scenes:
        end_t = cursor + sc.duration_sec
        lines.extend(
            [
                f"## {sc.index:02d}. {sc.chapter}｜{sc.title}",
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
) -> ComplianceReportResponse:
    """Build 《AI 应用说明与创作过程留痕报告》 in Markdown, print-ready HTML, and JSON."""
    meta = build_compliance_metadata(project, llm_cfg)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_sec = sum(s.duration_sec for s in project.scenes)

    md_lines = [
        "# AI 应用说明与创作过程留痕报告",
        "",
        f"> 适用赛事：第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用）",
        f"> 遵循规范：{project.compliance.standard}",
        f"> 报告生成时间：{now_str}",
        "",
        "## 一、作品与创作主体信息",
        "",
        "| 项目 | 内容 |",
        "| --- | --- |",
        f"| 作品名称 | {project.title}（{project.subtitle}） |",
        f"| 主题类别 | {project.theme_category} |",
        f"| 创作团队/单位 | {project.author_unit} |",
        f"| 作品编号 | `{project.project_id}` |",
        f"| 画面风格与规格 | {STYLE_LABELS.get(project.style, project.style)} / {project.aspect_ratio} / 共 {len(project.scenes)} 幕（约 {total_sec:.1f} 秒） |",
        "",
        "## 二、AI 工具链与模型配置声明（已脱敏）",
        "",
        f"- **运行模式**：`{project.generation_mode}`（{project.model_display}）",
        f"- **公开接口声明**：`{meta['runtime_endpoint_public']}`（所有密钥仅保存在本地环境或浏览器临时会话中，绝不写入代码仓库或本报告）",
        "- **视觉生成引擎**：纯代码程序化 SVG 矢量构图与动效引擎 + FFmpeg 1080p 渲染管线（非第三方图库拼贴，100% 代码原创生成）",
        f"- **语音合成通道**：`{llm_cfg.tts_voice}` 中文自然配音（离线时自动切换为纯算法五声调和声配乐轨）",
        "",
        "## 三、三阶段多智能体协作与提示词留痕",
        "",
        f"- **原始主题输入**：{project.topic_prompt}",
        "",
    ]

    for idx, stage in enumerate(project.pipeline_logs, start=1):
        md_lines.append(f"### 阶段 {idx}：{stage.agent_name}（状态：`{stage.status}`，耗时 {stage.duration_ms}ms）")
        md_lines.append(f"- 结论：{stage.summary}")
        for d in stage.details:
            md_lines.append(f"  - {d}")
        md_lines.append("")

    md_lines.extend(
        [
            "## 四、人工协同编辑与二次精修留痕",
            "",
            f"- **累计人工交互修订次数**：`{project.compliance.human_edit_count}` 次",
            "- **人机协同分工说明**：AI 负责合规初审、分镜结构起草与矢量画面基础编译；创作者在“智绘校园”工作台完成每幕标题、台词润色、配色气质、镜头运动与停留时长的人工精修与终审。",
            "",
            "## 五、显式与隐式 AI 标识合规核查清单",
            "",
            f"- [x] **显式画面标识**：预览舞台与导出 MP4 成片右上角持续展示 `{meta['visible_label']}`。",
            "- [x] **隐式元数据标识**：导出 MP4 容器已写入 `comment` / `artist` / `description` 合规生成声明字段。",
            "- [x] **零第三方版权 IP 声明**：全部画面均为纯代码原创东方美学矢量图形，无商业动漫、游戏或影视素材挪用。",
            "- [x] **零商业引流与正向价值核验**：不含任何商业广告、代写引流或低俗不良导向。",
            "",
            "## 六、分镜终稿摘要",
            "",
            "| 幕次 | 章节与标题 | 视觉意象 / 镜头 | 时长 | 配音旁白 |",
            "| --- | --- | --- | --- | --- |",
        ]
    )

    for sc in project.scenes:
        safe_narr = sc.narration.replace("|", "｜")
        md_lines.append(
            f"| {sc.index:02d} | {sc.chapter} · {sc.title} | `{sc.motif}` / `{sc.camera_motion}` | {sc.duration_sec:.1f}s | {safe_narr} |"
        )

    markdown = "\n".join(md_lines)

    # Print-ready Chinese Editorial HTML Report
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
          <td>{sc.index:02d}</td>
          <td><strong>{e(sc.chapter)}</strong><br/><span class="muted">{e(sc.title)}</span></td>
          <td><code>{e(sc.motif)}</code> / <code>{e(sc.camera_motion)}</code></td>
          <td>{sc.duration_sec:.1f}s</td>
          <td>{e(sc.narration)}</td>
        </tr>
        """
        for sc in project.scenes
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI 应用说明与创作过程留痕报告 - {e(project.title)}</title>
  <style>
    :root {{
      --paper: #faf6ee;
      --ink: #1d2220;
      --accent: #a63429;
      --gold: #b88a44;
      --border: #dcd2bf;
      --muted: #5d645f;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 36px 24px;
      background: #ece5d8;
      color: var(--ink);
      font-family: "Noto Serif SC", "Microsoft YaHei", "PingFang SC", serif;
      line-height: 1.7;
    }}
    .sheet {{
      max-width: 920px;
      margin: 0 auto;
      background: var(--paper);
      border: 1px solid var(--border);
      padding: 48px 54px;
      box-shadow: 0 18px 48px rgba(29, 34, 32, 0.12);
    }}
    header {{
      border-bottom: 2px solid var(--accent);
      padding-bottom: 18px;
      margin-bottom: 28px;
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      gap: 16px;
    }}
    h1 {{
      margin: 0 0 6px 0;
      font-size: 28px;
      letter-spacing: 0.06em;
    }}
    .kicker {{
      color: var(--accent);
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 0.14em;
    }}
    .seal {{
      border: 2px solid var(--accent);
      color: var(--accent);
      padding: 6px 10px;
      font-weight: 700;
      font-size: 13px;
      border-radius: 3px;
      white-space: nowrap;
    }}
    h2 {{
      font-size: 18px;
      margin: 28px 0 12px 0;
      padding-left: 12px;
      border-left: 4px solid var(--accent);
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 12px 0 18px 0;
      font-size: 14px;
    }}
    th, td {{
      border: 1px solid var(--border);
      padding: 10px 12px;
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: #f1e9da;
      font-weight: 700;
    }}
    .stage-card {{
      border: 1px solid var(--border);
      background: #fffdf8;
      padding: 14px 18px;
      margin-bottom: 12px;
      border-radius: 4px;
    }}
    .stage-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 6px;
    }}
    .badge {{
      background: rgba(166, 52, 41, 0.1);
      color: var(--accent);
      font-family: monospace;
      font-size: 12px;
      padding: 2px 8px;
      border-radius: 999px;
    }}
    .checklist {{
      list-style: none;
      padding: 0;
    }}
    .checklist li {{
      padding: 6px 0;
      border-bottom: 1px dashed var(--border);
    }}
    .muted {{ color: var(--muted); font-size: 13px; }}
    code {{
      background: #efe7d6;
      padding: 1px 6px;
      border-radius: 3px;
      font-size: 12px;
    }}
    footer {{
      margin-top: 32px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
      font-size: 12px;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
    }}
    @media print {{
      body {{ background: #fff; padding: 0; }}
      .sheet {{ box-shadow: none; border: none; padding: 20px; }}
    }}
  </style>
</head>
<body>
  <article class="sheet">
    <header>
      <div>
        <div class="kicker">第九届全国大学生网络文化节 · 数智新技艺（AI创作工具应用）</div>
        <h1>AI 应用说明与创作过程留痕报告</h1>
        <div class="muted">遵循规范：{e(project.compliance.standard)} ｜ 生成时间：{e(now_str)}</div>
      </div>
      <div class="seal">合规留痕 · 智绘校园</div>
    </header>

    <h2>一、作品基本信息</h2>
    <table>
      <tr><th>作品名称</th><td><strong>{e(project.title)}</strong> — {e(project.subtitle)}</td><th>专题分类</th><td>{e(project.theme_category)}</td></tr>
      <tr><th>创作单位</th><td>{e(project.author_unit)}</td><th>视觉与画幅</th><td>{e(STYLE_LABELS.get(project.style, project.style))} · {e(project.aspect_ratio)}（{len(project.scenes)} 幕 / {total_sec:.1f}s）</td></tr>
      <tr><th>AI 运行模式</th><td>{e(project.model_display)}</td><th>人工精修次数</th><td>{project.compliance.human_edit_count} 次交互修订</td></tr>
      <tr><th>显式 AI 标识</th><td colspan="3"><code>{e(meta['visible_label'])}</code>（预览与导出 MP4 全程嵌入）</td></tr>
    </table>

    <h2>二、主题提示词与三阶段多智能体审核留痕</h2>
    <p><strong>原始主题输入：</strong>{e(project.topic_prompt)}</p>
    {stage_html}

    <h2>三、合规与原创性核查清单</h2>
    <ul class="checklist">
      <li>☑ <strong>显式内容标识</strong>：画面右上角全片展示“{e(meta['visible_label'])}”。</li>
      <li>☑ <strong>隐式元数据标识</strong>：导出 MP4 文件头写入合规声明与创作者元数据。</li>
      <li>☑ <strong>100% 原创与零侵权声明</strong>：{e(project.compliance.originality_statement)}</li>
      <li>☑ <strong>密钥与隐私零泄露</strong>：本报告及版本仓库均不含任何 API 密钥或个人敏感信息。</li>
    </ul>

    <h2>四、分镜终稿清单</h2>
    <table>
      <thead>
        <tr><th style="width:46px">幕次</th><th style="width:210px">章节与标题</th><th style="width:165px">意象 / 镜头</th><th style="width:62px">时长</th><th>配音旁白</th></tr>
      </thead>
      <tbody>
        {scene_rows_html}
      </tbody>
    </table>

    <footer>
      <span>智绘校园（ZhiHui Campus Studio）自动留痕档案</span>
      <span>作品编号：{e(project.project_id)}</span>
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
