import os
import json
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, Query
from sqlalchemy.orm import Session
from ..config import UPLOAD_DIR
from ..database import get_db, ResumeModel
from ..parsers.pdf_parser import extract_text
from ..parsers.data_extractor import parse_resume_heuristics
from ..llm.llm_service import llm_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/resumes", tags=["Resumes"])


@router.post("/upload")
async def upload_resumes(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload one or more resume files (PDF or TXT) and parse them."""
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")

    results = []
    for file in files:
        filename = file.filename or "unknown_resume.txt"
        file_bytes = await file.read()
        file_size = len(file_bytes)

        # Save to disk
        save_path = UPLOAD_DIR / filename
        with open(save_path, "wb") as f:
            f.write(file_bytes)

        # Extract text
        try:
            raw_text = extract_text(file_bytes, filename)
        except Exception as e:
            logger.error(f"Error parsing {filename}: {e}")
            raw_text = f"Error extracting text: {str(e)}"

        # Structured data extraction
        structured = await llm_service.extract_structured_resume(raw_text, filename)
        candidate_name = structured.get("name") or filename.rsplit(".", 1)[0]
        email = structured.get("email") or ""
        phone = structured.get("phone") or ""

        # Save to DB
        resume_record = ResumeModel(
            filename=filename,
            file_type=file.content_type or "application/octet-stream",
            file_size=file_size,
            raw_text=raw_text,
            name=candidate_name,
            email=email,
            phone=phone,
            structured_data=json.dumps(structured)
        )
        db.add(resume_record)
        db.commit()
        db.refresh(resume_record)

        results.append(resume_record.to_dict())

    return {
        "status": "success",
        "count": len(results),
        "resumes": results
    }


@router.get("")
def list_resumes(
    query: Optional[str] = Query(None, description="Search by name or skills"),
    db: Session = Depends(get_db)
):
    """List all parsed candidate resumes."""
    resumes_query = db.query(ResumeModel).order_by(ResumeModel.created_at.desc())
    all_resumes = resumes_query.all()
    
    if query:
        q_lower = query.lower()
        filtered = []
        for r in all_resumes:
            struct = json.loads(r.structured_data) if r.structured_data else {}
            skills_str = " ".join(struct.get("skills", [])).lower()
            if q_lower in (r.name or "").lower() or q_lower in (r.email or "").lower() or q_lower in skills_str:
                filtered.append(r.to_dict())
        return filtered

    return [r.to_dict() for r in all_resumes]


@router.get("/{resume_id}")
def get_resume(resume_id: int, db: Session = Depends(get_db)):
    """Retrieve details and structured data for a specific resume."""
    resume = db.query(ResumeModel).filter(ResumeModel.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume.to_dict()


@router.delete("/{resume_id}")
def delete_resume(resume_id: int, db: Session = Depends(get_db)):
    """Delete a resume and associated evaluations."""
    resume = db.query(ResumeModel).filter(ResumeModel.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    # Remove file from disk if exists
    file_path = UPLOAD_DIR / resume.filename
    if file_path.exists():
        try:
            file_path.unlink()
        except Exception:
            pass

    db.delete(resume)
    db.commit()
    return {"status": "success", "message": f"Resume {resume_id} deleted."}
