from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.job import Job

router = APIRouter(prefix="/compare", tags=["compare"])


@router.post("")
def compare_jobs(body: dict, db: Session = Depends(get_db)):
    job_ids = body.get("job_ids", [])
    if not job_ids or len(job_ids) < 2:
        return {"error": "Provide at least 2 job IDs"}
    jobs = db.query(Job).filter(Job.id.in_(job_ids)).all()
    if len(jobs) < 2:
        return {"error": "Not enough valid jobs found"}

    comparison = []
    for job in jobs:
        comparison.append({
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "salary": job.salary,
            "job_type": job.job_type,
            "is_remote": job.is_remote,
            "source": job.source,
            "match_score": job.match_score,
            "match_reasoning": job.match_reasoning,
            "date_posted": str(job.date_posted) if job.date_posted else "",
            "skills": job.skills,
        })

    return {"jobs": comparison, "count": len(comparison)}
