import React, { useState, useEffect } from "react";
import Navbar from "./components/Navbar";
import AnalyticsBar from "./components/AnalyticsBar";
import JobSelector from "./components/JobSelector";
import ResumeUploader from "./components/ResumeUploader";
import CandidateLeaderboard from "./components/CandidateLeaderboard";
import CandidateModal from "./components/CandidateModal";
import SettingsModal from "./components/SettingsModal";
import {
  fetchJobs,
  fetchResumes,
  fetchEvaluations,
  uploadResumes,
  evaluateJob,
  updateCandidateStatus,
  seedDemoData,
  fetchConfigStatus,
  saveApiKeys,
  createJob,
  getExportCsvUrl,
} from "./services/api";
import confetti from "canvas-confetti";

export default function App() {
  const [jobs, setJobs] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState(null);
  const [resumes, setResumes] = useState([]);
  const [evaluations, setEvaluations] = useState([]);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [configStatus, setConfigStatus] = useState(null);

  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isSeeding, setIsSeeding] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [isScreening, setIsScreening] = useState(false);

  // Load initial data
  const loadInitialData = async () => {
    try {
      const [jobsData, resumesData, configData] = await Promise.all([
        fetchJobs(),
        fetchResumes(),
        fetchConfigStatus(),
      ]);

      setJobs(jobsData);
      setResumes(resumesData);
      setConfigStatus(configData);

      if (jobsData.length > 0) {
        const firstJobId = jobsData[0].id;
        setSelectedJobId(firstJobId);
        const evalsData = await fetchEvaluations(firstJobId);
        setEvaluations(evalsData);
      } else {
        // Auto-trigger demo seed if database is completely empty on fresh launch
        handleSeedDemo(true);
      }
    } catch (err) {
      console.error("Error loading dashboard data:", err);
    }
  };

  useEffect(() => {
    loadInitialData();
  }, []);

  // Handle Job Selection
  const handleSelectJob = async (jobId) => {
    setSelectedJobId(jobId);
    try {
      const evals = await fetchEvaluations(jobId);
      setEvaluations(evals);
    } catch (err) {
      console.error("Failed to load evaluations for job:", err);
    }
  };

  // Handle Job Creation
  const handleCreateJob = async (jobData) => {
    try {
      const newJob = await createJob(jobData);
      const updatedJobs = [newJob, ...jobs];
      setJobs(updatedJobs);
      setSelectedJobId(newJob.id);
      setEvaluations([]);
    } catch (err) {
      alert("Failed to create job: " + err.message);
    }
  };

  // Handle Resume Upload
  const handleUploadResumes = async (files) => {
    setIsUploading(true);
    try {
      const res = await uploadResumes(files);
      const updatedResumes = await fetchResumes();
      setResumes(updatedResumes);
    } catch (err) {
      alert("Failed to upload resumes: " + err.message);
    } finally {
      setIsUploading(false);
    }
  };

  // Handle Run AI Screening
  const handleRunScreening = async () => {
    if (!selectedJobId) {
      alert("Please select or create a Job Requirement first.");
      return;
    }
    setIsScreening(true);
    try {
      const res = await evaluateJob(selectedJobId);
      setEvaluations(res.results || []);
      confetti({
        particleCount: 70,
        spread: 80,
        origin: { y: 0.6 },
      });
    } catch (err) {
      alert("Evaluation failed: " + err.message);
    } finally {
      setIsScreening(false);
    }
  };

  // Handle Candidate Status Update
  const handleUpdateStatus = async (evalId, newStatus) => {
    try {
      const updated = await updateCandidateStatus(evalId, newStatus);
      setEvaluations((prev) =>
        prev.map((e) => (e.id === evalId ? { ...e, status: updated.status } : e))
      );
      if (selectedCandidate && selectedCandidate.id === evalId) {
        setSelectedCandidate((prev) => ({ ...prev, status: updated.status }));
      }
    } catch (err) {
      alert("Failed to update status: " + err.message);
    }
  };

  // Handle Demo Seed
  const handleSeedDemo = async (silent = false) => {
    setIsSeeding(true);
    try {
      await seedDemoData();
      const [jobsData, resumesData, configData] = await Promise.all([
        fetchJobs(),
        fetchResumes(),
        fetchConfigStatus(),
      ]);

      setJobs(jobsData);
      setResumes(resumesData);
      setConfigStatus(configData);

      if (jobsData.length > 0) {
        setSelectedJobId(jobsData[0].id);
        const evalsData = await fetchEvaluations(jobsData[0].id);
        setEvaluations(evalsData);
      }

      if (!silent) {
        confetti({
          particleCount: 100,
          spread: 90,
          origin: { y: 0.5 },
        });
      }
    } catch (err) {
      console.error("Demo seeding failed:", err);
    } finally {
      setIsSeeding(false);
    }
  };

  // Handle Export CSV
  const handleExportCsv = () => {
    const url = getExportCsvUrl(selectedJobId);
    window.open(url, "_blank");
  };

  // Handle Save API Keys
  const handleSaveKeys = async (keys) => {
    const updated = await saveApiKeys(keys);
    const configData = await fetchConfigStatus();
    setConfigStatus(configData);
  };

  const activeJob = jobs.find((j) => j.id === selectedJobId);

  return (
    <div className="app-container">
      {/* Brand Header */}
      <Navbar
        configStatus={configStatus}
        onOpenSettings={() => setIsSettingsOpen(true)}
        onSeedDemo={() => handleSeedDemo(false)}
        isSeeding={isSeeding}
      />

      {/* Analytics Summary */}
      <AnalyticsBar
        evaluations={evaluations}
        resumesCount={resumes.length}
      />

      {/* Main Dashboard Layout */}
      <main className="dashboard-grid">
        {/* Left Side: Job Requirements & Resume Ingestion */}
        <aside>
          <JobSelector
            jobs={jobs}
            selectedJobId={selectedJobId}
            onSelectJob={handleSelectJob}
            onCreateJob={handleCreateJob}
          />

          <ResumeUploader
            resumes={resumes}
            onUpload={handleUploadResumes}
            onRunScreening={handleRunScreening}
            isUploading={isUploading}
            isScreening={isScreening}
            selectedJobTitle={activeJob?.title}
          />
        </aside>

        {/* Right Side: Candidate Leaderboard & Results */}
        <section>
          <CandidateLeaderboard
            evaluations={evaluations}
            onSelectCandidate={(cand) => setSelectedCandidate(cand)}
            onUpdateStatus={handleUpdateStatus}
            onExportCsv={handleExportCsv}
            activeJobTitle={activeJob?.title}
          />
        </section>
      </main>

      {/* Candidate Deep-Dive Modal */}
      {selectedCandidate && (
        <CandidateModal
          candidate={selectedCandidate}
          onClose={() => setSelectedCandidate(null)}
          onUpdateStatus={handleUpdateStatus}
        />
      )}

      {/* Settings Modal */}
      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
        configStatus={configStatus}
        onSaveKeys={handleSaveKeys}
      />
    </div>
  );
}
