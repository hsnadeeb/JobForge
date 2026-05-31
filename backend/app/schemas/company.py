from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class CompanyInfoResponse(BaseModel):
    id: int
    name: str
    website: str
    industry: str
    size: str
    founded: str
    headquarters: str
    description: str
    culture: str
    reviews_summary: str
    rating: float
    logo_url: str
    careers_url: str
    linkedin_url: str
    glassdoor_rating: float

    class Config:
        from_attributes = True


class SalaryInsightResponse(BaseModel):
    job_title: str
    company: str
    location: str
    salary_range: str
    market_min: int
    market_max: int
    market_median: int
    experience_level: str
    negotiation_tips: str
    source: str
