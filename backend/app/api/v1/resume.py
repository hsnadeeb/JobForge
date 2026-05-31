import json
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.config import settings
from app.crud import profile as profile_crud
from app.services.resume_parser import extract_text, parse_resume_with_ai, parse_resume_local
from app.schemas.resume import ResumeUploadResponse, ProfileResponse
from app.services import ai as ai_service
from app.api.v1.auth import get_optional_user_id

router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user_id: int | None = Depends(get_optional_user_id),
):
    if file.filename is None:
        raise HTTPException(400, "No file provided")
    ext = Path(file.filename).suffix.lower()
    if ext not in (".pdf", ".docx"):
        raise HTTPException(400, "Only PDF and DOCX files are supported")

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"resume{ext}"
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    raw_text = extract_text(str(file_path))

    if ai_service.is_available():
        try:
            result = parse_resume_with_ai(raw_text)
        except Exception:
            result = parse_resume_local(raw_text)
    else:
        result = parse_resume_local(raw_text)

    skills_str = json.dumps(result.get("skills", []))
    experience_str = json.dumps(result.get("experience", []), default=str)
    education_str = json.dumps(result.get("education", []), default=str)

    profile_data = {
        "full_name": result.get("full_name", ""),
        "email": result.get("email", ""),
        "phone": result.get("phone", ""),
        "summary": result.get("summary", ""),
        "skills": skills_str,
        "experience": experience_str,
        "education": education_str,
        "seniority": result.get("seniority", "mid"),
        "raw_text": raw_text[:5000],
        "resume_path": str(file_path),
        "user_id": user_id,
    }

    existing = profile_crud.get_profile(db)
    if existing:
        profile = profile_crud.update_profile(db, existing.id, profile_data)
    else:
        profile = profile_crud.create_profile(db, profile_data)

    return ResumeUploadResponse(
        id=profile.id,
        full_name=profile.full_name,
        email=profile.email,
        summary=profile.summary,
        skills=json.loads(profile.skills) if profile.skills else [],
        seniority=profile.seniority,
        created_at=profile.created_at,
    )


@router.get("/profile", response_model=ProfileResponse)
def get_profile(
    db: Session = Depends(get_db),
    user_id: int | None = Depends(get_optional_user_id),
):
    profile = profile_crud.get_profile(db)
    if not profile:
        raise HTTPException(404, "No profile found. Upload a resume first.")
    return profile


@router.put("/profile", response_model=ProfileResponse)
def update_profile_endpoint(
    body: dict,
    db: Session = Depends(get_db),
    user_id: int | None = Depends(get_optional_user_id),
):
    profile = profile_crud.get_profile(db)
    if not profile:
        raise HTTPException(404, "No profile found. Upload a resume first.")
    allowed = {"full_name", "email", "phone", "summary", "skills", "experience", "education", "seniority", "target_role", "target_salary_min", "target_salary_max", "preferred_locations", "open_to_remote"}
    updates = {k: v for k, v in body.items() if k in allowed and v is not None}
    if not updates:
        raise HTTPException(400, "No valid fields to update")
    profile = profile_crud.update_profile(db, profile.id, updates)
    return profile
