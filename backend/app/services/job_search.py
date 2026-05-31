from datetime import datetime

from jobspy import scrape_jobs


def search_jobs(
    search_term: str,
    location: str = "",
    is_remote: bool = False,
    results_wanted: int = 50,
    hours_old: int = 72,
    sites: list[str] | None = None,
) -> list[dict]:
    if sites is None:
        sites = ["linkedin", "indeed", "google"]

    site_map = {
        "linkedin": "linkedin",
        "indeed": "indeed",
        "google": "google",
        "glassdoor": "glassdoor",
    }
    site_names = [site_map[s] for s in sites if s in site_map]

    try:
        jobs_df = scrape_jobs(
            site_name=site_names,
            search_term=search_term,
            location=location,
            results_wanted=results_wanted,
            hours_old=hours_old,
            linkedin_fetch_description=True,
        )
    except Exception as e:
        raise RuntimeError(f"Job search failed: {e}")

    if jobs_df.empty:
        return []

    results = []
    for _, row in jobs_df.iterrows():
        desc = str(row.get("description", "") or "")
        results.append(
            {
                "source": str(row.get("site", "") or ""),
                "title": str(row.get("title", "") or ""),
                "company": str(row.get("company", "") or ""),
                "location": str(row.get("location", "") or ""),
                "description": desc,
                "url": str(row.get("job_url", "") or ""),
                "job_type": str(row.get("job_type", "") or ""),
                "salary": str(row.get("salary_source", "") or ""),
                "is_remote": bool(row.get("is_remote", False)),
                "date_posted": (
                    row["date_posted"].isoformat()
                    if hasattr(row.get("date_posted"), "isoformat")
                    else str(row.get("date_posted", ""))
                ),
            }
        )

    return results
