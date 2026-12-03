-- Run after 0005_recruiter_jobs.sql; no existing tables are replaced.
CREATE TABLE IF NOT EXISTS applications (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
 candidate_id INTEGER NOT NULL REFERENCES candidate(id) ON DELETE CASCADE,
 status TEXT NOT NULL DEFAULT 'APPLIED' CHECK(status IN ('APPLIED','SHORTLISTED','REJECTED','INTERVIEW','HIRED','WITHDRAWN')),
 applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
 updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
 interview_at TEXT,
 interview_details TEXT,
 UNIQUE(job_id,candidate_id)
);
CREATE INDEX IF NOT EXISTS idx_applications_candidate ON applications(candidate_id,id);
CREATE INDEX IF NOT EXISTS idx_applications_job ON applications(job_id,id);
