import json
import re

from app.services import ai as ai_service


def match_job_with_profile(
    job: dict,
    profile: dict,
) -> tuple[float, str]:
    skills_raw = profile.get("skills", "")
    profile_skills = _parse_skills_list(skills_raw)

    score, reasoning = _ai_match(job, profile)
    if score >= 0:
        return float(score), reasoning

    score, reasoning = _advanced_keyword_match(job, profile, profile_skills)
    return float(score), reasoning


def _parse_skills_list(skills_raw) -> list[str]:
    if isinstance(skills_raw, list):
        return [str(s).strip().lower() for s in skills_raw if s]
    if isinstance(skills_raw, str):
        try:
            parsed = json.loads(skills_raw)
            if isinstance(parsed, list):
                return [str(s).strip().lower() for s in parsed if s]
        except (json.JSONDecodeError, TypeError):
            pass
        return [s.strip().lower() for s in skills_raw.split(",") if s.strip()]
    return []


def _ai_match(job: dict, profile: dict) -> tuple[float, str]:
    if not ai_service.is_available():
        return -1, ""

    skills_str = _format_profile_field(profile.get("skills", ""))
    exp_str = profile.get("experience", "") or ""
    edu_str = profile.get("education", "") or ""

    if isinstance(exp_str, list):
        exp_str = json.dumps(exp_str, indent=2)[:1500]
    if isinstance(edu_str, list):
        edu_str = json.dumps(edu_str, indent=2)[:1000]

    desc = (job.get("description", "") or "")[:3000]

    prompt = f"""You are an expert job matcher. Analyze how well this candidate fits the job.

Return ONLY valid JSON with EXACTLY these fields:
- "score": integer 0-100
- "reasoning": string (2-3 sentences explaining the match)
- "strengths": array of strings (top 3 reasons they fit)
- "weaknesses": array of strings (top 2 gaps)

Candidate Profile:
- Skills: {skills_str}
- Experience: {exp_str[:1000]}
- Education: {edu_str[:500]}
- Seniority: {profile.get("seniority", "mid")}
- Summary: {(profile.get("summary", "") or "")[:500]}

Target Job:
- Title: {job.get("title", "")}
- Company: {job.get("company", "")}
- Location: {job.get("location", "")}
- Type: {job.get("job_type", "")}
- Remote: {job.get("is_remote", False)}
- Description: {desc[:2000]}

Be honest. 80+ = excellent fit, 60-79 = good fit, 40-59 = moderate, below 40 = weak."""

    try:
        result = ai_service.complete(prompt, json_mode=True)
        data = ai_service.extract_json(result)
        score = max(0, min(100, int(data.get("score", 50))))
        reasoning = data.get("reasoning", "")
        strengths = data.get("strengths", [])
        weaknesses = data.get("weaknesses", [])
        if strengths:
            reasoning += "\nStrengths: " + "; ".join(strengths[:3])
        if weaknesses:
            reasoning += "\nGaps: " + "; ".join(weaknesses[:2])
        return float(score), reasoning
    except Exception:
        return -1, ""


