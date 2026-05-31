from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class ResumeUploadResponse(BaseModel):
    id: int
    full_name: str
    email: str
    summary: str
    skills: list[str]
    seniority: str
    created_at: datetime

    class Config:
        from_attributes = True


class ProfileResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str
    summary: str
    skills: str
    experience: str
    education: str
    seniority: str
    target_role: str
    target_salary_min: int
    target_salary_max: int
    preferred_locations: str
    open_to_remote: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
