# Playable movie pilot — 2026-12-10
Refs #1. Static module public/filmes/, isolated from music/games/anime runtime. 36 editorial candidates in 1994, 1999, 2019, 12 per year, 4 anchors and 6 rotating per round; deterministic sliding window, not a random or measured rank. Includes Brazilian films Lamarca, Orfeu, Bacurau. Year-level sources are listed in app; identity crosswalk and individual evidence review pending. Stable local IDs must be mapped rather than overwritten when global identities become available.

Original typographic cards only (not official posters), no external image fetching, no automatic media playback. Local storage salve1:movies:v1, sanitized per year. No account, backend or community voting. Native share or clipboard, share interactions not tested. No import of raw ANCINE data into public/. No paid services.

Tests against pinned commit 732a670322ab556c636842ba8619fee767108c43:
- node --test scripts/movies/test_pilot.mjs: 5/5 PASS; node --check app.mjs PASS.
- Playwright Chromium real browser on local isolated HTTP server, 390x844 and 1440x900: 10 cards, rotation, anchor retention, saved item retention through eight rotations, reload persistence, next year, collection, undo, no horizontal overflow, no JS page errors, PASS. Browser test versioned as scripts/movies/test_pilot_browser.py. Full accessibility audit, native sharing and real deployed MIME/headers not yet tested.

## Integration / release
The live home changed during inspection and multiple worktrees were active (including anime integration and battle). The main branch at initial inspection was the music baseline plus movie research; do not deploy the full Worker from main or an older home worktree. Integrate public/filmes/ from this PR into the actual latest verified production stage, then link home Films tile to /filmes/ and expose category navigation without replacing other work. Align collection with current shared category contract when available. Run mobile/desktop smoke for all categories and check versioned assets/rollback before publishing. No full coverage claim; label preview until 107-year coverage, curation and legal media checks complete. No deployment from this branch in this run.

Next: broaden candidate coverage using licensed sources, replace typographic art with authorized poster references or original assets, add verified source-level IDs, better rotations and visual share, and integrate with current production safely.
