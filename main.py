"""CLI entrypoint for the 6-Layer ATS & GCC Job Radar."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from radar.config import load_config
from radar.connectors import (
    scan_amazon_jobs,
    scan_greenhouse_boards,
    scan_nextjs_careers,
    scan_oracle_hcm,
    scan_phenom_workday,
    scan_workday,
)
from radar.connectors.base import JobPosting
from radar.filters import KnockoutShield
from radar.outreach import build_outreach_brief


LAYER_NAMES = {
    1: "Layer 1: Core GCC Hubs (Local On-Site / Hybrid)",
    2: "Layer 2: Pan-India Tier-1 Banking & Tech Hubs",
    3: "Layer 3: Remote & High-Growth Product FinTech",
    4: "Layer 4: Early-Careers & Rotational Internships",
    5: "Layer 5: International Sponsored Quant & AI Hubs",
    6: "Layer 6: Expanding Biotech & Enterprise GCC Pipeline",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="6-Layer ATS & GCC Job Radar with Entry-Level Knockout Shield."
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to JSON configuration file (defaults to config.json or config.example.json).",
    )
    parser.add_argument(
        "--layers",
        type=int,
        nargs="+",
        choices=[1, 2, 3, 4, 5, 6],
        default=[1, 2, 3, 4, 5, 6],
        help="Layers to execute (default: all 1-6).",
    )
    parser.add_argument(
        "--include-senior",
        action="store_true",
        help="Disable senior title knockout filters (II, III, Senior, Lead, VP, Manager).",
    )
    parser.add_argument(
        "--insecure",
        action="store_true",
        help="Disable TLS certificate verification (use only behind strict corporate proxies).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="HTTP request timeout in seconds (default: 10).",
    )
    parser.add_argument(
        "--output-json",
        type=str,
        default=None,
        help="Optional path to export normalized JSON results.",
    )
    parser.add_argument(
        "--output-md",
        type=str,
        default=None,
        help="Optional path to export a Markdown radar report.",
    )
    parser.add_argument(
        "--outreach",
        type=int,
        default=0,
        help="Generate LinkedIn X-Ray search queries & outreach notes for top N postings.",
    )
    return parser.parse_args()


def run_scan(args: argparse.Namespace) -> tuple[list[JobPosting], list[str]]:
    cfg = load_config(args.config)
    shield = KnockoutShield(
        blacklisted_ids=set(cfg.get("blacklisted_req_ids", [])),
        disqualify_patterns=cfg.get("disqualify_title_patterns") or [],
        include_senior=args.include_senior,
    )
    target_keywords: list[str] = cfg.get("target_keywords", [])
    selected_layers = set(args.layers)
    verify_ssl = not args.insecure

    all_postings: list[JobPosting] = []
    all_errors: list[str] = []

    workday_targets = [t for t in cfg.get("workday_targets", []) if int(t["layer"]) in selected_layers]
    if workday_targets:
        p, e = scan_workday(workday_targets, shield, timeout=args.timeout, verify_ssl=verify_ssl)
        all_postings.extend(p)
        all_errors.extend(e)

    phenom_targets = [t for t in cfg.get("phenom_workday_targets", []) if int(t["layer"]) in selected_layers]
    if phenom_targets:
        p, e = scan_phenom_workday(phenom_targets, shield, timeout=args.timeout, verify_ssl=verify_ssl)
        all_postings.extend(p)
        all_errors.extend(e)

    oracle_targets = [t for t in cfg.get("oracle_hcm_targets", []) if int(t["layer"]) in selected_layers]
    if oracle_targets:
        p, e = scan_oracle_hcm(
            oracle_targets, shield, target_keywords, timeout=max(args.timeout, 12), verify_ssl=verify_ssl
        )
        all_postings.extend(p)
        all_errors.extend(e)

    amazon_targets = [t for t in cfg.get("amazon_targets", []) if int(t["layer"]) in selected_layers]
    if amazon_targets:
        p, e = scan_amazon_jobs(amazon_targets, shield, timeout=args.timeout, verify_ssl=verify_ssl)
        all_postings.extend(p)
        all_errors.extend(e)

    nextjs_targets = [t for t in cfg.get("nextjs_targets", []) if int(t["layer"]) in selected_layers]
    if nextjs_targets:
        p, e = scan_nextjs_careers(nextjs_targets, shield, timeout=args.timeout, verify_ssl=verify_ssl)
        all_postings.extend(p)
        all_errors.extend(e)

    for group in cfg.get("greenhouse_targets", {}).values():
        if int(group["layer"]) in selected_layers:
            p, e = scan_greenhouse_boards(
                group, shield, target_keywords, timeout=args.timeout, verify_ssl=verify_ssl
            )
            all_postings.extend(p)
            all_errors.extend(e)

    return all_postings, all_errors


def format_markdown(postings: list[JobPosting], errors: list[str], outreach_count: int = 0) -> str:
    grouped: dict[int, list[JobPosting]] = defaultdict(list)
    for post in postings:
        grouped[post.layer].append(post)

    lines = [
        "# ATS & GCC 6-Layer Job Radar Report",
        f"- Generated (UTC): `{datetime.now(timezone.utc).isoformat(timespec='seconds')}`",
        f"- Total Qualifying Roles: **{len(postings)}**",
        "",
    ]

    for layer_id in sorted(LAYER_NAMES):
        items = grouped.get(layer_id, [])
        if not items:
            continue
        lines.append(f"## {LAYER_NAMES[layer_id]} ({len(items)})")
        lines.append("| Company | Req ID | Role | Location | Posted | Apply |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for item in items:
            lines.append(
                f"| {item.company} | `{item.req_id}` | {item.title} | {item.location} | "
                f"{item.posted_date} | [Apply]({item.apply_url}) |"
            )
        lines.append("")

    if outreach_count > 0 and postings:
        lines.append(f"## LinkedIn X-Ray Outreach Briefs (Top {min(outreach_count, len(postings))})")
        for item in postings[:outreach_count]:
            brief = build_outreach_brief(
                company=item.company,
                role=item.title,
                req_id=item.req_id,
                location=item.location,
            )
            lines.append(f"### {brief.company} — {brief.role} (`{brief.req_id}`)")
            lines.append(f"- **LinkedIn X-Ray Query:** `{brief.linkedin_xray_query}`")
            lines.append(f"- **Connection Note:** {brief.connection_note}")
            lines.append("")

    if errors:
        lines.append("## Connector Diagnostics")
        for err in errors:
            lines.append(f"- `{err}`")
        lines.append("")

    return "\n".join(lines)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args()
    postings, errors = run_scan(args)

    report_md = format_markdown(postings, errors, outreach_count=args.outreach)
    print(report_md)

    if args.output_json:
        out_path = Path(args.output_json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps([p.to_dict() for p in postings], indent=2),
            encoding="utf-8",
        )

    if args.output_md:
        out_md = Path(args.output_md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(report_md, encoding="utf-8")


if __name__ == "__main__":
    main()
