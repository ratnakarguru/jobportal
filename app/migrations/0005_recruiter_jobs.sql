-- Apply once, after 0001–0004. Existing jobs retain a NULL recruiter_id.
ALTER TABLE jobs ADD COLUMN recruiter_id INTEGER REFERENCES candidate(id) ON DELETE CASCADE;
CREATE INDEX idx_jobs_recruiter_status ON jobs(recruiter_id, status);
