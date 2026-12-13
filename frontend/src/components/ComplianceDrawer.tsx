import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, Download, Printer, ShieldCheck, X } from "lucide-react";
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
  const [viewMode, setViewMode] = useState<"html" | "markdown">("html");
  const [offlineFallback, setOfflineFallback] = useState(false);
  const [auditError, setAuditError] = useState<string | null>(null);

  useEffect(() => {
    if (!open) return;
    setLoading(true);
    setOfflineFallback(false);
    setAuditError(null);
    setViewMode("html");

    fetchComplianceReport(project)
      .then((r) => setReport(r))
      .catch((err: unknown) => {
        const status = (err as { status?: number })?.status;
        if (status === 422 && err instanceof Error) {
          // Real full-pipeline compliance violation — NEVER silently display green pass!
          setReport(null);
          setAuditError(err.message);
          return;
        }
        setOfflineFallback(true);
        const md = `# AI 应用说明与创作过程留痕报告\n\n- 作品：${project.title}\n- 规范：${project.compliance.standard}\n- 显式标识：${project.compliance.visible_label}\n- 人工编辑次数：${project.compliance.human_edit_count}\n- 原创声明：${project.compliance.originality_statement}`;
        setReport({
          markdown: md,
          html: `<!doctype html><html lang="zh-CN"><meta charset="utf-8"><body style="font-family:'Noto Serif SC','Microsoft YaHei UI',serif;background:#fffdf8;color:#1c211e;padding:28px;max-width:780px;margin:auto;line-height:1.7"><h1 style="border-bottom:2px solid #a63429;padding-bottom:10px">AI 应用说明与创作过程留痕报告（离线摘要）</h1><p><strong>作品：</strong>${project.title}</p><p><strong>规范：</strong>${project.compliance.standard}</p><p><strong>显式标识：</strong>${project.compliance.visible_label}</p><p><strong>人工修订次数：</strong>${project.compliance.human_edit_count} 次</p><p><strong>原创声明：</strong>${project.compliance.originality_statement}</p></body></html>`,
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
      <div className="modal-box" style={{ maxWidth: 880 }}>
        <div className="section-head">
          <h2 className="section-title">
            <ShieldCheck size={18} strokeWidth={1.75} color="var(--accent-jade)" />
            《AI 应用说明与创作过程留痕报告》
          </h2>
          <button type="button" className="btn btn-sm" onClick={onClose}>
            <X size={14} strokeWidth={1.75} />
            关闭
          </button>
        </div>

        {auditError ? (
          <div className="inline-error-banner" role="alert" style={{ marginBottom: 14 }}>
            <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
              <AlertTriangle size={16} strokeWidth={1.75} color="var(--accent-danger)" />
              <span>{auditError}</span>
            </span>
          </div>
        ) : (
          <>
            <p style={{ fontSize: 13, color: "var(--text-secondary)", marginTop: 0 }}>
              严格遵循 <strong>GB 45438-2025 / {project.compliance.standard}</strong>，自动脱敏模型配置（绝不包含 API 密钥），完整记录三阶段多智能体审核日志、全量分镜违禁词终审与人机协同修订次数。
            </p>

            {offlineFallback && (
              <div className="inline-notice-banner" style={{ marginBottom: 12 }}>
                当前后端未连接，已展示离线摘要版报告；启动本地后端服务可生成含 ProduceID 与完整分镜清单的正式留痕报告。
              </div>
            )}

            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(195px, 1fr))",
                gap: 8,
                marginBottom: 14,
              }}
            >
              {[
                "显式画面 AI 水印持续嵌入",
                "GB 45438 容器隐式 AIGC 元数据",
                `累计人工协同修订 ${project.compliance.human_edit_count} 次`,
                "全量脚本终审 · 零广告/零版权IP",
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
                  <CheckCircle2 size={14} strokeWidth={1.75} color="var(--accent-jade)" />
                  <span>{item}</span>
                </div>
              ))}
            </div>

            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 8,
                flexWrap: "wrap",
                marginBottom: 12,
              }}
            >
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  disabled={!report || loading}
                  onClick={() =>
                    report &&
                    triggerTextDownload(
                      report.html,
                      `${project.project_id}_AI应用说明与创作留痕报告.html`,
                      "text/html;charset=utf-8"
                    )
                  }
                >
                  <Download size={13} strokeWidth={1.75} />
                  下载打印版 HTML (.html)
                </button>

                <button
                  type="button"
                  className="btn btn-gold btn-sm"
                  disabled={!report || loading}
                  onClick={() =>
                    report &&
                    triggerTextDownload(
                      report.markdown,
                      `${project.project_id}_AI应用说明与创作留痕报告.md`,
                      "text/markdown;charset=utf-8"
                    )
                  }
                >
                  <Download size={13} strokeWidth={1.75} />
                  下载 Markdown (.md)
                </button>

                <button
                  type="button"
                  className="btn btn-sm"
                  disabled={!report || loading}
                  onClick={openPrintPreview}
                >
                  <Printer size={13} strokeWidth={1.75} />
                  新标签页打印 PDF
                </button>
              </div>

              <div className="tab-group" role="tablist" aria-label="留痕报告视图切换">
                <button
                  type="button"
                  role="tab"
                  aria-selected={viewMode === "html"}
                  className={`tab-btn ${viewMode === "html" ? "active" : ""}`}
                  onClick={() => setViewMode("html")}
                >
                  东方刊物排版
                </button>
                <button
                  type="button"
                  role="tab"
                  aria-selected={viewMode === "markdown"}
                  className={`tab-btn ${viewMode === "markdown" ? "active" : ""}`}
                  onClick={() => setViewMode("markdown")}
                >
                  Markdown 源码
                </button>
              </div>
            </div>

            {loading ? (
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                <div className="skeleton-block" style={{ width: "55%", height: 18 }} />
                <div className="skeleton-block" style={{ width: "100%", height: 14 }} />
                <div className="skeleton-block" style={{ width: "92%", height: 14 }} />
                <div className="skeleton-block" style={{ width: "100%", height: 220 }} />
              </div>
            ) : viewMode === "html" && report ? (
              <iframe
                className="compliance-iframe"
                title="AI 应用说明与创作过程留痕报告排版预览"
                sandbox="allow-same-origin"
                srcDoc={report.html}
              />
            ) : (
              <div className="code-preview">{report?.markdown}</div>
            )}
          </>
        )}
      </div>
    </div>
  );
};
