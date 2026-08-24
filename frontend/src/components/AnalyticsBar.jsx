import React from "react";
import { Users, CheckCircle, TrendingUp, Award } from "lucide-react";

export default function AnalyticsBar({ evaluations = [], resumesCount = 0 }) {
  const totalEvaluated = evaluations.length;
  const shortlistedCount = evaluations.filter(
    (e) => e.status === "shortlisted"
  ).length;
  
  const avgScore =
    totalEvaluated > 0
      ? (
          evaluations.reduce((acc, curr) => acc + (curr.fit_score || 0), 0) /
          totalEvaluated
        ).toFixed(1)
      : "0.0";

  const topFitCount = evaluations.filter((e) => e.fit_score >= 8.0).length;

  return (
    <div className="analytics-grid">
      <div className="stat-card">
        <div
          className="stat-icon-wrapper"
          style={{ background: "rgba(99, 102, 241, 0.15)", color: "#818cf8" }}
        >
          <Users size={22} />
        </div>
        <div>
          <div className="stat-val">{resumesCount}</div>
          <div className="stat-label">Ingested Resumes</div>
        </div>
      </div>

      <div className="stat-card">
        <div
          className="stat-icon-wrapper"
          style={{ background: "rgba(16, 185, 129, 0.15)", color: "#34d399" }}
        >
          <CheckCircle size={22} />
        </div>
        <div>
          <div className="stat-val">{shortlistedCount}</div>
          <div className="stat-label">Shortlisted Candidates</div>
        </div>
      </div>

      <div className="stat-card">
        <div
          className="stat-icon-wrapper"
          style={{ background: "rgba(245, 158, 11, 0.15)", color: "#fbbf24" }}
        >
          <TrendingUp size={22} />
        </div>
        <div>
          <div className="stat-val">{avgScore} / 10</div>
          <div className="stat-label">Average Match Score</div>
        </div>
      </div>

      <div className="stat-card">
        <div
          className="stat-icon-wrapper"
          style={{ background: "rgba(236, 72, 153, 0.15)", color: "#f472b6" }}
        >
          <Award size={22} />
        </div>
        <div>
          <div className="stat-val">{topFitCount}</div>
          <div className="stat-label">Strong Fits (8.0+)</div>
        </div>
      </div>
    </div>
  );
}
