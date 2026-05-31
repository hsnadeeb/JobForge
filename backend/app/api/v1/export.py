import csv
import json
from io import StringIO

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.v1.auth import get_current_user_id, get_optional_user_id
from app.models.job import Job, Application
from app.models.user import UserProfile

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/jobs/csv")
def export_jobs_csv(
    db: Session = Depends(get_db),
):
    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "source", "title", "company", "location", "url", "job_type", "salary", "is_remote", "date_posted", "match_score", "match_reasoning", "created_at"])
    for j in jobs:
        writer.writerow([j.id, j.source, j.title, j.company, j.location, j.url, j.job_type, j.salary, j.is_remote, j.date_posted, j.match_score, j.match_reasoning, j.created_at])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=jobforge_jobs.csv"},
    )


@router.get("/jobs/json")
def export_jobs_json(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    data = []
    for j in jobs:
        data.append({
            "id": j.id,
            "source": j.source,
            "title": j.title,
            "company": j.company,
            "location": j.location,
            "url": j.url,
            "job_type": j.job_type,
            "salary": j.salary,
            "is_remote": j.is_remote,
            "date_posted": str(j.date_posted) if j.date_posted else "",
            "match_score": j.match_score,
            "match_reasoning": j.match_reasoning,
            "created_at": str(j.created_at),
        })

    return StreamingResponse(
        iter([json.dumps(data, indent=2)]),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=jobforge_jobs.json"},
    )


@router.get("/applications/csv")
def export_applications_csv(db: Session = Depends(get_db)):
    apps = db.query(Application).order_by(Application.updated_at.desc()).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "job_id", "status", "notes", "interview_date", "interview_type", "offer_details", "salary_offered", "rejection_reason", "created_at", "updated_at"])
    for a in apps:
        writer.writerow([a.id, a.job_id, a.status, a.notes, a.interview_date, a.interview_type, a.offer_details, a.salary_offered, a.rejection_reason, a.created_at, a.updated_at])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=jobforge_applications.csv"},
    )


@router.get("/full")
def export_full(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    apps = db.query(Application).order_by(Application.updated_at.desc()).all()
    profile = db.query(UserProfile).order_by(UserProfile.id.desc()).first()

    data = {
        "exported_at": str(__import__("datetime").datetime.utcnow()),
        "profile": {
            "full_name": profile.full_name if profile else "",
            "email": profile.email if profile else "",
            "skills": profile.skills if profile else "",
            "target_role": profile.target_role if profile else "",
        } if profile else None,
        "jobs_count": len(jobs),
        "applications_count": len(apps),
        "stats": {
            "saved": sum(1 for a in apps if a.status == "saved"),
            "applied": sum(1 for a in apps if a.status == "applied"),
            "interview": sum(1 for a in apps if a.status == "interview"),
            "offer": sum(1 for a in apps if a.status == "offer"),
            "rejected": sum(1 for a in apps if a.status == "rejected"),
        },
        "jobs": [{"id": j.id, "title": j.title, "company": j.company, "match_score": j.match_score, "status": "applied" if any(a.job_id == j.id for a in apps) else "new"} for j in jobs],
    }

    return StreamingResponse(
        iter([json.dumps(data, indent=2)]),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=jobforge_backup.json"},
    )
