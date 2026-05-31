from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.crud import applications as app_crud
from app.schemas.job import ApplicationResponse, ApplicationUpdate
from app.models.job import Job, Application

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("", response_model=list[dict])
def list_applications(db: Session = Depends(get_db)):
    apps = app_crud.get_applications(db)
    result = []
    for a in apps:
        job = db.query(Job).filter(Job.id == a.job_id).first()
        result.append({
            "id": a.id,
            "job_id": a.job_id,
            "job_title": job.title if job else "Unknown",
            "job_company": job.company if job else "",
            "job_url": job.url if job else "",
            "status": a.status,
            "tailored_resume_path": a.tailored_resume_path,
            "cover_letter": a.cover_letter,
            "notes": a.notes,
            "interview_date": str(a.interview_date) if a.interview_date else "",
            "interview_type": a.interview_type,
            "offer_details": a.offer_details,
            "salary_offered": a.salary_offered,
            "rejection_reason": a.rejection_reason,
            "created_at": str(a.created_at),
            "updated_at": str(a.updated_at),
        })
    return result


@router.get("/kanban")
def get_kanban_board(db: Session = Depends(get_db)):
    columns = {
        "saved": [],
        "applied": [],
        "interview": [],
        "offer": [],
        "rejected": [],
    }
    apps = app_crud.get_applications(db)
    for a in apps:
        job = db.query(Job).filter(Job.id == a.job_id).first()
        if not job:
            continue
        card = {
            "id": a.id,
            "job_id": a.job_id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "salary": job.salary,
            "match_score": job.match_score,
            "url": job.url,
            "source": job.source,
            "notes": a.notes,
            "interview_date": str(a.interview_date) if a.interview_date else "",
            "interview_type": a.interview_type,
            "updated_at": str(a.updated_at),
        }
        col = columns.get(a.status)
        if col is not None:
            col.append(card)
    return columns


@router.put("/{job_id}/status", response_model=dict)
def update_status(job_id: int, req: ApplicationUpdate, db: Session = Depends(get_db)):
    valid_statuses = {"saved", "applied", "interview", "offer", "rejected"}
    if req.status not in valid_statuses:
        raise HTTPException(400, f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
    app = app_crud.update_application_status(db, job_id, req.status)
    if not app:
        raise HTTPException(404, "Application not found")
    return {"ok": True, "status": app.status}


@router.put("/{job_id}/details")
def update_application_details(job_id: int, body: dict, db: Session = Depends(get_db)):
    app = app_crud.get_application(db, job_id)
    if not app:
        app = app_crud.create_application(db, job_id)
    allowed = {"notes", "interview_date", "interview_type", "offer_details", "salary_offered", "rejection_reason"}
    updates = {k: v for k, v in body.items() if k in allowed}
    if not updates:
        raise HTTPException(400, "No valid fields")
    for key, value in updates.items():
        setattr(app, key, value)
    db.commit()
    db.refresh(app)
    return {"ok": True}


@router.get("/timeline")
def get_timeline(db: Session = Depends(get_db)):
    apps = app_crud.get_applications(db)
    events = []
    for a in apps:
        job = db.query(Job).filter(Job.id == a.job_id).first()
        title = job.title if job else "Unknown"
        company = job.company if job else ""
        events.append({
            "date": str(a.created_at),
            "type": "saved",
            "job_id": a.job_id,
            "title": title,
            "company": company,
            "status": a.status,
        })
        if a.status != "saved":
            events.append({
                "date": str(a.updated_at),
                "type": a.status,
                "job_id": a.job_id,
                "title": title,
                "company": company,
                "status": a.status,
            })
    events.sort(key=lambda e: e["date"], reverse=True)
    return events[:100]
