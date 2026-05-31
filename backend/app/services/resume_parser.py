import json
import re
from pathlib import Path

from PyPDF2 import PdfReader
from docx import Document

from app.services import ai as ai_service


def extract_text_from_pdf(path: str) -> str:
    reader = PdfReader(path)
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r"[ \t]+", " ", text)
        pages.append(text.strip())
    return "\n\n".join(pages)


def extract_text_from_docx(path: str) -> str:
    doc = Document(path)
    lines = []
    for p in doc.paragraphs:
        text = p.text.strip()
        if text:
            lines.append(text)

    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            lines.append(" | ".join(cells))

    return "\n".join(lines)


def extract_text(path: str) -> str:
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(path)
    if ext == ".docx":
        return extract_text_from_docx(path)
    raise ValueError(f"Unsupported file type: {ext}")


def extract_email(text: str) -> str:
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    patterns = [
        r"\+?\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}",
        r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)
    return ""


def extract_name_from_text(text: str) -> str:
    lines = [l.strip() for l in text.strip().split("\n") if l.strip()]
    for line in lines[:5]:
        words = line.split()
        if 2 <= len(words) <= 5:
            if not any(kw in line.lower() for kw in ["resume", "cv", "curriculum", "email", "phone", "http"]):
                if sum(1 for w in words if w[0].isupper()) >= len(words) - 1:
                    return line
    return lines[0] if lines else ""


def parse_resume_with_ai(text: str) -> dict:
    max_chars = 12000
    truncated = text[:max_chars]

    prompt = f"""You are a precise resume parser. Extract structured information from the resume below.

Return ONLY valid JSON with this exact structure:
{{
  "full_name": "string",
  "email": "string",
  "phone": "string",
  "summary": "2-3 sentence professional summary written in first person",
  "skills": ["skill1", "skill2", ...],
  "experience": [
    {{"title": "Job Title", "company": "Company Name", "duration": "Jan 2020 - Present", "description": "Key responsibilities and achievements"}}
  ],
  "education": [
    {{"degree": "BS Computer Science", "institution": "University Name", "year": "2020"}}
  ],
  "seniority": "entry" | "mid" | "senior" | "lead" | "executive"
}}

Rules:
- full_name: Extract the person's full name from the top of the resume
- email: Find the email address
- phone: Find the phone number
- summary: Write a brief professional summary based on their profile. Write it in first person ("I am...").
- skills: List ALL technical and soft skills mentioned. Be thorough (include programming languages, tools, frameworks, methodologies).
- experience: Extract each position with title, company, duration, and a 1-2 sentence description of responsibilities
- education: Extract each degree
- seniority: Infer from years of experience and job titles (entry: 0-2yr, mid: 2-5yr, senior: 5-10yr, lead: 10+yr, executive: 15+yr)

Resume text:
---START RESUME---
{truncated}
---END RESUME---"""

    result = ai_service.complete(prompt, json_mode=True)
    data = ai_service.extract_json(result)

    if not data.get("email"):
        data["email"] = extract_email(text)
    if not data.get("phone"):
        data["phone"] = extract_phone(text)
    if not data.get("full_name"):
        data["full_name"] = extract_name_from_text(text)

    return data


def extract_skills_fallback(text: str) -> list[str]:
    tech_keywords = [
        "python", "javascript", "typescript", "java", "go", "golang", "rust", "c++", "c#", "ruby",
        "php", "swift", "kotlin", "scala", "perl", "r", "matlab",
        "react", "angular", "vue", "svelte", "next.js", "nuxt", "remix",
        "node", "node.js", "express", "django", "flask", "fastapi", "spring boot",
        "rails", "laravel", "asp.net", "graphql", "rest", "grpc",
        "html", "css", "sass", "tailwind", "bootstrap", "jquery",
        "sql", "nosql", "postgresql", "postgres", "mysql", "mongodb", "redis",
        "sqlite", "cassandra", "elasticsearch", "dynamodb", "firebase",
        "docker", "kubernetes", "k8s", "aws", "gcp", "azure", "terraform",
        "ci/cd", "jenkins", "github actions", "gitlab ci", "circleci",
        "git", "linux", "bash", "shell", "makefile",
        "machine learning", "deep learning", "nlp", "data science", "llm",
        "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
        "kafka", "rabbitmq", "pub/sub", "redis", "celery",
        "agile", "scrum", "kanban", "jira", "confluence",
        "microservices", "serverless", "event-driven", "soa",
        "oauth", "jwt", "saml", "openid",
        "prometheus", "grafana", "datadog", "new relic", "sentry",
        "react native", "flutter", "ios", "android",
        "blockchain", "solidity", "web3",
    ]
    text_lower = text.lower()
    found = set()
    for kw in tech_keywords:
        if kw in text_lower:
            found.add(kw)
    return sorted(found)


def parse_resume_local(text: str) -> dict:
    return {
        "full_name": extract_name_from_text(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "summary": text[:500].replace("\n", " ").strip(),
        "skills": extract_skills_fallback(text),
        "experience": [],
        "education": [],
        "seniority": "mid",
    }
