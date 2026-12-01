"""Amazon Jobs public JSON search connector."""

from __future__ import annotations

from typing import Any

from radar.connectors.base import JobPosting, fetch_json
from radar.filters import KnockoutShield


def scan_amazon_jobs(
    targets: list[dict[str, Any]],
    shield: KnockoutShield,
    timeout: int = 10,
    verify_ssl: bool = True,
) -> tuple[list[JobPosting], list[str]]:
    """Query Amazon Jobs JSON search feeds with L4 entry-level knockout filtering."""
    postings: list[JobPosting] = []
    errors: list[str] = []

    for target in targets:
        company = target["company"]
        layer = int(target["layer"])
        api_url = target["api_url"]
        exclude_city = target.get("exclude_city")

        try:
            data = fetch_json(api_url, timeout=timeout, verify_ssl=verify_ssl)
        except Exception as exc:
            errors.append(f"[AmazonJobs:{company}] {exc}")
            continue

        for job in data.get("jobs", []):
            req_id = str(job.get("id_icims", ""))
            title = str(job.get("title", "")).strip()
            city = str(job.get("city", "N/A"))
            posted_date = str(job.get("posted_date", "N/A"))
            job_path = str(job.get("job_path", ""))

            if exclude_city and city.lower() == exclude_city.lower():
                continue

            disqualified, _ = shield.check(title, req_id)
            if disqualified:
                continue

            postings.append(
                JobPosting(
                    layer=layer,
                    source="amazon_jobs",
                    company=company,
                    req_id=req_id,
                    title=title,
                    location=city,
                    posted_date=posted_date,
                    apply_url=f"https://amazon.jobs{job_path}",
                )
            )

    return postings, errors
