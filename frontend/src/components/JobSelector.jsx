import React, { useState } from "react";
import { Briefcase, Plus, Check, ChevronDown, Sparkles } from "lucide-react";

export default function JobSelector({
  jobs = [],
  selectedJobId,
  onSelectJob,
  onCreateJob,
  isLoading,
}) {
  const [isCreating, setIsCreating] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [newCompany, setNewCompany] = useState("");
  const [newExperience, setNewExperience] = useState(3);
  const [newRawText, setNewRawText] = useState("");

  const activeJob = jobs.find((j) => j.id === selectedJobId) || jobs[0];

  const handleCreateSubmit = async (e) => {
    e.preventDefault();
    if (!newTitle || !newRawText) return;
    
    await onCreateJob({
      title: newTitle,
      company: newCompany,
      min_experience_years: Number(newExperience),
      raw_text: newRawText,
    });

    setIsCreating(false);
    setNewTitle("");
    setNewCompany("");
    setNewRawText("");
  };

  return (
    <div className="glass-card" style={{ marginBottom: "24px" }}>
      <div className="panel-header">
        <h2 className="panel-title">
          <Briefcase size={20} color="#818cf8" />
          <span>Target Job Requirement</span>
        </h2>
        <button
          className="btn btn-secondary"
          style={{ padding: "6px 12px", fontSize: "12px" }}
          onClick={() => setIsCreating(!isCreating)}
        >
          <Plus size={14} />
          <span>{isCreating ? "Cancel" : "New Job"}</span>
        </button>
      </div>

      {isCreating ? (
        <form onSubmit={handleCreateSubmit}>
          <div className="form-group">
            <label className="form-label">Job Title *</label>
            <input
              type="text"
              className="form-input"
              placeholder="e.g. Senior Backend Engineer"
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              required
            />
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
            <div className="form-group">
              <label className="form-label">Company / Department</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. Acme Tech"
                value={newCompany}
                onChange={(e) => setNewCompany(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Min. Experience (Years)</label>
              <input
                type="number"
                min="0"
                max="20"
                className="form-input"
                value={newExperience}
                onChange={(e) => setNewExperience(e.target.value)}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Job Description & Prerequisites *</label>
            <textarea
              className="form-textarea"
              placeholder="Paste full job description, required technical competencies, responsibilities..."
              value={newRawText}
              onChange={(e) => setNewRawText(e.target.value)}
              required
            />
          </div>

          <button type="submit" className="btn btn-primary" style={{ width: "100%" }}>
            <Check size={16} />
            <span>Save Job Description</span>
          </button>
        </form>
      ) : (
        <div>
          {/* Preset Buttons */}
          <div className="presets-container">
            {jobs.map((job) => (
              <button
                key={job.id}
                type="button"
                className={`preset-chip ${job.id === selectedJobId ? "active" : ""}`}
                onClick={() => onSelectJob(job.id)}
              >
                {job.title}
              </button>
            ))}
          </div>

          {activeJob ? (
            <div style={{ background: "var(--bg-secondary)", padding: "14px 16px", borderRadius: "var(--radius-sm)", border: "1px solid var(--border-subtle)" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "8px" }}>
                <span style={{ fontWeight: 600, fontSize: "14px", color: "var(--text-primary)" }}>
                  {activeJob.title}
                </span>
                <span style={{ fontSize: "12px", color: "var(--text-secondary)" }}>
                  {activeJob.min_experience_years ? `${activeJob.min_experience_years}+ yrs exp` : "All levels"}
                </span>
              </div>

              {activeJob.required_skills && activeJob.required_skills.length > 0 && (
                <div style={{ marginTop: "10px" }}>
                  <div style={{ fontSize: "11px", color: "var(--text-muted)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>
                    Core Target Skills:
                  </div>
                  <div className="chips-row">
                    {activeJob.required_skills.map((skill, idx) => (
                      <span key={idx} className="skill-chip skill-neutral">
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div style={{ fontSize: "13px", color: "var(--text-muted)", textAlign: "center", padding: "16px 0" }}>
              No Job Descriptions yet. Click "Seed Demo Data" or "New Job".
            </div>
          )}
        </div>
      )}
    </div>
  );
}
