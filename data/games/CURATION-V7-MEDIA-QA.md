# Games v7: batch media discovery, annual readiness, privacy and accessibility

2026-12-09; isolated data/games-catalog-v1 branch. No deployment, no remote D1 migration, no new cost.

## Media
Commons live API queried 669/669 exact file leads. Results: 596 license leads, 37 permission leads, 35 blocked review flags, 1 unresolved. Metadata/category continuation may truncate categories; do not treat status as permission. Snapshot records factual attribution, MIME, dimensions, checksum, revision, URL and review flags; source is Commons API (https://www.mediawiki.org/wiki/API:Imageinfo). No automatic publication. Added seven individually checked files, GET/Pillow decode and SHA-256 verified:
- King's Quest, Q1742194, original box, CC BY-SA 4.0, Sierra On-Line, VRT 2024042510008652.
- Mystery House, Q1751498, original box, CC BY-SA 4.0, On-Line Systems, VRT 2024032410006774.
- The Dagger of Amon Ra, Q1192945, original box, CC BY-SA 4.0, Sierra On-Line, VRT 2024042410001188.
- Gabriel Knight: Sins of the Fathers, Q644433, original box, CC BY-SA 4.0, Sierra On-Line, VRT 2024032510008734.
- Phantasmagoria, Q588963, original box, CC BY-SA 4.0, Sierra On-Line, VRT 2024032510008734.
- 60 Seconds!, Q23303396, promotional artwork, CC BY-SA 4.0, PeterKKulaga, VRT 2022061510006879.
- Stephen's Sausage Roll, Q23886905, promotional header, CC BY-SA 3.0, Stephen Lavelle, VRT 2016041910009286.
Exact source URLs and thumbnail evidence in reviewed-preview-media.json. Preview only, no endorsement or image export into posters. Total: 14 media across 13 years. No binary art committed.

IGDB script supports direct locally configured token or Twitch client credentials grant, resumable exact-slug batches, checkpoint output, limited retries, missing/ambiguous/unsafe image IDs. Dry run 1885 unique slugs, 2 ambiguous slug groups. Actual authenticated request NOT made; no credentials configured. Official docs: https://api-docs.igdb.com/ (attribution and applicable agreement). Configure IGDB_CLIENT_ID and IGDB_ACCESS_TOKEN or IGDB_CLIENT_SECRET in local environment, then run python scripts/discover_games_igdb_media.py --fetch --limit 200. No secrets in chat/Git/output. Media discovery does not approve use.

## Annual readiness
2055 review candidates; 301 nominations unchanged; 1534 scored. Minimum planning target 550 visual records (10 per year), 14 eligible preview images, gap 536 before final approval and explicit early exceptions. Recommended 15 per year for rotation (planning target, not a new hard release gate), gap 811. 1973 has only 9 candidates. 11 years have fewer than five nominations: 1972-1980, 1988, 2026. No year has 10 reviewed images; no production approvals. Annual readiness report is not a final editorial decision.

## Privacy and QA
New additive migration 0004_games_analytics_revocations.sql adds time-limited hashed revocation entries and SQLite triggers that atomically delete owner events and ignore delayed inserts. Retention function removes events and revocations older than 30 days. Browser synchronizes token/consent/pending deletion between tabs and checks before queued send. Pending deletion blocks consent until retry succeeds; new consent generates a new token. Tested two tabs with mocked API and failed deletion/retry; server triggers tested in real local SQLite. No production data. Actual D1 trigger execution/cron still needs integration test; short-lived tombstone retention policy and privacy text must be checked before activation. Analytics remains off. Aggregation requires distinct browser thresholds for positions/opponents too, not only raw counts. No public aggregate endpoint.

PASS Commons/IGDB discovery parser fixture tests, deterministic compiler, all 55-year mobile/desktop browser regression, network retry/fallback, backup, sharing PNG, comparison, ranking UI, music API regressions, 100 engine random rounds, synthetic production gate, analytics API and opt-in UI, multitab erase, aggregate threshold. axe-core 4.10.3: zero detected violations in 14 WCAG 2.0/2.1 A/AA screen checks (7 states x 390x844 and 1440x900). Automated audit is not certification; manual screen reader/device tests and full music browser regression still pending. Browser image fetches mocked/aborted; real new thumbnails separately verified. No production release or migration.

