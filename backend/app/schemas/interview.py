from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class InterviewQuestionResponse(BaseModel):
    id: int
    job_id: int
    question: str
    answer: str
    category: str
    difficulty: str
    created_at: datetime

    class Config:
        from_attributes = True


class InterviewQuestionsRequest(BaseModel):
    job_id: int


class SkillGapResponse(BaseModel):
    id: int
    skill: str
    category: str
    importance: str
    has_skill: int
    resources: str

    class Config:
        from_attributes = True


class SkillGapAnalysisResponse(BaseModel):
    job_id: int
    job_title: str
    company: str
    match_score: float
    gaps: list[SkillGapResponse]
    recommended_courses: list[str]
