-- CareerWay CS344 SQLite schema; automatically initialized by db.py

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