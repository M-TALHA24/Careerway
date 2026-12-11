# CareerWay — CS344 Web Engineering, Assignment 3

CareerWay is an academic full-stack career platform for students and early-career developers. This **working semester MVP** follows the CareerWay Assignment 1 SRS and Assignment 2 visual design. It features authentication, candidate profiles, job search/import, skill-gap analysis, application Kanban, GitHub bounty claims and reviewer verification, public ranking, and tailored resume PDFs.

**Repository:** https://github.com/M-TALHA24/Careerway

> **Demo data notice:** All 36 preloaded job entries and 12 bounties are fictional academic examples. Do not interpret these postings as live opportunities. CareerWay does not scrape LinkedIn, auto-apply, execute untrusted GitHub code, or call an AI model. Matching is a transparent skill-overlap algorithm.

## Start locally

Python 3.10+ recommended (tested with Python 3.13).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python seed_demo.py            # optional: create two fictional demo accounts
uvicorn app:app --reload
```

Open **http://127.0.0.1:8000** for the website and **http://127.0.0.1:8000/docs** for interactive API documentation. Schema and demo jobs/bounties initialize automatically in `data/careerway.sqlite3`; no network services or paid API keys are needed. A committed SQL schema is in `schema.sql`.

### Optional demo sign-ins (run `python seed_demo.py` first)

| Role | Email | Password |
| --- | --- | --- |
| Candidate | `candidate@careerway.demo` | `DemoPass123!` |
| Reviewer | `reviewer@careerway.demo` | `DemoPass123!` |

The seed credentials are **public demonstration credentials only**. For any public deployment, delete them, set a long random `CAREERWAY_JWT_SECRET`, configure HTTPS, and replace the demo in-memory frontend token approach with hardened auth/session management. Never store genuine personal or sensitive data in this educational prototype.

## Main pages

- `/` Home/landing page and workflow overview
- `/jobs` Search/filter jobs and manually import a description; `/jobs?job=1` shows a role analysis
- `/dashboard` Saved applications, verified points and profile completion
- `/profile` Structured profile, skills, portfolio and approved badges
- `/bounties` Task directory, 48-hour claims, GitHub proof submission and status history
- `/resume` Live preview, job selector and tailored PDF download with version history
- `/tracker` Persistent Saved → Applied → Interview → Offer/Rejected Kanban
- `/leaderboard` Public contributors by approved bounty points
- `/review` Reviewer-only queue with scoring and approve/request-changes
- `/login` and `/register` Account pages

All major pages share a top navigation and follow the Assignment 2 **Deep Teal #0F766E, Jet Ink #18181B, Bone Paper #F4F4F2** design system. Instrument Sans and IBM Plex Mono are fetched from Google Fonts when available, with offline system-font fallbacks. Manual light/dark preference is saved in the browser. Mobile navigation is keyboard accessible.

## How the backend works

| User action | API call | Persistent tables |
| --- | --- | --- |
| Register or log in | `POST /api/register`, `POST /api/login` | `users` |
| Edit candidate profile | `PUT /api/profile` | `profiles` |
| Filter/search/import jobs | `GET /api/jobs`, `POST /api/jobs/import` | `jobs` |
| Evaluate role fit | `GET /api/jobs/{id}/match` | reads `profiles`, `jobs`, `bounties` |
| Save or advance an application | `POST/PATCH /api/applications` | `applications` |
| Claim and submit a bounty | `POST /api/bounties/{id}/claim`, `POST /api/claims/{id}/submit` | `claims` |
| Approve project proof | `POST /api/review/{id}` | `claims` |
| Show badges/rankings | `GET /api/verified-skills`, `GET /api/leaderboard` | reads `claims`, `bounties` |
| Generate PDF resume | `POST /api/resumes/{job_id}` | `resumes` |

Security measures include PBKDF2-SHA256 password hashing with per-user salt, signed JWTs, role-protected routes, parameterized SQL, data validation, ownership checks on applications and claims, and GitHub URL validation. A role cannot be elevated using public registration. Token storage in sessionStorage and SQLite are appropriate to a local class demo, **not a production security guarantee**.

### Seed data and match score

The `db.py` seed routine inserts **36 sample job rows** (12 templates repeated as demonstrative examples) and 12 bounties once, if the database is empty. `seed_demo.py` optionally makes two accounts. Job search is driven by SQLite queries; no hardcoded frontend listing is used. The match score is calculated as:

`score = round(100 × number of case-insensitive matched required skills / total required skills)`

The analyzer displays both matched and missing skills, and recommends bounties whose skill tags overlap with missing skills. The score is a *simple ATS-style proxy*, not an actual applicant tracking system prediction.

## Running tests

```bash
pytest -q
```

`tests/test_flow.py` checks the full registered-candidate workflow, PDF output, role restrictions, duplicate account handling, and cross-user isolation. To capture website screenshots for reporting, start the server at `http://127.0.0.1:8765` with the demo database and run `python tests/capture_screenshots.py`. This optional script uses Playwright/Chromium and is not required to run the website.

## Technology choices and scope changes

The original SRS proposed **React + FastAPI + MySQL/SQLAlchemy**. To produce a self-contained, easy-to-assess working implementation without Node or a database server, Assignment 3 uses **semantic HTML5 + external CSS + vanilla JavaScript + FastAPI + SQLite**. This is explicitly permitted by Assignment 3. Backend JSON API contracts and DB schema separate browser and server concerns; a React UI or MySQL deployment is possible later. This choice/deviation is documented in the report.

Implemented: FR-01–FR-08, FR-10, FR-12–FR-14, and practical portions of FR-09 and FR-11 (verified badges/points and approved GitHub proof links in exported PDF). Out of scope/future improvements include production identity/session hardening, automated job feeds with freshness checks, full recruiter publishing interface, cloud deployment/CI, third-party verified ATS ranking, drag-and-drop Kanban, advanced resume templates, and automated bounty expiration background workers.

## Assignment deliverables

The downloadable submission ZIP additionally contains `docs/Assignment3_Report.pdf` (six pages), screenshots of the rendered pages in desktop and mobile layouts, and the source code. The PDF documents the stack, database model, requirements coverage, implementation evidence, and contribution disclosure. Group members should **review, understand and meaningfully contribute to commits under their own GitHub accounts**; do not attribute machine-generated/other-person commits to them.

## Team (based on prior submitted proposal)

| Member | Proposed technical focus |
| --- | --- |
| Muhammad Talha | Backend authentication, matching, REST APIs and PDF resumes |
| Shaheer Ahmed Qaiser | Data model, bounties, review workflow and testing |
| Shehroz Shoukat Ali | Responsive frontend, job exploration and application tracker |

These are **assigned responsibility areas**, not claims that each teammate authored a Git commit. Actual contribution history should be reflected accurately in the final submitted report.