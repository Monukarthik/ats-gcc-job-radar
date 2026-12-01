"""Oracle Cloud HCM Recruiting Candidate Experience REST API connector."""

from __future__ import annotations

from typing import Any

from radar.connectors.base import JobPosting, fetch_json
from radar.filters import KnockoutShield, matches_keywords


def scan_oracle_hcm(
    targets: list[dict[str, Any]],
    shield: KnockoutShield,
    target_keywords: list[str],
    timeout: int = 12,
    verify_ssl: bool = True,
) -> tuple[list[JobPosting], list[str]]:
    """Query Oracle Cloud Recruiting endpoints (e.g., J.P. Morgan Chase)."""
    postings: list[JobPosting] = []
    errors: list[str] = []

    for target in targets:
        company = target["company"]
        layer = int(target["layer"])
        api_url = target["api_url"]
        url_template = target["job_url_template"]

        try:
            data = fetch_json(api_url, timeout=timeout, verify_ssl=verify_ssl)
        except Exception as exc:
            errors.append(f"[OracleHCM:{company}] {exc}")
            continue

        items = data.get("items", [])
        requisitions = items[0].get("requisitionList", []) if items else []
        for req in requisitions:
            req_id = str(req.get("Id", ""))
            title = str(req.get("Title", "")).strip()
            location = str(req.get("PrimaryLocation", "N/A"))

            if not matches_keywords(title, target_keywords):
                continue

            disqualified, _ = shield.check(title, req_id)
            if disqualified:
                continue

            postings.append(
                JobPosting(
                    layer=layer,
                    source="oracle_hcm",
                    company=company,
                    req_id=req_id,
                    title=title,
                    location=location,
                    posted_date=str(req.get("PostedDate", "N/A")),
                    apply_url=url_template.format(id=req_id),
                )
            )

    return postings, errors
