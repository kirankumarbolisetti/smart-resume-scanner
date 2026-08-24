import json
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db, ResumeModel, JobDescriptionModel, EvaluationModel
from ..llm.llm_service import llm_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["Evaluations"])


class EvaluateBatchRequest(BaseModel):
    job_id: int = Field(..., json_schema_extra={"example": 1})
    resume_ids: Optional[List[int]] = Field(default=None, description="Optional subset of resume IDs to evaluate. If empty, evaluates all.")


class StatusUpdateRequest(BaseModel):
    status: str = Field(..., json_schema_extra={"example": "shortlisted"}) # shortlisted, under_review, rejected


class KeyConfigRequest(BaseModel):
    gemini_api_key: Optional[str] = ""
    openai_api_key: Optional[str] = ""


@router.post("/evaluate")
async def evaluate_resumes(payload: EvaluateBatchRequest, db: Session = Depends(get_db)):
    """Evaluate candidate resumes against a Job Description and compute match scores."""
    job = db.query(JobDescriptionModel).filter(JobDescriptionModel.id == payload.job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")

    job_dict = job.to_dict()
    required_skills = job_dict.get("required_skills", [])

    # Fetch candidate resumes
    query = db.query(ResumeModel)
    if payload.resume_ids:
        query = query.filter(ResumeModel.id.in_(payload.resume_ids))
    resumes = query.all()

    if not resumes:
        raise HTTPException(status_code=400, detail="No resumes available for evaluation.")

    evaluations = []
    for resume in resumes:
        resume_data = json.loads(resume.structured_data) if resume.structured_data else {}
        
        # Run LLM / Semantic Evaluation
        eval_result = await llm_service.evaluate_candidate(
            resume_data=resume_data,
            raw_resume_text=resume.raw_text,
            job_title=job.title,
            job_description_text=job.raw_text,
            required_skills=required_skills
        )

        fit_score = eval_result["fit_score"]
        # Default status based on fit score
        default_status = "shortlisted" if fit_score >= 7.5 else "under_review"

        # Check if an existing evaluation for (resume_id, job_id) exists
        existing_eval = db.query(EvaluationModel).filter(
            EvaluationModel.resume_id == resume.id,
            EvaluationModel.job_id == job.id
        ).first()

        if existing_eval:
            existing_eval.fit_score = fit_score
            existing_eval.match_percentage = eval_result.get("match_percentage", fit_score * 10)
            existing_eval.verdict = eval_result.get("verdict", "Moderate Fit")
            existing_eval.justification = eval_result.get("justification", "")
            existing_eval.breakdown = json.dumps(eval_result.get("breakdown", {}))
            existing_eval.strengths = json.dumps(eval_result.get("strengths", []))
            existing_eval.gaps = json.dumps(eval_result.get("gaps", []))
            existing_eval.interview_questions = json.dumps(eval_result.get("interview_questions", []))
            existing_eval.llm_provider = eval_result.get("llm_provider", "smart-engine")
            evaluation_record = existing_eval
        else:
            evaluation_record = EvaluationModel(
                resume_id=resume.id,
                job_id=job.id,
                fit_score=fit_score,
                match_percentage=eval_result.get("match_percentage", fit_score * 10),
                status=default_status,
                verdict=eval_result.get("verdict", "Moderate Fit"),
                justification=eval_result.get("justification", ""),
                breakdown=json.dumps(eval_result.get("breakdown", {})),
                strengths=json.dumps(eval_result.get("strengths", [])),
                gaps=json.dumps(eval_result.get("gaps", [])),
                interview_questions=json.dumps(eval_result.get("interview_questions", [])),
                llm_provider=eval_result.get("llm_provider", "smart-engine")
            )
            db.add(evaluation_record)

        db.commit()
        db.refresh(evaluation_record)
        evaluations.append(evaluation_record.to_dict())

    # Sort evaluations by fit_score descending
    evaluations.sort(key=lambda x: x["fit_score"], reverse=True)

    return {
        "status": "success",
        "job_id": job.id,
        "job_title": job.title,
        "count": len(evaluations),
        "results": evaluations
    }


@router.get("/evaluations")
def list_evaluations(
    job_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    min_score: Optional[float] = Query(None),
    db: Session = Depends(get_db)
):
    """Retrieve candidate evaluations with filtering and ranking."""
    q = db.query(EvaluationModel)
    if job_id:
        q = q.filter(EvaluationModel.job_id == job_id)
    if status:
        q = q.filter(EvaluationModel.status == status)
    if min_score is not None:
        q = q.filter(EvaluationModel.fit_score >= min_score)

    q = q.order_by(EvaluationModel.fit_score.desc())
    evals = q.all()
    return [e.to_dict() for e in evals]


@router.get("/evaluations/{eval_id}")
def get_evaluation(eval_id: int, db: Session = Depends(get_db)):
    """Retrieve full evaluation details."""
    evaluation = db.query(EvaluationModel).filter(EvaluationModel.id == eval_id).first()
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    return evaluation.to_dict()


@router.patch("/evaluations/{eval_id}/status")
def update_candidate_status(
    eval_id: int,
    payload: StatusUpdateRequest,
    db: Session = Depends(get_db)
):
    """Update candidate recruitment status (shortlisted, under_review, rejected)."""
    valid_statuses = ["shortlisted", "under_review", "rejected"]
    if payload.status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status '{payload.status}'. Must be one of {valid_statuses}."
        )

    evaluation = db.query(EvaluationModel).filter(EvaluationModel.id == eval_id).first()
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    evaluation.status = payload.status
    db.commit()
    db.refresh(evaluation)
    return evaluation.to_dict()


@router.post("/config/keys")
def configure_api_keys(payload: KeyConfigRequest):
    """Dynamically configure LLM API keys."""
    llm_service.update_keys(
        gemini_api_key=payload.gemini_api_key or "",
        openai_api_key=payload.openai_api_key or ""
    )
    return {
        "status": "success",
        "active_provider": llm_service.get_active_provider(),
        "gemini_set": bool(llm_service.gemini_api_key),
        "openai_set": bool(llm_service.openai_api_key)
    }


@router.get("/config/status")
def get_config_status():
    """Check LLM provider connectivity status."""
    return {
        "active_provider": llm_service.get_active_provider(),
        "has_gemini": bool(llm_service.gemini_api_key),
        "has_openai": bool(llm_service.openai_api_key),
        "model_version": "gemini-2.5-flash / gpt-4o-mini / smart-engine"
    }
