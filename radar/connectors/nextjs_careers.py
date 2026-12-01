"""Next.js __NEXT_DATA__ SSR career portal extractor."""

from __future__ import annotations

import json
import re
from typing import Any

from radar.connectors.base import JobPosting, fetch_text
from radar.filters import KnockoutShield


def scan_nextjs_careers(
    targets: list[dict[str, Any]],
    shield: KnockoutShield,
    timeout: int = 10,
    verify_ssl: bool = True,
) -> tuple[list[JobPosting], list[str]]:
    """Extract jobs from Next.js career pages embedding __NEXT_DATA__ JSON."""
    postings: list[JobPosting] = []
    errors: list[str] = []

    for target in targets:
        company = target["company"]
        layer = int(target["layer"])
        careers_url = target["careers_url"].rstrip("/")
        location_filter = str(target.get("location_filter", "")).lower()

        try:
            html = fetch_text(
                careers_url,
                headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"},
                timeout=timeout,
                verify_ssl=verify_ssl,
            )
        except Exception as exc:
            errors.append(f"[NextJS:{company}] {exc}")
            continue

        match = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html)
        if not match:
            errors.append(f"[NextJS:{company}] __NEXT_DATA__ block not found")
            continue

        try:
            data = json.loads(match.group(1))
        except json.JSONDecodeError as exc:
            errors.append(f"[NextJS:{company}] Invalid JSON in __NEXT_DATA__: {exc}")
            continue

        reg_jobs = data.get("props", {}).get("pageProps", {}).get("regularJobs", [])
        for job in reg_jobs:
            details = job.get("data", {})
            req_id = str(details.get("id", ""))
            title = str(details.get("displayName", "")).strip()
            slug = str(details.get("jobUrl", "")).strip()
            locs = [str(loc.get("name", "")) for loc in details.get("jobMetadata", {}).get("jobLocations", [])]

            if location_filter and not any(loc.lower() == location_filter for loc in locs):
                continue

            disqualified, _ = shield.check(title, req_id)
            if disqualified:
                continue

            postings.append(
                JobPosting(
                    layer=layer,
                    source="nextjs_ssr",
                    company=company,
                    req_id=req_id,
                    title=title,
                    location=", ".join(locs) if locs else "N/A",
                    posted_date="Active",
                    apply_url=f"{careers_url}/{slug}",
                )
            )

    return postings, errors
