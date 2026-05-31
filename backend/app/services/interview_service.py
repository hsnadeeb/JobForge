import json

from app.services import ai as ai_service
from app.models.company import InterviewQuestion, SkillGap


def generate_interview_questions(job: dict, profile: dict) -> list[dict]:
    prompt = f"""You are an expert interview coach. Generate 10 likely interview questions for this job based on the candidate's profile.

Return a JSON array of objects with: question, category (technical/behavioral/experience), difficulty (easy/medium/hard)

Job Title: {job.get("title", "")}
Company: {job.get("company", "")}
Description: {job.get("description", "")[:2000]}

Candidate Skills: {profile.get("skills", "")}
Experience: {profile.get("experience", "")[:1000]}
Seniority: {profile.get("seniority", "")}

Return ONLY valid JSON array."""
    try:
        result = ai_service.complete(prompt, json_mode=True)
        data = ai_service.extract_json(result)
        if isinstance(data, list):
            return data
        return data.get("questions", [])
    except Exception:
        return []


def generate_answer(question: str, profile: dict, job: dict) -> str:
    prompt = f"""Write a concise, authentic interview answer for this question.

Candidate Profile:
- Name: {profile.get("full_name", "Candidate")}
- Skills: {profile.get("skills", "")}
- Experience: {profile.get("experience", "")[:1000]}

Job: {job.get("title", "")} at {job.get("company", "")}

Question: {question}

Write a natural, first-person answer (2-4 sentences) that highlights relevant experience. Never invent qualifications."""
    try:
        return ai_service.complete(prompt)
    except Exception:
        return "Consider how your experience relates to this question and prepare a specific example."


def analyze_skill_gaps(job: dict, profile: dict) -> list[dict]:
    prompt = f"""Analyze skill gaps between the candidate and this job description.

Return a JSON array of objects with: skill (string), category (technical/soft), importance (critical/important/nice-to-have), has_skill (0 or 1), resources (string - learning recommendation)

Job Title: {job.get("title", "")}
Description: {job.get("description", "")[:2500]}

Candidate Skills: {profile.get("skills", "")}

Return ONLY valid JSON array."""
    try:
        result = ai_service.complete(prompt, json_mode=True)
        data = ai_service.extract_json(result)
        if isinstance(data, list):
            return data
        return data.get("gaps", [])
    except Exception:
        return []


def generate_salary_insight(job: dict) -> dict:
    prompt = f"""Provide salary insights for this job based on market data.

Return JSON with: market_min (int), market_max (int), market_median (int), negotiation_tips (string)

Job Title: {job.get("title", "")}
Company: {job.get("company", "")}
Location: {job.get("location", "")}
Description: {job.get("description", "")[:1000]}

Return ONLY valid JSON."""
    try:
        result = ai_service.complete(prompt, json_mode=True)
        data = ai_service.extract_json(result)
        return data
    except Exception:
        return {
            "market_min": 0,
            "market_max": 0,
            "market_median": 0,
            "negotiation_tips": "Research industry standards for this role in your area."
        }


def research_company(company_name: str) -> dict:
    prompt = f"""Research this company and provide structured information.

Return JSON with: name, website, industry, size, founded, headquarters, description (2-3 sentences), culture (2-3 sentences about work culture), reviews_summary (employee reviews summary), rating (0-5), careers_url

Company: {company_name}

If you don't know specific details, provide reasonable estimates. Return ONLY valid JSON."""
    try:
        result = ai_service.complete(prompt, json_mode=True)
        data = ai_service.extract_json(result)
        return data
    except Exception:
        return {
            "name": company_name,
            "website": "",
            "industry": "",
            "size": "Unknown",
            "founded": "",
            "headquarters": "",
            "description": "",
            "culture": "",
            "reviews_summary": "",
            "rating": 0.0,
            "careers_url": "",
        }


def check_ats_score(resume_text: str, job_description: str) -> dict:
    prompt = f"""You are an ATS (Applicant Tracking System) expert. Analyze this resume against the job description.

Return JSON with: score (0-100), keyword_matches (list of keywords found), missing_keywords (list), formatting_issues (list), suggestions (list of improvement tips)

Job Description:
{job_description[:2000]}

Resume:
{resume_text[:2000]}

Return ONLY valid JSON."""
    try:
        result = ai_service.complete(prompt, json_mode=True)
        data = ai_service.extract_json(result)
        return data
    except Exception:
        return {
            "score": 0,
            "keyword_matches": [],
            "missing_keywords": [],
            "formatting_issues": [],
            "suggestions": []
        }
