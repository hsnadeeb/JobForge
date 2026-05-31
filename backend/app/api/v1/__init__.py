from fastapi import APIRouter

from app.api.v1 import resume, jobs, matching, cover_letter, applications, auto_apply
from app.api.v1 import auth, interview, notifications, export, saved_searches, comparison

router = APIRouter(prefix="/api/v1")
router.include_router(resume.router)
router.include_router(jobs.router)
router.include_router(matching.router)
router.include_router(cover_letter.router)
router.include_router(applications.router)
router.include_router(auto_apply.router)
router.include_router(auth.router)
router.include_router(interview.router)
router.include_router(notifications.router)
router.include_router(export.router)
router.include_router(saved_searches.router)
router.include_router(comparison.router)
