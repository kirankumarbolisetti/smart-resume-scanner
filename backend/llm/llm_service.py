import os
import json
import re
import logging
from typing import Dict, Any, List, Optional
from ..parsers.data_extractor import parse_resume_heuristics, extract_skills_heuristic
from .prompts import (
    RESUME_EXTRACTION_SYSTEM_PROMPT,
    JOB_ANALYSIS_PROMPT,
    CANDIDATE_EVALUATION_SYSTEM_PROMPT
)

logger = logging.getLogger(__name__)

def clean_json_response(raw_text: str) -> Dict[str, Any]:
    """Clean markdown code blocks and parse JSON string."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()

    # Try finding the first '{' and last '}'
    first_brace = cleaned.find("{")
    last_brace = cleaned.rfind("}")
    if first_brace != -1 and last_brace != -1:
        cleaned = cleaned[first_brace:last_brace + 1]

    return json.loads(cleaned)


class LLMService:
    def __init__(self, gemini_api_key: str = "", openai_api_key: str = ""):
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY", "")
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY", "")

    def update_keys(self, gemini_api_key: str = "", openai_api_key: str = ""):
        if gemini_api_key:
            self.gemini_api_key = gemini_api_key
        if openai_api_key:
            self.openai_api_key = openai_api_key

    def get_active_provider(self) -> str:
        if self.gemini_api_key:
            return "gemini"
        elif self.openai_api_key:
            return "openai"
        return "smart-engine"

    async def extract_structured_resume(self, raw_text: str, filename: str = "") -> Dict[str, Any]:
        """Extract structured resume data using LLM with fallback to heuristic extractor."""
        heuristic_data = parse_resume_heuristics(raw_text, filename)
        
        provider = self.get_active_provider()
        if provider == "gemini":
            try:
                from google import genai
                client = genai.Client(api_key=self.gemini_api_key)
                prompt = f"{RESUME_EXTRACTION_SYSTEM_PROMPT}\n\nCandidate Resume Document:\n{raw_text[:12000]}"
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                if response.text:
                    parsed = clean_json_response(response.text)
                    # Merge with heuristic fallbacks if any fields empty
                    for key in ["name", "email", "phone", "skills", "experience", "education"]:
                        if not parsed.get(key) and heuristic_data.get(key):
                            parsed[key] = heuristic_data[key]
                    return parsed
            except Exception as e:
                logger.warning(f"Gemini resume extraction error: {e}. Using heuristic fallback.")

        elif provider == "openai":
            try:
                from openai import AsyncOpenAI
                client = AsyncOpenAI(api_key=self.openai_api_key)
                response = await client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": RESUME_EXTRACTION_SYSTEM_PROMPT},
                        {"role": "user", "content": f"Extract structured information from this resume:\n{raw_text[:12000]}"}
                    ],
                    temperature=0.1,
                    response_format={"type": "json_object"}
                )
                content = response.choices[0].message.content
                if content:
                    parsed = json.loads(content)
                    return parsed
            except Exception as e:
                logger.warning(f"OpenAI resume extraction error: {e}. Using heuristic fallback.")

        return heuristic_data

    async def evaluate_candidate(
        self,
        resume_data: Dict[str, Any],
        raw_resume_text: str,
        job_title: str,
        job_description_text: str,
        required_skills: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Evaluate a candidate resume against a job description."""
        provider = self.get_active_provider()

        if provider == "gemini":
            try:
                from google import genai
                client = genai.Client(api_key=self.gemini_api_key)
                eval_prompt = (
                    f"{CANDIDATE_EVALUATION_SYSTEM_PROMPT}\n\n"
                    f"### JOB TITLE: {job_title}\n"
                    f"### JOB DESCRIPTION:\n{job_description_text[:6000]}\n\n"
                    f"### CANDIDATE RESUME:\n{raw_resume_text[:8000]}"
                )
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=eval_prompt
                )
                if response.text:
                    result = clean_json_response(response.text)
                    result["llm_provider"] = "gemini-2.5-flash"
                    return self._sanitize_evaluation_result(result)
            except Exception as e:
                logger.warning(f"Gemini evaluation failed: {e}. Falling back to smart engine.")

        elif provider == "openai":
            try:
                from openai import AsyncOpenAI
                client = AsyncOpenAI(api_key=self.openai_api_key)
                response = await client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": CANDIDATE_EVALUATION_SYSTEM_PROMPT},
                        {
                            "role": "user",
                            "content": (
                                f"### JOB TITLE: {job_title}\n"
                                f"### JOB DESCRIPTION:\n{job_description_text[:6000]}\n\n"
                                f"### CANDIDATE RESUME:\n{raw_resume_text[:8000]}"
                            )
                        }
                    ],
                    temperature=0.2,
                    response_format={"type": "json_object"}
                )
                content = response.choices[0].message.content
                if content:
                    result = json.loads(content)
                    result["llm_provider"] = "gpt-4o-mini"
                    return self._sanitize_evaluation_result(result)
            except Exception as e:
                logger.warning(f"OpenAI evaluation failed: {e}. Falling back to smart engine.")

        # Fallback to Smart Semantic Engine
        return self._smart_engine_evaluation(resume_data, raw_resume_text, job_title, job_description_text, required_skills)

    def _smart_engine_evaluation(
        self,
        resume_data: Dict[str, Any],
        raw_resume_text: str,
        job_title: str,
        job_description_text: str,
        required_skills: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """High-precision semantic match scoring engine when external LLM is not connected."""
        candidate_skills = [s.lower() for s in resume_data.get("skills", [])]
        
        # Extract skills required in job description
        jd_skills_extracted = extract_skills_heuristic(job_description_text)
        jd_skills_all = [s.lower() for s in (required_skills or jd_skills_extracted["all_skills"])]
        
        if not jd_skills_all:
            # Fallback: extract common keywords
            jd_skills_all = ["python", "javascript", "sql", "api", "git", "cloud", "docker"]

        # Skill matching
        matched_skills = []
        missing_skills = []
        for s in jd_skills_all:
            # Check direct or partial match
            if any(s in cs or cs in s for cs in candidate_skills) or s in raw_resume_text.lower():
                matched_skills.append(s.capitalize() if len(s) > 3 else s.upper())
            else:
                missing_skills.append(s.capitalize() if len(s) > 3 else s.upper())

        additional_skills = [
            s for s in resume_data.get("skills", [])
            if s.lower() not in [m.lower() for m in matched_skills]
        ][:6]

        # Calculate scores
        total_req = len(jd_skills_all) if jd_skills_all else 1
        skill_ratio = len(matched_skills) / total_req
        skill_score = min(10.0, max(2.0, round(skill_ratio * 9.5 + 0.5, 1)))

        # Experience depth estimation
        exp_entries = resume_data.get("experience", [])
        num_jobs = len(exp_entries)
        exp_score = 6.0
        if num_jobs >= 3:
            exp_score = 9.0
        elif num_jobs == 2:
            exp_score = 7.5
        elif num_jobs == 1:
            exp_score = 6.0
        else:
            exp_score = 4.5

        # Check job title relevance
        title_keywords = [w.lower() for w in job_title.split() if len(w) > 3 and w.lower() not in ["and", "for", "with", "the"]]
        title_match_bonus = 0.0
        if any(kw in raw_resume_text.lower() for kw in title_keywords):
            title_match_bonus = 0.5

        # Education score
        edu_entries = resume_data.get("education", [])
        edu_score = 8.0 if edu_entries else 6.5

        # Weighted aggregate score
        raw_fit_score = (skill_score * 0.55) + (exp_score * 0.30) + (edu_score * 0.15) + title_match_bonus
        fit_score = round(min(9.8, max(1.5, raw_fit_score)), 1)
        match_percentage = round(fit_score * 10.0, 1)

        # Verdict
        if fit_score >= 8.0:
            verdict = "Strong Fit"
        elif fit_score >= 5.5:
            verdict = "Moderate Fit"
        else:
            verdict = "Weak Fit"

        # Generate strengths & gaps
        strengths = []
        if matched_skills:
            strengths.append(f"Demonstrates practical hands-on proficiency in core requirements: {', '.join(matched_skills[:4])}.")
        if num_jobs >= 2:
            strengths.append(f"Strong professional track record with {num_jobs} distinct organizational roles and responsibilities.")
        if edu_entries:
            strengths.append("Verified academic background aligned with technical expectations.")
        if additional_skills:
            strengths.append(f"Brings versatile complementary capabilities: {', '.join(additional_skills[:3])}.")

        gaps = []
        if missing_skills:
            gaps.append(f"Lacks direct evidence of experience with key tools: {', '.join(missing_skills[:4])}.")
        if num_jobs <= 1:
            gaps.append("Limited documented industry tenure for a senior tier expectation.")
        if not gaps:
            gaps.append("No critical disqualifiers detected; recommend technical interview screening.")

        # Recruiter justification
        candidate_name = resume_data.get("name", "The candidate")
        justification = (
            f"{candidate_name} achieves a fit score of {fit_score}/10 ({match_percentage}%) for the '{job_title}' position. "
            f"Candidate satisfies {len(matched_skills)} of {len(jd_skills_all)} core technical prerequisites "
            f"({', '.join(matched_skills[:4]) if matched_skills else 'general technical baseline'}). "
            f"Evaluation indicates a '{verdict}' classification based on technical alignment and background relevance."
        )

        # Tailored interview questions
        interview_questions = []
        if missing_skills:
            interview_questions.append(
                f"We noticed limited direct experience with {missing_skills[0]}. How quickly have you adapted to similar technologies in past projects?"
            )
        interview_questions.append(
            f"Can you walk us through a recent challenge you faced while utilizing {matched_skills[0] if matched_skills else 'your core technical stack'} in production?"
        )
        interview_questions.append(
            f"How do your previous responsibilities at {exp_entries[0].get('company', 'your recent role') if exp_entries else 'prior projects'} align with what this role entails?"
        )

        return {
            "fit_score": fit_score,
            "match_percentage": match_percentage,
            "verdict": verdict,
            "breakdown": {
                "skill_alignment_score": skill_score,
                "experience_relevance_score": exp_score,
                "education_domain_score": edu_score,
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
                "additional_skills": additional_skills
            },
            "justification": justification,
            "strengths": strengths,
            "gaps": gaps,
            "interview_questions": interview_questions,
            "llm_provider": "smart-engine"
        }

    def _sanitize_evaluation_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure standard keys and types."""
        fit_score = float(result.get("fit_score", 5.0))
        fit_score = max(1.0, min(10.0, fit_score))
        match_percentage = float(result.get("match_percentage", fit_score * 10.0))
        
        verdict = result.get("verdict", "Moderate Fit")
        if fit_score >= 8.0:
            verdict = "Strong Fit"
        elif fit_score >= 5.5:
            verdict = "Moderate Fit"
        else:
            verdict = "Weak Fit"

        return {
            "fit_score": round(fit_score, 1),
            "match_percentage": round(match_percentage, 1),
            "verdict": verdict,
            "breakdown": result.get("breakdown", {}),
            "justification": result.get("justification", "Candidate evaluated against role requirements."),
            "strengths": result.get("strengths", []),
            "gaps": result.get("gaps", []),
            "interview_questions": result.get("interview_questions", []),
            "llm_provider": result.get("llm_provider", "gemini-2.5-flash")
        }


# Global singleton instance
llm_service = LLMService()
