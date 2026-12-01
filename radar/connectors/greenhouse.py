"""Greenhouse public Job Board API v1 connector."""

from __future__ import annotations

from typing import Any

from radar.connectors.base import JobPosting, fetch_json
from radar.filters import KnockoutShield, matches_keywords


def scan_greenhouse_boards(
    group_config: dict[str, Any],
    shield: KnockoutShield,
    target_keywords: list[str],
    timeout: int = 10,
    verify_ssl: bool = True,
) -> tuple[list[JobPosting], list[str]]:
    """Query Greenhouse job boards with location, keyword, and seniority filters."""
    postings: list[JobPosting] = []
    errors: list[str] = []

    layer = int(group_config["layer"])
    boards = group_config.get("boards", [])
    location_keywords = [loc.lower() for loc in group_config.get("location_keywords", [])]
    require_year_or_quant = bool(group_config.get("require_year_or_quant", False))

    for slug in boards:
        url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs"
        try:
            data = fetch_json(url, timeout=timeout, verify_ssl=verify_ssl)
        except Exception as exc:
            errors.append(f"[Greenhouse:{slug}] {exc}")
            continue

        for job in data.get("jobs", []):
            loc = str(job.get("location", {}).get("name", ""))
            title = str(job.get("title", "")).strip()
            req_id = str(job.get("id", ""))
            apply_url = str(job.get("absolute_url", ""))

            if location_keywords and not any(k in loc.lower() for k in location_keywords):
                continue

            if require_year_or_quant:
                lower_title = title.lower()
                has_cohort = "2027" in lower_title or "summer" in lower_title or "quantitative" in lower_title
                has_track = "intern" in lower_title or "graduate" in lower_title or "analyst" in lower_title
                if not (has_cohort and has_track):
                    continue
            elif not matches_keywords(title, target_keywords):
                continue

            disqualified, _ = shield.check(title, req_id)
            if disqualified:
                continue

            postings.append(
                JobPosting(
                    layer=layer,
                    source="greenhouse",
                    company=slug.upper(),
                    req_id=req_id,
                    title=title,
                    location=loc or "N/A",
                    posted_date=str(job.get("updated_at", "N/A")),
                    apply_url=apply_url,
                )
            )

    return postings, errors
