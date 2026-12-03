-- Migration number: 0002 	 2026-12-03T07:25:22.510Z
CREATE TABLE auth_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    token_hash TEXT NOT NULL UNIQUE,
    created_at INTEGER NOT NULL,
    expires_at INTEGER NOT NULL,

    FOREIGN KEY (user_id) REFERENCES candidate(id)
        ON DELETE CASCADE
);

CREATE INDEX idx_sessions_user_id
ON auth_sessions(user_id);

CREATE INDEX idx_sessions_expires_at
ON auth_sessions(expires_at);