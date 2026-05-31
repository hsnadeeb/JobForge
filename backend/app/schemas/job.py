from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class JobResponse(BaseModel):
    id: int
    source: str
    title: str
    company: str
    location: str
    description: str
    url: str
    job_type: str
    salary: str
    is_remote: bool
    date_posted: Optional[datetime] = None
    skills: str
    match_score: float
    match_reasoning: str
    created_at: datetime

    class Config:
        from_attributes = True


class JobSearchRequest(BaseModel):
    search_term: str
    location: str = ""
    is_remote: bool = False
    results_wanted: int = 50
    hours_old: int = 72
    sites: list[str] = ["linkedin", "indeed", "google"]


class JobSearchResponse(BaseModel):
    message: str
    count: int


class ApplicationResponse(BaseModel):
    id: int
    job_id: int
    status: str
    tailored_resume_path: str
    cover_letter: str
    notes: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ApplicationUpdate(BaseModel):
    status: str


class TailorRequest(BaseModel):
    job_id: int


class CoverLetterRequest(BaseModel):
    job_id: int
