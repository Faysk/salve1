-- Atomically prevent delayed writes from restoring erased data.
CREATE TABLE IF NOT EXISTS games_analytics_revocations (
 owner TEXT PRIMARY KEY NOT NULL CHECK(length(owner)=64),
 revoked_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS games_revocations_expiration ON games_analytics_revocations(revoked_at);
CREATE TRIGGER IF NOT EXISTS games_analytics_erase AFTER INSERT ON games_analytics_revocations
BEGIN
 DELETE FROM games_round_events WHERE owner=NEW.owner;
END;
CREATE TRIGGER IF NOT EXISTS games_analytics_reject_revoked BEFORE INSERT ON games_round_events
WHEN EXISTS(SELECT 1 FROM games_analytics_revocations WHERE owner=NEW.owner)
BEGIN
 SELECT RAISE(IGNORE);
END;
