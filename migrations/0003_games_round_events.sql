-- Additive, separate from music and game voting. Requires retention schedule before activation.
CREATE TABLE IF NOT EXISTS games_round_events (
 owner TEXT NOT NULL CHECK(length(owner)=64),
 round_id TEXT NOT NULL CHECK(length(round_id)=36),
 year INTEGER NOT NULL CHECK(year BETWEEN 1972 AND 2026),
 version TEXT NOT NULL,
 candidates TEXT NOT NULL CHECK(json_valid(candidates)),
 chosen TEXT,
 created_at INTEGER NOT NULL,
 PRIMARY KEY(owner,round_id)
);
CREATE INDEX IF NOT EXISTS games_round_events_expiration ON games_round_events(created_at);
