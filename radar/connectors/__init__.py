"""ATS and career portal connectors."""

from radar.connectors.amazon_jobs import scan_amazon_jobs
from radar.connectors.greenhouse import scan_greenhouse_boards
from radar.connectors.nextjs_careers import scan_nextjs_careers
from radar.connectors.oracle_hcm import scan_oracle_hcm
from radar.connectors.phenom_workday import scan_phenom_workday
from radar.connectors.workday import scan_workday

__all__ = [
    "scan_amazon_jobs",
    "scan_greenhouse_boards",
    "scan_nextjs_careers",
    "scan_oracle_hcm",
    "scan_phenom_workday",
    "scan_workday",
]
