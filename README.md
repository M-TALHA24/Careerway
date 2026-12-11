# CareerWay

**CareerWay** is a career development platform for students and early-career developers. It brings searchable opportunities, profile-based skill matching, tailored resumes, application tracking, and GitHub-backed proof of work into one place.

**Repository:** https://github.com/M-TALHA24/Careerway

## Features

- **Accounts and profiles:** candidate sign-up/sign-in, JWT authorization, editable skills, education, career preferences and portfolio links.
- **Job discovery:** search and filter stored postings, or manually import a job description without scraping third-party sites.
- **Role matching:** transparent required-skill overlap score, matching skills, gaps and relevant coding challenges.
- **Applications:** persistent Saved, Applied, Interview, Offer, Rejected and Withdrawn stages.
- **Proof of work:** time-limited bounty claims, GitHub submissions, reviewer feedback, verified skill badges and public rankings.
- **Resume workspace:** job-focused PDF exports with relevant profile information, approved proof links and saved generation history.
- **Responsive interface:** accessible navigation, mobile layout, and light/dark theme options.

**Current development stage:** functional local prototype with a seeded demonstration dataset. Job listings and bounties are fictional samples—not currently open opportunities. The matching score is a simple explainable skill-overlap measure, not a prediction from an ATS or an AI service. CareerWay does not scrape LinkedIn, automatically apply for jobs, or run untrusted submitted code.

## Run locally

Requires **Python 3.10+**. Tested with Python 3.13.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python seed_demo.py                 # optional: sample candidate and reviewer accounts
uvicorn app:app --reload
```

Visit **http://127.0.0.1:8000** to use CareerWay and **http://127.0.0.1:8000/docs** for the documented REST API. A SQLite database is automatically initialized under `data/` at first startup; `schema.sql` also describes its tables. No Node server or external database is required for local development.

### Optional demonstration accounts

Only after running `python seed_demo.py`:

| Role | Email | Password |
| --- | --- | --- |
| Candidate | `candidate@careerway.demo` | `DemoPass123!` |
| Reviewer | `reviewer@careerway.demo` | `DemoPass123!` |

The example credentials and database records are **for local demonstration only**. Do not deploy them to a public production service.

## Interface routes

| Route | Function |
| --- | --- |
| `/` | Landing page and platform overview |
| `/login`, `/register` | Authentication |
| `/jobs` | Search/filter and manually import job descriptions |
| `/dashboard` | Personal overview and progress |
| `/profile` | Skills, education and portfolio |
| `/tracker` | Persistent application board |
| `/bounties` | Challenges, claims and submissions |
| `/resume` | Job-specific resume preview and PDF download |
| `/leaderboard` | Verified contributor rankings |
| `/review` | Reviewer-only submission evaluation |

## API and persistence

| Operation | API | Data storage |
| --- | --- | --- |
| Authenticate | `POST /api/register`, `POST /api/login` | `users` |
| Maintain profile | `GET/PUT /api/profile` | `profiles` |
| Find/import jobs | `GET /api/jobs`, `POST /api/jobs/import` | `jobs` |
| Evaluate match | `GET /api/jobs/{id}/match` | `profiles`, `jobs`, `bounties` |
| Track applications | `GET/POST/PATCH/DELETE /api/applications` | `applications` |
| Claim/submit bounty | `POST /api/bounties/{id}/claim`, `POST /api/claims/{id}/submit` | `claims` |
| Review GitHub proof | `GET /api/review/queue`, `POST /api/review/{id}` | `claims` |
| Show achievements | `GET /api/verified-skills`, `GET /api/leaderboard` | `claims`, `bounties` |
| Generate resumes | `POST /api/resumes/{job_id}`, `GET /api/resumes` | `resumes` |

SQLite is accessed using prepared parameters and foreign-key constraints. Passwords are stored with salted PBKDF2-SHA256 hashes; private endpoints require signed JWTs and perform ownership/role checks. Set `CAREERWAY_JWT_SECRET` to a strong random secret before any nonlocal deployment. Token storage in browser `sessionStorage`, local SQLite, and demo-account setup must be reviewed and hardened before production use.

## Test the application

```bash
pytest -q
```

The test suite covers the account lifecycle, profile updates, filtered job feed, manual import, match calculation, saved applications, claims, reviewer authorization, generated PDF and data-isolation checks.

For browser screenshots, run the app with the demo seed database at port `8765` and execute `python tests/capture_screenshots.py` after installing Playwright and Chromium separately. Screenshots are development artifacts and are not required for the application to run.

## Stack and architecture

- **Frontend:** semantic HTML5, external CSS, and modular vanilla JavaScript; responsive design with Instrument Sans and IBM Plex Mono fallbacks.
- **Backend:** FastAPI with Pydantic models and documented REST endpoints.
- **Data:** SQLite using the Python standard-library database adapter, schema constraints and seeded sample content.
- **Authentication:** salted password hashing, JWTs, authorization and ownership checks.
- **PDF exports:** ReportLab.
- **Tests:** pytest and FastAPI TestClient; optional Playwright for browser captures.

The app currently favors a self-contained development setup. Longer-term work can add PostgreSQL/MySQL, background workers, approved third-party job APIs, advanced matching, drag-and-drop application management, a richer reviewer/publisher interface, hardened sessions, container deployment, CI, and production observability.

## Contributing

Please open a feature branch, implement and test a focused improvement, and use a pull request for review. Keep credentials and local databases out of version control. See `.env.example` for configuration and `.gitignore` for excluded files.

## License

No license has been selected yet. Contact the repository maintainers before reusing the project outside this repository.
