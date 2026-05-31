from app.services import ai as ai_service


def generate_cover_letter(profile: dict, job: dict) -> str:
    profile_skills = ", ".join(
        profile.get("skills", []) if isinstance(profile.get("skills"), list) else []
    )

    prompt = f"""Write a short, professional cover letter for a job application.

Rules:
- Max 3 paragraphs
- Be concise and genuine
- Highlight relevant skills from the candidate's profile
- Never invent qualifications
- Address the hiring manager generically

Candidate: {profile.get("full_name", "Applicant")}
Key Skills: {profile_skills}
Summary: {profile.get("summary", "")}

Job Title: {job.get("title", "")}
Company: {job.get("company", "")}
Job Description: {job.get("description", "")[:1500]}

Return only the letter text, no subject line."""

    return ai_service.complete(prompt)
