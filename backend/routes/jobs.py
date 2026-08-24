import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db, JobDescriptionModel
from ..parsers.data_extractor import extract_skills_heuristic

router = APIRouter(prefix="/api/jobs", tags=["Job Descriptions"])


class JobCreateRequest(BaseModel):
    title: str = Field(..., json_schema_extra={"example": "Senior Full-Stack Engineer"})
    company: Optional[str] = Field("", json_schema_extra={"example": "Acme Corp"})
    department: Optional[str] = Field("", json_schema_extra={"example": "Engineering"})
    raw_text: str = Field(..., json_schema_extra={"example": "We are looking for a Senior Full-Stack Engineer..."})
    required_skills: Optional[List[str]] = Field(default_factory=list)
    nice_to_have_skills: Optional[List[str]] = Field(default_factory=list)
    min_experience_years: Optional[int] = Field(0, json_schema_extra={"example": 5})


class JobUpdateRequest(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    department: Optional[str] = None
    raw_text: Optional[str] = None
    required_skills: Optional[List[str]] = None
    nice_to_have_skills: Optional[List[str]] = None
    min_experience_years: Optional[int] = None


@router.post("")
def create_job(payload: JobCreateRequest, db: Session = Depends(get_db)):
    """Create and save a new Job Description."""
    # If required_skills empty, auto-extract from text
    required_skills = payload.required_skills
    if not required_skills:
        extracted = extract_skills_heuristic(payload.raw_text)
        required_skills = extracted.get("all_skills", [])[:8]

    job = JobDescriptionModel(
        title=payload.title,
        company=payload.company or "",
        department=payload.department or "",
        raw_text=payload.raw_text,
        required_skills=json.dumps(required_skills),
        nice_to_have_skills=json.dumps(payload.nice_to_have_skills or []),
        min_experience_years=payload.min_experience_years or 0
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job.to_dict()


@router.get("")
def list_jobs(db: Session = Depends(get_db)):
    """List all saved Job Descriptions."""
    jobs = db.query(JobDescriptionModel).order_by(JobDescriptionModel.created_at.desc()).all()
    return [j.to_dict() for j in jobs]


@router.get("/{job_id}")
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Get single Job Description."""
    job = db.query(JobDescriptionModel).filter(JobDescriptionModel.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
    return job.to_dict()


@router.put("/{job_id}")
def update_job(job_id: int, payload: JobUpdateRequest, db: Session = Depends(get_db)):
    """Update an existing Job Description."""
    job = db.query(JobDescriptionModel).filter(JobDescriptionModel.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")

    if payload.title is not None:
        job.title = payload.title
    if payload.company is not None:
        job.company = payload.company
    if payload.department is not None:
        job.department = payload.department
    if payload.raw_text is not None:
        job.raw_text = payload.raw_text
    if payload.required_skills is not None:
        job.required_skills = json.dumps(payload.required_skills)
    if payload.nice_to_have_skills is not None:
        job.nice_to_have_skills = json.dumps(payload.nice_to_have_skills)
    if payload.min_experience_years is not None:
        job.min_experience_years = payload.min_experience_years

    db.commit()
    db.refresh(job)
    return job.to_dict()


@router.delete("/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db)):
    """Delete a Job Description."""
    job = db.query(JobDescriptionModel).filter(JobDescriptionModel.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")

    db.delete(job)
    db.commit()
    return {"status": "success", "message": f"Job {job_id} deleted."}
