import React, { useState } from "react";
import { KeyRound, ShieldAlert, X } from "lucide-react";
import { loadSessionLlm, saveSessionLlm } from "../api/client";

interface Props {
  open: boolean;
  onClose: () => void;
  onSaved: () => void;
}

const DOMESTIC_PRESETS = [
  {
    name: "DeepSeek 深度求索",
    baseUrl: "https://api.deepseek.com/v1",
    model: "deepseek-chat",
  },
  {
    name: "硅基流动 SiliconFlow",
    baseUrl: "https://api.siliconflow.cn/v1",
    model: "deepseek-ai/DeepSeek-V3",
  },
  {
    name: "智谱 BigModel",
    baseUrl: "https://open.bigmodel.cn/api/paas/v4",
    model: "glm-4-flash",
  },
  {
    name: "通义千问 DashScope",
    baseUrl: "https://dashscope.aliyuncs.com/compatible-mode/v1",
    model: "qwen-plus",
  },
];

export const LlmConfigModal: React.FC<Props> = ({ open, onClose, onSaved }) => {
  const initial = loadSessionLlm();
  const [baseUrl, setBaseUrl] = useState(
    initial.baseUrl || "https://api.deepseek.com/v1"
  );
  const [model, setModel] = useState(initial.model || "deepseek-chat");
  const [apiKey, setApiKey] = useState(initial.apiKey || "");

  if (!open) return null;

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    saveSessionLlm({ baseUrl, apiKey, model });
    onSaved();
    onClose();
  };

  const handleClear = () => {
    setApiKey("");
    saveSessionLlm({ baseUrl: "", apiKey: "", model: "" });
    onSaved();
    onClose();
  };

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="临时会话大模型配置">
      <div className="modal-box" style={{ maxWidth: 580 }}>
        <div className="section-head">
          <h2 className="section-title">
            <KeyRound size={17} color="var(--accent-gold)" />
            国内直连 OpenAI 兼容模型配置（可选）
          </h2>
          <button type="button" className="btn btn-sm" onClick={onClose}>
            <X size={14} strokeWidth={1.75} />
            关闭
          </button>
        </div>

        <div
          style={{
            display: "flex",
            gap: 8,
            padding: "10px 12px",
            borderRadius: 10,
            background: "var(--accent-gold-soft)",
            border: "1px solid var(--border-strong)",
            fontSize: 12,
            marginBottom: 14,
          }}
        >
          <ShieldAlert size={16} color="var(--accent-gold)" style={{ flexShrink: 0, marginTop: 2 }} />
          <span>
            无需配置密钥亦可 100% 完整体验零密钥演练模式与 1080p MP4 导出。如填写个人临时密钥，仅保存在当前浏览器 <code>sessionStorage</code> 中，关闭页面即清除，绝不落盘或写入合规报告。
          </span>
        </div>

        <div className="chip-row" style={{ marginBottom: 14 }}>
          {DOMESTIC_PRESETS.map((p) => (
            <button
              key={p.name}
              type="button"
              className="chip"
              onClick={() => {
                setBaseUrl(p.baseUrl);
                setModel(p.model);
              }}
            >
              {p.name}
            </button>
          ))}
        </div>

        <form onSubmit={handleSave}>
          <div className="field-group">
            <label className="field-label" htmlFor="llm-base-url">
              API Base URL（OpenAI 兼容端点）
            </label>
            <input
              id="llm-base-url"
              className="input"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              placeholder="https://api.deepseek.com/v1"
            />
          </div>

          <div className="field-group">
            <label className="field-label" htmlFor="llm-model">
              模型名称（Model ID）
            </label>
            <input
              id="llm-model"
              className="input"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              placeholder="deepseek-chat"
            />
          </div>

          <div className="field-group">
            <label className="field-label" htmlFor="llm-api-key">
              临时会话 API Key（仅存内存/sessionStorage）
            </label>
            <input
              id="llm-api-key"
              type="password"
              className="input"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              placeholder="留空则使用后端 .env.local 或零密钥本地演练模式"
            />
          </div>

          <div style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
            <button type="button" className="btn btn-sm" onClick={handleClear}>
              清除会话密钥（切回默认）
            </button>
            <button type="submit" className="btn btn-primary btn-sm">
              保存至当前会话
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