def _advanced_keyword_match(job: dict, profile: dict, profile_skills: list[str]) -> tuple[float, str]:
    title = (job.get("title", "") or "").lower()
    company = (job.get("company", "") or "").lower()
    desc = (job.get("description", "") or "").lower()
    location = (job.get("location", "") or "").lower()
    job_type = (job.get("job_type", "") or "").lower()
    job_seniority = _infer_seniority(title, desc)

    text = f"{title} {company} {desc} {location} {job_type}"

    score = 0.0
    reasons = []

    # 1. Skill match (40% weight)
    if profile_skills:
        skill_matches = [s for s in profile_skills if s in text]
        skill_pct = len(skill_matches) / len(profile_skills)
        score += skill_pct * 40
        if skill_matches:
            reasons.append(f"Matched {len(skill_matches)}/{len(profile_skills)} skills")

    # 2. Title similarity (25% weight)
    profile_summary = (profile.get("summary", "") or "").lower()
    target_role = (profile.get("target_role", "") or "").lower()
    role_keywords = _extract_role_keywords(title)
    if target_role:
        target_words = set(target_role.split())
        title_words = set(title.split())
        overlap = target_words & title_words
        if overlap:
            title_score = min(25, len(overlap) * 8)
            score += title_score
            reasons.append(f"Title matches target role")
    elif profile_summary:
        summary_words = set(profile_summary.split())
        title_words = set(title.split())
        overlap = summary_words & title_words
        if overlap:
            score += min(20, len(overlap) * 5)

    # 3. Seniority alignment (15% weight)
    profile_seniority = profile.get("seniority", "mid")
    seniority_map = {"entry": 0, "mid": 1, "senior": 2, "lead": 3, "executive": 4}
    prof_level = seniority_map.get(profile_seniority, 1)
    job_level = seniority_map.get(job_seniority, 1)
    level_diff = abs(prof_level - job_level)
    if level_diff <= 1:
        score += 15
    elif level_diff <= 2:
        score += 8

    # 4. Remote/location match (10% weight)
    is_remote = job.get("is_remote", False)
    open_to_remote = profile.get("open_to_remote", True)
    if is_remote and open_to_remote:
        score += 10
        reasons.append("Remote role matches preference")
    elif not is_remote:
        preferred_locs = (profile.get("preferred_locations", "") or "").lower()
        if preferred_locs and location:
            for loc_word in location.split(","):
                loc_word = loc_word.strip()
                if loc_word and loc_word in preferred_locs:
                    score += 10
                    reasons.append("Location matches preference")
                    break

    # 5. Description keyword density (10% weight)
    important_words = _get_important_keywords(profile_skills, profile)
    if important_words:
        desc_matches = sum(1 for w in important_words if w in desc)
        desc_pct = min(1.0, desc_matches / max(1, len(important_words)))
        score += desc_pct * 10

    score = min(100, max(0, score))
    reasoning = "; ".join(reasons) if reasons else "Basic keyword match"
    return float(score), reasoning


def _infer_seniority(title: str, desc: str) -> str:
    title_lower = title.lower()
    desc_lower = desc.lower()
    senior_keywords = ["senior", "sr ", "staff", "lead", "principal", "manager", "head of", "director", "vp", "chief", "cto"]
    mid_keywords = ["mid", "intermediate", "mid-level", "experienced"]
    entry_keywords = ["junior", "jr ", "entry", "associate", "graduate", "fresher", "trainee", "intern"]

    for kw in entry_keywords:
        if kw in title_lower or kw in desc_lower:
            return "entry"
    for kw in mid_keywords:
        if kw in title_lower or kw in desc_lower:
            return "mid"
    for kw in senior_keywords:
        if kw in title_lower or kw in desc_lower:
            return "senior"
    return "mid"


def _extract_role_keywords(title: str) -> list[str]:
    stop_words = {"senior", "junior", "staff", "lead", "principal", "engineer", "developer", "manager", "associate", "intern"}
    words = title.lower().split()
    return [w for w in words if w not in stop_words and len(w) > 2]


def _get_important_keywords(skills: list[str], profile: dict) -> list[str]:
    keywords = set(skills)
    if profile.get("target_role"):
        keywords.update(profile["target_role"].lower().split())
    exp = profile.get("experience", "")
    if isinstance(exp, str):
        exp_text = exp.lower()
        tech_words = re.findall(r'\b[a-z+#.]+(?:\.[a-z]+)*\b', exp_text)
        keywords.update(w for w in tech_words if len(w) > 2)
    return list(keywords)


def _format_profile_field(field) -> str:
    if isinstance(field, list):
        return ", ".join(str(x) for x in field)
    if isinstance(field, str):
        try:
            parsed = json.loads(field)
            if isinstance(parsed, list):
                return ", ".join(str(x) for x in parsed)
        except (json.JSONDecodeError, TypeError):
            pass
        return field
    return str(field) if field else ""


def keyword_match_score(job: dict, profile_skills: list[str]) -> float:
    desc = (job.get("description", "") or "").lower()
    title = (job.get("title", "") or "").lower()
    text = f"{title} {desc}"

    if not profile_skills:
        return 0.0

    matches = sum(1 for s in profile_skills if s.lower() in text)
    return min(100.0, (matches / len(profile_skills)) * 100)
