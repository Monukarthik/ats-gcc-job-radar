"""LinkedIn X-Ray boolean search and connection note generator."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OutreachBrief:
    """Generated recruiter/hiring-manager outreach package for a qualifying job."""

    company: str
    role: str
    req_id: str
    linkedin_xray_query: str
    connection_note: str


def build_outreach_brief(
    company: str,
    role: str,
    req_id: str,
    location: str,
    candidate_pitch: str = "B.Tech (AI & DS) + MBA (IT & Finance) specializing in data automation and risk analytics",
) -> OutreachBrief:
    """Generate a targeted LinkedIn X-Ray search query and <=300-char connection note."""
    city = location.split(",")[0].split(";")[0].strip() or "India"
    query = (
        f'site:linkedin.com/in "{company}" "{city}" '
        f'("Recruiter" OR "Talent Acquisition" OR "Manager" OR "Lead")'
    )

    note = (
        f"Hi [Name], I applied for {role} (Req {req_id}) at {company}. "
        f"With my {candidate_pitch}, I would value connecting and following your team's work!"
    )
    if len(note) > 300:
        note = (
            f"Hi [Name], I applied for {role} (Req {req_id}) at {company}. "
            f"Background in AI/Data Science & Finance/IT analytics—would love to connect!"
        )[:300]

    return OutreachBrief(
        company=company,
        role=role,
        req_id=req_id,
        linkedin_xray_query=query,
        connection_note=note,
    )
