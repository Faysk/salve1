# Games public preview V11 ÔÇö deployment receipt

2026-12-10. Owner explicitly requested public deployment. Published as a clearly labeled public preview, not approved final catalog. Production final-release gate remains unchanged.

- URL: https://salve1.faysk.dev/games/
- Music: https://salve1.faysk.dev/ (0.36, unchanged assets)
- Deployment source: data/games-catalog-v1, 2ade864a2131c56e5c80a2fff5c4f7660c84f815.
- Cloudflare Worker: salve1, version d7699617-9d18-4910-8e77-deec3147f7e5.
- Prior version for rollback: 066614ac-ccf7-44b0-b0ab-caa82179bfdf.
- 109 assets staged, 67 new/modified uploaded. Games manifest lists 66 files (manifest itself separate).
- v9-review, 55 years, 2082 candidates, 20 reviewed preview images. All older review catalog versions excluded from staging.
- Public preview retains noindex; community ranking and analytics explicitly disabled by Worker flags and catalog settings. No D1 migrations, cron triggers, additional services or new charges incurred by deployment. Existing music D1 left intact.
- Existing music root does not yet link to Games; direct route and Games-to-music navigation work. Do not silently describe this as final release.

## Reproducible packaging

From the isolated Games branch, use a NEW empty staging path:
```powershell
python scripts/build_games_public_preview.py --public-preview --out <new-stage-path>
```
The script verifies the exact current compiled preview catalog and approved preview-media records, preserves all existing music manifest hashes (normalizing CRLF only where that exactly reproduces the published digest), excludes obsolete Games catalogs, writes explicit disabled flags, and creates a separate Games release manifest. Check the live music release manifest before deploying; if it differs, stop and integrate the latest music source. Run Wrangler dry-run from staging, then deploy only with explicit owner authorization. Verify:
```powershell
python scripts/verify_games_public_preview.py --stage <stage-path>
```
Do not apply migrations in preview mode. Do not deploy straight from the isolated review worktree. Normal final production gate still requires approved catalog and image records.

## Verification

PASS live Games manifest and 66 files (55 annual JSON files; HTML inspected instead of hashing for edge markup). PASS 37 music assets by SHA-256 or HTML checks, music ranking responses for 1950/2004/2026, Games API 503 guards. PASS Chromium live mobile 390x844 and desktop 1440x900: timeline, selection, collection, story canvas, no horizontal overflow or page errors. Tests use isolated browser contexts; no actual public vote or telemetry sent.

## Operational warning

The main branch (music e3de149) was intentionally not changed. A subsequent full Worker deploy from main alone would remove Games assets. Future publication must package both categories or integrate a controlled release process before replacing the Worker. Keep this receipt and stage manifest; use the previous verified version for an explicit rollback if necessary. Rollback would remove the Games preview; local choices remain in browser storage. Final editorial and media approvals, approximately 530 missing image records toward minimum planning target, authenticated IGDB discovery, real-device sharing/manual accessibility and community D1 integration remain outstanding.

