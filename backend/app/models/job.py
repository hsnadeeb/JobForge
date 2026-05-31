from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean


from app.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    source = Column(String(50), default="")
    title = Column(String(255), default="")
    company = Column(String(255), default="")
    location = Column(String(255), default="")
    description = Column(Text, default="")
    url = Column(String(500), default="")
    job_type = Column(String(50), default="")
    salary = Column(String(255), default="")
    salary_currency = Column(String(10), default="USD")
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    is_remote = Column(Boolean, default=False)
    date_posted = Column(DateTime, nullable=True)
    skills = Column(Text, default="")
    company_logo = Column(String(500), default="")
    company_industry = Column(String(255), default="")
    company_size = Column(String(50), default="")

    match_score = Column(Float, default=0.0)
    match_reasoning = Column(Text, default="")
    matched_at = Column(DateTime, nullable=True)

    is_archived = Column(Boolean, default=False)
    is_bookmarked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    job_id = Column(Integer, nullable=False, index=True)
    status = Column(String(50), default="saved")
    tailored_resume_path = Column(String(500), default="")
    cover_letter = Column(Text, default="")
    notes = Column(Text, default="")
    interview_date = Column(DateTime, nullable=True)
    interview_type = Column(String(50), default="")
    offer_details = Column(Text, default="")
    salary_offered = Column(String(255), default="")
    rejection_reason = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SavedSearch(Base):
    __tablename__ = "saved_searches"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    name = Column(String(255), default="")
    search_term = Column(String(255), default="")
    location = Column(String(255), default="")
    is_remote = Column(Boolean, default=False)
    sites = Column(String(500), default="linkedin,indeed,google")
    results_wanted = Column(Integer, default=50)
    hours_old = Column(Integer, default=72)
    frequency_hours = Column(Integer, default=24)
    is_active = Column(Boolean, default=True)
    last_run = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ResumeVersion(Base):
    __tablename__ = "resume_versions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    job_id = Column(Integer, nullable=True)
    name = Column(String(255), default="")
    content = Column(Text, default="")
    file_path = Column(String(500), default="")
    ats_score = Column(Float, default=0.0)
    ats_feedback = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
