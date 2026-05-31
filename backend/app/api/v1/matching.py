from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.crud import jobs as jobs_crud
from app.crud import profile as profile_crud
from app.services.job_matcher import match_job_with_profile, keyword_match_score
from app.services import ai as ai_service

router = APIRouter(prefix="/matching", tags=["matching"])


def _parse_skills_to_list(skills_raw) -> list[str]:
    import json
    if not skills_raw:
        return []
    if isinstance(skills_raw, list):
        return [str(s).strip().lower() for s in skills_raw if s]
    if isinstance(skills_raw, str):
        try:
            parsed = json.loads(skills_raw)
            if isinstance(parsed, list):
                return [str(s).strip().lower() for s in parsed if s]
        except (json.JSONDecodeError, TypeError):
            pass
        return [s.strip().lower() for s in skills_raw.split(",") if s.strip()]
    return []


@router.post("/jobs/{job_id}")
def match_single_job(job_id: int, db: Session = Depends(get_db)):
    job = jobs_crud.get_job(db, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    profile = profile_crud.get_profile(db)
    if not profile:
        raise HTTPException(400, "No profile found. Upload a resume first.")

    job_dict = {
        "title": job.title,
        "company": job.company,
        "description": job.description,
        "location": job.location,
        "job_type": job.job_type,
        "is_remote": job.is_remote,
    }

    profile_dict = {
        "skills": profile.skills,
        "experience": profile.experience,
        "education": profile.education,
        "seniority": profile.seniority,
        "summary": profile.summary,
        "target_role": getattr(profile, "target_role", ""),
        "preferred_locations": getattr(profile, "preferred_locations", ""),
        "open_to_remote": getattr(profile, "open_to_remote", True),
    }

    score, reasoning = match_job_with_profile(job_dict, profile_dict)
    jobs_crud.update_job_match(db, job.id, score, reasoning)

    return {"score": score, "reasoning": reasoning}


@router.post("/all")
def match_all_jobs(db: Session = Depends(get_db)):
    profile = profile_crud.get_profile(db)
    if not profile:
        raise HTTPException(400, "No profile found. Upload a resume first.")

    jobs = jobs_crud.get_jobs(db, limit=1000)
    matched = 0

    profile_dict = {
        "skills": profile.skills,
        "experience": profile.experience,
        "education": profile.education,
        "seniority": profile.seniority,
        "summary": profile.summary,
        "target_role": getattr(profile, "target_role", ""),
        "preferred_locations": getattr(profile, "preferred_locations", ""),
        "open_to_remote": getattr(profile, "open_to_remote", True),
    }

    for job in jobs:
        job_dict = {
            "title": job.title,
            "company": job.company,
            "description": job.description,
            "location": job.location,
            "job_type": job.job_type,
            "is_remote": job.is_remote,
        }

        try:
            score, reasoning = match_job_with_profile(job_dict, profile_dict)
        except Exception:
            profile_skills = _parse_skills_to_list(profile.skills)
            score = keyword_match_score(job_dict, profile_skills)
            reasoning = "Fallback keyword match."

        jobs_crud.update_job_match(db, job.id, score, reasoning)
        matched += 1

    return {"message": f"Matched {matched} jobs"}
