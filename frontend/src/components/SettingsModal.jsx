import React, { useState } from "react";
import { X, Key, Cpu, ShieldCheck, Check, Sparkles } from "lucide-react";

export default function SettingsModal({
  isOpen,
  onClose,
  configStatus,
  onSaveKeys,
}) {
  const [geminiKey, setGeminiKey] = useState("");
  const [openaiKey, setOpenaiKey] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      await onSaveKeys({
        gemini_api_key: geminiKey,
        openai_api_key: openaiKey,
      });
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err) {
      console.error(err);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div
        className="modal-content"
        style={{ maxWidth: "550px" }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-header">
          <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
            <Key size={20} color="#818cf8" />
            <h2 style={{ fontFamily: "var(--font-heading)", fontSize: "18px", fontWeight: 700 }}>
              LLM Engine Settings
            </h2>
          </div>
          <button
            className="btn btn-secondary"
            style={{ padding: "6px", borderRadius: "50%" }}
            onClick={onClose}
          >
            <X size={16} />
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body" style={{ gap: "18px" }}>
            {/* Status Card */}
            <div
              style={{
                background: "var(--bg-elevated)",
                border: "1px solid var(--border-subtle)",
                borderRadius: "var(--radius-md)",
                padding: "14px 16px",
                display: "flex",
                alignItems: "center",
                gap: "12px",
              }}
            >
              <div
                style={{
                  width: "36px",
                  height: "36px",
                  borderRadius: "50%",
                  background: "rgba(16, 185, 129, 0.15)",
                  color: "#34d399",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                <Cpu size={18} />
              </div>
              <div>
                <div style={{ fontSize: "12px", color: "var(--text-secondary)" }}>
                  Current Active Provider:
                </div>
                <div style={{ fontSize: "14px", fontWeight: 600, color: "var(--text-primary)" }}>
                  {configStatus?.has_gemini
                    ? "Google Gemini 2.5 Flash"
                    : configStatus?.has_openai
                    ? "OpenAI GPT-4o Mini"
                    : "Smart Heuristic Semantic Engine (Active)"}
                </div>
              </div>
            </div>

            <p style={{ fontSize: "13px", color: "var(--text-secondary)", lineHeight: "1.5" }}>
              The system includes a built-in <strong>Smart Semantic Matching Engine</strong> that calculates accurate 1-10 fit scores, skill overlaps, and interview questions immediately. Optionally supply your API key below to unlock live Google Gemini or OpenAI LLM inference.
            </p>

            <div className="form-group">
              <label className="form-label">Google Gemini API Key</label>
              <input
                type="password"
                className="form-input"
                placeholder={configStatus?.has_gemini ? "••••••••••••••••" : "AIzaSy..."}
                value={geminiKey}
                onChange={(e) => setGeminiKey(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="form-label">OpenAI API Key (Optional)</label>
              <input
                type="password"
                className="form-input"
                placeholder={configStatus?.has_openai ? "••••••••••••••••" : "sk-..."}
                value={openaiKey}
                onChange={(e) => setOpenaiKey(e.target.value)}
              />
            </div>

            {saveSuccess && (
              <div
                style={{
                  background: "var(--emerald-bg)",
                  border: "1px solid var(--emerald-border)",
                  color: "var(--emerald-text)",
                  padding: "10px 14px",
                  borderRadius: "var(--radius-sm)",
                  fontSize: "13px",
                  display: "flex",
                  alignItems: "center",
                  gap: "8px",
                }}
              >
                <Check size={16} />
                <span>Configuration successfully updated!</span>
              </div>
            )}
          </div>

          <div className="modal-footer">
            <button type="button" className="btn btn-secondary" onClick={onClose}>
              Close
            </button>
            <button type="submit" className="btn btn-primary" disabled={isSaving}>
              {isSaving ? "Saving..." : "Save Configuration"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
