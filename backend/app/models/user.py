from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean


from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), default="")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    full_name = Column(String(255), default="")
    email = Column(String(255), default="")
    phone = Column(String(50), default="")
    summary = Column(Text, default="")
    skills = Column(Text, default="")
    experience = Column(Text, default="")
    education = Column(Text, default="")
    seniority = Column(String(50), default="")
    raw_text = Column(Text, default="")
    resume_path = Column(String(500), default="")
    target_role = Column(String(255), default="")
    target_salary_min = Column(Integer, default=0)
    target_salary_max = Column(Integer, default=0)
    preferred_locations = Column(Text, default="")
    open_to_remote = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
