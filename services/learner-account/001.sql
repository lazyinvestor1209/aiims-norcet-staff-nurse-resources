-- Apply only to a dedicated D1 database; never include this file in the public site.
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS learner_users (
  id TEXT PRIMARY KEY NOT NULL,
  google_sub TEXT UNIQUE NOT NULL,
  email TEXT NOT NULL,
  name TEXT,
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS learner_sessions (
  token_hash TEXT PRIMARY KEY NOT NULL,
  user_id TEXT NOT NULL REFERENCES learner_users(id) ON DELETE CASCADE,
  created_at INTEGER NOT NULL,
  expires_at INTEGER NOT NULL CHECK(expires_at > created_at)
);
CREATE INDEX IF NOT EXISTS learner_sessions_user_expiry ON learner_sessions(user_id,expires_at);
CREATE INDEX IF NOT EXISTS learner_sessions_expiry ON learner_sessions(expires_at);
