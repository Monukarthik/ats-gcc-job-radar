"""Knockout Shield and eligibility filtering for entry-level ATS scanning."""

from __future__ import annotations

import re
from dataclasses import dataclass, field


DEFAULT_DISQUALIFY_PATTERNS = [
    r"\bII\b",
    r"\bIII\b",
    r"\bIV\b",
    r"\bSenior\b",
    r"\bSr\.?\b",
    r"\bLead\b",
    r"\bPrincipal\b",
    r"\bStaff\b",
    r"\bDirector\b",
    r"\bVice President\b",
    r"\bVP\b",
    r"\bExecutive Director\b",
    r"\bHead of\b",
    r"\bManager\b(?!\s*Intern)",
]


@dataclass
class KnockoutShield:
    """Filters out senior-level roles, blacklisted requisition IDs, and irrelevant postings."""

    blacklisted_ids: set[str] = field(default_factory=set)
    disqualify_patterns: list[str] = field(default_factory=lambda: list(DEFAULT_DISQUALIFY_PATTERNS))
    include_senior: bool = False

    def __post_init__(self) -> None:
        self._compiled_patterns = [re.compile(pat, re.IGNORECASE) for pat in self.disqualify_patterns]
        self._normalized_blacklist = {str(item).strip() for item in self.blacklisted_ids if str(item).strip()}

    def check(self, title: str, req_id: str) -> tuple[bool, str]:
        """Return (is_disqualified, reason) for a job title and requisition ID."""
        req_str = str(req_id).strip()
        if req_str in self._normalized_blacklist or any(b in req_str for b in self._normalized_blacklist):
            return True, "Blacklisted / previously applied / knockout req ID"

        if not self.include_senior:
            for pattern in self._compiled_patterns:
                if pattern.search(title):
                    return True, f"Matched senior title pattern: {pattern.pattern}"

        return False, ""


def matches_keywords(title: str, keywords: list[str]) -> bool:
    """Return True if any configured target keyword appears in the role title."""
    if not keywords:
        return True
    lower_title = title.lower()
    return any(kw.lower() in lower_title for kw in keywords)
