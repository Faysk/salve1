-- Additive, isolated from yearly music and games votes.
CREATE TABLE IF NOT EXISTS champion_votes (
  edition TEXT NOT NULL CHECK(edition IN ('music','games','anime','movies')),
  voter TEXT NOT NULL CHECK(length(voter)=64),
  year INTEGER NOT NULL CHECK(year BETWEEN 1900 AND 2100),
  candidate TEXT NOT NULL CHECK(length(candidate) BETWEEN 1 AND 80),
  PRIMARY KEY(edition,voter)
);
CREATE INDEX IF NOT EXISTS champion_votes_edition_candidate ON champion_votes(edition,year,candidate);