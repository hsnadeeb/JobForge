from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.crud import jobs as jobs_crud
from app.crud import profile as profile_crud
from app.crud import applications as app_crud
from app.services.cover_letter import generate_cover_letter
from app.services.resume_tailor import tailor_resume, generate_pdf
from app.services import ai as ai_service
from app.schemas.job import TailorRequest, CoverLetterRequest

router = APIRouter(prefix="/tools", tags=["tools"])


@router.post("/tailor")
def tailor(req: TailorRequest, db: Session = Depends(get_db)):
    job = jobs_crud.get_job(db, req.job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    profile = profile_crud.get_profile(db)
    if not profile:
        raise HTTPException(400, "No profile found. Upload a resume first.")

    if not ai_service.is_available():
        raise HTTPException(400, "AI not configured. Set GEMINI_API_KEY or OPENAI_API_KEY.")

    profile_dict = {
        "full_name": profile.full_name,
        "summary": profile.summary,
        "skills": profile.skills,
        "experience": profile.experience,
        "education": profile.education,
    }

    job_dict = {
        "title": job.title,
        "company": job.company,
        "description": job.description,
    }

    tailored_text = tailor_resume(profile_dict, job_dict)
    output_path = f"tailored/{job.id}_tailored_resume.txt"
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(tailored_text)

    pdf_path = output_path.replace(".txt", ".pdf")
    try:
        generate_pdf(tailored_text, pdf_path)
        final_path = pdf_path
    except Exception:
        final_path = output_path

    app_crud.update_application(db, job.id, tailored_resume_path=final_path)

    return {"message": "Resume tailored", "text": tailored_text, "file": final_path}


@router.post("/cover-letter")
def cover_letter(req: CoverLetterRequest, db: Session = Depends(get_db)):
    job = jobs_crud.get_job(db, req.job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    profile = profile_crud.get_profile(db)
    if not profile:
        raise HTTPException(400, "No profile found. Upload a resume first.")

    if not ai_service.is_available():
        raise HTTPException(400, "AI not configured. Set GEMINI_API_KEY or OPENAI_API_KEY.")

    profile_dict = {
        "full_name": profile.full_name,
        "summary": profile.summary,
        "skills": profile.skills,
    }

    job_dict = {
        "title": job.title,
        "company": job.company,
        "description": job.description,
    }

    letter = generate_cover_letter(profile_dict, job_dict)
    app_crud.update_application(db, job.id, cover_letter=letter)

    return {"cover_letter": letter}
