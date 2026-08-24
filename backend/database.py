import json
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

Base = declarative_base()

def utc_now():
    return datetime.now(timezone.utc)

class ResumeModel(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), default="text/plain")
    file_size = Column(Integer, default=0)
    raw_text = Column(Text, nullable=False)
    name = Column(String(255), default="")
    email = Column(String(255), default="")
    phone = Column(String(100), default="")
    structured_data = Column(Text, default="{}") # JSON string of skills, experience, education
    created_at = Column(DateTime, default=utc_now)

    evaluations = relationship("EvaluationModel", back_populates="resume", cascade="all, delete-orphan")

    def to_dict(self) -> Dict[str, Any]:
        data = {
            "id": self.id,
            "filename": self.filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "raw_text": self.raw_text,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "structured_data": json.loads(self.structured_data) if self.structured_data else {},
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        return data


class JobDescriptionModel(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    company = Column(String(255), default="")
    department = Column(String(255), default="")
    raw_text = Column(Text, nullable=False)
    required_skills = Column(Text, default="[]") # JSON list
    nice_to_have_skills = Column(Text, default="[]") # JSON list
    min_experience_years = Column(Integer, default=0)
    created_at = Column(DateTime, default=utc_now)

    evaluations = relationship("EvaluationModel", back_populates="job", cascade="all, delete-orphan")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "company": self.company,
            "department": self.department,
            "raw_text": self.raw_text,
            "required_skills": json.loads(self.required_skills) if self.required_skills else [],
            "nice_to_have_skills": json.loads(self.nice_to_have_skills) if self.nice_to_have_skills else [],
            "min_experience_years": self.min_experience_years,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class EvaluationModel(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False)
    
    fit_score = Column(Float, nullable=False) # 1.0 - 10.0
    match_percentage = Column(Float, default=0.0) # 0 - 100%
    status = Column(String(50), default="under_review") # shortlisted, under_review, rejected
    verdict = Column(String(50), default="Moderate Fit") # Strong Fit, Moderate Fit, Weak Fit
    justification = Column(Text, default="")
    breakdown = Column(Text, default="{}") # JSON: skill_score, exp_score, edu_score, etc.
    strengths = Column(Text, default="[]") # JSON list of strings
    gaps = Column(Text, default="[]") # JSON list of strings
    interview_questions = Column(Text, default="[]") # JSON list of strings
    llm_provider = Column(String(50), default="smart-engine")
    evaluated_at = Column(DateTime, default=utc_now)

    resume = relationship("ResumeModel", back_populates="evaluations")
    job = relationship("JobDescriptionModel", back_populates="evaluations")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "resume_id": self.resume_id,
            "job_id": self.job_id,
            "fit_score": round(self.fit_score, 1),
            "match_percentage": round(self.match_percentage, 1),
            "status": self.status,
            "verdict": self.verdict,
            "justification": self.justification,
            "breakdown": json.loads(self.breakdown) if self.breakdown else {},
            "strengths": json.loads(self.strengths) if self.strengths else [],
            "gaps": json.loads(self.gaps) if self.gaps else [],
            "interview_questions": json.loads(self.interview_questions) if self.interview_questions else [],
            "llm_provider": self.llm_provider,
            "evaluated_at": self.evaluated_at.isoformat() if self.evaluated_at else None,
            "candidate_name": self.resume.name if self.resume else "",
            "candidate_email": self.resume.email if self.resume else "",
            "resume_filename": self.resume.filename if self.resume else "",
            "job_title": self.job.title if self.job else "",
        }


# Database connection helpers
from .config import DB_PATH

DATABASE_URL = f"sqlite:///{DB_PATH}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
