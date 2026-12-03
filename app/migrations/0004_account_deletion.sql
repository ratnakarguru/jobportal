CREATE TABLE IF NOT EXISTS account_deletion_queue (
    user_id INTEGER PRIMARY KEY,
    created_at INTEGER NOT NULL,
    next_attempt_at INTEGER NOT NULL,
    cursor TEXT
);