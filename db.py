"""SQLite database layer and repeatable demo fixtures for CareerWay."""
import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("CAREERWAY_DB", ROOT / "data" / "careerway.sqlite3"))

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL COLLATE NOCASE UNIQUE,
 password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'candidate'
 CHECK(role IN ('candidate','reviewer','admin')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS profiles (
 user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
 headline TEXT NOT NULL DEFAULT '', education TEXT NOT NULL DEFAULT '',
 skills TEXT NOT NULL DEFAULT '', location TEXT NOT NULL DEFAULT '',
 target_role TEXT NOT NULL DEFAULT '', github TEXT NOT NULL DEFAULT '', about TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS jobs (
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, company TEXT NOT NULL, location TEXT NOT NULL,
 work_mode TEXT NOT NULL CHECK(work_mode IN ('Remote','Hybrid','On-site')),
 job_type TEXT NOT NULL DEFAULT 'Full-time', salary TEXT NOT NULL DEFAULT '',
 skills TEXT NOT NULL DEFAULT '', description TEXT NOT NULL DEFAULT '',
 source TEXT NOT NULL DEFAULT 'Seed demo', owner_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS applications (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
 status TEXT NOT NULL DEFAULT 'Saved' CHECK(status IN ('Saved','Applied','Interview','Offer','Rejected','Withdrawn')),
 notes TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(user_id, job_id)
);
CREATE TABLE IF NOT EXISTS bounties (
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
 skills TEXT NOT NULL DEFAULT '', difficulty TEXT NOT NULL DEFAULT 'Beginner',
 points INTEGER NOT NULL DEFAULT 50, job_id INTEGER REFERENCES jobs(id) ON DELETE SET NULL,
 active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS claims (
 id INTEGER PRIMARY KEY, bounty_id INTEGER NOT NULL REFERENCES bounties(id),
 user_id INTEGER NOT NULL REFERENCES users(id),
 status TEXT NOT NULL DEFAULT 'claimed' CHECK(status IN ('claimed','submitted','approved','changes_requested','expired')),
 claimed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 expires_at TEXT NOT NULL, github_url TEXT NOT NULL DEFAULT '', notes TEXT NOT NULL DEFAULT '',
 score INTEGER, feedback TEXT NOT NULL DEFAULT '', reviewed_at TEXT
);
CREATE TABLE IF NOT EXISTS resumes (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
 filename TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_jobs_title ON jobs(title);
CREATE INDEX IF NOT EXISTS idx_applications_user ON applications(user_id);
CREATE INDEX IF NOT EXISTS idx_claims_user ON claims(user_id);
"""

ROLES = [
 ('Frontend Developer Intern', 'TechNova Labs', 'Islamabad, Pakistan', 'Hybrid', 'Internship', 'PKR 35k–50k', 'React,JavaScript,HTML,CSS,Git', 'Build accessible React components and collaborate with designers.'),
 ('Junior Python Developer', 'Orbit Software', 'Lahore, Pakistan', 'Remote', 'Full-time', 'PKR 90k–130k', 'Python,FastAPI,SQL,Git', 'Develop REST APIs and reliable backend services.'),
 ('UI/UX Design Intern', 'PixelCraft', 'Karachi, Pakistan', 'On-site', 'Internship', 'PKR 30k–45k', 'Figma,UI Design,Accessibility', 'Create user journeys and polished UI specifications.'),
 ('Data Analyst Associate', 'DataBridge', 'Remote, Pakistan', 'Remote', 'Full-time', 'PKR 100k–145k', 'SQL,Python,Excel,Power BI', 'Turn business datasets into clear dashboards.'),
 ('Backend Engineer', 'Systems & Co', 'Islamabad, Pakistan', 'Hybrid', 'Full-time', 'PKR 120k–180k', 'Python,FastAPI,Docker,SQL', 'Implement secure APIs and database integrations.'),
 ('React Developer', 'StackForge', 'Lahore, Pakistan', 'Remote', 'Full-time', 'PKR 110k–175k', 'React,JavaScript,CSS,TypeScript', 'Ship responsive product interfaces.'),
 ('QA Automation Intern', 'Aster QA', 'Islamabad, Pakistan', 'On-site', 'Internship', 'PKR 40k–55k', 'Python,Pytest,Git', 'Write automated regression tests for web products.'),
 ('DevOps Trainee', 'CloudMint', 'Karachi, Pakistan', 'Hybrid', 'Trainee', 'PKR 60k–95k', 'Docker,Linux,Git,CI/CD', 'Maintain development pipelines and container workloads.'),
 ('Full Stack Developer', 'Nexa Apps', 'Remote, Pakistan', 'Remote', 'Full-time', 'PKR 150k–220k', 'JavaScript,React,Python,SQL', 'Build and maintain end-to-end web features.'),
 ('Junior Security Analyst', 'ShieldByte', 'Islamabad, Pakistan', 'On-site', 'Full-time', 'PKR 90k–135k', 'Linux,Networking,Python', 'Monitor and remediate application security issues.'),
 ('Machine Learning Intern', 'VectorWorks', 'Lahore, Pakistan', 'Hybrid', 'Internship', 'PKR 45k–65k', 'Python,Machine Learning,SQL', 'Prepare data and evaluate ML models.'),
 ('Mobile App Intern', 'AppNest', 'Remote, Pakistan', 'Remote', 'Internship', 'PKR 35k–60k', 'Flutter,Dart,Git', 'Implement mobile UI features and APIs.'),
]

BOUNTIES = [
 ('Build a JWT login API', 'Implement a protected login endpoint with hashed passwords and tests.', 'Python,FastAPI,JWT', 'Intermediate', 75),
 ('Create an accessible React form', 'Deliver a labeled form with validation and keyboard navigation.', 'React,Accessibility,CSS', 'Beginner', 50),
 ('Write SQL analytics queries', 'Create grouping queries and readable documentation.', 'SQL,Python', 'Beginner', 40),
 ('Build a responsive dashboard', 'Implement an adaptive dashboard for phone and desktop.', 'React,CSS,JavaScript', 'Intermediate', 75),
 ('Automate test cases', 'Write effective tests for a small web API.', 'Python,Pytest', 'Beginner', 55),
 ('Containerize a web app', 'Create a minimal Dockerfile and development instructions.', 'Docker,Linux', 'Intermediate', 80),
 ('Review a UI for accessibility', 'Document contrast and keyboard interaction issues.', 'Accessibility,Figma', 'Beginner', 45),
 ('Create a TypeScript component', 'Implement a typed reusable component and example.', 'TypeScript,React', 'Intermediate', 80),
 ('Design an API database model', 'Create relational tables and migration notes.', 'SQL,FastAPI', 'Intermediate', 65),
 ('Prototype a mobile feature', 'Create a functional mobile-first screen.', 'Flutter,Dart', 'Beginner', 50),
 ('Visualize a dataset', 'Build a chart with interpreted insights.', 'Python,Power BI', 'Beginner', 45),
 ('Draft a CI workflow', 'Configure automated lint/test jobs in a GitHub workflow.', 'CI/CD,Git', 'Intermediate', 75),
]

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    return conn

def init():
    with connect() as conn:
        conn.executescript(SCHEMA)
        if conn.execute('SELECT COUNT(*) FROM jobs').fetchone()[0] == 0:
            rows = [(t,c,l,m,ty,s,sk,d) for t,c,l,m,ty,s,sk,d in ROLES]
            # 36 fictional demo listings, purposefully labelled as seed data.
            for i in range(3):
                for t,c,l,m,ty,s,sk,d in rows:
                    conn.execute('INSERT INTO jobs(title,company,location,work_mode,job_type,salary,skills,description) VALUES(?,?,?,?,?,?,?,?)',(t,c,l,m,ty,s,sk,d))
        if conn.execute('SELECT COUNT(*) FROM bounties').fetchone()[0] == 0:
            conn.executemany('INSERT INTO bounties(title,description,skills,difficulty,points) VALUES(?,?,?,?,?)',BOUNTIES)