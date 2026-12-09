-- Additive only; do not modify music votes.
CREATE TABLE IF NOT EXISTS games_votes (
  year INTEGER NOT NULL CHECK(year BETWEEN 1972 AND 2026),
  voter TEXT NOT NULL CHECK(length(voter)=64),
  game TEXT NOT NULL CHECK(length(game) BETWEEN 2 AND 16 AND substr(game,1,1) IN ('Q','M')),
  PRIMARY KEY(year,voter)
);
CREATE INDEX IF NOT EXISTS games_votes_year_game ON games_votes(year,game);
