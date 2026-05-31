from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float


from app.database import Base


class CompanyInfo(Base):
    __tablename__ = "company_info"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    website = Column(String(500), default="")
    industry = Column(String(255), default="")
    size = Column(String(50), default="")
    founded = Column(String(50), default="")
    headquarters = Column(String(255), default="")
    description = Column(Text, default="")
    culture = Column(Text, default="")
    reviews_summary = Column(Text, default="")
    rating = Column(Float, default=0.0)
    logo_url = Column(String(500), default="")
    careers_url = Column(String(500), default="")
    linkedin_url = Column(String(500), default="")
    glassdoor_rating = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class InterviewQuestion(Base):
    __tablename__ = "interview_questions"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, nullable=False, index=True)
    user_id = Column(Integer, nullable=True)
    question = Column(Text, default="")
    answer = Column(Text, default="")
    category = Column(String(50), default="technical")
    difficulty = Column(String(20), default="medium")
    created_at = Column(DateTime, default=datetime.utcnow)


class SkillGap(Base):
    __tablename__ = "skill_gaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    job_id = Column(Integer, nullable=True)
    skill = Column(String(255), default="")
    category = Column(String(50), default="technical")
    importance = Column(String(20), default="medium")
    has_skill = Column(Integer, default=0)
    resources = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
