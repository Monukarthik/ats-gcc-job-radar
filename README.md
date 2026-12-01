<div align="center">

# ATS & GCC 6-Layer Job Radar (`ats-gcc-job-radar`)

**Zero-Dependency Python ATS Job Scraper, Global Capability Center (GCC) Hiring Tracker & Entry-Level Knockout Shield**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero_(Stdlib_Only)-00C853?style=for-the-badge)](#quick-start)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

*Bypass stale job aggregators. Query live enterprise ATS APIs (**Workday CXS**, **Greenhouse Job Board API**, **Oracle Cloud HCM**, **Phenom People**, **Next.js SSR**, and **Amazon Jobs**) directly—filtered through a 6-Layer Career Matrix and Entry-Level Knockout Shield.*

</div>

---

## Why This Project Exists

Traditional job boards suffer from **aggregator lag, ghost listings, and hidden seniority traps** (where roles labeled "Analyst" hide a mandatory `4+ years required` knock-out question inside the ATS form).

**`ats-gcc-job-radar`** connects straight to primary enterprise Applicant Tracking System (ATS) endpoints with **zero third-party libraries required** (pure Python standard library), organizing active requisitions across **6 strategic career layers**:

1. **Layer 1 — Core Local GCCs (Hyderabad On-Site / Hybrid):** Wells Fargo, State Street, Franklin Templeton, Lonza, Novartis, D. E. Shaw India, Amazon.
2. **Layer 2 — Pan-India Tier-1 Banking & Tech Hubs:** J.P. Morgan Chase (Oracle Cloud HCM), Amazon BI & Payments (Bengaluru / Mumbai / Gurugram).
3. **Layer 3 — Remote India & High-Growth Product FinTech:** Databricks, Stripe, Coinbase, Cloudflare, Rubrik, Postman, CRED, Razorpay.
4. **Layer 4 — Early-Careers & Rotational Internships:** Structured 2027 analyst, finance, audit, and software summer internship tracks.
5. **Layer 5 — International Sponsored Quant & AI Hubs:** Jump Trading, Point72, Scale AI, WorldQuant, Citadel, Two Sigma, Jane Street.
6. **Layer 6 — Expanding Biotech & Enterprise GCC Pipeline:** Early-wave Global Capability Centers scaling analytics and financial operations teams.

---

## Key Features

- **Multi-ATS Connector Architecture:**
  - **Workday CXS REST API** (`radar/connectors/workday.py`)
  - **Greenhouse Public Job Board API v1** (`radar/connectors/greenhouse.py`)
  - **Oracle Cloud Recruiting Candidate Experience REST API** (`radar/connectors/oracle_hcm.py`)
  - **Phenom People → Workday Deep-Link Bridge** (`radar/connectors/phenom_workday.py`)
  - **Amazon Jobs JSON Feed** (`radar/connectors/amazon_jobs.py`)
  - **Next.js `__NEXT_DATA__` SSR Extractor** (`radar/connectors/nextjs_careers.py`)
- **Entry-Level Knockout Shield (`radar/filters.py`):** Automatically suppresses senior bands (`II`, `III`, `IV`, `Senior`, `Sr.`, `Lead`, `Principal`, `Staff`, `VP`, `Director`, `Manager` except `Manager Intern`) and user-configured `blacklisted_req_ids` to prevent ATS auto-rejections and duplicate submissions.
- **LinkedIn X-Ray Recruiter Outreach Generator (`radar/outreach.py`):** Produces ready-to-run `site:linkedin.com/in` boolean search queries and `<300`-character personalized connection notes for shortlisted requisitions.
- **Structured Export:** Output clean Markdown tables directly to `stdout` / `.md` or normalized JSON (`--output-json`) for dashboards and downstream automation.
- **Zero External Dependencies:** Runs anywhere with Python 3.10+ (`urllib`, `json`, `re`, `ssl`, `argparse`, `dataclasses`).

---

## Architecture Overview

```mermaid
flowchart LR
    C["config.json / config.example.json"] --> M["main.py CLI Runner"]
    M --> WD["Workday CXS Connector"]
    M --> GH["Greenhouse API v1 Connector"]
    M --> OR["Oracle Cloud HCM Connector"]
    M --> PH["Phenom -> Workday Bridge"]
    M --> AZ["Amazon Jobs JSON Connector"]
    M --> NJ["Next.js SSR Extractor"]
    WD & GH & OR & PH & AZ & NJ --> KS["KnockoutShield + Keyword Filter"]
    KS --> MD["6-Layer Markdown Report / JSON"]
    KS --> ORB["LinkedIn X-Ray Outreach Briefs"]
```

---

## Project Structure

```text
ats-gcc-job-radar/
├── main.py                        # CLI entry point (layer filtering, JSON/MD export, outreach)
├── config.example.json            # Default multi-layer ATS endpoints & filter rules
├── requirements.txt               # Zero runtime third-party dependencies (Python 3.10+ stdlib)
├── radar/
│   ├── config.py                  # Config loader (prefers local git-ignored config.json)
│   ├── filters.py                 # KnockoutShield seniority/blacklist guard & keyword matching
│   ├── outreach.py                # LinkedIn X-Ray boolean search & connection note builder
│   └── connectors/
│       ├── base.py                # Canonical JobPosting model & HTTP/TLS client
│       ├── workday.py             # Workday CXS POST API connector
│       ├── greenhouse.py          # Greenhouse v1 board scanner
│       ├── oracle_hcm.py          # Oracle Cloud Recruiting REST API scanner
│       ├── amazon_jobs.py         # Amazon Jobs JSON feed connector
│       ├── phenom_workday.py      # Phenom eagerLoadRefineSearch -> Workday apply bridge
│       └── nextjs_careers.py      # Next.js __NEXT_DATA__ SSR career extractor
└── tests/
    └── test_filters.py            # Unit tests for KnockoutShield, Phenom parser & outreach
```

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/Monukarthik/ats-gcc-job-radar.git
cd ats-gcc-job-radar
```

### 2. Run the full 6-layer scan

```bash
python main.py
```

### 3. Customize your local targets & applied-job blacklist (optional)

Copy `config.example.json` to `config.json` (which is git-ignored so personal applied requisition IDs stay private):

```bash
cp config.example.json config.json
```

### 4. Useful CLI options

```bash
# Scan only Layer 1 (Core GCCs) and Layer 2 (Pan-India Tier 1)
python main.py --layers 1 2

# Export normalized JSON & Markdown reports + LinkedIn X-Ray outreach briefs for top 5 roles
python main.py --output-json output/jobs.json --output-md output/report.md --outreach 5

# Include senior/mid-level roles (disable seniority title filter)
python main.py --include-senior

# Fallback behind corporate TLS-inspecting proxies if local root certs fail
python main.py --insecure
```

---

## Running Tests

```bash
python -m unittest discover -s tests -v
```

---

## Search Keywords & Topics

`ats-scraper` · `workday-api` · `greenhouse-api` · `oracle-hcm` · `job-scraper` · `python` · `gcc-hiring` · `hyderabad-jobs` · `fintech-careers` · `quant-internships` · `early-careers` · `linkedin-xray`

---

## Author

Built by **[Chandravamsi Karthik Yegireddy](https://www.linkedin.com/in/yegireddy-chandravamsi-karthik/)** — MBA (IT & Finance) & B.Tech (AI & Data Science).  
Portfolio: [monukarthik.github.io/portfolio](https://monukarthik.github.io/portfolio/) · GitHub: [@Monukarthik](https://github.com/Monukarthik)
