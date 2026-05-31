from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import settings
from app.crud import jobs as jobs_crud
from app.crud import profile as profile_crud
from app.database import SessionLocal
from app.services import ai as ai_service
from app.services.job_matcher import keyword_match_score, match_job_with_profile
from app.services.job_search import search_jobs
from app.services.notification_service import create_notification


def auto_search_jobs():
    db = SessionLocal()
    try:
        profile = profile_crud.get_profile(db)
        if not profile:
            return

        search_terms_raw = getattr(profile, "target_role", "") or "software engineer"
        search_terms = (
            [t.strip() for t in search_terms_raw.split(",")]
            if search_terms_raw
            else ["software engineer", "backend engineer", "full stack developer"]
        )
        locations_raw = getattr(profile, "preferred_locations", "") or ""
        locations = (
            [l.strip() for l in locations_raw.split(",")] if locations_raw else ["", "remote"]
        )

        for term in search_terms[:3]:
            for loc in locations[:2]:
                try:
                    results = search_jobs(
                        search_term=term,
                        location=loc,
                        is_remote=(loc.lower() == "remote"),
                        results_wanted=15,
                        hours_old=settings.JOB_SEARCH_INTERVAL_HOURS,
                    )
                    new_count = 0
                    high_score_count = 0
                    for job_data in results:
                        if not job_data.get("url") or jobs_crud.job_exists(db, job_data["url"]):
                            continue
                        job = jobs_crud.create_job(db, job_data)
                        if ai_service.is_available():
                            try:
                                score, reasoning = match_job_with_profile(
                                    job_data,
                                    {
                                        "skills": profile.skills,
                                        "experience": profile.experience,
                                        "education": profile.education,
                                        "seniority": profile.seniority,
                                        "summary": profile.summary,
                                    },
                                )
                            except Exception:
                                score = keyword_match_score(job_data, [])
                                reasoning = "Auto-match (fallback)."
                        else:
                            score = keyword_match_score(job_data, [])
                            reasoning = "Auto-match (no AI)."
                        jobs_crud.update_job_match(db, job.id, score, reasoning)
                        new_count += 1
                        if score >= 80:
                            high_score_count += 1

                    if new_count > 0:
                        msg = f"Found {new_count} new {term} jobs"
                        if high_score_count > 0:
                            msg += f" ({high_score_count} strong matches)"
                        create_notification(
                            db,
                            user_id=0,
                            type="job_alert",
                            title=f"New Jobs: {term}",
                            message=msg,
                            link="",
                        )
                except Exception:
                    continue
    finally:
        db.close()


def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        auto_search_jobs,
        "interval",
        hours=settings.JOB_SEARCH_INTERVAL_HOURS,
        id="auto_job_search",
        next_run_time=datetime.now() + timedelta(minutes=5),
    )
    scheduler.start()
    return scheduler
