import React from "react";
import { Sparkles, Settings, Database, Cpu, CheckCircle2 } from "lucide-react";

export default function Navbar({
  configStatus,
  onOpenSettings,
  onSeedDemo,
  isSeeding,
}) {
  const getProviderDisplay = () => {
    if (!configStatus) return "Local Semantic Engine";
    if (configStatus.has_gemini) return "Google Gemini 2.5";
    if (configStatus.has_openai) return "OpenAI GPT-4o";
    return "Smart Semantic Engine";
  };

  return (
    <header className="navbar">
      <div className="nav-brand">
        <div className="brand-icon">
          <Sparkles size={24} />
        </div>
        <div>
          <h1 className="brand-title">Smart Resume Screener</h1>
          <p className="brand-subtitle">
            AI-Driven Resume Parsing, Skill Extraction & Semantic Candidate Scoring
          </p>
        </div>
      </div>

      <div className="nav-actions">
        <div className="provider-badge" title="Active AI Matching Engine">
          <span className="status-dot"></span>
          <Cpu size={14} />
          <span>{getProviderDisplay()}</span>
        </div>

        <button
          className="btn btn-secondary"
          onClick={onSeedDemo}
          disabled={isSeeding}
          title="Load sample candidates and job descriptions"
        >
          {isSeeding ? (
            <div className="spinner"></div>
          ) : (
            <Database size={16} />
          )}
          <span>{isSeeding ? "Loading Samples..." : "Seed Demo Data"}</span>
        </button>

        <button
          className="btn btn-secondary"
          onClick={onOpenSettings}
          title="Configure API Keys & Providers"
        >
          <Settings size={16} />
          <span>LLM Settings</span>
        </button>
      </div>
    </header>
  );
}
