"""Phenom People + Workday deep-link bridge connector (e.g., Franklin Templeton)."""

from __future__ import annotations

import json
import re
from typing import Any

from radar.connectors.base import JobPosting, fetch_text
from radar.filters import KnockoutShield


def _extract_eager_jobs(html: str) -> list[dict[str, Any]]:
    """Decode Phenom's embedded eagerLoadRefineSearch JSON payload cleanly."""
    marker = '"eagerLoadRefineSearch":'
    idx = html.find(marker)
    if idx == -1:
        return []
    sub = html[idx + len(marker) :]
    try:
        data, _ = json.JSONDecoder().raw_decode(sub)
        return list(data.get("data", {}).get("jobs", []))
    except json.JSONDecodeError:
        return []


def scan_phenom_workday(
    targets: list[dict[str, Any]],
    shield: KnockoutShield,
    timeout: int = 10,
    verify_ssl: bool = True,
) -> tuple[list[JobPosting], list[str]]:
    """Extract jobs from Phenom search pages and synthesize direct Workday Apply URLs."""
    postings: list[JobPosting] = []
    errors: list[str] = []

    for target in targets:
        company = target["company"]
        layer = int(target["layer"])
        search_url = target["search_url"]
        portal_job_base = target["portal_job_base"].rstrip("/")
        workday_job_base = target["workday_job_base"].rstrip("/")
        default_loc = target.get("location_label", "India")

        try:
            html = fetch_text(search_url, timeout=timeout, verify_ssl=verify_ssl)
        except Exception as exc:
            errors.append(f"[PhenomWorkday:{company}] {exc}")
            continue

        seen_ids: set[str] = set()
        jobs = _extract_eager_jobs(html)

        if not jobs:
            matches = re.findall(r'href="https?://[^"]+/job/(\d+)/([^"]+)"', html)
            jobs = [{"jobId": jid, "title": slug.replace("-", " ")} for jid, slug in matches]

        for job in jobs:
            req_id = str(job.get("jobId", "")).strip()
            title = str(job.get("title", "")).strip()
            if not req_id or not title or req_id in seen_ids or "shareInfo" in title:
                continue
            seen_ids.add(req_id)

            disqualified, _ = shield.check(title, req_id)
            if disqualified:
                continue

            slug = re.sub(r"[^a-zA-Z0-9\-]+", "-", title).strip("-")
            workday_apply = f"{workday_job_base}/{slug}_{req_id}/apply"
            portal_url = f"{portal_job_base}/{req_id}/{slug}"
            posted_date = str(job.get("postedDate", "N/A"))
            location = str(job.get("cityStateCountry") or job.get("location") or default_loc)

            postings.append(
                JobPosting(
                    layer=layer,
                    source="phenom_workday",
                    company=company,
                    req_id=req_id,
                    title=title,
                    location=location,
                    posted_date=posted_date,
                    apply_url=workday_apply,
                    portal_url=portal_url,
                )
            )

    return postings, errors
