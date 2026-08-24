import os
import json
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import init_db
from backend.parsers.data_extractor import extract_skills_heuristic, parse_resume_heuristics
from backend.llm.llm_service import llm_service

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_test_db():
    init_db()


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_skill_extraction():
    sample_text = """
    Experienced engineer proficient in Python, FastAPI, React, Docker, and PostgreSQL.
    Also experienced with AWS, Git, and Machine Learning.
    """
    skills = extract_skills_heuristic(sample_text)
    assert "Python" in skills["all_skills"]
    assert "FastAPI" in skills["all_skills"]
    assert "React" in skills["all_skills"]
    assert "Docker" in skills["all_skills"]
    assert "PostgreSQL" in skills["all_skills"]


def test_resume_parser_heuristics():
    sample_resume = """
    JANE DOE
    jane.doe@example.com | +1 (555) 123-4567 | linkedin.com/in/janedoe

    SUMMARY
    Senior Software Engineer with 5+ years of experience building Python APIs and React web applications.

    WORK EXPERIENCE
    Senior Engineer | CloudTech Inc | Jan 2020 - Present
    - Designed scalable microservices in FastAPI.
    - Mentored junior engineers.

    EDUCATION
    B.S. in Computer Science | University of Washington | 2019
    """
    data = parse_resume_heuristics(sample_resume, "Jane_Doe_Resume.txt")
    assert "Jane Doe" in data["name"]
    assert data["email"] == "jane.doe@example.com"
    assert "Python" in data["skills"]
    assert len(data["experience"]) > 0


def test_demo_seed_and_evaluations():
    # Seed data
    seed_res = client.post("/api/demo/seed")
    assert seed_res.status_code == 200
    data = seed_res.json()
    assert data["status"] == "success"
    assert data["jobs_seeded"] > 0
    assert data["resumes_seeded"] > 0

    # List jobs
    jobs_res = client.get("/api/jobs")
    assert jobs_res.status_code == 200
    jobs = jobs_res.json()
    assert len(jobs) >= 3

    # List resumes
    resumes_res = client.get("/api/resumes")
    assert resumes_res.status_code == 200
    resumes = resumes_res.json()
    assert len(resumes) >= 5

    # Run evaluation
    job_id = jobs[0]["id"]
    eval_res = client.post("/api/evaluate", json={"job_id": job_id})
    assert eval_res.status_code == 200
    eval_data = eval_res.json()
    assert eval_data["status"] == "success"
    assert len(eval_data["results"]) > 0

    top_candidate = eval_data["results"][0]
    assert "fit_score" in top_candidate
    assert top_candidate["fit_score"] >= 1.0 and top_candidate["fit_score"] <= 10.0
    assert "justification" in top_candidate
    assert len(top_candidate["strengths"]) > 0

    # Update candidate status
    eval_id = top_candidate["id"]
    patch_res = client.patch(f"/api/evaluations/{eval_id}/status", json={"status": "shortlisted"})
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "shortlisted"

    # Export CSV
    csv_res = client.get(f"/api/export/csv?job_id={job_id}")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    assert "Fit Score" in csv_res.text
