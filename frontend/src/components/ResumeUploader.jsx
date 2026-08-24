import React, { useState, useRef } from "react";
import { UploadCloud, FileText, CheckCircle2, Play, Sparkles, Trash2 } from "lucide-react";

export default function ResumeUploader({
  resumes = [],
  onUpload,
  onRunScreening,
  isUploading,
  isScreening,
  selectedJobTitle,
}) {
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      onUpload(Array.from(e.dataTransfer.files));
    }
  };

  const handleChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      onUpload(Array.from(e.target.files));
    }
  };

  return (
    <div className="glass-card">
      <div className="panel-header">
        <h2 className="panel-title">
          <UploadCloud size={20} color="#818cf8" />
          <span>Resume Ingestion</span>
        </h2>
        <span className="panel-badge">{resumes.length} Ingested</span>
      </div>

      {/* Drag & Drop Zone */}
      <div
        className={`dropzone ${dragActive ? "active" : ""}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.txt,.docx,.md"
          style={{ display: "none" }}
          onChange={handleChange}
        />
        <div className="dropzone-icon">
          <UploadCloud size={24} />
        </div>
        <p className="dropzone-text">
          {isUploading ? "Extracting & Parsing..." : "Drop PDF or Text Resumes Here"}
        </p>
        <p className="dropzone-subtext">
          Supports multi-file PDF, TXT, MD • Automatic entity extraction
        </p>
      </div>

      {isUploading && <div className="scanning-bar" style={{ marginBottom: "16px" }} />}

      {/* Ingested List */}
      {resumes.length > 0 && (
        <>
          <div style={{ fontSize: "12px", color: "var(--text-secondary)", marginBottom: "8px", fontWeight: 500 }}>
            Ready for Evaluation ({resumes.length}):
          </div>
          <div className="uploaded-list">
            {resumes.map((res) => {
              const skillsCount = (res.structured_data?.skills || []).length;
              return (
                <div key={res.id} className="uploaded-item">
                  <div className="uploaded-item-info">
                    <FileText size={16} color="#818cf8" style={{ flexShrink: 0 }} />
                    <div>
                      <div className="uploaded-item-name">{res.name || res.filename}</div>
                      <div style={{ fontSize: "11px", color: "var(--text-muted)" }}>
                        {skillsCount} skills detected • {res.email || "No email"}
                      </div>
                    </div>
                  </div>
                  <CheckCircle2 size={16} color="#34d399" />
                </div>
              );
            })}
          </div>
        </>
      )}

      {/* Screen Trigger */}
      <button
        className="btn btn-primary"
        style={{ width: "100%", marginTop: "12px" }}
        disabled={isScreening || isUploading || resumes.length === 0}
        onClick={onRunScreening}
      >
        {isScreening ? (
          <>
            <div className="spinner"></div>
            <span>Evaluating Candidates with AI...</span>
          </>
        ) : (
          <>
            <Sparkles size={16} />
            <span>Screen All Candidates Against Job</span>
          </>
        )}
      </button>
    </div>
  );
}
