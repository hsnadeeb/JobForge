from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.v1.auth import get_current_user_id, get_optional_user_id
from app.models.job import Job
from app.models.user import UserProfile
from app.models.company import InterviewQuestion, SkillGap
from app.schemas.interview import InterviewQuestionResponse, InterviewQuestionsRequest, SkillGapAnalysisResponse, SkillGapResponse
from app.services.interview_service import generate_interview_questions, generate_answer, analyze_skill_gaps, generate_salary_insight, research_company, check_ats_score
from app.services import ai as ai_service
from app.schemas.company import CompanyInfoResponse, SalaryInsightResponse
from app.models.company import CompanyInfo

router = APIRouter(prefix="/tools", tags=["tools"])


@router.post("/interview-questions", response_model=list[InterviewQuestionResponse])
def get_interview_questions(req: InterviewQuestionsRequest, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == req.job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")
    profile = db.query(UserProfile).order_by(UserProfile.id.desc()).first()
    if not profile:
        raise HTTPException(400, "No profile found")

    if not ai_service.is_available():
        raise HTTPException(400, "AI not configured")

    job_dict = {"title": job.title, "company": job.company, "description": job.description}
    profile_dict = {"skills": profile.skills, "experience": profile.experience, "seniority": profile.seniority}

    questions_data = generate_interview_questions(job_dict, profile_dict)

    existing = db.query(InterviewQuestion).filter(InterviewQuestion.job_id == req.job_id).all()
    if existing:
        db.query(InterviewQuestion).filter(InterviewQuestion.job_id == req.job_id).delete()
        db.commit()

    saved = []
    for q in questions_data[:10]:
        question_text = q.get("question", "")
        category = q.get("category", "technical")
        difficulty = q.get("difficulty", "medium")
        answer = generate_answer(question_text, {"full_name": profile.full_name, "skills": profile.skills, "experience": profile.experience}, job_dict)
        iq = InterviewQuestion(
            job_id=req.job_id,
            question=question_text,
            answer=answer,
            category=category,
            difficulty=difficulty,
        )
        db.add(iq)
        saved.append(iq)
    db.commit()
    for s in saved:
        db.refresh(s)
    return saved


@router.get("/interview-questions/{job_id}", response_model=list[InterviewQuestionResponse])
def get_saved_questions(job_id: int, db: Session = Depends(get_db)):
    questions = db.query(InterviewQuestion).filter(InterviewQuestion.job_id == job_id).all()
    return questions


@router.post("/skill-gaps/{job_id}", response_model=SkillGapAnalysisResponse)
def skill_gap_analysis(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")
    profile = db.query(UserProfile).order_by(UserProfile.id.desc()).first()
    if not profile:
        raise HTTPException(400, "No profile found")

    if not ai_service.is_available():
        raise HTTPException(400, "AI not configured")

    job_dict = {"title": job.title, "company": job.company, "description": job.description}
    profile_dict = {"skills": profile.skills, "experience": profile.experience, "seniority": profile.seniority}

    gaps_data = analyze_skill_gaps(job_dict, profile_dict)

    db.query(SkillGap).filter(SkillGap.job_id == job_id).delete()
    db.commit()

    saved_gaps = []
    recommended = set()
    for g in gaps_data:
        sg = SkillGap(
            job_id=job_id,
            skill=g.get("skill", ""),
            category=g.get("category", "technical"),
            importance=g.get("importance", "medium"),
            has_skill=g.get("has_skill", 0),
            resources=g.get("resources", ""),
        )
        db.add(sg)
        saved_gaps.append(sg)
        if g.get("has_skill") == 0 and g.get("resources"):
            recommended.add(g["resources"])

    db.commit()
    for sg in saved_gaps:
        db.refresh(sg)

    return SkillGapAnalysisResponse(
        job_id=job_id,
        job_title=job.title,
        company=job.company,
        match_score=job.match_score,
        gaps=[SkillGapResponse.model_validate(g) for g in saved_gaps],
        recommended_courses=list(recommended),
    )


@router.get("/skill-gaps/{job_id}", response_model=SkillGapAnalysisResponse)
def get_skill_gaps(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")
    gaps = db.query(SkillGap).filter(SkillGap.job_id == job_id).all()
    recommended = list(set(g.resources for g in gaps if g.has_skill == 0 and g.resources))
    return SkillGapAnalysisResponse(
        job_id=job_id,
        job_title=job.title,
        company=job.company,
        match_score=job.match_score,
        gaps=[SkillGapResponse.model_validate(g) for g in gaps],
        recommended_courses=recommended,
    )


@router.post("/salary-insight/{job_id}", response_model=SalaryInsightResponse)
def salary_insight(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")

    if not ai_service.is_available():
        raise HTTPException(400, "AI not configured")

    job_dict = {"title": job.title, "company": job.company, "location": job.location, "description": job.description}
    data = generate_salary_insight(job_dict)

    return SalaryInsightResponse(
        job_title=job.title,
        company=job.company,
        location=job.location,
        salary_range=f"${data.get('market_min', 0):,} - ${data.get('market_max', 0):,}",
        market_min=data.get("market_min", 0),
        market_max=data.get("market_max", 0),
        market_median=data.get("market_median", 0),
        experience_level="",
        negotiation_tips=data.get("negotiation_tips", ""),
        source="AI Market Analysis",
    )


@router.post("/company-research/{company_name}", response_model=CompanyInfoResponse)
def company_research(company_name: str, db: Session = Depends(get_db)):
    existing = db.query(CompanyInfo).filter(CompanyInfo.name.ilike(company_name)).first()
    if existing:
        return existing

    if not ai_service.is_available():
        raise HTTPException(400, "AI not configured")

    data = research_company(company_name)

    company = CompanyInfo(
        name=data.get("name", company_name),
        website=data.get("website", ""),
        industry=data.get("industry", ""),
        size=data.get("size", "Unknown"),
        founded=data.get("founded", ""),
        headquarters=data.get("headquarters", ""),
        description=data.get("description", ""),
        culture=data.get("culture", ""),
        reviews_summary=data.get("reviews_summary", ""),
        rating=data.get("rating", 0.0),
        logo_url=data.get("logo_url", ""),
        careers_url=data.get("careers_url", ""),
        linkedin_url=data.get("linkedin_url", ""),
        glassdoor_rating=data.get("glassdoor_rating", 0.0),
    )
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@router.post("/ats-check")
def ats_check(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")
    profile = db.query(UserProfile).order_by(UserProfile.id.desc()).first()
    if not profile:
        raise HTTPException(400, "No profile found")

    if not ai_service.is_available():
        raise HTTPException(400, "AI not configured")

    result = check_ats_score(profile.raw_text, job.description)
    return {
        "job_id": job_id,
        "ats_score": result.get("score", 0),
        "keyword_matches": result.get("keyword_matches", []),
        "missing_keywords": result.get("missing_keywords", []),
        "formatting_issues": result.get("formatting_issues", []),
        "suggestions": result.get("suggestions", []),
    }
