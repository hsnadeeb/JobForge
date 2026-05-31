import json
from io import BytesIO
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph

from app.services import ai as ai_service


def tailor_resume(profile: dict, job: dict) -> str:
    profile_skills = ", ".join(
        profile.get("skills", []) if isinstance(profile.get("skills"), list) else []
    )
    experience_text = json.dumps(profile.get("experience", []), indent=2)
    education_text = json.dumps(profile.get("education", []), indent=2)

    prompt = f"""You are a professional resume writer. Tailor this candidate's resume for a specific job.

CRITICAL RULES:
- NEVER invent qualifications, degrees, companies, dates, or skills
- Only rephrase and reorder EXISTING content to highlight relevance
- Present facts from the profile only
- Keep the same structure: summary, skills, experience, education

Candidate Profile:
Summary: {profile.get("summary", "")}
Skills: {profile_skills}
Experience: {experience_text}
Education: {education_text}

Target Job:
Title: {job.get("title", "")}
Company: {job.get("company", "")}
Description: {job.get("description", "")[:2000]}

Return the tailored resume as plain text with clear sections."""

    return ai_service.complete(prompt)


def generate_pdf(text: str, output_path: str) -> str:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=letter,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.75 * inch, bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    heading_style = ParagraphStyle(
        "ResumeHeading", parent=styles["Heading2"], fontSize=14, spaceAfter=6, spaceBefore=12
    )
    body_style = ParagraphStyle(
        "ResumeBody", parent=styles["Normal"], fontSize=10, leading=14, spaceAfter=4
    )

    elements = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.isupper() and len(line) > 2:
            elements.append(Paragraph(line, heading_style))
        elif line.startswith("- ") or line.startswith("• "):
            elements.append(Paragraph(line[2:], body_style))
        else:
            elements.append(Paragraph(line, body_style))

    doc.build(elements)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(buffer.getvalue())
    return output_path
