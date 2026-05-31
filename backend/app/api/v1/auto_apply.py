from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.crud import applications as app_crud
from app.crud import credential as cred_crud
from app.crud import profile as profile_crud
from app.database import get_db
from app.models.job import Job
from app.schemas.credential import (
    AutoApplyRequest,
    AutoApplyResponse,
    CredentialSaveRequest,
)
from app.services.auto_apply import linkedin_easy_apply

router = APIRouter(prefix="/auto-apply", tags=["auto-apply"])


@router.post("/apply", response_model=AutoApplyResponse)
async def auto_apply(req: AutoApplyRequest, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == req.job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")

    creds = cred_crud.get_credential(db, req.site)
    if not creds:
        raise HTTPException(
            400,
            f"No credentials saved for {req.site}. Go to Settings to add them.",
        )

    email, password = creds

    profile = profile_crud.get_profile(db)
    profile_info = None
    if profile:
        profile_info = {
            "full_name": profile.full_name or "",
            "email": profile.email or "",
            "phone": profile.phone or "",
            "skills": profile.skills or "",
            "summary": profile.summary or "",
        }

    resume_path = None
    app_record = app_crud.get_application(db, req.job_id)
    if app_record and app_record.tailored_resume_path:
        rp = Path(app_record.tailored_resume_path)
        if rp.exists():
            resume_path = str(rp)

    result = await linkedin_easy_apply(
        email=email,
        password=password,
        job_url=job.url,
        resume_path=resume_path,
        profile_info=profile_info,
    )

    if result["success"]:
        app_crud.update_application_status(db, req.job_id, "applied")

    return AutoApplyResponse(
        success=result["success"],
        message=result["message"],
        screenshot=result.get("screenshot"),
    )


@router.post("/credentials")
def save_credentials(req: CredentialSaveRequest, db: Session = Depends(get_db)):
    cred_crud.save_credential(db, req.site, req.email, req.password)
    return {"message": f"Credentials saved for {req.site}"}


@router.post("/credentials-check")
def check_credentials(req: CredentialSaveRequest, db: Session = Depends(get_db)):
    creds = cred_crud.get_credential(db, req.site)
    if not creds:
        raise HTTPException(404, f"No credentials for {req.site}")
    return {"email": creds[0], "password": creds[1], "site": req.site}


@router.post("/quick-apply", response_model=AutoApplyResponse)
def quick_apply(req: AutoApplyRequest, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == req.job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")

    app_record = app_crud.get_application(db, req.job_id)
    if not app_record:
        app_record = app_crud.create_application(db, req.job_id)

    return AutoApplyResponse(
        success=True,
        message="Ready to apply. Open the URL in your browser.",
    )
