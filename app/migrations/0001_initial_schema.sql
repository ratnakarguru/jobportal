-- Migration number: 0001 	 2026-12-03T07:06:56.443Z

-- Candidate and recruiter accounts

CREATE TABLE candidate (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);

-- User roles

CREATE TABLE roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    role_name TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES candidate(id)
        ON DELETE CASCADE
);

-- Recruiter profiles

CREATE TABLE recruiter_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    company_name TEXT NOT NULL,
    contact_name TEXT NOT NULL,
    designation TEXT,
    company_website TEXT,
    FOREIGN KEY (user_id) REFERENCES candidate(id)
        ON DELETE CASCADE
);

-- Candidate profiles

CREATE TABLE profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    full_name TEXT,
    phone TEXT,
    location TEXT,
    linkedin_url TEXT,
    portfolio_url TEXT,
    skills TEXT,
    expected_ctc REAL,
    currently_employed INTEGER NOT NULL DEFAULT 0,
    company_name TEXT,
    designation TEXT,
    emp_start_date TEXT,
    emp_end_date TEXT,
    emp_is_present INTEGER NOT NULL DEFAULT 0,
    about_role TEXT,
    FOREIGN KEY (user_id) REFERENCES candidate(id)
        ON DELETE CASCADE
);

-- Education history

CREATE TABLE education_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    college_name TEXT,
    location TEXT,
    degree TEXT,
    start_date TEXT,
    end_date TEXT,
    is_present INTEGER NOT NULL DEFAULT 0,
    passout_year INTEGER,
    FOREIGN KEY (profile_id) REFERENCES profiles(id)
        ON DELETE CASCADE
);

-- Resume metadata
-- Actual PDF files will be stored in Workers KV.

CREATE TABLE resumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    resume_file TEXT,
    parsed_data TEXT,
    FOREIGN KEY (user_id) REFERENCES candidate(id)
        ON DELETE CASCADE
);

-- Job listings

CREATE TABLE jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    location TEXT,
    salary TEXT,
    experience TEXT,
    qualification TEXT,
    description TEXT,
    responsibilities TEXT,
    skills TEXT,
    benefits TEXT,
    company_about TEXT,
    status TEXT NOT NULL DEFAULT 'OPEN'
        CHECK (status IN ('OPEN', 'CLOSED'))
);

-- Database indexes

CREATE INDEX idx_roles_user_id
ON roles(user_id);

CREATE INDEX idx_education_profile_id
ON education_history(profile_id);

CREATE INDEX idx_jobs_status
ON jobs(status);

CREATE INDEX idx_jobs_title
ON jobs(title);

CREATE INDEX idx_jobs_company
ON jobs(company);

CREATE INDEX idx_jobs_location
ON jobs(location);
