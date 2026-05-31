from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.crud import jobs as jobs_crud
from app.crud import profile as profile_crud
from app.services.job_search import search_jobs
from app.services.job_matcher import match_job_with_profile, keyword_match_score
from app.services import ai as ai_service
from app.schemas.job import JobResponse, JobSearchRequest, JobSearchResponse
from app.models.job import Job, Application
from app.services.notification_service import create_notification

router = APIRouter(prefix="/jobs", tags=["jobs"])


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


@router.get("", response_model=list[JobResponse])
def list_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    search: str = Query("", max_length=200),
    min_score: float = Query(0, ge=0, le=100),
    status: str = Query("", max_length=50),
    source: str = Query("", max_length=50),
    remote: bool | None = Query(None),
    sort: str = Query("match_score", max_length=50),
    db: Session = Depends(get_db),
):
    return jobs_crud.get_jobs(db, skip=skip, limit=limit, search=search, min_score=min_score, status=status, source=source, remote=remote, sort=sort)


@router.get("/stats")
def job_stats(db: Session = Depends(get_db)):
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    total = jobs_crud.get_jobs_count(db)
    this_week = db.query(func.count(Job.id)).filter(Job.created_at >= week_ago).scalar() or 0
    this_month = db.query(func.count(Job.id)).filter(Job.created_at >= month_ago).scalar() or 0

    matched = db.query(func.count(Job.id)).filter(Job.match_score > 0).scalar() or 0
    avg_score = db.query(func.avg(Job.match_score)).scalar() or 0

    app_counts = {
        "saved": db.query(func.count(Application.id)).filter(Application.status == "saved").scalar() or 0,
        "applied": db.query(func.count(Application.id)).filter(Application.status == "applied").scalar() or 0,
        "interview": db.query(func.count(Application.id)).filter(Application.status == "interview").scalar() or 0,
        "offer": db.query(func.count(Application.id)).filter(Application.status == "offer").scalar() or 0,
        "rejected": db.query(func.count(Application.id)).filter(Application.status == "rejected").scalar() or 0,
    }

    top_companies = (
        db.query(Job.company, func.count(Job.id).label("count"))
        .group_by(Job.company)
        .order_by(func.count(Job.id).desc())
        .limit(10)
        .all()
    )

    top_sources = (
        db.query(Job.source, func.count(Job.id).label("count"))
        .group_by(Job.source)
        .order_by(func.count(Job.id).desc())
        .all()
    )

    return {
        "total_jobs": total,
        "jobs_this_week": this_week,
        "jobs_this_month": this_month,
        "matched_jobs": matched,
        "average_match_score": round(float(avg_score), 1),
        "application_counts": app_counts,
        "top_companies": [{"name": c[0], "count": c[1]} for c in top_companies if c[0]],
        "top_sources": [{"name": s[0], "count": s[1]} for s in top_sources],
    }


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = jobs_crud.get_job(db, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return job


@router.post("/search", response_model=JobSearchResponse)
def search(req: JobSearchRequest, db: Session = Depends(get_db)):
    results = search_jobs(
        search_term=req.search_term,
        location=req.location,
        is_remote=req.is_remote,
        results_wanted=req.results_wanted,
        hours_old=req.hours_old,
        sites=req.sites,
    )

    profile = profile_crud.get_profile(db)
    profile_skills = _parse_skills_to_list(profile.skills if profile else [])

    count = 0
    high_score_count = 0
    for job_data in results:
        if not job_data.get("url") or jobs_crud.job_exists(db, job_data["url"]):
            continue

        job = jobs_crud.create_job(db, job_data)

        if profile:
            try:
                if ai_service.is_available():
                    score, reasoning = match_job_with_profile(
                        job_data,
                        {
                            "skills": profile.skills,
                            "experience": profile.experience,
                            "education": profile.education,
                            "seniority": profile.seniority,
                            "summary": profile.summary,
                            "target_role": getattr(profile, "target_role", ""),
                            "preferred_locations": getattr(profile, "preferred_locations", ""),
                            "open_to_remote": getattr(profile, "open_to_remote", True),
                        },
                    )
                else:
                    score = keyword_match_score(job_data, profile_skills)
                    reasoning = "Keyword-based match (no AI configured)."
            except Exception:
                score = keyword_match_score(job_data, profile_skills)
                reasoning = "Keyword-based match (fallback)."

            jobs_crud.update_job_match(db, job.id, score, reasoning)
            if score >= 80:
                high_score_count += 1

        count += 1

    if count > 0 and profile:
        create_notification(
            db,
            user_id=0,
            type="job_alert",
            title=f"Found {count} new jobs",
            message=f"{count} new jobs for '{req.search_term}'{', ' + str(high_score_count) + ' strong matches' if high_score_count > 0 else ''}",
            link="",
        )

    return JobSearchResponse(message=f"Found {len(results)} jobs, {count} new ({high_score_count} strong matches)", count=count)
