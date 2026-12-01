"""Workday CXS REST API connector."""

from __future__ import annotations

from typing import Any

from radar.connectors.base import JobPosting, fetch_json
from radar.filters import KnockoutShield


def scan_workday(
    targets: list[dict[str, Any]],
    shield: KnockoutShield,
    timeout: int = 10,
    verify_ssl: bool = True,
) -> tuple[list[JobPosting], list[str]]:
    """Query configured Workday CXS job posting endpoints."""
    postings: list[JobPosting] = []
    errors: list[str] = []

    for target in targets:
        company = target["company"]
        layer = int(target["layer"])
        api_url = target["api_url"]
        portal_base = target["portal_base"].rstrip("/")
        payload = {
            "appliedFacets": {},
            "limit": int(target.get("limit", 20)),
            "offset": 0,
            "searchText": target.get("search_text", ""),
        }

        try:
            data = fetch_json(
                api_url,
                method="POST",
                payload=payload,
                timeout=timeout,
                verify_ssl=verify_ssl,
            )
        except Exception as exc:
            errors.append(f"[Workday:{company}] {exc}")
            continue

        for job in data.get("jobPostings", []):
            req_id = str((job.get("bulletFields") or ["N/A"])[0])
            title = str(job.get("title", "")).strip()
            disqualified, _ = shield.check(title, req_id)
            if disqualified or not title:
                continue

            ext_path = job.get("externalPath", "")
            postings.append(
                JobPosting(
                    layer=layer,
                    source="workday",
                    company=company,
                    req_id=req_id,
                    title=title,
                    location=str(job.get("locationsText", "N/A")),
                    posted_date=str(job.get("postedOn", "N/A")),
                    apply_url=f"{portal_base}{ext_path}",
                )
            )

    return postings, errors
