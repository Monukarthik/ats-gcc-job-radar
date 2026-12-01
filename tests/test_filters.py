"""Unit tests for KnockoutShield, keyword matching, and outreach generation."""

import unittest

from radar.connectors.phenom_workday import _extract_eager_jobs
from radar.filters import DEFAULT_DISQUALIFY_PATTERNS, KnockoutShield, matches_keywords
from radar.outreach import build_outreach_brief


class TestKnockoutShield(unittest.TestCase):
    def setUp(self) -> None:
        self.shield = KnockoutShield(
            blacklisted_ids={"10561346", "R-565910"},
            disqualify_patterns=DEFAULT_DISQUALIFY_PATTERNS,
        )

    def test_blocks_senior_and_roman_numeral_titles(self) -> None:
        for title in [
            "Data Scientist II",
            "Internal Audit Analyst III",
            "Senior Financial Analyst",
            "Lead Operations Associate",
            "Engineering Manager",
        ]:
            disqualified, _ = self.shield.check(title, "REQ-999")
            self.assertTrue(disqualified, f"Expected senior title to be blocked: {title}")

    def test_allows_entry_level_and_manager_intern(self) -> None:
        for title in [
            "Risk Specialist I",
            "Associate Software Engineer",
            "2027 Operations Analyst Program",
            "Product Manager Intern",
            "Quantitative Researcher (Intern)",
        ]:
            disqualified, _ = self.shield.check(title, "REQ-123")
            self.assertFalse(disqualified, f"Expected entry-level title to pass: {title}")

    def test_blocks_blacklisted_req_ids(self) -> None:
        disqualified, _ = self.shield.check("Business Analyst", "10561346")
        self.assertTrue(disqualified)

    def test_include_senior_flag_bypasses_title_filter_only(self) -> None:
        permissive = KnockoutShield(blacklisted_ids={"10561346"}, include_senior=True)
        self.assertFalse(permissive.check("Data Scientist II", "REQ-NEW")[0])
        self.assertTrue(permissive.check("Data Scientist II", "10561346")[0])


class TestHelpers(unittest.TestCase):
    def test_keyword_matching(self) -> None:
        self.assertTrue(matches_keywords("Fund Servicing Analyst", ["analyst", "data"]))
        self.assertFalse(matches_keywords("Executive Chef", ["analyst", "data"]))

    def test_outreach_brief_respects_300_char_limit(self) -> None:
        brief = build_outreach_brief(
            company="J.P. Morgan Chase",
            role="2027 Operations Analyst Program",
            req_id="210778153",
            location="Hyderabad, Telangana, India",
        )
        self.assertLessEqual(len(brief.connection_note), 300)
        self.assertIn('site:linkedin.com/in "J.P. Morgan Chase" "Hyderabad"', brief.linkedin_xray_query)

    def test_phenom_json_extractor(self) -> None:
        sample_html = (
            '<html><script>phApp.ddo = {"eagerLoadRefineSearch":{"data":{"jobs":'
            '[{"jobId":"869243","title":"Associate Software Engineer"}]}}};</script></html>'
        )
        jobs = _extract_eager_jobs(sample_html)
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["jobId"], "869243")


if __name__ == "__main__":
    unittest.main()
