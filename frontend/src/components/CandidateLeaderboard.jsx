import React, { useState } from "react";
import {
  Search,
  Download,
  CheckCircle2,
  Clock,
  XCircle,
  Eye,
  Award,
  ChevronRight,
  Sparkles,
} from "lucide-react";
import confetti from "canvas-confetti";

export default function CandidateLeaderboard({
  evaluations = [],
  onSelectCandidate,
  onUpdateStatus,
  onExportCsv,
  activeJobTitle,
}) {
  const [searchQuery, setSearchQuery] = useState("");
  const [filterStatus, setFilterStatus] = useState("all");

  const getScoreClass = (score) => {
    if (score >= 8.0) return "score-strong";
    if (score >= 5.5) return "score-moderate";
    return "score-weak";
  };

  const handleStatusChange = (evalId, newStatus) => {
    if (newStatus === "shortlisted") {
      confetti({
        particleCount: 50,
        spread: 60,
        origin: { y: 0.8 },
      });
    }
    onUpdateStatus(evalId, newStatus);
  };

  // Filter & Search Logic
  const filtered = evaluations.filter((item) => {
    const matchesQuery =
      (item.candidate_name || "").toLowerCase().includes(searchQuery.toLowerCase()) ||
      (item.justification || "").toLowerCase().includes(searchQuery.toLowerCase()) ||
      (item.breakdown?.matched_skills || []).some((s) =>
        s.toLowerCase().includes(searchQuery.toLowerCase())
      );

    if (!matchesQuery) return false;

    if (filterStatus === "all") return true;
    if (filterStatus === "strong") return item.fit_score >= 8.0;
    return item.status === filterStatus;
  });

  return (
    <div className="glass-card">
      <div className="panel-header">
        <div>
          <h2 className="panel-title">
            <Award size={20} color="#34d399" />
            <span>Candidate Fit Leaderboard</span>
          </h2>
          <div style={{ fontSize: "13px", color: "var(--text-secondary)", marginTop: "2px" }}>
            Screened for: <strong style={{ color: "var(--text-primary)" }}>{activeJobTitle || "All Roles"}</strong>
          </div>
        </div>

        <button className="btn btn-secondary" onClick={onExportCsv}>
          <Download size={15} />
          <span>Export CSV</span>
        </button>
      </div>

      {/* Controls Bar */}
      <div className="controls-bar">
        <div className="search-box">
          <Search size={16} className="search-icon" />
          <input
            type="text"
            className="form-input"
            placeholder="Search candidates by name, skills, or strengths..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>

        <div className="filter-pills">
          <button
            className={`filter-pill ${filterStatus === "all" ? "active" : ""}`}
            onClick={() => setFilterStatus("all")}
          >
            All ({evaluations.length})
          </button>
          <button
            className={`filter-pill ${filterStatus === "strong" ? "active" : ""}`}
            onClick={() => setFilterStatus("strong")}
          >
            Strong Fit (8+)
          </button>
          <button
            className={`filter-pill ${filterStatus === "shortlisted" ? "active" : ""}`}
            onClick={() => setFilterStatus("shortlisted")}
          >
            Shortlisted
          </button>
          <button
            className={`filter-pill ${filterStatus === "under_review" ? "active" : ""}`}
            onClick={() => setFilterStatus("under_review")}
          >
            Under Review
          </button>
          <button
            className={`filter-pill ${filterStatus === "rejected" ? "active" : ""}`}
            onClick={() => setFilterStatus("rejected")}
          >
            Rejected
          </button>
        </div>
      </div>

      {/* Candidates List */}
      {filtered.length === 0 ? (
        <div className="empty-state">
          <Sparkles className="empty-icon" />
          <h3>No matching candidates found</h3>
          <p style={{ marginTop: "6px" }}>
            Try uploading resumes or adjusting your search filters.
          </p>
        </div>
      ) : (
        <div className="candidates-table-container">
          {filtered.map((item, index) => {
            const matchedSkills = item.breakdown?.matched_skills || [];
            const missingSkills = item.breakdown?.missing_skills || [];

            return (
              <div key={item.id} className="candidate-card">
                {/* Fit Score Dial */}
                <div className={`score-badge ${getScoreClass(item.fit_score)}`}>
                  <span>{item.fit_score}</span>
                  <span className="score-badge-sub">/10</span>
                </div>

                {/* Candidate Info */}
                <div className="candidate-info-col">
                  <div className="candidate-name">
                    {index + 1}. {item.candidate_name || "Anonymous Candidate"}
                  </div>
                  <div className="candidate-contact">
                    {item.candidate_email || "No email"}
                  </div>
                  <div style={{ fontSize: "11px", color: "var(--text-muted)", marginTop: "2px" }}>
                    Verdict: <span style={{ color: "var(--text-primary)", fontWeight: 500 }}>{item.verdict}</span>
                  </div>
                </div>

                {/* Skills Alignment Chips */}
                <div className="candidate-skills-col">
                  <div className="chips-row">
                    {matchedSkills.slice(0, 4).map((s, idx) => (
                      <span key={idx} className="skill-chip skill-matched">
                        ✓ {s}
                      </span>
                    ))}
                    {missingSkills.slice(0, 2).map((s, idx) => (
                      <span key={idx} className="skill-chip skill-missing">
                        ✕ {s}
                      </span>
                    ))}
                  </div>
                  <div style={{ fontSize: "12px", color: "var(--text-secondary)", marginTop: "4px", display: "-webkit-box", WebkitLineClamp: 1, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
                    {item.justification}
                  </div>
                </div>

                {/* Status Dropdown / Pill */}
                <div>
                  <select
                    className={`status-badge status-${item.status}`}
                    value={item.status}
                    onChange={(e) => handleStatusChange(item.id, e.target.value)}
                    style={{ background: "none", cursor: "pointer", border: "1px solid currentColor" }}
                  >
                    <option value="shortlisted" style={{ background: "#111827", color: "#34d399" }}>
                      ★ Shortlisted
                    </option>
                    <option value="under_review" style={{ background: "#111827", color: "#fbbf24" }}>
                      ⏳ Under Review
                    </option>
                    <option value="rejected" style={{ background: "#111827", color: "#fb7185" }}>
                      ✕ Rejected
                    </option>
                  </select>
                </div>

                {/* Action Button */}
                <div className="card-actions">
                  <button
                    className="btn btn-secondary"
                    style={{ padding: "8px 14px", fontSize: "13px" }}
                    onClick={() => onSelectCandidate(item)}
                  >
                    <Eye size={14} />
                    <span>Deep Dive</span>
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
