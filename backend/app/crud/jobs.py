from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.models.job import Job


def get_job(db: Session, job_id: int) -> Job | None:
    return db.query(Job).filter(Job.id == job_id).first()


def get_jobs(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: str = "",
    min_score: float = 0,
    status: str = "",
    source: str = "",
    remote: bool | None = None,
    sort: str = "match_score",
) -> list[Job]:
    query = db.query(Job).filter(Job.is_archived == False)
    if search:
        query = query.filter(
            Job.title.ilike(f"%{search}%") | Job.company.ilike(f"%{search}%") | Job.location.ilike(f"%{search}%")
        )
    if min_score > 0:
        query = query.filter(Job.match_score >= min_score)
    if source:
        query = query.filter(Job.source == source)
    if remote is not None:
        query = query.filter(Job.is_remote == remote)
    if status:
        from app.models.job import Application
        job_ids_with_status = [a.job_id for a in db.query(Application).filter(Application.status == status).all()]
        if status == "new":
            query = query.filter(Job.id.notin_([a.job_id for a in db.query(Application).all()]))
        else:
            query = query.filter(Job.id.in_(job_ids_with_status))

    if sort == "date":
        query = query.order_by(Job.date_posted.desc().nullslast())
    elif sort == "title":
        query = query.order_by(Job.title.asc())
    elif sort == "company":
        query = query.order_by(Job.company.asc())
    else:
        query = query.order_by(Job.match_score.desc())

    return query.offset(skip).limit(limit).all()


def _parse_date(value: str | datetime | None) -> datetime | None:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
    return None


def create_job(db: Session, data: dict) -> Job:
    data = dict(data)
    dp = data.pop("date_posted", None)
    job = Job(**data)
    job.date_posted = _parse_date(dp) if dp else None
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def job_exists(db: Session, url: str) -> bool:
    return db.query(Job).filter(Job.url == url).first() is not None


def update_job_match(db: Session, job_id: int, score: float, reasoning: str) -> Job | None:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        return None
    job.match_score = score
    job.match_reasoning = reasoning
    job.matched_at = datetime.utcnow()
    db.commit()
    db.refresh(job)
    return job


def get_jobs_count(db: Session) -> int:
    return db.query(Job).filter(Job.is_archived == False).count()


def get_recent_jobs(db: Session, hours: int = 24) -> list[Job]:
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    return db.query(Job).filter(Job.created_at >= cutoff).all()


def toggle_bookmark(db: Session, job_id: int) -> Job | None:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        return None
    job.is_bookmarked = not job.is_bookmarked
    db.commit()
    db.refresh(job)
    return job


def archive_job(db: Session, job_id: int) -> Job | None:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        return None
    job.is_archived = True
    db.commit()
    db.refresh(job)
    return job
