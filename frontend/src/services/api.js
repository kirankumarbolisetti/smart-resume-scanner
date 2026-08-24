const API_BASE =
  import.meta.env.VITE_API_BASE_URL ||
  (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1"
    ? "http://localhost:8000/api"
    : "/api");

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`);
  return res.json();
}

export async function fetchJobs() {
  const res = await fetch(`${API_BASE}/jobs`);
  if (!res.ok) throw new Error("Failed to fetch jobs");
  return res.json();
}

export async function createJob(jobData) {
  const res = await fetch(`${API_BASE}/jobs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(jobData),
  });
  if (!res.ok) throw new Error("Failed to create job");
  return res.json();
}

export async function fetchResumes(searchQuery = "") {
  const url = searchQuery
    ? `${API_BASE}/resumes?query=${encodeURIComponent(searchQuery)}`
    : `${API_BASE}/resumes`;
  const res = await fetch(url);
  if (!res.ok) throw new Error("Failed to fetch resumes");
  return res.json();
}

export async function uploadResumes(files) {
  const formData = new FormData();
  for (const file of files) {
    formData.append("files", file);
  }
  const res = await fetch(`${API_BASE}/resumes/upload`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) throw new Error("Failed to upload resumes");
  return res.json();
}

export async function evaluateJob(jobId, resumeIds = null) {
  const payload = { job_id: jobId };
  if (resumeIds && resumeIds.length > 0) {
    payload.resume_ids = resumeIds;
  }
  const res = await fetch(`${API_BASE}/evaluate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to evaluate resumes");
  return res.json();
}

export async function fetchEvaluations(jobId = null, status = null) {
  let url = `${API_BASE}/evaluations?`;
  if (jobId) url += `job_id=${jobId}&`;
  if (status) url += `status=${status}&`;
  const res = await fetch(url);
  if (!res.ok) throw new Error("Failed to fetch evaluations");
  return res.json();
}

export async function updateCandidateStatus(evalId, status) {
  const res = await fetch(`${API_BASE}/evaluations/${evalId}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  if (!res.ok) throw new Error("Failed to update status");
  return res.json();
}

export async function seedDemoData() {
  const res = await fetch(`${API_BASE}/demo/seed`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Failed to seed demo data");
  return res.json();
}

export async function fetchConfigStatus() {
  const res = await fetch(`${API_BASE}/config/status`);
  if (!res.ok) throw new Error("Failed to fetch config status");
  return res.json();
}

export async function saveApiKeys(keys) {
  const res = await fetch(`${API_BASE}/config/keys`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(keys),
  });
  if (!res.ok) throw new Error("Failed to save API keys");
  return res.json();
}

export function getExportCsvUrl(jobId = null) {
  return jobId ? `${API_BASE}/export/csv?job_id=${jobId}` : `${API_BASE}/export/csv`;
}
