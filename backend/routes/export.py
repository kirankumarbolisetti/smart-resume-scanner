import io
import csv
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse, Response
from sqlalchemy.orm import Session
from ..database import get_db, EvaluationModel, JobDescriptionModel

router = APIRouter(prefix="/api/export", tags=["Export"])


@router.get("/csv")
def export_evaluations_csv(
    job_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Export screening evaluations as a downloadable CSV report."""
    q = db.query(EvaluationModel)
    if job_id:
        q = q.filter(EvaluationModel.job_id == job_id)
    if status:
        q = q.filter(EvaluationModel.status == status)

    evaluations = q.order_by(EvaluationModel.fit_score.desc()).all()
    if not evaluations:
        raise HTTPException(status_code=404, detail="No evaluation records found to export.")

    output = io.StringIO()
    writer = csv.writer(output)

    # Write Header
    writer.writerow([
        "Evaluation ID",
        "Candidate Name",
        "Candidate Email",
        "Resume Filename",
        "Job Title",
        "Fit Score (1-10)",
        "Match Percentage (%)",
        "Status",
        "Verdict",
        "Matched Skills",
        "Missing Skills",
        "Strengths",
        "Gaps",
        "Recruiter Justification",
        "Evaluation Date"
    ])

    for ev in evaluations:
        eval_dict = ev.to_dict()
        breakdown = eval_dict.get("breakdown", {})
        matched_str = ", ".join(breakdown.get("matched_skills", []))
        missing_str = ", ".join(breakdown.get("missing_skills", []))
        strengths_str = " | ".join(eval_dict.get("strengths", []))
        gaps_str = " | ".join(eval_dict.get("gaps", []))

        writer.writerow([
            ev.id,
            eval_dict.get("candidate_name", "N/A"),
            eval_dict.get("candidate_email", "N/A"),
            eval_dict.get("resume_filename", "N/A"),
            eval_dict.get("job_title", "N/A"),
            eval_dict.get("fit_score", 0),
            eval_dict.get("match_percentage", 0),
            ev.status,
            ev.verdict,
            matched_str,
            missing_str,
            strengths_str,
            gaps_str,
            ev.justification,
            eval_dict.get("evaluated_at", "")
        ])

    output.seek(0)
    filename = f"resume_screening_report_{job_id or 'all'}.csv"
    
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode("utf-8-sig")),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/json")
def export_evaluations_json(
    job_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Export screening evaluations as a structured JSON response."""
    q = db.query(EvaluationModel)
    if job_id:
        q = q.filter(EvaluationModel.job_id == job_id)
    if status:
        q = q.filter(EvaluationModel.status == status)

    evaluations = q.order_by(EvaluationModel.fit_score.desc()).all()
    results = [e.to_dict() for e in evaluations]
    return {
        "export_date": "2026-08-24",
        "total_records": len(results),
        "data": results
    }
