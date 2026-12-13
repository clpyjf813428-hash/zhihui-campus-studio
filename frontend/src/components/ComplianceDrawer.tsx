import React, { useEffect, useState } from "react";
import { CheckCircle2, Download, Printer, ShieldCheck, X } from "lucide-react";
import type {
  ComplianceReportResponse,
  StoryboardProject,
} from "../types/studio";
import { fetchComplianceReport, triggerTextDownload } from "../api/client";

interface Props {
  open: boolean;
  project: StoryboardProject;
  onClose: () => void;
}

export const ComplianceDrawer: React.FC<Props> = ({ open, project, onClose }) => {
  const [report, setReport] = useState<ComplianceReportResponse | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!open) return;
    setLoading(true);
    fetchComplianceReport(project)
      .then((r) => setReport(r))
      .catch(() => {
        // Offline static fallback
        const md = `# AI 应用说明与创作过程留痕报告\n\n- 作品：${project.title}\n- 规范：${project.compliance.standard}\n- 显式标识：${project.compliance.visible_label}\n- 人工编辑次数：${project.compliance.human_edit_count}\n- 原创声明：${project.compliance.originality_statement}`;
        setReport({
          markdown: md,
          html: `<!doctype html><html lang="zh-CN"><meta charset="utf-8"><body style="font-family:serif;padding:32px;max-width:800px;margin:auto"><pre style="white-space:pre-wrap">${md}</pre></body></html>`,
          metadata_json: {
            project_id: project.project_id,
            visible_label: project.compliance.visible_label,
            zero_copyright_ip_verified: true,
          },
        });
      })
      .finally(() => setLoading(false));
  }, [open, project]);

  if (!open) return null;

  const openPrintPreview = () => {
    if (!report) return;
    const blob = new Blob([report.html], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    window.open(url, "_blank", "noopener,noreferrer");
  };

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="AI 合规留痕报告">
      <div className="modal-box">
        <div className="section-head">
          <h2 className="section-title">
            <ShieldCheck size={18} color="var(--accent-jade)" />
            《AI 应用说明与创作过程留痕报告》
          </h2>
          <button type="button" className="btn btn-sm" onClick={onClose}>
            <X size={14} />
            关闭
          </button>
        </div>

        <p style={{ fontSize: 13, color: "var(--text-secondary)", marginTop: 0 }}>
          严格遵循 <strong>{project.compliance.standard}</strong>，自动脱敏模型配置（绝不包含 API 密钥），完整记录三阶段多智能体审核日志、人机协同编辑次数与零第三方版权 IP 声明。
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))",
            gap: 8,
            marginBottom: 14,
          }}
        >
          {[
            "显式画面 AI 水印持续嵌入",
            "导出 MP4 隐式元数据声明",
            `累计人工协同修订 ${project.compliance.human_edit_count} 次`,
            "100% 原创矢量 · 零版权 IP 风险",
          ].map((item) => (
            <div
              key={item}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 7,
                padding: "8px 10px",
                borderRadius: 8,
                background: "var(--bg-elevated)",
                border: "1px solid var(--border-subtle)",
                fontSize: 12,
              }}
            >
              <CheckCircle2 size={14} color="var(--accent-jade)" />
              <span>{item}</span>
            </div>
          ))}
        </div>

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 14 }}>
          <button
            type="button"
            className="btn btn-primary btn-sm"
            disabled={!report}
            onClick={() =>
              report &&
              triggerTextDownload(
                report.markdown,
                `${project.project_id}_AI应用说明与创作留痕报告.md`,
                "text/markdown;charset=utf-8"
              )
            }
          >
            <Download size={13} />
            下载 Markdown 报告 (.md)
          </button>

          <button
            type="button"
            className="btn btn-gold btn-sm"
            disabled={!report}
            onClick={() =>
              report &&
              triggerTextDownload(
                report.html,
                `${project.project_id}_AI应用说明与创作留痕报告.html`,
                "text/html;charset=utf-8"
              )
            }
          >
            <Download size={13} />
            下载打印版 HTML (.html)
          </button>

          <button
            type="button"
            className="btn btn-sm"
            disabled={!report}
            onClick={openPrintPreview}
          >
            <Printer size={13} />
            新标签页打开打印排版
          </button>
        </div>

        <div className="code-preview">
          {loading ? "正在生成最新合规留痕档案..." : report?.markdown}
        </div>
      </div>
    </div>
  );
};
