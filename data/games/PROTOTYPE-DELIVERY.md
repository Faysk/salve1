# Games prototype — delivery checkpoint

2026-12-09. Branch data/games-catalog-v1. No deployment.

Implemented isolated /games/ HTML/CSS/ES module, category-specific localStorage, 55-year navigation, five fixed + rotating candidates, saved choice retention, collection, share hash, JSON backup/merge, reference anchor, image fallback, responsive grid and pending-year/error UI. Prototype dataset: 54 actual catalog identities in 1972, 1985, 2004, 2018 and 2022. These are engineering fixtures, NOT approved editorial pools. Missing/ambiguous names were not guessed. All covers deliberately null pending asset review; original controller placeholders are not actual covers.

Tests: node scripts/test_games_engine.mjs (100 randomized rounds plus input/backup/share checks), python scripts/test_games_prototype.py (Chromium 320x720, 390x844, 768x1024, 1280x720, 1440x900: keyboard, selection, shuffle, persistence, guest isolation, undo, pending-year and music storage isolation). Local HTTP test server printed an interrupted connection on page close; functional assertions passed. No full music regression suite or accessibility audit yet. Normal release_check.py check deliberately rejects a prototype index; this guard does not prevent someone bypassing release checks and invoking Wrangler directly. Never deploy this branch as-is.

Next: expand historical evidence and validate identity/cover rights, compiler with versioned approved media and explicit fixed/rotating pools, all 55 years, backup and network fault QA, collection poster export and compare, optional isolated vote endpoints, merge/rebase with current music main, full music regression, release and rollback. 

