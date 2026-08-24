import React, { useState } from "react";
import {
  X,
  CheckCircle,
  AlertTriangle,
  HelpCircle,
  Briefcase,
  GraduationCap,
  Sparkles,
  Layers,
  FileText,
} from "lucide-react";

export default function CandidateModal({ candidate, onClose, onUpdateStatus }) {
  const [activeTab, setActiveTab] = useState("evaluation");

  if (!candidate) return null;

  const breakdown = candidate.breakdown || {};
  const matchedSkills = breakdown.matched_skills || [];
  const missingSkills = breakdown.missing_skills || [];
  const additionalSkills = breakdown.additional_skills || [];

  const skillScore = breakdown.skill_alignment_score || candidate.fit_score || 0;
  const expScore = breakdown.experience_relevance_score || candidate.fit_score || 0;
  const eduScore = breakdown.education_domain_score || 8.0;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="modal-header">
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
              <h2 style={{ fontFamily: "var(--font-heading)", fontSize: "20px", fontWeight: 700 }}>
                {candidate.candidate_name || "Candidate Evaluation"}
              </h2>
              <span className={`status-badge status-${candidate.status}`}>
                {candidate.status.replace("_", " ")}
              </span>
            </div>
            <p style={{ fontSize: "13px", color: "var(--text-secondary)", marginTop: "3px" }}>
              Screened for: <strong style={{ color: "var(--text-primary)" }}>{candidate.job_title}</strong>
              {candidate.candidate_email && ` • ${candidate.candidate_email}`}
            </p>
          </div>

          <button
            className="btn btn-secondary"
            style={{ padding: "8px", borderRadius: "50%" }}
            onClick={onClose}
          >
            <X size={18} />
          </button>
        </div>

        {/* Tabs Bar */}
        <div style={{ display: "flex", gap: "8px", padding: "0 28px", borderBottom: "1px solid var(--border-subtle)", background: "var(--bg-secondary)" }}>
          <button
            className={`filter-pill ${activeTab === "evaluation" ? "active" : ""}`}
            style={{ borderRadius: "0", borderBottom: activeTab === "evaluation" ? "2px solid var(--accent-primary)" : "none", padding: "12px 16px" }}
            onClick={() => setActiveTab("evaluation")}
          >
            AI Screening & Justification
          </button>
          <button
            className={`filter-pill ${activeTab === "questions" ? "active" : ""}`}
            style={{ borderRadius: "0", borderBottom: activeTab === "questions" ? "2px solid var(--accent-primary)" : "none", padding: "12px 16px" }}
            onClick={() => setActiveTab("questions")}
          >
            Tailored Interview Questions ({candidate.interview_questions?.length || 0})
          </button>
        </div>

        {/* Body */}
        <div className="modal-body">
          {activeTab === "evaluation" ? (
            <>
              {/* Score Banner & Dials */}
              <div className="modal-score-banner">
                <div
                  style={{
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    paddingRight: "20px",
                    borderRight: "1px solid var(--border-subtle)",
                  }}
                >
                  <div style={{ fontSize: "12px", color: "var(--text-secondary)", marginBottom: "4px" }}>
                    Overall Fit Score
                  </div>
                  <div style={{ fontSize: "36px", fontFamily: "var(--font-heading)", fontWeight: 800, color: candidate.fit_score >= 8 ? "#34d399" : candidate.fit_score >= 5.5 ? "#fbbf24" : "#fb7185", lineHeight: 1 }}>
                    {candidate.fit_score}
                  </div>
                  <div style={{ fontSize: "12px", color: "var(--text-muted)", marginTop: "4px" }}>
                    {candidate.match_percentage}% Match
                  </div>
                </div>

                <div className="score-bars-group">
                  <div className="score-bar-row">
                    <span className="score-bar-label">Skill Alignment:</span>
                    <div className="score-bar-track">
                      <div
                        className="score-bar-fill"
                        style={{
                          width: `${(skillScore / 10) * 100}%`,
                          background: "linear-gradient(90deg, #6366f1, #34d399)",
                        }}
                      />
                    </div>
                    <span style={{ fontSize: "12px", fontWeight: 600, width: "35px" }}>{skillScore}/10</span>
                  </div>

                  <div className="score-bar-row">
                    <span className="score-bar-label">Experience Depth:</span>
                    <div className="score-bar-track">
                      <div
                        className="score-bar-fill"
                        style={{
                          width: `${(expScore / 10) * 100}%`,
                          background: "linear-gradient(90deg, #6366f1, #a855f7)",
                        }}
                      />
                    </div>
                    <span style={{ fontSize: "12px", fontWeight: 600, width: "35px" }}>{expScore}/10</span>
                  </div>

                  <div className="score-bar-row">
                    <span className="score-bar-label">Domain/Education:</span>
                    <div className="score-bar-track">
                      <div
                        className="score-bar-fill"
                        style={{
                          width: `${(eduScore / 10) * 100}%`,
                          background: "linear-gradient(90deg, #6366f1, #38bdf8)",
                        }}
                      />
                    </div>
                    <span style={{ fontSize: "12px", fontWeight: 600, width: "35px" }}>{eduScore}/10</span>
                  </div>
                </div>
              </div>

              {/* Justification Box */}
              <div className="detail-box">
                <div className="detail-box-title">
                  <Sparkles size={16} color="#818cf8" />
                  <span>AI Recruiter Justification</span>
                </div>
                <p style={{ fontSize: "14px", lineHeight: "1.6", color: "var(--text-primary)" }}>
                  {candidate.justification}
                </p>
              </div>

              {/* Strengths & Gaps Grid */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px" }}>
                {/* Strengths */}
                <div className="detail-box" style={{ borderColor: "var(--emerald-border)", background: "var(--emerald-bg)" }}>
                  <div className="detail-box-title" style={{ color: "var(--emerald-text)" }}>
                    <CheckCircle size={16} />
                    <span>Key Candidate Strengths</span>
                  </div>
                  <ul className="bullet-list">
                    {(candidate.strengths || []).map((s, idx) => (
                      <li key={idx} className="bullet-item" style={{ color: "#d1fae5" }}>
                        <span>•</span>
                        <span>{s}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Gaps */}
                <div className="detail-box" style={{ borderColor: "var(--rose-border)", background: "var(--rose-bg)" }}>
                  <div className="detail-box-title" style={{ color: "var(--rose-text)" }}>
                    <AlertTriangle size={16} />
                    <span>Identified Gaps / Missing Items</span>
                  </div>
                  <ul className="bullet-list">
                    {(candidate.gaps || []).map((g, idx) => (
                      <li key={idx} className="bullet-item" style={{ color: "#ffe4e6" }}>
                        <span>•</span>
                        <span>{g}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Skills Categorization */}
              <div className="detail-box">
                <div className="detail-box-title">
                  <Layers size={16} color="#818cf8" />
                  <span>Skill Alignment Breakdown</span>
                </div>

                <div style={{ marginBottom: "12px" }}>
                  <span style={{ fontSize: "12px", color: "var(--emerald-text)", fontWeight: 600, display: "block", marginBottom: "6px" }}>
                    ✓ Matched Required Skills ({matchedSkills.length})
                  </span>
                  <div className="chips-row">
                    {matchedSkills.length > 0 ? (
                      matchedSkills.map((s, i) => (
                        <span key={i} className="skill-chip skill-matched">
                          {s}
                        </span>
                      ))
                    ) : (
                      <span style={{ fontSize: "12px", color: "var(--text-muted)" }}>None directly matched</span>
                    )}
                  </div>
                </div>

                {missingSkills.length > 0 && (
                  <div style={{ marginBottom: "12px" }}>
                    <span style={{ fontSize: "12px", color: "var(--rose-text)", fontWeight: 600, display: "block", marginBottom: "6px" }}>
                      ✕ Missing Skills ({missingSkills.length})
                    </span>
                    <div className="chips-row">
                      {missingSkills.map((s, i) => (
                        <span key={i} className="skill-chip skill-missing">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {additionalSkills.length > 0 && (
                  <div>
                    <span style={{ fontSize: "12px", color: "var(--text-secondary)", fontWeight: 600, display: "block", marginBottom: "6px" }}>
                      + Additional Profile Skills ({additionalSkills.length})
                    </span>
                    <div className="chips-row">
                      {additionalSkills.map((s, i) => (
                        <span key={i} className="skill-chip skill-neutral">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </>
          ) : (
            /* Interview Questions Tab */
            <div className="detail-box">
              <div className="detail-box-title">
                <HelpCircle size={16} color="#818cf8" />
                <span>Tailored Probing Interview Questions</span>
              </div>
              <p style={{ fontSize: "13px", color: "var(--text-secondary)", marginBottom: "16px" }}>
                These questions are specifically calibrated by AI to test the candidate's core competencies and probe their identified skill/experience gaps.
              </p>

              <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
                {(candidate.interview_questions || []).map((q, idx) => (
                  <div
                    key={idx}
                    style={{
                      background: "var(--bg-elevated)",
                      border: "1px solid var(--border-subtle)",
                      borderRadius: "var(--radius-sm)",
                      padding: "14px 16px",
                      display: "flex",
                      gap: "12px",
                      alignItems: "flex-start",
                    }}
                  >
                    <span
                      style={{
                        background: "rgba(99, 102, 241, 0.2)",
                        color: "#a5b4fc",
                        width: "24px",
                        height: "24px",
                        borderRadius: "50%",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        fontSize: "12px",
                        fontWeight: 700,
                        flexShrink: 0,
                      }}
                    >
                      {idx + 1}
                    </span>
                    <p style={{ fontSize: "14px", lineHeight: "1.5", color: "var(--text-primary)" }}>
                      {q}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Footer Actions */}
        <div className="modal-footer">
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <span style={{ fontSize: "13px", color: "var(--text-secondary)" }}>Candidate Status:</span>
            <button
              className={`btn ${candidate.status === "shortlisted" ? "btn-success" : "btn-secondary"}`}
              style={{ padding: "6px 12px", fontSize: "12px" }}
              onClick={() => onUpdateStatus(candidate.id, "shortlisted")}
            >
              Shortlist
            </button>
            <button
              className={`btn ${candidate.status === "under_review" ? "btn-primary" : "btn-secondary"}`}
              style={{ padding: "6px 12px", fontSize: "12px" }}
              onClick={() => onUpdateStatus(candidate.id, "under_review")}
            >
              Review
            </button>
            <button
              className={`btn ${candidate.status === "rejected" ? "btn-outline-danger" : "btn-secondary"}`}
              style={{ padding: "6px 12px", fontSize: "12px" }}
              onClick={() => onUpdateStatus(candidate.id, "rejected")}
            >
              Reject
            </button>
          </div>

          <button className="btn btn-secondary" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
